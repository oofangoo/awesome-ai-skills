# Local walkthrough

Use a new working directory. Copy the three files from [scripts](../scripts) here. Run only reviewed source. The example targets **1280 × 720, 24 fps, 240 frames**, progressive SDR, square pixels, no rotation. Installations used for the local test were Zig 0.14.1, Node.js 26, FFmpeg 9 and Blender 5.3. Use trusted local toolchains. Leave security controls enabled. If a tool is blocked, stop that step and identify the exact alert. Do not bypass it.

## 1. Block the shot

Compile [shot.cpp](../scripts/shot.cpp) once. The host rejects WebAssembly imports. It uses local FFmpeg processes for media input and output. Inspect [render.cjs](../scripts/render.cjs) and build your own module from source.

```sh
zig c++ -target wasm32-freestanding -std=c++17 -fno-exceptions -fno-rtti -nostdlib -O3 -Wl,--no-entry -Wl,--export=render -Wl,--export=texture -Wl,--export=input -Wl,--export=output -Wl,--export-memory -o shot.wasm shot.cpp
node render.cjs rough rough.mp4
```

Expect a closed circular gate, a sliding reveal, a moving body and two depth bands. This deliberately plain pass tests timing. Change the default keys in the host and the functions `rough`, `opening` and `skyline` for the new shot. Recompile after a C++ change. Keep the resulting silent guide for a renderer that accepts motion, or continue locally.

## 2. Add a 3D prop

[coach.py](../scripts/coach.py) builds a small illuminated cabin. Run it in a separate background session with factory defaults. It clears that session's starting scene and creates a new folder named `coach`. For a custom prop, substitute 21 transparent 640 × 240 PNGs numbered 0001 through 0021, with a common contact pivot at (320,177). Keep the same lens, framing, exposure and lighting for all views. Change the C++ pad in `yoke` for a different mount.

```sh
blender -b --factory-startup --python-exit-code 1 -P coach.py
node render.cjs demo demo.mp4
```

The second pass shares the rough clock. Verify the cabin disappears behind both leaves and follows the tilt without sliding. This is a technical demonstration. The procedural skyline is confined to the synthetic passes.

## 3. Apply the insert to real footage

Probe the plate before editing. Use a copy with uniform frame spacing, zero start, correct orientation, 240 frames, 24 fps, BT.709 SDR and either no audio or one matching ten-second AAC track. The driver checks basic video metadata only. Inspect individual timestamps for variable rate, and audio duration for overhang. It copies the first audio stream unchanged. Conform separate copies deliberately. Never stretch the master to fit a demo.

```sh
ffprobe -v error -show_streams -show_format -of json plate.mp4
ffprobe -v error -select_streams v:0 -show_entries frame=best_effort_timestamp_time -of csv=p=0 plate.mp4
```

Write `mount.json` as a JSON array of rows, each with these ten numbers in order.

| Columns | Meaning |
|---|---|
| 1 | Frame integer, strictly increasing from 0 through 239 |
| 2–3 | Mount x and y in full-resolution pixels from top left |
| 4 | Positive reference length in pixels. Visible coach width is roughly 1.4 times that length |
| 5 | Clockwise degrees. Unwrap across 180° to avoid an unintended spin |
| 6 | Fractional view from 0 to 20, mapped to the numbered images |
| 7–8 | Blue haze and overall visibility, each from 0 to 1 |
| 9–10 | Left and right visible x edges in pixels. Use -5 and 1285 for full visibility |

Example only, with a reveal near the middle. Measure new rows for each shot. Between rows the starter interpolates linearly. Add samples at stops and before and after occlusions.

```json
[
  [0,900,300,104,4,6,0.37,0,640,640],
  [96,790,288,126,2,8,0.33,0,620,660],
  [110,745,278,132,1,9,0.30,1,490,790],
  [145,661,269,158,-2,12,0.24,1,-5,1285],
  [239,453,216,204,0,17,0.18,1,-5,1285]
]
```

```sh
node render.cjs post final.mp4 plate.mp4 mount.json
```

The post pass adds only the tracked prop, curved supports, contact shading and edge mask. For irregular covers, a background replacement, lighting or paint, implement the [finishing recipes](finishing.md) in the pixel loop. The code assumes ordinary display-referred SDR. Convert to linear light for demanding relighting or physically accurate blends. For another format adjust the C++ buffers, host byte counts, gate coordinates, input checks, frame limits, timebase and keys together.

## 4. Compare and verify

Use fresh output names. For the local demo substitute rough.mp4 and demo.mp4 for plate.mp4 and final.mp4. The upper row is the original. Both inputs must share a clock and dimensions.

```sh
ffmpeg -v error -n -i plate.mp4 -i final.mp4 -filter_complex "[0:v][1:v]vstack=inputs=2[v]" -map "[v]" -map "1:a:0?" -c:a copy -c:v libx264 -preset fast -crf 17 -pix_fmt yuv420p compare.mp4
ffmpeg -v error -xerror -i final.mp4 -f null -
ffprobe -v error -count_frames -show_entries stream=width,height,avg_frame_rate,duration,nb_read_frames,channels -of compact final.mp4
ffmpeg -v error -n -i final.mp4 -vf "select='not(mod(n,10))+eq(n,239)',scale=356:200,tile=5x5" -frames:v 1 -q:v 1 review.jpg
```

Repeat decode and probe on the comparison. If keeping sound, run the following on both files and compare the hashes. Also check timestamps and listen at the edit points. Identical packets alone cannot establish sync.

```sh
ffmpeg -v error -i final.mp4 -map 0:a:0 -c copy -f hash -hash SHA256 -
```

Treat a nonzero command exit or partial file as a failed render. Check the first missing frame, input format, codec and free space before retrying. The driver refuses an existing output. Use another name.
