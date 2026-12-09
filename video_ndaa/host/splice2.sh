set -e
cut(){ ffmpeg -v warning -y -ss $2 -i ../NDAA_US_Israel_Defense_Integration_PoliticalLens_v2.mp4 -t $3 -map 0:v -c:v libx264 -preset fast -crf 17 -r 30 -pix_fmt yuv420p -threads 4 vpart_$1.mp4; }
cut m1 0 58.6; cut m2 58.6 41.8; cut m3 100.4 126.1; cut m4 226.5 55.1
for i in a b c d; do ffmpeg -v warning -y -i ins_$i.mov -map 0:v -c:v libx264 -preset fast -crf 17 -r 30 -pix_fmt yuv420p vpart_$i.mp4; done
for p in a m1 b m2 c m3 d m4; do ffmpeg -v error -y -i vpart_$p.mp4 -c copy -bsf:v h264_mp4toannexb -f mpegts vpart_$p.ts; done
ffmpeg -v warning -y -i "concat:vpart_a.ts|vpart_m1.ts|vpart_b.ts|vpart_m2.ts|vpart_c.ts|vpart_m3.ts|vpart_d.ts|vpart_m4.ts" -c copy video.mp4
for f in vpart_*.mp4 video.mp4; do echo $f $(ffprobe -v error -show_entries stream=duration -of csv=p=0 $f); done
