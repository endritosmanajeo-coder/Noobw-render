import sys, glob, cv2, numpy as np
a, b, n, W = int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]); I = []
for f in sorted(glob.glob(f'/home/claude/p56/out/{sys.argv[6] if len(sys.argv) > 6 else "mini"}/g_*.jpg')):
    k = int(f[-8:-4])
    if a <= k <= b: im = cv2.resize(cv2.imread(f), (W, int(W * 16 / 9)), interpolation=cv2.INTER_AREA); cv2.putText(im, str(k), (3, 14), 0, .45, (80, 255, 255), 1); I.append(im)
I += [np.zeros_like(I[0])] * (-len(I) % n); cv2.imwrite(sys.argv[1], np.vstack([np.hstack(I[i:i + n]) for i in range(0, len(I), n)]), [1, 86])
