from spider import *
S, cam = start(spp=4, over=1.0); Q = Spider(); hh, ww = H, W
D = {**arm('R', (-.55, -.80, .35), (-.10, -.75, .70), (0, -.55, .85)), **arm('L', (.70, .1, -.75), (.45, -.35, -.85), (.4, -.5, -.8)), **leg('L', (.40, -.30, -1), (.12, .22, -1)), **leg('R', (-.42, .22, -1), (-.15, .30, -1))}
Q.pose(D, .4, wind=(.9, .55, .10), gust=.75, rot={'spine03': (0, 0, -8), 'neck01': (4, 0, 8), 'head': (8, 0, 12)}, curl=(65, 12), thumb=(40, 5), spread=(0, 9))
look(cam, (-1.5, -21, -2.0), (.6, 0, 3.6), 32); sun('key', (-.70, -.62, .40)); sun('rim', (.8, .5, .3)); sun('fill', (.4, -1, -.2)); P = shoot(S); bg = rays(grad(H, W, '#2a0d3f', '#b0264e', 1.1), .5, .35, '#7a1a5e', 22, 4, amt=.7)
im = ink(P, bg, 0, dict(rim='#ff9ad0', shade='#5a2a80', dark='#1c0c33')); a = paper(im); p, e, pl = Q.noz['R']; look(cam, p + e * 5.2 + pl * 2.6 + np.array((-.8, 0, -.4)), p + e * .5, 34, roll=12); b = paper(ink(shoot(S), bg, 0, dict(rim='#ff9ad0', shade='#5a2a80', dark='#1c0c33'))); cv2.imwrite('t/spider1.jpg', np.hstack([a, b]), [1, 90])
