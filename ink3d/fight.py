# fight.py - first fight on the roof: our hero against the creatures of the night.  python3 fight.py look | render k of n | join
import sys, time, subprocess; from fx import *
FPS = 24; ROOF = {0: (120, 110, 160), 4: (98, 88, 140), 5: (104, 98, 148), 6: (112, 74, 72), 7: (92, 88, 120), 12: (255, 206, 122), 13: (58, 66, 128)}
def roof():
    m = Mesh().box((0, -24.5, 0), (9, 24.5, 9), 20, top=21); [m.box(c, h, 23, p=3) for c, h in (((0, .3, -8.8), (9, .45, .2)), ((0, .3, 8.8), (9, .45, .2)), ((-8.8, .3, 0), (.2, .45, 9)), ((8.8, .3, 0), (.2, .45, 9)))]; tank(m, -5.2, 0, -5.6, 1.7); m.box((6.2, 1.3, -5.8), (1.5, 1.3, 1.9), 20, top=21, p=5); [m.box((x, .55, z), (.8, .5, .55), 23, p=7 + i) for i, (x, z) in enumerate(((-6.6, 3.6), (6.4, 3.0)))]; m.pipe((-7.6, .12, 5.2), (7.8, .12, 5.2), .09, 7, 8, 12); m.pipe((6.2, 2.6, -5.8), (6.2, 6.4, -5.8), .05, 7, 6, 13); [m.box((6.2, 4.4 + i * .5, -5.8), (.8 - i * .2, .03, .03), 7, p=14) for i in range(4)]; return m.done()
class W:                                                                                    # everything that stays the same in the film
    def __init__(s, ss=2): s.V = View(ss=ss); s.sky = pano_night(moon=(-2.72, .36), mr=400); s.V.space = space_tex(); s.world = [(roof(), ROOF, .3, 1)] + [(g, c, sc, 0) for g, c, sc, n, wm in boxes_city()]; s.h = Actor(COOL, hood=False); s.e = [Shade(h=.0165, seed=i) for i in range(6)]; s.g = Shade(size=38)
MOON = -2.72; MD = np.array([sin(MOON), 0, cos(MOON)])
fdir = lambda a: np.array([sin(a), 0, cos(a)])
ip = lambda t, X, Y: float(np.interp(t, X, Y))
def put(a, clip, tc, pos, face_, key=None, mir=0, bone=None, y=0., spin=None, **bends):          # movement `clip` at time tc; at time key his hips are over pos and he looks (or hits with bone) towards face_
    K = Clip(clip); key = tc if key is None else key; yw = face_ - (reach(K, key, bone, mir)[0] if bone else (K.yaw(key) if not mir else -K.yaw(key))); q, r = K.at(tc, mir); k = K.at(key, mir)[1]; q, r = place(q, r, (0, 0, 0), yw, (k[0], 0, k[2]), a.size); r = r + np.array([pos[0], pos[1] + y, pos[2]])
    if spin is not None: e = ax(spin[0], spin[1]); q = qmul(np.tile(e, (19, 1)), q)
    if bends: q = bend(q, **bends)
    a.set(q, r); return q, r
def pool(p, r, seed=0): a = np.linspace(0, 2 * pi, 25)[:-1]; R = r * (1 + .13 * np.sin(a * 3 + seed) + .08 * np.sin(a * 5 + seed * 2)); v = np.concatenate([[[0, 0, 0]], np.stack([np.cos(a) * R, a * 0, np.sin(a) * R], 1)]) + np.array([p[0], .012, p[2]]); return Mesh().add(v, np.tile([0, 1., 0], (25, 1)), [(0, (i + 1) % 24 + 1, i + 1) for i in range(24)], 13).done(), {13: (330, 300, 420), 11: (150, 120, 255)}, 1., 0
def tr(a, clip_fn, t, bone, n=9, dt=1 / 90, off=(0, -.05, .1), inner=.45):                       # path of a foot or a hand just before now
    o = []; q0, r0 = a.q, a.root
    for i in range(n, -1, -1): clip_fn(t - i * dt); p = a.bone(bone, off); b = a.bone(PAR[bone], (0, 0, 0)); o.append((p, p * (1 - inner) + b * inner))
    a.set(q0, r0); return o
