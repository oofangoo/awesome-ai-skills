# What made the observatory work

[Explore Meridian](https://oofangoo.github.io/Meridian/) and use **1**, **3**, **5**. These views answer different questions. How large is the machine? What rewards a closer look? How do the rings move around each other?

## Read the build in this order

| Source | Decision to examine | Check in a new project |
|---|---|---|
| [Orrery](https://github.com/oofangoo/Meridian/blob/v1.0.0/src/orrery.js) | A fixed frame carries independently tilted local axes. Elapsed time drives the globe and rings. | Freeze the clock at a quarter turn. Do bearings, axes and supports still line up? |
| [Hall](https://github.com/oofangoo/Meridian/blob/v1.0.0/src/hall.js) and [garden](https://github.com/oofangoo/Meridian/blob/v1.0.0/src/garden.js) | Repeated ribs make human-scale bays. Clusters of foliage interrupt the grid at ledges, corners and wet edges. | Remove half the props. If the space has no scale, fix the proportions of the main bays. |
| [Materials](https://github.com/oofangoo/Meridian/blob/v1.0.0/src/surface.js) and [map](https://github.com/oofangoo/Meridian/blob/v1.0.0/src/atlas.js) | Engraved markings follow the geometry. Dark oceans, worn gold and stone respond differently to the same light. | Turn the subject under a fixed key. Lettering should stay attached while highlights travel. |
| [Render loop](https://github.com/oofangoo/Meridian/blob/v1.0.0/src/engine.js) | Static shadows, moving shadows, metal reflection probes and a mirrored pool have different update costs. | Pause one pass. Which motion breaks, and how much does that pass cost? |
| [Water](https://github.com/oofangoo/Meridian/blob/v1.0.0/src/elements.js) and [atmosphere](https://github.com/oofangoo/Meridian/blob/v1.0.0/src/post.js) | The pool reflects live geometry. Window shadows shape the light in the air. | Shift sideways and change the light. The reflecting edges and light shafts should follow the same room. |
| [Viewer](https://github.com/oofangoo/Meridian/blob/v1.0.0/src/main.js) | The camera can orbit, move independently and play a tour. A tap on the water has a world-space position. | Interrupt a tour, resize, reset, then trigger the effect from two angles. |

## Reconstruct a shot

The hall uses metres and Y up. Put the globe centre near 5 m with a globe radius of 1.89 m. The entrance eye sits at (2.4, 1.5, 14.45), aimed at (0, 3.37, 0) with a 51° vertical field of view. The lower target leaves room for the pool. Move the eye to (−4.45, 5.71, 4.64), look at (0, 4.91, 0) and use 43° to inspect the dial. Match those relationships to your subject's scale.

The early shot had too much golden haze. Moving closer made the window compete with the globe. Lowering the eye, shifting to the side, reducing scattered light and letting the pool occupy the lower frame resolved more than adding detail. A later glass bug turned highlights white. Edge darkening expected 0–1 panel UVs but received randomly offset tile coordinates. The fix belonged in the mapping and the shader's range check.

## Transfer the method to another subject

For a coastal radio room, put a motor-driven tuning drum on a stone desk. Establish damp window light and a ship silhouette. A close view should reveal a knurled edge, dust trapped under glass and the line where the cabinet opens. Turning the dial moves the mechanism and changes the tone. The side view reveals a belt behind a cutout. A passing lighthouse beam changes the desk shadow and glass reflection together.

Here the important secondary view is the glass over the dial. Use a small environment probe, a curved transparent shell and real spacing above the needle. A planar pool, ornate brass rings and airborne pollen would solve unrelated problems. Choose the optical effect that helps explain this subject.
