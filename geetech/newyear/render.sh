#!/bin/bash
# 450 frames -> .work/ny/fr (4 workers, finished frames are kept), then the film -> newyear/output
cd "$(dirname "$0")/.."; B=/home/user/SMVideo/express_newyear/.work/bl/bin/python; F=.work/ny/fr; mkdir -p $F .work/ny/log .work/ny/ch
for w in 0 1 2 3; do ( $B newyear/tools/ny3d.py $F .72 6 $((284+w)):450:4 1 > .work/ny/log/b$w.log 2>&1; $B newyear/tools/ny3d.py $F .6 6 $((w)):284:4 1 > .work/ny/log/a$w.log 2>&1 ) & done; wait
[ $(ls $F/[0-9]*.png | wc -l) = 450 ] || { echo incomplete; exit 1; }
[ -f newyear/output/ny_music.wav ] || $B newyear/tools/ny_score.py
P=(); for k in 0 1 2 3; do $B newyear/tools/ny_film.py chunk $k 4 .work/ny/ch/$k.mp4 & P+=($!); done; for p in ${P[@]}; do wait $p || exit 1; done
printf "file '%s'\n" 0.mp4 1.mp4 2.mp4 3.mp4 > .work/ny/ch/l.txt
ffmpeg -nostdin -loglevel error -y -f concat -i .work/ny/ch/l.txt -i newyear/output/ny_music.wav -c:v libx264 -preset slow -crf 18 -maxrate 12M -bufsize 24M -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -movflags +faststart newyear/output/gee_tech_new_year_2027.mp4 && echo built
