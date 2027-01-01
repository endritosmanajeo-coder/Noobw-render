#!/bin/bash
# painter B: all the other shots
cd /home/claude/p57; export PCT=100 SPP=3 PRE=FAST LV=2 LID=hall,door,bed DONEF=done_b ORDER=${1:-3,5,0,2,6,1,4,7,8,10}
for k in 1 2 3 4 5 6; do [ -f out/done_b ] && break; echo "$(date) B start $k have $(ls out/fr 2>/dev/null | wc -l)" >> out/go.log; python3 shots.py film > out/render_b.log 2>&1; done; echo "$(date) B painted $(ls out/fr | wc -l)" >> out/go.log
