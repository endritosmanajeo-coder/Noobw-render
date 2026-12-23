#!/bin/bash
# run.sh SECONDS command... : waits for its turn on the machine, then runs with a time limit (without counting the waiting)
s=$1; shift; cd /home/claude/p37; exec nice -n 5 flock cpu.lock timeout $s "$@"
