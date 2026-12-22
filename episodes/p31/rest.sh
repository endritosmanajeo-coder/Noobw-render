#!/bin/bash
# rest.sh: the last three shots of video 3 (s11 with the careful cleaning it was started with, s12 and s13 with the quick one, which looks the same)
cd /home/claude/p31; clean() { find out/fr -size 0 -delete; python3 -c "
import glob,os
for f in sorted(glob.glob('out/fr/g_*.jpg'),key=os.path.getmtime)[-2:]:
    if open(f,'rb').read()[-2:]!=b'\xff\xd9': os.remove(f); print('removed',f)"; }
clean; PCT=100 SPP=4 PRE=ACCURATE timeout 2400 python3 shots.py render 13 14 >> out/render.log 2>&1; clean
PCT=100 SPP=4 PRE=FAST timeout 2400 python3 shots.py render 14 16 >> out/render.log 2>&1; clean; echo READY $(ls out/fr | wc -l) > out/rest.done
