import sys, glob, os, cv2, numpy as np
MK = os.path.getmtime('/home/claude/p56/out/mark') if os.path.exists('/home/claude/p56/out/mark') else 0
# python3 sheet.py out.jpg width s0 s1 ...
W = int(sys.argv[2]); I = []
for s in sys.argv[3:]:
    for f in sorted(f for f in glob.glob(f'/home/claude/p56/out/st/{s}_*.jpg') if os.path.getmtime(f) > MK): im = cv2.imread(f); im = cv2.resize(im, (W, int(W * 16 / 9)), interpolation=cv2.INTER_AREA); cv2.putText(im, f.split('/')[-1][:-4], (6, 18), 0, .5, (80, 255, 255), 1); I.append(im)
n = 6; I += [np.zeros_like(I[0])] * (-len(I) % n if len(I) > n else 0); cv2.imwrite(sys.argv[1], np.vstack([np.hstack(I[i:i + n]) for i in range(0, len(I), n)]), [1, 88])
