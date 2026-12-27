# bw.py - 27 Dec 2026: BATTLEWORLD, the living comic. What Doom built after Doomsday (the comic story of 2015), told with our own pictures only.
#   python3 bw.py test W01 0,20,40        small pictures -> t/W01.jpg          python3 bw.py go W01 W02 ...      finished pictures -> f/W01
import sys, glob
sys.path[:0] = ['/home/claude/p44']; sys.path.append('/home/claude/p42')
from ep2_3d import *
import ep2_3d as E3; from ep2_3d import _b
_src = open('/home/claude/p44/thor_shots.py').read(); exec(_src[_src.index('def negative('):_src.index('def proj(')]); exec(_src[_src.index('def burst('):_src.index('_mt = {}')])
TT = lambda k: k / 24
def flash(im, a, col='#ffffff'): return im * (1 - a) + rgb(col) * a
def circle(h, w, x, y, r, soft=0): m = np.zeros((h, w), np.uint8); cv2.circle(m, (int(x * 8), int(y * 8)), int(max(1, r) * 8), 255, -1, cv2.LINE_AA, 3); return m
def glowat(im, x, y, r, col, a=1.0):
    h, w = im.shape[:2]; k = 8; X, Y = grid(h // k + 1, w // k + 1); q = np.exp(-(((X * k - x) ** 2 + (Y * k - y) ** 2) / (r * r)) ** .8) * a; q = cv2.resize(q.astype(np.float32), (w, h), interpolation=cv2.INTER_LINEAR)[..., None]; return 1 - (1 - np.clip(im, 0, 1)) * (1 - np.clip(q * rgb(col), 0, 1))
def starsky(h, w, seed=1, n=420, top='#05030f', bot='#141036', neb='#2a1a6a'):
    k = ('ss', h, w, seed)
    if k not in _b:
        im = grad(h, w, top, bot); q = np.clip(noise(h, w, 330 * w / 1080, seed, 4) * .5 + .15, 0, 1)[..., None]; im = im * (1 - q * .75) + rgb(neb) * q * .75; q = sm(.42, .50, noise(h, w, 420 * w / 1080, seed + 4, 3) * .5 + .35 * dots(h, w, 13 * w / 1080, 30))[..., None]; im = im * (1 - q * .35) + rgb('#4a2a9a') * q * .35
        rs = np.random.RandomState(seed); m = np.zeros((h, w), np.uint8)
        for _ in range(n): r = rs.uniform(.8, 3.2) ** 1.4 * w / 1080; cv2.circle(m, (int(rs.uniform(0, w) * 8), int(rs.uniform(0, h) * 8)), max(4, int(r * 8)), int(rs.uniform(110, 255)), -1, cv2.LINE_AA, 3)
        im = over(im, m, '#fdf6ff')
        for _ in range(7): im = star(im, rs.uniform(0, w), rs.uniform(0, h), rs.uniform(14, 34) * w / 1080, .8)
        _b[k] = im
    return _b[k].copy()
def shatter(im, u, seed=3, n=46, cx=.5, cy=.42, behind=None):
    """the picture breaks like glass and flies to us; u = 0..1"""
    h, w = im.shape[:2]; k = ('sh', h, w, seed)
    if k not in _b:
        from scipy.spatial import Delaunay
        rs = np.random.RandomState(seed); P = np.concatenate([rs.uniform(-.1, 1.1, (n, 2)), [(cx, cy)], [(cx + r * math.cos(a), cy + r * .6 * math.sin(a)) for r in (.10, .26) for a in np.linspace(0, 6.28, 9)[:-1]], [(-.15, -.15), (1.15, -.15), (-.15, 1.15), (1.15, 1.15), (.5, -.15), (.5, 1.15), (-.15, .5), (1.15, .5)]]) * (w, h); _b[k] = P[Delaunay(P).simplices], rs.uniform(-1, 1, (400, 4))
    T, J = _b[k]; out = behind.copy() if behind is not None else np.zeros_like(im) + rgb('#05030f'); src = (np.clip(im, 0, 1) * 255).astype(np.uint8); o8 = (np.clip(out, 0, 1) * 255).astype(np.uint8); c = np.array((cx * w, cy * h)); od = np.argsort([np.hypot(*(t.mean(0) - c)) for t in T])[::-1]
    for i in od:
        t = T[i]; m = t.mean(0); d = m - c; j = J[i]; s = 1 + u * (1.4 + 1.3 * abs(j[2])); mv = d * u * (1.5 + 1.2 * abs(j[3])) + np.array((j[0], j[1])) * w * .16 * u + np.array((0, .30 * h * u * u)); a = j[0] * 1.9 * u; R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]) * s * (1 - .55 * u * abs(j[1])); q = (t - m) @ R.T + m + mv
        x0, y0 = np.maximum(0, np.floor(q.min(0)).astype(int) - 4); x1, y1 = np.minimum((w, h), np.ceil(q.max(0)).astype(int) + 4)
        if x1 - x0 < 3 or y1 - y0 < 3: continue
        M = cv2.getAffineTransform(t.astype(np.float32), (q - (x0, y0)).astype(np.float32)); p = cv2.warpAffine(src, M, (int(x1 - x0), int(y1 - y0)), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); k_ = np.zeros(p.shape[:2], np.uint8); pq = ((q - (x0, y0)) * 8).astype(np.int32); cv2.fillConvexPoly(k_, pq, 255, cv2.LINE_AA, 3); cv2.polylines(p, [pq], True, (255, 255, 255), max(1, int(5 * w / 1080)), cv2.LINE_AA, 3); f = k_[..., None].astype(np.float32) / 255; r_ = o8[y0:y1, x0:x1]; o8[y0:y1, x0:x1] = (r_ * (1 - f) + p * f).astype(np.uint8)
    return o8.astype(np.float32) / 255
