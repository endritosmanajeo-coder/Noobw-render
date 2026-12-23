#!/bin/bash
# the big render, part by part; start it again after a break, finished pictures stay
cd /home/claude/p37
for p in "0 316" "316 576" "576 906" "906 1305" "1305 1583" "1583 1933" "1933 2233" "2233 2540" "2540 2780" "2780 3084"; do set -- $p; python3 shots.py render $1 $2 2>&1 | grep -E "real|REAL|made|DONE|rror|line|Killed" >> /dev/shm/p37/night.log; done; echo ALLDONE >> /dev/shm/p37/night.log
