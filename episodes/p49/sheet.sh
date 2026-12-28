#!/bin/bash
# sheet.sh "shots" "moments" : small pictures of the shots, side by side -> out/sheet.jpg
cd /home/claude/p49; rm -f out/st/*.jpg; PCT=${PCT:-35} SPP=2 PRE=FAST FR="$2" timeout 560 python3 shots.py stills "$1" > out/st.log 2>&1; grep "Error\|error\|line [0-9]*, in s\|away" out/st.log | head -8 | cut -c1-200
python3 - <<'P'
import cv2, glob, numpy as np, re
F = sorted(glob.glob('/home/claude/p49/out/st/*.jpg'), key=lambda f: int(re.findall(r'_(\d+)', f)[-1])); I = [cv2.resize(cv2.imread(f), (252, 448), interpolation=cv2.INTER_AREA) for f in F]
[cv2.putText(i, f.split('/')[-1][:-4], (6, 440), 0, .45, (255, 255, 255), 1) for i, f in zip(I, F)]; n = 7; I += [np.zeros_like(I[0])] * (-len(I) % n); cv2.imwrite('/home/claude/p49/out/sheet.jpg', np.vstack([np.hstack(I[i:i + n]) for i in range(0, len(I), n)]), [1, 86]); print(len(F), 'pictures')
P
