#!/bin/bash
# join the rendered chunks, lay the soundtrack under them, loudness-normalise, final encode
set -e
cd "$(dirname "$0")"
n=$(python3 -c "import json;print(len(json.load(open('out/chunks.json'))))")
: > out/concat.txt
for k in $(seq 0 $((n-1))); do echo "file 'c$k.mp4'" >> out/concat.txt; done
ffmpeg -v error -y -f concat -safe 0 -i out/concat.txt -c copy out/video_silent.mp4
mkdir -p final
ffmpeg -v error -y -i out/video_silent.mp4 -i out/soundtrack.wav -map 0:v -map 1:a \
  -c:v libx264 -crf 20 -preset medium -pix_fmt yuv420p -af "loudnorm=I=-14:TP=-1.5:LRA=11" -ar 48000 -c:a aac -b:a 192k \
  -shortest -movflags +faststart final/Rohit_Documentary_final.mp4
ffprobe -v error -show_entries format=duration,size -of csv=p=0 final/Rohit_Documentary_final.mp4
