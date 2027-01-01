#!/bin/bash
# v2: join the chunks, lay soundtrack2 under them, loudness-normalise to -14 LUFS
set -e
cd "$(dirname "$0")"
n=$(python3 -c "import json;print(len(json.load(open('out/chunks.json'))))")
: > out/concat.txt
for k in $(seq 0 $((n-1))); do echo "file 'c$k.mp4'" >> out/concat.txt; done
ffmpeg -v error -y -f concat -safe 0 -i out/concat.txt -c copy out/video_silent.mp4
ffmpeg -v error -y -i out/soundtrack.wav -af "loudnorm=I=-14:TP=-1.5:LRA=11" -ar 48000 -c:a aac -b:a 192k out/audio.m4a
mkdir -p final
ffmpeg -v error -y -i out/video_silent.mp4 -i out/audio.m4a -map 0:v -map 1:a -c:v libx264 -crf 21 -preset medium -pix_fmt yuv420p \
  -c:a copy -shortest -movflags +faststart final/SirKane_Knighthood.mp4
ffprobe -v error -show_entries format=duration,size -of csv=p=0 final/SirKane_Knighthood.mp4
