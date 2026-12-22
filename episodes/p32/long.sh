#!/bin/bash
# long.sh A B : renders the shots A..B-1 of video 4; finished pictures are kept, a half-written one is removed; starts again by itself if Blender dies
cd /home/claude/p32; mkdir -p out/fr
clean() { find out/fr -size 0 -delete; python3 -c "
import glob,os
for f in sorted(glob.glob('out/fr/g_*.jpg'),key=os.path.getmtime)[-2:]:
    if open(f,'rb').read()[-2:]!=b'\xff\xd9': os.remove(f); print('removed',f)"; }
for try in 1 2 3 4 5 6; do
  clean; PCT=100 SPP=4 PRE=FAST timeout 30000 python3 shots.py render $1 $2 >> out/render.log 2>&1; r=$?; clean; echo "$(date +%H:%M) run $try ended with $r, $(ls out/fr | wc -l) pictures" >> out/long.log; [ $r -eq 0 ] && break
done
echo READY > out/long.done
