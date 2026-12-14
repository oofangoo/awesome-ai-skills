---
name: render-hyperreal-3d
description: Build or improve photorealistic 3D renders, miniatures, product shots and interactive Three.js scenes. Use for Blender or Cycles work, low-poly or plastic-looking results, realistic materials, light, water, and matched before-and-after render reviews. Use when the deliverable needs actual 3D geometry or evidence from a 3D renderer.
---

# Render a scene that holds up close

> Build a miniature riverside temple. I want to see glazed porcelain at full zoom, the whole skyline from the river and the ferry wake moving around the pilings.

## Start with the evidence

1. Identify the deliverable, renderer, closest allowed view, final dimensions, movement and hardware constraints. Keep the user's existing stack when practical. Use a path-traced still for a still-image brief, a live renderer for an orbitable scene. Label any offline reference clearly.
2. Pick a wide view for scale, a close view of the most recognizable feature and an oblique view that exposes thickness. For motion, add the fastest turn or busiest frame. When revising, save the original cameras, lens, output size, time and random seeds before editing.
3. Read a wide and a detail reference. Mark three things visible in them that the current render misses. For a specific place, distinguish measured features from interpretation. Record sources, reuse rights and omissions. Treat reference code as reading material until its licence and safety are clear.

## Build one convincing part first

1. Set real units, proportions and the main camera. Model one representative area to final quality. Inspect a neutral diffuse render under light from the side. Fix silhouettes, wall thickness, contact points, missing backs and sharp edges before expanding the scene.
2. Spend detail where it changes the image. Model anything that changes the outline, casts a separate shadow or reveals a gap when the viewer moves. Use displacement or shallow relief for raised carving, normal maps for fine tool marks, and colour for flat paint. Estimate the width of a detail on screen with the [production notes](references/production.md).
3. Give each surface a physical response. Check texture scale, UV seams, roughness, normal direction and highlight width under a moving light. Place wear where water, hands or feet would cause it. Instance finished components, then vary the spacing, age and orientation for a reason.
4. Match the light direction in the sky, on the ground and in reflections. Establish exposure with a pale surface and a shaded recess in the same frame. Keep lighting and reflection mixes linear. Apply the display transform once. Add haze, lens blur and bloom only after inspecting a sharp version.
5. Follow the [lighting and water tests](references/light-and-water.md) for reflections, wet surfaces, moving boats or a change of daylight. Preserve the close view when optimizing. Measure the time to first image, interaction speed and export size on the delivery device when available.

## Review and deliver

1. Capture the real result using the [camera review workflow](references/review.md). Inspect each full view at display size and the selected detail at native resolution. Compare like camera records. Keep a second, ungraded check when diagnosing a lighting or lens change.
2. Name the three most visible defects. Fix the highest-impact one, render the same views again and check for regressions. If feedback says “still low poly”, show the edge, recess or material that changed. A polygon count cannot establish visual improvement.
3. For an interactive project, orbit to both limits, zoom in, resize and reset. Check transitions for holes, sliding reflections, shimmering and frozen fallback images. For a still or film, inspect the final encoded file. Open the packaged deliverable in a clean location and verify that its assets resolve.
4. Return the requested output, the editable source when appropriate and a matched comparison for revisions. Say which views were tested, what is approximate and what remains unverified. If the scene uses a panorama, fixed camera projection or image-based relief, explain its viewing limits.

## Credits

Adapt the lighting and reflection checks from an independent study of [Tokyo Platform](https://github.com/norio/tokyo-platform) by norio, MIT. The examples and scripts here are original. No third-party scene assets are bundled.
