#!/usr/bin/env bash
# Cut, stabilise, grade and crop the chosen shots from the raw site video into public/clips/.
# Usage: tools/prep_clips.sh /path/to/raw.mp4
set -euo pipefail
SRC="$1"
OUT=public/clips
TMP=$(mktemp -d)
mkdir -p "$OUT"
# name  start  duration   (seconds in the raw clip)
SHOTS="a 0.5 4.0
b 30.0 4.0
c 40.0 4.5
d 57.5 5.0
e 63.0 4.5
f 88.0 4.0
g 108.0 4.0"
# frame window in the layout is 977x606 (1.613:1); 640x480 -> crop 640x396, scale up
GRADE="hqdn3d=1.5:1.5:4:4,eq=contrast=1.06:saturation=1.12:gamma=0.98,unsharp=5:5:0.6"
while read -r name ss dur; do
  ffmpeg -nostdin -loglevel error -y -ss "$ss" -t "$dur" -i "$SRC" -an -vf "fps=30" -c:v libx264 -crf 10 -preset fast "$TMP/$name.mp4"
  ffmpeg -nostdin -loglevel error -y -i "$TMP/$name.mp4" -vf "vidstabdetect=shakiness=6:accuracy=12:result=$TMP/$name.trf" -f null -
  ffmpeg -nostdin -loglevel error -y -i "$TMP/$name.mp4" -an \
    -vf "vidstabtransform=input=$TMP/$name.trf:smoothing=18:optzoom=1:zoomspeed=0.2:interpol=bicubic,crop=640:396:0:42,scale=978:606:flags=lanczos,$GRADE,format=yuv420p" \
    -c:v libx264 -crf 12 -preset slow -r 30 "$OUT/shot_$name.mp4"
  echo "shot $name done"
done <<< "$SHOTS"
rm -rf "$TMP"