GL = dict(iris=(40, 190, 180), glow_=1., hair=(38, 34, 56))
# ---------- the shots. every one: t -> picture
def s1(w, t, d):
    h = w.h; q, r = put(h, '135_01', .3 + t * .32, (0, 0, 0), MOON + .12, key=.6); q = look(q, r, np.array([-1.5, 1.2, -2.6]) + np.array([3.4 * ease(seg(t, .9, 2.0)), 0, 0]), .8, .8); h.set(q, r); h.face = face(brow=.5, hair=(38, 34, 56)); E_ = []; pools = []
    for i, (x, z) in enumerate(((-2.3, -1.6), (-.9, -3.4), (1.3, -3.2), (2.7, -1.2), (-3.3, .5), (3.5, .7))): t0 = .45 + i * .16; k = back(seg(t, t0, t0 + .5), 1.3); e = w.e[i]; put(e, '14_01', 3.6 + i * 1.7 + t * .7, (x, 0, z), atan2(-x, -z), y=-2.25 * (1 - k)); E_.append(e); g = seg(t, t0 - .35, t0); g > 0 and pools.append(pool((x, 0, z), .75 * outc(g) * (1 - .0), i))
    k = ease(t / d); eye = np.array([lerp(1.9, .9, k), lerp(.35, 1.5, k), lerp(4.6, 3.4, k)]); w.V.cam(eye, (lerp(-.2, -.35, k), lerp(1.7, 1.35, k), -1.5), lerp(52, 46, k), .03 * (1 - k)); return dict(a=[h] + [e for e in E_ if e.p[:, 1].max() > -.1], extra=pools, l=night(lw=1.2), wind=(-3.6, .8, -.6), ov=lambda V: [ink_splash(V, (e.root[0], .1, e.root[2]), t - .45 - i * .16, .7, i, 14) for i, e in enumerate(w.e)])
def s2(w, t, d):
    h = w.h; q, r = put(h, '14_01', 1. + t * .4, (0, 0, 0), MOON + .10); f = fdir(MOON + .32); eye = np.array([0, 1.70, 0]) + f * lerp(1.25, .98, ease(t / d)) + shake(t, .42, .02); q = look(q, r, eye, 1., 1.4); h.set(q, r); op = seg(t, .34, .44); h.face = face(brow=lerp(.3, 1., op), open=1.12 * op, m=-.4, **{**GL, 'glow_': op}); E_ = []
    for i, (x, z) in enumerate(((1.7, 2.2), (-.6, 3.0), (3.0, 1.4))): put(w.e[i], '14_01', 6 + i * 3 + t, (x, 0, z), atan2(-x, -z)); E_.append(w.e[i])
    hp = h.bone('head', (0, .125, .0)); w.V.cam(eye, hp + np.array([0, .0, 0]), 32, -.06); u = t - .42
    def ov(V): c = V.c; u > 0 and [(lambda p: (T2.glow(c, p[0], p[1], 150, (110, 255, 236), .75 * max(0, 1 - u * 1.2)), c.drawPath(star_shape(p[0], p[1], 260 * max(0, 1 - u * 2.4), 0, 4, .06), T2.fil((255, 255, 255), .95, False, mode=PLUS)) if u < .4 else None))(V.pt(h.bone('head', (s_ * .054, .131, .13)))) for s_ in (-1, 1)]; flash(V, .8 * max(0, 1 - abs(u) * 11))
    return dict(a=[h] + E_, l=night(lw=1.25, sun=nrm((-.5, .55, -.55)), rimd=nrm((.6, .4, .75))), wind=(3.6, .6, 1.2), ov=ov)
