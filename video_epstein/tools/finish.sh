#!/bin/bash
# After non-host chunks: render host ranges, join all chunks, mux audio.
cd "$(dirname "$0")/.."
while [ ! -f logs/nonhost.done ]; do sleep 30; done
export SCALE=2
r(){ node render.js video $1 $2 out/chunks/c_$(printf %08.3f $1).mp4 > logs/r_$1.log 2>&1; }
r 26 41.7 & r 110.3 125 & r 187.6 203.9 & r 247.4 267.722 & wait
rm -f out/chunks/*.ts out/list.txt
for f in $(ls out/chunks/c_*.mp4 | sort); do
  ffmpeg -v error -y -i $f -c copy -bsf:v h264_mp4toannexb ${f%.mp4}.ts && echo "file '$(basename ${f%.mp4}).ts'" >> out/chunks/list.txt
done
ffmpeg -v error -y -f concat -safe 0 -i out/chunks/list.txt -i audio/mix.wav -map 0:v -map 1:a \
  -c:v copy -c:a aac -b:a 320k -ar 48000 -shortest -movflags +faststart out/epstein_veto_4k.mp4
ffmpeg -v error -y -i out/epstein_veto_4k.mp4 -vf scale=1920:1080:flags=lanczos -c:v libx264 -preset medium -crf 18 \
  -c:a copy -movflags +faststart out/epstein_veto_1080p.mp4
echo done > logs/final.done
