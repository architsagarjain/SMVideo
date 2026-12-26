#!/bin/bash
# full 3D render, 4 workers; safe to re-run, finished frames are kept. Slow stretches are rendered on even frames and filled in by film.py
cd "$(dirname "$0")/../.."; B=/home/user/SMVideo/express_newyear/.work/bl/bin/python; O=.work/fr; mkdir -p $O
python3 - > .work/jobs.txt <<'P'
R=lambda a,b,s=1: list(range(a,b,s))
J=[('remote',R(0,100)+R(100,146,2)+R(146,180)+R(200,260)+R(300,328)+R(328,366,2)+R(366,390)),('light',R(372,420)),('products',R(0,112)+R(112,162,2)),('units',R(0,98)+R(98,151,2)),('growth',R(0,64)+R(64,104,2)),('people',R(0,180)),('world',R(0,210))]
for w in range(4): print(w,*[n+' '+','.join(map(str,f[w::4])) for n,f in J],sep='|')
P
while IFS='|' read -r w rest; do ( IFS='|'; for j in $rest; do n=${j%% *}; f=${j#* }; $B video/tools/film3d.py $n $O/$n .72 9 $f 1 > .work/w${w}_$n.log 2>&1; done ) & done < .work/jobs.txt; wait
$B video/tools/film3d.py hero $O/hero 1 160 0 4 > .work/hero.log 2>&1; date > .work/fr/done
