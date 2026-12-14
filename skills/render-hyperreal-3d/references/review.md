# Camera review

Use one capture folder per pass. Keep the lighting and time fixed when changing geometry. Keep geometry fixed when changing light. Use identical resolution, lens, camera transform and animation time for both passes. Use a new output filename for each comparison.

The commands below assume the working directory is the skill folder. Point the file arguments at the project. Use trusted local inputs only.

## Blender

Save named cameras in the scene. To center a crop on a specific detail, give a camera object an optional two-element custom property named `review_focus`. Use normalized image coordinates measured from top left. For example, set `bpy.data.objects["Detail"]["review_focus"] = [0.4, 0.6]`. Use a fresh folder for each render.

```sh
blender -b before.blend --python-exit-code 1 -P scripts/blender_views.py -- proof/a Wide Detail Oblique --frame 1
blender -b after.blend  --python-exit-code 1 -P scripts/blender_views.py -- proof/b Wide Detail Oblique --frame 1
```

The helper renders standard perspective and orthographic cameras to 8-bit display PNGs and writes the camera records. Run it on copies with any compositor file-output nodes disabled. It leaves the saved scene untouched.

## Three.js

Import `captureView` from [three_view.mjs](../scripts/three_view.mjs) in a local WebGL test harness. Draw the final frame synchronously at a known clock value after assets and shaders are ready. Read it before the browser discards the back buffer. Use the scene camera even if a separate camera draws the postprocessing quad.

```js
const captures = [];
for (const shot of shots) {
  setPose(shot);
  drawFinalFrame(0);
  captures.push(captureView(renderer, camera, shot.name, shot.file, 0, shot.focus));
}
```

Define the pose and draw functions in the app. Return the captures to the local Node test runner. With trusted filenames that end in `.png`, write the files in a new directory.

```js
import { mkdir, writeFile } from 'node:fs/promises';
import { join } from 'node:path';
await mkdir(folder);
for (const {record, png} of captures) {
  if (!/^[\w-]+\.png$/.test(record.file)) throw Error('Choose a plain PNG filename');
  await writeFile(join(folder, record.file), Buffer.from(png.split(',')[1], 'base64'), {flag:'wx'});
}
await writeFile(join(folder, 'views.json'), JSON.stringify(captures.map(x => x.record)));
```

For other renderers use the same array in `views.json`. Each row contains a unique `name`, relative `file`, `time` in seconds, `world` camera-to-world matrix, `projection` matrix and optional `focus`. Flatten each matrix into 16 column-major numbers. Keep renderer and coordinate conventions consistent within a pair.

## Inspect the result

Use Python 3 with Pillow installed. Run [review_views.py](../scripts/review_views.py) on the two folders.

```sh
python scripts/review_views.py proof/a proof/b proof/compare.png --side 384 --labels Original Revised
```

The comparison rejects different names, sizes, camera matrices or times. Both crops use the second pass's focus. Inspect the two native-size crops next to their overview frames. Matched records cannot detect a changed random seed, swapped asset, moving camera parent omitted from the metadata, or a different grade. Verify those separately.

Report the defect, the physical change, where it can be seen and any remaining limitation. If a camera changed intentionally, record that as a composition change and recapture the earlier scene at the new pose before claiming a detail improvement.
