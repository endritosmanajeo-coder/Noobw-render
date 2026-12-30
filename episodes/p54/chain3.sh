#!/bin/bash
# after the memories: his open mouth ("Me?") and the hats in photo 1 again, then the bedroom. First everything without the album, then the photos are printed, then the album
cd /home/claude/p54; while ! grep -q " C 9-11" out/go.log 2>/dev/null; do sleep 3; done
export PCT=106 SPP=3 PRE=FAST
for n in 0930 $(seq -f %04g 1000 1016); do rm -f out/fr/g_$n.jpg out/z/z_$n.exr; done
SET=B RANGE=930,930 python3 shots.py render 0 23 > out/render_B2.log 2>&1; SET=B RANGE=1000,1016 python3 shots.py render 0 23 >> out/render_B2.log 2>&1; echo "$(date) B2 ready" >> out/go.log
while [ -f HOLD ]; do sleep 3; done
bash ren.sh A 11 16; bash ren.sh A 18 21; bash ren.sh A 22 23; bash ren.sh A 1 2; bash ren.sh A 4 5; bash ren.sh A 6 7
while [ -f HOLD2 ]; do sleep 3; done
( export PCT=200 SPP=4 OUT=ph; SET=B LIST=930,330 python3 shots.py list; SET=C LIST=416,498 python3 shots.py list; SET=A LIST=605,1331 python3 shots.py list ) > out/ph.log 2>&1; echo "$(date) photos ready" >> out/go.log; python3 pages.py out/ph > out/pages.log 2>&1; bash ren.sh A 5 6; bash ren.sh A 0 1; bash ren.sh A 2 4; bash ren.sh A 7 8; bash ren.sh A 21 22; touch out/done
