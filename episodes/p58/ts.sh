#!/bin/bash
# small test: bash ts.sh "0,2" ".2,.9"   (env CAST, LV, PCT)
cd /home/claude/p58; bash mk.sh > /dev/null || exit 1; rm -f out/st/*.jpg; PCT=${PCT:-40} SPP=${SPP:-2} PRE=FAST LV=${LV:-1} FR=$2 python3 shots.py stills $1 > out/ts.log 2>&1; grep -E "SEC|Error|error|line [0-9]+|cast|under|toys" out/ts.log | grep -v "EGL\|CUEW\|lines" | tail -${TL:-10} | cut -c1-260
python3 - <<'P'
import cv2, numpy as np, glob, os
f = sorted(glob.glob('/home/claude/p58/out/st/*.jpg'), key=lambda q: (int(''.join(c for c in os.path.basename(q).split('_')[0] if c.isdigit()) or 0), q)); w = int(os.environ.get('TW', 340)); O = []
for q in f: a = cv2.imread(q).astype(np.float32) / 255; a = cv2.resize(a, (w, int(w * 16 / 9)), interpolation=cv2.INTER_AREA); a = np.clip(a * 1.25, 0, 1) ** (1 / 1.1); O.append((a * 255).astype(np.uint8))
n = int(os.environ.get('TN', 7)); O += [np.zeros_like(O[0])] * (-len(O) % n if len(O) > n else 0)
if O: cv2.imwrite('/home/claude/p58/out/t.jpg', np.vstack([np.hstack(O[i:i + n]) for i in range(0, len(O), n)]))
P
