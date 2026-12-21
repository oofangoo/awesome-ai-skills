# Vertical Shorts from the same engine

Draw a Short again; do not crop the long film. The cast, plates and voice are already there, so a new cut costs little and every shot can be framed for a phone.

## Choose and write

- One question per Short, answered inside it. It must make sense to someone who never saw the film.
- Say why the thing matters, not only what happened.
- The headline on screen names the subject. "He was never real" means nothing to a stranger without the name.
- The first frame already shows the subject, with no fade-in. The last frame leads back into the first.

## Frame

- Output is 1080x1920. Each shot picks a crop of the 480x270 picture and enlarges it by a whole number, with nearest-neighbour scaling, to at most 1080x1080 in the middle.
- The headline goes above the picture and the captions below it. A dark, blurred copy of the same picture fills the rest.
- Centre the action near x 500 of 1080, left of the middle, because the apps put their buttons on the right edge.
- Keep words above y 1440 and left of x 960. The apps put their caption and buttons outside that area.
- Prefer one or two figures large in the frame. Wide scenes with six people do not survive the crop.

## Time shots to words

Write a shot list, not seconds. Each entry starts on a spoken word:

```js
[["A04", "ghosts@2", drawGhosts],          // the 2nd time line A04 says "ghosts"
 ["A05", "sword", drawSword, -0.05],       // start 0.05 s early
 ["A05", "$end", drawLast]]
```

A helper turns each entry into a time from the word list, so a new voice take moves every cut with it.

## Move between shots

- A whip, spin, flip, tear or pixel dissolve of 0.34–0.5 s, starting 0.13 s before the word. Hard cuts are fine in between.
- Vary them, and give each one a quiet sound.

## Check

- Compare the captions with the approved script, word by word, and run `scripts/check_words.py` on the export.
- Look at the first frame, the last frame and every label at phone size with the app's buttons in mind.
- Watch once with the sound off. The story should still be clear.
