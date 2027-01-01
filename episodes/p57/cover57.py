# cover57.py : colour, his eyelids at the edge, big words -> "Cover Dont blink.jpg"
import sys, json, cv2, numpy as np, skia; sys.path[:0] = ['/home/claude/p57', '/home/claude/bl']; import fin57 as F
im = cv2.cvtColor(cv2.imread('/home/claude/p57/out/cov/final.jpg'), cv2.COLOR_BGR2RGB); u = cv2.resize(im, (1080, 1920), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; F.GR['s4'].update(e=1.62, s=.92, c=1.14, v=.34, g=.18); u = F.grade(u, 's4'); u = np.clip(u, 0, 1)
a = (u * 255).astype(np.uint8); a = np.dstack([a, np.full(a.shape[:2], 255, np.uint8)]).copy(); c = skia.Canvas(a); y0 = int(sys.argv[1]) if len(sys.argv) > 1 else 1440; F.word(c, "DON'T", 540, y0, 210, F.WH); F.word(c, 'BLINK', 540, y0 + 215, 300, F.YE)
cv2.imwrite('/home/claude/Cover Dont blink.jpg', a[:, :, 2::-1], [1, 94]); print('ok')
