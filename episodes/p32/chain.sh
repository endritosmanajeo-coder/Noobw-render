#!/bin/bash
# chain.sh: the whole film in pieces, so that every piece starts with the newest shots.py
cd /home/claude/p32; rm -f out/long.done
for r in "0 2" "2 4" "4 6" "6 9" "9 13" "13 18" "18 22" "22 25" "25 27"; do ./long.sh $r; done
echo ALL > out/chain.done
