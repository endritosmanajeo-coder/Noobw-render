#!/bin/bash
cd /home/claude/p37; for q in 1 2 3; do [ -f /dev/shm/p37/part_$q.mkv ] || python3 finish37.py part $q; done; while pgrep -f "shots.py render" > /dev/null; do sleep 2; done; [ -f /dev/shm/p37/part_0.mkv ] || python3 finish37.py part 0; echo PARTSDONE
