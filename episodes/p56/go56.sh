#!/bin/bash
# paints the whole film; when the program stops for any reason it starts again and goes on with the missing pictures
cd /home/claude/p56; export PCT=100 SPP=3 PRE=FAST LV=3 ORDER=${1:-12,14,22,13,11,5,8,0,3,1,2,4,6,7,9,10,15,16,17,18,19,20,21}
for k in 1 2 3 4 5 6; do [ -f out/done_ok ] && break; echo "$(date) start $k have $(ls out/fr 2>/dev/null | wc -l)" >> out/go.log; python3 shots.py film > out/render.log 2>&1; done; echo "$(date) painted $(ls out/fr | wc -l)" >> out/go.log
