from bodies import *
import time
t = time.time(); B = Body(male=1, muscle=1.0); print('body', time.time() - t, B.rest.min(0), B.rest.max(0), len(B.rest), len(B.F)); print([b for b in B.n if not b.startswith(('finger', 'toe', 'meta', 'o', 'l', 'temp', 'risor', 'sp'))][:60]); print([b for b in B.n if b.startswith(('sp', 'l'))])
S, cam = start(spp=4); skin = np.tile(rgb('#d99a72'), (len(B.rest), 1)); o = B.obj('b', skin)
V = B.pose(); move(o, V); c = (0, 0, 9.3); look(cam, (6, -46, 8), c, 40); sun('key', (-.7, -.45, .75)); sun('rim', (.8, .75, .25)); sun('fill', (.3, -1, .1))
for i in range(2): t = time.time(); P = shoot(S); print('shoot', round(time.time() - t, 2)); t = time.time(); bg = grad(H, W, '#1b2a6b', '#ff7a3c'); im = ink(P, bg, 0); a = paper(im); print('ink', round(time.time() - t, 2))
cv2.imwrite('/home/claude/p44/t/t1.jpg', a, [1, 92]); print({k: (v.shape, float(v.min()), float(v.max())) for k, v in P.items()})
