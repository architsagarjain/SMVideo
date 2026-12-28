#!/bin/bash
# frames -> output/gee_tech_2026_year_in_review.mp4
set -e; cd "$(dirname "$0")"; B=/home/user/SMVideo/express_newyear/.work/bl/bin/python; mkdir -p output .work/ch; [ -f output/film_music.wav ] || $B tools/score.py
P=(); for k in 0 1 2 3; do $B tools/film.py chunk $k 4 .work/ch/$k.mp4 & P+=($!); done; for p in ${P[@]}; do wait $p; done
printf "file '%s'\n" 0.mp4 1.mp4 2.mp4 3.mp4 > .work/ch/l.txt
ffmpeg -nostdin -loglevel error -y -f concat -i .work/ch/l.txt -i output/film_music.wav -c:v libx264 -preset medium -crf 20 -maxrate 7M -bufsize 14M -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -movflags +faststart output/gee_tech_2026_year_in_review.mp4; echo built
