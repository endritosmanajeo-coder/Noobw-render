"""python3 finsheet.py out.jpg first last step columns width"""
import sys, cv2, numpy as np
o, a, b, st, n, w = sys.argv[1], *map(int, sys.argv[2:7]); I = []
for k in range(a, b + 1, st): im = cv2.resize(cv2.imread(f'/home/claude/p57/out/fin/f_{k:04d}.jpg'), (w, int(w * 16 / 9)), interpolation=cv2.INTER_AREA); cv2.putText(im, str(k), (3, 14), 0, .45, (80, 255, 255), 1); I.append(im)
I += [np.zeros_like(I[0])] * (-len(I) % n); cv2.imwrite(o, np.vstack([np.hstack(I[i:i + n]) for i in range(0, len(I), n)]), [1, 86])
