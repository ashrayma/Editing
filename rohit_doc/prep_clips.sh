#!/bin/bash
# normalise the source clips: crop the useful picture out of IG layouts, 30 fps, h264, no audio
set -e
cd "$(dirname "$0")"
n() { ffmpeg -v error -y -i clips/$1.mp4 -an -vf "$2,fps=30,format=yuv420p" -c:v libx264 -crf 18 -preset veryfast -movflags +faststart clipsn/$1.mp4; echo "$1 $(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 clipsn/$1.mp4)"; }
n nz_pune_2024 "crop=iw:ih*0.87:0:0,scale=1280:-2"
n asiacup18_final "crop=iw:ih*0.87:0:0,scale=1280:-2"
n young_rohit_edit "scale=1280:-2"
n mi_throne_king "scale=1280:-2"
n mi_5_trophies "scale=1080:-2"
n ahmedabad_dejected "scale=1080:-2"
n wc23_final_out "scale=720:-2"
n knock_264 "crop=720:418:0:436"
n rohit_ritika "crop=716:466:0:376"
n young_20yo "crop=720:640:0:318"
n dinesh_lad "crop=720:432:0:450"
n barbados_interview "scale=1080:-2"
n lost_captaincy "crop=720:720:0:110"
