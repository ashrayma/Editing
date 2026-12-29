#!/bin/bash
# Renders in 4 parallel parts, then joins them to the original Chalisa audio.
cd "$(dirname "$0")"; PY=${PY:-python3}; N=5367; pids=()
for i in 0 1 2 3; do a=$((i*23*60)); b=$(((i+1)*23*60)); [ $i = 3 ] && b=$N
  $PY render.py $a $b out/p$i.mp4 & pids+=($!); done
for p in "${pids[@]}"; do wait $p || exit 1; done
printf "file 'p%d.mp4'\n" 0 1 2 3 > out/list.txt
ffmpeg -v error -y -f concat -safe 0 -i out/list.txt -i assets/chalisa.m4a -map 0:v -map 1:a -c:v copy \
 -af "loudnorm=I=-14:TP=-1.5:LRA=11,afade=t=out:st=178.3:d=0.6" -ar 48000 -c:a aac -b:a 192k -t 178.9 -movflags +faststart final/Hanuman_Chalisa_Reel.mp4 && echo DONE
