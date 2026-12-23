#!/bin/bash
# night2.sh: after video 7 the shots of the Santa film where faces are big (solid faces, eyes that pop out), then video 8; can be started again at any time, finished pictures are kept
for i in $(seq 1 4000); do [ -f /home/claude/p35/out/chain.done ] && break; pgrep -f "chain.sh" > /dev/null || (cd /home/claude/p35 && ./chain.sh); sleep 10; done
cd /home/claude/p33
if [ ! -f out/v2.done ]; then
  if [ ! -f out/v2.removed ]; then for f in $(seq -f %04g 54 141) $(seq -f %04g 172 298) $(seq -f %04g 353 408) $(seq -f %04g 562 608); do rm -f out/fr/g_$f.jpg; done; touch out/v2.removed; fi
  for r in "1 3" "4 7" "9 10" "13 15"; do ./long.sh $r; done; echo ALL > out/v2.done
fi
cd /home/claude/p36; mkdir -p out/fr; [ -f out/chain.done ] || ./chain.sh