def rock(seed, s=1.0): V, F = superbox(s, s * .8, s * .75, 2.6, 18, 11, .16, seed); return V, F
def topbox(im, text, t, y=.105, x=.44, size=74, fill='#ffe04a', rot=2.5):
    k = ('tb', text, size, fill, im.shape[1])
    if k not in _b: _b[k] = LT.box(text, size * im.shape[1] / 1080, fill=fill)
    return LT.slam(im, _b[k], t, im.shape[1] * x, im.shape[0] * y, rot=rot, big=1.9, shake=7, flash=False)
def words(text, size, W_, **k):
    q = ('w', text, size, W_, str(k))
    if q not in _b: _b[q] = LT.word(text, size * W_ / 1080, **k)
    return _b[q]
# ================================================================ the planet
def comic(o, keep=1.0):
    me = o.data; n = len(me.vertices); c, e = np.empty(n * 4, np.float32), np.empty(n * 4, np.float32); me.attributes['Col'].data.foreach_get('color', c); me.attributes['Emi'].data.foreach_get('color', e); c, e = c.reshape(-1, 4)[:, :3], e.reshape(-1, 4)[:, :3]; s = e.max(1); on = s > .6; c = np.clip(c, 0, 1) ** (1 / 2.2); q = np.clip(e / np.maximum(s, 1e-3)[:, None], 0, 1) ** (1 / 1.8); c = np.where(on[:, None], q, np.clip(c * 1.10, 0, 1)); em = np.where(on, np.clip(.45 + s * .10, 0, 1.15) * keep, 0)
    for a in ('Rgh', 'Emi', 'Col'):
        x = me.attributes.get(a)
        if x is not None: me.attributes.remove(x)
    me.materials.clear(); setcol(me, c, em); me.materials.append(mat())
FRONT = [('castle', (.02, -.12)), ('neon', (-.62, .30)), ('volcano', (.60, .36)), ('jungle', (-.58, -.56)), ('ice', (.66, -.48)), ('city', (.02, .72)), ('mushroom', (-.86, -.10)), ('desert', (.10, -.80)), ('sea', (.88, -.02)), ('mesa', (-.30, .62)), ('dead', (.36, .10)), ('snowpeaks', (-.36, .10))]
def planet(n=30, lod=7, things=1.0):
    """our Battleworld: n pieces; the lands in FRONT look at the camera (which looks along +y)"""
    import world as WO
    base = ['jungle', 'city', 'ice', 'volcano', 'desert', 'castle', 'neon', 'sea', 'mesa', 'dead', 'meadow', 'mushroom', 'steel', 'snowpeaks']; WO.LANDS = (base * 4)[:n]; i = np.arange(n) + .5; ph = np.arccos(1 - 2 * i / n); th = math.pi * (1 + 5 ** .5) * i; sd = np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1); order = [None] * n; free = list(range(n))
    for k, (x, z) in FRONT: j = min([(math.hypot(sd[q, 0] - x, sd[q, 2] - z) + (0 if sd[q, 1] < 0 else 9), q) for q in free])[1]; order[j] = k; free.remove(j)
    rs = np.random.RandomState(5); rest = [base[q % 14] for q in range(n)]; rs.shuffle(rest)
    for q in free: order[q] = rest.pop()
    w = WO.World(lod=lod, order=order, things=things); root = bpy.data.objects.new('root', None); g.S.collection.objects.link(root)
    for o in w.ob: o.parent = root
    for o in list(bpy.data.objects):
        if o.type == 'MESH' and 'Rgh' in o.data.attributes: comic(o)
    w.root, w.WO, w.n = root, WO, n; return w
