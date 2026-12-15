#!/bin/bash
# track -> render -> sound -> mux.  Usage: ./make.sh /path/to/source.mp4
set -e
cd "$(dirname "$0")"
SRC="$1"
mkdir -p out
[ -f track.json ] || python3 track.py "$SRC" track.json
python3 render.py "$SRC" track.json out/silent.mp4
python3 sound.py "$SRC" out/soundtrack.wav
# static gain to -14 LUFS (dynamic loudnorm pumps the SFX), then a peak limiter
I=$(ffmpeg -hide_banner -i out/soundtrack.wav -af ebur128 -f null - 2>&1 | grep -A1 "Integrated loudness" | grep -oE "I: +-?[0-9.]+" | tail -1 | awk '{print $2}')
G=$(python3 -c "print(-14-($I))")
ffmpeg -v error -y -i out/silent.mp4 -i out/soundtrack.wav -map 0:v -map 1:a -c:v copy \
  -af "volume=${G}dB,alimiter=limit=0.84:level=false" -ar 48000 -c:a aac -b:a 256k -shortest -movflags +faststart out/WorkshopSupervisor.mp4
echo DONE
