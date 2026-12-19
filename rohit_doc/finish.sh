#!/bin/bash
# join [intro] + the rendered chunks, lay the audio under them, loudness-normalise, final encodes
#   final/Rohit_Documentary_final.mp4  master (crf 20)
#   final/Rohit_Documentary_share.mp4  2-pass, under the 400 MB upload limit
set -e
cd "$(dirname "$0")"
n=$(python3 -c "import json;print(len(json.load(open('out/chunks.json'))))")
: > out/concat.txt
[ -f out/intro.mp4 ] && echo "file 'intro.mp4'" >> out/concat.txt
[ -f out/chan.mp4 ] && echo "file 'chan.mp4'" >> out/concat.txt   # 15 s channel intro (channel_intro/, FPS=30 ... silent)
for k in $(seq 0 $((n-1))); do echo "file 'c$k.mp4'" >> out/concat.txt; done
ffmpeg -v error -y -f concat -safe 0 -i out/concat.txt -c copy out/video_silent.mp4
if [ -f out/intro.mp4 ] && [ -f out/chan.mp4 ]; then
  ffmpeg -v error -y -i out/intro_audio.wav -i out/chan.wav -i out/soundtrack.wav -filter_complex "[0:a]aresample=44100,aformat=channel_layouts=stereo[a];[1:a]aresample=44100,aformat=channel_layouts=stereo[b];[2:a]aresample=44100,aformat=channel_layouts=stereo[c];[a][b][c]concat=n=3:v=0:a=1" out/audio_full.wav
elif [ -f out/intro.mp4 ]; then
  ffmpeg -v error -y -i out/intro_audio.wav -i out/soundtrack.wav -filter_complex "[0:a][1:a]concat=n=2:v=0:a=1" out/audio_full.wav
else
  cp out/soundtrack.wav out/audio_full.wav
fi
ffmpeg -v error -y -i out/audio_full.wav -af "loudnorm=I=-14:TP=-1.5:LRA=11" -ar 48000 -c:a aac -b:a 192k out/audio_full.m4a
mkdir -p final
ffmpeg -v error -y -i out/video_silent.mp4 -i out/audio_full.m4a -map 0:v -map 1:a -c:v libx264 -crf 20 -preset medium -pix_fmt yuv420p \
  -c:a copy -shortest -movflags +faststart final/Rohit_Documentary_final.mp4
cd out
ffmpeg -v error -y -i video_silent.mp4 -c:v libx264 -preset medium -b:v 2400k -pass 1 -passlogfile p2 -pix_fmt yuv420p -an -f null /dev/null
ffmpeg -v error -y -i video_silent.mp4 -i audio_full.m4a -map 0:v -map 1:a -c:v libx264 -preset medium -b:v 2400k -pass 2 -passlogfile p2 \
  -pix_fmt yuv420p -c:a copy -shortest -movflags +faststart ../final/Rohit_Documentary_share.mp4
rm -f p2-0.log*
cd ..
for f in final/*.mp4; do echo "$f $(ffprobe -v error -show_entries format=duration,size -of csv=p=0 $f)"; done
