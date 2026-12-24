#!/bin/bash
# what is still missing, in this order; can be started again after a break
cd /home/claude/p37
for p in "2233 2540" "75 140" "203 224" "1560 1583" "2662 2871" "3023 3111"; do set -- $p; python3 shots.py render $1 $2 2>&1 | grep --line-buffered -E "real|REAL|made|DONE|rror|line|Killed" >> /dev/shm/p37/night3.log; done
[ -f build/c2var.jpg ] || python3 t23.py 2>&1 | grep -E "LEG|VARIANTS|rror|line" >> /dev/shm/p37/night3.log; echo ALL3DONE >> /dev/shm/p37/night3.log
