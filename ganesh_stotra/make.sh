#!/bin/bash
cd "$(dirname "$0")"; PY=${PY:-python3}; mkdir -p out; pids=(); C=(0 240 480 720 963)
for i in 0 1 2 3; do $PY render.py ${C[$i]} ${C[$((i+1))]} out/p$i.mp4 & pids+=($!); done
for p in "${pids[@]}"; do wait $p || exit 1; done
printf "file 'p%d.mp4'\n" 0 1 2 3 > out/list.txt
ffmpeg -v error -y -f concat -safe 0 -i out/list.txt -i assets/stotra.m4a -map 0:v -map 1:a -c:v copy \
 -af "loudnorm=I=-14:TP=-1.5:LRA=11,afade=t=out:st=31.5:d=0.6" -ar 48000 -c:a aac -b:a 192k -t 32.1 -movflags +faststart final/Ganesh_Stotra_Reel.mp4 && echo DONE
