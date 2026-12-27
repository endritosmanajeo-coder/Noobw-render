from bodies import *
B = Body(**HERO); S, cam = start(spp=4, w=700, h=700); o = B.obj('b', rgb('#e0a27c')); ims = []
for q, sx in (('L', 1), ('R', -1)):
    for c, th in ((0, 0), (80, 0), (85, 40), (85, 60)):
        D = {f'upperarm01.{q}': (sx * .5, -.2, -1), f'upperarm02.{q}': (sx * .5, -.2, -1), f'lowerarm01.{q}': (sx * .2, -1, .1), f'lowerarm02.{q}': (sx * .2, -1, .1), f'wrist.{q}': (sx * .2, -1, .1)}
        V = B.pose(D, curl=(c, c), thumb=(th, th)); move(o, V); p = B.J[f'finger3-1.{q}'][0]; look(cam, p + np.array((-sx * 5, -5, 3.0)), p, 50); sun('key', (-sx * .6, -.6, .8)); ims.append(paper(ink(shoot(S), grad(700, 700, '#26408a', '#26408a'), 0)))
        print(q, c, th, 'palm', B.frame(f'wrist.{q}') @ B.pal0[q])
cv2.imwrite('t/hands.jpg', np.vstack([np.hstack(ims[:4]), np.hstack(ims[4:])]), [1, 88])
