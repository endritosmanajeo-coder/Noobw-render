#!/bin/bash
# THE MANY at the window: the old pictures move into a side folder, new ones are painted, then the chain goes on with the album
cd /home/claude/p54; while ! grep -q " A 6-7" out/go.log; do sleep 3; done
mkdir -p out/old_window; for n in $(seq -f %04g 628 739); do mv out/fr/g_$n.jpg out/old_window/; mv out/z/z_$n.exr out/old_window/; done
SET=A PCT=100 SPP=3 PRE=FAST RANGE=628,739 python3 shots.py render 0 23 > out/render_many.log 2>&1; echo "$(date) many ready" >> out/go.log; mv HOLD2 out/old_window/
