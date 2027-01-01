#!/bin/bash
# painter A goes on with the shots of the boy when the close shots are ready
cd /home/claude/p57; while [ ! -f out/done_ok ]; do sleep 5; done
export PCT=100 SPP=3 PRE=FAST LV=2 LID=none DONEF=done_c ORDER=10,8,7,4,1
for k in 1 2 3 4; do [ -f out/done_c ] && break; echo "$(date) C start $k have $(ls out/fr 2>/dev/null | wc -l)" >> out/go.log; python3 shots.py film > out/render_c.log 2>&1; done; echo "$(date) C painted $(ls out/fr | wc -l)" >> out/go.log
