#!/bin/bash
cd /home/claude/p58; export CHEAP=1 NOSSS=1 PCT=100 SPP=3 PRE=FAST LV=2
p() { CAST=$1 ORDER=$2 DONEF=done_$3 python3 shots_film.py film > out/$3.log 2>&1; }
rm -f out/done_all
( p none 15 e1; p eyes 17 e2 ) &
( sleep 25; p flesh 10 e3; p eyes 17 e4 ) &
wait; echo all > out/done_all