def s3(w, t, d):                                                                              # he runs in - the kick
    h, e = w.h, w.e[0]; T0 = .92; K_ = [0, .55, T0, T0 + .15, T0 + .75, d], [.05, .62, .965, .985, 1.2, 1.95]; fn = lambda x: put(h, '135_07', ip(x, *K_), (0, 0, 0), pi / 2, key=.97, bone='footR'); q, r = fn(t); q = look(q, r, (3, 1.4, 0), .7, 1.); h.set(q, r); h.face = face(brow=1., mo=.55 * (t > T0 - .25), teeth=1, **GL); u = max(0, ip(t, [T0, T0 + .15, T0 + .75, d], [0, .02, .30, 1.35]))
    if t < T0: x = lerp(5.4, 1.12, seg(t, 0, T0) ** .85); put(e, '09_01', (t * 1.25) % 1.1, (x, 0, 0), -pi / 2, armR=((0, 0, 1), 1.0 * seg(t, .3, T0)), armL=((0, 0, 1), .5 * seg(t, .3, T0)))
    else: x = 1.12 + 7.6 * (1 - math.exp(-1.25 * u)); y = .25 + 2.6 * u - 2.6 * u * u; put(e, '90_12', 4.05 + .2 * min(u, 1), (x, 0, .25 * u), -pi / 2, y=y - .55, spin=((0, 0, 1), -5.2 * u))
    E_ = [e]
    for i, (x, z) in enumerate(((-2.6, -2.6), (3.2, -3.4), (.4, -4.2))): put(w.e[i + 1], '14_01', 8 + i * 4 + t, (x, 0, z), atan2(-x, -z)); E_.append(w.e[i + 1])
    k = ease(seg(t, T0 + .15, d)); eye = np.array([lerp(.15, 1.6, k), lerp(.5, .95, k), lerp(3.5, 4.7, k)]) + shake(t, T0, .10); w.V.cam(eye, (lerp(.62, 2.5, k), lerp(1.12, 1.35, k), 0), lerp(44, 50, k), .05 * (1 - k)); foot = h.bone('footR', (0, -.03, .10))
    def ov(V): .55 < t < T0 + .55 and trail(V, tr(h, fn, t, 'footR', 10, 1 / 60)); hit(V, foot, t - T0, 1.15); ink_splash(V, (1.1, 1.45, 0), t - T0, 1., 4, 34, (4, 1, 0)); T0 < t < T0 + .5 and lines(V.c, *V.pt(foot)[:2], .5 * (1 - seg(t, T0 + .1, T0 + .5)), 50, seed=int(t * 12)); dustring(V, (0, 0, 0), t - .5, .6)
    return dict(a=[h] + E_, l=night(lw=1.25), wind=(-4.2, .8, .5), ov=ov, imp={int(T0 * FPS + .5): 0, int(T0 * FPS + .5) + 2: 1} , at=foot)
def s4(w, t, d):                                                                              # the world stands still, we fly around him
    h = w.h; K_ = [0, .42, 1.75, d], [.02, .555, .66, 1.45]; fn = lambda x: put(h, '88_06', ip(x, *K_), (0, 0, 0), pi, key=.6); q, r = fn(t); h.set(q, r); h.face = face(brow=1., mo=.75, teeth=1, **GL); u = ip(t, [0, .42, 1.75, d], [-.42, 0, .16, 1.0]); E_ = []; c0 = h.root * np.array([1, 0, 1]); K = Clip('88_06'); hits = []
    for i, (b, tk) in enumerate((('footR', .6), ('footL', .6))):
        a_, rc, hg = reach(K, tk, b); a_ += pi - K.yaw(.6); p = fdir(a_) * (rc + .42); e = w.e[i]; hits.append(fdir(a_) * (rc + .1) + np.array([0, hg, 0]))
        if u < 0: q_ = p + fdir(a_) * (-u) * 6; put(e, '14_01', 9 + i * 5 + t * 2, q_, a_ + pi)
        else: put(e, '90_16', 3.05 + .5 * u, p + fdir(a_) * (3.6 * u), a_ + pi, y=.25 + 1.6 * u - 2.2 * u * u, spin=(np.cross((0, 1, 0), fdir(a_)), 1.5 * u + .15))
        E_.append(e)
    for i, (x, z) in enumerate(((-3.4, 2.9), (3.9, -2.8))): put(w.e[i + 2], '14_01', 12 + i * 5 + t, (x, 0, z), atan2(-x, -z)); E_.append(w.e[i + 2])
    g = lerp(-.5, 4.1, ease(seg(t, .1, 1.95))); R = lerp(3.9, 3.3, ease(seg(t, 0, .6))); eye = np.array([sin(g) * R, lerp(.55, 1.5, ease(seg(t, .3, 1.8))), cos(g) * R]) + shake(t, .42, .08); w.V.cam(eye, (0, lerp(1.05, 1.25, seg(t, 0, .5)), 0), 47, .10 * sin(t * 1.6))
    def ov(V): [trail(V, tr(h, fn, t, b, 12, .05 if t > .42 else 1 / 60), ((120, 255, 240), (255, 200, 110))[i]) for i, b in enumerate(('footR', 'footL')) if .3 < t < 1.95]; [(hit(V, p, (t - .42) * (.5 if t > .5 else 1), .62, 5 + i), ink_splash(V, p, max(0, u) * 1.1 if u > 0 else -1, 1., 8 + i, 26, p * np.array([2, 0, 2]), 1.1)) for i, p in enumerate(hits)]
    return dict(a=[h] + E_, l=night(lw=1.25), wind=(1.5 * sin(t), 1.2, -2.), ov=ov, imp={int(.42 * FPS + .5): 0}, slow=.25 if .5 < t < 1.75 else 1)
