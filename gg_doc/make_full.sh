#!/bin/bash
# One-video version: Part 1 + Part 2 pictures back to back, with the full soundtrack laid under them in one pass
# (no fade dip at the join). Writes a shareable encode; disk is too tight for a second full-bitrate master.
cd "$(dirname "$0")"
D=$(python3 -c "
import subprocess
d=[float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f])) for f in ['final/GG_v2_part1.mp4','final/GG_v2_part2.mp4']]
print(round(sum(d),3))")
ffmpeg -v error -y -i final/GG_v2_part1.mp4 -i final/GG_v2_part2.mp4 -t "$D" -i out/soundtrack.wav \
  -filter_complex "[0:v][1:v]concat=n=2:v=1:a=0[v];[2:a]loudnorm=I=-14:TP=-1.5:LRA=11,afade=t=out:st=$(awk "BEGIN{print $D-0.8}"):d=0.8[a]" \
  -map "[v]" -map "[a]" -c:v libx264 -preset medium -crf 21 -maxrate 2300k -bufsize 4600k -pix_fmt yuv420p \
  -ar 48000 -c:a aac -b:a 160k -movflags +faststart final/GG_v2_full_share.mp4 && echo FULL_DONE
