#!/bin/bash
# Prepares the source clips for kundli.py in $KM_SRC (default /tmp/claude-0/km/src).
# 1) source Kundli video -> 1080x1920, sparkle watermark removed per segment (../fufaji_reel/remove_sparkle.py)
# 2) slow-mo / cropped pieces: a (man, 0-1.05 s at 0.25x), b (gold chart), c (unused galaxy), d (chart pointing), e1-e3 (SM Drive wedding clips)
# See the commit history / README for the exact ffmpeg commands used.
