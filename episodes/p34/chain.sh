#!/bin/bash
# chain.sh: the whole film in pieces, so that every piece starts with the newest shots.py
cd /home/claude/p34; rm -f out/long.done out/chain.done
for r in "0 2" "2 4" "4 6" "6 9" "9 11" "11 13"; do ./long.sh $r; done
echo ALL > out/chain.done
