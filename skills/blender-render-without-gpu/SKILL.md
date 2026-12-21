---
name: blender-render-without-gpu
description: Render a Blender shot in minutes or hours instead of a day on a computer without a graphics card. Light and render the set once as still plates, project them back on the geometry, then render only the camera move, blur, characters and moving props. Use when a Cycles animation is too slow on a CPU server or laptop, the set does not change during the shot, and the camera moves only a little.
example-prompt: This 12-second Blender scene takes three minutes a frame on my server. Get it rendered tonight without a graphics card.
---

# Render Blender animation without a graphics card

## Works with

Any AI model, in any agent app that can run commands and read and write files. Steps that say *look* need a model that can open images. If yours cannot, show those pictures to a person and wait for the answer; never guess.

## Use this when

- Frames take a minute or more on the CPU, and there are hundreds.
- The set and its lights stay still during a shot. Doors may move between shots.
- Each camera move is small: a push, a tilt, a short slide.

Do not use it when lights flicker or move, when the camera travels through the room or around an object, or when the main subject is glass or a mirror. Render those shots directly, make them shorter, or use a computer with a graphics card.

## How it works

1. **Plates.** Each set is lit and rendered once, sharp and slightly wider than the shot, from a still "projector" camera.
2. **Frames.** The plates are projected back on the same geometry as glowing paint. The set needs no lighting work any more, so a frame needs few samples. Parallax, depth of field, characters and moving props are real.

## Steps

1. **Time it first.** Render one full-size frame directly. Multiply by the number of frames. If that is acceptable, stop here: direct is simpler. On a computer without a graphics card, test Cycles against EEVEE before assuming EEVEE is faster: without one it runs on software drawing and can be slower.
2. **Sort the scene into collections:** the set, each thing that stands well in front of it, and everything that moves (`live`).
3. **Add one projector camera per set-up.** Put it in the middle of the shot's camera path, with a wider lens, so it sees all the shot will see. Shots with nearly the same view share one.
4. **Write `plan.json`.** Every field is in [references/plan.md](references/plan.md). Give a thing in front its own plate, and a second plate of the set with that thing in `hide_from_camera`, so there is clean wall behind it.
5. **Check the plan. It takes seconds and saves hours.**
   `blender -b scene.blend --python-exit-code 3 -P scripts/check_plan.py -- plan.json`
   Fix every line marked `LOOK`: widen or move the projector, or split a layer.
6. **Render the plates** in the background:
   `scripts/run.sh plates.log scene.blend scripts/plates.py plan.json`
7. **Render three sample frames of every shot** (first, middle, last) at full size and look at them:
   `scripts/run.sh frames.log scene.blend scripts/frames.py plan.json Shot1 --range 0 60 30`
   Compare one with a direct render of the same frame.
8. **Render the rest** by leaving out `--range`. Finished frames are skipped, so a stop costs one frame.
9. **Encode** with every frame a key frame, so an editor can seek in it:
   `ffmpeg -framerate 30 -start_number 0 -i frames/%04d.png -c:v libx264 -crf 12 -g 1 -pix_fmt yuv420p picture.mp4`

Try it first on the small room: `blender -b --factory-startup -P scripts/example_scene.py -- test`, then steps 5 to 7 with `test/scene.blend` and `test/plan.json`.

## Rules that save a night

- **One Blender job at a time.** Two jobs on a small server share the same cores and can run out of memory together.
- **Large plates fail at the end, not the start.** Here a 3.6-megapixel plate stopped and restarted near its end, probably for lack of memory. `plates.py` renders strips and joins them, and the same plate then finished. Lower `strip_megapixels` if a job is still killed.
- **Changing the set, the lights or a projector makes its plates wrong.** Delete those plates. Changing the acting, the shot camera or the blur does not.
- **Plate size:** plate height × (projector lens ÷ shot lens) is the number of real pixels behind a full frame. Aim for 70% of the frame height or more in focus.
- **A big pull-back** needs two plates on one layer: a wide one, then a close one on top. Mix a lens zoom with a short move.
- **Stop jobs by process number.** A name pattern can match your own shell.

## Checks before you call it done

- `check_plan.py` ends with `all covered`, or you have looked at each exception at full size.
- No smeared edges beside things in front, on the first and last frame of every shot.
- Moving props have a contact shadow and belong in the light.
- The number of frame files equals the number of frames in the plan, with no gap.
- You watched the shot moving. Sliding texture does not show in a still.

## Known problems

- Live things cast no shadow on the set, and shiny floors do not reflect them. Add a contact shadow. The `make-2-5d-cartoon` skill has one in `cutout_rig.py`.
- Highlights on shiny surfaces are fixed in the plate. They do not slide as the camera moves.
- Geometry that shares one mesh between two layers gets the last layer's plate. Make it single-user first.
- Objects created by instancing are not covered. Make them real.

## Results

- Small test room, 360x640: the projected frames matched direct renders of the same frames by eye, at about 3 seconds each.
- A detailed hall, 1080x1920, 4 processor cores, no graphics card: a 12-second short of six shots. Seven plates took 57 minutes, and 344 frames took 76 minutes, about 13 seconds each. Direct rendering was estimated at 150 to 190 seconds a frame from smaller stills, or 15 hours or more.
- `check_plan.py` covered six shots in 15 seconds and caught a projector that was too narrow and a last frame that looked past its plate.
- A pull-back from a close plate to a wide one showed no seam, and the change from frame to frame was smooth. Not proven yet: long camera moves and other scenes.

## Credits

Camera projection is a long-standing visual effects method. These scripts were written here. See [CREDITS.md](https://github.com/oofangoo/awesome-ai-skills/blob/main/CREDITS.md).
