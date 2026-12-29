#!/bin/bash
# Client change, 29 Dec: 300+ TEAM. Only the key's own area is rendered -> .work/patch6, plus the hero remote -> .work/fr4/hero. Safe to re-run.
cd "$(dirname "$0")/../.."; B=/home/user/SMVideo/express_newyear/.work/bl/bin/python; mkdir -p .work/fr4 .work/patch6 .work/log4
have(){ ls .work/fr/$1 | grep '^0.*png' | sed 's/^0*\([0-9]\)/\1/;s/.png//' | awk -v w=$2 'NR%4==w' | paste -sd,; }
for w in 0 1 2 3; do ( for j in remote:5 people:w light:5; do n=${j%:*}; PATCH=${j#*:} $B video/tools/film3d.py $n .work/patch6/$n .72 9 $(have $n $w) 1 > .work/log4/${n}_$w.log 2>&1; done ) & done; wait
$B video/tools/film3d.py hero .work/fr4/hero 1 160 0 4 > .work/log4/hero.log 2>&1; date > .work/fr4/done; echo 3DDONE
