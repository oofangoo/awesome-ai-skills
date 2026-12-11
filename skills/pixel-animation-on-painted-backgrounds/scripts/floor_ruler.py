"""floor_ruler.py <plates_dir> <out_dir> [scale] [caption_top]

For every BGxx.rgba plate, write <out_dir>/<ID>.png: the plate enlarged (default 3x, nearest neighbour)
with a y ruler on both sides (a tick every 10 rows, a number every 20). The caption band
(native y >= caption_top, default 228) is tinted red. Read the row where the walkable floor
starts and where feet should land, then write gy / lift / wade in the floor table.
"""
import glob, os, struct, sys
from PIL import Image, ImageDraw

if len(sys.argv) < 3:
    sys.exit(__doc__)
src, out = sys.argv[1], sys.argv[2]
K = int(sys.argv[3]) if len(sys.argv) > 3 else 3
CAP = int(sys.argv[4]) if len(sys.argv) > 4 else 228
os.makedirs(out, exist_ok=True)

for f in sorted(glob.glob(os.path.join(src, "BG*.rgba"))):
    key = os.path.basename(f)[:-5]
    if "_" in key:
        continue
    b = open(f, "rb").read(); w, h = struct.unpack("<II", b[:8])
    im = Image.frombytes("RGBA", (w, h), b[8:8 + w * h * 4]).convert("RGB").resize((w * K, h * K), Image.NEAREST)
    band = Image.new("RGB", (w * K, (h - CAP) * K), (255, 0, 0))
    im.paste(Image.blend(im.crop((0, CAP * K, w * K, h * K)), band, 0.35), (0, CAP * K))
    d = ImageDraw.Draw(im)
    for y in range(0, h, 10):
        big = y % 20 == 0; L = 18 if big else 9
        for x0, x1 in ((0, L), (w * K - L, w * K)):
            d.line([(x0, y * K), (x1, y * K)], fill=(255, 255, 0), width=2)
        if big:
            d.text((L + 3, y * K - 6), str(y), fill=(255, 255, 0), stroke_width=2, stroke_fill=(0, 0, 0))
            d.text((w * K - L - 28, y * K - 6), str(y), fill=(255, 255, 0), stroke_width=2, stroke_fill=(0, 0, 0))
    d.line([(0, CAP * K), (w * K, CAP * K)], fill=(255, 60, 60), width=2)
    im.save(os.path.join(out, key + ".png"))
    print(key, w, h)
