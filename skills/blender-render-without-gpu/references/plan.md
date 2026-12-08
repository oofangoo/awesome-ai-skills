# plan.json

Paths are relative to the plan file. Names are Blender collections or single objects.

```json
{
 "size": [1080, 1920],
 "plate_dir": "plates",
 "frame_dir": "frames",
 "live": ["CHARS", "Ball"],
 "strip_megapixels": 1.0,
 "plates": [
  {"name": "hall_back",  "camera": "Projector1", "size": [1000, 1780], "samples": 32, "frame": 100, "hide_from_camera": ["JAR"]},
  {"name": "hall_front", "camera": "Projector1", "size": [1400, 2480], "samples": 40, "frame": 100}
 ],
 "shots": [
  {"name": "Shot2", "camera": "Shot2", "start": 68, "end": 112,
   "layers": {"HALL": ["hall_back"], "JAR": ["hall_front"]}}
 ]
}
```

| Field | Meaning |
|---|---|
| `live` | Everything that moves or acts. Hidden in plates, rendered in every frame with its own materials |
| `plates[].camera` | A projector: still, perspective. Its depth of field is switched off |
| `plates[].frame` | The frame the set is in the right state, such as doors open |
| `plates[].hide_from_camera` | Not in the picture, but its shadow and bounced light stay |
| `plates[].hide` | Fully gone, with no shadow. For a set piece that moves in this shot only |
| `shots[].layers` | Collection to plates. The first plate must cover all of it. Later ones lie on top with a soft edge, for close detail |
| `shots[].keep_material` | Set pieces that move in this shot only. They stay lit by the lamps and reflect the set |
| `shots[].hide` | Things this shot leaves out, such as whatever stands behind the camera |

Every surface a shot can see must be in one of its layers, in `live` or in `keep_material`.

## Reading the check

| Word | What you will see | Fix |
|---|---|---|
| `outside` | Streaks at the frame edge | Wider projector lens, or aim it nearer the middle of the move |
| `hidden` | A ghost of the thing in front, printed on the wall behind | Separate layer with its own plate, or move the projector nearer the shot camera |
| `no plate` | Surface lit in the old way, noisy or dark | Add its collection to `layers` |

The check marks `outside` above 0.2%. Even 0.4% showed as a streaked corner at full size.

Small `hidden` values are normal where thin things overlap. Whether they matter depends on focus, so look at sample frames.
