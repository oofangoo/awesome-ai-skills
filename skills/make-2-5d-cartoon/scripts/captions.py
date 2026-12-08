"""Group Whisper's word timings into 1 or 2 word captions, in frames.

whisper voice.wav --model small --word_timestamps True --output_format json --output_dir captions
python captions.py captions/voice.json captions.json --fps 30 --stress dropped,earthquake

Read the result against the script: Whisper mishears names and drops punctuation. Correct the
words in captions.json by hand and leave the frames alone.
"""
import argparse, json, re

ap = argparse.ArgumentParser()
ap.add_argument("whisper_json")
ap.add_argument("out")
ap.add_argument("--fps", type=float, default=30)
ap.add_argument("--stress", default="", help="comma-separated words that pop")
ap.add_argument("--max-chars", type=int, default=12, help="longest two-word caption")
a = ap.parse_args()
plain = lambda w: re.sub(r"[^\w']", "", w).lower()
stress = {plain(w) for w in a.stress.split(",") if w}
with open(a.whisper_json) as f:
    words = [w for s in json.load(f)["segments"] for w in s["words"]]
if not words:
    raise SystemExit("No word timings: run whisper with --word_timestamps True")
unknown = stress - {plain(w["word"]) for w in words}
if unknown:
    print("Not heard by Whisper, so nothing pops on:", ", ".join(sorted(unknown)))

groups = []
for w in words:
    text = w["word"].strip()
    last = groups[-1] if groups else None
    joins = (last and len(last["w"]) == 1 and w["start"] - last["end"] < .2
             and not re.search(r"[.,!?;:]$", last["w"][0])
             and len(last["w"][0]) + 1 + len(text) <= a.max_chars)
    if joins:
        last["w"].append(text)
        last["end"] = w["end"]
    else:
        groups.append(dict(w=[text], start=w["start"], end=w["end"]))
out = []
for i, g in enumerate(groups):
    start = round(g["start"] * a.fps)
    end = max(start + 1, round(g["end"] * a.fps))
    if i + 1 < len(groups):
        nxt = round(groups[i + 1]["start"] * a.fps)
        end = nxt if nxt - end < 6 else end     # close short gaps so captions cut, not blink
    out.append(dict(text=" ".join(x.rstrip(".,;:") for x in g["w"]), start=start, end=end,
                    pop=any(plain(x) in stress for x in g["w"])))
with open(a.out, "w") as f:
    json.dump(out, f, indent=1, ensure_ascii=False)
for c in out:
    print(f"{c['start']:5d} {c['end']:5d} {'POP ' if c['pop'] else '    '}{c['text']}")
