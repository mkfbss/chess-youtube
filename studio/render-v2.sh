#!/bin/bash
set -euo pipefail
mkdir -p out
render_part() {
 node_modules/.bin/remotion render recut.jsx BetrayalV2 "out/$1.mp4" --frames="$2" --muted --crf=16 --concurrency=3 --x264-preset=veryfast --browser-executable="${CHROME:-/usr/lib/chromium/chromium}"
}
if [ "${1:-both}" != last ]; then
 render_part first 0-850
fi
if [ "${1:-both}" == first ]; then exit; fi
render_part last 851-1295
python accents.py
printf "file 'first.mp4'\nfile 'last.mp4'\n" > out/segments.txt
ffmpeg -v error -y -f concat -safe 0 -i out/segments.txt -i out/mix-v2.wav -map 0:v -map 1:a -c:v copy -c:a aac -ar 48000 -b:a 192k -movflags +faststart out/betrayal-v2.mp4
