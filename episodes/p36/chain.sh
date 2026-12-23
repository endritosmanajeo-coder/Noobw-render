#!/bin/bash
# chain.sh: the whole film in pieces, so that every piece starts with the newest shots.py
cd /home/claude/p36; rm -f out/long.done out/chain.done
for r in "0 1" "1 2" "2 4" "4 6" "6 8" "8 10" "10 12"; do ./long.sh $r; done
echo ALL > out/chain.done
