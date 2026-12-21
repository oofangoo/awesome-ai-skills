# Characters

Read this before you draw anyone. Approve the cast on a sheet first: a face costs minutes to change there and hours to change across fifty scenes.

## Set up

1. Copy `scripts/figure_rig.mjs` and `scripts/cast_starter.mjs` into `pix/`. Rename the second one `cast.mjs`.
2. In `lib.mjs`, call `setFrame(F.color, 480, 270)` once, so figures land in the scene's frame.
3. Replace the three example people in `CAST` with your own. A row holds skin, hair, eyes, clothes, hair style, build and height.
4. Run `node scripts/cast_sheet.mjs --cast pix/cast.mjs --out out/cast.png` and look at it at phone size.

```js
person(x, feetY, { who: "guard", pose: "point", mood: "angry", t, face: -1, k: 1.5, tint: "#4060a0" });
```

`t` is scene time. It drives the breathing and the blinks, so a frame looks the same in any render part.

## What makes a character read

- **A face.** Eyes with a pupil, brows that move, a mouth for each mood.
- **Hair with its own outline.** It is the first thing people recognise at phone size.
- **One feature only they have:** a scarf, a cap, an apron, a coat. Repeat it in every shot.
- **Different builds.** Vary height and width so a black silhouette still tells them apart.
- **Original designs.** For a recap of someone else's story, draw your own version of the role. Do not trace official art, and do not draw a real person's likeness.

## Size

| Shot | `k` | Use |
|---|---|---|
| Wide | 1–1.3 | crowds, places |
| Medium | 1.5–1.8 | two or three people acting |
| Close-up | 2.5–3.5 | one face, head and shoulders |

The rig draws the shapes again at each `k`. The pixels stay the scene's size and the face gains detail. Enlarging a small sprite gives big blocks that clash with the plate.

## Acting

- Angles are in radians from straight down, + is forward: arms `aN`, `aF` and legs `lN`, `lF` as `[upper, lower]`, near and far side, plus `lean`, `head` and `drop`.
- `mixPose(a, b, u)` eases from one held pose to the next. Take 0.15–0.3 s for a gesture.
- Change the pose or the mood on the word that causes it.
- Give listeners something to do: a turn of the head, a change of mood.

## Walking

A walk made from sine waves slides: the planted foot never stays put. If you have a recorded human walk as joint angles, use it.

- Pass each frame's angles to `person()` as `q` in place of a pose name.
- Move the figure by the recording's own travel: `x = x0 + q.dx * legPx(who, k)`, where `dx` is in leg lengths. A speed picked by eye brings the sliding back.
- Check it: `node scripts/cast_sheet.mjs --cast pix/cast.mjs --clip walk.json --player pose_player.mjs` adds eight frames of the movement. The clip needs `dur`, and the player file must export `player(clip)`, which returns a function of time that gives the angles.

In one comparison the old walk's planted foot slid the whole way. The recorded one slid for 16–18% of the step.

## Light

- Pass the plate's light as `rim`, and its mood as `tint` with `tintK` near 0.2.
- `sil: "#0a1630"` turns a figure into a flat shape, for crowds, memories and threats.
- `shadow` draws the contact shadow. Turn it off with `noShadow` for close-ups and falls.
