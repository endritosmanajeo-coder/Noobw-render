#!/bin/bash
# long.sh NSHOTS TOTAL SECONDS : one bounded render run; finished pictures are kept, a half-written one is removed
cd /home/claude/p31; mkdir -p out/fr; find out/fr -size 0 -delete
[ "$(ls out/fr | wc -l)" -lt "$2" ] && PCT=100 SPP=4 PRE=ACCURATE timeout $3 python3 shots.py render 0 $1 >> out/render.log 2>&1
find out/fr -size 0 -delete
python3 -c "
import glob,os
for f in sorted(glob.glob('out/fr/g_*.jpg'),key=os.path.getmtime)[-2:]:
    if open(f,'rb').read()[-2:]!=b'\xff\xd9': os.remove(f); print('removed',f)
print(len(os.listdir('out/fr')))"
