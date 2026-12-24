#!/bin/bash
mkdir -p /dev/shm/p37; for i in $(seq 1 16); do nice -n 5 flock /home/claude/p37/cpu.lock python3 /home/claude/p37/say.py gen 160; grep -q ALLDONE /dev/shm/p37/say.log && break; sleep 2; done
