# look at the helper shapes (hair hull, skirt) and the face
from bodies import *
B = Body(**HERO); S, cam = start(spp=4, w=720, h=1280); col = np.tile(rgb('#e0a27c'), (len(B.rest), 1)); o = B.obj('b', col); V = B.pose(); move(o, V)
for g, c in (('helper-hair', '#f2e2b0'), ('helper-skirt', '#a02020')):
    f = B.M.faces(g); u, F = HU.compact(B.V0, f); mesh(g, B.V0[u], F, col=rgb(c))
look(cam, (4, -13, 6.6), (0, 0, 5.8), 34); sun('key', (-.75, -.45, .65)); sun('rim', (.8, .55, .2)); sun('fill', (.5, -1, -.2)); bg = grad(1280, 720, '#10245c', '#2a6fd6'); a = paper(ink(shoot(S), bg, 0))
bpy.data.objects['helper-hair'].hide_render = True; look(cam, (1.2, -7, 7.4), (0, -.5, 7.0), 40); b = paper(ink(shoot(S), bg, 0)); cv2.imwrite('t/t3.jpg', np.hstack([a, b]), [1, 92])
