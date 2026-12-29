#!/bin/bash
# 300+ TEAM: recompose only the film frames that show the key, set them into the finished film's own segments. splice_v4.sh RANGES (a-b,a-b,... end exclusive); needs .work/seg_250
cd "$(dirname "$0")/../.."; B=/home/user/SMVideo/express_newyear/.work/bl/bin/python; export OMP_NUM_THREADS=1; mkdir -p .work/sp; rm -f .work/sp/*.mp4
IFS=, read -ra R <<< "$1"; J=(); for r in ${R[@]}; do a=${r%-*}; b=${r#*-}; while [ $a -lt $b ]; do e=$((a+45<b?a+45:b)); [ $((b-e)) -lt 12 ] && e=$b; J+=("$a $e"); a=$e; done; done
printf '%s\n' "${J[@]}" | xargs -P 4 -L 1 sh -c "$B video/tools/film.py part \$0 \$1 .work/sp/\$0.mp4 > /dev/null || exit 255" || exit 1
for k in $(seq 0 11); do echo "file '$PWD/.work/seg_250/$k.mp4'"; done > .work/seg_250/list.txt
IN=(-f concat -safe 0 -i .work/seg_250/list.txt); F=""; L=""; n=0; p=0; i=0; m=0; T=()
for j in "${J[@]}"; do set -- $j; [ $1 -gt $p ] && { T+=("$p $1"); L+="[k$m]"; m=$((m+1)); n=$((n+1)); }; IN+=(-i .work/sp/$1.mp4); i=$((i+1)); F+="[$i:v]setpts=PTS-STARTPTS[p$i];"; L+="[p$i]"; n=$((n+1)); p=$2; done
[ $p -lt 1890 ] && { T+=("$p 1890"); L+="[k$m]"; m=$((m+1)); n=$((n+1)); }
if [ $m -gt 0 ]; then S=""; for q in $(seq 0 $((m-1))); do S+="[s$q]"; set -- ${T[$q]}; F+="[s$q]trim=start_frame=$1:end_frame=$2,setpts=PTS-STARTPTS[k$q];"; done; F="[0:v]split=$m$S;$F"; fi
ffmpeg -nostdin -loglevel error -y "${IN[@]}" -i output/film_music.wav -filter_complex "$F${L}concat=n=$n:v=1:a=0[v]" -map "[v]" -map $((i+1)):a -r 30 -c:v libx264 -preset medium -crf 18 -maxrate 14M -bufsize 20M -profile:v high -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -c:a aac -b:a 256k -movflags +faststart -shortest .work/review_300.mp4 && echo spliced ${#J[@]} pieces
