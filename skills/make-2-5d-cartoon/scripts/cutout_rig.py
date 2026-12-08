"""Blender helpers for flat cut-out characters in a 3D set. Written for Blender 5.x.

    import sys; sys.path.insert(0, "path/to/scripts")
    from cutout_rig import rig, keys, swap, show
    R = rig("char/keeper", collection="CHARS", tint=(1, .89, .75))
    keys(R["root"], "location", [(0, (-.5, -2, 0), "CONSTANT")])
    swap(R, "eyes", [(0, "neutral"), (74, "down"), (84, "wide")])
    keys(R["neck"], "rotation_euler", [(79, 0, "BACK", "EASE_OUT"), (88, .12, "CONSTANT")], index=1)
    keys(R["root"], '["lean"]', [(79, 0, "BACK", "EASE_OUT"), (87, .1, "CONSTANT")])

Lean with the root's "lean" (sideways metres per metre of height). Rotating the root lifts one side
of the feet off the floor and pushes the other through it. The character faces the -Y direction. R holds the empties root, neck and face, every part by
name, and the contact shadow. Put the root's origin where the feet touch the floor.
"""
import json, os
import bpy
from bpy_extras import anim_utils


def _plane(name, corners, mat, coll):
    me = bpy.data.meshes.new(name)
    me.from_pydata(corners, [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for loop, c in zip(uv.data, ((0, 0), (1, 0), (1, 1), (0, 1))):
        loop.uv = c
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    coll.objects.link(o)
    # flat art is drawn, not lit: it must not light, shade or reflect in the set
    o.visible_diffuse = o.visible_glossy = o.visible_shadow = False
    return o


def _picture(name, path, tint, strength):
    """Flat colour that ignores the lights; tint and strength match it to the set's key light."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t = m.node_tree
    t.nodes.clear()
    new, link = t.nodes.new, t.links.new
    tex = new("ShaderNodeTexImage")
    tex.image, tex.extension = bpy.data.images.load(path, check_existing=True), "CLIP"
    mul = new("ShaderNodeMix")
    mul.data_type, mul.blend_type = "RGBA", "MULTIPLY"
    mul.inputs[0].default_value = 1
    link(tex.outputs[0], mul.inputs[6])
    mul.inputs[7].default_value = (*tint, 1)
    em, clear, mix = new("ShaderNodeEmission"), new("ShaderNodeBsdfTransparent"), new("ShaderNodeMixShader")
    em.inputs[1].default_value = strength
    link(mul.outputs[2], em.inputs[0])
    link(tex.outputs[1], mix.inputs[0])
    link(clear.outputs[0], mix.inputs[1])
    link(em.outputs[0], mix.inputs[2])
    link(mix.outputs[0], new("ShaderNodeOutputMaterial").inputs[0])
    m.cycles.emission_sampling = "NONE"
    return m


def _shadow():
    m = bpy.data.materials.new("ContactShadow")
    m.use_nodes = True
    t = m.node_tree
    t.nodes.clear()
    new, link = t.nodes.new, t.links.new
    co, mp, gr = new("ShaderNodeTexCoord"), new("ShaderNodeMapping"), new("ShaderNodeTexGradient")
    mp.inputs["Location"].default_value, mp.inputs["Scale"].default_value = (-1, -1, 0), (2, 2, 1)
    gr.gradient_type = "SPHERICAL"
    link(co.outputs["UV"], mp.inputs["Vector"])
    link(mp.outputs[0], gr.inputs[0])
    ramp = new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[1].position, ramp.color_ramp.elements[1].color = .6, (.85, .85, .85, 1)
    link(gr.outputs[0], ramp.inputs[0])
    em, clear, mix = new("ShaderNodeEmission"), new("ShaderNodeBsdfTransparent"), new("ShaderNodeMixShader")
    em.inputs[0].default_value = (.012, .008, .006, 1)
    link(ramp.outputs[0], mix.inputs[0])
    link(clear.outputs[0], mix.inputs[1])
    link(em.outputs[0], mix.inputs[2])
    link(mix.outputs[0], new("ShaderNodeOutputMaterial").inputs[0])
    m.cycles.emission_sampling = "NONE"
    return m


def contact_shadow(name, half_size, collection="CHARS"):
    """Soft dark oval for the floor. Also use it under a moving prop: key its scale with the height."""
    x, y = half_size
    o = _plane(name, [(-x, -y, 0), (x, -y, 0), (x, y, 0), (-x, y, 0)], _shadow(), bpy.data.collections[collection])
    o.location = (0, 0, .012)
    return o


def _drive(owner, path, root, expression, index=-1):
    d = owner.driver_add(path, index).driver if index >= 0 else owner.driver_add(path).driver
    v = d.variables.new()
    v.name, v.targets[0].id, v.targets[0].data_path = "lean", root, '["lean"]'
    d.expression = expression


def _leans(o, root, slant):
    """Slide a part sideways with its height; slant its picture too, so the hem stays flat."""
    _drive(o, "location", root, f"{o.location.x:.5f} + {o.location.z:.5f} * lean", 0)
    if slant:
        o.shape_key_add(name="Basis")
        k = o.shape_key_add(name="lean")
        k.slider_min = -1
        for p in k.data:
            p.co.x += p.co.z
        _drive(k, "value", root, "lean")


def rig(folder, collection="CHARS", tint=(1, 1, 1), strength=1.5):
    folder = os.path.abspath(folder)
    name = os.path.basename(folder)
    with open(os.path.join(folder, "manifest.json")) as f:
        man = json.load(f)
    coll = bpy.data.collections.get(collection)
    if not coll:
        coll = bpy.data.collections.new(collection)
        bpy.context.scene.collection.children.link(coll)
    U, cx, ground = man["units_per_metre"], man["centre"], man["ground"]
    place = lambda x, y: ((x - cx) / U, (ground - y) / U)   # SVG units to metres
    R = {}

    def empty(n, at, parent=None):
        o = bpy.data.objects.new(f"{name}_{n}", None)
        o.empty_display_size = .05
        coll.objects.link(o)
        o.location, o.parent = at, parent
        R[n] = o

    nx, nz = place(*man["neck"])
    empty("root", (0, 0, 0))
    R["root"]["lean"] = 0.0
    empty("neck", (nx, 0, nz), R["root"])
    _leans(R["neck"], R["root"], False)
    empty("face", (0, 0, 0), R["neck"])
    for part, p in man["parts"].items():
        bx0, by0, bx1, by1 = man["boxes"][part]
        px, py = p.get("pivot", man["neck"])
        c = [((x - px) / U, 0, (py - y) / U) for x, y in ((bx0, by1), (bx1, by1), (bx1, by0), (bx0, by0))]
        mat = _picture(f"{name}_{part}", os.path.join(folder, part + ".png"), tint, strength)
        o = _plane(f"{name}_{part}", c, mat, coll)
        parent = p.get("parent", "root")
        x, z = place(px, py)
        if parent != "root":
            x, z = x - nx, z - nz
        o.parent, o.location = R[parent], (x, -.004 * p["layer"], z)
        if parent == "root":
            _leans(o, R["root"], True)
        R[part] = o
    sh = contact_shadow(f"{name}_shadow", man.get("shadow", [.5, .3]), collection)
    sh.parent = R["root"]
    R["shadow"] = sh
    return R


def keys(o, path, ks, index=-1):
    """ks: (frame, value, interpolation[, easing]). The interpolation starts at that key."""
    for k in ks:
        if path.startswith("["):
            o[path[2:-2]] = float(k[1])
        elif index >= 0:
            getattr(o, path)[index] = k[1]
        else:
            setattr(o, path, k[1])
        o.keyframe_insert(path, index=index, frame=k[0])
    ad = o.animation_data
    at = {k[0]: k for k in ks}
    for fc in anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot).fcurves:
        if fc.data_path == path and (index < 0 or fc.array_index == index):
            for kp in fc.keyframe_points:
                k = at.get(round(kp.co.x))
                if k and len(k) > 2:
                    kp.interpolation = k[2]
                    kp.easing = k[3] if len(k) > 3 else "AUTO"


def show(R, part, ks):
    """ks: (frame, visible). Hard switch, no fade."""
    for prop in ("hide_render", "hide_viewport"):
        keys(R[part], prop, [(f, not v, "CONSTANT") for f, v in ks])


def swap(R, kind, ks):
    """ks: (frame, variant). Shows kind_variant and hides its siblings: eyes_wide, mouth_closed."""
    variants = [n for n in R if n.startswith(kind + "_")]
    missing = {f"{kind}_{v}" for _, v in ks} - set(variants)
    if missing:
        raise KeyError(f"No such part: {sorted(missing)}")
    for n in variants:
        show(R, n, [(f, n == f"{kind}_{v}") for f, v in ks])
