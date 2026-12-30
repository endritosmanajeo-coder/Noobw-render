#!/bin/bash
# after the memories: the bedroom. first everything without the album, then the photos are printed, then the album
cd /home/claude/p54; while ! grep -q " C 9-11" out/go.log 2>/dev/null; do sleep 5; done; while [ -f HOLD ]; do sleep 5; done
bash ren.sh A 11 16; bash ren.sh A 18 21; bash ren.sh A 22 23; bash ren.sh A 1 2; bash ren.sh A 4 5; bash ren.sh A 6 7
