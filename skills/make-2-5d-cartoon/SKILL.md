---
name: make-2-5d-cartoon
description: Make a short vertical cartoon with flat drawn characters acting
  inside a lit 3D Blender set, from a sourced script to a checked 1080x1920 file
  with voice, captions and timed sounds. Use for 2.5D shorts, flat characters in
  3D rooms, or true-story explainers acted out by cartoon characters. Not for
  slideshows of stills or AI-generated video clips.
example-prompt: Make a 12-second 2.5D cartoon short about the first earthquake
  detector, with flat characters in a 3D palace hall.
---

# Make a 2.5D cartoon short

Flat characters, real light. The set has depth, worn materials and one clear light. The characters stay drawings. The join between them is what makes the look, so check it at every step.

## Works with

Any AI model, in any agent app that can run commands and read and write files. Steps that say *look* need a model that can open images. If yours cannot, show those pictures to a person and wait for the answer; never guess. Steps that say *listen* need a person, or a model that takes sound.

## Before you start

- **Tools:** Blender 5, ffmpeg, Node with Remotion, Whisper, Python. Optional: a Blender connector for the agent and a sound-effects tool. Sources and licences are in [references/tools.md](references/tools.md).
- **Start with 10 to 15 seconds.** Prove the look before you plan a minute.
- **Time one full-size frame early.** Without a graphics card, use the `blender-render-without-gpu` skill and plan small camera moves.

## Steps

1. **Find the story before the shots.** Read [references/story-design.md](references/story-design.md). Choose one true, concrete event with a question or change at its centre. Write a one-sentence story spine, then a short beat outline: hook/question, context, complication, decisive event or reveal, payoff. Give every beat a cause, consequence, or new understanding; cut background that does not change what the viewer expects. The first line raises the question, the last answers it or changes its meaning. List claims in `sources.md` with links you opened. Separate documented fact from interpretation and legend; cut or qualify what you cannot source.
2. **Voice, then timing.** Record the voice before you animate. The owner's own voice is best; mark a computer voice as temporary. Get word times with Whisper, then run `scripts/captions.py`. Correct its words against the script.
3. **Shot list in frames.** Copy [assets/shotlist.md](assets/shotlist.md). A new shot for each story beat or idea, usually around every 2 seconds. Each row says what changes in the story, why the camera moves, the one thought being acted, and the frame of each physical event. Let the cut land when the meaning changes, not because a timer rang.
4. **Build the set in three passes, and look at a render after each.** Block: plain shapes and final cameras. Light: one main light with a reason, such as a window, and small warm lamps. Dress: materials at real size, wear on the edges, clutter. Do not fix a weak composition with detail.
5. **Build the main prop properly.** It gets the close-up, so give it the most time.
6. **Draw the characters as parts.** Original designs only. Follow [references/characters.md](references/characters.md), starting from [assets/example-character](assets/example-character). Judge `sheet.png` at phone size before rigging.
7. **Act.** Follow [references/acting.md](references/acting.md). Render a still of each key pose and check that the thought reads without sound.
8. **Render sample frames of every shot, then the whole picture.** Fix the samples first.
9. **Assemble** in Remotion with [assets/Episode.tsx](assets/Episode.tsx) and [assets/episode.json](assets/episode.json). Point the project's `registerRoot` at its `Root`. Captions are 1 or 2 words, low in the middle, and cut on the word. Set `captionTop` so they never cover the thing the line is about. Only stressed words pop.
10. **Sound only for things that happen.** Find each file's loud point with `scripts/peaks.sh` and place that on the event's frame. The voice stays on top.
11. **Review the export, not the project.** Run `scripts/review.sh final.mp4 review`. Judge `phone.png` first. Write the three worst problems as: where, what is wrong, what to change, what to keep. Fix those, render only the frames they touch, and look again.
12. **Make a sharing copy if the file is too big to send.** Check the size of `final.mp4`. If it is over the 100 MB attachment limit, encode a copy with `ffmpeg -i final.mp4 -c:v libx264 -crf 22 -preset slow -pix_fmt yuv420p -c:a copy share.mp4`. The picture stays the same at phone size, and copying the audio keeps it unchanged. Keep the full-quality render in the film's `out` folder, and send only the copy. Check the copy's size again before sending; if it is still over the limit, raise the crf in steps of 2 and re-encode.

## House rules

Copy these into the project's instruction file, whatever your agent app calls it (often `AGENTS.md`), with changes for the channel.

- 1080x1920 at 30 frames a second. Render at that size; never crop or enlarge the final.
- Flat colour, thick dark outline, contact shadow under every character.
- One motivated main light, warm small lights, soft background.
- No centred title on a gradient, corner labels, frame borders, fade on everything, or whoosh on every cut.

## Checks before you call it done

- The file is 1080x1920, 30 fps, the planned number of frames, and plays to the end with sound.
- The file you send is under the attachment limit, and the full-quality render still exists in the `out` folder.
- The story reads with the sound off.
- A viewer can state the opening question, the key change, and the payoff after one watch; no shot exists only to decorate a fact.
- Every spoken claim is in `sources.md`.
- No character floats, glows brighter than the set, or appears before its entrance.
- Each hit lands on its frame.
- Someone listened to it. If no one could, say so and ask the owner.
- You say which stage it is at: drafted, rendered, checked or approved. Posting is a separate decision.

## Known problems

- A sound tool can pick something absurd for a plain request. Read what it chose; name the material and action, such as metal and drop.
- A design for a person from a real culture can slide into a stereotype. Check hats, eyes and beards against period sources, and redraw when in doubt.
- Blender 5 stores animation in slots. `cutout_rig.py` handles it; older snippets fail.
- Textured, high-detail looks such as woodcut prints compress poorly and can push the render over the attachment limit. Plan step 12 for them from the start.

## Results

- One finished 12-second short: six shots, three characters, 1080x1920, voice, captions and timed sounds.
- Sample frames caught leaning feet that left the floor, cropped heads and a hand hiding the main prop. The review of the first full export caught captions over the prop and a cropped last shot. Each was fixed by rendering again only the shots it touched.
- It was checked through frames, frame-to-frame change and sound levels. Not proven yet: the sound mix by ear, a longer short, and any audience result. Treat the numbers as starting points.

## Credits

The order of work, house rules and review loop follow an idea in Dumble's article on building a 2.5D motion studio, rewritten here. See [CREDITS.md](https://github.com/oofangoo/awesome-ai-skills/blob/main/CREDITS.md).
