#!/bin/bash
# v2 Part 2: chapter 7 card -> end. Renders, then muxes the matching soundtrack slice.
cd "$(dirname "$0")"
S=${1:-649.0}
E=$(python3 -c "import json;print(json.load(open('out/vo_timeline.json'))['duration'])")
./render_chunks.sh "$S" "$E" 30 out/p2_silent.mp4 delivery || exit 1
mkdir -p final
ffmpeg -v error -y -i out/p2_silent.mp4 -ss "$S" -to "$E" -i out/soundtrack.wav -map 0:v -map 1:a -c:v copy \
  -af "afade=t=in:d=0.3,loudnorm=I=-14:TP=-1.5:LRA=11" -ar 48000 -c:a aac -b:a 192k -shortest \
  -movflags +faststart final/GG_v2_part2.mp4
rm -f out/p2_silent.mp4; echo "P2_DONE"; ls -la final/GG_v2_part2.mp4
ffmpeg -v error -y -i final/GG_v2_part2.mp4 -c:v libx264 -preset medium -crf 20 -maxrate 4300k -bufsize 8600k -pix_fmt yuv420p \
  -c:a copy -movflags +faststart final/GG_v2_part2_share.mp4
echo "SHARE2_DONE"; ls -la final/GG_v2_part2_share.mp4
