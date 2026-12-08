# Tools

Read what an installer does before you run it. Check licences again before commercial use.

| Job | Tool | Licence and notes |
|---|---|---|
| Set, light, animation | [Blender](https://www.blender.org) 5 | GPL. What you make with it is yours |
| Let an agent drive Blender | [MCP for Blender](https://github.com/ahujasid/mcp-for-blender) | GPL-3.0. Optional: `blender -b -P script.py` does the same without it. It can run any code in Blender, so keep it on this computer only. Set `DISABLE_TELEMETRY=true` to switch off usage reports |
| Materials | [Poly Haven](https://polyhaven.com) | CC0 |
| SVG parts to PNG | `resvg-py`, `pillow` | Used by `parts_to_png.py` |
| Word times | [Whisper](https://github.com/openai/whisper) | MIT. Runs on the computer |
| Captions and assembly | [Remotion](https://www.remotion.dev) | Own licence: free for individuals and small companies, paid for larger ones. Read its terms |
| Sound effects | [earshot](https://github.com/Leonxlnx/earshot) | MIT. Check the licence of each sound it returns |
| Motion principles | [motion-design-skill](https://github.com/LottieFiles/motion-design-skill) | MIT. Further reading |
| Cutting, checking | [ffmpeg](https://ffmpeg.org) | LGPL or GPL, depending on the build |

## Without a screen

Blender's connector needs a window. On a server, start a virtual screen with `Xvfb` and run Blender on it. Background jobs (`blender -b`) need no screen.
