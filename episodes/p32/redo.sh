#!/bin/bash
# redo.sh: after the chain, renders the corrected shots again (s8: the mat no longer goes through him; s24: the lick and the hug without touching his arms; s20: the street without a black gap)
cd /home/claude/p32
while [ ! -f out/chain.done ]; do sleep 5; done
mkdir -p out/old; for f in $(seq 364 369) $(seq 513 578) $(seq 1126 1184) $(seq 1329 1352); do mv out/fr/g_$(printf %04d $f).jpg out/old/ 2>/dev/null; done
./long.sh 5 6; ./long.sh 8 9; ./long.sh 24 25; ./long.sh 20 21
echo OK > out/redo.done
