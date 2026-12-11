#!/bin/bash
# check_export.sh <file.mp4> [t ...]
# Decodes the whole file, prints size, length, loudness and true peak, and saves a frame
# at each time t (seconds) to <file>_frames/ at 960x540 for review at phone size.
F=${1:?file.mp4}; shift
echo "== decode"
if ffmpeg -v error -i "$F" -f null - 2>&1 | head -5 | grep -q .; then echo "DECODE ERRORS (see above)"; else echo "decode ok"; fi
echo "== streams"
ffprobe -v error -show_entries format=duration:stream=codec_name,width,height,r_frame_rate -of compact "$F"
echo "== loudness"
ffmpeg -hide_banner -nostats -i "$F" -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I|LRA|Peak):" | tail -3
if [ $# -gt 0 ]; then
  D="${F%.*}_frames"; mkdir -p "$D"
  for t in "$@"; do ffmpeg -v error -y -ss "$t" -i "$F" -frames:v 1 -vf scale=960:540 "$D/f_$t.png"; done
  echo "== frames in $D"
fi
