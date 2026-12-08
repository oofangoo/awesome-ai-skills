"""Pass 1. Render each lit still ("plate") once from its projector camera.

blender -b scene.blend --python-exit-code 3 -P plates.py -- plan.json [plate ...]

Finished plates and strips are skipped, so the job can be stopped and started again.
Delete a plate file to render it again.
"""
import os, sys, time
import bpy
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plan as P

a = P.args()
plan = P.load(a[0])
only = a[1:]
S = bpy.context.scene
os.makedirs(plan["plate_dir"], exist_ok=True)

P.hide(P.find(plan["live"]))          # characters and moving props are added in pass 2
S.timeline_markers.clear()            # markers would switch the camera
S.render.engine = "CYCLES"
S.render.resolution_percentage = 100
S.render.use_persistent_data = False  # less memory
S.cycles.tile_size = plan.get("tile_size", 1024)
S.cycles.use_denoising = True
im = S.render.image_settings
im.file_format, im.color_depth, im.color_mode = "OPEN_EXR", "16", "RGB"

OVERLAP = 48


def strips(p, out):
    """Render the plate in horizontal strips and join them.

    The denoiser needs memory for the whole picture at once, at the very end. A strip keeps
    that peak low on a small machine, and finished strips survive a restart."""
    w, h = p["size"]
    tall = max(4 * OVERLAP, int(plan.get("strip_megapixels", 1.0) * 1e6 / w))
    cuts, y = [], 0
    while True:
        cuts.append((y, min(h, y + tall)))
        if y + tall >= h:
            break
        y += tall - OVERLAP
    R = S.render
    R.use_border = R.use_crop_to_border = True
    R.border_min_x, R.border_max_x = 0, 1
    files = []
    for y0, y1 in cuts:
        f = f"{out[:-4]}_strip_{w}x{h}_{y0}.exr"
        files.append(f)
        if os.path.exists(f):
            continue
        R.border_min_y, R.border_max_y = (y0 + .25) / h, min(1, (y1 + .25) / h)
        R.filepath = out[:-4] + "_part.exr"
        bpy.ops.render.render(write_still=True)
        os.replace(R.filepath, f)
        print("  strip", p["name"], y0, y1, "of", h, flush=True)
    R.use_border = R.use_crop_to_border = False
    full = np.zeros((h, w, 4), np.float32)
    weight = np.zeros((h, 1, 1), np.float32)
    for (y0, y1), f in zip(cuts, files):
        img = bpy.data.images.load(f)
        if tuple(img.size) != (w, y1 - y0):
            sys.exit(f"{f} is {tuple(img.size)}, expected {(w, y1 - y0)}")
        px = np.empty(w * (y1 - y0) * 4, np.float32)
        img.pixels.foreach_get(px)
        bpy.data.images.remove(img)
        k = np.ones(y1 - y0, np.float32)          # cross-fade where strips overlap
        ramp = (np.arange(OVERLAP) + 1) / (OVERLAP + 1)
        if y0 > 0:
            k[:OVERLAP] = ramp
        if y1 < h:
            k[-OVERLAP:] = ramp[::-1]
        k = k[:, None, None]
        full[y0:y1] += px.reshape(y1 - y0, w, 4) * k
        weight[y0:y1] += k
    full /= weight
    full[..., 3] = 1
    img = bpy.data.images.new("joined", w, h, float_buffer=True, alpha=False)
    img.pixels.foreach_set(full.ravel())
    img.file_format = "OPEN_EXR"
    img.save(filepath=out[:-4] + "_part.exr")
    bpy.data.images.remove(img)
    os.replace(out[:-4] + "_part.exr", out)
    for f in files:
        os.remove(f)


for p in plan["plates"]:
    out = os.path.join(plan["plate_dir"], p["name"] + ".exr")
    if os.path.exists(out) or (only and p["name"] not in only):
        continue
    t = time.time()
    S.frame_set(p.get("frame", S.frame_start))
    S.camera = P.camera(p["camera"])
    S.camera.data.dof.use_dof = False  # blur belongs to the live camera
    S.render.resolution_x, S.render.resolution_y = p["size"]
    S.cycles.samples = p.get("samples", 40)
    unseen = P.find(p.get("hide_from_camera"))   # still casts shadows and bounces light
    gone = P.find(p.get("hide"))
    was = [(o, o.visible_camera, o.hide_render) for o in dict.fromkeys(unseen + gone)]
    for o in unseen:
        o.visible_camera = False
    for o in gone:
        o.hide_render = True
    strips(p, out)
    for o, v, h in was:
        o.visible_camera, o.hide_render = v, h
    print("PLATE", p["name"], round(time.time() - t), "s", flush=True)
