#!/bin/bash
# one painter with the whole family, one with a single monster at a time (two whole families do not fit into the memory)
cd /home/claude/p58; export CHEAP=1 NOSSS=1 PCT=100 SPP=3 PRE=FAST LV=2
ALL=tell,many,lid,skull,flesh,tall,eyes
p() { CAST=$1 ORDER=$2 DONEF=done_$3 python3 shots_film.py film > out/$3.log 2>&1; }
( while kill -0 $1 2>/dev/null; do sleep 3; done; p $ALL 16,1,14,12 h1; p none 15 h2; p eyes 17 h3; p flesh 10 h4; p tall 13,11,8 h5; p lid 5 h6; p many 3 h7; p skull 7 h8 ) &
( while kill -0 $2 2>/dev/null; do sleep 3; done; p skull 7 l1; p many 3 l2; p lid 5 l3; p tall 8,11,13 l4; p flesh 10 l5; p eyes 17 l6; p none 15 l7 ) &
wait; echo all > out/done_all
