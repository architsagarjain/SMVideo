#!/bin/bash
# full render on 4 cores: tools/render.sh OUTDIR   (safe to re-run: finished frames are kept)
cd "$(dirname "$0")/.."; O=$1; mkdir -p $O; P=.work/bl/bin/python; export OMP_NUM_THREADS=1
[ -f $O/plate.png ] || { $P tools/film.py plate 0 0 $O/pl 100 28 4 > $O/plate.log 2>&1; mv $O/pl/0000.png $O/plate.png; }
for k in 0 1 2 3; do ( $P tools/film.py night $k 165 $O/n 70 10 1 4; $P tools/film.py dawn $k 213 $O/d 70 12 1 4; $P tools/film.py calendar $k 69 $O/c 70 9 1 4 ) > $O/w$k.log 2>&1 & done; wait; echo done
