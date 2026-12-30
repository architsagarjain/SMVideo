#!/bin/bash
# earth repaint passes for the finished 3D frames: 4 workers, existing frames are skipped
cd "$(dirname "$0")/.."; B=/home/user/SMVideo/express_newyear/.work/bl/bin/python; export PASS=1; mkdir -p .work/ps .work/log
w(){ for x in open:0:160:.6 bore:160:320:.6 piles:320:533:.6 wall:853:1334:.55 road:1334:1494:.6 core:1601:1681:.62 end:1707:2120:.6; do IFS=: read n a b s <<< "$x"; $B tools/film3d.py $n .work/ps $s 6 $((a+$1)):$b:4 1 > .work/log/pass_${n}_$1.log 2>&1 || echo "FAILED $n $1"; done; }
for k in 0 1 2 3; do w $k & done; wait; echo "DONE $(ls .work/ps/*.png | wc -l)"
