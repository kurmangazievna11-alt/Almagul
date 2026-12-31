#!/bin/bash
# bash Мәтін/multfilm/render.sh <аты> <нұсқа>   (алдымен dauys.py)
set -e; N=$1; D=.matin/$N; T=$(python3 -c "import json;print(int(json.load(open('$D/tl.json'))['dur']*30))")
P=(); for i in 0 1 2 3; do node Мәтін/multfilm/render.js $D/tl.json $D/p$i.mp4 --range $((T*i/4)) $((T*(i+1)/4)) & P+=($!); done
for p in "${P[@]}"; do wait $p; done
for i in 0 1 2 3; do echo "file 'p$i.mp4'"; done > $D/list.txt
O="Дайын/${N}_v$2.mp4"; [ -e "$O" ] && { echo "бар: $O"; exit 1; }
ffmpeg -v error -f concat -i $D/list.txt -i $D/mix.wav -c:v copy -af loudnorm=I=-15:TP=-1.5,aresample=48000,alimiter=limit=0.84:level=false -ar 48000 -c:a aac -b:a 192k -shortest -movflags +faststart "$O"
ls -la "$O"; ffprobe -v error -count_packets -show_entries stream=codec_name,nb_read_packets,duration -of csv "$O"
