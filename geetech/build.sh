#!/bin/bash
# Finished 3D frames (.work/fr, .work/bd) + score -> output/gee_tech_2026_year_in_review.mp4
cd "$(dirname "$0")"; B=/home/user/SMVideo/express_newyear/.work/bl/bin/python; O=output/gee_tech_2026_year_in_review.mp4; W=${W:-4}; rm -f .work/ch_*.mp4
$B tools/score.py > .work/log/score.log 2>&1 || exit 1
P=(); for k in $(seq 0 $((W-1))); do $B tools/film.py chunk $k $W .work/ch_$k.mp4 & P+=($!); done; for p in ${P[@]}; do wait $p || { echo "chunk failed"; exit 1; }; done
for k in $(seq 0 $((W-1))); do echo "file 'ch_$k.mp4'"; done > .work/ch.txt
ffmpeg -nostdin -loglevel error -y -f concat -i .work/ch.txt -i output/film_music.wav -map 0:v -map 1:a -c:v libx264 -preset medium -crf 17 -maxrate 14M -bufsize 20M -profile:v high -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -movflags +faststart .work/new_review.mp4 && mv .work/new_review.mp4 $O && echo built
