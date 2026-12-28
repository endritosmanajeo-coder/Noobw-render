#!/bin/bash
# waits until video 1 has all its pictures, then renders video 2 (keeps finished pictures, can be started again)
cd /home/claude/p50; export PCT=100 SPP=3 PRE=FAST
while [ $(ls /home/claude/p49/out/fr | wc -l) -lt 645 ]; do sleep 20; done
sleep 15
for k in 1 2 3 4 5; do
  timeout 36000 python3 shots.py render 0 2000 > out/render.log 2>&1
  n=$(ls out/fr | wc -l); echo "$(date) pass $k pictures $n" >> out/go.log
  [ $n -ge $(python3 -c "import json; print(int(round(json.load(open('build/timeline.json'))['end'] * 24)))") ] && break
done
touch out/done
