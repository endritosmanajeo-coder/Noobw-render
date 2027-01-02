#!/bin/bash
cd /home/claude/p58; export CHEAP=1 NOSSS=1 PCT=100 SPP=3 PRE=FAST LV=2
p() { CAST=$1 ORDER=$2 DONEF=done_$3 python3 shots_film.py film > out/$3.log 2>&1; }
p tell,many,lid,skull,flesh,tall 1,12 m1; p none 15 m2; p eyes 17 m3; p flesh 10 m4; p tall 13 m5; echo all > out/done_d
