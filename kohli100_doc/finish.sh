#!/bin/bash
# join the rendered chunks, lay the soundtrack under them, loudness-normalise (-14 LUFS), final encodes
#   final/Kohli100_final.mp4  master (crf 20, ~80 MB: small enough to share as is)
set -e
cd "$(dirname "$0")"
n=$(python3 -c "import json;print(len(json.load(open('out/chunks.json'))))")
: > out/concat.txt
for k in $(seq 0 $((n-1))); do echo "file 'c$k.mp4'" >> out/concat.txt; done
ffmpeg -v error -y -f concat -safe 0 -i out/concat.txt -c copy out/video_silent.mp4
ffmpeg -v error -y -i out/soundtrack.wav -af "loudnorm=I=-14:TP=-1.5:LRA=11" -ar 48000 -c:a aac -b:a 192k out/audio_full.m4a
mkdir -p final
ffmpeg -v error -y -i out/video_silent.mp4 -i out/audio_full.m4a -map 0:v -map 1:a -c:v libx264 -crf 20 -preset medium -pix_fmt yuv420p \
  -c:a copy -shortest -movflags +faststart final/Kohli100_final.mp4
for f in final/*.mp4; do echo "$f $(ffprobe -v error -show_entries format=duration,size -of csv=p=0 $f)"; done
