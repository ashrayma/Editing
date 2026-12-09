#!/bin/bash
# Cut the two clips that carry original event audio from the reference reel.
# crop = letterboxed event picture; boxblur hides the reference's burned-in subtitles.
cd "$(dirname "$0")" && mkdir -p clips
cut(){ ffmpeg -nostdin -v error -y -ss $2 -t $4 -i src/ref.mp4 -ss $3 -t $4 -i src/ref.mp4 -filter_complex "[1:v]crop=720:476:0:402,split[a][b];[b]crop=560:70:80:236,boxblur=16:3:8:3[s];[a][s]overlay=80:236,tpad=stop_mode=clone:stop_duration=1,trim=duration=$4,setpts=PTS-STARTPTS,fps=30[v]" -map "[v]" -map 0:a -c:v libx264 -crf 16 -preset fast -c:a aac -b:a 192k -shortest clips/$1.mp4; }
cut clip2_harsha 20.92 21.2 2.1     # "I can't bat like him, so why should he host like me?"
cut clip4_gavaskar 41.7 41.7 2.9    # "...be happy, don't be serious."
# hide agency watermark top-right on Gavaskar clip
ffmpeg -nostdin -v error -y -i clips/clip4_gavaskar.mp4 -filter_complex "[0:v]split[a][b];[b]crop=70:70:650:0,boxblur=12:3:6:3[w];[a][w]overlay=650:0[v]" -map "[v]" -map 0:a -c:v libx264 -crf 16 -c:a copy clips/t.mp4 && mv clips/t.mp4 clips/clip4_gavaskar.mp4

# --- from the user's event upload (src/event1.mp4, 720x1280 news reel with gold border + channel bug) ---
# full-screen event shots: crop inside border, blur channel bug top-right
ev(){ # name a_start v_start dur
ffmpeg -nostdin -v error -y -ss $2 -t $4 -i src/event1.mp4 -ss $3 -t $4 -i src/event1.mp4 -filter_complex "[1:v]crop=676:1202:22:36,split[a][b];[b]crop=90:90:592:0,boxblur=14:3:7:3[w];[a][w]overlay=592:0,scale=720:1280,setsar=1,tpad=start_mode=clone:start_duration=$(python3 -c "print($3-$2)"),trim=duration=$4,setpts=PTS-STARTPTS,fps=30[v]" -map "[v]" -map 0:a -c:v libx264 -crf 16 -preset fast -c:a aac -b:a 192k -shortest clips/$1.mp4; }
ev clip1_shreyas 35.30 35.30 5.15    # "No, no, but Shreyas knows how to hold the bat... He knows how to hold the mic."
ev clip3_goenka 78.85 78.85 5.5      # "And so that all of you know, he's also known as the resident Indian."
ev clip4_gavaskar_hd 53.58 53.85 3.42 # "Be happy. Don't be serious."
# wide hall b-roll (bottom half of split-screen frames) for the cold open, muted
ffmpeg -nostdin -v error -y -ss 60.2 -t 3.6 -i src/event1.mp4 -vf "crop=676:560:22:650,scale=-2:1280,crop=720:1280,setsar=1,fps=30" -an -c:v libx264 -crf 16 clips/broll_hall.mp4

# --- muted b-roll from the reference reel's bottom half (event footage below the creator; crop under her subtitles)
br(){ ffmpeg -nostdin -v error -y -ss $2 -t $3 -i src/ref.mp4 -vf "crop=720:556:0:722,setsar=1,fps=30" -an -c:v libx264 -crf 16 clips/$1.mp4; }
br broll_rohit 18.6 2.3
br broll_patil 45.3 8.4
# Memon's own Instagram photo (user screenshot), Instagram buttons cropped off
python3 -c "from PIL import Image; Image.open('src/memon_post.jpg').crop((0,300,800,1293)).save('clips/memon.jpg',quality=95)"
