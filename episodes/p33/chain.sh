#!/bin/bash
# chain.sh: the whole film in pieces, so that every piece starts with the newest shots.py
cd /home/claude/p33; rm -f out/long.done out/chain.done
for r in "0 3" "3 6" "6 9" "9 11" "11 13" "13 16"; do ./long.sh $r; done
echo ALL > out/chain.done
