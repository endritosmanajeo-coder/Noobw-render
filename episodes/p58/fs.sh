#!/bin/bash
# small face test: bash fs.sh -> out/t.jpg
cd /home/claude/p58; rm -f out/f*.png out/t.jpg; python3 face58.py 2>&1 | grep -E "Error|error|mouth|points|line [0-9]" | grep -v "EGL" | tail -${TL:-8} | cut -c1-220
python3 - <<'P'
import cv2, numpy as np, glob
O = [cv2.imread(f) for f in sorted(glob.glob('/home/claude/p58/out/f*.png'))]
if O: cv2.imwrite('/home/claude/p58/out/t.jpg', np.hstack(O))
P
