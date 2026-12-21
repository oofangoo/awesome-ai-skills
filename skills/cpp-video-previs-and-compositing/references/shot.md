# Shot worksheet

Copy this into the project before rendering. Keep account details out of shared files.

| Decision | Record |
|---|---|
| One visible change | What should a viewer understand on mute? |
| Clock | Dimensions, fps as a fraction, start time, frame count, duration, delivery colour and sound |
| Each beat | Inclusive frame range, subject and screen direction, camera, blocking object, visible payoff, sound cue |
| Invariants | Counts, silhouette, material, lighting direction, position at cuts and protected regions |
| Inputs | Local file, rights, role, whether transfer is authorized, aspect and crop |
| Production | Renderer, mode, settings, exact prompt, seed if available, cost per take and total authorized |
| Returned take | Path, actual stream properties, events that shifted, accepted flaws and rejection reasons |
| Post | Contact samples, masks, depth landmarks, colour range, cue frames, output paths and tests |

## Example of a continuous reveal

Ten seconds at 24 fps has frames 0 through 239. The last sample starts at 9.9583 seconds.

| Frames | Motion decision | Reject if |
|---|---|---|
| 0–49 | Follow a small vehicle from the side into a rear view | The number of engines changes or travel reverses |
| 50–100 | Hold, signal, let an amber lock respond | The signal floats off the emitter |
| 101–153 | Two solid leaves open to reveal a large animal | The animal shows through metal or the doorway dissolves |
| 154–239 | Move through and let the passenger cabin cross above a distant port | The cabin slips, or the skyline moves as fast as the near rim |

This table is a production example. The runnable exercise isolates the reveal and attachment and deliberately uses simpler timings.

## Prepare references

- **Motion guide.** Block the whole shot in C++ or a 3D scene. Preserve duration, screen direction and occlusions. Use large forms, stable shading and no labels. Retain the guide's sound separately.
- **Look still.** Choose a representative composition. Describe material wear, depth cues, scale, lens, palette and light source. For a new image use an authorized original, verify the correct object count and crop, and keep the image free of lettering. A later frame can guide appearance while revealing too much for frame zero.
- **Locked first frame.** Use a still that actually shows the intended opening pose. If the system accepts only one control, use motion for camera choreography or the start frame for a mandatory opening composition. Test the tradeoff separately. Record the actual controls used.
- **Direction template.** “Follow the guide’s timing and camera arc. Keep one [subject] with [features]. At [time] let [cause] expose [reveal] behind [foreground]. End on [pose]. Use the still for [materials and light]. Keep the shot continuous.”
- **Compare fairly.** Hold duration, crop, resolution, references, prompt and audio constant where possible. Note unsupported settings. Save the original even when the provider returns an extra frame. Pick on continuity, anatomy, texture, movement and repair cost. One trial establishes suitability for one shot.

## Spend and recovery

Preview the asset roles, settings, item cost, number of tries and maximum total. Keep a local receipt and job reference. For an ambiguous timeout check existing jobs and charges before resubmitting. Corrections confined to lighting, a prop or a tracked colour usually merit a local test first. Regenerate only with authorization when the underlying shape, camera or action is unusable.
