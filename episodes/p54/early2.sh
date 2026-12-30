#!/bin/bash
# the photos are printed: now the pictures where a photo opens
cd /home/claude/p54
for r in 605,739 330,351 416,437 498,519 930,954 1331,1366; do RANGE=$r nice -n 19 python3 fin54.py frames 0 1 > out/early.log 2>&1; echo "$(date) early $r" >> out/early_done.log; done
