from thor import *
S, cam = start(spp=4, over=1.0); t = time.time(); T = Thor(); print('built', time.time() - t)
D = {**arm('R', (-.75, .15, .75), (.10, -.10, 1), (.2, -.05, 1)), **arm('L', (.8, -.25, -.75), (.55, -.70, -.35), (.5, -.8, -.3)), **leg('L', (.40, -.35, -1), (.12, .25, -1)), **leg('R', (-.45, .25, -1), (-.2, .30, -1))}
T.pose(D, .3, rot={'spine03': (0, -5, -10), 'spine02': (0, -4, -8), 'neck01': (0, 3, 8), 'head': (4, 4, 10)}, curl=(80, 88), thumb=(35, 40), wind=(.9, .5, .15))
look(cam, (2.0, -19, -3.0), (-.3, 0, 5.3), 34); sun('key', (-.55, -.85, .30)); sun('rim', (.85, .45, .15)); sun('fill', (.5, -1, -.3)); t = time.time(); P = shoot(S); print('shoot', time.time() - t)
bg = rays(grad(H, W, '#0b1240', '#2f7fe0', 1.2), .28, .22, '#3f8fee', 24, 5, amt=.55); bg = bolt(bg, (.62 * W, -20), (.31 * W, .20 * H), 3, 26); bg = cumulus(bg, .70, ('#101c4e', '#1b3585', '#2f5fc0'), 3, (120, 260), 12); bg = cumulus(bg, .83, ('#0a1236', '#14235f', '#24479c'), 8, (110, 240), 14); im = ink(P, bg, 0, dict(rim='#7fe0ff', shade='#3a3f9a', dark='#10133a')); cv2.imwrite('t/thor1.jpg', paper(im), [1, 92])
