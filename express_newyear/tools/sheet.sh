#!/bin/bash
# tools/sheet.sh OUTDIR SCALE SPP "A C" "B D" : renders groups at once, then one contact strip
cd "$(dirname "$0")/.."; O=$1; SC=$2; SP=$3; shift 3
for g in "$@"; do (for n in $g; do timeout 1500 .work/bl/bin/python tools/frames.py $n $SC $SP 2 $O/$n.png 2>&1 | grep -E "Error|File" | grep -v CUEW; done) & done; wait
