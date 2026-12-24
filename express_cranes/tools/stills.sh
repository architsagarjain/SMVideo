#!/bin/bash
# Quick frames for checking: tools/stills.sh OUTDIR START-END[,every] ... each range renders as its own low-res sequence
cd "$(dirname "$0")/../video" || exit 1
B=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell; O=$1; shift
npx remotion bundle src/index.ts --out-dir "$O/bundle" --log=error >/dev/null || exit 1
for r in "$@"; do npx remotion render "$O/bundle" Film "$O/$r.mp4" --frames=$r --scale=${SC:-0.4} --every-nth-frame=${NTH:-6} --concurrency=${CC:-2} --muted --browser-executable=$B --log=error & done; wait
