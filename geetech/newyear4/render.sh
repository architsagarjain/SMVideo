#!/bin/bash
# 450 frames -> .work/ny4/fr (4 workers, finished frames are kept), then the film -> newyear4/output
cd "$(dirname "$0")/.."; B=/home/user/SMVideo/express_newyear/.work/bl/bin/python; F=.work/ny4/fr; mkdir -p $F .work/ny4/log newyear4/output; export OMP_NUM_THREADS=1
[ -f .work/ny4/tex/plate.png ] || $B -I newyear4/tools/tex.py
for w in 0 1 2 3; do $B newyear4/tools/film.py $F 100 8 $w:450:4 1 > .work/ny4/log/$w.log 2>&1 & done; wait
[ $(ls $F/????.png | wc -l) = 450 ] || { echo incomplete; exit 1; }
[ -f newyear4/output/music.wav ] || $B newyear4/tools/score.py
$B newyear4/tools/comp.py $F film newyear4/output/gee_tech_new_year_2027_calendar.mp4 && echo built
