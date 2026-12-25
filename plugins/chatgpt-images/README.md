# ChatGPT Images

Lets Claude generate and edit images with your ChatGPT subscription. It runs OpenAI's official Codex CLI on your computer. There is no API key, and the plugin never reads your login.

## Set up once

You need [Node.js](https://nodejs.org) 20 or newer and a paid ChatGPT plan that includes Codex image generation.

```
npm install -g @openai/codex@latest
codex login
```

Choose **Sign in with ChatGPT**. Then install the plugin. In Claude Code:

```
/plugin install chatgpt-images --marketplace oofangoo/awesome-ai-skills
```

Restart Claude and ask: "Check my ChatGPT image setup."

## Good to know

- Images are saved in `ChatGPT Images` inside your Pictures folder (or Documents, if there is no Pictures folder). Set the environment variable `CHATGPT_IMAGES_DIR` to change this, or name a folder when you ask.
- Images count toward your Codex allowance. If you have bought ChatGPT credits, OpenAI may use them once the allowance runs out.
- API keys in your environment are ignored, and an API-key login is refused.
- Codex runs with a read-only sandbox, its shell tool off, and your personal Codex config ignored.
- Codex picks the image model and pixel size.
- If Codex is installed somewhere unusual, set `CODEX_BIN` to the full path of the program.

## Credits

The approach of running `codex exec` was informed by [oakplank/gpt-image-bridge](https://github.com/oakplank/gpt-image-bridge), and the reference-image and no-overwrite behaviour by [Connected-Mate/gptimage](https://github.com/Connected-Mate/gptimage) (both MIT). The code here is new.
