---
name: build-cinematic-3d-showcase
description: Build a working cinematic 3D experience for the browser using Three.js, WebGL or an existing real-time renderer. Use for an interactive environment, an object you can orbit in a setting, a camera tour, live light or weather changes, or a publishable browser showcase with optional film and offline exports. Especially useful when the user asks for the quality of Meridian. For a standalone Blender still or a matched visual critique, prefer render-hyperreal-3d.
---

# Build a cinematic 3D showcase

> A tide clock in a disused harbour office. From the doorway its brass dial catches the last sun. Walk up to the scratched glass, then turn the crank and watch the tide line move.

Deliver an original, explorable scene. Let the camera move far enough to reveal what the opening frame hides. Keep the user's engine, art direction and requested formats. Read [the Meridian field notes](references/meridian.md) for a worked example and a different brief that uses the same method.

## 1. Decide what the viewer should notice

- Inspect the actual references. Record whether you saw a still, a clip or a working scene. Pick a scale cue, a material response and an event worth moving the camera for. Check reuse rights before importing anything.
- Choose one main subject, one enclosing space and one action with a visible consequence. If the brief is open, make a choice and build it. Use a foreground edge, a readable silhouette and a distant opening to separate depth. Reserve space for an unobtrusive interface.
- Save three lenses or poses immediately. The opening frame establishes scale. The detail frame exposes craft. A side or high view explains how the parts fit. Choose a test in portrait as well as landscape.

## 2. Finish one view before multiplying detail

1. Work in real units. Set eye height, field of view, clipping planes and permitted travel. Block in the main object, a contact surface and the largest shadow caster. Render in the delivery engine at the intended aspect ratio.
2. Build one convincing assembly from the nearest view. Include returns, pivots, gaps, edge radii and supports. Give moving parts stable local axes. Derive their motion from elapsed seconds so a shot can be repeated. Batch or instance only parts that share transforms and materials.
3. Set a believable texture scale. Distinguish colour from normal, roughness and occlusion data. Place abrasion on edges, water marks at the wet line and growth where it can take root. Vary repeated elements with a stable seed.
4. Follow the [rendering guide](references/rendering.md) to light the scene and choose reflection passes. Check the ungraded direct light, shadow and reflection separately. Add air, lens effects and grain last. Compare the same three views again. Correct the largest visible defect before furnishing the rest of the set.

## 3. Make it rewarding to explore

- Open on the finished scene. Provide direct manipulation, a way back home and an interaction specific to the subject. Preserve mouse, touch and keyboard access. Manual input should stop a tour immediately. Keep audio optional and respect reduced motion.
- Use [the camera and reflection helpers](references/tools.md) where they fit. Inspect the whole transition, especially midpoint occlusions and changes at the edges of the allowed room. Keep the hero readable on narrow screens. An intentional macro crop is fine.
- Let a lighting change affect the sky, key direction, shadow, reflection, practical lights and atmosphere together. Expose only choices that produce visibly different results. A loading image should disappear after the live renderer has drawn successfully.

## 4. Prove and deliver

1. Run [the browser check](references/tools.md#review-a-viewer) or an equivalent test. Inspect the full-resolution frames. Confirm that a real draw follows input, the camera changes parallax, reflections move, the nearest details hold up, and the interface clears the scene. Photograph the worst transition too.
2. Inspect cold start, interaction and sustained motion separately. Record the renderer and device. If slow, cache static work and reduce expensive secondary passes first. State when a mode renders on demand. Keep a usable fallback for unsupported devices.
3. Ship the requested formats using the [delivery checks](references/delivery.md). Serve the production build from a nested path. Verify any offline copy without a connection. Publish only to an authorized destination and repeat the browser check on the live URL.
4. Lead with the experience, then give the shortest useful controls. Name any fixed backdrops, approximate physics, fallback modes or untested devices that affect use. Include editable sources and asset credits where appropriate.

## Credits

Developed from the original [Meridian observatory](https://github.com/oofangoo/Meridian) project. The helpers in this folder are standalone implementations. They include no Meridian artwork or third-party engine code.
