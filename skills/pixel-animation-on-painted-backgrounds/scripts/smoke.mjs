// node smoke.mjs --main pix/main.mjs [--timeline out/timeline.json] [--points 0.02,0.25,0.5,0.75,0.97]
// Renders a few points of every line without writing files. Prints each scene that throws and the time per frame, and
// draws some frames twice in another order: a frame that differs has hidden state and will jump between render parts.
// Needs main.mjs to export render(t) and, if effects keep state, reset() when run with "--lib" (references/engine.md).
import { readFileSync } from "node:fs";
import { createHash } from "node:crypto";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";
const arg = (k, d) => { const i = process.argv.indexOf("--" + k); return i > 0 ? process.argv[i + 1] : d; };
const main = resolve(arg("main", "pix/main.mjs")), TL = JSON.parse(readFileSync(resolve(arg("timeline", "out/timeline.json")), "utf8"));
const points = arg("points", "0.02,0.25,0.5,0.75,0.97").split(",").map(Number);
process.argv = [process.argv[0], main, "--lib"];
const M = await import(pathToFileURL(main).href), reset = M.reset ?? (() => {});
const hash = (t) => createHash("sha1").update(M.render(t)).digest("hex"), seen = [], bad = new Map(), t0 = performance.now();
for (const l of TL.lines) for (const u of points) {
  const t = Math.round((l.t0 + (l.end - l.t0) * u) * 30) / 30;
  try { reset(); seen.push([t, l, hash(t)]); } catch (e) { if (!bad.has(l)) bad.set(l, `${t.toFixed(2)} s: ${e.message} ${(e.stack ?? "").split("\n")[1]?.trim() ?? ""}`); }
}
const ms = (performance.now() - t0) / Math.max(1, seen.length), drift = new Set();
for (const [t, l, h] of seen.filter((_, i) => i % 5 === 2).reverse()) { reset(); if (hash(t) !== h) drift.add(`${l.id} ${l.scene} at ${t.toFixed(2)} s`); }
console.log(`${seen.length} frames, ${ms.toFixed(1)} ms each, ${bad.size} failing lines, ${drift.size} frames that depend on order`);
for (const [l, m] of bad) console.log("FAIL ", l.id, l.scene, m);
for (const d of drift) console.log("ORDER", d);
process.exit(bad.size || drift.size ? 1 : 0);
