#!/bin/bash
# Their cut ($1) at 1080x1350: untouched shots from the master, their own additions upscaled, and everything after 26 s from video/src/Tail.tsx (.work/sp5/t_*.mp4) with .work/sp5/mix6.wav (tools/audio6.py). tools/cut6.sh THEIR.mp4 OUT.mp4
M=output/express_cranes_2026.mp4; E="setpts=PTS-STARTPTS,settb=1/30,fps=30,setsar=1"
u(){ echo "[0:v]trim=start_frame=$1:end_frame=$2,scale=1080:1350:flags=lanczos,unsharp=5:5:0.55:3:3:0,format=yuv420p,$E[$3]"; }
m(){ echo "[1:v]trim=start_frame=$1:end_frame=$2,format=yuv420p,$E[$3]"; }
n(){ echo "[$1:v]trim=start_frame=$2:end_frame=$3,scale=in_range=pc:out_range=tv,format=yuv420p,$E[$4]"; }
F="$(m 0 40 a);$(u 40 170 b);[6:v]$E[p1];$(m 184 350 c);$(u 350 360 d0);[7:v]$E[p2];$(u 372 499 d);$(m 673 828 e);$(u 654 760 f);$(n 2 0 216 g);$(n 3 0 215 h);$(n 4 0 213 ij)"
ffmpeg -nostdin -loglevel error -y -i "$1" -i $M -i .work/sp5/t_0-215.mp4 -i .work/sp5/t_216-430.mp4 -i .work/sp5/t_431-643.mp4 -i .work/sp5/mix6.wav -i .work/sp5/p1.mp4 -i .work/sp5/p2.mp4 -filter_complex "$F;[a][b][p1][c][d0][p2][d][e][f][g][h][ij]concat=n=12:v=1[v]" -map '[v]' -map 5:a -c:v libx264 -crf 15 -maxrate 16M -bufsize 24M -preset fast -r 30 -pix_fmt yuv420p -profile:v high -color_range tv -c:a aac -b:a 256k -ar 48000 -t 46.8 -movflags +faststart "$2"
