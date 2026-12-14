"""Render named cameras from a trusted .blend into a fresh proof folder."""
import argparse
import json
import sys
from pathlib import Path

import bpy


def flat(matrix):
    return [float(x) for column in matrix.transposed() for x in column]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("cameras", nargs="+")
    parser.add_argument("--frame", type=int)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    scene = bpy.context.scene
    render = scene.render
    if len(set(args.cameras)) != len(args.cameras):
        parser.error("Repeat each camera name only once")
    for name in args.cameras:
        obj = scene.objects.get(name)
        if obj is None or obj.type != "CAMERA" or obj.data.type not in {"PERSP", "ORTHO"}:
            parser.error(f"Expected a perspective or orthographic camera named {name}")
    if render.use_border or render.use_multiview:
        parser.error("Disable region rendering and multiview for camera comparisons")
    if args.frame is not None:
        scene.frame_set(args.frame)
    root = args.output.resolve()
    root.mkdir(parents=True, exist_ok=False)
    render.image_settings.file_format = "PNG"
    render.image_settings.color_mode = "RGB"
    render.image_settings.color_depth = "8"
    render.use_file_extension = True
    width = render.resolution_x * render.resolution_percentage // 100
    height = render.resolution_y * render.resolution_percentage // 100
    rows = []
    for i, name in enumerate(args.cameras):
        scene.camera = scene.objects[name]
        bpy.context.view_layer.update()
        graph = bpy.context.evaluated_depsgraph_get()
        camera = scene.camera.evaluated_get(graph)
        matrix = camera.calc_matrix_camera(
            graph, x=width, y=height,
            scale_x=render.pixel_aspect_x, scale_y=render.pixel_aspect_y)
        file = f"view-{i:02d}.png"
        rows.append({"name": name, "file": file,
                     "time": scene.frame_current_final * render.fps_base / render.fps,
                     "world": flat(camera.matrix_world), "projection": flat(matrix),
                     "focus": list(camera.get("review_focus", [0.5, 0.5]))})
        render.filepath = str(root / file)
        result = bpy.ops.render.render(write_still=True)
        if "FINISHED" not in result or not (root / file).is_file():
            raise RuntimeError(f"Render failed for {name}")
    (root / "views.json").write_text(json.dumps(rows, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
