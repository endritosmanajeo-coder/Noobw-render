#!/bin/bash
cd /home/claude/p53; export PCT=106 SPP=3 PRE=FAST; mkdir -p out/fr; rm -f out/done
for k in 1 2 3 4 5 6; do find out/fr -size 0 -delete; timeout 36000 python3 shots.py render 0 17 > out/render.log 2>&1; n=$(ls out/fr | wc -l); echo "$(date) pass $k pictures $n" >> out/go.log; [ $n -ge $(python3 -c "import json; print(round(json.load(open('build/timeline.json'))['end']*24))") ] && break; done
touch out/done
