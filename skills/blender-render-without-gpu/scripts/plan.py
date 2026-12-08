"""Shared helpers: read the plan file and find things in the open .blend."""
import json, os, sys
import bpy


def args():
    """Arguments after the bare -- on Blender's command line."""
    return sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def load(path):
    path = os.path.abspath(path)
    with open(path) as f:
        plan = json.load(f)
    root = os.path.dirname(path)
    plan["plate_dir"] = os.path.join(root, plan.get("plate_dir", "plates"))
    plan["frame_dir"] = os.path.join(root, plan.get("frame_dir", "frames"))
    plan.setdefault("live", [])
    plan.setdefault("size", [1080, 1920])
    return plan


def find(names):
    """Every object in the named collections, plus objects named directly."""
    out = []
    for n in names or []:
        if n in bpy.data.collections:
            out += list(bpy.data.collections[n].all_objects)
        elif n in bpy.data.objects:
            out.append(bpy.data.objects[n])
        else:
            sys.exit(f"Plan names '{n}', which is neither a collection nor an object in this file")
    return list(dict.fromkeys(out))


def camera(name):
    o = bpy.data.objects.get(name)
    if not o or o.type != "CAMERA":
        sys.exit(f"No camera called '{name}'")
    if o.data.type != "PERSP":
        sys.exit(f"Camera '{name}' must be a perspective camera")
    return o


def plate(plan, name):
    for p in plan["plates"]:
        if p["name"] == name:
            return p
    sys.exit(f"No plate called '{name}' in the plan")


def lens_matrix(cam, size):
    """Camera projection for a plate size. Covers sensor fit and lens shift."""
    dg = bpy.context.evaluated_depsgraph_get()
    return cam.calc_matrix_camera(dg, x=size[0], y=size[1])


def hide(objects):
    """Hide from the render for good, even when hiding is animated."""
    for o in objects:
        o.animation_data_clear()
        o.hide_render = True
        o.hide_viewport = True
