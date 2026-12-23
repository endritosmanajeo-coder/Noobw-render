#!/bin/bash
# again36.sh: when the whole slipper film is rendered, shot s1 (his arm stays below his mouth, he is not cut off) and shot s8 (Mom's face is in the picture) once more
for i in $(seq 1 3000); do [ -f /home/claude/p36/out/chain.done ] && break; sleep 6; done
cd /home/claude/p36; [ -f out/again.done ] || { for f in $(seq -f %04g 42 120) $(seq -f %04g 457 505); do rm -f out/fr/g_$f.jpg; done; ./long.sh 1 2; ./long.sh 8 9; echo OK > out/again.done; }
