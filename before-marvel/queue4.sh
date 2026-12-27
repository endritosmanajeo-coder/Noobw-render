#!/bin/bash
cd /home/claude/p44
full() { [ $(ls f/$1 2>/dev/null | wc -l) -ge $2 ]; }
while pgrep -f "doom_shots.py S07" > /dev/null; do sleep 2; done
for q in "S07 134" "S08a 66" "S08b 86" "S09 66"; do set -- $q; for k in 1 2 3; do full $1 $2 || nice -n 6 python3 doom_shots.py $1 > doom_$1.log 2>&1; done; echo $1 done; done
nice -n 6 python3 split.py clean > split.log 2>&1; nice -n 6 python3 split.py go >> split.log 2>&1; echo S09b done
