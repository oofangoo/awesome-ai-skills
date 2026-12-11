#!/bin/bash
# render_parts.sh <out.mp4> <audio.wav>
# Renders the timeline in N equal time ranges at once, joins them and adds the sound.
# Run from the project root. Settings (environment):
#   MAIN=pix/main.mjs   TIMELINE=out/timeline.json   N=4   PARTS="0 1 2 3" (render only these again)
#   SIZE=960x540        FPS=30                       CRF=18
# main.mjs must write raw RGBA frames for --from A --to B to stdout (see references/engine.md).
set -e
OUT=${1:?out.mp4}; AUDIO=${2:?audio.wav}
MAIN=${MAIN:-pix/main.mjs}; TL=${TIMELINE:-out/timeline.json}; N=${N:-4}
SIZE=${SIZE:-960x540}; FPS=${FPS:-30}; CRF=${CRF:-18}
TOTAL=$(node -e "console.log(JSON.parse(require('fs').readFileSync('$TL','utf8')).total)")
mkdir -p out/parts
bound() { node -e "const T=$TOTAL,N=$N,i=$1;console.log(i>=N?T:Math.round(T*i/N*$FPS)/$FPS)"; }
for i in ${PARTS:-$(seq 0 $((N-1)))}; do
  A=$(bound $i); B=$(bound $((i+1)))
  node "$MAIN" --from "$A" --to "$B" | ffmpeg -hide_banner -loglevel error -y -f rawvideo -pix_fmt rgba -s "$SIZE" -r "$FPS" -i - \
    -vf scale=1920:1080:flags=neighbor -c:v libx264 -crf "$CRF" -tune animation -pix_fmt yuv420p "out/parts/part$i.mp4" &
done
wait
: > out/parts/list.txt
for i in $(seq 0 $((N-1))); do echo "file 'part$i.mp4'" >> out/parts/list.txt; done
ffmpeg -hide_banner -loglevel error -y -f concat -safe 0 -i out/parts/list.txt -i "$AUDIO" -map 0:v -map 1:a \
  -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart "$OUT"
echo "RENDER_DONE $OUT"
