from doom import *
S, cam = start(spp=4, over=1.0); Dm = Doom(); PD = dict(rim='#b7ff3c', shade='#4a2f7e', dark='#120a26', light='#f4ffd6')
D = {**arm('R', (-.55, -.45, -.9), (.15, -1, .25), (.2, -1, .5)), **arm('L', (.55, -.45, -.9), (-.15, -1, .15), (-.2, -1, .4))}
Dm.pose(D, .3, rot={'spine03': (10, 0, 0), 'neck01': (6, 0, 0), 'head': (10, 0, -8)}, curl=(45, 45), thumb=(10, 10), spread=(8, 8)); hd = Dm.B.J['head'][0]; print(hd)
bg = grad(H, W, '#160a2c', '#4b2a6e'); look(cam, hd + np.array((.6, -9.5, -.9)), hd + np.array((0, 0, .35)), 32, roll=-5); sun('key', (.25, -.75, -.65)); sun('rim', (-.85, .35, .35)); sun('fill', (.1, -1, .4)); a = paper(ink(shoot(S), bg, 0, PD)); look(cam, hd + np.array((.4, -24, -2)), hd + np.array((0, 0, -2.5)), 30); b = paper(ink(shoot(S), bg, 0, PD))
for o in (Dm.o, Dm.gog, Dm.teeth, Dm.hair, Dm.col): o.hide_render = True
J = Folk('jan', 0, '#2f7fc4', '#f0c040', '#e9c35a'); Wd = Folk('wanda', 1, '#e8e6f2', '#c03a7a', '#3a2030'); J.pose({**arm('R', (-.6, -.5, .5), (-.1, -.5, 1)), **arm('L', (.6, -.5, .5), (.1, -.5, 1))}, 0, at=(-3.4, 0, 0), curl=(5, 5), rot={'head': (-16, 0, 0)}); Wd.pose({**arm('R', (-.4, -.6, -.4), (.3, -.7, .7)), **arm('L', (.5, -.6, -.4), (-.3, -.7, .7))}, 0, at=(3.4, 0, 0), curl=(20, 20), rot={'head': (-16, 0, 0)})
sun('key', (-.6, -.7, .6)); look(cam, (0, -30, 9), (0, 0, 9), 30); c = paper(ink(shoot(S), bg, 0, PD)); cv2.imwrite('/home/claude/p44/t/doom1.jpg', np.hstack([cv2.resize(q, (720, 1280), interpolation=cv2.INTER_AREA) for q in (a, b, c)]), [1, 90])
