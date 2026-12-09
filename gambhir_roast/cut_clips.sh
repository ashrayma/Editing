#!/bin/bash
# Cut the two clips that carry original event audio from the reference reel.
# crop = letterboxed event picture; boxblur hides the reference's burned-in subtitles.
cd "$(dirname "$0")" && mkdir -p clips
cut(){ ffmpeg -nostdin -v error -y -ss $2 -t $4 -i src/ref.mp4 -ss $3 -t $4 -i src/ref.mp4 -filter_complex "[1:v]crop=720:476:0:402,split[a][b];[b]crop=560:70:80:236,boxblur=16:3:8:3[s];[a][s]overlay=80:236,tpad=stop_mode=clone:stop_duration=1,trim=duration=$4,setpts=PTS-STARTPTS,fps=30[v]" -map "[v]" -map 0:a -c:v libx264 -crf 16 -preset fast -c:a aac -b:a 192k -shortest clips/$1.mp4; }
cut clip2_harsha 20.92 21.2 2.1     # "I can't bat like him, so why should he host like me?"
cut clip4_gavaskar 41.7 41.7 2.9    # "...be happy, don't be serious."
# hide agency watermark top-right on Gavaskar clip
ffmpeg -nostdin -v error -y -i clips/clip4_gavaskar.mp4 -filter_complex "[0:v]split[a][b];[b]crop=70:70:650:0,boxblur=12:3:6:3[w];[a][w]overlay=650:0[v]" -map "[v]" -map 0:a -c:v libx264 -crf 16 -c:a copy clips/t.mp4 && mv clips/t.mp4 clips/clip4_gavaskar.mp4
