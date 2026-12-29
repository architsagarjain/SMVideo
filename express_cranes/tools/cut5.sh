#!/bin/bash
# Their 41.6 s cut ($1) rebuilt at 1080x1350: untouched shots from the master, their own additions upscaled, closing shots re-rendered, original score. tools/cut5.sh THEIR.mp4 OUT.mp4
M=output/express_cranes_2026.mp4; E="setpts=PTS-STARTPTS,settb=1/30,fps=30,setsar=1"
u(){ echo "[0:v]trim=start_frame=$1:end_frame=$2,scale=1080:1350:flags=lanczos,unsharp=5:5:0.55:3:3:0,format=yuv420p,$E[$3]"; }
m(){ echo "[1:v]trim=start_frame=$1:end_frame=$2,format=yuv420p,$E[$3]"; }
n(){ echo "[$1:v]trim=start_frame=$2:end_frame=$3,scale=in_range=pc:out_range=tv,format=yuv420p,$E[$4]"; }
F="$(m 0 40 a);$(u 40 170 b);[6:v]$E[p1];$(m 184 350 c);$(u 350 360 d0);[7:v]$E[p2];$(u 372 499 d);$(m 673 828 e);$(u 654 780 f);$(n 2 0 149 g);$(n 3 0 114 h);$(n 4 0 95 i0)"
F="$F;[0:v]trim=start_frame=1135:end_frame=1247,scale=1080:1350:flags=lanczos,unsharp=5:5:0.55:3:3:0,format=yuv420p,$E,tpad=start=5:start_mode=clone[j0];[i0][j0]xfade=transition=fade:duration=0.266667:offset=2.9333,trim=end_frame=204,$E[ij]"
ffmpeg -nostdin -loglevel error -y -i "$1" -i $M -i .work/sp5/954-1102.mp4 -i .work/sp5/1591-1711.mp4 -i .work/sp5/1705-1799.mp4 -i .work/sp5/music.wav -i .work/sp5/p1.mp4 -i .work/sp5/p2.mp4 -filter_complex "$F;[a][b][p1][c][d0][p2][d][e][f][g][h][ij]concat=n=12:v=1[v]" -map '[v]' -map 5:a -c:v libx264 -crf 15 -maxrate 16M -bufsize 24M -preset fast -r 30 -pix_fmt yuv420p -profile:v high -color_range tv -af "loudnorm=I=-14.5:TP=-1.2:LRA=9" -c:a aac -b:a 256k -ar 48000 -t 41.5667 -movflags +faststart "$2"
