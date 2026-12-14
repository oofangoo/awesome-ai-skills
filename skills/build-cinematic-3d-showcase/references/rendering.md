# A practical real-time render loop

Pick the smallest set of passes that explains the image. Start from a physically based material and a sharp render. Verify each pass in isolation before spending frame time on it.

## Give the light a source

Set one normalized vector from the scene towards the sun. Put the shadow camera on that side. Use that direction in sky, highlights, transmitted foliage and water. Visualize the shadow of a vertical post. Its horizontal length on level ground should be the post height divided by the tangent of the light elevation.

Choose a reference surface for exposure. Let the key pick out one contour of the subject, the sky fill its shadow side and indirect light pick up the colour of adjacent large surfaces. Preserve a dark reference in a recess. Inspect a bright window, shaded foliage and polished metal in one frame. If they all have the same contrast, separate their roughness and the size of the reflected light sources.

Set the scene scale before texturing. A tile image covering 2 metres repeats six times across a 12-metre wall. Keep a second, unshifted UV channel or local coordinate for masks and lettering. Sample albedo in linear light after decoding its colour space. Normal, packed material and mask textures are data. Verify the green channel with a grazing light. Broaden a distant, sparkling highlight by filtering the normal variance or increasing effective roughness at distance.

## Schedule passes by what changes

| Change | Recompute | Reuse where valid |
|---|---|---|
| Sun direction or room geometry | Static depth, moving depth, changed probes and all views | Geometry batches and material maps |
| Moving mechanism | Dynamic depth, main view, visible mirror | Static depth and fixed surroundings in a probe |
| Camera only | Main view, visible mirror, camera-relative effects | World-space shadow and probe data within their bounds |
| Tap or breeze | Local disturbance and receiving surface | Mirror colour if camera, reflected geometry and light are unchanged |
| Resize or photograph | Projection, target sizes, resolution uniforms, post effects | World-space data |

A typical frame proceeds as follows.

1. Evaluate transforms at a known time in seconds. Update world matrices before drawing shadow or reflection views. Capture auxiliary cameras before the main view, with recursion excluded.
2. Fit an orthographic shadow camera tightly to the visible receivers and relevant casters. Keep fine moving shadows near the subject. If static and moving maps use different bounds, project a world point into each independently. Skip samples outside each valid frustum. Multiply visibility terms. Increase bias only until self-shadow artifacts disappear and check for detached feet.
3. Capture a reflection probe from the subject's location with that subject hidden. Pre-filter by roughness where available. A single radiance cubemap with ordinary mip levels approximates the blur. Keep a probe per lighting state. If a polished object crosses rooms, switch or blend probes and test for sliding reflections.
4. Render any large flat reflector from a mirrored camera. Render the main scene and readable depth in linear HDR. Resolve multisampling before sampling, and test the target and depth formats on the actual renderer. Apply transparency in an order compatible with the depth you need.
5. Integrate haze only up to the nearest opaque surface. Add restrained bloom from bright linear values. Apply one tone map, then one display conversion. An explicit output shader and a renderer output pass can accidentally apply the transform twice.

## Water when it matters

First test a motionless plane with a pole touching it. Use the [mirror helper](tools.md#horizontal-reflections) for geometry that can leave the screen. Screen-space reflections need a fallback for missing data. Distort a projected reflection with animated slopes in world space. Fade slopes toward the distance to control shimmer. Reject coordinates outside the target using a smooth edge fade into a plausible environment colour.

For air to calm water, a useful first approximation is `F = 0.02 + 0.98 × (1 − clamp(dot(N,V),0,1))⁵`. Mix transmitted and reflected radiance using F. Where the floor is visible, transmit bed light with `exp(−absorption × pathLength)` per channel, and add scattered light as transmission falls. Treat a fixed bed height as an approximation and inspect it from above.

To make a tap physical, intersect a ray from the actual canvas bounds with the water plane. Reject occluded points, points behind the camera and dry areas. Store a small ring buffer of world XZ, start time, amplitude. For each active impulse, let `q = distance − waveSpeed × age`. A damped crest can use `sin(k × q) × exp(−falloff × abs(q) − decay × age)`. Apply the radial slope to the normal with a guarded denominator. Stop evaluating an impulse after it fades. Move the camera during a ripple to check that it stays put.

## Air and glass

To see shafts between ribs, reconstruct the world point from the scene depth and inverse view-projection. March between the eye and that point with a distance cap. At every step, sample light visibility, air density and transmittance. Weight by step length so changing the step count preserves approximate brightness. Jitter the start in a stable pattern. Run at reduced resolution and upsample by spatial distance and depth difference to avoid leaking through the subject. Compare with scattering disabled. Flat grey shadows usually mean too much fill or haze.

Use true thickness on visible glass edges. For distant windows, selective tint and a few missing panes can read well. Treat those as approximations. Keep the reflected light, transmitted sky and opacity consistent. Clamp physical inputs before large powers and verify UV domains when a tiny region creates a large white flare.

## Reduce cost in this order

Measure first. Remove invisible reflection views, repeated static work and unnecessary overdraw. Batch repeated geometry while retaining useful culling bounds. Lower secondary resolution, then samples, then main-view pixel ratio. Test actual device pixel ratios. A single 2560 × 1440 RGBA16F target costs about 28 MiB before depth, multisampling or extra views. Release temporary targets after high-resolution capture. Check a low-power device or a software renderer separately and identify it in the report.
