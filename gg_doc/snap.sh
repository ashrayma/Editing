#!/bin/bash
# snap.sh OUTDIR t1 t2 ... : render one still per time (draft quality) for review
HERE="$(cd "$(dirname "$0")" && pwd)"; O="$1"; shift; mkdir -p "$O"
for t in "$@"; do
  e=$(python3 -c "print(round($t+0.2,2))")
  (cd "$HERE" && HF_RANGE=$t,$e python3 gen.py > /dev/null)
  (cd "$HERE/hf" && npx hyperframes render -o "$O/s_$t.mp4" -q draft -w 2 --frames-cache-dir off --video-frame-format jpg --quiet --start $t --end $e > "$O/log_$t.txt" 2>&1)
  ffmpeg -loglevel error -y -i "$O/s_$t.mp4" -frames:v 1 -vf scale=960:-1 "$O/s_$t.jpg" && rm -f "$O/s_$t.mp4"
done
(cd "$HERE" && python3 gen.py > /dev/null)
