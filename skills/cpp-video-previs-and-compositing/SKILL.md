---
name: cpp-video-previs-and-compositing
description: Plan a moving shot with a rough C++ animation, guide a video render with motion and visual references, then composite tracked objects, lights and depth layers into the chosen take. Use for cinematic video tests, floating props, frozen backgrounds, selective repairs and matched before/after exports.
---

# Direct the motion, then finish the shot in C++

Use the cheapest stage that can fix the issue. For an existing usable take, start at step 4. Keep the original intact.

## Works with

Any model or person that can read files and run local commands. Visual review needs an image viewer and motion review needs playback. Hand off exact frames and time ranges for human review where sight or hearing is unavailable. No language model, provider account or network is required by the example. It uses a C++17 compiler targeting WebAssembly, Node.js and FFmpeg with ffprobe. Blender is optional for custom views and required to build the supplied example prop.

## Workflow

1. **Define the reveal.** Write one sentence about what changes. Set delivery size, rate, exact frame count, aspect, budget and sound. Mark where each subject enters, crosses, disappears and returns. List the details that must stay fixed. Use the [shot worksheet](references/shot.md) for an example and a reusable brief.
2. **Block the motion.** Draw silhouettes on one clock. Separate camera motion, actor motion and moving covers such as doors. Test opening, hold, transition and payoff at phone size. Fix early reveals, wrong scale and impossible paths here. The [local walkthrough](references/run.md) includes a C++ rough and a finished insert demo.
3. **Produce a clean take.** Keep a silent motion guide, a look reference and an optional exact start frame separate. Verify which combinations the chosen renderer accepts. Use a local render, supplied footage or an authorized generation. Confirm rights, upload scope and exact spend before a paid or remote job. Keep settings and the returned raw take. Compare controlled variants on the same frame clock, with the same sound. Judge the shot on its own merits.
4. **Measure the returned footage.** Check dimensions, timestamps, rotation, frame count, colour and audio. Remeasure contact, scale, perspective and event frames on this take. A generated camera may diverge from the guide. Map local coordinates back to the full image. Treat a cut as a new track.
5. **Composite once from the cleanest source.** Follow the [tracking and depth recipes](references/finishing.md). Seat the prop at its real mount, project distant scenery with the camera, restore foreground objects and match light, haze, grain and blur. Use the supplied C++ code as a starting point. Change the geometry and masks for the actual subject.
6. **Finish the timeline.** Align sound to visible events. Check fades and peaks. Preserve approved sound when timing is unchanged. Deliver the complete requested duration even if the edit only appears halfway through. Keep a clean master and a frame-matched comparison.
7. **Review the export.** Decode the entire file. Inspect full-size contact crops, phone-size frames, real-time playback and slow passes through reveals. Check the first and last frame, track drift, edge shimmer, unintended colour changes, clipping, sync and sound. Ask a fresh viewer what they see before naming the intended effect. Record technical checks, visual observations, unreviewed items and user approval separately.

Hand back editable source, input roles, the track, build settings and outputs. Keep unique originals and expensive source assets. Clear only verified disposable scratch files after playback checks. A render does not authorize a post, a purchase or another take.

## Credits

[Jay E / RoboNuggets’ demonstration](https://www.youtube.com/watch?v=UYVDOcW9WvE) inspired the sequence of rough motion, production and targeted C++ finishing. No reuse licence assumed. The example code, scene and operating notes were written independently. No video, transcript or third-party code is bundled.
