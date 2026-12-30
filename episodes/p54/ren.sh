#!/bin/bash
# bash ren.sh SET a b : renders the shots a..b-1 of a set, the photo moment (first 12 pictures of a memory) only once
cd /home/claude/p54; [ "$1" = A ] && PCT=100; export SET=$1 PCT=${PCT:-106} SPP=${SPP:-3} PRE=FAST
python3 - "$2" "$3" <<'P' > /tmp/holds_$1.txt
import json, sys
c = json.load(open('/home/claude/p54/build/cuts.json')); a, b = int(sys.argv[1]), int(sys.argv[2])
for i in range(a, b):
    if c['names'][i] in ('s7', 's8', 's9', 's10', 's13'): print(c['fb'][i] + 1, c['fb'][i] + 11)
P
while read x y; do for n in $(seq $x $y); do f=out/fr/g_$(printf %04d $n).jpg; [ -s $f ] || printf x > $f; done; done < /tmp/holds_$1.txt
python3 shots.py render $2 $3 > out/render_$1.log 2>&1; echo "$(date) $1 $2-$3 ready $(ls out/fr | wc -l)" >> out/go.log
