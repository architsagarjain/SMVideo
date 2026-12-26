#!/bin/bash
# After tools/render3d.sh: soundtrack + assembly -> output/speed_o_controls_2026_review.mp4
cd "$(dirname "$0")/.."; B=/home/user/SMVideo/express_newyear/.work/bl/bin/python; export OMP_NUM_THREADS=1; mkdir -p .work/seg output
[ output/film_music.wav -nt video/tools/music.py ] || $B video/tools/music.py | head -1
for k in $(seq 0 11); do echo $k; done | xargs -P 4 -I{} $B video/tools/film.py chunk {} 12 .work/seg/{}.mp4 || exit 1
for k in $(seq 0 11); do echo "file '$PWD/.work/seg/$k.mp4'"; done > .work/seg/list.txt
ffmpeg -nostdin -loglevel error -y -f concat -safe 0 -i .work/seg/list.txt -i output/film_music.wav -map 0:v -map 1:a -c:v libx264 -preset slow -crf 17 -maxrate 14M -bufsize 20M -profile:v high -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -movflags +faststart -shortest output/speed_o_controls_2026_review.mp4 && echo built
