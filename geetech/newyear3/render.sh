#!/bin/bash
# 450 frames -> .work/ny3/fr (4 workers, finished frames are kept), then film and cover -> newyear3/output
cd "$(dirname "$0")/.."; B=/home/user/SMVideo/express_newyear/.work/bl/bin/python; F=.work/ny3/fr; mkdir -p $F .work/ny3/log newyear3/output
[ -f .work/ny3/after.npy ] || $B newyear3/tools/plates.py .work/ny3/plates.jpg
for w in 0 1 2 3; do $B newyear3/tools/film.py frames $F $w 450 4 > .work/ny3/log/$w.log 2>&1 & done; wait
[ $(ls $F/????.png | wc -l) = 450 ] || { echo incomplete; exit 1; }
[ -f newyear3/output/music.wav ] || $B newyear3/tools/score.py
ffmpeg -nostdin -loglevel error -y -framerate 30 -i $F/%04d.png -i newyear3/output/music.wav -vf "scale=out_color_matrix=bt709:out_range=tv" -c:v libx264 -preset slow -crf 17 -maxrate 14M -bufsize 28M -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -t 15 -movflags +faststart newyear3/output/gee_tech_new_year_2027_reflection.mp4 && echo built
