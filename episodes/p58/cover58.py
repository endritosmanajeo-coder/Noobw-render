# cover58.py : colour, a little glow, big words -> "Cover Scary stories.jpg"
import sys, cv2, numpy as np, skia; sys.path[:0] = ['/home/claude/p58', '/home/claude/bl']; import fin58 as F
im = cv2.cvtColor(cv2.imread('/home/claude/p58/out/cov.png'), cv2.COLOR_BGR2RGB); u = cv2.resize(im, (1080, 1920), interpolation=cv2.INTER_LANCZOS4); u = cv2.addWeighted(u, 1.35, cv2.GaussianBlur(u, (0, 0), 1.4), -.35, 0).astype(np.float32) / 255
F.GR['s0'].update(e=1.22, s=1.0, c=1.20, v=.62, g=.18); u = np.clip(F.grade(u, 's0'), 0, 1); a = (u * 255).astype(np.uint8); a = np.dstack([a, np.full(a.shape[:2], 255, np.uint8)]).copy(); c = skia.Canvas(a); y0 = int(sys.argv[1]) if len(sys.argv) > 1 else 260
F.word(c, "WHO'S IN", 540, y0, 190, F.WH); F.word(c, 'THERE?!', 540, y0 + 205, 250, F.YE); cv2.imwrite('/home/claude/Cover Scary stories.jpg', a[:, :, 2::-1], [1, 94]); print('ok')
