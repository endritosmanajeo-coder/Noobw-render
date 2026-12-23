# sheet.py OUT.jpg COLS W f1 f2 ... : finished pictures side by side
import sys, cv2, numpy as np
o, cols, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); T = []
for f in map(int, sys.argv[4:]):
    im = cv2.imread(f'/home/claude/p36/out/fr/g_{f:04d}.jpg')
    if im is None: continue
    im = cv2.resize(im, (w, w * 16 // 9), interpolation=cv2.INTER_AREA); cv2.putText(im, str(f), (4, 16), 0, .5, (0, 255, 255), 1, cv2.LINE_AA); T.append(im)
while len(T) % cols: T.append(np.zeros_like(T[0]))
cv2.imwrite(o, np.vstack([np.hstack(T[i:i + cols]) for i in range(0, len(T), cols)]), [1, 88])
