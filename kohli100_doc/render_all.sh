#!/bin/bash
# render every chunk (sequential, 4 workers each), then join them losslessly
cd "$(dirname "$0")"
n=$(python3 -c "import json;print(len(json.load(open('out/chunks.json'))))")
for k in $(seq 0 $((n-1))); do
  [ -n "$ONLY" ] && ! echo " $ONLY " | grep -q " $k " && continue
  echo "chunk $k start $(date +%T)"
  ( cd hf/c$k && npx --prefix ../../../doc_video hyperframes render -o ../../out/c$k.mp4 -q delivery -w ${WORKERS:-4} > ../../out/render_c$k.log 2>&1 ) || { echo "chunk $k FAILED"; tail -20 out/render_c$k.log; exit 1; }
  echo "chunk $k done $(date +%T) $(ffprobe -v error -show_entries format=duration -of csv=p=0 out/c$k.mp4)"
done
echo ALLDONE
