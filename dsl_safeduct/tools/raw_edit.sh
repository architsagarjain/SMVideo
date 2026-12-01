#!/usr/bin/env bash
# Plain edited cut (no graphics): same 7 shots, stabilised + graded, full 4:3 frame, crossfades, music.
# Usage: tools/raw_edit.sh /path/to/raw.mp4 [output.mp4]
set -euo pipefail
SRC="$1"; OUT="${2:-output/dsl_safeduct_raw_edit_1440x1080.mp4}"
TMP=$(mktemp -d)
SHOTS="a 0.5 4.0
b 30.0 4.0
c 40.0 4.5
d 57.5 5.0
e 63.0 4.5
f 88.0 4.0
g 108.0 4.0"
GRADE="hqdn3d=1.5:1.5:4:4,eq=contrast=1.06:saturation=1.12:gamma=0.98,unsharp=5:5:0.6"
XF=0.4
list=(); durs=()
while read -r name ss dur; do
  ffmpeg -nostdin -loglevel error -y -ss "$ss" -t "$dur" -i "$SRC" -an -vf fps=30 -c:v libx264 -crf 10 -preset fast "$TMP/$name.mp4"
  ffmpeg -nostdin -loglevel error -y -i "$TMP/$name.mp4" -vf "vidstabdetect=shakiness=6:accuracy=12:result=$TMP/$name.trf" -f null -
  ffmpeg -nostdin -loglevel error -y -i "$TMP/$name.mp4" -an \
    -vf "vidstabtransform=input=$TMP/$name.trf:smoothing=18:optzoom=1:zoomspeed=0.2:interpol=bicubic,scale=1440:1080:flags=lanczos,$GRADE,format=yuv420p,settb=1/30" \
    -c:v libx264 -crf 12 -preset slow -r 30 "$TMP/s_$name.mp4"
  list+=("$TMP/s_$name.mp4")
  durs+=("$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$TMP/s_$name.mp4")")
done <<< "$SHOTS"
# chain crossfades
inputs=(); for f in "${list[@]}"; do inputs+=(-i "$f"); done
fc=""; prev="[0:v]"; off=0
for i in $(seq 1 $((${#list[@]} - 1))); do
  off=$(python3 -c "print(round($off + ${durs[$((i-1))]} - $XF, 4))")
  fc+="${prev}[$i:v]xfade=transition=fade:duration=$XF:offset=$off[v$i];"; prev="[v$i]"
done
total=$(python3 -c "print(round($off + ${durs[-1]}, 4))")
python3 "$(dirname "$0")/music.py" "$TMP/music.wav" "$total"
ffmpeg -nostdin -loglevel error -y "${inputs[@]}" -i "$TMP/music.wav" -filter_complex "${fc%;}" -map "$prev" -map "${#list[@]}:a" \
  -c:v libx264 -crf 16 -preset slow -pix_fmt yuv420p -profile:v high -r 30 -movflags +faststart \
  -af "loudnorm=I=-16:TP=-1.5:LRA=11" -c:a aac -b:a 192k -ar 44100 -shortest "$OUT"
rm -rf "$TMP"
echo "done: $OUT ($total s)"
