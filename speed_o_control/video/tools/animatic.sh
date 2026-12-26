#!/bin/bash
# tiny rough pass of every shot, to judge the camera moves before the long render
B=/home/user/SMVideo/express_newyear/.work/bl/bin/python; O=.work/am
printf '%s\n' "products 0:180:4" "units 0:150:4" "world 0:210:4" "people 0:180:4" "remote 0:180:4" "growth 0:120:4" "remote 200:260:3" "remote 300:372:4" "light 372:420:4" | xargs -P 3 -I{} sh -c "set -- {}; $B video/tools/film3d.py \$1 $O/\$1 .22 5 \$2 1 > $O/\$1.log 2>&1"; echo ok > $O/done
