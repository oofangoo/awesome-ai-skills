// figure_rig.mjs: a small vector rig that paints chunky pixel figures into a Uint32Array frame (0xAABBGGRR, as pixelfx uses).
// Shapes are given in design units: 1 unit = 1 pixel at k = 1. A close-up is the same figure drawn at k = 2 or 3, so it
// keeps the scene's pixel size and gains detail. Never enlarge a finished sprite. No dependencies.
//   setFrame(F.color, 480, 270)            once, or before each use of another buffer
//   start(k); part(() => cap(...)); det(() => rect(...)); blit(x, feetY, { face: -1, tint: "#4060a0" })
const BW = 640, BH = 560, OX = 320, OY = 400;                  // work buffer; the feet stand at (OX, OY)
const buf = new Uint32Array(BW * BH), tmp = new Uint32Array(BW * BH);
let F = null, W = 0, H = 0, K = 1, ca = 1, sa = 0, pvx = 0, pvy = 0, lx = -1, target = buf;
let bx0, by0, bx1, by1, tx0, ty0, tx1, ty1;

export function setFrame(color, w, h) { F = color; W = w; H = h; }
export const C = (s) => { const n = parseInt(s.slice(1), 16); return (0xff000000 | (n & 255) << 16 | (n & 0xff00) | n >>> 16) >>> 0; };
export const mix = (a, b, u) => { const m = (s) => Math.round((a >>> s & 255) + ((b >>> s & 255) - (a >>> s & 255)) * u); return (0xff000000 | m(16) << 16 | m(8) << 8 | m(0)) >>> 0; };
const COOL = C("#2a1a4a"), WARM = C("#fff0c8"), DARK = C("#160c1e");
export const dark = (c, k = 0.42) => mix(c, COOL, k), lite = (c, k = 0.3) => mix(c, WARM, k), ink = (c) => mix(c, DARK, 0.82);
const BAYER = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5].map((v) => (v + 0.5) / 16);

/** Begin a figure. rot turns it about (px, py) in units; light -1 = lit from the sprite's left. */
export function start(k = 1, { rot = 0, px = 0, py = -40, light = -1 } = {}) {
  K = k; buf.fill(0); bx0 = BW; by0 = BH; bx1 = by1 = 0; ca = Math.cos(rot); sa = Math.sin(rot); pvx = px; pvy = py; lx = light; target = buf;
}
const tr = ([x, y]) => { const a = x - pvx, b = y - pvy; return [(pvx + a * ca - b * sa) * K + OX, (pvy + a * sa + b * ca) * K + OY]; };
function put(X, Y, c) {
  if (X < 2 || Y < 2 || X >= BW - 2 || Y >= BH - 2) return;
  target[Y * BW + X] = c;
  if (target === tmp) { tx0 = Math.min(tx0, X); tx1 = Math.max(tx1, X); ty0 = Math.min(ty0, Y); ty1 = Math.max(ty1, Y); }
  else { bx0 = Math.min(bx0, X); bx1 = Math.max(bx1, X); by0 = Math.min(by0, Y); by1 = Math.max(by1, Y); }
}

