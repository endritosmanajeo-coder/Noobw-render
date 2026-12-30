#!/bin/bash
# the final look for everything that is already painted, only in the free moments of the machine
cd /home/claude/p54
for r in 740,929 955,1161 1162,1237 352,415 438,497 520,604 54,69 203,239 272,308; do RANGE=$r nice -n 19 python3 fin54.py frames 0 1 > out/early.log 2>&1; echo "$(date) early $r" >> out/early_done.log; done
