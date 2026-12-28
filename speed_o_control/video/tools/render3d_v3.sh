#!/bin/bash
# Client changes, 28 Dec: the globe without the remote -> .work/fr3/world, the 250+ TEAM keys -> .work/patch5, the hero remote -> .work/fr3/hero. Safe to re-run.
cd "$(dirname "$0")/../.."; B=/home/user/SMVideo/express_newyear/.work/bl/bin/python; mkdir -p .work/fr3 .work/patch5 .work/log3
have(){ ls .work/fr/$1 | grep '^0.*png' | sed 's/^0*\([0-9]\)/\1/;s/.png//' | awk -v w=$2 'NR%4==w' | paste -sd,; }
for w in 0 1 2 3; do ( $B video/tools/film3d.py world .work/fr3/world .72 9 $(seq -s, $w 4 239) 1 > .work/log3/world_$w.log 2>&1
  for j in people:w remote:5 light:5; do n=${j%:*}; PATCH=${j#*:} $B video/tools/film3d.py $n .work/patch5/$n .72 9 $(have $n $w) 1 > .work/log3/${n}_$w.log 2>&1; done ) & done; wait
$B video/tools/film3d.py hero .work/fr3/hero 1 160 0 4 > .work/log3/hero.log 2>&1; date > .work/fr3/done; echo 3DDONE
