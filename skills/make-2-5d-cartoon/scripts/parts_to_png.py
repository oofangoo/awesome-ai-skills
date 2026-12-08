"""Turn one character's SVG parts into cropped PNGs plus a manifest for cutout_rig.py.

python parts_to_png.py CHARACTER_DIR [--pixels-per-unit 1.7]
Needs: pip install resvg-py pillow

CHARACTER_DIR holds rig.json and one SVG per part. Every SVG uses the same viewBox, so the
parts line up when stacked. See references/characters.md for rig.json.
Also writes sheet.png with every expression side by side, to judge before rigging.
"""
import argparse, io, json, pathlib
import resvg_py
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument("dir", type=pathlib.Path)
ap.add_argument("--pixels-per-unit", type=float, default=1.7)
a = ap.parse_args()
K = a.pixels_per_unit
rig = json.loads((a.dir / "rig.json").read_text())
x0, y0, w, h = rig["viewbox"]
full, boxes = {}, {}
for part in rig["parts"]:
    svg = (a.dir / f"{part}.svg").read_text()
    png = resvg_py.svg_to_bytes(svg_string=svg, width=round(w * K), height=round(h * K))
    im = Image.open(io.BytesIO(bytes(png))).convert("RGBA")
    b = im.getbbox()
    if not b:
        raise SystemExit(f"{part}.svg is empty")
    b = (max(0, b[0] - 3), max(0, b[1] - 3), min(im.width, b[2] + 3), min(im.height, b[3] + 3))
    im.crop(b).save(a.dir / f"{part}.png")
    boxes[part] = [b[0] / K + x0, b[1] / K + y0, b[2] / K + x0, b[3] / K + y0]
    full[part] = im
(a.dir / "manifest.json").write_text(json.dumps({**rig, "boxes": boxes}, indent=1))

cells = []
for look in rig["sheet"]:
    im = Image.new("RGBA", next(iter(full.values())).size, "#8d8578")
    for part in sorted(look, key=lambda p: rig["parts"][p]["layer"]):
        im.alpha_composite(full[part])
    cells.append(im.resize((round(480 * w / h), 480)))
sheet = Image.new("RGB", (sum(c.width for c in cells), 480))
x = 0
for c in cells:
    sheet.paste(c, (x, 0))
    x += c.width
sheet.save(a.dir / "sheet.png")
print(len(boxes), "parts,", a.dir / "sheet.png")
