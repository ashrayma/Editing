#!/bin/bash
# Kohli 88+12=100: photos (crest blur + sticker cut-outs) -> best-take VO -> mixed-style composition + soundtrack -> render -> mux -14 LUFS
set -e
cd "$(dirname "$0")"
[ -d assets/u ] || python3 prep_photos.py > /dev/null
python3 build_vo.py
rm -rf reel && mkdir -p reel/media && python3 reel.py
HF=../../anderson/node_modules/.bin/hyperframes
( cd reel && $HF render -o ../out/reel_silent.mp4 -q delivery -w 4 --frames-cache-dir off --video-frame-format jpg --quiet ) || \
( cd reel && $HF render -o ../out/reel_silent.mp4 -q delivery -w 1 --frames-cache-dir off --video-frame-format jpg --quiet )
ffmpeg -nostdin -v error -y -i out/reel_soundtrack.wav -af "loudnorm=I=-14:TP=-1.5:LRA=11" -ar 48000 -c:a aac -b:a 192k out/audio.m4a
mkdir -p final
ffmpeg -nostdin -v error -y -i out/reel_silent.mp4 -i out/audio.m4a -map 0:v -map 1:a -c copy -movflags +faststart final/Kohli_88_plus_12.mp4
echo DONE
