#!/bin/bash
# Client changes, 27 Dec: only what changed is rendered -> .work/fr2 (units, world, growth, hero) and .work/patch (the "44 YEARS" key on the remote). Safe to re-run.
cd "$(dirname "$0")/../.."; B=/home/user/SMVideo/express_newyear/.work/bl/bin/python; mkdir -p .work/fr2 .work/patch .work/log2
python3 - > .work/jobs2.txt <<'P'
import glob
R=lambda a,b,s=1: list(range(a,b,s)); have=lambda n: sorted(int(p[-8:-4]) for p in glob.glob(f'.work/fr/{n}/0*.png'))
J=[('units','fr2',R(0,98)+R(98,151,2)),('growth','fr2',R(0,78)+R(78,102,2)),('remote','patch',have('remote')),('light','patch',have('light')),('world','fr2',R(0,330))]
for w in range(4): print(w,*[f'{n} {o} '+','.join(map(str,f[w::4])) for n,o,f in J],sep='|')
P
while IFS='|' read -r w rest; do ( IFS='|'; for j in $rest; do IFS=' ' read -r n o f <<< "$j"; P=; [ $o = patch ] && P=3; PATCH=$P $B video/tools/film3d.py $n .work/$o/$n .72 9 $f 1 > .work/log2/w${w}_$n.log 2>&1; done ) & done < .work/jobs2.txt; wait
$B video/tools/film3d.py hero .work/fr2/hero 1 160 0 4 > .work/log2/hero.log 2>&1; date > .work/fr2/done
