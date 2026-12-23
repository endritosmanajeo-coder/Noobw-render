#!/bin/bash
# next35.sh: waits until video 6 is rendered, renders its shot s1 once more (the plunger falls now, the neck grows into the head), then renders video 7
for i in $(seq 1 2000); do [ -f /home/claude/p34/out/chain.done ] && break; sleep 15; done
cd /home/claude/p34; if [ ! -f out/s1again.done ]; then for f in $(seq -f %04g 57 102); do rm -f out/fr/g_$f.jpg; done; ./long.sh 1 2; echo OK > out/s1again.done; fi
echo ALL > out/all.done
cd /home/claude/p35; mkdir -p out/fr; ./chain.sh
