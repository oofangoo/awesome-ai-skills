# Engine layout

Read this before writing the first scene. The code is plain ES modules on top of pixelfx. Nothing here needs a build step.

## Project layout

```
script.json            voice lines: id, text, scene, plate, label, part
voice/<id>.wav         one file per line
out/timeline.json      made from the voice: lines, word times, caption chunks, cards, total
bg/<ID>.rgba           plates and layers (scripts/plate_import.py)
pix/lib.mjs            480x270 frame, colours, dither, text; wraps pixelfx
pix/bg.mjs             plate loader, pan and lift, coded stand-ins for missing plates
pix/cast.mjs           characters drawn in code
pix/common.mjs         floor table, P(), fy(), py(), cue(), name cards
pix/scenes*.mjs        one function per scene name: (lt, dur, line) => draw
pix/main.mjs           render(t), captions, --png stills, raw frames to stdout
```

## Timeline contract

`out/timeline.json` looks like this:

```json
{ "total": 599.2,
  "cards": [{ "part": "p1", "t0": 0.9, "t1": 4.5 }],
  "lines": [{ "id": "l001", "scene": "intro", "t0": 4.5, "end": 9.1, "dur": 4.2, "label": "1912",
              "words": [["Mara", 4.62], ["owes", 5.01]],
              "subs": [{ "text": "Mara owes a debt,", "t0": 4.5, "t1": 6.0 }] }] }
```

- A line runs from `t0` to `end`; `end` is the next line's `t0`.
- `words` holds `[word, absolute start]` pairs from faster-whisper with `word_timestamps=True`.
- `subs` are caption chunks of 7 words or fewer, cut at punctuation. Use the script's own wording; the speech-to-text only supplies the times.

## Plates (`bg.mjs`)

A file holds an 8-byte header (uint32 little-endian width and height), then rows of RGBA. All plates are 270 tall.

```js
export function plate(id, t = 0, { ox = null, oy = 0, pan = 7, lift = 0 } = {}) {
  const p = load(id);
  if (ox === null) ox = p && p.w > W ? Math.min(p.w - W, t * pan) : 0;   // wide plates drift
  if (!p) return FALLBACK[id]?.(t), false;                                  // coded stand-in
  for (let y = 0; y < H; y++) {
    let r = y + oy + lift;                          // lift raises the art
    if (r > p.h - 1) r = 2 * (p.h - 1) - r;         // rows past the bottom mirror the floor
    F.color.set(p.px.subarray(r * p.w + ox, r * p.w + ox + W), y * W);
  }
  return true;
}
```

Floors are textured bands, so a mirrored strip reads as more floor. Keep `lift` under about 30 rows, or the top of the plate is lost.

## Floor table (`common.mjs`)

Scenes are written against one design feet line, `GY` (206 here). `P()` moves each figure to the current plate's real floor.

```js
export const GY = 206;
export const FLOOR = {                       // measured with scripts/floor_ruler.py
  BG06: { gy: 224, lift: 12 },                // plaza starts at y 215, lifted to 203
  BG19: { gy: 212 },                          // lab floor from y 190
  BG27: { gy: 218, wade: 24 },                // river: water over the legs
};
export const ST = { id: null, dy: 0, lift: 0, nP: 0, wade: 0, gy: GY, bg: null };
export function resetFloor() { Object.assign(ST, { id: null, dy: 0, lift: 0, nP: 0, wade: 0, gy: GY }); }
export function plate(id, t, o = {}) {
  const f = FLOOR[id] ?? {};
  Object.assign(ST, { id, lift: f.lift ?? 0, gy: f.gy ?? GY, wade: f.wade ?? 0 }); ST.dy = ST.gy - GY;
  const r = bgPlate(id, t, { lift: ST.lift, ...o });
  if (ST.wade) (ST.bg ??= new Uint32Array(W * H)).set(F.color);   // keep the water for wadeOver
  return r;
}
export const fy = (y) => y + ST.dy;      // a prop standing with the cast
export const py = (y) => y - ST.lift;    // a glow pinned to a feature of the plate's art
export const P = (who, x, y, o = {}) => {
  ST.nP++;
  const r = person(x, y + ST.dy, { who, ...o });
  if (ST.wade) wadeOver(x, y + ST.dy);
  return r;
};
```

`wadeOver(x, feet)` works on rows from the waterline (`ST.gy - ST.wade`) down to the feet, within 18 px of `x`. Each pixel that differs from the saved plate is mixed back toward it:

- a pale highlight on the waterline row
- 55% water on the next 3 rows
- 80% water below them

Call `resetFloor()` at the top of `render(t)`. A full-frame still that replaces a scene also calls it.

## Name cards and cues

```js
export function cue(l, names, n = 0, fb = 0.3) {          // local time of the n-th hit of a name
  let k = 0; for (const [w, t0] of l.words ?? []) if (names.some((q) => norm(w).startsWith(norm(q))) && k++ === n) return t0 - l.t0;
  return fb * l.dur;
}
export const tag = (l, lt, names, NAME, ROLE, x, y) => nameTag(NAME, ROLE, x, y, seg(lt, cue(l, names) - 0.2, cue(l, names) + 0.25));
```

## Captions (`main.mjs`)

1. Render the art at 480x270 and double it to 960x540.
2. Draw the captions on a separate 320x180 frame with pixelfx's `big` font, centred, bottom row at y 168. Copy them on at 3x3 blocks.
3. ffmpeg doubles the whole frame with `scale=1920:1080:flags=neighbor`.

The result: art in 4 px blocks, captions in 6 px blocks, and the captions sharp at any size.

## What the scripts expect from `main.mjs`

- `node pix/main.mjs` writes raw RGBA frames at 960x540, 30 fps, to stdout. `--from A --to B` limits the range.
- `node pix/main.mjs --png 12.5 80` writes stills.
- When `process.argv[2] === "--lib"`, it renders nothing and only exports:
  - `render(t)`, which returns the RGBA bytes
  - `OW`, `OH`
  - `ST`
  - optionally `reset()`, to clear effect state before a random-access frame

## Rules that keep renders identical

- **No `Math.random`.** Use `rand(i, seed)` hashed from integers.
- **Pure functions of time.** Effects that keep state, such as particles, must be rebuilt from time, or reset before a frame is drawn out of order.
- **Parallel parts.** Parts render at the same time in separate processes, so a frame must look the same whichever part draws it.
