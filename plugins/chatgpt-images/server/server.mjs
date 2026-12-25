#!/usr/bin/env node
// MCP server over stdio. No dependencies, no network access of its own.
import fs from "node:fs";
import readline from "node:readline";
import { checkSetup, defaultOutputDir, jobs, submit } from "./codex.mjs";
import { pngSize, preview } from "./preview.mjs";

const TOOLS = [
  {
    name: "create_image",
    description: "Start generating or editing ONE image with the user's ChatGPT subscription (via Codex). Returns a job_id at once; then call get_image. For several images, start them all first (3 run at a time). Each image uses the user's ChatGPT/Codex allowance.",
    inputSchema: {
      type: "object", required: ["prompt"], additionalProperties: false,
      properties: {
        prompt: { type: "string", description: "Full description: subject, composition, style, lighting, colours, and any exact on-image text in quotes. For edits, say what changes and what must stay the same." },
        name: { type: "string", description: "Short file name without extension. Existing files are never overwritten." },
        aspect_ratio: { type: "string", description: 'Like "16:9", "9:16", "1:1". A request to the model, not a guarantee; exact pixel size cannot be set.' },
        reference_images: { type: "array", maxItems: 5, items: { type: "string" }, description: "Full paths, on the user's computer, of images to edit or to match for character or style." },
        transparent_background: { type: "boolean" },
        output_dir: { type: "string", description: "Full path of the folder on the user's computer to save in. Omit for the default folder." },
      },
    },
    annotations: { title: "Create image", readOnlyHint: false, destructiveHint: false, openWorldHint: true },
  },
  {
    name: "get_image",
    description: "Wait for an image job (up to 45 seconds per call) and return the saved file path with a small preview. If it is still running, call again; images often take a few minutes. Without job_id, lists the jobs since the server started.",
    inputSchema: { type: "object", additionalProperties: false, properties: { job_id: { type: "string" } } },
    annotations: { title: "Get image", readOnlyHint: true },
  },
  {
    name: "check_setup",
    description: "Check that Codex is installed and signed in with ChatGPT, and show the default save folder. Free; generates nothing.",
    inputSchema: { type: "object", additionalProperties: false, properties: {} },
    annotations: { title: "Check setup", readOnlyHint: true },
  },
];

const text = (t, isError = false) => ({ content: [{ type: "text", text: t }], ...(isError ? { isError } : {}) });
const secs = (j) => Math.round(((j.ended ?? Date.now()) - (j.started ?? j.created)) / 1000);

async function call(name, args = {}) {
  if (name === "check_setup") {
    const s = await checkSetup({ fresh: true });
    return text(`${s.message}\nDefault save folder: ${defaultOutputDir()}`, !s.ok);
  }
  if (name === "create_image") {
    const s = await checkSetup();
    if (!s.ok) return text(s.message, true);
    const job = submit(args);
    return text(`Started job ${job.id} (${job.status}). Call get_image with this job_id.`);
  }
  if (name === "get_image") {
    if (!args.job_id) {
      return text([...jobs.values()].map((j) => `${j.id}  ${j.status}  ${secs(j)}s  ${j.file ?? j.error ?? j.spec.name}`).join("\n") || "No jobs yet.");
    }
    const job = jobs.get(args.job_id);
    if (!job) return text("Unknown job_id. Jobs are forgotten when Claude restarts; finished images stay in the save folder.", true);
    let t; await Promise.race([job.done, new Promise((r) => { t = setTimeout(r, 45_000); })]); clearTimeout(t);
    if (job.status === "failed") return text(`Job ${job.id} failed. ${job.error}`, true);
    if (job.status !== "done") return text(`Job ${job.id} is still ${job.status} after ${secs(job)}s. Call get_image again.`);
    const buf = fs.readFileSync(job.file), size = pngSize(buf);
    let note = "";
    if (size && job.spec.aspect) {
      const [a, b] = job.spec.aspect.split(":").map(Number);
      if (Math.abs(size.width / size.height / (a / b) - 1) > 0.03) note = `\nNote: asked for ${job.spec.aspect}, but the shape differs. Crop it or try again.`;
    }
    const res = text(`Saved: ${job.file}\nSize: ${size ? `${size.width}x${size.height}` : "unknown"}, took ${secs(job)}s${note}`);
    const small = preview(buf);
    if (small) res.content.push({ type: "image", data: small.toString("base64"), mimeType: "image/png" });
    return res;
  }
  throw Object.assign(new Error(`Unknown tool: ${name}`), { code: -32602 });
}

const send = (m) => process.stdout.write(JSON.stringify({ jsonrpc: "2.0", ...m }) + "\n");

readline.createInterface({ input: process.stdin }).on("line", async (line) => {
  let m; try { m = JSON.parse(line); } catch { return; }
  if (m.id === undefined || !m.method) return;
  try {
    if (m.method === "initialize") {
      send({ id: m.id, result: { protocolVersion: m.params?.protocolVersion ?? "2025-06-18", capabilities: { tools: {} }, serverInfo: { name: "chatgpt-images", version: "0.1.0" } } });
    } else if (m.method === "ping") send({ id: m.id, result: {} });
    else if (m.method === "tools/list") send({ id: m.id, result: { tools: TOOLS } });
    else if (m.method === "tools/call") {
      let result;
      try { result = await call(m.params?.name, m.params?.arguments); }
      catch (e) { if (e.code === -32602) throw e; result = text(e.message, true); }
      send({ id: m.id, result });
    } else send({ id: m.id, error: { code: -32601, message: "Method not found" } });
  } catch (e) { send({ id: m.id, error: { code: e.code ?? -32603, message: e.message } }); }
});
