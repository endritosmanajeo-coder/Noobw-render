import sys, film; from film import *
import f1, f2, f2x, f3, f4, f5; from f5 import *
w = Film(2)
def pic(kind):
    T2.G.t = 3.3
    f = fdir(MOON - .34); R_ = np.cross(f, (0, 1, 0)); h = w.who('hero'); q, r = put(h, '14_01', 1.5, tuple(-R_ * .34), MOON - .34 + pi - .30); eye = -f * 1.12 + np.array([0, 1.52, 0]); q = look(q, r, eye + np.array([0, .10, 0]), .97, 1.4); q = grab(q, r, 'R', r + np.array([0, .42, 0]) - f * .30 - R_ * .10, 1.); h.set(q, r); h.look(open=.86, tired=1., brow=.75, m=.9, hurt=.8, glow_=.8, iris=(40, 200, 190), ly=0)
    g = w.who('giant2'); q, r2 = rest(); yw = MOON - .34 + pi + .30; q, _ = place(q, r2, (0, 0, 0), yw); X_ = (cos(yw), 0, -sin(yw)); q = bend(q, neck=(X_, .20), head=(X_, .20)); g.set(q, f * 40 + R_ * 11.0 + np.array([0, -28.2, 0])); golden(g, 0, 1.)
    w.V.cam(eye, f * 4 + R_ * .1 + np.array([0, 1.80, 0]), 52, -.05); l = night(lw=1.5); S = dict(a=[h, g], w=w.roof(.4), l=l, ext=3., center=(0, 1.4, 0), wind=R_ * 6 + np.array([0, 1.5, 0])); S = red(S, w); lamp(S['l'], eye - R_ * .5 + np.array([0, .3, 0]), (.80, .72, .70), 2.0); lamp(S['l'], h.p[4] + R_ * .6 + f * .2 + np.array([0, .1, 0]), (.25, .9, .85), 1.0); au = aura(h, 3.1, 1.1, w.V.eye + 0, wind=(R_ * 4)); m0 = au[0][0]; S['w'] = S['w'] + [(dict(m0, v=np.ascontiguousarray((m0['v'] + f * .42 + np.array([0, -.10, 0])).astype(F))), *au[0][1:])]; S['ov'] = lambda V: (gather(V, 2.2, g.bone('chest') + np.array([0, 16, 0]), 70)); [t.step(1 / 30, S['wind'], i / 30) for i in range(60) for t in h.tails]
    return S
def draw_(S): return draw(w, S, 7, 0)
a = draw_(pic(int(sys.argv[1]))).copy(); cv2.imwrite('thumb_raw.png', a[:, :, ::-1])
a = np.ascontiguousarray(np.dstack([a[:, :, :3], np.full(a.shape[:2], 255, np.uint8)])); sf_ = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(1920, 1080, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), a); c = sf_.getCanvas(); T2.L.set()
for s_, x, y, z, col, fn in (('3 YEARS', 1300, 800, 210, (255, 255, 255), 'Anton'), ('NO SLEEP', 1300, 1020, 250, (255, 214, 70), 'Anton')):
    with T2.at(c, x, y, -.035, 1.): text(c, s_, 10, 14, z, (14, 6, 26), fn, o=30, track=4); text(c, s_, 0, 0, z, col, fn, o=22, track=4)
cv2.imwrite('Thumbnail.png', cv2.resize(a[:, :, 2::-1], (1280, 720), interpolation=cv2.INTER_AREA))
