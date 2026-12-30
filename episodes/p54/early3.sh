#!/bin/bash
cd /home/claude/p54
for r in 0,52 71,201 241,270; do RANGE=$r nice -n 19 python3 fin54.py frames 0 1 > out/early.log 2>&1; echo "$(date) early $r" >> out/early_done.log; done
