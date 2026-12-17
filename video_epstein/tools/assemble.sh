#!/bin/bash
# Join rendered chunks (out/chunks/c_*.mp4, timeline order) behind the cold open (out/coldopen.mp4,
# timeline 248.1333-253.8667: "419 votes said release the files. One signature said no."),
# then mux the matching audio and make a 1080p copy.
set -e
cd "$(dirname "$0")/.."
A=248.1333; B=253.8667; D=$(python3 -c "print(round($B-$A,4))")
rm -f out/chunks/*.ts; : > out/chunks/list.txt
for f in out/coldopen.mp4 $(ls out/chunks/c_*.mp4 | sort); do
  n=$(basename ${f%.mp4}); ffmpeg -v error -y -i $f -c copy -bsf:v h264_mp4toannexb out/chunks/$n.ts
  echo "file '$n.ts'" >> out/chunks/list.txt
done
ffmpeg -v error -y -ss $A -t $D -i audio/mix.wav \
  -af "afade=t=in:d=0.04,afade=t=out:st=$(python3 -c "print($D-0.25)"):d=0.25" audio/coldopen.wav
ffmpeg -v error -y -i audio/coldopen.wav -i audio/mix.wav -filter_complex "[0:a][1:a]concat=n=2:v=0:a=1,apad=whole_dur=273.4667[a]" -map "[a]" audio/mix_final.wav
ffmpeg -v error -y -f concat -safe 0 -i out/chunks/list.txt -i audio/mix_final.wav -map 0:v -map 1:a \
  -c:v copy -c:a aac -b:a 320k -ar 48000 -t 273.4667 -movflags +faststart out/epstein_veto_4k.mp4
ffmpeg -v error -y -i out/epstein_veto_4k.mp4 -vf scale=1920:1080:flags=lanczos -c:v libx264 -preset medium -crf 18 \
  -c:a copy -movflags +faststart out/epstein_veto_1080p.mp4
echo ok
