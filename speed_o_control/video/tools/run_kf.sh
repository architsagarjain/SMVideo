#!/bin/bash
# final key scenes, two at a time
B=/home/user/SMVideo/express_newyear/.work/bl/bin/python
printf '%s\n' products open units world press people growth | OMP_NUM_THREADS=2 xargs -P 2 -I{} sh -c "$B video/tools/keyframes.py {} .work/kf/{}_hq.png .8 18 > .work/kf/{}_hq.log 2>&1; date +%T' {}'"
