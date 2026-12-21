// node cast_sheet.mjs [--cast ./cast_starter.mjs] [--clip walk.json --player pose_player.mjs] [--out cast_sheet.png]
// Draws every character in CAST, then every pose in POSE, then the moods as close-ups; with --clip also 8 frames of a
// recorded movement. Run it before any scene is written: faces, outfits and poses are cheapest to change here.
// The cast file must export CAST, POSE and person() and sit beside figure_rig.mjs. No other dependencies.
import { readFileSync, writeFileSync } from "node:fs";
import { resolve, dirname } from "node:path";
import { pathToFileURL, fileURLToPath } from "node:url";
import { deflateSync } from "node:zlib";
const arg = (k, d) => { const i = process.argv.indexOf("--" + k); return i > 0 ? process.argv[i + 1] : d; };
const here = dirname(fileURLToPath(import.meta.url));
const castFile = resolve(arg("cast", `${here}/cast_starter.mjs`)), load = (f) => import(pathToFileURL(f).href);
const A = await load(castFile), R = await load(resolve(dirname(castFile), "figure_rig.mjs"));
const W = 480, whos = Object.keys(A.CAST), poses = Object.keys(A.POSE), moods = ["calm", "smile", "angry", "sad", "shock", "laugh", "shy"], rows = [];
const chunk = (a, n) => Array.from({ length: Math.ceil(a.length / n) }, (_, i) => a.slice(i * n, i * n + n));
for (const r of chunk(whos, 6)) rows.push({ h: 160, n: r.length, draw: (i, x, y) => A.person(x, y, { who: r[i], t: 0.4, k: 1.5, face: i % 2 ? -1 : 1 }) });
for (const r of chunk(poses, 9)) rows.push({ h: 108, n: r.length, draw: (i, x, y) => A.person(x, y, { who: whos[0], pose: r[i], t: 0.4 }) });
rows.push({ h: 110, n: moods.length, draw: (i, x, y) => A.person(x, y + 88, { who: whos[i % whos.length], mood: moods[i], t: 0.4, k: 2, noShadow: true }) });
if (arg("clip")) {
  const clip = JSON.parse(readFileSync(arg("clip"), "utf8")), P = await load(resolve(arg("player"))), play = P.player(clip), len = clip.dur;
  rows.push({ h: 108, n: 8, draw: (i, x, y) => A.person(x, y, { who: whos[0], q: play(len * i / 8) }) });
}
const H = rows.reduce((s, r) => s + r.h, 0), F = new Uint32Array(W * H); let y = 0;
rows.forEach((r, j) => {
  F.fill(R.C(j % 2 ? "#5a6a8a" : "#4a7a78"), y * W, (y + r.h) * W);
  const part = new Uint32Array(F.buffer, y * W * 4, W * r.h); R.setFrame(part, W, r.h);       // a row cannot draw over its neighbour
  for (let i = 0; i < r.n; i++) r.draw(i, W * (i + 0.5) / r.n, r.h - 12);
  y += r.h;
});
const Z = 3, raw = Buffer.alloc((W * Z * 4 + 1) * H * Z), src = Buffer.from(F.buffer);
for (let v = 0; v < H * Z; v++) for (let u = 0; u < W * Z; u++) src.copy(raw, v * (W * Z * 4 + 1) + 1 + u * 4, ((v / Z | 0) * W + (u / Z | 0)) * 4, ((v / Z | 0) * W + (u / Z | 0)) * 4 + 4);
const crc32 = (b) => { let c = -1; for (const v of b) { c ^= v; for (let k = 0; k < 8; k++) c = c >>> 1 ^ (c & 1 ? 0xedb88320 : 0); } return ~c >>> 0; };
const ck = (type, d) => { const b = Buffer.concat([Buffer.from(type), d]), o = Buffer.alloc(8 + b.length); o.writeUInt32BE(d.length, 0); b.copy(o, 4); o.writeUInt32BE(crc32(b), 4 + b.length); return o; };
const hd = Buffer.alloc(13); hd.writeUInt32BE(W * Z, 0); hd.writeUInt32BE(H * Z, 4); hd[8] = 8; hd[9] = 6;
writeFileSync(arg("out", "cast_sheet.png"), Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), ck("IHDR", hd), ck("IDAT", deflateSync(raw)), ck("IEND", Buffer.alloc(0))]));
console.log(`${whos.length} characters, ${poses.length} poses, ${rows.length} rows -> ${arg("out", "cast_sheet.png")}`);
