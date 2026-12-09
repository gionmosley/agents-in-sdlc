set -e
# id start end cropY
mk(){ id=$1; ss=$2; to=$3; cy=$4; dur=$(python3 -c "print(round($to-$ss,3))")
 extra=""; ov="[v1]"
 if [ "$id" = d ]; then extra="-loop 1 -t $dur -i txt_d2.png"; fi
 ffmpeg -v error -y -ss $ss -t $dur -i host_clip.mp4 -loop 1 -t $dur -i bg.png -loop 1 -t $dur -i txt_$id.png $extra -filter_complex "\
[0:v]fps=30,crop=1080:1080:0:$cy,scale=824:824:flags=lanczos,eq=contrast=1.06:saturation=0.82:brightness=-0.02,vignette=PI/5[p];\
[1:v]fps=30,format=rgba[b];[b][p]overlay=1000:128[v0];\
[2:v]fps=30,format=rgba,fade=in:st=0.15:d=0.45:alpha=1[tx];[v0][tx]overlay=0:0[v1]$( [ "$id" = d ] && echo ";[3:v]fps=30,format=rgba,fade=in:st=4.3:d=0.4:alpha=1[t2];[v1][t2]overlay=0:0[v2]" )" \
 -map "[$( [ "$id" = d ] && echo v2 || echo v1 )]" -map 0:a -t $dur -c:v libx264 -preset medium -crf 17 -pix_fmt yuv420p -r 30 -c:a pcm_s16le -ar 48000 -ac 2 ins_$id.mov
 ffmpeg -v error -y -ss 1 -i ins_$id.mov -frames:v 1 -vf scale=960:-1 prev_$id.jpg
}
mk a 0.0 3.15 380
mk b 3.45 11.9 120
mk c 11.95 17.95 330
mk d 18.6 26.6 80
