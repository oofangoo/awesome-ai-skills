#!/usr/bin/env python3
"""Build a contact sheet of full views and native-pixel crops from two render passes."""
import argparse
import json
import math
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageOps


def load_views(folder):
    data = json.loads((folder / "views.json").read_text(encoding="utf-8-sig"))
    if not isinstance(data, list) or not data:
        raise ValueError(f"{folder} needs a nonempty array in views.json")
    rows = {}
    for view in data:
        name = view["name"]
        if not isinstance(name, str) or not name.strip() or name in rows:
            raise ValueError(f"Missing or duplicate view name in {folder}")
        path = (folder / view["file"]).resolve()
        if folder.resolve() not in path.parents:
            raise ValueError(f"{name} must use a local image under {folder}")
        for key in ("world", "projection"):
            matrix = view[key]
            if not isinstance(matrix, list) or len(matrix) != 16 or not all(
                type(x) in (float, int) and math.isfinite(x) for x in matrix
            ):
                raise ValueError(f"{name} needs 16 finite values for {key}")
        if type(view["time"]) not in (float, int) or not math.isfinite(view["time"]):
            raise ValueError(f"{name} needs time in seconds")
        with Image.open(path) as im:
            if im.getexif().get(274, 1) != 1:
                raise ValueError(f"{name} needs a render without EXIF rotation")
            view["size"] = im.size
        view["path"] = path
        rows[name] = view
    return rows


def check_pair(old, new):
    if old.keys() != new.keys():
        raise ValueError(f"Different view names: {sorted(old.keys() ^ new.keys())}")
    for name, a in old.items():
        b = new[name]
        if a["size"] != b["size"]:
            raise ValueError(f"{name} has different raster sizes. Recapture at the same size.")
        for key in ("world", "projection", "time"):
            left, right = a[key], b[key]
            if key == "time":
                left, right = [left], [right]
            if any(abs(x - y) > 1e-5 for x, y in zip(left, right)):
                raise ValueError(f"{name} has a different {key}. Recapture both passes.")


def read_rgb(view):
    with Image.open(view["path"]) as im:
        rgba = im.convert("RGBA")
        result = Image.new("RGB", rgba.size, "#777777")
        result.paste(rgba, mask=rgba.getchannel("A"))
        return result


def crop_box(view, side):
    w, h = view["size"]
    x, y = view.get("focus", [0.5, 0.5])
    if not (0 <= x <= 1 and 0 <= y <= 1):
        raise ValueError("Focus coordinates must be between 0 and 1")
    s = min(side, w, h)
    i = max(0, min(w - s, round(w * x - s / 2)))
    j = max(0, min(h - s, round(h * y - s / 2)))
    return (i, j, i + s, j + s)


def font():
    try:
        return ImageFont.truetype("DejaVuSans.ttf", 18)
    except OSError:
        return ImageFont.load_default()


def sheet(before, after, out, side, labels):
    width = 2 * side + 40
    height = side + 62
    canvas = Image.new("RGB", (width * 2, height * len(after)), "#171a1e")
    draw = ImageDraw.Draw(canvas)
    face = font()
    for row, (name, view) in enumerate(after.items()):
        box = crop_box(view, side)
        prev, curr = read_rgb(before[name]), read_rgb(view)
        if ImageChops.difference(prev, curr).getbbox() is None:
            print(f"LOOK: {name} is pixel-identical")
        for i, img in enumerate([prev, curr]):
            x, y = i * width + 12, row * height
            draw.text((x, y + 12), f"{labels[i]}   /   {name}   /   1:1 crop",
                      fill="#f0e8cf", font=face)
            thumb = ImageOps.contain(img, (side, side), Image.Resampling.LANCZOS)
            ox = x + (side - thumb.width) // 2
            oy = y + 43 + (side - thumb.height) // 2
            canvas.paste(thumb, (ox, oy))
            rect = tuple(round(n * thumb.size[j % 2] / img.size[j % 2]) +
                         (ox, oy)[j % 2] for j, n in enumerate(box))
            draw.rectangle(rect, outline="#ffce63", width=2)
            canvas.paste(img.crop(box), (x + side + 12, y + 43))
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("xb") as f:
        canvas.save(f, format="PNG")
    print(f"Compared {len(after)} matching camera records. Inspect {out} at 100%.")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("before", type=Path)
    p.add_argument("after", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--side", type=int, default=384, help="square crop in source pixels")
    p.add_argument("--labels", nargs=2, default=("Before", "After"))
    args = p.parse_args()
    if args.output.suffix.lower() != ".png" or not 160 <= args.side <= 1024:
        p.error("Choose a new .png path and a crop size from 160 to 1024")
    try:
        a = load_views(args.before)
        b = load_views(args.after)
        check_pair(a, b)
        sheet(a, b, args.output, args.side, args.labels)
    except (OSError, ValueError, KeyError, TypeError) as err:
        p.error(str(err))


if __name__ == "__main__":
    main()