PB = dict(rim='#7dffb0', shade='#4a3fa8', dark='#1c1246', lines=.50, crease=.85, hatch=.16, black=.03, dot=8.0, lit=.24, half=.05)
def W02(w, h):
    begin(w, h); P = planet(); n = P.n; H_, W2 = g.h, g.w; rs = np.random.RandomState(8); face = -P.seeds[:, 1]; o_ = np.argsort(face + rs.normal(0, .40, n)); T0 = np.empty(n); T0[o_] = np.linspace(.30, 3.05, n); T0[o_[-1]] = 3.30; D_ = np.array([nrm(s * (1, .55, 1) + rs.normal(0, .35, 3)) for s in P.seeds]); far = rs.uniform(2.2, 4.6, n) * 10; ax = np.array([nrm(rs.normal(0, 1, 3)) for _ in range(n)]); sp = rs.uniform(1.5, 4.5, n)
    v, f = P.WO.ico(4); core = mesh('core', v * 5.6, f, col=rgb('#8dff6a'), emi=1.0); CARD = 3.86
    def pic(i, t):
        for k, o in enumerate(P.ob):
            u = np.clip((t - T0[k] + .62) / .62, 0, 1); e = 1 - (1 - u ** 1.35); a = 1 - e; dr = .10 * math.sin(t * 1.3 + k); o.location = Vector([float(q) for q in D_[k] * far[k] * a + ax[k] * dr * 10 * a]); o.rotation_mode = 'AXIS_ANGLE'; o.rotation_axis_angle = (float(sp[k] * a + .5 * a * t), *[float(q) for q in ax[k]])
        spin = -.16 + .10 * t; P.root.rotation_euler = (0, 0, spin); done = float((t > T0).mean()); move(core, v * (5.6 * (1 - .10 * sm(2.8, 3.4, t)))); core.hide_render = t > 3.5
        look(cam_(), (3.5 - 1.2 * t, -46 + 8.6 * sm(0, 3.7, t), 7.0 - .9 * t), (0, 0, .6), 35, roll=-4 + 1.4 * t); sun('key', (-.62, -.62, .50)); sun('rim', (.85, .30, .10)); sun('fill', (.3, -1, -.1)); Q = shoot(g.S); bg = starsky(H_, W2); c = proj((0, 0, 0)); bg = glowat(bg, c[0], c[1], W2 * (.62 - .16 * done), '#39ff7a', .55 * (1 - .55 * sm(3.3, 3.8, t))); im = ink(Q, bg, i, PB)
        R3 = np.array(P.root.matrix_world)[:3, :3] if False else np.array([[math.cos(spin), -math.sin(spin), 0], [math.sin(spin), math.cos(spin), 0], [0, 0, 1]])
        for k in range(n):
            q = t - T0[k]; s = R3 @ P.seeds[k]
            if 0 <= q < .17 and s[1] < .25: x = proj(s * 10.6); im = burst(im, x[0], x[1], W2 * (.06 + .10 * eout(q / .17)) * (1.5 if k == o_[-1] else 1), [(1.0, '#c9ff5a'), (.62, '#ffffff')], 11, k + i, lw=5) if q < .09 else speed(im, x[0] / W2, x[1] / H_, i, 16, '#eaffd0', .8, .05)
        if 0 <= t - T0.max() < .10: im = flash(im, .75, '#eaffd8')
        return im
    def cam(t): k = sum(math.exp(-(t - a) * 13) * (t >= a) * (.5 if a < T0.max() else 2.2) for a in T0) + 1.6 * math.exp(-max(0, t - CARD) * 10) * (t >= CARD); return dict(zoom=1.0 + .012 * t + .02 * min(k, 2), dx=.010 * k * math.sin(t * 95), dy=.010 * k * math.cos(t * 83), rot=.35 * k * math.sin(t * 61))
    def post(im, i, t):
        if t >= CARD - .01: im = LT.slam(im, words('BATTLE\nWORLD', 250, im.shape[1], fill='#b8ff3a', low='#1fbf5a', shadow='#0c4a2a'), t - CARD, im.shape[1] * .47, im.shape[0] * .50, rot=4)
        return im
    return dict(n=TT(0) or 120, pic=pic, cam=cam, post=post)
