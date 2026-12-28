#!/bin/bash
# go.sh : renders all shots one after the other, keeps finished pictures, starts again by itself
cd /home/claude/p49; mkdir -p out/fr
clean() { find out/fr -size 0 -delete; python3 -c "
import glob,os
for f in sorted(glob.glob('out/fr/g_*.jpg'),key=os.path.getmtime)[-2:]:
    if open(f,'rb').read()[-2:]!=b'\xff\xd9': os.remove(f)"; }
for try in 1 2 3 4 5 6 7 8; do clean; PCT=${PCT:-120} SPP=3 PRE=FAST timeout 30000 python3 shots.py render 0 15 >> out/render.log 2>&1; r=$?; clean; n=$(ls out/fr | wc -l); echo "$(date +%H:%M) run $try ended with $r, $n pictures" >> out/go.log; [ $n -ge 645 ] && break; done
echo READY > out/done
