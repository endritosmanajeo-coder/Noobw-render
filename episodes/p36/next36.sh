#!/bin/bash
# next36.sh: waits until video 7 is rendered, then renders video 8
for i in $(seq 1 3000); do [ -f /home/claude/p35/out/chain.done ] && break; sleep 15; done
cd /home/claude/p36; mkdir -p out/fr; ./chain.sh
