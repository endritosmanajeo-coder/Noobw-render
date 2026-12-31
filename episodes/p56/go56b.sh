#!/bin/bash
# the second painter: other shots
cd /home/claude/p56; export PCT=100 SPP=3 PRE=FAST LV=${2:-1} DONEF=done_b ORDER=${1:-0,3,5,8,1,2,4,6,7,9,10,15,16,17,18,19,20,21}
for k in 1 2 3 4 5 6; do [ -f out/done_b ] && break; echo "$(date) B start $k have $(ls out/fr 2>/dev/null | wc -l)" >> out/go.log; python3 shots.py film > out/render_b.log 2>&1; done; echo "$(date) B painted $(ls out/fr | wc -l)" >> out/go.log
