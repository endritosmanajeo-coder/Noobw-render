from bodies import *
import sys
B = Body(**HERO); S, cam = start(spp=4); col = np.tile(rgb('#e0a27c'), (len(B.rest), 1)); o = B.obj('b', col)
D = {'upperarm01.R': (-.9, .25, .55), 'upperarm02.R': (-.9, .25, .55), 'lowerarm01.R': (.15, .1, 1), 'lowerarm02.R': (.15, .1, 1), 'wrist.R': (.3, 0, 1), 'upperarm01.L': (.75, -.55, -.35), 'upperarm02.L': (.75, -.55, -.35), 'lowerarm01.L': (.2, -.95, .15), 'lowerarm02.L': (.2, -.95, .15), 'upperleg01.L': (.35, -.35, -1), 'upperleg02.L': (.35, -.35, -1), 'lowerleg01.L': (.1, .2, -1), 'lowerleg02.L': (.1, .2, -1), 'upperleg01.R': (-.45, .3, -1), 'upperleg02.R': (-.45, .3, -1), 'lowerleg01.R': (-.2, .35, -1), 'lowerleg02.R': (-.2, .35, -1)}
V = B.pose(D, rot={'spine03': (0, -6, -18), 'spine02': (0, -5, -14), 'neck01': (0, 5, 12), 'head': (-4, 6, 14)}, curl=(75, 85), thumb=(35, 35)); move(o, V)
look(cam, (2.5, -21, -2), (-.6, 0, 3.2), 34); sun('key', (-.75, -.35, .65)); sun('rim', (.8, .55, .2)); sun('fill', (.5, -1, -.2))
import time; t = time.time(); P = shoot(S); print('shoot', time.time() - t); bg = rays(grad(H, W, '#10245c', '#2a6fd6'), .5, .42, '#4f9bff', 22, 3)
cv2.imwrite('t/t2.jpg', paper(ink(P, bg, 0)), [1, 92])
