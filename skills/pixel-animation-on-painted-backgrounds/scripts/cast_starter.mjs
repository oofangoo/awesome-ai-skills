// cast_starter.mjs: a starting point for pix/cast.mjs. Copy it, then change the table, the hair and the poses.
// One function draws everybody; one table row makes one character. Three invented people are included as examples.
//   person(x, feetY, { who: "guard", pose: "point", mood: "angry", t, face: -1, k: 1, tint: "#4060a0" })
// t is scene time, so a frame looks the same whichever render part draws it.
import { C, start, part, det, onto, poly, rect, ell, cap, blob, dark, mix, blit, shadow } from "./figure_rig.mjs";

export const CAST = {   // tall in units; w = build; hs = hair style; arm "skin" = bare arms
  courier: { skin: "#f2c9a4", hair: "#8a3a2a", eye: "#2f7f9a", top: "#3f7f78", arm: "#3f7f78", legs: "#39416a", boot: "#4a3028", belt: "#c89a4a", scarf: "#e0a03a", hs: "short" },
  baker:   { skin: "#8a5638", hair: "#241a1c", eye: "#4a2a1a", top: "#c8564a", arm: "skin", legs: "#5a4a5a", boot: "#2e2624", apron: "#f0e6d2", hs: "bun", w: 1.12, tall: -2 },
  guard:   { skin: "#e0b48c", hair: "#4a4a5c", eye: "#3a3a4a", top: "#4a5a8a", arm: "#4a5a8a", legs: "#34406a", boot: "#20243a", belt: "#20243a", coat: "#3a4670", hs: "cap", w: 1.2, tall: 6 },
};

// Angles in radians from straight down, + = forward. a = arm [upper, elbow], l = leg [thigh, knee]; N = near, F = far side.
// Optional: lean, head (nod), drop (units the hip comes down). These are held poses: ease between them with mixPose().
export const POSE = {
  stand: { aN: [-0.12, 0.28], aF: [0.1, 0.25], lN: [-0.1, 0], lF: [0.12, 0] },
  hip:   { aN: [-0.7, 1.5], aF: [0.2, 0.3], lN: [-0.14, 0], lF: [0.16, 0] },
  cross: { aN: [0.35, 1.5], aF: [0.5, 1.4], lN: [-0.12, 0], lF: [0.16, 0] },
  point: { aN: [-0.15, 0.3], aF: [1.5, 0.05], lN: [-0.18, 0], lF: [0.2, 0] },
  give:  { aN: [0.9, 0.7], aF: [1, 0.6], lN: [-0.12, 0], lF: [0.14, 0], lean: 0.04 },
  cheer: { aN: [-2.5, -0.35], aF: [2.5, 0.35], lN: [-0.2, 0], lF: [0.22, 0] },
  shrug: { aN: [-0.7, 1.9], aF: [0.8, 1.2], lN: [-0.12, 0], lF: [0.14, 0] },
  sad:   { aN: [0.1, 0.15], aF: [0.2, 0.1], lN: [-0.05, 0], lF: [0.08, 0], lean: 0.08, head: 0.3 },
  kneel: { aN: [0.5, 1.9], aF: [0.6, 1.8], lN: [0.1, -1.75], lF: [1.45, -1.5], head: 0.2 },
};
export const mixPose = (a, b, u) => { const o = {}; for (const k of new Set([...Object.keys(a), ...Object.keys(b)])) { const p = a[k] ?? 0, q = b[k] ?? 0; o[k] = Array.isArray(p) ? p.map((v, i) => v + (q[i] - v) * u) : p + (q - p) * u; } return o; };
/** How far the lower foot is below the hip. Put the hip this high above the floor and the feet never float. */
export const reach = (q, thigh, shin) => Math.max(...[q.lN, q.lF].map(([a, b]) => Math.cos(a) * thigh + Math.cos(a + b) * shin));
/** Leg length in frame pixels: a recorded clip's dx is given in leg lengths, so walked distance = dx * legPx(...). */
export const legPx = (who, k = 1) => (31 + (CAST[who].tall ?? 0) * 0.6) * k;

const joint = (x, y, a, n) => [x + Math.sin(a) * n, y + Math.cos(a) * n];
const INK = C("#1c1220");

