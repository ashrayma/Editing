#!/bin/bash
# Picture-only clips for the reel (VO carries the audio). Broadcast clips: crop off scorebug (bottom) and TVNZ+ bug (top).
cd "$(dirname "$0")" && mkdir -p reel_assets
P(){ ffmpeg -nostdin -v error -y -ss $2 -t $3 -i src/$1 -vf "$4,setsar=1,fps=30" -an -c:v libx264 -crf 16 -preset fast reel_assets/$5.mp4; }
TV="crop=720:730:0:62"
P v_t20wc.mp4          0.0 5.5 "scale=720:1280"  jam_run        # Jamieson run-up + delivery (training)
P v_jamieson.mp4       3.8 2.2 "scale=720:1280"  jam_nets_run
P v_jamieson.mp4      11.0 3.6 "scale=720:1280"  jam_nets_bowl
P v_jamieson.mp4      24.0 4.5 "scale=720:1280"  jam_smile
P v_henry_crawley.mp4  0.0 2.7 "$TV"             hen_bowl_wide
P v_henry_crawley.mp4  3.0 4.0 "$TV"             hen_celeb
P v_henry_crawley.mp4 13.0 2.2 "$TV"             hen_release    # slow-mo release
P v_henry_crawley.mp4 15.0 4.6 "$TV"             hen_stumps     # slow-mo ball into stumps
P v_henry_smith.mp4   12.8 2.4 "$TV"             hen_ball_slow
P v_henry_smith.mp4   23.6 3.2 "$TV"             hen_roar
# stills for the cards / vote
ffmpeg -nostdin -v error -y -ss 24.5 -i src/v_henry_smith.mp4 -vf "crop=720:730:0:62" -frames:v 1 -q:v 2 reel_assets/henry_face.jpg
ffmpeg -nostdin -v error -y -ss 3.3 -i src/v_t20wc.mp4 -frames:v 1 -q:v 2 reel_assets/jam_face.jpg
cp src/i_graphic.jpg reel_assets/graphic.jpg
cp src/i_captains.jpg reel_assets/perth.jpg
