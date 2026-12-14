# Lighting and water

Use the camera track to choose a reflection method. Start with a still surface, hold the exposure fixed and add one effect at a time.

## Light

- Choose a single sun vector. Align the brightest patch of sky, key shadows, metal highlights and the glitter on water. Test using a vertical post and its shadow. For overcast light, broaden the source, lower direct contrast and retain localized occlusion.
- Separate broad sky fill and warm bounce from direct light. Freeze baked indirect light only if it remains plausible across the intended range. Use different bakes for a major lighting change.
- For an HDR path, hold scene radiance in linear floating-point targets through the reflection, haze and bloom passes. Test target support. If necessary, encode and decode a bounded range explicitly. Map to the display once. Inspect fine white detail and the shaded underside of a roof together.

## Choose the reflection

| Surface and movement | Starting method | Failure test |
|---|---|---|
| Broad, nearly level river | Reflect the camera about the mean plane, clip submerged geometry and hide the water during the reflection pass. Project in world space. | Move a boat under the camera. Look for underside leaks, edge streaks and a detached waterline. |
| Wet pavement or small puddles | Trace screen-space reflections against the opaque frame, reject discontinuities and fade toward a probe at the image edges. | Move a bright facade off screen. Watch for a hard cut or a stretched reflection. |
| Rough metal or distant water | Use a prefiltered environment and roughness-dependent filtering. | Orbit past a skyline landmark. A static probe cannot reproduce near-field parallax. |

Keep reflections nested in the same lighting model. Apply the reflection weight using the angle between the perturbed normal and the view. For clean water viewed from air, a reasonable first approximation is `F = 0.02 + 0.98 * (1 - clamp(dot(N,V),0,1))^5`. Check a grazing and a steep angle. Turbid water needs a scattering contribution even when the bed is invisible.

## Add motion and depth

1. Set a wind direction. Combine long waves that displace the surface with shorter, differently oriented slope fields for ripples. Derive normals from the same displacement. Fade fine slopes in the distance to reduce flicker.
2. For clear shallows, attenuate bed light per channel with `exp(-absorption * pathLength)`. Mix in scattered light as transmission falls. Reject refracted samples crossing the waterline. Put caustics on submerged receivers. Keep a muddy shipping channel opaque in deep areas.
3. Anchor bow waves to the moving hull and turbulent foam to the stern. Use the vessel's speed, length, beam and heading. Break up long wakes and let them dissipate. Darken contact at pilings and hulls. Move highlights by changing the surface normal, leaving the sun fixed.
4. Inspect still water, a moving boat and the same frame with the camera shifted sideways. Check that the reflection meets the hull, foam trails the stern and glare stays on the sun-facing path. Check shadowed water under the pier.

## Reference

Explore [Tokyo Platform in 2126](https://norio.github.io/tokyo-platform/?year=2126) and switch reflection methods with F. Inspect [daylight](https://github.com/norio/tokyo-platform/blob/main/src/daylight.ts), [water](https://github.com/norio/tokyo-platform/blob/main/src/water.ts) and [optics](https://github.com/norio/tokyo-platform/blob/main/src/optics.ts). The original project by norio is [MIT licensed](https://github.com/norio/tokyo-platform/blob/main/LICENSE). Adapt the checks to the new surface and camera range. Keep the artwork and implementation specific to the new scene.
