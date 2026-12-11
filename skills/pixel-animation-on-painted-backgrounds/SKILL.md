---
name: pixel-animation-on-painted-backgrounds
description: Make a narrated pixel-art video, minutes long, by animating code-drawn pixel characters in front of painted pixel-art background plates with the pixelfx engine. Covers crisp captions, name cards on the spoken word, a per-plate floor so feet land on the ground, and a floor-check contact sheet. Use for pixel recaps, explainers and stories that need rich scenes and characters that act. Not for AI-generated video clips or 3D sets.
example-prompt: Make a 10-minute pixel-art story recap with painted backgrounds and animated characters, 1080p, English captions, -14 LUFS.
---

# Pixel animation on painted backgrounds

The painted plates give the scenes their richness, and the code gives the acting. A plate stays still, or pans slowly. Code draws the characters on every frame, so they stay on model and move on the exact word of the voice. The weak point is the join: feet on the floor. Check it on every plate.

## Before you start

- **Tools:**
  - Node 20+ with [pixelfx](https://github.com/patch-gg/pixelfx) (MIT)
  - Python 3 with Pillow and numpy
  - ffmpeg
  - faster-whisper, for word times
  - a voice: recorded, or a text-to-speech voice marked as temporary
  - an image model or an illustrator, for the plates
- **Prove the look first.** Make one 10-second scene with one plate, two characters and captions before you plan the rest.
- **Read [references/engine.md](references/engine.md) before the first scene.** It covers the project layout, the floor table and what the scripts here expect from your `main.mjs`.

## Steps

1. **Write the script as rows.** One row per voice line: id, text, scene name, plate ID and an optional on-screen label. Each claim gets a source you opened.
2. **Record the voice, then build the timeline.**
   - Make each line, then check it with speech-to-text against the script. Redo any line that matches below about 90%.
   - Write `out/timeline.json` with each line's start and end, its word times, its caption chunks, and the chapter cards. Caption chunks are at most 7 words, split at punctuation.
   - Every later step reads only this file.
3. **Brief the plates.** One plate per place, reused across scenes. Use [references/plates.md](references/plates.md). Each plate is 480x270, or 640x270 for a slow pan, with art only: no text and no people. It has a clear walkable floor that ends above y 215, the light from one side, and one family of colours. Ask for the file at native size as well as the large preview.
4. **Import the plates** with `python scripts/plate_import.py <art dir> bg`. Give each missing plate a stand-in drawn in code in the same colours, so the cut always plays.
5. **Measure each plate's floor.**
   - Run `python scripts/floor_ruler.py bg out/floor`. It draws a y ruler and the caption band on each plate.
   - For every plate with people, write `{ gy, lift, wade }` in the floor table:
     - `gy` is the feet line on the walkable surface, above y 228.
     - Use `lift` when the floor sits only in the caption band: the plate moves up and its last rows are mirrored to fill the gap.
     - Use `wade` when the only floor is water: water is drawn over the legs.
   - Never use one feet line for every plate.
6. **Draw the characters in code.** Original designs only:
   - a head drawn pixel by pixel, body colours, and poses such as stand, walk, run, point and hold
   - shading for form, a rim light from the scene's light side, and a shadow where the feet touch the ground
   - every figure drawn through one helper, `P()`, which stands it on the current plate's floor
   - props that stand with the cast use `fy()`
7. **Write scenes as functions of local time.** A scene draws its plate, then the cast, then effects.
   - Name cards and actions take their timing from the word times with `cue()`. A card fades in from 0.2 s before the name is said.
   - Use a seeded `rand`, never `Math.random`, so renders split into parts still match.
8. **Check frames before you render.**
   - `node pix/main.mjs --png <t> …` makes key stills.
   - Run a smoke test of every line at 5 points.
   - `node scripts/floorsheet.mjs --main pix/main.mjs --art bg --out out/fs/floor` makes one frame per line and plate that has people, labelled with time, plate and scene.
   - Look at every tile:
     - feet on the floor
     - nobody under the captions
     - nobody hidden by another figure
     - faces readable at phone size
9. **Render in parts.** `bash scripts/render_parts.sh final.mp4 out/master.wav` renders 4 time ranges at once, joins them and adds the mixed sound. After a fix, render only the part it touches, for example `PARTS="1"`.
10. **Make the caption file** with `python scripts/make_srt.py out/timeline.json final.en.srt`. It reads the same timeline, so the burned-in captions and the uploaded ones match.
11. **Check the export, not the project.**
    - `bash scripts/check_export.sh final.mp4 57.7 110 …` decodes the whole file and prints its size, length, loudness and true peak.
    - It also saves the frames you name. Judge them at phone size.

## House rules

- **Pixel grids:** art at 480x270, captions on a 320x180 grid. Both are enlarged with nearest-neighbour scaling to 1920x1080, giving 4 px and 6 px blocks. Never scale smoothly.
- **Caption zone:** captions are upper case, white with a dark outline, at the bottom centre, two rows at most. Native y 228–270 belongs to them: no feet, faces or key props there.
- **Name cards:** each appears within 0.5 s of the name being said.
- **Movement:** plates wider than the frame pan at about 7 px a second; others stay still. Motion comes from the characters and the effects.
- **Lighting:** tint the cast to each plate's mood, such as warm indoors or blue at night.
- **Sound and speed:** 30 fps, -14 LUFS, true peak at or below -1 dBFS.
- **Originality:** no logos, game screenshots, official art or ripped music. Original characters only.

## Checks before you call it done

- Every line of the floor sheet passes: feet on the walkable surface and above y 228, and nobody hidden.
- The full file decodes with no errors and has the planned length, frame size and loudness.
- The caption file and the burned-in captions match, and their cues don't overlap.
- Every name card lands within 0.5 s of its word.
- Someone listened to the whole mix. If no one could, say so.
- You say which stage it is at: drafted, rendered, checked or accepted. Posting is a separate decision.

## Known problems

- **One feet line for every plate:** characters floated or stood in walls on most plates, and the owner saw it on the first watch. The fix is the floor table in step 5 and the floor sheet in step 8.
- **Floors in the caption band:** image models compose for the full frame, so floors often sit inside it. Ask for the floor to end by y 215, or lift the plate.
- **Hand-placed y values:** they skip the floor table and land in the captions. Place everything through `P()` or `fy()`.
- **Water plates:** they have no floor to stand on. People standing on the surface look wrong; let them wade.
- **Hidden speakers:** walkers that start at the speaker's x cover the speaker. Start them apart.
- **The pixel font's comma** looked like a full stop at caption size. Draw a comma with a tail.

## Results

- **One 10-minute story recap:**
  - 18 painted plates, 5 stills and 16 coded characters
  - 293 captions, 1920x1080
  - about 3 ms a frame on a CPU, rendered in 4 parts
- **The first owner review** found the floor problem. Version 2 fixed it, checked with a 33-frame floor sheet. Owner acceptance of version 2 is still pending.

## Credits

Built on the [pixelfx](https://github.com/patch-gg/pixelfx) engine, MIT, © 2026 Patch and Hugo Duprez. The scripts and references here were written for this skill; pixelfx keeps its own licence and notices.
