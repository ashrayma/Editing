#!/bin/bash
# v3: VO fumble fixes shift the whole film, so rebuild soundtrack and re-render both parts.
cd "$(dirname "$0")"
B=${1:-638.94}   # Part 1 / Part 2 split, just after the chapter 7 card starts
python3 gen.py && python3 soundtrack_gg.py || exit 1
echo SOUNDTRACK_DONE
./make_part1.sh "$B" || exit 1
rm -f out/chunks/*.mp4 out/p1_silent.mp4
./make_part2.sh "$B" || exit 1
rm -f out/chunks/*.mp4
echo ALL_DONE
