// node floorsheet.mjs --main pix/main.mjs --art bg --out out/fs/floor [--timeline out/timeline.json] [--fracs 0.2,0.5,0.85]
// One frame per (line, plate) where cast members stand on a delivered plate (bg/<ID>.rgba exists), labelled
// "m:ss.s  PLATE  scene". Writes <out>_<n>.png sheets (4 x 4 tiles at half size, captions included) and <out>.json.
// Needs main.mjs to export render(t), OW, OH, ST {id, nP} when run with "--lib" (see references/engine.md),
// and optionally reset() to clear effect state before each frame. No other dependencies.
import { readFileSync, writeFileSync, existsSync, mkdirSync } from "node:fs";
import { resolve, dirname } from "node:path";
import { pathToFileURL } from "node:url";
import { deflateSync } from "node:zlib";

const arg = (k, d) => { const i = process.argv.indexOf("--" + k); return i > 0 ? process.argv[i + 1] : d; };
const main = resolve(arg("main", "pix/main.mjs")), art = resolve(arg("art", "bg")), prefix = resolve(arg("out", "out/fs/floor"));
const TL = JSON.parse(readFileSync(resolve(arg("timeline", "out/timeline.json")), "utf8"));
const fracs = arg("fracs", "0.2,0.5,0.85").split(",").map(Number);
process.argv = [process.argv[0], main, "--lib"];
const M = await import(pathToFileURL(main).href);
const { render, OW, OH, ST } = M, reset = M.reset ?? (() => {});
const hasArt = (id) => existsSync(`${art}/${id}.rgba`);
const inCard = (t) => (TL.cards ?? []).some((c) => t >= c.t0 && t < c.t1);

const picks = [];
for (const l of TL.lines) {
  const seen = new Set();
  for (const f of fracs) {
    const t = Math.round((l.t0 + (l.end - l.t0) * f) * 30) / 30; if (inCard(t)) continue;
    reset(); render(t);
    if (ST.nP > 0 && ST.id && /^BG/.test(ST.id) && hasArt(ST.id) && !seen.has(ST.id)) { seen.add(ST.id); picks.push({ t, plate: ST.id, scene: l.scene, id: l.id }); }
  }
}

// 3x5 font, drawn at 2x
const GL = { "0": "111101101101111", "1": "010110010010111", "2": "111001111100111", "3": "111001111001111", "4": "101101111001001", "5": "111100111001111", "6": "111100111101111", "7": "111001010010010", "8": "111101111101111", "9": "111101111001111",
  A: "010101111101101", B: "110101110101110", C: "011100100100011", D: "110101101101110", E: "111100110100111", F: "111100110100100", G: "011100101101011", H: "101101111101101", I: "111010010010111", J: "001001001101010", K: "101101110101101", L: "100100100100111", M: "101111111101101",
  N: "110101101101101", O: "010101101101010", P: "110101110100100", Q: "010101101110011", R: "110101110101101", S: "011100010001110", T: "111010010010010", U: "101101101101111", V: "101101101101010", W: "101101111111101", X: "101101010101101", Y: "101101010010010", Z: "111001010100111",
  ":": "000010000010000", ".": "000000000000010", "-": "000000111000000", _: "000000000000111", " ": "000000000000000" };
function label(S, sw, x0, y0, s) {
  const px = (x, y, c) => { const i = (y * sw + x) * 4; S[i] = c[0]; S[i + 1] = c[1]; S[i + 2] = c[2]; S[i + 3] = 255; };
  const w = Math.min(OW / 2, s.length * 8 + 6);
  for (let y = y0; y < y0 + 14; y++) for (let x = x0; x < x0 + w; x++) px(x, y, [0, 0, 0]);
  [...s.toUpperCase()].forEach((ch, n) => { const g = GL[ch] ?? GL[" "];
    for (let r = 0; r < 5; r++) for (let c = 0; c < 3; c++) if (g[r * 3 + c] === "1")
      for (let j = 0; j < 2; j++) for (let i = 0; i < 2; i++) { const X = x0 + 3 + n * 8 + c * 2 + i; if (X < x0 + w) px(X, y0 + 2 + r * 2 + j, [255, 255, 64]); } });
}
// minimal PNG writer (RGBA)
const CRC = Array.from({ length: 256 }, (_, n) => { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1; return c >>> 0; });
const crc = (b) => { let c = 0xffffffff; for (const x of b) c = CRC[(c ^ x) & 255] ^ (c >>> 8); return (c ^ 0xffffffff) >>> 0; };
function png(w, h, rgba) {
  const chunk = (type, data) => { const t = Buffer.from(type), len = Buffer.alloc(4), c = Buffer.alloc(4); len.writeUInt32BE(data.length); c.writeUInt32BE(crc(Buffer.concat([t, data]))); return Buffer.concat([len, t, data, c]); };
  const ihdr = Buffer.alloc(13); ihdr.writeUInt32BE(w, 0); ihdr.writeUInt32BE(h, 4); ihdr[8] = 8; ihdr[9] = 6;
  const raw = Buffer.alloc((w * 4 + 1) * h); for (let y = 0; y < h; y++) rgba.copy(raw, y * (w * 4 + 1) + 1, y * w * 4, (y + 1) * w * 4);
  return Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk("IHDR", ihdr), chunk("IDAT", deflateSync(raw)), chunk("IEND", Buffer.alloc(0))]);
}

mkdirSync(dirname(prefix), { recursive: true });
const w = OW / 2, h = OH / 2, cols = 4, per = 16;
for (let s = 0; s * per < picks.length; s++) {
  const P = picks.slice(s * per, (s + 1) * per), n = Math.min(cols, P.length), rows = Math.ceil(P.length / cols), sw = n * w, S = Buffer.alloc(sw * rows * h * 4);
  P.forEach((p, i) => { reset(); const fr = render(p.t), ox = (i % cols) * w, oy = Math.floor(i / cols) * h;
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const si = (y * 2 * OW + x * 2) * 4, di = ((oy + y) * sw + ox + x) * 4; S[di] = fr[si]; S[di + 1] = fr[si + 1]; S[di + 2] = fr[si + 2]; S[di + 3] = 255; }
    const m = Math.floor(p.t / 60), sec = (p.t - m * 60).toFixed(1).padStart(4, "0");
    label(S, sw, ox, oy, `${m}:${sec}  ${p.plate}  ${p.scene}`); });
  writeFileSync(`${prefix}_${s + 1}.png`, png(sw, rows * h, S));
}
writeFileSync(`${prefix}.json`, JSON.stringify(picks, null, 1));
console.log(picks.length, "frames,", Math.ceil(picks.length / per), "sheets");
