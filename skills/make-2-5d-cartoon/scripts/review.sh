#!/bin/bash
# review.sh VIDEO OUTDIR : the pictures and facts needed to judge a finished export
set -e
v=$1 o=$2; mkdir -p "$o"
s=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$v"); s=${s%.*}
rows() { local r=$(( ($1 + $2 - 1) / $2 )); echo $(( r < 1 ? 1 : r > $3 ? $3 : r )); }
ffmpeg -y -v error -i "$v" -vf "fps=2,scale=240:-2,tile=8x$(rows $((s * 2)) 8 9)" -frames:v 1 "$o/contact.png"   # flow: two a second, first 36 s
ffmpeg -y -v error -i "$v" -vf "fps=1,scale=360:-2,tile=6x$(rows $s 6 2)" -frames:v 1 "$o/phone.png"             # phone size: first 12 s
ffmpeg -y -v error -i "$v" -vf "select='gt(scene,0.25)',scale=240:-2,tile=8x4" -fps_mode vfr -frames:v 1 "$o/cuts.png" || echo "no cuts found"
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames:format=duration,size -of default=nw=1 "$v"
ffmpeg -nostats -i "$v" -map 0:a -af ebur128=peak=true -f null - 2>&1 | grep -E "^ +(I|Peak):" || echo "no sound track"
