#!/bin/bash
# renders the New Year episode as soon as video 2 is done
cd /home/claude/p51; export PCT=110 SPP=3 PRE=FAST
while [ ! -f /home/claude/p50/out/done ]; do sleep 20; done
for k in 1 2 3 4 5; do timeout 36000 python3 shots.py render 0 13 > out/render.log 2>&1; n=$(ls out/fr | wc -l); echo "$(date) pass $k pictures $n" >> out/go.log; [ $n -ge $(python3 -c "import json; print(round(json.load(open('build/timeline.json'))['end']*24))") ] && break; done
touch out/done
