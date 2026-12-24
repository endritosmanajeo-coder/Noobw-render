#!/bin/bash
# the last steps of film 2, one after the other: parts, join, checks, phone version
cd /home/claude/p38; M=/dev/shm/p38
for q in 0 1 2; do [ -f $M/part_$q.mkv ] || python3 finish38.py part $q; done
for i in $(seq 1 200); do [ -f out/arc/k1.mkv ] && break; sleep 3; done
python3 finish38.py unpack; python3 finish38.py part 3; python3 finish38.py join $M/film.mp4; python3 /home/claude/p37/check37.py $M/film.mp4; ls -la $M/film.mp4; echo FINDONE
