set -e
cut(){ ffmpeg -v error -y -ss $2 -i ../NDAA_US_Israel_Defense_Integration_PoliticalLens_v2.mp4 -i ../audio/narration_el.wav -ss $2 -t $3 -map 0:v -map 1:a -t $3 -c:v libx264 -preset fast -crf 17 -r 30 -pix_fmt yuv420p -af "aresample=48000,aformat=channel_layouts=stereo,apad" -c:a pcm_s16le part_$1.mov; }
cut m1 0 58.6 & cut m2 58.6 41.8 & wait
cut m3 100.4 126.1 & cut m4 226.5 55.1 & wait
for i in a b c d; do ffmpeg -v error -y -i ins_$i.mov -c:v copy -af volume=0.6dB -c:a pcm_s16le part_$i.mov; done
printf "file 'part_a.mov'\nfile 'part_m1.mov'\nfile 'part_b.mov'\nfile 'part_m2.mov'\nfile 'part_c.mov'\nfile 'part_m3.mov'\nfile 'part_d.mov'\nfile 'part_m4.mov'\n" > list.txt
ffmpeg -v error -y -f concat -safe 0 -i list.txt -c copy body.mov
for f in part_*.mov body.mov; do echo $f $(ffprobe -v error -show_entries format=duration -of csv=p=0 $f); done
