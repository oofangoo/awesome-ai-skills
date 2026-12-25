// Shrinks a PNG so Claude can look at it without exceeding tool-result limits.
import zlib from "node:zlib";

const SIG = Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]);

export function pngSize(b) {
  return b.length > 24 && b.subarray(0, 8).equals(SIG) ? { width: b.readUInt32BE(16), height: b.readUInt32BE(20) } : null;
}

function decode(b) {
  const size = pngSize(b);
  if (!size || b[24] !== 8 || b[28] !== 0) return null;
  const ch = { 0: 1, 2: 3, 4: 2, 6: 4 }[b[25]];
  if (!ch) return null;
  const parts = [];
  for (let p = 8; p + 8 <= b.length;) {
    const len = b.readUInt32BE(p), type = b.toString("latin1", p + 4, p + 8);
    if (type === "IDAT") parts.push(b.subarray(p + 8, p + 8 + len));
    if (type === "IEND") break;
    p += 12 + len;
  }
  const { width: w, height: h } = size, stride = w * ch;
  const raw = zlib.inflateSync(Buffer.concat(parts)), px = Buffer.alloc(stride * h);
  for (let y = 0; y < h; y++) {
    const f = raw[y * (stride + 1)], s = y * (stride + 1) + 1, d = y * stride;
    for (let i = 0; i < stride; i++) {
      const a = i >= ch ? px[d + i - ch] : 0, u = y ? px[d + i - stride] : 0, c = y && i >= ch ? px[d + i - stride - ch] : 0;
      let add = 0;
      if (f === 1) add = a;
      else if (f === 2) add = u;
      else if (f === 3) add = (a + u) >> 1;
      else if (f === 4) { const q = a + u - c, pa = Math.abs(q - a), pb = Math.abs(q - u), pc = Math.abs(q - c); add = pa <= pb && pa <= pc ? a : pb <= pc ? u : c; }
      px[d + i] = raw[s + i] + add;
    }
  }
  return { w, h, ch, type: b[25], px };
}

function chunk(type, data) {
  const out = Buffer.alloc(data.length + 12);
  out.writeUInt32BE(data.length, 0); out.write(type, 4, "latin1"); data.copy(out, 8);
  out.writeUInt32BE(crc(out.subarray(4, 8 + data.length)), 8 + data.length);
  return out;
}
const TABLE = Array.from({ length: 256 }, (_, n) => { for (let k = 0; k < 8; k++) n = n & 1 ? 0xedb88320 ^ (n >>> 1) : n >>> 1; return n >>> 0; });
function crc(b) { let c = ~0; for (const x of b) c = TABLE[(c ^ x) & 255] ^ (c >>> 8); return ~c >>> 0; }

function shrink(img, max) {
  const { w, h, ch, px, type } = img, k = Math.min(1, max / Math.max(w, h));
  const W = Math.max(1, Math.round(w * k)), H = Math.max(1, Math.round(h * k)), row = W * ch + 1, raw = Buffer.alloc(row * H);
  for (let y = 0; y < H; y++) {
    const y0 = Math.floor(y * h / H), y1 = Math.max(y0 + 1, Math.floor((y + 1) * h / H));
    raw[y * row] = y ? 2 : 0;
    for (let x = 0; x < W; x++) {
      const x0 = Math.floor(x * w / W), x1 = Math.max(x0 + 1, Math.floor((x + 1) * w / W)), n = (y1 - y0) * (x1 - x0);
      for (let c = 0; c < ch; c++) {
        let t = 0;
        for (let j = y0; j < y1; j++) for (let i = x0; i < x1; i++) t += px[(j * w + i) * ch + c];
        raw[y * row + 1 + x * ch + c] = Math.round(t / n);
      }
    }
  }
  for (let y = H - 1; y > 0; y--) for (let i = 1; i < row; i++) raw[y * row + i] -= raw[(y - 1) * row + i];
  const hd = Buffer.alloc(13); hd.writeUInt32BE(W, 0); hd.writeUInt32BE(H, 4); hd[8] = 8; hd[9] = type;
  return Buffer.concat([SIG, chunk("IHDR", hd), chunk("IDAT", zlib.deflateSync(raw)), chunk("IEND", Buffer.alloc(0))]);
}

export function preview(b, maxBytes = 550_000) {
  try {
    const img = decode(b);
    if (!img) return b.length <= maxBytes ? b : null;
    for (const max of [768, 576, 432, 320]) { const p = shrink(img, max); if (p.length <= maxBytes) return p; }
  } catch { /* preview is optional */ }
  return null;
}
