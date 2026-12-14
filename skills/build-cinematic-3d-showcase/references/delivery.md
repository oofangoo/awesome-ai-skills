# From a working scene to a usable experience

## Keep a clock and a shot record

Record camera position, target, lens, viewport, near and far planes, random seed, light state, simulation time and quality setting. Make the mechanism, particles and weather deterministic where repeatability matters. Separate wall time from animation time so pausing the mechanism can leave wind and water active. On resume, discard the hidden-tab interval. For a release, record the tested revision.

## Interactive build

- Use paths relative to the deployed entry point for assets, fonts, shaders and decoders. Test a clean install with the lockfile. Serve the built output at a nested route such as `/exhibit/` and reload from a cold cache. Inspect responses for wrong case, HTML returned as textures and missing files.
- Display a still from the actual scene while loading. Mark the viewer ready only after a successful frame. On unsupported hardware or lost context, preserve the still, hide unusable controls and explain how to see an available film or alternate version.
- Check the opening shot, the most detailed frame, the most expensive state and the narrowest viewport. Traverse the tour, interrupt it, make a manual move, reset, change the light, mute and unmute, and save a photograph if offered. Rotate a real device if available. Test that a resized high-resolution capture restores all targets.
- For automatic quality, track a window of frame times and use separate upshift and downshift thresholds. At 30 Hz the whole frame has about 33 ms. Separate CPU time, GPU time and download time. On a CPU renderer, hold a sharp idle frame and redraw on input when appropriate. Offer a continuous mode. Report the difference clearly.

## Optional deliverables

**Film.** Use a fixed clock. For a four-cut, 16-second example at 24 fps, render frames 0–383. Give each shot 96 frames. Use `i / 24` seconds for physical animation and `i / 95` for a four-second move that includes both endpoints. Reset local i at each cut. Keep camera motion deliberate. Compose a wide reveal, a mechanical close view, a visible state change and a resolving view. Render frames directly from the 3D engine. Decode the final file and inspect each cut, the darkest frame, a moving highlight and the last fade. Check stereo sound with headphones if included.

**Offline viewer.** Inline code, data, shader files, images, fonts and required decoders or include a documented local server. Keep links to large companion files relative. Test the extracted archive offline and distinguish a browser policy blocking local file navigation from a missing resource. Include credits and a short readme.

**GLB.** Export portable materials, UVs, physical dimensions, stable pivots and independent animation channels. For seamless rotations, sample quaternions densely enough to preserve the intended arc and end at the starting orientation. Validate the file. Import into a second viewer and inspect orientation, material response and at least two animation times. Name anything left behind, especially custom shader effects, a surrounding room or atmospheric passes.

**Publishing.** Prefer the project's existing publishing mechanism. Confirm the target and audience. Publish the production tree, check the provider's deployment result, then request the actual URL. Verify a deep asset and the download as well as the index. For a download served by a repository, check what the host's archive actually contains. Avoid putting an archive inside itself. Test the deployed viewer with the [same review sequence](tools.md#review-a-viewer).
