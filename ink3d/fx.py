# fx.py - what is drawn over the 3D picture by hand: light trails, impact, ink splashes, stars, lines of speed
from ink import *
P3 = lambda V, p: V.pt(p)
def star_shape(x, y, r, a=0., n=4, k=.32): return poly([(x + cos(a + i * pi / n) * (r if i % 2 == 0 else r * k), y + sin(a + i * pi / n) * (r if i % 2 == 0 else r * k)) for i in range(2 * n)])
def trail(V, pts, col=(120, 255, 240), w=.16, a=.9):                                          # pts: pairs (outer point, inner point) from old to new
    c = V.c; n = len(pts); q = [(V.pt(o), V.pt(i)) for o, i in pts]
    if n < 3 or any(o[2] < .1 for o, _ in q): return
    for i in range(n - 1):
        u = (i + 1) / n; (o0, i0), (o1, i1) = q[i], q[i + 1]; m0, m1 = [(lerp(i0[k], o0[k], .3 * (1 - u) + 0), lerp(i1[k], o1[k], .3 * (1 - u))) for k in (0, 1)], 0; A0, A1 = (m0[0][0], m0[1][0]), (m0[0][1], m0[1][1]); c.drawPath(poly([(o0[0], o0[1]), (o1[0], o1[1]), A1, A0]), T2.fil(mix(col, (255, 255, 255), u * .7), a * u ** 1.3, False, mode=SCREEN))
    c.drawPath(blob([(o[0], o[1]) for o, _ in q], False), T2.stk((255, 255, 255), 5, a, False, mode=PLUS))
def lines(c, cx, cy, a=.8, n=60, col=(255, 255, 255), r0=520, seed=0, w=1.):                   # everything points to the hit
    rs = random.Random(seed)
    for i in range(n): g = rs.random() * 6.283; r = r0 * rs.uniform(.8, 1.7); d = rs.uniform(.002, .014) * w; c.drawPath(poly([(cx + cos(g) * r, cy + sin(g) * r * .72), (cx + cos(g - d) * 2600, cy + sin(g - d) * 2600), (cx + cos(g + d) * 2600, cy + sin(g + d) * 2600)]), T2.fil(col, a * rs.uniform(.4, 1), False))
def sweep(c, ang, a=.6, n=46, seed=0, col=(255, 255, 255)):                                     # lines in one direction
    rs = random.Random(seed); c.save(); c.translate(960, 540); c.rotate(math.degrees(ang))
    for i in range(n): y = rs.uniform(-1150, 1150); x = rs.uniform(-1500, 700); l = rs.uniform(300, 1300); h = rs.uniform(1.5, 7); c.drawPath(poly([(x, y), (x + l * .5, y - h), (x + l, y), (x + l * .5, y + h)]), T2.fil(col, a * rs.uniform(.2, 1), False))
    c.restore()
def hit(V, p, t, s=1., seed=1, col=(120, 255, 240)):                                          # the moment of the blow
    if t < 0 or t > .5: return
    x, y, z = V.pt(p); c = V.c; k = V.f / max(z, .3) * .5 * s; rs = random.Random(seed); e = outc(t / .22)
    if t < .13: r = k * (.35 + 1.1 * e); c.drawPath(poly([(x + cos(g) * r * q, y + sin(g) * r * q) for g, q in [(i * pi / 9 + rs.uniform(-.1, .1), (1.25 if i % 2 == 0 else .42) * rs.uniform(.7, 1.3)) for i in range(18)]]), T2.stk((40, 20, 60), 12, 1, False)); rs = random.Random(seed); c.drawPath(poly([(x + cos(g) * r * q, y + sin(g) * r * q) for g, q in [(i * pi / 9 + rs.uniform(-.1, .1), (1.25 if i % 2 == 0 else .42) * rs.uniform(.7, 1.3)) for i in range(18)]]), T2.fil((255, 255, 255), 1, False))
    a = 1 - cl(t / .42); T2.glow(c, x, y, k * (2.2 + 2 * e), col, .8 * a); c.drawPath(oval(x, y, k * (.4 + 2.0 * e), k * (.4 + 2.0 * e) * .8), T2.stk(mix(col, (255, 255, 255), .4), 9 * a * a + .3, .6 * a * a, False, mode=PLUS))
    for i in range(16): g = rs.random() * 6.283; d = k * (.6 + 3.4 * rs.random() * e); l = k * .55 * a * rs.uniform(.5, 1.4); c.drawPath(poly([(x + cos(g) * d, y + sin(g) * d), (x + cos(g + .05) * (d + l * .5), y + sin(g + .05) * (d + l * .5)), (x + cos(g) * (d + l), y + sin(g) * (d + l)), (x + cos(g - .05) * (d + l * .5), y + sin(g - .05) * (d + l * .5))]), T2.fil(mix(col, (255, 255, 255), .5), a, False, mode=PLUS))
