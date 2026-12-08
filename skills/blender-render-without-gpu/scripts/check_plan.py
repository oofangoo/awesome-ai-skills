"""Before any long render: can the plates cover what each shot's camera sees?

blender -b scene.blend --python-exit-code 3 -P check_plan.py -- plan.json [shot ...]

Fires a grid of rays from the live camera at the first, middle and last frame of each shot.
  outside  = seen by the shot but not inside its plate: the plate's edge colour is stretched
  hidden   = the plate's camera could not see that spot: a nearer object's picture lands on it
  no plate = the surface is in none of the shot's layers: it renders black or unlit
It ignores blur, glass and cut-out transparency, so look at real sample frames as well.
"""
import os, sys
import bpy
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plan as P

a = P.args()
plan = P.load(a[0])
S = bpy.context.scene
NX, NY = 27, 48
live = P.find(plan["live"])
P.hide(live)
S.timeline_markers.clear()
S.render.resolution_x, S.render.resolution_y = plan["size"]


def cast(dg, origin, direction, ignore):
    """Nearest hit on an object outside `ignore`."""
    start = origin
    for _ in range(40):
        ok, loc, _n, _i, ob, _m = S.ray_cast(dg, start, direction)
        if not ok:
            return None, None
        if ob.original not in ignore:
            return loc, ob.original
        start = loc + direction * 1e-4
    return None, None


bad = False
for shot in plan["shots"]:
    if a[1:] and shot["name"] not in a[1:]:
        continue
    cam = P.camera(shot["camera"])
    layer = {}
    for group, plates in shot["layers"].items():
        for o in P.find([group]):
            layer[o] = plates
    gone = set(P.find(shot.get("hide")))
    kept = set(P.find(shot.get("keep_material")))
    for f in sorted({shot["start"], (shot["start"] + shot["end"]) // 2, shot["end"]}):
        S.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        M = P.lens_matrix(cam, plan["size"])
        mw = cam.matrix_world.copy()
        n = dict(seen=0, outside=0, hidden=0, none=0)
        for i in range(NX):
            for j in range(NY):
                x = ((i + .5) / NX * 2 - 1 + M[0][2]) / M[0][0]
                y = ((j + .5) / NY * 2 - 1 + M[1][2]) / M[1][1]
                d = (mw.to_3x3() @ Vector((x, y, -1))).normalized()
                loc, ob = cast(dg, mw.translation, d, gone)
                if ob is None or ob in kept:
                    continue
                n["seen"] += 1
                if ob not in layer:
                    n["none"] += 1
                    continue
                inside = clear = False
                for pn in layer[ob]:
                    p = P.plate(plan, pn)
                    pc = P.camera(p["camera"])
                    PM = P.lens_matrix(pc, p["size"])
                    q = pc.matrix_world.inverted() @ loc
                    if q.z >= 0:
                        continue
                    u = .5 + (PM[0][0] * q.x / -q.z - PM[0][2]) / 2
                    v = .5 + (PM[1][1] * q.y / -q.z - PM[1][2]) / 2
                    if not (0 <= u <= 1 and 0 <= v <= 1):
                        continue
                    inside = True
                    o0 = pc.matrix_world.translation
                    ray = loc - o0
                    unseen = set(P.find(p.get("hide_from_camera"))) | set(P.find(p.get("hide")))
                    hit, _o = cast(dg, o0, ray.normalized(), unseen)
                    if hit is not None and (hit - o0).length > ray.length * .99 - .01:
                        clear = True
                        break
                n["outside"] += not inside
                n["hidden"] += inside and not clear
        k = 100 / max(n["seen"], 1)
        flag = n["outside"] * k > .2 or n["hidden"] * k > 3 or n["none"] * k > .5
        bad |= flag
        print(f"CHECK {shot['name']} frame {f}: outside {n['outside']*k:.1f}%  hidden {n['hidden']*k:.1f}%"
              f"  no plate {n['none']*k:.1f}%  {'LOOK' if flag else 'ok'}", flush=True)
print("CHECK RESULT", "some shots need a look" if bad else "all covered", flush=True)
