#!/usr/bin/env bash
# Reframe the kids video (slight zoom, kids centred), drop its sound, add light cheerful music.
# Usage: ./build.sh /path/to/original.mp4
# Needs python3 with numpy, scipy, opencv-python-headless; ffmpeg with libx264 + aac.
set -euo pipefail
cd "$(dirname "$0")"
SRC="$1"; mkdir -p .work output
python3 tools/reframe.py "$SRC" .work/video.mp4 1.12
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 .work/video.mp4)
python3 tools/music.py .work/music.wav "$DUR"
ffmpeg -nostdin -loglevel error -y -i .work/video.mp4 -i .work/music.wav -map 0:v -map 1:a -c:v copy \
  -af "loudnorm=I=-18:TP=-1.5:LRA=11" -c:a aac -b:a 192k -ar 44100 -shortest -movflags +faststart \
  output/kids_circle_zoomed_music.mp4
echo "done: output/kids_circle_zoomed_music.mp4"
