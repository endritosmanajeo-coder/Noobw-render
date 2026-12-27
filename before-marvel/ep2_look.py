import cv2, sys, numpy as np, os
d, out = sys.argv[1], sys.argv[2]; a, b, c = int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]); w = int(sys.argv[6]) if len(sys.argv) > 6 else 170
ims = []
for k in range(a, b):
    p = f'{d}/p{k:02d}.jpg'
    if not os.path.exists(p): continue
    q = cv2.imread(p, cv2.IMREAD_REDUCED_COLOR_2); q = cv2.resize(q, (w, int(w * 1.4)), interpolation=cv2.INTER_AREA); cv2.putText(q, str(k), (4, 24), 0, .8, (0, 0, 255), 2, cv2.LINE_AA); ims.append(q)
while len(ims) % c: ims.append(np.zeros_like(ims[0]))
cv2.imwrite(out, np.vstack([np.hstack(ims[i:i + c]) for i in range(0, len(ims), c)]), [1, 85])
