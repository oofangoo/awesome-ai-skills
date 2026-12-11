# Brief for background plates

Send one brief per batch. Paste the shared block once, then one row per plate.

## Shared block

- **Size:** 480x270 pixel art at native size, one art pixel per file pixel. A plate for a slow pan is 640x270. Also send a preview enlarged 4x with nearest-neighbour scaling.
- **File names:** `<ID>-<place>-native.png` and `<ID>-<place>.png`, for example `BG06-fair-street-native.png`.
- **Contents:** art only. No text, logos, signs with words, people, animals or vehicles in the foreground. The characters are added in code.
- **Floor:**
  - a clear walkable floor across the lower third that ends above y 215
  - the bottom 40 rows (y 230–270) as plain floor texture, because the captions sit there
  - nothing important below y 228
- **Light and colour:** light from one stated side, a limited palette of about 32 colours, chunky dithering, a dark outline on large shapes. Keep the same palette family across the set.
- **Depth:** at most 3 depth layers. Leave the middle third open for 2–6 figures standing 40–50 px tall.
- **Optional layers:** a moving foreground part, such as a boat or a curtain, comes as a separate PNG with transparency, named `<ID>-layer-a-native.png`.

## One row per plate

| ID | Place | Time and light | Floor | Must show | Avoid |
|---|---|---|---|---|---|
| BG06 | street fair | noon, light from the left | cobbled plaza, y 200–270 | stalls, bunting | real brand stalls |

## When the plates arrive

1. Import: `python scripts/plate_import.py <art dir> bg`.
2. Draw rulers: `python scripts/floor_ruler.py bg out/floor`. Write each plate's `gy`, and its `lift` or `wade`, into the floor table.
3. Put one test figure at the left, middle and right of each plate. Check it at phone size before you write the scenes.
