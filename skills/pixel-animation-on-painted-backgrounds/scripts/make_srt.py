"""make_srt.py <timeline.json> <out.srt>

Caption file from the timeline's caption chunks: the script's wording, timed to the voice.
Each cue lasts at least 0.5 s and never runs into the next one.
"""
import json, sys

if len(sys.argv) < 3:
    sys.exit(__doc__)
T = json.load(open(sys.argv[1], encoding="utf-8"))

def ts(t):
    ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"

subs = [s for line in T["lines"] for s in line["subs"]]
out = []
for i, s in enumerate(subs):
    end = max(s["t1"], s["t0"] + 0.5)
    if i + 1 < len(subs):
        end = min(end, subs[i + 1]["t0"])
    out.append(f"{i + 1}\n{ts(s['t0'])} --> {ts(end)}\n{s['text']}\n")
open(sys.argv[2], "w", encoding="utf-8").write("\n".join(out))
print(len(subs), "cues")