function face(x, y, c, mood, blink) {
  const s = C(c.skin), e = C(c.eye), brow = dark(C(c.hair), 0.35), shut = blink || mood === "laugh";
  onto(() => { rect(x - 4, y + 5, 4, 2, mix(s, C("#f05a6a"), mood === "shy" ? 0.5 : 0.2)); rect(x + 8, y + 5, 3, 2, mix(s, C("#f05a6a"), mood === "shy" ? 0.5 : 0.2)); });
  for (const [ex, w] of [[x - 1, 4], [x + 7, 3]]) det(() => {
    if (shut) { rect(ex, y + 1, w, 1, INK); return; }
    const h = mood === "shock" ? 6 : mood === "angry" ? 3 : 5;
    rect(ex, y - 1, w, h, C("#fffaf4")); rect(ex + 1, y - 1, w - 1, h, e); rect(ex + 1, y - 1, w - 1, 2, dark(e, 0.6)); rect(ex + 1, y, 1, 1, C("#ffffff")); rect(ex - 1, y - 2, w + 1, 1, INK);
  });
  det(() => {
    const d = mood === "angry" ? 1.6 : mood === "sad" ? -1.6 : 0, b = y - (mood === "shock" ? 6.5 : 5);
    cap(x - 2, b - d / 2, x + 2.5, b + d / 2, 1.3, 1.3, brow); cap(x + 7, b + d / 2, x + 10, b - d / 2, 1.3, 1.3, brow);
    const m = C("#8a3038");
    if (mood === "laugh") poly([[x + 2, y + 6], [x + 9, y + 6], [x + 7, y + 10], [x + 4, y + 10]], m);
    else if (mood === "shock") ell(x + 5.5, y + 8, 1.6, 2, m);
    else if (mood === "smile") { rect(x + 3, y + 8, 5, 1, m); rect(x + 2, y + 7, 1, 1, m); rect(x + 8, y + 7, 1, 1, m); }
    else if (mood === "sad") { rect(x + 4, y + 7, 4, 1, m); rect(x + 3, y + 8, 1, 1, m); rect(x + 8, y + 8, 1, 1, m); }
    else rect(x + 4, y + 8, 4, 1, m);
  });
}
const HAIR = {   // back: drawn before the body. top: drawn over the face
  short: { top(x, y, h) { part(() => blob([[x - 11, y + 4], [x - 12, y - 6], [x - 6, y - 13], [x + 3, y - 14], [x + 11, y - 10], [x + 12, y - 6], [x + 6, y - 9], [x - 2, y - 8], [x - 6, y + 1]], h)); part(() => poly([[x - 4, y - 12], [x + 4, y - 19], [x + 6, y - 11]], h), { sh: 1 }); } },
  bun:   { back(x, y, h) { part(() => ell(x - 9, y - 11, 6, 6, h)); }, top(x, y, h) { part(() => blob([[x - 10, y + 5], [x - 12, y - 5], [x - 6, y - 13], [x + 4, y - 14], [x + 11, y - 10], [x + 11, y - 7], [x + 2, y - 9], [x - 6, y - 3]], h)); } },
  cap:   { top(x, y, h) { part(() => blob([[x - 11, y + 5], [x - 11, y - 5], [x - 6, y - 5], [x - 7, y + 3]], h)); part(() => blob([[x - 12, y - 4], [x - 11, y - 13], [x, y - 17], [x + 11, y - 13], [x + 12, y - 5]], C("#2c3860"))); part(() => poly([[x, y - 7], [x + 17, y - 5], [x + 16, y - 3], [x, y - 4]], C("#181c30")), { sh: 0 }); } },
};

