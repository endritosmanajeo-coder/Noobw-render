#!/bin/bash
# painter A: the close shots with the finest skin
cd /home/claude/p57; export PCT=100 SPP=3 PRE=FAST LV=3 MAXF=653 LID=bed,ceil ORDER=${1:-12,11,9}
for k in 1 2 3 4 5 6; do [ -f out/done_ok ] && break; echo "$(date) A start $k have $(ls out/fr 2>/dev/null | wc -l)" >> out/go.log; python3 shots.py film > out/render.log 2>&1; done; echo "$(date) A painted $(ls out/fr | wc -l)" >> out/go.log
