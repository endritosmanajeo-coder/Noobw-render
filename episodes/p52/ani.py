# contact sheet of the moving test: ani.py out.jpg shot shot ... (every n-th picture)
import cv2, glob, sys, json, numpy as np
c = json.load(open('/home/claude/p52/build/cuts.json')); fb = c['fb']; st = int(__import__('os').environ.get('ST', 4)); W = int(__import__('os').environ.get('W', 128)); rows = []
for n in sys.argv[2:]:
    i = c['names'].index(n); fr = [f for f in range(fb[i], fb[i + 1]) if (f - fb[i]) % st == 0 or f == fb[i + 1] - 1]; ims = []
    for f in fr:
        p = f'/home/claude/p52/out/ani/g_{f:04d}.jpg'
        im = cv2.imread(p)
        if im is None: im = cv2.imread(f'/home/claude/p52/out/ani/g_{f + 1:04d}.jpg') if im is None else im
        if im is None: continue
        im = cv2.resize(im, (W, W * 16 // 9), interpolation=cv2.INTER_AREA); cv2.putText(im, f'{n} {(f - fb[i]) / 24:.2f}', (4, 14), 0, .42, (255, 255, 255), 1, cv2.LINE_AA); ims.append(im)
    rows += ims
N = int(__import__('os').environ.get('N', 14)); rows += [np.zeros_like(rows[0])] * (-len(rows) % N); cv2.imwrite(sys.argv[1], np.vstack([np.hstack(rows[i:i + N]) for i in range(0, len(rows), N)]), [1, 88]); print(len(rows))
