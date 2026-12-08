# Flat characters as parts

One folder per character: `rig.json` and one SVG per part. All SVGs share one `viewBox`, drawn in place, so stacking them gives the whole figure.

```
python scripts/parts_to_png.py char/keeper      # PNGs, manifest.json, sheet.png
```

Then, in Blender's Python, `from cutout_rig import rig, keys, swap, show`. The top of `scripts/cutout_rig.py` has an example.

| `rig.json` field | Meaning |
|---|---|
| `viewbox` | The shared `x y width height` |
| `units_per_metre` | 1000 makes a 1600-unit figure 1.6 m tall |
| `centre`, `ground` | The x of the middle and the y of the soles |
| `neck` | Where the head tilts |
| `shadow` | Half width and half depth of the contact shadow, in metres |
| `parts` | For each SVG: `layer` (higher is nearer), `pivot` for anything that turns, `parent`: `root`, `neck` or `face` |
| `sheet` | Lists of parts to show together on `sheet.png` |

## What to draw

- Body, head, and each arm pose as its own part. Swap arm poses; do not bend one arm into everything.
- Faces as `kind_variant`: `eyes_neutral`, `eyes_side`, `eyes_wide`, `mouth_closed`, `mouth_open`, `brows_up`. `swap` shows one and hides the rest.
- Four or five eyes and four mouths are enough for a short.
- The same outline weight on every part and every character. Thinner lines inside the face.
- One flat shade per colour, on the side away from the main light.
- A silhouette and a main colour per character that still differ at phone size.

## Sitting in the set

- `tint` takes the colour of the main light, and `strength` its brightness. Compare a white part of the character with a white thing in the set.
- The parts give no light and take no shadow. That is the look. The contact shadow does the grounding.
- To lean a character, key the root's `lean`, not its rotation. A rotated root lifts one side of the feet and pushes the other through the floor.
- Turn the root to face the camera when a shot is far from straight on.
