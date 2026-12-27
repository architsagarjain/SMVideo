#!/bin/bash
# options_board.sh SHOTDIR OUTDIR : labelled 4-up boards from options_shoot.js output
F="$(dirname "$0")/../fonts/Poppins-Bold.ttf"
board(){ ffmpeg -v error -y -i $1/${3}1.jpg -i $1/${3}2.jpg -i $1/${3}3.jpg -i $1/${3}4.jpg -filter_complex "$(for i in 0 1 2 3; do echo -n "[$i]scale=720:-1,pad=768:1430:24:126:color=white,drawtext=fontfile=$F:text='$4 $((i+1))':fontsize=58:fontcolor=0x64202A:x=(w-text_w)/2:y=36[a$i];"; done)[a0][a1][a2][a3]hstack=4" -frames:v 1 -q:v 2 $2/$5; }
board $1 $2 c Cover options_cover_v2.jpg & board $1 $2 k Kundli options_kundli_v2.jpg & wait
