---
name: chatgpt-images
description: >
  This skill should be used when the user asks to "generate an image", "make a thumbnail",
  "create an illustration", "edit this image", "use ChatGPT for the image", "use Codex to make
  an image", or needs a scene, character, cover, background, logo idea or cutout produced as a
  picture. Uses the user's ChatGPT subscription through Codex, with no API key.
---

# ChatGPT images

Use the `create_image`, `get_image` and `check_setup` tools of the `chatgpt-images` server. It runs on the user's own computer. If the tools are missing, say that the Claude desktop app must be open with this plugin enabled; do not substitute another image service without asking.

## Workflow

1. Settle what the image is for and its shape: 16:9 for a YouTube video or thumbnail, 9:16 for Shorts, Reels and TikTok, 1:1 or 4:5 for feed posts. Ask only if a wrong guess would waste a generation.
2. Write the prompt (below) and call `create_image`. It returns a job id at once.
3. Call `get_image` until the job is done. Each call waits up to 45 seconds, and an image can take a few minutes. "Still running" is normal: never start the same image again.
4. Look at the preview before reporting. Check the subject, any on-image text letter by letter, hands and faces, and the shape. State a visible flaw plainly.
5. Give the saved file path.

For a set, start every job first, then collect them; three run at a time.

## Allowance

Each image uses several times more of the user's ChatGPT/Codex allowance than a text message. Make the number asked for. Confirm before starting more than 6. Fix one flawed image with an edit rather than regenerating a set. If a usage limit is reported, stop, pass on any reset time, and do not retry.

## Prompts

Write one self-contained description: subject and action, setting, composition and framing, style or medium, lighting, palette, then what to avoid. Keep the user's own wording and specifics.

- On-image text: put the exact words in quotes, and say where they go and how large. Keep it short. For Thai, vowels and tone marks are easily misplaced, so compare the result character by character with the request. If it is wrong twice, suggest an image without text and adding the text in an editor.
- Thumbnails: one clear focal point, strong contrast, room for the title, readable when small.
- Cutouts: set `transparent_background` to true.

## Consistent characters and edits

Pass full paths on the user's computer in `reference_images` (up to 5) and give each a role: "Image 1 is the character; keep the face, outfit and line style exactly. Image 2 is the background." For a series, get one approved character image first and pass that same file every time. Do not chain each output into the next, because small changes build up.

For an edit, state the change and then what must stay the same.

An image attached to the chat is not on the user's computer. Ask for its location there, or save it to a connected folder first.

## Limits

- The image model and exact pixel size are chosen by Codex. `aspect_ratio` is a request; the result reports the real size.
- Do not depict real people deceptively, and do not copy protected characters or artwork.

## Credits

Running `codex exec` comes from [gpt-image-bridge](https://github.com/oakplank/gpt-image-bridge) (oakplank, MIT). Reference images and never overwriting a file come from [gptimage](https://github.com/Connected-Mate/gptimage) (Connected-Mate, MIT). The code was written here.

## Problems

Call `check_setup` first and relay its instructions. The user runs `codex login` themselves; never ask for a password, code or token. If Codex is signed in with an API key, the plugin refuses to run, so that nothing is billed per image.
