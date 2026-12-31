#!/bin/bash
# paints the whole film; when the program stops for any reason it starts again and goes on with the missing pictures
cd /home/claude/p55; export PCT=100 SPP=3 PRE=FAST
for k in 1 2 3 4 5 6; do n=$(ls out/fr 2>/dev/null | wc -l); [ "$n" -ge 1157 ] && break; echo "$(date) start $k have $n" >> out/go.log; python3 shots.py render 0 21 > out/render.log 2>&1; done; echo "$(date) painted $(ls out/fr | wc -l)" >> out/go.log; touch out/done