def cam_(): return g.cam
def W10(w, h):
    begin(w, h); P = planet(); H_, W2 = g.h, g.w; look4 = [('A', 'NEON CITY', 'neon', (.24, .27)), ('B', 'VOLCANO', 'volcano', (.70, .235)), ('C', 'CASTLE', 'castle', (.70, .60)), ('D', 'JUNGLE', 'jungle', (.25, .63))]; Q4 = 2.95
    def pic(i, t):
        P.root.rotation_euler = (0, 0, .10 - .05 * t); z = sm(2.2, 2.9, t); look(cam_(), (0, -52 + 8.0 * z, 6), (0, 0, 2.6 * (1 - z) - .2 * z), 35, roll=2 - .6 * t); sun('key', (-.62, -.62, .50)); sun('rim', (.85, .30, .10)); sun('fill', (.3, -1, -.1)); Q = shoot(g.S); bg = starsky(H_, W2, 3); c = proj((0, 0, 0)); bg = glowat(bg, c[0], c[1], W2 * .48, '#39ff7a', .40); im = ink(Q, bg, i, PB); a = .10 - .05 * t; R3 = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
        _b['at'] = {}
        for L_, nm_, kd, xy in look4: j = [q for q in range(P.n) if P.kind[q] == kd and P.seeds[q][1] < .1]; j = min(j, key=lambda q: P.seeds[q][1]); x = proj(R3 @ P.seeds[j] * 11.2); _b['at'][L_] = (x[0] / W2, x[1] / H_)
        return im
    def cam(t): k = math.exp(-max(0, t - .12) * 10) * (t > .12) + sum(.6 * math.exp(-(t - Q4 - .22 * q) * 12) * (t > Q4 + .22 * q) for q in range(4)); return dict(zoom=1.0 + .012 * t, dx=.008 * k * math.sin(t * 95), dy=.008 * k * math.cos(t * 83))
    def post(im, i, t):
        h_, w_ = im.shape[:2]
        if t < Q4 - .25: im = LT.slam(im, words('SECRET\nWARS', 235, w_, fill='#ffd22e'), t - .06, w_ * .46, h_ * .165, rot=3); im = LT.slam(im, words2('DECEMBER 2027', 92, w_), t - 1.38, w_ * .46, h_ * .300, rot=2, big=2.2, shake=8)
        else:
            z = 1.0 + .012 * t
            for q, (L_, nm_, kd, (x, y)) in enumerate(look4):
                s = t - Q4 - .22 * q
                if s < 0: continue
                ax_, ay = _b['at'][L_]; ax_, ay = (ax_ - .5) * z + .5, (ay - .5) * z + .5; k = eout(s / .16); p0, p1 = np.array((x * w_, y * h_)), np.array((ax_ * w_, ay * h_)); p1 = p0 + (p1 - p0) * k; m = np.zeros((h_, w_), np.uint8); cv2.line(m, tuple(int(v * 8) for v in p0), tuple(int(v * 8) for v in p1), 255, int(16 * w_ / 1080), cv2.LINE_AA, 3); cv2.circle(m, tuple(int(v * 8) for v in p1), int(17 * 8 * w_ / 1080), 255, -1, cv2.LINE_AA, 3); im = over(im, m, '#0b0812'); m[:] = 0; cv2.line(m, tuple(int(v * 8) for v in p0), tuple(int(v * 8) for v in p1), 255, int(7 * w_ / 1080), cv2.LINE_AA, 3); cv2.circle(m, tuple(int(v * 8) for v in p1), int(11 * 8 * w_ / 1080), 255, -1, cv2.LINE_AA, 3); im = over(im, m, '#ffe04a'); im = LT.slam(im, words2(f'{L_}: {nm_}', 76, w_), s, x * w_, y * h_, rot=(-3, 3, -2, 2)[q], big=2.0, shake=8, flash=False)
        return im
    return dict(n=136, pic=pic, cam=cam, post=post)
