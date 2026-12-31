#!/bin/bash
# camera data of some shots again, the rest stays:  bash ev.sh 5,6
cd /home/claude/p55; nice -n 5 python3 shots.py events $1 > out/events.log 2>&1; python3 - <<'P'
import json
B = '/home/claude/p55/build/'; a = json.load(open(B + 'ev_all.json')); b = json.load(open(B + 'ev_A.json')); a.update(b); json.dump(a, open(B + 'ev_A.json', 'w')); json.dump(a, open(B + 'ev_all.json', 'w')); print('camera data', len(a), 'new', len(b))
P
