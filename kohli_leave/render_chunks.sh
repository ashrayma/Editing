#!/bin/bash
# Render [START, END) in STEP-second chunks (the renderer's temp frames don't fit the disk for long spans),
# then join the chunks losslessly: render_chunks.sh START END STEP OUT.mp4 [quality]
set -e
S=$1; E=$2; STEP=$3; OUT=$(realpath -m "$4"); Q=${5:-delivery}
HERE=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$HERE/out/chunks"; cd "$HERE/hf"
t=$S
while awk "BEGIN{exit !($t < $E)}"; do
  e=$(awk "BEGIN{print ($t+$STEP < $E) ? $t+$STEP : $E}")
  f="$HERE/out/chunks/c_${t}_${e}_$Q.mp4"
  if [ ! -s "$f" ]; then
    endarg=""; awk "BEGIN{exit !($e < 1e9)}" && endarg="--end $e"
    npx hyperframes render -o "$f" -q $Q -w 3 --quiet --start $t $endarg > "$HERE/out/render_c.log" 2>&1 || { echo "FAIL $t"; tail -5 "$HERE/out/render_c.log"; exit 1; }
    rm -rf /tmp/hf-render-span-* /tmp/hyperframes-extract-cache-0
  fi
  echo "chunk $t-$e done"
  t=$e
done
: > "$HERE/out/chunks/all.h264"
t=$S
while awk "BEGIN{exit !($t < $E)}"; do
  e=$(awk "BEGIN{print ($t+$STEP < $E) ? $t+$STEP : $E}")
  ffmpeg -v error -i "$HERE/out/chunks/c_${t}_${e}_$Q.mp4" -c:v copy -bsf:v h264_mp4toannexb -f h264 - >> "$HERE/out/chunks/all.h264"
  t=$e
done
ffmpeg -v error -y -framerate 30 -f h264 -i "$HERE/out/chunks/all.h264" -c:v copy "$OUT"
rm -f "$HERE/out/chunks/all.h264"
echo "joined -> $OUT"
