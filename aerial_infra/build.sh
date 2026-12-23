#!/usr/bin/env bash
# Builds output/aerial_infra_2026_review.mp4 (1080x1350, 30 fps, 30 s, H.264 + AAC).
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p .work output
BROWSER=${REMOTION_BROWSER:-/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell}
python3 tools/music.py .work/music.wav
(cd video && npx remotion render AerialInfra ../.work/video.mp4 --browser-executable="$BROWSER" --concurrency=4 --log=error)
ffmpeg -nostdin -loglevel error -y -i .work/video.mp4 -i .work/music.wav -map 0:v -map 1:a -c:v libx264 -crf 17 -preset slow \
  -pix_fmt yuv420p -profile:v high -af "loudnorm=I=-14:TP=-1.0:LRA=9" -c:a aac -b:a 256k -ar 48000 -shortest -movflags +faststart \
  output/aerial_infra_2026_review.mp4
echo "done: output/aerial_infra_2026_review.mp4"
