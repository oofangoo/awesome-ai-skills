"""Does the voice really say the script? Speech-to-text of a take or of the finished export, compared line by line.

  python check_words.py out/timeline.json final.mp4          every line at its time in the timeline (needs "text" in each line)
  python check_words.py script.json take.mp3                 a whole take against rows of {id, text}

Prints the overall match and each line under --min (default 0.95), with what was heard. Invented names often score low
because the model has never met them: listen to those lines, and try each name on its own, before you call it a mistake.
Needs faster-whisper. The model runs on this computer.
"""
import argparse, difflib, json, re, sys

ap = argparse.ArgumentParser()
ap.add_argument("script"); ap.add_argument("audio")
ap.add_argument("--min", type=float, default=0.95); ap.add_argument("--model", default="small.en"); ap.add_argument("--lang", default="en")
a = ap.parse_args()
sys.stdout.reconfigure(encoding="utf-8")
norm = lambda s: re.sub(r"[^\w]", "", s.lower())
ratio = lambda x, y: difflib.SequenceMatcher(None, x, y, autojunk=False).ratio()

data = json.load(open(a.script, encoding="utf-8"))
lines = data["lines"] if isinstance(data, dict) else data
timed = all("t0" in l for l in lines)
if any(not l.get("text") for l in lines):
    sys.exit('every line needs its "text"')

from faster_whisper import WhisperModel
segs, _ = WhisperModel(a.model, device="cpu", compute_type="int8").transcribe(a.audio, word_timestamps=True, language=a.lang, condition_on_previous_text=False)
heard = [(norm(w.word), w.start, w.end) for s in segs for w in s.words if norm(w.word)]
want = [(norm(w), i) for i, l in enumerate(lines) for w in l["text"].split() if norm(w)]
if not heard:
    sys.exit("no speech heard")

got = {i: [] for i in range(len(lines))}
if timed:
    for w, s, e in heard:
        for i, l in enumerate(lines):
            if l["t0"] - 0.1 <= (s + e) / 2 < l.get("end", l["t0"] + l.get("dur", 0)) + 0.1:
                got[i].append(w)
else:  # no times: line up the two word lists and give each heard word to the line it falls in
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, [w for w, _ in want], [h[0] for h in heard], autojunk=False).get_opcodes():
        for n, j in enumerate(range(j1, j2)):
            k = min(i1 + n, max(i1, i2 - 1), len(want) - 1)
            got[want[k][1]].append(heard[j][0])

print(f"whole: {ratio([w for w, _ in want], [h[0] for h in heard]):.3f}  script {len(want)} words, heard {len(heard)}")
low = 0
for i, l in enumerate(lines):
    r = ratio("".join(w for w, k in want if k == i), "".join(got[i]))   # letters, so "fire work" still equals "firework"
    if r < a.min:
        low += 1
        print(f"{l.get('id', i)}  {r:.2f}\n   script: {l['text']}\n   heard:  {' '.join(got[i]) or '(nothing)'}")
print(f"{low} of {len(lines)} lines to listen to")
