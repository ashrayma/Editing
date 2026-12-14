#!/bin/bash
# Full render (resumable chunks) + mux the soundtrack at YouTube loudness -> final/GG_Was_Gambhir_Right.mp4
cd "$(dirname "$0")"
TOTAL=$(python3 -c "import json;print(json.load(open('out/events.json'))['total'])")
./render_chunks.sh 0 "$TOTAL" 30 out/video_silent.mp4 delivery || exit 1
mkdir -p final
ffmpeg -v error -y -i out/video_silent.mp4 -i out/soundtrack.wav -map 0:v -map 1:a -c:v copy \
  -af "loudnorm=I=-14:TP=-1.5:LRA=11" -ar 48000 -c:a aac -b:a 256k -shortest -movflags +faststart final/GG_Was_Gambhir_Right.mp4
echo "FINAL_DONE"; ls -la final/GG_Was_Gambhir_Right.mp4
