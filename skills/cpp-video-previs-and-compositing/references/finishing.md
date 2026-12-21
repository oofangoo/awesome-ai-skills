# Finishing a moving shot

Use these recipes to adapt [shot.cpp](../scripts/shot.cpp). The sample already demonstrates the mount, projected depth bands, door mask, haze and shadow. Tracking is manual. The repairs below are decisions and formulas for a new plate.

## 1. Measure three independent motions

1. **Object.** Choose two persistent landmarks, for example the nose and eye. Measure their separation L and orientation. Choose a third point at the mount and a short tangent along its contact surface. A vehicle roof, animal spine and swaying tail can have different angles.
2. **Camera.** Follow static landmarks across the shot. A nearby post, mid-distance rock and distant skyline tell you how scale changes with depth. A moving door edge is useful for occlusion but unreliable for camera travel.
3. **Cover.** Trace objects that pass in front, including fingers, fins, spray and both sides of an opening. Store an opacity mask for each when straight bounds are insufficient.

On a 24 fps take try one sample every 6–8 frames. Add neighbours at a turn or crossing. A half-resolution frame cropped by 34 pixels at the top **after** resizing maps back to (2x, 2y + 68). Reverse transforms in the opposite order if cropped first.

For a point P and mount M use local coordinates R(−angle) × (P − M) / L. Anchor the insert's contact pixel to the origin. After interpolation draw a cross at the predicted contact and overlay the actual seam at full size. Measure the error perpendicular to that seam. A growing gap means the scale or rotation is wrong. A one-frame jump calls for another sample. A persistent offset suggests a crop or pivot error. Inspect frames between keys. Ease a stop only where the footage actually slows.

## 2. Make a prop feel attached

- Seat hardware around an existing bolt, mast or roof lip. Reduce its height before increasing brightness. A scanner beam starts at the emitter's optical tip each frame. Track its target separately. Fade both beam and impact when the sight line closes.
- For a flexible carrier, project a rigid cabin at the local tangent. Shape a soft contact pad along the back and let the straps curve with the body. Keep the eye, flipper and dorsal outline readable. A row of warm windows with small seated silhouettes can explain the purpose better than more mechanical parts.
- Render views around the same fixed pivot. Blend adjacent angles in premultiplied alpha, where RGB is multiplied by opacity before filtering. Sample at subpixel positions. If the rotation is too large for interpolation, render the actual pose per frame.
- Darken the narrow contact seam on the host surface, add a wider softer shadow and return a little reflected light to the mount. Inherit water colour, light direction and edge softness. Suppress lights that clip. Match motion blur to the footage. Keep grain subtle and temporally stable.

## 3. Move distant scenery with the camera

Build the clean background without the foreground actor. For moderate forward travel, divide it into distant silhouettes, the main feature and nearer terraces. Sample each layer backwards from screen coordinates. For each layer use the following approximation.

```text
delta = screenPoint - expansionCentre - measuredPan
texturePoint = pivot + delta * (1 - depthFactor * travel) / (baseScale * focalChange)
```

Start travel at zero and finish at one. Use smaller depth factors for farther layers. Try 0.12, 0.23 and 0.32 as starting guesses. Keep the numerator positive. Zoom affects every layer. Pure camera rotation calls for shared rotation without invented sideways parallax. Large orbits, hidden surfaces coming into view and strong perspective changes call for real geometry or a tracked camera solve.

To push a port into the distance, shrink its anchor tower relative to the near rim, reveal more empty water, soften fine detail, reduce warm contrast and retain a few pin lights. Fade the base into terrain along an irregular contour. Preserve near rock and fish masks. Check that the tower moves less than the rim and never stays pinned to the screen during the push. Test the far layer alone and with all foreground masks restored.

## 4. Repair a colour or add a travelling effect

- Intersect a moving region with a paint selection. For warm enamel try red minus green, then exclude similar amber objects, windows and white highlights. Preserve luminance changes and wear. Compare the change mask against protected areas before compression. A sudden jump in changed pixels deserves a frame check.
- Move a pulse along sampled surface points in local coordinates. Modulate existing bright flecks, add restrained spill on nearby hardware, then restore the particles in front. Stop the effect where the surface disappears. Seed noise deterministically so a partial rerender matches a complete run.
- Composite far to near. Restore only the foreground that truly belongs in front of each layer. A single universal holdout can erase a cabin or paint over a fish. Inspect the frame before, at and after every reveal.

## 5. Sound and decision

Spot the actual signal, latch, opening and pass-by on the chosen take. Build separate ambience, mechanical cues, music and subject sounds where needed. Leave room for the reveal. Check loudness and true peak against the delivery brief and audition fades, dialogue and transients. Keep comparison audio identical for a visual test. Report any missing listening or playback check.

Keep the simplest version that reads clearly. If something floats, test the track and contact shadow before redesigning the asset. If the whole action is wrong, return to blocking. If only the materials are wrong, adjust the look reference or grade. Retain a clean, unlabelled master.
