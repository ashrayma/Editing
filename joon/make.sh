#!/bin/bash
# build_vo.py + build_assets.py (once) -> reel.py -> HyperFrames render -> mux with the soundtrack at -14 LUFS
set -e
cd "$(dirname "$0")"
python3 reel.py
( cd reel && ../../doc_video/node_modules/.bin/hyperframes render -o ../out/silent.mp4 -q delivery -w 4 )
mkdir -p final
ffmpeg -v error -y -i out/silent.mp4 -i out/soundtrack.wav -map 0:v -map 1:a -c:v copy \
  -af "loudnorm=I=-14:TP=-1.5:LRA=11" -ar 48000 -c:a aac -b:a 256k -shortest -movflags +faststart final/JoonReel.mp4
echo DONE
