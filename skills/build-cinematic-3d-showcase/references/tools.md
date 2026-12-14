# Helpers for a browser showcase

These tools are optional. Copy the modules you use into the project and keep its existing renderer. Run the commands below from the skill directory.

## Plan a camera move

[director.mjs](../scripts/director.mjs) uses Y up, metres, seconds and degrees. Pass camera positions as azimuth, horizontal radius and height relative to one pivot. The shortest arc avoids a straight cut through the object. Lens interpolation uses focal length. Angular interpolation cannot guarantee clearance.

```js
import { sampleShot, applyShot, fitFov, inspectLeg } from './scripts/director.mjs'

const entrance = { azimuth: 10, radius: 14.6, height: 1.5, lookY: 3.4, fov: 51 }
const dial = { azimuth: -44, radius: 6.4, height: 5.7, lookY: 4.9, fov: 43 }
const seconds = 8
const hazards = inspectLeg(entrance, dial, seconds, ({eye}) => {
  const [x, y, z] = eye
  if (Math.abs(x) > 6.4 || y < 0.4 || z > 15) return 'outside the aisle'
  return null
})
function positionCamera(camera, elapsed, width, height) {
  const p = sampleShot(entrance, dial, elapsed, seconds)
  applyShot(camera, p, width / height)
}
```

Use `fitFov(subjectRadius, p.distance, width / height, 0.88)` as the optional fourth argument to `applyShot` for a wide view aimed at the centre of a bounding sphere. For an offset target, project the actual bounds. A macro shot can crop. If portrait needs a very wide lens, back away or choose a portrait-specific pose. Do not stretch the canvas.

Replace the sample limits with the room's actual constraints. Add a swept camera volume against solid geometry and a line-of-sight test against foreground objects. Check near-plane corners around thin pillars, plants and railings. Insert a waypoint or cut when a smooth path fails. Run `node --test scripts/director.test.mjs` for basic geometry and timing checks.

## Horizontal reflections

[planar.mjs](../scripts/planar.mjs) expects Three.js, a perspective camera, a flat Y-up surface and conventional WebGL depth. It renders once per call, clips objects below the plane and returns a matrix for projected sampling. Use it outside material callbacks, before the main draw. Hide the surface and every other mesh that samples the target.

```js
import { createPlanarPass } from './scripts/planar.mjs'

const target = new THREE.WebGLRenderTarget(640, 360, { type: THREE.HalfFloatType })
const mirror = createPlanarPass(THREE, target, [water])
const uniforms = {
  mirrorImage: { value: mirror.texture },
  mirrorVP: { value: mirror.viewProjection },
  hasMirror: { value: false }
}
// Pass these uniforms to the surface material. Resize with the main target.
function drawReflection() {
  uniforms.hasMirror.value = mirror.update(renderer, scene, camera, waterLevel)
}
```

Project the surface point with `vec4 q = mirrorVP * vec4(worldPosition, 1.0)`. For a valid pass and positive W, use `vec2 uv = 0.5 + 0.5 * q.xy / q.w`. Guard the edges. Use a fallback when the pass returns false. The returned matrix accounts for the reflected orientation. A second manual Y flip inverts the image. Dispose of the target on teardown. Verify with two differently coloured markers above the plane and one below. Move sideways. Only the first two should appear.

## Review a viewer

Use [review.py](../scripts/review.py) with an app you control. It drives a standard main-thread WebGL canvas. It observes draw calls, waits for the cover to clear, captures the browser output, and compares the middle 60% of selected pairs. It cannot inspect an OffscreenCanvas worker, XR presentation, WebGPU or an iframe without adaptation.

```sh
python3 -m pip install playwright Pillow
python3 -m playwright install chromium
python3 scripts/review.py https://oofangoo.github.io/Meridian/ examples/meridian.json proof
```

Use a fresh output folder. For an existing Chromium installation set `CHROMIUM_BIN`. With Mesa EGL on headless Linux, append `--mesa` for a software-rendered review. This is a functional check. Measure native hardware performance separately without the draw counters.

Copy [the example](../examples/meridian.json) and adjust it. Set `ready` to a selector attached only after the renderer finishes a frame. Set `poster` to the loading image if one exists. Include `canvas` when more than one canvas is present. A shot takes a unique name plus optional `viewport`, `click`, `press`, `drag` in CSS pixels, `expect` for a visible selector, and `settle_ms`. Give a changing shot a `compare` name for an earlier view at the same size. Default `min_delta` is one level of mean absolute RGB change on an 8-bit scale.

Inspect `sheet.jpg`, the native PNGs and `report.json`. A static poster should fail the draw or cover check. Changing clouds alone can pass a pixel threshold. Review parallax, occlusion, transitions and the selected control state by eye. Use a fixed simulation time for matched revisions. The browser test records viewport sizes, not a claim of physical phone testing.
