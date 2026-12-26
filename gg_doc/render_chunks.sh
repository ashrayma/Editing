#!/bin/bash
# Render [START, END) in STEP-second chunks (the renderer's temp frames don't fit the disk for long spans);
# a chunk that runs out of space is retried as two halves. Chunks are kept, so a rerun resumes. Then joins them
# losslessly in order: render_chunks.sh START END STEP OUT.mp4 [quality]
S=$1; E=$2; STEP=$3; OUT=$(realpath -m "$4"); Q=${5:-delivery}
HERE=$(cd "$(dirname "$0")" && pwd); D="$HERE/out/chunks"
mkdir -p "$D"; cd "$HERE/hf"
clean() { rm -rf /tmp/hf-render-span-* /tmp/hyperframes-extract-cache-0; }
render() {  # render t e -> appends chunk names to $D/list
  local t=$1 e=$2 f="$D/c_${1}_${2}_$Q.mp4"
  if [ ! -s "$f" ]; then
    local prev; prev=$(ls "$D"/c_${t}_*_$Q.mp4 2>/dev/null | grep -v "c_${t}_${e}_$Q.mp4" | head -1)
    (cd "$HERE" && HF_RANGE=$t,$e python3 gen.py > /dev/null) || { echo "FAIL gen $t-$e"; return 1; }
    if [ -n "$prev" ] || ! npx hyperframes render -o "$f" -q $Q -w 4 --frames-cache-dir off --video-frame-format jpg --quiet --start $t --end $e > "$HERE/out/render_c.log" 2>&1; then
      clean; rm -f "$f"
      if awk "BEGIN{exit !($e - $t > 6)}"; then
        local m; m=$(awk "BEGIN{printf \"%.2f\", ($t+$e)/2}")
        echo "split $t-$e"; render $t $m || return 1; render $m $e || return 1; return 0
      fi
      echo "retry $t-$e with 1 worker (streams frames, no disk)"
      if npx hyperframes render -o "$f" -q $Q -w 1 --frames-cache-dir off --video-frame-format jpg --quiet --start $t --end $e > "$HERE/out/render_c.log" 2>&1; then
        clean; echo "$f" >> "$D/list"; echo "chunk $t-$e done (1 worker)"; return 0
      fi
      clean; rm -f "$f"; echo "FAIL $t-$e"; tail -3 "$HERE/out/render_c.log"; return 1
    fi
    clean
  fi
  echo "$f" >> "$D/list"; echo "chunk $t-$e done $(df -h / | tail -1 | awk '{print $4}')"
}
: > "$D/list"
t=$S
while awk "BEGIN{exit !($t < $E)}"; do
  e=$(awk "BEGIN{print ($t+$STEP < $E) ? $t+$STEP : $E}")
  render $t $e || exit 1
  t=$e
done
: > "$D/all.h264"
while read -r f; do ffmpeg -nostdin -v error -i "$f" -c:v copy -bsf:v h264_mp4toannexb -f h264 - >> "$D/all.h264"; done < "$D/list"
ffmpeg -v error -y -framerate 30 -f h264 -i "$D/all.h264" -c:v copy "$OUT"
rm -f "$D/all.h264"
(cd "$HERE" && python3 gen.py > /dev/null)   # back to the full page
echo "joined $(wc -l < "$D/list") chunks -> $OUT"
