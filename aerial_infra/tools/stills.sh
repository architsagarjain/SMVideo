#!/bin/bash
# Render the V2 look frames: tools/stills.sh OUTDIR [Scene ...]
cd "$(dirname "$0")/../video" || exit 1
OUT=$1; shift; SC=${*:-Intro Fleet Countries People}
B=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
npx remotion bundle src/index.ts --out-dir ${TMPDIR:-/tmp}/ai_bundle --log=error >/dev/null || exit 1
for s in $SC; do npx remotion still ${TMPDIR:-/tmp}/ai_bundle "$s" "$OUT/$s.png" --browser-executable=$B --log=error & done; wait
