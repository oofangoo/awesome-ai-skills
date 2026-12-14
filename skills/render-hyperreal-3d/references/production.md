# Production notes

## Decide what to model

At the closest camera, estimate projected height in pixels for a small front-facing feature at view depth z.

```text
feature_px ≈ image_height_px × feature_height / (2 × z × tan(vertical_fov / 2))
```

Use the same units for height and depth. Convert degrees to radians when the math library expects radians. For orthographic cameras use the fraction of the vertical span instead. A 10 cm lip 4 m away at 1080 px and a 40° vertical lens covers about 37 px. Model its return and bevel. At 200 m the same lip covers less than a pixel. Fold it into a filtered map unless the silhouette or highlight still needs it. Validate angled or foreshortened surfaces on screen.

| Visible failure | Inspect first | Change and retest |
|---|---|---|
| Toys or boxes | Side view in plain grey | Add thickness, joints, seams and rounded edges at real scale. Check the highlight along the contour. |
| Printed-on ornament | Three-quarter view with side light | Separate the frame, recess and carved surfaces. Check occlusion and parallax. |
| Plastic stone or wood | Highlight moving across the grain | Keep the base dielectric. Vary roughness, polish contacted areas and reduce uniform noise. |
| Dirty, unreadable texture | UV grid and native crop | Correct stretch and texel density. Reduce baked shadow in base colour. Add anisotropic filtering on grazing surfaces. |
| Repeated city blocks | Wide view and street level | Break the lot rhythm. Add roof services, entrances, drainage, small signage and varied tree crowns. Hide repetition with meaningful changes in use. |
| Floating furniture | Feet and floor under diffuse light | Seat the feet, check shadow bias and restore contact shadows. Use room-scale bounce. |

## Choose a production route

**Blender still or film.** Apply scale before adjusting bevel widths. Check face normals and smoothing in a clay pass. Use a large source for broad reflections and a smaller key for shape. In Cycles compare a noisy sample with the denoised frame at full size. Raise samples where detail swims. Test adjacent frames for temporal instability. Keep a scene-linear master when grading.

**Interactive Three.js.** Export UVs, normals, tangents where needed and material assignments. Mark colour textures as sRGB. Treat roughness, metalness, normals and occlusion as data. Check glTF scale and the normal map's Y direction. Bake indirect light only on static geometry when the key is live. Keep moving shadows and view-dependent highlights out of the bake. Batch or instance repeated parts. Keep a shadow-casting proxy where needed. Test level changes while moving through the closest view.

**Miniature architecture.** On the Bangkok example, the strongest change was replacing a tapering placeholder with an inset three-headed elephant group flanked by molded columns. Build a recess, curved volumes, separate tusk profiles and a projecting sill. Give repeated guardians their own silhouette and shadow. Map the ceramic artwork once across each figure. Check that bells have hooks. Reserve a panorama for distant skyline elements whose lack of parallax stays hidden.

**Product example.** For a brushed steel kettle, set the handle clearance and lid gap first. Place a long white card and a narrow dark card so the brushed shell reflects a continuous gradient. Verify curvature around the spout from an oblique angle. Zoom into the lid seam for missing thickness, then turn off depth of field and inspect the join beneath the handle.

## Deliver a local web build

For offline use, bundle the renderer, shaders, meshes, maps, decoder code and licences. Avoid network imports. Serve the source through a local HTTP server for development. Reopen the actual distribution from a clean directory with network access off. Where local-file loading blocks module or asset requests, inline the dependencies or document the required server. Offer a ZIP with a clear entry point if the host cannot serve HTML directly. Verify the extracted copy.
