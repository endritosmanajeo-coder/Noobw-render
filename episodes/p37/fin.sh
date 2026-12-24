#!/bin/bash
cd /home/claude/p37; for q in 3 0 2 1; do [ -f /dev/shm/p37/part_$q.mkv ] || python3 finish37.py part $q; done; echo PARTSDONE
