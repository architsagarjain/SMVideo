#!/bin/bash
# After newyear/render.sh: music + assembly -> output/speed_o_controls_new_year_2027.mp4
cd "$(dirname "$0")/.."; B=/home/user/SMVideo/express_newyear/.work/bl/bin/python; export OMP_NUM_THREADS=1; mkdir -p .work/ny/seg
[ output/ny_music.wav -nt newyear/tools/ny_score.py ] || $B newyear/tools/ny_score.py | head -1
seq 0 7 | xargs -P 4 -I{} $B newyear/tools/ny_film.py chunk {} 8 .work/ny/seg/{}.mp4 || exit 1
for k in $(seq 0 7); do echo "file '$PWD/.work/ny/seg/$k.mp4'"; done > .work/ny/seg/list.txt
ffmpeg -nostdin -loglevel error -y -f concat -safe 0 -i .work/ny/seg/list.txt -i output/ny_music.wav -map 0:v -map 1:a -c:v libx264 -preset slow -crf 17 -maxrate 16M -bufsize 24M -profile:v high -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -movflags +faststart -shortest output/speed_o_controls_new_year_2027.mp4 && echo built
