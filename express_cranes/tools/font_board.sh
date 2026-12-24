#!/bin/bash
# tools/font_board.sh BUNDLE OUTDIR : the same three film frames in every typeface
cd "$(dirname "$0")/../video"; B=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell; mkdir -p "$2"
for g in "A B" "C D" "E F"; do (for l in $g; do for f in 485 1130 1605; do npx remotion still "$1" Film "$2/$l$f.png" --frame=$f --scale=0.5 --props="{\"font\":\"$l\"}" --browser-executable=$B --log=error; done; done) & done; wait
