// One horizontal, one-sided mirror for a conventional WebGL perspective camera.
// T is the application's THREE namespace. Supply a render target and its consumer meshes.
export function createPlanarPass(T, target, hide) {
  if (!target?.isWebGLRenderTarget || !Array.isArray(hide) || !hide.length)
    throw new TypeError('Supply a render target and meshes to hide while rendering it')
  const camera = new T.PerspectiveCamera()
  const viewProjection = new T.Matrix4()
  const eye = new T.Vector3(), aim = new T.Vector3(), up = new T.Vector3()
  const cut = new T.Plane(), clip = new T.Vector4(), opposite = new T.Vector4()
  let drawing = false
  function update(renderer, scene, source, level = 0, bias = 0.001) {
    if (drawing) throw new Error('Call the mirror pass once before the main draw')
    if (!source.isPerspectiveCamera || renderer.xr?.isPresenting ||
        renderer.capabilities.reverseDepthBuffer || renderer.capabilities.logarithmicDepthBuffer)
      throw new Error('Use a standard WebGL perspective camera and depth convention')
    source.updateWorldMatrix(true, false)
    eye.setFromMatrixPosition(source.matrixWorld)
    if (eye.y <= level + bias) return false
    aim.set(0, 0, -1).transformDirection(source.matrixWorld)
    up.set(0, 1, 0).transformDirection(source.matrixWorld)
    eye.y = 2 * level - eye.y
    aim.y = -aim.y
    // Preserve horizontal orientation. Project world points with the returned matrix.
    up.set(-up.x, up.y, -up.z)
    camera.copy(source, false)
    camera.position.copy(eye)
    camera.up.copy(up)
    camera.scale.set(1, 1, 1)
    camera.matrixAutoUpdate = camera.matrixWorldAutoUpdate = true
    camera.lookAt(aim.add(eye))
    camera.updateMatrixWorld(true)

    // Replace the near plane by the water plane. The opposite far corner stays on z = w.
    cut.normal.set(0, 1, 0)
    cut.constant = -level - bias
    cut.applyMatrix4(camera.matrixWorldInverse)
    clip.set(cut.normal.x, cut.normal.y, cut.normal.z, cut.constant)
    opposite.set(Math.sign(clip.x) || 1, Math.sign(clip.y) || 1, 1, 1)
      .applyMatrix4(camera.projectionMatrixInverse)
    const d = clip.dot(opposite)
    if (d < 1e-6) return false
    clip.multiplyScalar(2 / d)
    const m = camera.projectionMatrix.elements
    for (let i = 0; i < 4; i++) m[4*i+2] = clip.getComponent(i) - m[4*i+3]
    camera.projectionMatrixInverse.copy(camera.projectionMatrix).invert()
    viewProjection.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse)
    const prior = renderer.getRenderTarget()
    const face = renderer.getActiveCubeFace(), mip = renderer.getActiveMipmapLevel()
    const visible = hide.map(obj => obj.visible)
    drawing = true
    try {
      hide.forEach(obj => { obj.visible = false })
      renderer.setRenderTarget(target)
      if (!renderer.autoClear) renderer.clear()
      renderer.render(scene, camera)
    } finally {
      hide.forEach((obj, i) => { obj.visible = visible[i] })
      renderer.setRenderTarget(prior, face, mip)
      drawing = false
    }
    return true
  }
  return { update, viewProjection, texture: target.texture }
}
