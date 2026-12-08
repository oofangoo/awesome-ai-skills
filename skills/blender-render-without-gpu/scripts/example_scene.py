"""A small room with a camera push, to try the two passes on in a few minutes.

blender -b --factory-startup -P example_scene.py -- OUTPUT_DIR
Writes scene.blend and plan.json. The pillar is its own layer, because the push slides it
across the wall; the ball moves, so it is live.
"""
import json, os, sys
import bpy
from mathutils import Vector

out = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
os.makedirs(out, exist_ok=True)
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
S = bpy.context.scene


def coll(n):
    c = bpy.data.collections.get(n)
    if not c:
        c = bpy.data.collections.new(n)
        S.collection.children.link(c)
    return c


def mat(n, rgb, rough=.6):
    m = bpy.data.materials.new(n)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (*rgb, 1), rough
    return m


def put(o, name, group, m):
    for c in list(o.users_collection):
        c.objects.unlink(o)
    coll(group).objects.link(o)
    o.name = name
    o.data.materials.append(m)
    return o


def box(name, size, loc, group, m):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.scale = size
    return put(o, name, group, m)


wood, wall, red = mat("Wood", (.25, .11, .05), .4), mat("Wall", (.55, .42, .28), .9), mat("Red", (.4, .04, .03), .3)
box("Floor", (6, 8, .1), (0, 0, -.05), "SET", wood)
box("Back", (6, .1, 4), (0, 3, 2), "SET", wall)
for i in range(7):
    box(f"Plank{i}", (.08, .06, 4), (-2.4 + i * .8, 2.93, 2), "SET", wood)
box("Pillar", (.3, .3, 4), (.55, .6, 2), "PILLAR", red)
bpy.ops.mesh.primitive_uv_sphere_add(radius=.18, location=(-.3, -.3, 1.4))
bpy.ops.object.shade_smooth()
ball = put(bpy.context.object, "Ball", "LIVE", mat("Ball", (1, .6, .15), .25))
ball.keyframe_insert("location", frame=0)
ball.location.z = .18
ball.keyframe_insert("location", frame=12)
L = bpy.data.lights.new("Key", "AREA")
L.energy, L.size, L.color = 300, 1.2, (1, .8, .55)
k = bpy.data.objects.new("Key", L)
coll("LIGHTS").objects.link(k)
k.location = (-2.5, -1.5, 3.2)
k.rotation_euler = (Vector((.3, 1.5, .8)) - k.location).to_track_quat("-Z", "Y").to_euler()


def cam(name, loc, aim, lens, blur):
    c = bpy.data.cameras.new(name)
    c.lens, c.sensor_fit, c.sensor_height = lens, "VERTICAL", 36
    o = bpy.data.objects.new(name, c)
    coll("CAMS").objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    c.dof.use_dof, c.dof.focus_distance, c.dof.aperture_fstop = blur, 4, 2
    return o


live = cam("Shot1", (-.25, -4.4, 1.3), (0, 1, 1.2), 40, True)
live.keyframe_insert("location", frame=0)
live.location = (.15, -4.0, 1.3)
live.keyframe_insert("location", frame=24)
S.camera = live
cam("Projector1", (-.05, -4.3, 1.3), (0, 1, 1.2), 30, False)
S.frame_start, S.frame_end, S.render.fps = 0, 24, 30
S.render.engine = "CYCLES"
S.view_settings.view_transform = "AgX"
plan = {
    "size": [360, 640], "plate_dir": "plates", "frame_dir": "frames", "live": ["LIVE"],
    "plates": [
        {"name": "back", "camera": "Projector1", "size": [520, 920], "samples": 48, "frame": 0, "hide_from_camera": ["PILLAR"]},
        {"name": "front", "camera": "Projector1", "size": [520, 920], "samples": 48, "frame": 0},
    ],
    "shots": [{"name": "Shot1", "camera": "Shot1", "start": 0, "end": 24,
               "layers": {"SET": ["back"], "PILLAR": ["front"]}}],
}
with open(os.path.join(out, "plan.json"), "w") as f:
    json.dump(plan, f, indent=1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "scene.blend"))