def words2(text, size, W_, fill='#ffe04a'):
    q = ('b2', text, size, W_, fill)
    if q not in _b: _b[q] = LT.box(text, size * W_ / 1080, fill=fill)
    return _b[q]
# ================================================================ W01: a second Earth falls out of the red sky
def W01(w, h):
    begin(w, h); H_, W2 = g.h, g.w; cn = canyon(half=150, y0=-60, y1=1000, zg=0, seed=5, tops=(210, 400), on=.40, cols=('#5a2f55', '#472649', '#6b3a52'), lit=('#ffd98a', '#ffc45a', '#ffe9b0')); DEAD = 2.10; END = 2.46
    v, f = E3.SPM_ico(6) if hasattr(E3, 'SPM_ico') else __import__('world').ico(6); WO = __import__('world'); q = WO.fbm(v * 1.5 + 3.1, 6); cl = WO.fbm(v * 2.6 + 9, 5); lat = np.abs(v[:, 2]); hgt = np.clip(q - .02, 0, 1); land_ = q > .02; dry = np.clip(1 - np.abs(lat - .30) * 4, 0, 1); C = np.where(land_[:, None], rgb('#4f9a3a') * (1 - dry[:, None] * .8) + rgb('#d9a85a') * dry[:, None] * .8, rgb('#1f6fc2') * (1 + .5 * np.clip(q + .25, -1, 0))[:, None]); C = np.where((lat > .86)[:, None], rgb('#f2f7ff'), C); cm = sm(.10, .20, cl)[:, None]; C = C * (1 - cm) + rgb('#ffffff') * cm; V = v * (1 + .035 * hgt[:, None] + .012 * cm)
    ear = mesh('earth', V, f, col=np.clip(C, 0, 1)); ear.visible_shadow = False; rs = np.random.RandomState(4); obs = []
    for k in range(30): o = mesh(f'r{k}', *rock(k, rs.uniform(3, 11)), col=rgb('#7a5a66') * rs.uniform(.7, 1.2), auto=35); obs.append((o, A3(rs.uniform(-95, 95), rs.uniform(60, 900), rs.uniform(-60, 60)), rs.uniform(60, 150), nrm(rs.normal(0, 1, 3)), rs.uniform(-3, 3)))
    for k in range(9):
        b = Bag(); cc = ('#c23a4e', '#e0b23a', '#3c6fb8', '#e8d9c0', '#59a06a')[k % 5]; b.add(boxes([(0, 0, 0), (0, 1, 7)], [(8.5, 20, 4.5), (7.4, 10, 4)]), cc); b.add(boxes([(0, 1, 7.2)], [(7.7, 8, 2.6)]), '#1b1238'); b.add(boxes([(e * 5.5, s_ * 20.4, 1) for e in (-1, 1) for s_ in (-1,)], [(1.7, .5, 1.5)] * 2), '#fff6d0', 1.1); [b.add(tube([(e * 8.8 - 1.4, y_, -4.5), (e * 8.8 + 1.4, y_, -4.5)], 4.2, 12), '#17121f') for e in (-1, 1) for y_ in (-12, 12)]
        o = b.obj(f'car{k}', auto=40); obs.append((o, A3(rs.uniform(-60, 60), 70 + 60 * k, -20 + 10 * rs.rand()), rs.uniform(45, 95), nrm(rs.normal(0, 1, 3)), rs.uniform(-1.4, 1.4)))
    def pic(i, t):
        u = t / END; p = A3(40 - 40 * u, 2300 - 760 * u ** 1.3, 1900 - 560 * u ** 1.3); r = 930 + 70 * u; ear.matrix_world = Matrix.Translation(Vector(p)) @ Matrix.Rotation(.9 + .10 * t, 4, Vector((.3, .1, 1)).normalized()) @ Matrix.Scale(r, 4)
        for o, p0, vz, ax, sp in obs: o.matrix_world = Matrix.Translation(Vector(p0 + A3(0, 0, vz * t * (.6 + .5 * t)))) @ Matrix.Rotation(sp * t + p0[0], 4, Vector(ax))
        look(cam_(), (14 - 8 * t, -52 + 10 * t, 20 + 5 * t), (0, 700, 590), 18.0, roll=-5 + 3.5 * t); sun('key', (-.52, -.62, .58)); sun('rim', (.3, .9, .5)); sun('fill', (.2, -1, .2)); Q = shoot(g.S); c = proj(p); e = proj(p + A3(0, 0, r)); R_ = abs(e[1] - c[1]) * 1.05
        if ('sky', H_) not in _b: s = grad(H_, W2, '#3a0620', '#ff7a2e', 1.0); s = rays(s, .5, .36, '#ff9a3a', 30, 5, amt=.45); q = sm(.40, .52, noise(H_, W2, 300 * g.u, 7, 4) * .5 + .42 * dots(H_, W2, 15 * g.u, 30))[..., None]; _b['sky', H_] = s * (1 - q * .55) + rgb('#8a1230') * q * .55
        bg = glowat(_b['sky', H_].copy(), c[0], c[1], R_ * 1.35, '#ffb04a', .85); im = ink(Q, bg, i, dict(rim='#ff8a3a', shade='#6a2450', dark='#1c0718', lines=.8, light='#ffe9d0')); near = float(np.linalg.norm(p - np.array(cam_().location))) - r * 1.06; Q['z'] = np.where(Q['z'] > min(1350, near), 0, Q['z']); im = fog(im, Q, 420, 1500, '#c8402e', 1.0, .62)
        sd = i // 2; rs2 = np.random.RandomState(sd)                                                          # cracks on the falling Earth and lightning between the two worlds
        for k in range(5 if t > .3 else 2): a = k * 1.3 + .4; a2 = a + .5 * math.sin(k * 7); im = bolt(im, (c[0] + R_ * .12 * math.cos(a), c[1] + R_ * .12 * math.sin(a)), (c[0] + R_ * .80 * math.cos(a2), c[1] + R_ * .80 * math.sin(a2)), 90 + k, 15, '#fff2b0', '#ff6a1a', 2, amt=min(1, .4 + t * .5), jag=.20)
        if sd % 5 < 2 or t > 1.6: k = -1 if (sd // 5) % 2 else 1; im = bolt(im, (c[0] + k * R_ * .55, c[1] + R_ * .75), (W2 * (.5 + k * rs2.uniform(.26, .42)), H_ * rs2.uniform(.60, .74)), sd, 24, '#ffffff', '#ff5a3a', 3)
        if t < .09: im = flash(im, .30, '#ffd0a0')
        _b['last'] = im; return im
    def cam(t): k = .35 + .35 * t + 2.5 * math.exp(-max(0, t - DEAD) * 6) * (t > DEAD); return dict(zoom=1.03 + .10 * (t / END) ** 2, dx=.006 * k * math.sin(t * 95), dy=.007 * k * math.cos(t * 83), rot=.35 * k * math.sin(t * 57))
    def post(im, i, t):
        if t >= DEAD: q = t - DEAD; im = flash(im, 1 - .35 * min(1, q / .06)) if q < .09 else shatter(im, np.clip((q - .09) / .75, 0, 1) ** 1.15, behind=starsky(im.shape[0], im.shape[1], 1))
        return im
    return dict(n=78, pic=pic, cam=cam, post=post)
def fog_keep(im, Q, bg): return im
SHOTS = dict(W01=W01, W02=W02, W10=W10)
if __name__ == '__main__':
    import importlib.util as _iu
    for _f in ('bw2', 'bw3'):
        if _iu.find_spec(_f): SHOTS.update(__import__(_f).SHOTS)
E3.SHOTS = SHOTS
if __name__ == '__main__':
    if sys.argv[1] == 'test': E3.test(sys.argv[2], [int(q) for q in sys.argv[3].split(',')], f'/home/claude/p44/t/{sys.argv[2]}.jpg')
    else:
        for n in sys.argv[2:]: d = SHOTS[n](W, H); run(n, d['n'], d['pic'], d['cam'], d.get('post'))