QU = [('13_17', 10.9, 'handR', 0, 1.05), ('135_11', 2.95, 'footR', 0, .92), ('143_23', 3.42, 'handL', 0, 1.02)]
def s5(w, t, d):                                                                              # one, two, three
    i = min(2, int(t / (d / 3))); u = t - i * d / 3; T0 = .20; cl_, key, bn, mi, dist = QU[i]; h, e = w.h, w.e[i]; dr = (pi / 2, -pi / 2 + .5, .25)[i]; K = Clip(cl_); a_, rc, hg = reach(K, key, bn, mi); fn = lambda x: put(h, cl_, key + ip(x, [0, T0, T0 + .12, d / 3], [-.24, 0, .01, .16]), (0, 0, 0), dr, key=key, mir=mi, bone=bn); q, r = fn(u); f = fdir(dr); P0 = f * (rc + .22); q = look(q, r, P0 + np.array([0, 1.5, 0]), .8, 1.1); h.set(q, r); h.face = face(brow=1., mo=.6, teeth=1, **GL); v = max(0, u - T0)
    put(e, '14_01', 10 + i * 6 + u, P0 + f * (.6 * max(0, T0 - u) + 5.5 * max(0, v - .1)), dr + pi, y=.0 + 1.5 * max(0, v - .1), spin=(np.cross((0, 1, 0), f), .35 * seg(v, 0, .06) + 3 * max(0, v - .1))); pt = h.bone(bn, (0, -.02, .06) if 'foot' in bn else (.07 if bn[-1] == 'L' else -.07, -.08, 0)); s_ = np.cross((0, 1, 0), f) * (1, -1, 1)[i]
    eye = P0 * .4 + s_ * (1.9, 2.2, 1.5)[i] + f * (.9, .6, 1.3)[i] + np.array([0, (.8, .75, 1.75)[i], 0]) + shake(u, T0, .10) - s_ * .25 * u; w.V.cam(eye, P0 * .55 + np.array([0, (1.35, 1.15, 1.4)[i], 0]), (50, 52, 50)[i], (.10, -.12, .08)[i])
    def ov(V): u < T0 + .1 and trail(V, tr(h, fn, u, bn, 8, 1 / 60, (0, -.02, 0)), w=.1); hit(V, pt, u - T0, 1.2, 11 + i, ((120, 255, 240), (255, 190, 90), (255, 110, 150))[i]); ink_splash(V, pt, u - T0, 1., 12 + i, 34, f * 5); u > T0 and lines(V.c, *V.pt(pt)[:2], .75 * (1 - seg(u, T0 + .15, d / 3)), 64, seed=int(t * 24) // 2)
    return dict(a=[h, e], l=night(lw=1.3), wind=-f * 5 + np.array([0, 1, 0]), ov=ov, imp={int((i * d / 3 + T0) * FPS + .5): i % 2}, cut=i)
GP = fdir(MOON) * 34
def giant(w, t, rise, punch=0., tc=1.): g = w.g; put(g, '143_23', lerp(1.9, 2.62, punch) if punch else 1.85 + .1 * sin(t * 1.4), (GP[0], -47.5, GP[2]), MOON + pi, key=2.62, bone='handR', y=-34 * (1 - rise)); return g
def s6(w, t, d):                                                                              # something very big gets up
    h = w.h; r_ = outc(seg(t, .1, 1.25)); p_ = inc(seg(t, 1.5, 1.98)); g = giant(w, t, r_, p_); fist = g.bone('handR', (-.08, -.08, 0)); T0 = 1.94; hp = np.array([0, 0, 1.0]); j = seg(t, 1.62, 2.7)
    if t < 1.62: q, r = put(h, '14_01', 2 + t * .5, hp, MOON); q = look(q, r, GP + np.array([0, 9, 0]), .8, 1.); h.set(q, r)
    else: q, r = put(h, '87_04', ip(t, [1.62, 1.95, 2.6], [.72, 1.02, 1.42]), hp - fdir(MOON) * 3.0 * j, MOON, key=1.0, y=.5 * sin(pi * min(1, j * 1.3))); h.set(q, r)
    h.face = face(brow=1., **GL); k = ease(seg(t, 0, 1.4)); sh = shake(t, .15, .05, 1.2, 23) + shake(t, T0, .30, .7); eye = hp - fdir(MOON) * lerp(2.9, 4.2, k) + np.array([1.2, lerp(1.2, .45, k), 0]) + sh; w.V.cam(eye, hp + fdir(MOON) * 7 + np.array([0, lerp(1.6, 5.2, k), 0]) + sh * .5, lerp(50, 62, k), .04 * sin(t * 2)); I = np.array([fdir(MOON)[0] * 2.4, 0, fdir(MOON)[2] * 2.4])
    def ov(V): e = seg(t, 1.0, 1.25); 0 < e and t < 1.6 and [T2.glow(V.c, *V.pt(g.bone('head', (s_ * .052, .131, .11)))[:2], 170, (190, 170, 255), .8 * e) for s_ in (-1, 1)]; shards(V, I, t - T0, 1.5, 34, v=6.5); dustring(V, I, t - T0, 2.6); hit(V, I + np.array([0, .4, 0]), t - T0, 3.6, 21, (190, 160, 255)); T0 < t and lines(V.c, *V.pt(I)[:2], .6 * (1 - seg(t, T0, T0 + .5)), 60, seed=int(t * 12))
    return dict(a=[h, g], l=night(lw=1.25), wind=(0, .6, 5.), ov=ov, imp={int(T0 * FPS + .5): 1}, ext=5., center=(0, 1, 0))
def s7(w, t, d):                                                                              # up the arm
    h = w.h; g = giant(w, t, 1, 1.); A_, B_ = g.bone('handR'), g.bone('armR'); k = lerp(.02, .86, (t / d) ** .9); dr = nrm(B_ - A_); pos = A_ + (B_ - A_) * k; pos = pos + np.array([0, 38 * ip(k, [0, .35, .55, 1], [.034, .036, .060, .068]), 0]); f = atan2(dr[0], dr[2]); q, r = put(h, '09_01', (t * 1.15) % 1.15, pos, f); h.set(q, r); h.face = face(brow=1., mo=.7, teeth=1, **GL); sd = nrm(np.cross(dr, (0, 1, 0))); hp = h.p[0]
    eye = hp - fdir(f) * lerp(3.1, 3.9, t / d) - sd * lerp(2.6, 1.2, ease(t / d)) + np.array([0, lerp(.5, 1.5, t / d), 0]) + shake(t % .32, 0, .03, .2); w.V.cam(eye, hp + dr * 3.2 + np.array([0, .55, 0]), 60, lerp(-.12, .08, t / d))
    def ov(V): sweep(V.c, .2, .28, 40, int(t * 24) // 2); [dustring(V, h.bone('footL' if i % 2 else 'footR', (0, -.06, 0)), (t - i * .28), .5, i, (150, 130, 255)) for i in range(6)]
    return dict(a=[h, g], l=night(lw=1.25, fogd=.006), wind=-dr * 7 + np.array([0, 1, 0]), ov=ov, center=hp, ext=6.)
def s8(w, t, d):                                                                              # in front of the moon
    h = w.h; g = w.g; put(g, '135_01', .6 + .1 * t, (GP[0], -45.5, GP[2]), MOON + pi, key=.6); T0 = 1.42; H_ = g.bone('head', (0, .13, .16)); f = MOON; K = Clip('90_06'); key = 3.6; a_, rc, hg = reach(K, key, 'footL'); fn = lambda x: put(h, '90_06', ip(x, [0, .5, T0, T0 + .12, d], [2.95, 3.25, 3.6, 3.61, 3.66]), H_ - fdir(f) * (rc + .1 + 9.5 * (1 - ip(x, [0, .5, T0], [0, .45, 1]))) + np.array([0, -hg + .1 + 1.4 * sin(pi * ip(x, [0, T0], [.25, 1])), 0]), f, key=key, bone='footL'); q, r = fn(t); h.set(q, r); h.face = face(brow=1., mo=.9, teeth=1, **GL); hp = h.p[0]; sd = np.cross((0, 1, 0), fdir(f)); k = ease(t / T0)
    eye = hp - fdir(f) * lerp(5.2, 3.6, k) + sd * lerp(-2.2, 2.6, k) + np.array([0, lerp(-1.6, .3, k), 0]) + shake(t, T0, .35, .5); w.V.cam(eye, lerp(hp + fdir(f) * 3 + np.array([0, .9, 0]), H_, lerp(.15, .5, k)), lerp(58, 54, k), .10 * (1 - k)); ft = h.bone('footL', (0, -.05, .1))
    def ov(V): trail(V, tr(h, fn, t, 'footL', 12, 1 / 26), a=.85); hit(V, ft, t - T0, 4.5, 31); t > T0 and (lines(V.c, *V.pt(ft)[:2], .9, 80, seed=int(t * 24)), flash(V, inc(seg(t, T0 + .12, d)))); t < T0 and sweep(V.c, -.5, .16, 26, int(t * 24) // 2)
    return dict(a=[h, g], l=night(lw=1.25, fogd=.006), wind=-fdir(f) * 5 + np.array([0, 1.5, 0]), ov=ov, imp={int(T0 * FPS + .5): 0, int(T0 * FPS + .5) + 2: 1}, center=hp, ext=8.)
def s9(w, t, d):                                                                              # he lands, stars rain upwards
    h = w.h; T0 = .42
    if t < T0: q, r = put(h, '85_02', ip(t, [0, T0], [4.62, 5.12]), (0, 0, 1.2), .25, key=5.25, y=4.4 * (1 - seg(t, 0, T0)) ** 1.6)
    else: a_ = mixp(put(h, '85_02', ip(t, [T0, 1.5], [5.12, 5.32]), (0, 0, 1.2), .25, key=5.25), put(h, '135_01', .5 + t * .1, (0, 0, 1.2), .25), ease(seg(t, 1.35, 2.3))); q, r = a_
    q = look(q, r, (.4, .9, 4.2), .9 * seg(t, 1.0, 1.7), 1.2); h.set(q, r); h.face = face(brow=lerp(1., .5, seg(t, 1.6, 2.4)), m=.5 * seg(t, 1.9, 2.4), **{**GL, 'glow_': 1 - .0 * t}); k = ease(t / d); eye = np.array([lerp(1.5, .5, k), lerp(.30, .75, k), lerp(4.7, 4.0, k)]) + shake(t, T0, .12); w.V.cam(eye, (0, lerp(1.25, 1.35, k), -1.), lerp(56, 46, k), .02)
    def ov(V): dustring(V, (0, 0, 1.2), t - T0, 1.1); shards(V, (0, 0, 1.2), t - T0, .5, 14); [stars_up(V, (x, y, z), t + .5 - i * .06, 46, (5, 2.2, 2), 40 + i, 4.2, 1.5, 1.5) for i, (x, y, z) in enumerate(((-2.5, .3, -3), (2.6, .2, -3.4), (0, .1, -5), (-4, 3, -7), (4, 3.4, -7)))]; flash(V, 1 - seg(t, 0, .22))
    return dict(a=[h], l=night(lw=1.25), wind=(-3.2, .9, .4) if t > T0 else (0, 9, 0), ov=ov)
SHOTS = [(s1, 2.75), (s2, 1.15), (s3, 2.25), (s4, 2.6), (s5, 1.8), (s6, 2.75), (s7, 1.7), (s8, 1.75), (s9, 3.2)]
def frame(w, f, t, d, n, last):
    T2.G.t = n / FPS; S = f(w, t, d); dt = 1 / FPS / 2 * S.get('slow', 1); 
    for a in S['a']:
        for q in a.tails: 
            for i in range(2): q.step(dt, S['wind'], n / FPS + i * dt)
    return S
def paint(w, f, S, t, n, k):
    lib.camera(ap(np.ascontiguousarray(w.V.R)), ap(w.V.eye), C.c_float(w.V.f)); V = w.V; V.draw(S['l'], w.world + S.get('extra', []), S['a'], w.sky, center=S.get('center', (0, 1, 0)), ext=S.get('ext', 4.5)); m = S.get('imp', {}).get(k); m is not None and impact(V.a, m); V.c.resetMatrix(); S['ov'](V) if m is None else (S.get('at') is not None and lines(V.c, *V.pt(S['at'])[:2], .9, 70, (16, 8, 28) if m == 0 else (255, 255, 255), 420, seed=k)); return post(V.a, n, bloom=.62, contrast=1.06, sat=1.10)
def go_(w, i, sink, every=1, pre=16):
    f, d = SHOTS[i]; n0 = sum(int(round(q[1] * FPS)) for q in SHOTS[:i]); N = int(round(d * FPS)); [setattr(q, 'x', None) for q in w.h.tails]; cut = None
    for k in range(-pre, N):
        S = frame(w, f, max(0, k / FPS), d, n0 + k, None)
        if S.get('cut') != cut and k > 0:
            cut = S.get('cut'); [setattr(q, 'x', None) for q in w.h.tails]; [frame(w, f, k / FPS, d, n0 + k, None) for _ in range(14)]
        elif k <= 0: cut = S.get('cut')
        if k >= 0 and k % every == 0: sink(n0 + k, paint(w, f, S, k / FPS, n0 + k, k))
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'look':
        w = W(ss=1); sel = [int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else range(len(SHOTS)); per = int(sys.argv[3]) if len(sys.argv) > 3 else 4; O = []; t0 = time.time()
        for i in sel:
            P_ = {}; N = int(round(SHOTS[i][1] * FPS)); go_(w, i, lambda n, o: P_.__setitem__(n, cv2.resize(o[:, :, ::-1], (480, 270), interpolation=cv2.INTER_AREA)), max(1, N // per)); L_ = [P_[k] for k in sorted(P_)][:per]; [cv2.putText(o, f's{i + 1}', (6, 262), 0, .5, (255, 255, 255), 1) for o in L_]; O.append(np.hstack(L_ + [np.zeros((270, 480, 3), np.uint8)] * (per - len(L_))))
        cv2.imwrite('look.jpg', np.vstack(O), [1, 88]); print(round(time.time() - t0), 's')
    if m == 'render':
        a, b = int(sys.argv[2]), int(sys.argv[3]); w = W(ss=2); order = sorted(range(len(SHOTS)), key=lambda i: -SHOTS[i][1]); mine = order[a::b] if len(sys.argv) < 5 else [int(x) for x in sys.argv[4].split(',')]; os.makedirs('seg', exist_ok=True)
        for i in mine: t0 = time.time(); p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', '24', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '12', '-pix_fmt', 'yuv444p', f'seg/f{i:02d}.mkv'], stdin=subprocess.PIPE); go_(w, i, lambda n, o: p.stdin.write(o.tobytes())); p.stdin.close(); p.wait(); print('shot', i + 1, round(time.time() - t0), 's', flush=True)
        print('DONE', flush=True)
