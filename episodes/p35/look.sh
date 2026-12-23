#!/bin/bash
# look.sh NAME COLS W PCT ranges... : build check + small pictures, the big render waits meanwhile
cd /home/claude/p35; /home/claude/hold.sh stop; n=$1; c=$2; w=$3; p=$4; shift 4
timeout 200 python3 shots.py none 2>&1 | grep -E "Error|error|Trace|File .*shots|built" | grep -v CUEW | tail -6 | cut -c1-400
PCT=$p COLS=$c W=$w timeout 560 python3 strip.py $n "$@" 2>&1 | tail -10 | cut -c1-400; /home/claude/hold.sh go; date