export function poly(pts, c) {
  const P = pts.map(tr), ys = P.map((q) => q[1]);
  for (let Y = Math.floor(Math.min(...ys)); Y <= Math.ceil(Math.max(...ys)); Y++) {
    const xs = [], yc = Y + 0.5;
    P.forEach(([ax, ay], i) => { const [bx, by] = P[(i + 1) % P.length]; if ((ay <= yc) !== (by <= yc)) xs.push(ax + (yc - ay) / (by - ay) * (bx - ax)); });
    xs.sort((a, b) => a - b);
    for (let i = 0; i + 1 < xs.length; i += 2) for (let X = Math.ceil(xs[i] - 0.5); X < xs[i + 1] - 0.5; X++) put(X, Y, c);
  }
}
export const rect = (x, y, w, h, c) => poly([[x, y], [x + w, y], [x + w, y + h], [x, y + h]], c);
export const ell = (x, y, rx, ry, c, n = 28) => poly(Array.from({ length: n }, (_, i) => [x + Math.cos(i / n * 6.2832) * rx, y + Math.sin(i / n * 6.2832) * ry]), c);
/** A tapered limb with round ends; w0, w1 = widths. */
export function cap(x0, y0, x1, y1, w0, w1, c) {
  const d = Math.hypot(x1 - x0, y1 - y0) || 1, nx = (y0 - y1) / d / 2, ny = (x1 - x0) / d / 2;
  poly([[x0 + nx * w0, y0 + ny * w0], [x1 + nx * w1, y1 + ny * w1], [x1 - nx * w1, y1 - ny * w1], [x0 - nx * w0, y0 - ny * w0]], c);
  ell(x0, y0, w0 / 2, w0 / 2, c, 14); ell(x1, y1, w1 / 2, w1 / 2, c, 14);
}
/** A smooth closed shape through the points (Catmull-Rom). */
export function blob(pts, c, n = 6) {
  const o = [], m = pts.length;
  for (let i = 0; i < m; i++) for (let j = 0; j < n; j++) {
    const [a, b, d, e] = [-1, 0, 1, 2].map((q) => pts[(i + q + m) % m]), t = j / n;
    o.push([0, 1].map((q) => 0.5 * (2 * b[q] + (d[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * d[q] - e[q]) * t * t + (3 * b[q] - a[q] - 3 * d[q] + e[q]) * t ** 3)));
  }
  poly(o, c);
}

const paint = (fn) => { target = tmp; tx0 = BW; ty0 = BH; tx1 = ty1 = 0; try { fn(); } finally { target = buf; } };
/** One body part. fn paints flat colours; the part then gets a shadow side (sh units), a lit side (hl units) and a dark
 *  line only where it overlaps what is already there. dim 0..1 darkens a far arm or leg. */
export function part(fn, { sh = 2, hl = 1, line = true, dim = 0 } = {}) {
  paint(fn); if (tx1 < tx0) return;
  const s = Math.max(1, Math.round(sh * K)), h = Math.max(1, Math.round(hl * K)), g = (X, Y) => (X < 0 || Y < 0 || X >= BW || Y >= BH ? 0 : tmp[Y * BW + X]);
  for (let Y = ty0 - 1; Y <= ty1 + 1; Y++) for (let X = tx0 - 1; X <= tx1 + 1; X++) {
    const c = g(X, Y), i = Y * BW + X;
    if (!c) { const n = line && buf[i] && (g(X - 1, Y) || g(X + 1, Y) || g(X, Y - 1) || g(X, Y + 1)); if (n) buf[i] = ink(n); continue; }
    let q = c;
    if (sh > 0 && (!g(X - lx * s, Y + Math.round(s / 2)) || ((X + Y) & 1 && !g(X - lx * Math.round(s * 1.7), Y + s)))) q = dark(c);   // dithered edge
    if (hl > 0 && q === c && (!g(X + lx * h, Y) || !g(X, Y - h))) q = lite(c);
    put(X, Y, dim ? dark(q, dim) : q);
  }
  for (let Y = ty0; Y <= ty1; Y++) tmp.fill(0, Y * BW + tx0, Y * BW + tx1 + 1);
}
/** Flat detail on top: eyes, buttons. */
export const det = (fn) => fn();
/** Flat detail that lands only on pixels already painted: seams, belts, blush. */
export function onto(fn) {
  paint(fn);
  for (let Y = ty0; Y <= ty1; Y++) for (let X = tx0; X <= tx1; X++) { const i = Y * BW + X; if (tmp[i] && buf[i]) buf[i] = tmp[i]; tmp[i] = 0; }
}

/** Copy the figure to the frame with its feet at (x, y). face -1 mirrors it. a = dithered fade, ghost = see-through 0..1,
 *  tint = the scene's light, rim = a lit edge, sil = one flat colour, clipY = hide everything below this row. */
export function blit(x, y, { face = 1, a = 1, outline = "#140c1c", tint = null, tintK = 0.2, rim = null, ghost = 0, white = 0, clipY = H, sil = null } = {}) {
  const ol = C(outline), tc = tint && C(tint), rc = rim && C(rim), sc = sil && C(sil), at = (i, j) => buf[j * BW + i];
  x = Math.round(x); y = Math.round(y);
  for (let j = by0 - 1; j <= by1 + 1; j++) for (let i = bx0 - 1; i <= bx1 + 1; i++) {
    let c = at(i, j);
    if (!c) { if (!(at(i - 1, j) || at(i + 1, j) || at(i, j - 1) || at(i, j + 1))) continue; c = sc || ol; }
    else if (sc) c = sc;
    else { if (rc && (!at(i + lx, j) || !at(i + 2 * lx, j))) c = mix(c, rc, 0.55); if (tc) c = mix(c, tc, tintK); if (white) c = mix(c, 0xffffffff, white); }
    const X = x + (face > 0 ? i - OX : OX - i), Y = y + j - OY;
    if (X < 0 || Y < 0 || X >= W || Y >= Math.min(H, clipY) || (a < 1 && a <= BAYER[(Y & 3) * 4 + (X & 3)])) continue;
    F[Y * W + X] = ghost ? mix(F[Y * W + X], c, 1 - ghost) : c;
  }
}
/** The soft oval where the feet touch the ground. Draw it before the figure. */
export function shadow(x, y, r = 16, a = 0.5) {
  for (let j = -2; j <= 2; j++) for (let i = -r; i <= r; i++) {
    const X = Math.round(x + i), Y = Math.round(y + j); if (i * i / (r * r) + j * j / 6 > 1 || X < 0 || Y < 0 || X >= W || Y >= H) continue;
    F[Y * W + X] = mix(F[Y * W + X], C("#0c0814"), a);
  }
}
