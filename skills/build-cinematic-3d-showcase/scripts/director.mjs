// Metres, seconds, vertical FOV and azimuth in degrees. Y is up.
// Positive azimuth moves the camera from +Z towards +X. No rendering dependencies.
const rad = Math.PI / 180
const clamp = (x, lo, hi) => Math.min(hi, Math.max(lo, x))
const lerp = (a, b, u) => a + (b - a) * u
const range = (v, min, max) => Number.isFinite(v) && v > min && v < max

function validate(shot) {
  const { azimuth, radius, height, lookY, fov } = shot
  if (![azimuth, height, lookY].every(Number.isFinite) ||
      !range(radius, 0, Infinity) || !range(fov, 0, 180)) {
    throw new RangeError('Check shot radius, angles and heights')
  }
}

// Fit a sphere centred on the optical axis. Fraction is the allowed share
// of the limiting image dimension, for example 0.88 for 6% margin per side.
export function fitFov(radius, distance, aspect, fraction = 0.88) {
  if (!range(radius, 0, distance) || !Number.isFinite(distance) ||
      !range(aspect, 0, Infinity) || !Number.isFinite(fraction) || fraction <= 0 || fraction > 1)
    throw new RangeError('Place the camera outside the sphere and use a positive aspect and margin')
  const halfAngle = Math.asin(radius / distance)
  return 2 * Math.atan(Math.tan(halfAngle) / (fraction * Math.min(1, aspect))) / rad
}

// Blend around a shared vertical axis. Pass one fixed pivot for the entire leg.
// For very large changes of lens or axis, use a cut or a waypoint.
export function sampleShot(a, b, elapsed, duration, pivot = [0, 0, 0]) {
  validate(a)
  validate(b)
  if (!range(duration, 0, Infinity) || !Number.isFinite(elapsed) ||
      pivot.length !== 3 || !pivot.every(Number.isFinite)) {
    throw new RangeError('Invalid clock, duration or pivot')
  }
  const t = clamp(elapsed / duration, 0, 1)
  const u = t * t * t * (10 + t * (6 * t - 15))
  const delta = (b.azimuth - a.azimuth) * rad
  const angle = a.azimuth * rad + Math.atan2(Math.sin(delta), Math.cos(delta)) * u
  const radius = lerp(a.radius, b.radius, u)
  const height = lerp(a.height, b.height, u)
  const lookY = lerp(a.lookY, b.lookY, u)
  const [x, y, z] = pivot
  // Linear focal length for a fixed sensor.
  const focal = lerp(1 / Math.tan(a.fov * rad / 2), 1 / Math.tan(b.fov * rad / 2), u)
  return {
    eye: [x + radius * Math.sin(angle), y + height, z + radius * Math.cos(angle)],
    target: [x, y + lookY, z],
    distance: Math.hypot(radius, height - lookY),
    fov: 2 * Math.atan(1 / focal) / rad
  }
}

export function applyShot(camera, pose, aspect, minFov = 0) {
  if (!range(aspect, 0, Infinity) || !Number.isFinite(minFov) || minFov < 0 || minFov >= 180)
    throw new RangeError('Invalid camera framing')
  camera.aspect = aspect
  camera.fov = Math.max(pose.fov, minFov)
  camera.position.set(...pose.eye)
  camera.lookAt(...pose.target)
  camera.updateProjectionMatrix()
  camera.updateMatrixWorld()
}

// Sample the transition, including both endpoints. Supply a project-specific
// check returning a defect string or null. Tests at fixed steps can miss thin obstacles.
export function inspectLeg(a, b, duration, check, hz = 24, pivot = [0, 0, 0]) {
  const count = Math.ceil(duration * hz)
  if (!range(hz, 0, Infinity) || !Number.isSafeInteger(count) || count < 1)
    throw new RangeError('Invalid sampling rate or duration')
  const defects = []
  for (let i = 0; i <= count; i++) {
    const time = duration * (i / count)
    const pose = sampleShot(a, b, time, duration, pivot)
    const reason = check(pose, time)
    if (reason) defects.push({ time, eye: pose.eye, reason })
  }
  return defects
}
