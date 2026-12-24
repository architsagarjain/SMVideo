#!/usr/bin/env bash
# Builds output/express_cranes_2026.mp4 (1080x1350, 30 fps, 61.2 s, H.264 + AAC). FONT=A..F picks the typeface. The two 3D scenes render first, then the film in two halves.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p .work output
B=${REMOTION_BROWSER:-/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell}
python3 tools/music.py .work/music.wav &
[ -d video/node_modules/three ] || (cd video && npm i --no-save --no-audit --no-fund three@0.169)
[ -f video/public/gi/257.jpg ] || { for r in -13:28 29:71 72:114 115:157; do node tools/g3/shoot.js india video/public/gi 1 $r & done; wait; }
[ -f video/public/gl/298.jpg ] || { for r in -13:40 41:92 93:145 146:198; do node tools/g3/shoot.js logo video/public/gl 1 $r & done; wait; }
(cd video && npx remotion bundle src/index.ts --out-dir "$PWD/../.work/bundle" --log=error >/dev/null
 for r in 0-917 918-1835; do npx remotion render "$PWD/../.work/bundle" Film "../.work/$r.mp4" --frames=$r --crf=12 --concurrency=2 --browser-executable="$B" --log=error --muted --props="{\"font\":\"${FONT:-A}\"}" & done; wait)
wait
printf "file '0-917.mp4'\nfile '918-1835.mp4'\n" > .work/list.txt
ffmpeg -nostdin -loglevel error -y -f concat -i .work/list.txt -i .work/music.wav -map 0:v -map 1:a -c:v libx264 -crf 17 -preset medium -r 30 \
  -pix_fmt yuv420p -profile:v high -af "loudnorm=I=-14:TP=-1.2:LRA=9" -c:a aac -b:a 256k -ar 48000 -t 61.2 -movflags +faststart output/express_cranes_2026.mp4
echo "done: output/express_cranes_2026.mp4"
