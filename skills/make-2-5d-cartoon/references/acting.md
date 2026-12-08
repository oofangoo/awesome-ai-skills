# Acting and camera

Frame counts are for 30 frames a second, and are starting points.

## One thought per shot

1. **Eyes first,** about 4 frames before anything else.
2. **A small move the other way,** 3 to 5 frames.
3. **The action,** fast, going slightly too far and settling. In Blender: `BACK`, `EASE_OUT`.
4. **Hold still,** about 10 frames. The hold is where the viewer understands it.

No idle bobbing. A still character is listening; a bobbing one is a screensaver. Change the mouth on stressed words only. If two characters share a shot, one acts and the other holds.

Write it as a line before keying it: *Eyes drop to the ball f74, leans in f78, mouth opens f84 on "earthquake", holds to f94.*

## Physical things

- A fall takes `sqrt(2 × height ÷ 9.81) × 30` frames. Speed up on the way down: `QUAD`, `EASE_IN`.
- Heavy things do not bounce. They stop, and something near them reacts.
- Key a character off stage until its entrance, and check the frame before it.

## Camera

- Finish the sentence "the camera moves because…" or keep it still.
- Push in for importance, follow a thing that moves, pull back to reveal. One of these per shot.
- Change size or angle clearly at each cut. Two similar framings in a row look like a mistake, unless the repeat is the joke.
- Focus on the thing the line is about. A pointing hand or a caption must not cover it.
- Heads lean and grow in a push. Leave room at both edges on the last frame, not only the first.
