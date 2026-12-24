#!/bin/bash
# Fast low-resolution pass of the whole film for checking: tools/draft.sh OUT.mp4 [START-END]
cd "$(dirname "$0")/../video" || exit 1
B=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
npx remotion render src/index.ts ${COMP:-Film} "$1" ${2:+--frames=$2} --scale=0.4 --concurrency=4 --browser-executable=$B --log=error
