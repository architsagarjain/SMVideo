#!/usr/bin/env bash
# Builds output/aerial_infra_2026_v4.mp4 (1080x1350, 30 fps, 48 s, H.264 + AAC). The film is rendered in two halves at once.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p .work output
[ -f video/public/v3/g_a.jpg ] || python3 tools/prep_v3.py
B=${REMOTION_BROWSER:-/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell}
python3 tools/music_v3.py .work/music.wav &
(cd video && npx remotion bundle src/index.ts --out-dir "$PWD/../.work/bundle" --log=error >/dev/null
 for r in 0-719 720-1439; do npx remotion render "$PWD/../.work/bundle" Film "../.work/$r.mp4" --frames=$r --crf=12 --concurrency=2 --browser-executable="$B" --log=error --muted & done; wait)
wait
printf "file '0-719.mp4'\nfile '720-1439.mp4'\n" > .work/list.txt
ffmpeg -nostdin -loglevel error -y -f concat -i .work/list.txt -i .work/music.wav -map 0:v -map 1:a -c:v libx264 -crf 17 -preset medium -r 30 \
  -pix_fmt yuv420p -profile:v high -af "loudnorm=I=-14:TP=-1.2:LRA=9" -c:a aac -b:a 256k -ar 48000 -t 48 -movflags +faststart output/aerial_infra_2026_v4.mp4
echo "done: output/aerial_infra_2026_v4.mp4"
