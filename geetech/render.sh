#!/bin/bash
# 1800 frames -> .work/fr (4 workers). Finished frames are kept; safe to re-run.
cd "$(dirname "$0")"; B=/home/user/SMVideo/express_newyear/.work/bl/bin/python; mkdir -p .work/fr .work/log
SC=$($B -c "import sys;sys.path.insert(0,'tools');import timing as K;print(' '.join(f'{n}:{a}:{b}' for n,a,b in K.SC))")
for w in 0 1 2 3; do ( for s in $SC; do IFS=: read n a b <<< "$s"; $B tools/film3d.py $n .work/fr ${SCALE:-.6} ${SPP:-6} $((a+w)):$b:4 1 > .work/log/${n}_$w.log 2>&1; done ) & done; wait
[ $(ls .work/fr/[0-9]*.png | wc -l) = 1800 ] && date > .work/done || { echo "incomplete"; exit 1; }
