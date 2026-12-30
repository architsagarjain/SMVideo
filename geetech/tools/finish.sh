#!/bin/bash
# after tools/passes.sh: project boards, passes of the other boards, repaint of everything -> .work/fr2, .work/bd2
cd "$(dirname "$0")/.."; B=/home/user/SMVideo/express_newyear/.work/bl/bin/python; mkdir -p .work/bd2  .work/fr2
until grep -q DONE .work/passes.log; do sleep 3; done; grep -q FAILED .work/passes.log && exit 1
w(){ local k=$1
 for x in p3:44 p2:40 p1:37 fl:39 vi:38 j1:36 j2:36; do n=${x%:*}; e=${x#*:}; t=tools/boards_a.py; case $n in vi|j?) t=tools/boards_b.py;; esac; [ $k = 0 ] && PALE=1 $B $t $n .work/bd2 .8 8 $e 1; PALE=1 $B $t $n .work/bd2 .6 6 $k:$e:4 1 || echo "FAILED $n $k"; done > .work/log/bd2_$k.log 2>&1
 for r in 0:533 853:1334 1334:1494 1601:1681 1707:2120; do $B tools/repaint.py .work/fr .work/ps .work/fr2 $((${r%:*}+k)):${r#*:}:4 || echo "FAILED fr $r"; done > .work/log/rp_$k.log 2>&1
}
for k in 0 1 2 3; do w $k & done; wait
grep -l "FAILED\|Error:" .work/log/{bd2_,rp_}*.log; echo "ALL DONE $(ls .work/fr2/*.png | wc -l) $(ls .work/bd2/*.png | wc -l)"
