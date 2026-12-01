#!/usr/bin/env bash
# Rebuild the 1:1 DSL Safeduct post video.
#   ./build.sh /path/to/raw_site_video.mp4   (re-cuts the shots first)
#   ./build.sh                               (re-renders from the prepared clips in public/clips)
# Needs: node + npm (npm install), python3 with numpy, scipy, opencv-python-headless; ffmpeg with libvidstab.
set -euo pipefail
cd "$(dirname "$0")"
[ -d node_modules ] || npm install --no-fund --no-audit
[ ! -f public/assets/plate.png ] && python3 tools/extract_assets.py reference/reference_post.webp
[ $# -ge 1 ] && tools/prep_clips.sh "$1"
python3 tools/music.py public/audio/music.wav 29.4333
BROWSER=${REMOTION_BROWSER:-/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell}
mkdir -p out output
npx remotion render DslSafeduct out/render.mp4 --browser-executable="$BROWSER" --concurrency=4
ffmpeg -nostdin -loglevel error -y -i out/render.mp4 -c:v libx264 -crf 17 -preset slow -pix_fmt yuv420p \
  -profile:v high -movflags +faststart -af "loudnorm=I=-16:TP=-1.5:LRA=11" -c:a aac -b:a 192k -ar 44100 \
  output/dsl_safeduct_1080x1080.mp4
echo "done: output/dsl_safeduct_1080x1080.mp4"
