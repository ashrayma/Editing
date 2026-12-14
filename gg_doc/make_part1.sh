#!/bin/bash
# v2 Part 1: 0 -> end of CTA 2 (Part 2 opens on the chapter 7 card). Renders, then muxes the matching soundtrack slice.
cd "$(dirname "$0")"
END=${1:-649.0}
./render_chunks.sh 0 "$END" 30 out/p1_silent.mp4 delivery || exit 1
mkdir -p final
ffmpeg -v error -y -i out/p1_silent.mp4 -t "$END" -i out/soundtrack.wav -map 0:v -map 1:a -c:v copy \
  -af "loudnorm=I=-14:TP=-1.5:LRA=11,afade=t=out:st=$(awk "BEGIN{print $END-0.6}"):d=0.6" -ar 48000 -c:a aac -b:a 192k -shortest \
  -movflags +faststart final/GG_v2_part1.mp4
echo "P1_DONE"; ls -la final/GG_v2_part1.mp4
