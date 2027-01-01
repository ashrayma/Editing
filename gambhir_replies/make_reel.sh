#!/bin/bash
# Gambhir reel: Shastri / Bhogle / Gavaskar replies -> composition + soundtrack -> HyperFrames render -> mux at -14 LUFS
set -e
cd "$(dirname "$0")"
python3 reel_vo.py
python3 reel.py
( cd reel && npx hyperframes render -o ../out/reel_silent.mp4 -q delivery -w 4 --quiet )
ffmpeg -v error -y -i out/reel_silent.mp4 -i out/reel_soundtrack.wav -map 0:v -map 1:a -c:v libx264 -crf 20 -preset medium \
  -af "loudnorm=I=-14:TP=-1.5:LRA=11" -ar 48000 -c:a aac -b:a 192k -shortest -movflags +faststart final/Gambhir_Replies_Reel.mp4
echo DONE
