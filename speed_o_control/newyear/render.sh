#!/bin/bash
# 600 frames -> .work/ny/fr. Finished frames are kept; safe to re-run.
cd "$(dirname "$0")/.."; B=/home/user/SMVideo/express_newyear/.work/bl/bin/python; mkdir -p .work/ny/fr; [ -f .work/ny/p/57.png ] || python3 newyear/tools/prep.py
for w in 0 1 2 3; do $B newyear/tools/ny3d.py x .work/ny/fr .8 12 $w:600:4 1 > .work/ny/r$w.log 2>&1 & done; wait; [ $(ls .work/ny/fr/0*.png | wc -l) = 600 ] && date > .work/ny/done
