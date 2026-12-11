"""plate_import.py <art_dir> <out_dir>

Turn delivered plate art into raw files the engine reads: <out_dir>/<ID>.rgba
(8-byte header: uint32 LE width, height; then RGBA rows).

Reads <ID>-*-native.png, where ID is BG01, ST03, SP01 and so on.
- BGxx and STxx are opaque plates: alpha is set to 255.
- <ID>-layer-a-native.png becomes <ID>_a.rgba, keeping transparency.
- An SPxx sheet (sprites on transparency) is also split at empty columns into SPxx_a, SPxx_b, ...
When an ID has several files, a final beats a preview, then the newer file wins.
Writes <out_dir>/index.json and warns when a plate is not 270 rows tall.
"""
import glob, json, os, re, struct, sys
from PIL import Image

if len(sys.argv) < 3:
    sys.exit(__doc__)
art, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)

def write(key, im):
    with open(os.path.join(out, key + ".rgba"), "wb") as o:
        o.write(struct.pack("<II", im.width, im.height)); o.write(im.tobytes())

pick = {}
for f in glob.glob(os.path.join(art, "*-native.png")):
    b = os.path.basename(f)
    m = re.match(r"^((?:BG|ST|SP)\d\d)(?:-layer-([a-z]))?", b)
    if not m:
        continue
    key = m.group(1) + ("_" + m.group(2) if m.group(2) else "")
    rank = (0 if "preview" in b else 1, os.path.getmtime(f))
    if key not in pick or rank > pick[key][0]:
        pick[key] = (rank, f)

made = {}
for key, (_, f) in sorted(pick.items()):
    im = Image.open(f).convert("RGBA")
    layer = "_" in key
    if not layer and not key.startswith("SP"):
        im.putalpha(255)
        if im.height != 270:
            print(f"warning: {key} is {im.width}x{im.height}; plates should be 270 tall", file=sys.stderr)
    if key.startswith("SP") and not layer:
        a = im.split()[3]
        cols = [x for x in range(im.width) if a.crop((x, 0, x + 1, im.height)).getbbox()]
        runs, s = [], cols[0] if cols else 0
        for i in range(1, len(cols)):
            if cols[i] - cols[i - 1] > 4:
                runs.append((s, cols[i - 1] + 1)); s = cols[i]
        if cols:
            runs.append((s, cols[-1] + 1))
        for n, (x0, x1) in enumerate(runs):
            part = im.crop((x0, 0, x1, im.height)); bb = part.getbbox()
            part = part.crop((0, bb[1], part.width, bb[3]))
            k2 = f"{key}_{chr(97 + n)}"; write(k2, part); made[k2] = [os.path.basename(f), part.width, part.height]
    write(key, im)
    made[key] = [os.path.basename(f), im.width, im.height]

json.dump(made, open(os.path.join(out, "index.json"), "w"), indent=1)
for k, v in made.items():
    print(k, *v)
