# chk.py out.jpg W step shot shot ... : little pictures out of the packed shots (one row per shot, a picture every `step` seconds, always the first and the last)
import sys, cv2, numpy as np, json; out, W, step = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]); rows = []
for s in sys.argv[4:]:
    c = cv2.VideoCapture(f'/home/claude/p38/out/arc/{s}.mkv'); fr = []
    while True:
        ok, f = c.read()
        if not ok: break
        fr.append(f if len(fr) == 0 else f)
    n = len(fr); k = max(2, int(round((n - 1) / 24 / step)) + 1); ix = [int(round(i * (n - 1) / (k - 1))) for i in range(k)]; r = []
    for i in ix: q = cv2.resize(fr[i], (W, W * 16 // 9), interpolation=cv2.INTER_AREA); cv2.putText(q, f'{s} {i / 24:.2f}', (6, 18), 0, .5, (0, 0, 0), 3, 16); cv2.putText(q, f'{s} {i / 24:.2f}', (6, 18), 0, .5, (255, 255, 255), 1, 16); r.append(q)
    print(s, n, 'pictures'); rows += r; fr = None
C = max(1, min(len(rows), 2000 // W)); rows += [np.zeros_like(rows[0])] * (-len(rows) % C); cv2.imwrite(out, np.vstack([np.hstack(rows[i:i + C]) for i in range(0, len(rows), C)]), [cv2.IMWRITE_JPEG_QUALITY, 86])
