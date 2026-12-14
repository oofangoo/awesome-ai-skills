"""Capture a real WebGL viewer at two sizes, with recorded control changes.

Usage: python review.py URL shots.json new-output-directory
Needs Python 3.10+, Playwright, Chromium and Pillow. Only use on a viewer you control.
"""
from __future__ import annotations

import argparse
import io
import json
import os
from pathlib import Path
import re
import time
from urllib.parse import urlsplit

from PIL import Image, ImageChops, ImageOps, ImageStat, ImageDraw
from playwright.sync_api import sync_playwright

# Count actual drawing commands. This diagnostic hook adds overhead. Remove it for timing runs.
OBSERVER = """
(() => {
  const calls = new WeakMap()
  window.__sceneDraws = canvas => calls.get(canvas) || 0
  for (const type of [window.WebGLRenderingContext, window.WebGL2RenderingContext]) {
    if (!type) continue
    for (const op of ['drawArrays','drawElements','drawElementsInstanced','drawArraysInstanced']) {
      const fn = type.prototype[op]
      if (!fn) continue
      type.prototype[op] = function (...args) {
        const result = fn.apply(this, args)
        calls.set(this.canvas, (calls.get(this.canvas) || 0) + 1)
        return result
      }
    }
  }
})()
"""


def visible_frame(page, canvas, poster, timeout):
    page.wait_for_function("""([canvas, poster]) => {
      const c = document.querySelector(canvas)
      if (!c || !c.width || !c.height || !window.__sceneDraws(c)) return false
      const box = c.getBoundingClientRect()
      const style = getComputedStyle(c)
      if (box.width < 1 || box.height < 1 || style.visibility === 'hidden' ||
          Number(style.opacity) < .9) return false
      const p = poster && document.querySelector(poster)
      if (!p) return true
      const s = getComputedStyle(p)
      return s.display === 'none' || s.visibility === 'hidden' || Number(s.opacity) < .02
    }""", arg=[canvas, poster], timeout=timeout)
    page.evaluate("() => document.fonts.ready")


def perform(page, step):
    if "viewport" in step:
        w, h = step["viewport"]
        page.set_viewport_size({"width": w, "height": h})
    if "click" in step:
        page.locator(step["click"]).click()
    if "press" in step:
        page.keyboard.press(step["press"])
    if "drag" in step:
        x0, y0, x1, y1 = step["drag"]
        page.mouse.move(x0, y0)
        page.mouse.down()
        page.mouse.move(x1, y1, steps=5)
        page.mouse.up()
    if "expect" in step:
        page.locator(step["expect"]).wait_for(state="visible")
    page.evaluate("() => new Promise(done => requestAnimationFrame(() => requestAnimationFrame(() => done(true))))")
    page.wait_for_timeout(step.get("settle_ms", 300))


def centre(frame):
    w, h = frame.size
    return frame.crop((w // 5, h // 5, 4 * w // 5, 4 * h // 5)).resize((192, 128))


def inspect(page, url, spec, out, report, timeout):
    canvas = spec.get("canvas", "canvas")
    steps = spec["shots"]
    if not steps:
        raise ValueError("At least one shot is required")
    results, failures = report["shots"], report["issues"]
    page.set_default_timeout(timeout)
    page.add_init_script(OBSERVER)
    page.on("pageerror", lambda e: failures.append(str(e)[:400]))
    page.on("console", lambda m: failures.append(m.text[:400]) if m.type == "error" else None)
    page.on("response", lambda r: failures.append(
        f"HTTP {r.status} {urlsplit(r.url).path[:160]}") if r.status >= 400 else None)
    started = time.perf_counter()
    page.goto(url, wait_until="domcontentloaded")
    page.locator(spec["ready"]).first.wait_for(state="attached")
    visible_frame(page, canvas, spec.get("poster"), timeout)
    report["ready_seconds"] = round(time.perf_counter() - started, 2)
    target = page.locator(canvas)
    report["renderer"] = target.evaluate("""c => {
       const gl=c.getContext('webgl2') || c.getContext('webgl')
       if (!gl) return 'unavailable'
       const info=gl.getExtension('WEBGL_debug_renderer_info')
       return gl.getParameter(info ? info.UNMASKED_RENDERER_WEBGL : gl.RENDERER)
    }""")
    images = {}
    sheet = Image.new("RGB", (960, ((len(steps) + 1) // 2) * 322), "#141719")
    draw = ImageDraw.Draw(sheet)
    for idx, shot in enumerate(steps):
        name = shot["name"]
        if not re.fullmatch(r"[A-Za-z0-9_-]{1,60}", name) or name in images or name == "sheet":
            raise ValueError("Use a unique, simple shot name other than sheet")
        prior = target.evaluate("c => window.__sceneDraws(c)")
        perform(page, shot)
        visible_frame(page, canvas, spec.get("poster"), timeout)
        frame = Image.open(io.BytesIO(page.screenshot(path=out / (name + ".png")))).convert("RGB")
        count = target.evaluate("c => window.__sceneDraws(c)")
        crop = centre(frame)
        record = {"name": name, "viewport": frame.size, "draws_since_input": count - prior}
        if max(ImageStat.Stat(crop).stddev) < 2:
            failures.append(name + " has an almost uniform centre. Check for a blank render.")
        if "compare" in shot:
            reference = images[shot["compare"]]
            if reference.size != frame.size:
                raise ValueError("Compare frames of the same dimensions")
            diff = ImageChops.difference(crop, centre(reference))
            delta = sum(ImageStat.Stat(diff).mean) / 3
            record["mean_rgb_change"] = round(delta, 3)
            if count <= prior or delta < shot.get("min_delta", 1):
                failures.append(name + " did not visibly redraw. Check input, timing and the cover.")
        images[name] = frame
        results.append(record)
        tile = ImageOps.contain(frame, (468, 288))
        x, y = (idx % 2) * 480, (idx // 2) * 322
        sheet.paste(tile, (x + (480 - tile.width) // 2, y + (288 - tile.height) // 2))
        draw.text((x + 10, y + 293), name, fill="#eee5cc")
        sheet.save(out / "sheet.jpg", quality=93)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url")
    parser.add_argument("spec", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--timeout", type=int, default=90, help="Seconds per wait")
    parser.add_argument("--mesa", action="store_true", help="Use Mesa EGL on headless Linux")
    args = parser.parse_args()
    spec = json.loads(args.spec.read_text(encoding="utf-8"))
    args.output.mkdir(exist_ok=False, parents=True)
    report = {"shots": [], "issues": []}
    flags = []
    if args.mesa:
        os.environ.update(EGL_PLATFORM="surfaceless", LIBGL_ALWAYS_SOFTWARE="1")
        flags = ["--use-gl=angle", "--use-angle=gl-egl", "--enable-gpu", "--ozone-platform=headless", "--ignore-gpu-blocklist"]
    try:
        with sync_playwright() as api:
            browser = api.chromium.launch(executable_path=os.getenv("CHROMIUM_BIN"), args=flags)
            w, h = spec.get("viewport", [1280, 720])
            page = browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
            inspect(page, args.url, spec, args.output, report, args.timeout * 1000)
            browser.close()
    except Exception as error:
        report["issues"].append(str(error)[:600])
    finally:
        output = json.dumps(report, indent=2)
        (args.output / "report.json").write_text(output + "\n", encoding="utf-8")
        print(output)
    if report["issues"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
