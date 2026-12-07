#!/bin/bash
# Source clips -> 1080x1920 9:16 clips in reel_assets/. ICC watermark on the 50th-hundred clip removed with delogo.
set -e
cd "$(dirname "$0")"
A=reel_assets
# 50th hundred (720x1280, picture 720x898 at y=190, ICC logo top-right): cover-crop to 9:16
c50(){ ffmpeg -nostdin -v error -y -ss $2 -t $3 -i src/c50.mp4 -an -vf "crop=720:896:0:191,delogo=x=578:y=6:w=124:h=140,scale=-2:1920:flags=lanczos,crop=1080:1920:(iw-1080)*${4:-0.5}:0,unsharp=5:5:0.6,fps=30,format=yuv420p" -c:v libx264 -crf 18 -preset fast $A/$1.mp4; }
# landscape-ish broadcast clips: sharp front copy over a blurred, darkened backdrop of itself
front(){ ffmpeg -nostdin -v error -y -ss $3 -t $4 -i src/$2.mp4 -an -filter_complex "[0]crop=$5,split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:3,eq=brightness=-0.22:saturation=1.2[bg];[b]scale=1080:-2:flags=lanczos,unsharp=5:5:0.5[fg];[bg][fg]overlay=0:(H-h)/2-${6:-0},fps=30,format=yuv420p" -c:v libx264 -crf 18 -preset fast $A/$1.mp4; }
C103="720:614:0:284"   # field only: drops the uploader caption and the scoreboard
C98="716:654:0:22"     # drops the corner watermark and the score strip (starts at y=680)
c50 k_roar 2.0 2.2 0.5
c50 k_jump 4.0 4.2 0.42
c50 k_kneel 9.0 2.6 0.5
c50 s_stands 15.6 2.6 0.45
c50 k_arms 18.0 4.2 0.5
c50 k_bat 31.0 4.2 0.55
c50 k_look 36.0 2.9 0.5
c50 s_clap 40.6 3.0 0.5
front k_guard c103 0.0 3.0 $C103 60
front k_shot1 c103 16.4 3.4 $C103 60
front k_shot2 c103 29.8 3.8 $C103 60
front k_shot3 c103 38.8 3.6 $C103 60
front s_ten c98 77.4 3.8 $C98 40
front s_close c98 62.4 3.6 $C98 40
front s_pull c98 58.8 3.6 $C98 40
front s_flags c98 84.0 2.8 $C98 40
front s_close2 c98 131.4 3.4 $C98 40
front s_stump c98 171.0 4.5 $C98 40
echo clips done
