import test from 'node:test'
import assert from 'node:assert/strict'
import { fitFov, inspectLeg, sampleShot } from './director.mjs'

const a = { azimuth: 170, radius: 7, height: 1, lookY: 3, fov: 50 }
const b = { ...a, azimuth: -170, height: 5, radius: 9, fov: 40 }
const close = (x, y) => assert.ok(Math.abs(x-y)<1e-8)

test('cross the angle seam on the short arc and respect the pivot', () => {
  const pose = sampleShot(a, b, 1, 2, [2, 1, 4])
  close(pose.eye[0], 2)
  close(pose.eye[1], 4)
  close(pose.eye[2], -4)
  close(pose.distance, 8)
  assert.deepEqual(pose.target, [2, 4, 4])
})
test('clamp the clock and reject impossible lens fits', () => {
  close(sampleShot(a, b, -1, 2).fov, 50)
  close(sampleShot(a, b, 3, 2).fov, 40)
  assert.throws(() => fitFov(2, 2, 1))
  assert.throws(() => sampleShot(a, b, 1, 0))
  assert.ok(fitFov(2, 8, 0.5) > fitFov(2, 8, 1.5))
})
test('find an obstruction between otherwise clear endpoints', () => {
  const hits = inspectLeg(a, b, 2, ({eye}) => Math.abs(eye[0]) < 0.05 ? 'column' : null)
  assert.ok(hits.some(hit => hit.time === 1 && hit.reason === 'column'))
  assert.ok(hits.every(hit => hit.time > 0 && hit.time < 2))
})
