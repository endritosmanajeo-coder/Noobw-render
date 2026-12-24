#!/bin/bash
# renders the film, shot after shot; can be started again at any time (finished shots are packed in out/arc)
mkdir -p /dev/shm/p38 /dev/shm/p37; cd /home/claude/p38
for i in 1 2 3 4 5 6; do SPP=${SPP:-2} python3 shots.py render ${1:-0} ${2:-99999} >> /dev/shm/p38/night.log 2>&1; tail -1 /dev/shm/p38/night.log | grep -q "PART DONE" && break; sleep 3; done; echo NIGHTDONE >> /dev/shm/p38/night.log
