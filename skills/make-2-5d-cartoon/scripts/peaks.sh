#!/bin/bash
# peaks.sh FILE... : seconds from the start of each sound to its loudest 5 ms.
# Feed this to <Hit peak={...}> so the bang lands on the frame, not the start of the file.
for f in "$@"; do
  ffmpeg -v error -i "$f" -ac 1 -ar 8000 -f s16le - | od -An -v -t d2 -w80 | awk -v f="$f" '
    { s=0; for(i=1;i<=NF;i++) s+=$i*$i; s/=NF; if(s>m){m=s;n=NR} }
    END { if(!m){print f": silent"; exit} printf "%s  peak at %.3f s\n", f, (n-1)*0.005 }'
done
