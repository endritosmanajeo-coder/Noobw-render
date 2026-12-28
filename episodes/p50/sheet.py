import cv2, sys, numpy as np, glob
f = sys.argv[2:]; a = [cv2.imread(x) for x in f]; h, w = 512, 288; a = [cv2.resize(x, (w, h), interpolation=cv2.INTER_AREA) for x in a]; n = int(__import__('os').environ.get('N', 6)); a += [np.zeros_like(a[0])] * (-len(a) % n); cv2.imwrite(sys.argv[1], np.vstack([np.hstack(a[i:i + n]) for i in range(0, len(a), n)]), [1, 88])
