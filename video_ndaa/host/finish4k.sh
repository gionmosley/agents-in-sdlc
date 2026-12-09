set -e
cd /home/user/agents-in-sdlc/video_ndaa
while pgrep -f "render.js video" >/dev/null; do sleep 20; done
for c in 0 70.4 140.8 211.2; do ffprobe -v error -show_entries stream=duration -of csv=p=0 out4k/chunk_$c.mp4; done
for c in 0 70.4 140.8 211.2; do ffmpeg -v error -y -i out4k/chunk_$c.mp4 -c copy -bsf:v h264_mp4toannexb -f mpegts out4k/c_$c.ts; done
ffmpeg -v error -y -i "concat:out4k/c_0.ts|out4k/c_70.4.ts|out4k/c_140.8.ts|out4k/c_211.2.ts" -c copy out4k/base.mp4
ffprobe -v error -show_entries stream=duration -of csv=p=0 out4k/base.mp4
V=out4k/base.mp4
cut(){ ffmpeg -v error -y -ss $2 -i $V -t $3 -map 0:v -c:v libx264 -preset medium -crf 16 -r 30 -pix_fmt yuv420p -threads 4 out4k/p_$1.mp4; }
cut m1 0 58.6; cut m2 58.6 41.8; cut m3 100.4 126.1; cut m4 226.5 55.1
for i in a b c d; do ffmpeg -v error -y -i host/ins4k_$i.mov -map 0:v -c:v libx264 -preset medium -crf 16 -r 30 -pix_fmt yuv420p -threads 4 out4k/p_$i.mp4; done
for p in a m1 b m2 c m3 d m4; do ffmpeg -v error -y -i out4k/p_$p.mp4 -c copy -bsf:v h264_mp4toannexb -f mpegts out4k/p_$p.ts; done
ffmpeg -v error -y -i "concat:out4k/p_a.ts|out4k/p_m1.ts|out4k/p_b.ts|out4k/p_m2.ts|out4k/p_c.ts|out4k/p_m3.ts|out4k/p_d.ts|out4k/p_m4.ts" -i host/mix_host.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 384k -movflags +faststart -shortest NDAA_US_Israel_Defense_Integration_PoliticalLens_4K.mp4
ffprobe -v error -show_entries stream=codec_type,width,height,duration,nb_frames -of compact NDAA_US_Israel_Defense_Integration_PoliticalLens_4K.mp4
echo FINISHED
