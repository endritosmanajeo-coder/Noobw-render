#!/bin/bash
# next35.sh: waits until video 6 is rendered, then renders video 7
for i in $(seq 1 2000); do [ -f /home/claude/p34/out/chain.done ] && break; sleep 15; done
cd /home/claude/p35; mkdir -p out/fr; ./chain.sh
