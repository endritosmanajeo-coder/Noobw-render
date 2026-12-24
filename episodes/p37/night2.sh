#!/bin/bash
# after the big render: the missing part, the repaired hands, a test for the clouds round the leg
cd /home/claude/p37; while pgrep -f "bash ./night.sh" > /dev/null; do sleep 5; done
if [ ! -f build/fix1.done ]; then for i in $(seq 75 139) $(seq 205 221) $(seq 1562 1582); do rm -f $(printf "out/fr/g_%04d.jpg" $i); done; touch build/fix1.done; fi
for p in "2233 2540" "75 140" "203 224" "1560 1583"; do set -- $p; python3 shots.py render $1 $2 2>&1 | grep --line-buffered -E "real|REAL|made|DONE|rror|line|Killed" >> /dev/shm/p37/night.log; done
python3 t23.py 2>&1 | grep -E "LEG|VARIANTS|rror|line" >> /dev/shm/p37/night.log; echo FIXDONE >> /dev/shm/p37/night.log
