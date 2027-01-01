#!/bin/bash
# Kohli 57th ODI ton tribute: photos (crest blur) -> best-take VO -> composition + soundtrack -> render -> mux -14 LUFS
set -e
cd "$(dirname "$0")"
python3 prep_photos.py > /dev/null
mkdir -p assets/v && ffmpeg -nostdin -v error -y -ss 0.9 -i src/clip.mp4 -an -vf "crop=iw*0.84:ih*0.60:iw*0.12:ih*0.13,scale=1280:-2,eq=saturation=1.08:contrast=1.04" -c:v libx264 -crf 18 -pix_fmt yuv420p assets/v/ton.mp4  # broadcast clip: crop bugs + scorebar, mute
python3 build_vo.py
rm -rf reel && mkdir -p reel/media && python3 reel.py
HF=../../anderson/node_modules/.bin/hyperframes
( cd reel && $HF render -o ../out/reel_silent.mp4 -q delivery -w 4 --frames-cache-dir off --video-frame-format jpg --quiet ) || \
( cd reel && $HF render -o ../out/reel_silent.mp4 -q delivery -w 1 --frames-cache-dir off --video-frame-format jpg --quiet )
ffmpeg -nostdin -v error -y -i out/reel_soundtrack.wav -af "loudnorm=I=-14:TP=-1.5:LRA=11" -ar 48000 -c:a aac -b:a 192k out/audio.m4a
mkdir -p final
ffmpeg -nostdin -v error -y -i out/reel_silent.mp4 -i out/audio.m4a -map 0:v -map 1:a -c copy -movflags +faststart final/Kohli_57th_Ton_Tribute.mp4
echo DONE
