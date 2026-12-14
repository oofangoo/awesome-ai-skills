/** Call immediately after the final pass. Save the row and the corresponding PNG together. */
export function captureView(renderer, camera, name, file, time, focus = [0.5, 0.5]) {
  if (!name || !file || !Number.isFinite(time)) throw new TypeError("Supply a view name, file and time");
  const canvas = renderer.domElement;
  if (!canvas.width || !canvas.height || renderer.getContext().isContextLost()) {
    throw new Error("The WebGL canvas is unavailable");
  }
  if (renderer.getRenderTarget() !== null) throw new Error("Finish rendering to the canvas first");
  const png = canvas.toDataURL("image/png");
  if (!png.startsWith("data:image/png;base64,")) throw new Error("PNG export failed");
  const record = {name, file, time, focus,
    world: camera.matrixWorld.toArray(), projection: camera.projectionMatrix.toArray()};
  return {record, png};
}
