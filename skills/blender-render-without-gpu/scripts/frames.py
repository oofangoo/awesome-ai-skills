"""Pass 2. Put the plates back on the real geometry and render one shot's frames.

blender -b scene.blend --python-exit-code 3 -P frames.py -- plan.json SHOT
    [--range START END STEP] [--percent 100] [--samples 12] [--force]

The set glows with its own finished picture, so its lighting costs nothing. The lamps stay for
the live props, which are still shaded. The camera move, depth of field, characters and moving
props are rendered live, but they cast no shadow on the set: give them a contact shadow.
Finished frames are skipped. The .blend is never saved.
"""
import argparse, os, sys, time
import bpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plan as P

ap = argparse.ArgumentParser()
ap.add_argument("plan")
ap.add_argument("shot")
ap.add_argument("--range", nargs=3, type=int)
ap.add_argument("--percent", type=int, default=100)
ap.add_argument("--samples", type=int, default=12)
ap.add_argument("--force", action="store_true")
a = ap.parse_args(P.args())
plan = P.load(a.plan)
shot = next((s for s in plan["shots"] if s["name"] == a.shot), None) or sys.exit(f"No shot '{a.shot}'")
S, D = bpy.context.scene, bpy.data


def projected(name, plates):
    """Emission material showing the plates from where they were taken.
    The first plate covers everything. Later ones sit on top, with a soft edge."""
    m = D.materials.new(name)
    m.use_nodes = True
    t = m.node_tree
    t.nodes.clear()
    new, link = t.nodes.new, t.links.new

    def math(op, *vals):
        q = new("ShaderNodeMath")
        q.operation = op
        for i, v in enumerate(vals):
            if isinstance(v, (int, float)):
                q.inputs[i].default_value = v
            else:
                link(v, q.inputs[i])
        return q.outputs[0]

    colour = None
    for pn in plates:
        p = P.plate(plan, pn)
        cam = P.camera(p["camera"])
        M = P.lens_matrix(cam, p["size"])
        tc = new("ShaderNodeTexCoord")
        tc.object = cam
        xyz = new("ShaderNodeSeparateXYZ")
        link(tc.outputs["Object"], xyz.inputs[0])
        depth = math("MULTIPLY", xyz.outputs[2], -1.0)
        u = math("MULTIPLY_ADD", math("DIVIDE", xyz.outputs[0], depth), M[0][0] / 2, .5 - M[0][2] / 2)
        v = math("MULTIPLY_ADD", math("DIVIDE", xyz.outputs[1], depth), M[1][1] / 2, .5 - M[1][2] / 2)
        uv = new("ShaderNodeCombineXYZ")
        link(u, uv.inputs[0])
        link(v, uv.inputs[1])
        img = new("ShaderNodeTexImage")
        img.image = D.images.load(os.path.join(plan["plate_dir"], pn + ".exr"), check_existing=True)
        img.extension, img.interpolation = "EXTEND", "Cubic"
        link(uv.outputs[0], img.inputs[0])
        if colour is None:
            colour = img.outputs[0]
            continue
        edge = math("MINIMUM", math("MINIMUM", u, math("SUBTRACT", 1.0, u)),
                    math("MINIMUM", v, math("SUBTRACT", 1.0, v)))
        fade = math("DIVIDE", edge, .10)
        fade.node.use_clamp = True
        mix = new("ShaderNodeMix")
        mix.data_type = "RGBA"
        link(fade, mix.inputs[0])
        link(colour, mix.inputs[6])
        link(img.outputs[0], mix.inputs[7])
        colour = mix.outputs[2]
    em = new("ShaderNodeEmission")
    link(colour, em.inputs[0])
    link(em.outputs[0], new("ShaderNodeOutputMaterial").inputs[0])
    m.cycles.emission_sampling = "NONE"
    return m


live = set(P.find(plan["live"]))
keep = set(P.find(shot.get("keep_material")))
skip = live | keep
for o in skip:                        # these keep their own materials, so they need their own mesh
    if o.data and getattr(o.data, "users", 1) > 1 and hasattr(o.data, "materials"):
        o.data = o.data.copy()
for group, plates in shot["layers"].items():
    mat = projected("Plate_" + group, plates)
    for o in P.find([group]):
        if o in skip or not hasattr(o.data, "materials"):
            continue
        if not o.data.materials:
            o.data.materials.append(mat)
        for i in range(len(o.data.materials)):
            o.data.materials[i] = mat
P.hide(P.find(shot.get("hide")))
for o in live:                        # flat characters glow; they do not light the set
    for m in getattr(o.data, "materials", None) or []:
        if m:
            m.cycles.emission_sampling = "NONE"

S.render.engine = "CYCLES"
C = S.cycles
C.samples, C.use_adaptive_sampling, C.adaptive_threshold = a.samples, True, .05
C.max_bounces, C.diffuse_bounces, C.glossy_bounces = 2, 1, 2     # only live props still react to light
C.transparent_max_bounces = max(C.transparent_max_bounces, 24)   # stacked cut-out parts
C.use_denoising = True
C.denoising_input_passes, C.denoising_prefilter = "RGB", "FAST"
R = S.render
R.resolution_x, R.resolution_y = plan["size"]
R.resolution_percentage = a.percent
R.image_settings.file_format, R.image_settings.color_mode = "PNG", "RGB"
R.image_settings.color_depth = "8"
S.timeline_markers.clear()
S.camera = P.camera(shot["camera"])
out = plan["frame_dir"] + ("" if a.percent == 100 else f"_{a.percent}pct")
os.makedirs(out, exist_ok=True)
first, last, step = a.range or (shot["start"], shot["end"], 1)
t0, done = time.time(), 0
for f in range(first, last + 1, step):
    path = os.path.join(out, f"{f:04d}.png")
    if os.path.exists(path) and not a.force:
        continue
    S.frame_set(f)
    tmp = os.path.join(out, f"part_{shot['name']}.png")
    R.filepath = tmp
    bpy.ops.render.render(write_still=True)
    os.replace(tmp, path)
    done += 1
print("SHOT", shot["name"], done, "new frames,", round((time.time() - t0) / max(done, 1), 1), "s each", flush=True)
