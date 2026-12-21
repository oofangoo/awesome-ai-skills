---
name: pixel-animation-on-painted-backgrounds
description: Make a narrated pixel-art video, minutes long, by animating code-drawn pixel characters in front of painted pixel-art background plates with the pixelfx engine. Covers crisp captions, name cards on the spoken word, a per-plate floor so feet land on the ground, and a floor-check contact sheet. Use for pixel recaps, explainers and stories that need rich scenes and characters that act. Not for AI-generated video clips or 3D sets.
example-prompt: Make a 10-minute pixel-art story recap with painted backgrounds and animated characters, 1080p, English captions, -14 LUFS.
---

# Pixel animation on painted backgrounds

The painted plates give the scenes their richness, and the code gives the acting. A plate stays still, or pans slowly. Code draws the characters on every frame, so they stay on model and move on the exact word of the voice. The weak point is the join: feet on the floor. Check it on every plate.

## Works with

Any AI model, in any agent app that can run commands and read and write files. Steps that say *look* need a model that can open images. If yours cannot, show those pictures to a person and wait for the answer; never guess. Steps that say *listen* need a person, or a model that takes sound. The voice and the plates can come from any tool or person: the files are what counts.

## Before you start

- **Tools:**
  - Node 20+ with [pixelfx](https://github.com/patch-gg/pixelfx) (MIT)
  - Python 3 with Pillow and numpy
  - ffmpeg
  - faster-whisper, for word times
  - a voice: recorded, or a text-to-speech voice marked as temporary
  - an image model or an illustrator, for the plates
- **Prove the look first.** Make one 10-second scene with one plate, two characters and captions before you plan the rest.
- **Read when you get there:**
  - [references/engine.md](references/engine.md) before the first scene: project layout, floor table, captions, effects, and what the scripts expect from your `main.mjs`
  - [references/characters.md](references/characters.md) before you draw anyone
  - [references/plates.md](references/plates.md) to brief the backgrounds
  - [references/vertical.md](references/vertical.md) when the film also needs vertical Shorts

## Steps

1. **Write the script as rows.** One row per voice line: id, text, scene name, plate ID and an optional on-screen label. Each claim gets a source you opened. Credit an opinion to the person who gave it, not to the magazine that printed it.
2. **Record the voice, then build the timeline.**
   - Try each invented or foreign name on its own first. If the voice gets it wrong, respell it for the voice only. The captions keep the real spelling.
   - Make each take, then run `python scripts/check_words.py script.json take.mp3`. Listen to every line it prints and redo the ones that are wrong.
   - Write `out/timeline.json` with each line's text, start and end, its word times, its caption chunks, and the chapter cards. Caption chunks are at most 7 words, split at punctuation.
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
6. **Draw the characters in code, and approve them before any scene.** Original designs only. [references/characters.md](references/characters.md) has the method.
   - Copy `scripts/figure_rig.mjs` and `scripts/cast_starter.mjs` into `pix/`. One table row makes one character.
   - Run `node scripts/cast_sheet.mjs --cast pix/cast.mjs`. It draws every character, pose and mood on one sheet. Fix faces, hair and outfits there.
   - Every figure goes through one helper, `P()`, which stands it on the current plate's floor. Props that stand with the cast use `fy()`.
7. **Plan the pictures, then write the scenes.**
   - Storyboard first: about four rough frames per voice line, each tied to a word. The picture changes 2–4 times per line, on the word that causes it.
   - Plan the first 25 seconds shot by shot, with something new every 2–3 seconds. The first picture is up from frame one, with no fade-in.
   - Write each scene as a function of local time. It draws its plate, then the cast, then effects.
   - Name cards and actions take their timing from the word times with `cue()`. A card fades in from 0.2 s before the name is said.
   - Use a seeded `rand`, never `Math.random`, so renders split into parts still match.
8. **Check frames before you render.**
   - `node pix/main.mjs --png <t> …` makes key stills.
   - `node scripts/smoke.mjs --main pix/main.mjs` draws every line at 5 points. It names each scene that crashes and each frame that changes with the drawing order.
   - `node scripts/floorsheet.mjs --main pix/main.mjs --art bg --out out/fs/floor` makes one frame per line and plate that has people, labelled with time, plate and scene.
   - Look at every tile:
     - feet on the floor
     - nobody under the captions
     - nobody hidden by another figure
     - faces readable at phone size
     - the first frame of each shot already matches its line
     - labels clear of each other, of the figures and of the frame edge
9. **Render in parts.** `bash scripts/render_parts.sh final.mp4 out/master.wav` renders 4 time ranges at once, joins them and adds the mixed sound. After a fix, render only the part it touches, for example `PARTS="1"`.
10. **Make the caption file** with `python scripts/make_srt.py out/timeline.json final.en.srt`. It reads the same timeline, so the burned-in captions and the uploaded ones match.
11. **Check the export, not the project.**
    - `bash scripts/check_export.sh final.mp4 57.7 110 …` decodes the whole file and prints its size, length, loudness and true peak.
    - It also saves the frames you name. Judge them at phone size.
    - `python scripts/check_words.py out/timeline.json final.mp4` compares the voice in the finished file with every line.

## House rules

- **Pixel grids:** art at 480x270, captions on a 320x180 grid. Both are enlarged with nearest-neighbour scaling to 1920x1080, giving 4 px and 6 px blocks. Never scale smoothly.
- **Caption zone:** captions are upper case, white with a dark outline, at the bottom centre, two rows at most, over a soft dark band so they read on snow and flashes. Native y 228–270 belongs to them: no feet, faces or key props there.
- **Name cards:** each appears within 0.5 s of the name being said, and everyone the voice names gets one.
- **Close-ups:** draw the figure again at 2–3 times the size. Never enlarge a finished sprite.
- **Cuts:** a 3-frame dip (0.12 s) between scenes. The last picture echoes the first, so a replay feels natural.
- **Movement:** plates wider than the frame pan at about 7 px a second; others stay still. Motion comes from the characters and the effects.
- **Lighting:** tint the cast to each plate's mood, such as warm indoors or blue at night.
- **Sound and speed:** 30 fps, -14 LUFS, true peak at or below -1 dBFS.
- **Originality:** no logos, game screenshots, official art or ripped music. Original characters only.

## Checks before you call it done

- Every line of the floor sheet passes: feet on the walkable surface and above y 228, and nobody hidden.
- The full file decodes with no errors and has the planned length, frame size and loudness.
- The caption file and the burned-in captions match, and their cues don't overlap.
- `smoke.mjs` ends with no failing lines, and every frame it lists under ORDER is explained or fixed.
- `check_words.py` was run on the export, and someone listened to each line it printed.
- Every name card lands within 0.5 s of its word, and nobody named is missing one.
- Someone listened to the whole mix. If no one could, say so.
- You say which stage it is at: drafted, rendered, checked or accepted. Posting is a separate decision.

## Known problems

- **One feet line for every plate:** characters floated or stood in walls on most plates, and the owner saw it on the first watch. The fix is the floor table in step 5 and the floor sheet in step 8.
- **Floors in the caption band:** image models compose for the full frame, so floors often sit inside it. Ask for the floor to end by y 215, or lift the plate.
- **Hand-placed y values:** they skip the floor table and land in the captions. Place everything through `P()` or `fy()`.
- **Water plates:** they have no floor to stand on. People standing on the surface look wrong; let them wade.
- **Hidden speakers:** walkers that start at the speaker's x cover the speaker. Start them apart.
- **The pixel font's comma** looked like a full stop at caption size. Draw a comma with a tail ([references/engine.md](references/engine.md)).
- **Blocky figures without faces:** the owner turned them down. A character needs a face, hair with a clear outline, and one feature that is only theirs.
- **Slow openings:** one recap lost almost half its viewers in the first 30 seconds. Hence the shot-by-shot opening in step 7.
- **Stand-ins that stayed:** plain circles, poles and flat grey mist look unfinished beside a painted plate. Give them a real shape, a painted plate, or a dithered mist that drifts.
- **Lighting left over from the last plate:** a shot with no plate takes the tint of whatever was drawn before it, so it can change between render parts. Set the light at the top of `render(t)`. `smoke.mjs` finds these.
- **Cards that cover the actor:** keep long quote cards off the figure who is speaking.

## Results

- **Three story recaps of about 10 minutes,** plus vertical Shorts, made with this method for one owner. The newest takes about 8 ms a frame on a CPU.
- **The first owner review** found the floor problem. The floor table and floor sheet came from it, and the owner then asked for the method to be kept.
- **The smoke test** run on a finished recap: 305 frames, no crashes, 3 frames that changed with the drawing order. All 3 came from leftover lighting; with the light reset, none changed.
- **The word check** on the same recap printed 2 of 61 lines. Both were numbers written another way, not mistakes. With a changed phrase and a missing line planted in a script, it printed exactly those two.
- **Not proven yet:** the starter cast and recorded walks were tested on a cast sheet, not in a finished film.

## Credits

Built on the [pixelfx](https://github.com/patch-gg/pixelfx) engine, MIT, © 2026 Patch and Hugo Duprez. The scripts and references here were written for this skill; pixelfx keeps its own licence and notices.