/** o: who, pose (name) or q (angles, for example a recorded clip or mixPose), mood, t, k, face, seed, noShadow, plus every blit() option. */
export function person(x, y, o = {}) {
  const c = { w: 1, tall: 0, ...CAST[o.who] }, t = o.t ?? 0, k = o.k ?? 1, q = o.q ?? POSE[o.pose ?? "stand"];
  if (!CAST[o.who] || !q) throw new Error(`no ${CAST[o.who] ? "pose " + o.pose : "character " + o.who}`);
  const thigh = 16 + c.tall * 0.3, shin = 15 + c.tall * 0.3, w = c.w, breathe = o.q ? 0 : Math.sin(t * 2.6 + (o.seed ?? 0)) * 0.5;
  const hipY = -reach(q, thigh, shin) - 3 - (q.air ?? 0) * (thigh + shin) + (q.drop ?? 0), torso = 21 + c.tall * 0.35, lean = (q.lean ?? 0) * torso;
  const sx = lean, sy = hipY - torso + breathe, hx = sx + 2 + (q.head ?? 0) * 8, hy = sy - 15.5 + (q.head ?? 0) * 8;
  const skin = C(c.skin), top = C(c.top), sleeve = c.arm === "skin" ? skin : C(c.arm), legs = C(c.legs), boot = C(c.boot), hair = HAIR[c.hs];
  if (!o.noShadow) shadow(x, y, Math.round(15 * w * k));
  start(k, { rot: o.rot ?? 0, light: (o.light ?? -1) * (o.face ?? 1) });
  hair.back?.(hx, hy, C(c.hair));
  const arm = (px, [a, b], dim) => {
    const E = joint(px, sy + 4, a, 11), P = joint(...E, a + b, 11), aw = 6.2 * w;
    part(() => { cap(px, sy + 4, ...E, aw, aw * 0.88, sleeve); cap(...E, ...P, aw * 0.88, aw * 0.72, sleeve); }, { sh: 1.8, dim });
    part(() => ell(...P, aw * 0.52, aw * 0.52, skin), { sh: 1, dim });
  };
  const leg = (px, [a, b], dim) => {
    const E = joint(px, hipY, a, thigh), P = joint(...E, a + b, shin), lw = 8.2 * w;
    part(() => { cap(px, hipY, ...E, lw * 1.08, lw * 0.9, legs); cap(...E, ...P, lw * 0.9, lw * 0.72, legs); }, { dim });
    part(() => { cap((E[0] + P[0]) / 2, (E[1] + P[1]) / 2, ...P, lw * 0.92, lw * 0.84, boot); const s = Math.sin(a + b), d = Math.cos(a + b), f = (u, v) => [P[0] + u * d + v * s, P[1] - u * s + v * d]; poly([f(-lw * 0.45, -3), f(lw * 0.45, -4), f(lw, 0), f(lw, 3), f(-lw * 0.45, 3)], boot); }, { dim });
  };
  arm(sx + 8.4 * w, q.aF, 0.22); leg(3.6 * w, q.lF, 0.24); leg(-3.6 * w, q.lN, 0);
  part(() => blob([[sx - 8 * w, sy + 1], [sx, sy - 1], [sx + 8 * w, sy + 1], [sx + 8 * w, sy + torso * 0.45], [7.4 * w, hipY + 2], [-7.4 * w, hipY + 2], [sx - 8.4 * w, sy + torso * 0.45]], top, 5), { sh: 2.4 });
  if (c.coat) { const j = C(c.coat); part(() => poly([[sx - 9 * w, sy + 1], [sx - 1, sy], [1, hipY], [0, hipY + 14], [-10 * w, hipY + 14], [-8 * w, hipY]], j), { sh: 3 }); part(() => poly([[sx + 6, sy], [sx + 9 * w, sy + 2], [8 * w, hipY], [9 * w, hipY + 13], [4, hipY + 13], [5, hipY]], j)); }
  if (c.apron) part(() => poly([[sx - 3, sy + 7], [sx + 7, sy + 7], [8, hipY + 12], [-5, hipY + 13]], C(c.apron)), { sh: 1.4 });
  if (c.belt) onto(() => rect(-9 * w, hipY - 4, 18 * w, 3, C(c.belt)));
  part(() => cap(sx + 1, sy + 1, hx, hy + 9, 6.4 * w, 6, dark(skin, 0.25)), { sh: 0, hl: 0 });
  if (c.scarf) part(() => blob([[sx - 7, sy - 1], [sx + 1, sy - 3], [sx + 9, sy - 1], [sx + 8, sy + 4], [sx + 1, sy + 6], [sx - 7, sy + 4]], C(c.scarf), 4), { sh: 1.4 });
  part(() => blob([[hx - 9, hy - 6], [hx - 2, hy - 11], [hx + 6, hy - 11], [hx + 11.4, hy - 5], [hx + 11.6, hy + 3], [hx + 9.6, hy + 9], [hx + 4.6, hy + 12.6], [hx - 2, hy + 10.6], [hx - 7.4, hy + 5]], skin, 5), { sh: 1.6, hl: 0 });
  part(() => ell(hx - 7, hy + 2, 2.2, 3, skin), { sh: 0.8, hl: 0 });
  face(hx, hy, c, o.mood ?? "calm", (t + (o.seed ?? 0) * 1.7) % 3.7 > 3.58);
  hair.top(hx, hy, C(c.hair));
  arm(sx - 8 * w, q.aN, 0);
  blit(x, y, o);
  const f = o.face ?? 1; return { head: [x + hx * k * f, y + hy * k], top: y + (hy - 20) * k };
}