def ink_splash(V, p, t, s=1., seed=1, n=26, v=(0, 0, 0), life=.8, col=(26, 16, 60)):             # night flies away in drops, with stars inside
    if t < 0 or t > life: return
    rs = np.random.default_rng(seed); c = V.c; d = rs.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); d[:, 1] = np.abs(d[:, 1]) * .9; sp = rs.uniform(1.2, 5.2, n) * s; r = rs.uniform(.03, .13, n) * s; a = 1 - (t / life) ** 2
    for i in range(n):
        f_ = lambda t_: np.array(p) + (d[i] * sp[i] + np.array(v)) * (1 - math.exp(-2.6 * t_)) / 2.6 + np.array([0, -4.2, 0]) * t_ * t_ * .5; q = f_(t); o = f_(max(0, t - .05)); x, y, z = V.pt(q); X, Y, Z_ = V.pt(o)
        if z < .2 or not V.see(q, .4): continue
        w = r[i] * V.f / z * a
        if w < .8: continue
        g = atan2(y - Y, x - X); l = hypot(x - X, y - Y); c.drawPath(blob([(x + cos(g) * w, y + sin(g) * w), (x + cos(g + 1.6) * w * .8, y + sin(g + 1.6) * w * .8), (X - cos(g) * l * .8, Y - sin(g) * l * .8), (x + cos(g - 1.6) * w * .8, y + sin(g - 1.6) * w * .8)]), T2.fil(col if i % 3 else (92, 70, 210), 1, False)); i % 3 == 0 and c.drawPath(star_shape(x, y, w * 1.5, t * 4 + i), T2.fil((255, 246, 214), a, False, mode=PLUS))
def stars_up(V, p, t, n=60, R=(1, 1, 1), seed=3, life=2.6, up=1.3, s=1.):                        # a beaten creature becomes stars that rise to the sky
    if t < 0 or t > life: return
    rs = np.random.default_rng(seed); q = np.array(p) + rs.normal(size=(n, 3)) * np.array(R) * .45; d = rs.uniform(0, .5, n); c = V.c
    for i in range(n):
        u = t - d[i]
        if u < 0: continue
        z_ = q[i] + np.array([sin(u * 2 + i) * .15, up * u * (.6 + .8 * (i % 5) / 5) + .3 * u * u, cos(u * 1.7 + i) * .15]) * s; x, y, z = V.pt(z_); 
        if z < .2 or not V.see(z_, .3): continue
        a = cl(u * 6) * cl((life - t) * 1.4) * (.6 + .4 * sin(t * 14 + i)); r = (.018 + .03 * ((i * 7) % 5) / 5) * s * V.f / z; c.drawPath(star_shape(x, y, r * 2.1, .785 * (i % 2)), T2.fil((255, 250, 226), a, False)); T2.glow(c, x, y, r * 6, (150, 140, 255), .5 * a)
def dustring(V, p, t, s=1., seed=2, col=(190, 180, 230)):
    if t < 0 or t > .7: return
    rs = random.Random(seed); e = outc(t / .6); a = (1 - t / .7) * .8; c = V.c
    for i in range(18): g = i * pi / 9 + rs.uniform(-.15, .15); R = s * (.25 + 1.5 * e) * rs.uniform(.8, 1.15); q = np.array(p) + np.array([cos(g) * R, .06 + .18 * e * rs.random(), sin(g) * R]); x, y, z = V.pt(q); z > .2 and V.see(q, .5) and [c.drawPath(oval(x, y, w := (.09 + .16 * e) * s * V.f / z * rs.uniform(.6, 1.2), w * .7), T2.stk((44, 28, 70), 5, a, False)), c.drawPath(oval(x, y, w, w * .7), T2.fil(col, a, False))]
def shards(V, p, t, s=1., n=22, seed=4, life=1.4, v=4.):                                        # pieces of the roof fly
    if t < 0 or t > life: return
    rs = np.random.default_rng(seed); c = V.c; d = rs.normal(size=(n, 3)); d[:, 1] = np.abs(d[:, 1]) * 1.6 + .5; d *= v * s * rs.uniform(.4, 1.1, (n, 1)) / np.linalg.norm(d, axis=1, keepdims=True)
    for i in range(n):
        q = np.array(p) + d[i] * t + np.array([0, -9.8, 0]) * t * t * .5 * s ** .5; x, y, z = V.pt(q)
        if q[1] < 0 or z < .2 or not V.see(q, .5): continue
        r = rs.uniform(.05, .2) * s * V.f / z; g = t * rs.uniform(-9, 9) + i; T_ = poly([(x + cos(g + j * 1.57 + rs.uniform(-.3, .3)) * r * rs.uniform(.6, 1.1), y + sin(g + j * 1.57 + .2) * r * .8) for j in range(4)]); c.drawPath(T_, T2.stk((30, 18, 50), 7, 1, False)); c.drawPath(T_, T2.fil(((120, 110, 168), (88, 78, 134))[i % 2], 1, False))
def impact(a, mode=0, cx=960, cy=540, seed=0, tint=(120, 255, 240)):                            # one or two pictures in black and white, like a comic panel
    g = cv2.cvtColor(a[:, :, :3], cv2.COLOR_RGB2GRAY); g = cv2.GaussianBlur(g, (0, 0), 1.2); hi = g > 112; md = (g > 64) & ~hi; o = np.empty_like(a); A, B_, M_ = ((255, 255, 255), (16, 8, 28), tint) if mode == 0 else ((16, 8, 28), (255, 255, 255), (255, 92, 60)); o[..., :3] = B_; o[hi, :3] = A; o[md, :3] = M_; o[..., 3] = 255; a[:] = o
def flash(V, k, col=(255, 255, 255)): k > .003 and V.c.drawRect(skia.Rect.MakeWH(V.w, V.h), T2.fil(col, k, False))
def shake(t, t0, amp=.09, d=.35, f=31): u = t - t0; return np.zeros(3) if u < 0 or u > d else np.array([sin(u * f * 2.1), sin(u * f * 2.9 + 1), sin(u * f * 1.7 + 2)]) * amp * (1 - u / d) ** 2
