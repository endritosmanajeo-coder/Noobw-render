#!/bin/bash
cd /home/claude/p39
for n in 2 3 4; do
  if [ $n = 4 ]; then while [ ! -f /dev/shm/p39/c/m1.mkv ] || [ ! -f /dev/shm/p39/c/l1.mkv ] || [ ! -f /dev/shm/p39/c/l2.mkv ]; do sleep 2; done; fi
  python3 make39.py $n /dev/shm/p39/part$n.mp4
done; echo RESTDONE
