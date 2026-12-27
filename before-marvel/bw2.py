# bw2.py - Battleworld shots: W04 the army of Thors (our own Thor after the free comic of 1940), W05 the throne and over the wall, W06 behind the wall, W07 the wall is alive
from bw import *
from ep2_3d import _b
from thor import Thor
from doom import Folk
_t = open('/home/claude/p44/thor_shots.py').read(); exec(_t[_t.index('LOW = {'):_t.index('def setpose')]); exec(_t[_t.index('CATCH = {'):_t.index('B1, B2, HIT')])
def tp(T, K, t, wind, gust, **k):
    K = dict(K); tw, nod, bd, z = [float(K.pop(q)) for q in ('tw', 'nod', 'bend', 'z')]; rt = {'spine04': (bd * .3, 0, tw * .25), 'spine03': (bd * .35, 0, tw * .35), 'spine02': (bd * .35, 0, tw * .4), 'neck01': (nod * .3, 0, -tw * .35), 'head': (nod * .7, 0, -tw * .45)}; return T.pose(K, t, wind=wind, gust=gust, rot=rt, move=k.pop('move', (0, 0, z)), **k)
def kf(t, K):
    """numbers over time, soft between the keys"""
    for (a, x), (b, y) in zip(K[:-1], K[1:]):
        if t < b: return x + (y - x) * float(sm(a, b, t))
    return K[-1][1]
def snap(objs, recol=None):
    out = []
    for o in objs:
        if o.hide_render: continue
        d = o.data.copy()
        if recol: n = len(d.vertices); c = np.empty(n * 4, np.float32); a = d.attributes['Col'].data; a.foreach_get('color', c); c = c.reshape(-1, 4); c[:, :3] = recol(c[:, :3], o.name); a.foreach_set('color', c.ravel())
        out.append(d)
    return out
class Herd:
    """many copies of a few frozen figures (they share their points, so a hundred cost nothing)"""
    def __init__(s, var, pick): s.it = []; [s.it.append([s.new(d) for d in var[k]]) for k in pick]
    def new(s, d): o = bpy.data.objects.new('h', d); g.S.collection.objects.link(o); return o
    def put(s, i, p, yaw=0.0, size=1.0, tilt=0.0, roll=0.0, show=True):
        M = Matrix.Translation(Vector([float(v) for v in p])) @ Matrix.Rotation(math.radians(yaw), 4, 'Z') @ Matrix.Rotation(math.radians(tilt), 4, 'X') @ Matrix.Rotation(math.radians(roll), 4, 'Y') @ Matrix.Scale(size, 4)
        for o in s.it[i]: o.matrix_world = M; o.hide_render = not show
def swap(pairs, tol=.10):
    """colour -> other colour"""
    P = [(rgb(a), rgb(b)) for a, b in pairs]
    def f(c, name):
        c = c.copy(); src = c.copy()
        for a, b in P: m = np.abs(src - a).max(1) < tol; c[m] = b
        return c
    return f
# ================================================================ W04
FLYA = {**arm('R', (-.45, -.1, 1), (-.1, -.15, 1), (0, -.1, 1)), **arm('L', (.8, .1, -.7), (.5, -.5, -.5), (.4, -.6, -.4)), **leg('L', (.25, -.75, -1), (.1, .9, -.7)), **leg('R', (-.2, .25, -1), (-.1, .5, -1)), 'tw': -8, 'nod': 14, 'bend': -6, 'z': 0}
FLYB = {**arm('R', (-.9, -.35, .35), (-.35, -.6, .8), (-.1, -.5, .9)), **arm('L', (.9, .2, -.2), (.5, -.75, .1), (.3, -.9, .1)), **leg('L', (.35, .1, -1), (.15, .6, -1)), **leg('R', (-.3, -.6, -1), (-.1, .8, -.8)), 'tw': 12, 'nod': 12, 'bend': 6, 'z': 0}
FLYC = {**arm('R', (-1, 0, .15), (-.55, -.25, .9), (-.3, -.2, 1)), **arm('L', (1, 0, .10), (.6, -.45, .75), (.4, -.5, .8)), **leg('L', (.30, -.2, -1), (.10, .55, -1)), **leg('R', (-.30, .15, -1), (-.12, .75, -1)), 'tw': 0, 'nod': 16, 'bend': -8, 'z': 0}
def W04(w, h):
    begin(w, h); H_, W2 = g.h, g.w; T = Thor(); PT = dict(rim='#86e4ff', shade='#3a3f9a', dark='#10133a'); parts = lambda: [T.o, T.eyes, T.kilt, T.belt, T.hair, T.mous, T.brow, T.cuff, T.ham]; var = []
    cl = [None, swap([('#a3342b', '#2f63b8'), ('#7f2320', '#1f4690'), ('#5a1518', '#16305f'), ('#fbf7ea', '#e07a2a'), ('#f6f1e2', '#c9641f')]), swap([('#a3342b', '#3f9a4a'), ('#7f2320', '#2b7036'), ('#5a1518', '#1c4a26'), ('#fbf7ea', '#3a2a24'), ('#f6f1e2', '#2a1e1a')]), swap([('#a3342b', '#d9a62b'), ('#7f2320', '#a87a1c'), ('#5a1518', '#6a4a12'), ('#fbf7ea', '#f2d25a')]), swap([('#a3342b', '#7a3fa8'), ('#7f2320', '#592c80'), ('#5a1518', '#3a1c56')])]
    for j, (K, yw) in enumerate(((FLYA, 0), (FLYB, 0), (FLYC, 0), (UP, 0), (FLYB, 0))): tp(T, K, j * .37, (.6, .6, .3), .75, curl=(70, 88), thumb=(40, 60)); var.append(snap(parts(), cl[j]))
    rs = np.random.RandomState(12); L = []                                                                  # where they fly: far ones small, none in front of the first one
    for tr in range(9000):
        r = rs.rand() ** .75; d = 46 + 260 * r; a, e = rs.uniform(-27, 27), rs.uniform(-2, 52); q = math.degrees(17 / d)
        if d < 75 and abs(a) < 13: continue
        if abs(a) < 8 and e < 30 - 0 * q and d < 150: continue
        if any(abs(a - b[0]) < (q + b[3]) * .40 and abs(e - b[1]) < (q + b[3]) * .52 for b in L): continue
        L.append((a, e, d, q, rs.rand(), rs.randint(5)))
        if len(L) >= 74: break
    L.sort(key=lambda b: b[2]); hd = Herd(var, [b[5] for b in L]); c0 = A3(0, -46, 1.5); F0, F1, F2 = 2.80, 3.10, 3.40; T_ON = [F0 if k < 14 else F1 if k < 38 else F2 for k in range(len(L))]; UPT = 1.90; HIT = .10
    def sky(t):
        if 'sk' not in _b: _b['sk'] = rays(grad(H_, W2, '#070b26', '#2a62b8', 1.15), .5, .30, '#2f6fd0', 26, 5, amt=.45)
        im = _b['sk'].copy(); im = cumulus(im, .20, ('#0c1438', '#16265c', '#274a96'), 21, (110, 240), 13, t, 50) if False else im; im = cumulus(im, .66, ('#101c4e', '#1b3585', '#2f5fc0'), 3, (120, 260), 12, t, 90); return cumulus(im, .84, ('#0a1236', '#14235f', '#24479c'), 8, (110, 240), 14, t, -140)
    def pic(i, t):
        u = back((t - UPT) / .34, 2.0) if t > UPT else 0.0; K = {k: np.asarray(LOW[k], float) * (1 - u) + np.asarray(UP[k], float) * u for k in UP}; K['tw'] += 3 * math.sin(t * 3); tp(T, K, t, (.9, .5, .25), .35 + 1.2 * math.exp(-t * 6) + .9 * max(0, 1 - abs(t - UPT - .2) / .3), curl=(70, 88), thumb=(40, 60)); on_ = t > HIT
        for o in parts(): o.hide_render = not on_
        z = sm(F0 - .55, F2 + .4, t)
        for k, (a, e, d, q, ph, _) in enumerate(L): s = t - T_ON[k]; ar, er = math.radians(a), math.radians(e); dr = d + 40 * max(0, 1 - s / .22) ** 2; hd.put(k, c0 + A3(math.sin(ar) * math.cos(er), math.cos(ar) * math.cos(er), math.sin(er)) * dr + A3(0, 0, .8 * math.sin(t * 2.3 + ph * 6)), yaw=-a * .8 + 10 * math.sin(ph * 9), tilt=8 + 6 * math.sin(ph * 5), show=s >= 0)
        look(cam_(), lerp((2.0 - .5 * t, -21 + .6 * t, -2.4), c0, z), lerp((.1, 0, 3.4 + 1.6 * u), (0, 0, 21.5), z), 32 - 7.5 * z, roll=(-2 + 1.2 * t) * (1 - z)); fl = any(0 <= t - f < .12 for f in (HIT, UPT + .2, F0, F1, F2)); sun('key', (-.75, -.65, .30) if not fl else (-.2, -.5, .9)); sun('rim', (.85, .45, .15)); sun('fill', (.5, -1, -.3)); Q = shoot(g.S); bg = sky(t); sd = i // 2
        if on_: x = proj(T.B.J['spine05'][0]); bg = glowat(bg, x[0], x[1] - H_ * .12, W2 * .5, '#4a9aff', .30 + (.4 if fl else 0))
        for f, xs in ((F0, (.12, .88)), (F1, (.25, .74)), (F2, (.06, .5, .95))):
            if 0 <= t - f < .30:
                for j, xx in enumerate(xs): bg = bolt(bg, (W2 * (xx + .06), -40), (W2 * xx, H_ * (.42 + .1 * j)), sd * 3 + j, 30, amt=1 - (t - f) / .34)
        if t < HIT + .30: bg = bolt(bg, (W2 * .62, -60), (W2 * .47, H_ * .80), sd, 60 if t < HIT + .08 else 34, amt=1 if t < HIT + .1 else 1 - (t - HIT - .1) / .24)
        far_ = np.clip((Q['z'] - 90) / 260, 0, 1)[..., None] * Q['a'][..., None] * .55; im = ink(Q, bg, i, PT); im = im * (1 - far_) + rgb('#3a78d0') * far_
        if t > UPT + .16: hp = proj((T.grip('R') @ np.array((0, 0, 4.6, 1)))[:3]); rs2 = np.random.RandomState(sd); im = bolt(im, (hp[0] + 160 * math.sin(sd), -40), hp[:2], 50 + sd, 26 if t < UPT + .4 else 15, amt=1 if t < UPT + .4 or sd % 3 else .3); [(im := bolt(im, hp[:2], hp[:2] + rs2.uniform(120, 300) * g.u * np.array((math.cos(a), math.sin(a))), sd * 7 + k, 8, branch=1, jag=.26)) for k, a in enumerate(rs2.uniform(0, 6.28, 2))]
        if on_ and t < HIT + .42: q = t - HIT; im = burst(im, W2 * .47, H_ * .83, W2 * (.10 + .62 * eout(q / .30)), [(1.0, '#dff1ff'), (.6, '#ffffff')], 17, sd, lw=7) if q < .10 else im; im = ring(im, W2 * .47, H_ * .82, W2 * (.15 + 1.9 * q), '#bfe6ff', 16 * (1 - q / .42))
        if HIT <= t < HIT + .045 or UPT + .20 <= t < UPT + .24: im = negative(im)
        for f in (F0, F1, F2): im = flash(im, .55 * (1 - (t - f) / .10), '#eaf6ff') if 0 <= t - f < .10 else im
        return im
    def cam(t): k = 2.4 * math.exp(-max(0, t - HIT) * 7) * (t > HIT) + sum(1.3 * math.exp(-(t - f) * 9) * (t >= f) for f in (UPT + .2, F0, F1, F2)); return dict(zoom=1.0 + .012 * t + .02 * min(1, k), dx=.010 * k * math.sin(t * 95), dy=.012 * k * math.cos(t * 83), rot=.4 * k * math.sin(t * 61))
    return dict(n=112, pic=pic, cam=cam)
def ring(im, x, y, r, col, lw, flat=.32):
    if lw < 1: return im
    h, w = im.shape[:2]; m = np.zeros((h, w), np.uint8); cv2.ellipse(m, (int(x * 8), int(y * 8)), (int(r * 8), int(r * flat * 8)), 0, 0, 360, 255, max(1, int(lw * w / 1080)), cv2.LINE_AA, 3); return over(im, m, col, .9)
# ================================================================ the wall
def blocks(x0, x1, z0, z1, y=0.0, bh=17.0, bl=(26, 46), seed=1, hole=None, cols=('#6f6a7c', '#5f5a70', '#7d7788', '#57526a'), dep=(9, 4.5)):
    """old stones, row on row"""
    rs = np.random.RandomState(seed); C, D_, K = [], [], []; z = z0; r = 0
    while z < z1:
        x = x0 - rs.uniform(0, 30)
        while x < x1:
            L = rs.uniform(*bl); c = A3(x + L / 2, y + rs.uniform(-dep[1], dep[1]), z + bh / 2)
            if hole is None or not hole(c[0], c[2]): C.append(c); D_.append((L / 2 - .55, dep[0], bh / 2 - .5)); K.append(rgb(cols[rs.randint(len(cols))]) * rs.uniform(.82, 1.18))
            x += L
        z += bh; r += 1
    b = Bag(); V, F = boxes(C, D_); b.add((V, F), np.repeat(np.clip(np.array(K), 0, 1), 8, 0)); return b
def battle(b, x0, x1, z, y=0.0, s=1.0): xs = np.arange(x0, x1, 40.0 * s); b.add(boxes(np.stack([xs, xs * 0 + y - 4, xs * 0 + z + 13 * s], 1), np.tile((12.5 * s, 13, 13 * s), (len(xs), 1))), '#6a6578'); b.add(boxes([((x0 + x1) / 2, y - 6, z - 2)], [((x1 - x0) / 2, 15, 4)]), '#847e92'); return b
def tower(b, x, r, z1, y=0.0, seed=2):
    rs = np.random.RandomState(seed); C = []
    for z in np.arange(-20, z1, 17.0):
        n = 14; of = rs.uniform(0, .4)
        for k in range(n):
            a0, a1 = [of + (k + q) * 2 * math.pi / n for q in (.02, .98)]; q = np.array([[(r_ * math.cos(a), r_ * math.sin(a), z_) for a, r_ in ((a0, r - 8), (a0, r + e), (a1, r + e), (a1, r - 8))] for e in (rs.uniform(-1.5, 2.5),) for z_ in (z + .5, z + 16.5)]).reshape(-1, 3) + (x, y, 0); F = np.array([(0, 1, 2, 3), (7, 6, 5, 4), (1, 5, 6, 2), (0, 4, 5, 1), (2, 6, 7, 3), (3, 7, 4, 0)]); b.add((q, F), rgb(('#6f6a7c', '#5f5a70', '#7d7788')[rs.randint(3)]) * rs.uniform(.85, 1.15))
    n = 9; a = np.arange(n) * 2 * math.pi / n; b.add(boxes(np.stack([x + (r + 3) * np.cos(a), y + (r + 3) * np.sin(a), a * 0 + z1 + 16], 1), np.tile((8, 8, 14), (n, 1))), '#6a6578'); return b
def nightmoon(H_, W2, mx=.72, my=.17, mr=.13, top='#070a22', bot='#2a3f86', moon='#f6edc8', seed=9):
    k = ('nm', H_, W2, mx, my, mr, seed)
    if k not in _b: im = rays(grad(H_, W2, top, bot, 1.1), mx, my, '#1c2c6a', 22, seed, amt=.35); m = circle(H_, W2, mx * W2, my * H_, mr * W2); im = glowat(im, mx * W2, my * H_, mr * W2 * 2.2, '#8fa8ff', .55); im = over(im, cv2.dilate(m, np.ones((5, 5), np.uint8)), '#0b0d22'); im = over(im, m, moon); [(im := over(im, cv2.min(m, circle(H_, W2, (mx + x) * W2, my * H_ + y * W2, r * W2)), '#dccf9c')) for x, y, r in ((-.04, -.03, .030), (.045, .02, .022), (-.01, .06, .018), (.05, -.06, .014))]; _b[k] = im
    return _b[k].copy()
PW = dict(rim='#8fb4ff', shade='#35407e', dark='#0e1230', hatch=.24, black=.07, lines=.85)
def W07(w, h):
    begin(w, h); H_, W2 = g.h, g.w; EX, EZ, ER = 104.0, 348.0, 60.0; OPEN = 1.95; CARD = 4.47; inn = lambda x, z: min(((abs(x) - EX) / 84) ** 2 + ((z - EZ) / 57) ** 2, 9) < 1
    b = blocks(-420, 420, -20, 690, seed=3, hole=inn); battle(b, -420, 430, 694); tower(b, -330, 74, 770, -10, 4); tower(b, 330, 74, 770, -10, 5); b.add(boxes([(0, 92, 330)], [(400, 3, 330)]), '#17131f'); b.obj('wall', auto=30)
    rs = np.random.RandomState(6); bb = Bag()                                                               # heavy stones above the eyes: the inner end is higher, so it looks sad
    for sd in (-1, 1):
        for k in range(6): u = k / 5; x = sd * (30 + 158 * u); z = EZ + 92 - 34 * u ** 1.5 + 5 * math.sin(k * 2); V, F = superbox(19, 17, 13 + 2 * math.sin(k * 3), 5, 20, 12, .02, k); R_ = turn((0, 1, 0), sd * (10 + 14 * u)); bb.add((V @ R_.T + (x, -9 - 6 * math.sin(u * 3.1), z), F), rgb('#8a8496') * rs.uniform(.85, 1.1))
        for k in range(5): u = k / 4; V, F = superbox(17, 13, 8, 5, 18, 10, .02, k + 9); bb.add((V @ turn((0, 1, 0), sd * (-10 + 20 * u)).T + (sd * (42 + 126 * u), -5, EZ - 64 - 9 * math.sin(u * 3.1)), F), rgb('#7a7488') * rs.uniform(.85, 1.1))
    brow = bb.obj('brow', auto=45); bV = bb.V.copy(); v, f = __import__('world').ico(5); an = np.arccos(np.clip(-v[:, 1], -1, 1)); C = np.tile(rgb('#e9e2cf'), (len(v), 1)); E_ = np.full(len(v), .0); ir = (an < .52); C[ir] = rgb('#f2a531'); C[(an < .52) & (an > .44)] = rgb('#7a3a10'); st_ = ir & (np.sin(np.arctan2(v[:, 2], v[:, 0]) * 19) > .5) & (an > .27) & (an < .44); C[st_] = rgb('#ffd968'); C[an < .235] = rgb('#120b12'); E_[(an < .44) & (an > .235)] = .72; eyes = []
    for sd in (-1, 1): o = mesh(f'eye{sd}', v * ER, f, col=C, emi=E_); eyes.append((o, A3(sd * EX, 26, EZ)))
    lids = []
    for sd in (-1, 1):
        for up_ in (1, -1):
            lb = Bag(); rr = np.random.RandomState(20 + sd + 3 * up_); n_e = 5
            for r in range(n_e):
                e0, e1 = [math.radians(92 / n_e * (r + q)) * up_ for q in (.03, .97)]; nc = 9; of = (r % 2) * .5
                for c in range(-1, nc + 1):
                    a0, a1 = [math.radians(-88 + 176 / nc * (c + of + q)) for q in (.03, .97)]; q1, q2 = ER + 2.5, ER + 10 + rr.uniform(-1.6, 2.2); P = [(q * math.cos(e) * math.sin(a), -q * math.cos(e) * math.cos(a), q * math.sin(e)) for q in (q1, q2) for e in (e0, e1) for a in (a0, a1)]; lb.add((np.array(P), np.array([(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])), rgb(('#7f798c', '#6d6780', '#8a8496')[rr.randint(3)]) * rr.uniform(.88, 1.12))
            lids.append((lb.obj(f'lid{sd}{up_}', auto=30), A3(sd * EX, 26, EZ), up_))
    peb = [(mesh(f'p{k}', *rock(k + 60, rs.uniform(2.0, 6.5)), col=rgb('#8a8496') * rs.uniform(.7, 1.1), auto=35), A3(rs.choice((-1, 1)) * (EX + rs.uniform(-75, 75)), rs.uniform(-40, -14), EZ + rs.uniform(10, 80)), rs.uniform(0, .55), nrm(rs.normal(0, 1, 3)), rs.uniform(-7, 7)) for k in range(46)]
    def pic(i, t):
        s = t - OPEN; op = back(s / .42, 1.4) if s > 0 else 0.0; shut = max(math.exp(-((t - 3.77) / .055) ** 2), 0); op = op * (1 - shut); tre = .6 * math.exp(-max(0, s) * 3) * (s > -.35)
        for o, c, up_ in lids: a = math.radians((-62 if up_ > 0 else 30) * op); o.matrix_world = Matrix.Translation(Vector(c)) @ Matrix.Rotation(a, 4, 'X')
        gx = kf(t, [(OPEN, 0), (2.55, 0), (2.72, -26), (3.15, -26), (3.32, 22), (3.70, 22), (3.84, 0), (9, 0)]); gz = kf(t, [(OPEN, 6), (3.70, 4), (3.84, -9), (9, -9)])
        for o, c in eyes: o.matrix_world = Matrix.Translation(Vector(c)) @ Matrix.Rotation(math.radians(float(gx)), 4, 'Z') @ Matrix.Rotation(math.radians(float(gz)), 4, 'X')
        move(brow, bV + np.array((0, 0, 1.0)) * 11 * max(0, op) * (1 - .4 * np.abs(bV[:, :1]) / 190) * (bV[:, 2:] > EZ))
        for o, p, d, ax, sp in peb: q = max(0, s + .12 - d); o.hide_render = q <= 0; o.matrix_world = Matrix.Translation(Vector(p + A3(0, -26 * q, -150 * q * q))) @ Matrix.Rotation(sp * q, 4, Vector(ax))
        z = sm(0, 1.7, t); look(cam_(), (lerp(90, 14, z) - 3 * t, lerp(-1180, -640, z) + 18 * max(0, t - 1.7), lerp(150, 250, z)), (0, 0, lerp(400, 338, z) - 26 * sm(CARD - .3, CARD + .2, t)), 30, roll=lerp(-5, -1.5, z)); sun('key', (.55, -.66, .52)); sun('rim', (-.85, .35, .25)); sun('fill', (.2, -1, -.4)); Q = shoot(g.S); bg = nightmoon(H_, W2, .80, .10, .11); im = ink(Q, bg, i, PW); im = fog(im, Q, 1100, 2600, '#2a3f86', 1.0, .6)
        X, Y = grid(H_, W2); zf = sm(.62, 1.02, Y / H_)[..., None] * (1 - .75 * z); n_ = (.65 + .35 * noise(H_, W2, 260 * g.u, 5, 3))[..., None]; im = im * (1 - zf * n_) + rgb('#8fa6e8') * zf * n_
        if s > 0:
            pu = cv2.GaussianBlur(((Q['col'].max(-1) < .085) & (Q['a'] > .5) & (Q['z'] < 1200)).astype(np.float32), (0, 0), 1.0)[..., None]; im0 = im.copy()
            for o, c in eyes: x = proj(c + A3(0, -ER, 0)); im = glowat(im, x[0], x[1], W2 * .20, '#ffb03a', .30 * float(np.clip(op, 0, 1)))
            im = im * (1 - pu) + np.minimum(im0, .05) * pu
            for o, c in eyes:
                if op > .7: d = np.array(o.matrix_world)[:3, :3] @ A3(0, -1, 0); x = proj(c + d * ER + A3(-13, -4, 13)); r_ = abs(proj(c + A3(0, -ER, 10))[1] - proj(c + A3(0, -ER, 0))[1]) / 10; m = circle(H_, W2, x[0], x[1], 9.5 * r_); im = over(im, m, '#ffffff'); im = over(im, circle(H_, W2, x[0] + 24 * r_, x[1] + 26 * r_, 4.5 * r_), '#ffffff', .85)
            for k in range(16): a = k * 2.4; q = s * (.8 + .5 * math.sin(k)); x = proj(A3((-1, 1)[k % 2] * (EX + 70 * math.cos(a)), -30, EZ + 48 * math.sin(a))); im = puff(im, x[0], x[1] + 90 * g.u * q * q, (26 + 95 * eout(q / .9)) * g.u, '#b9b2c4', .42 * max(0, 1 - s / 1.0))
        return im
    def cam(t): s = t - OPEN; k = 1.0 * sm(-.35, 0, s) * math.exp(-max(0, s) * 3.2) + 1.6 * math.exp(-max(0, t - CARD) * 10) * (t >= CARD); return dict(zoom=1.0 + .010 * t, dx=.009 * k * math.sin(t * 95), dy=.010 * k * math.cos(t * 83), rot=.3 * k * math.sin(t * 61))
    def post(im, i, t):
        h_, w_ = im.shape[:2]
        if t >= CARD: im = LT.slam(im, words('THE THING', 205, w_, fill='#ffb62e', low='#e2661a', shadow='#4a1c0c'), t - CARD, w_ * .47, h_ * .735, rot=3); im = LT.slam(im, words2('THE WALL IS', 80, w_), t - CARD - .02, w_ * .34, h_ * .655, rot=3, big=2.0, shake=6, flash=False)
        return im
    return dict(n=140, pic=pic, cam=cam, post=post)
def puff(im, x, y, r, col, a):
    if a <= .01 or r < 2: return im
    h, w = im.shape[:2]; x0, x1, y0, y1 = [int(v) for v in (max(0, x - r * 1.3), min(w, x + r * 1.3), max(0, y - r * 1.3), min(h, y + r * 1.3))]
    if x1 - x0 < 3 or y1 - y0 < 3: return im
    Y, X = np.mgrid[y0:y1, x0:x1].astype(np.float32); q = np.hypot(X - x, Y - y) / r; m = (sm(1.0, .86, q) * a)[..., None]; hi = (sm(.72, .60, np.hypot(X - x + r * .2, Y - y + r * .25) / r) * a * .6)[..., None]; o = im[y0:y1, x0:x1]; o = o * (1 - m) + rgb(col) * m; im[y0:y1, x0:x1] = o * (1 - hi) + np.clip(rgb(col) * 1.25, 0, 1) * hi; return im
# ================================================================ W06: behind it
class Zed:
    """a zombie: thin green body in torn clothes, wild hair, glowing eyes. Kid safe: no blood, no wounds"""
    def __init__(s, seed, woman=False):
        rs = np.random.RandomState(seed); B = s.B = Body(**(dict(flean=1.0) if woman else dict(lean=1.0)), eyebrows_left_down=.9, eyebrows_right_down=.9, mouth_open=.75, eye_left_opened_up=1.0, eye_right_opened_up=1.0, cheek_bones=.9); V = B.rest; n = len(V); arm_ = B.w('upperarm', 'lowerarm', 'wrist', 'finger', 'metacarpal'); hd = B.w('head', 'jaw', 'neck', 'oris', 'levator', 'special', 'risorius', 'tongue', 'eye', 'temporalis', 'orbicularis'); z = V[:, 2]; J = lambda b_: B.R.h[B.R.i[b_]]; zh, kn, nk = J('upperleg01.L')[2] + 1.0, J('lowerleg01.L')[2], J('neck01')[2]; w_ = np.sin(V @ rs.normal(0, 1, 3) * 3.1) + .7 * np.sin(V @ rs.normal(0, 1, 3) * 6.3) + .5 * np.sin(V @ rs.normal(0, 1, 3) * 11)
        skin = rgb(('#9dc088', '#86b09a', '#a9b87a')[seed % 3]); C = np.tile(skin, (n, 1)) * (1 + .06 * w_[:, None]); el = np.abs(V[:, 0]) > np.abs(J('lowerarm01.L')[0]) - 1.2; sh = (z > zh) & (z < nk + .1) & (hd < .4) & ~(el & (arm_ > .5)) & (w_ > -1.05); tr = (z <= zh) & (z > kn - 2.2 + .5 * w_) & (arm_ < .3) & (w_ > -1.3); C[sh] = rgb(('#5c4a6a', '#6a3f45', '#3f5a6a')[seed % 3]) * 1.15; C[tr] = rgb(('#39435a', '#4a3d33', '#343848')[seed % 3]) * 1.15; s.o = B.obj(f'zed{seed}', np.clip(C, 0, 1)); e = Bag(); s.eu = []
        for q_ in B.eye: f = B.M.f[np.isin(B.M.f, q_).all(1)]; u, F = HU.compact(B.V0, f); s.eu.append(u); e.add((B.V0[u], F), '#eaff8a', 1.4)
        s.eyes = e.obj(f'zeye{seed}'); hv = V[B.w('head') > .6]; top = hv[:, 2].max(); cen = np.array([0, hv[:, 1].mean() + .12, top - 1.05]); hh_ = hv - cen; hn = np.linalg.norm(hh_, axis=1); R, D, L, T = [], [], [], []
        for i in range(700):
            d = nrm(rs.normal(0, 1, 3)); q_ = hv[np.argmax(hh_ @ d / hn)]; d = nrm(q_ - cen)
            if d[2] < .15 or (-d[1] > .30 and d[2] < .66) or any(np.linalg.norm(q_ - w1) < .34 for w1 in R): continue
            R.append(q_ - d * .05); D.append(d * (.8, .6, .8) + rs.normal(0, .25, 3)); L.append(rs.uniform(1.0, 2.6) if woman else rs.uniform(.4, .9)); T.append(rs.uniform(.12, .24))
        s.H = locks(np.array(R), np.array(D), np.array(L), np.array(T), bend=(0, .1, -1.1), seed=seed, n=7, curl=.3, flat=.4); VV, FF = lockmesh(s.H[0], s.H[1], s.H[2], s.H[4], s.H[5], np.array((0, .1, 1.0))); s.hair = mesh(f'zhair{seed}', VV, FF, col=rgb(('#2a2a30', '#4a4038', '#6a6a62')[seed % 3]), emi=.012)
    def pose(s, K, lean=0.0, **k):
        B = s.B; G = HU.rot(lean, 0, 0); V = B.pose({b: G @ np.asarray(v, float) if not b.startswith(('upperleg', 'lowerleg', 'foot', 'toe')) else np.asarray(v, float) for b, v in K.items()}, root=G, **k); o = np.array((B.J['spine05'][0][0], B.J['spine05'][0][1], V[:, 2].min())); move(s.o, V - o); s.ey = [B.X[u].mean(0) - o for u in s.eu]; move(s.eyes, B.X[np.concatenate(s.eu)] - o); P, ss, r, ph, fl_, kk = s.H; A = B.R.A[B.R.i['head']]; q_ = (P.reshape(-1, 3) @ A[:, :3].T + A[:, 3]).reshape(P.shape); move(s.hair, lockmesh(q_ - o, ss, r, fl_, kk, A[:, :3] @ np.array((0, .1, 1.0)))[0]); return s
LG1 = {**leg('L', (.18, -.45, -1), (.05, .25, -1)), **leg('R', (-.20, .30, -1), (-.10, .55, -1))}; LG2 = {**leg('L', (.24, .30, -1), (.12, .55, -1)), **leg('R', (-.15, -.40, -1), (-.05, .20, -1))}
ZP = [{**arm('R', (-.35, -.80, .30), (-.05, -.85, .60), (0, -.6, -.5)), **arm('L', (.35, -.90, .05), (.05, -1, .25), (.05, -.6, -.6)), **LG1}, {**arm('R', (-.55, -.45, .75), (-.15, -.50, 1), (0, -.7, .3)), **arm('L', (.45, -.20, -.95), (.20, -.55, -.7), (.1, -.3, -1)), **LG2}, {**arm('R', (-.50, .05, -1), (-.30, -.35, -.9), (-.1, -.2, -1)), **arm('L', (.55, -.60, .60), (.15, -.70, .85), (0, -.8, .1)), **LG1}, {**arm('R', (-.70, -.55, .10), (-.10, -.80, .60), (.1, -.6, -.6)), **arm('L', (.75, -.45, .20), (.20, -.80, .55), (0, -.5, -.8)), **LG2}]
def W06(w, h):
    begin(w, h); H_, W2 = g.h, g.w; Z = [Zed(1), Zed(2, True), Zed(3)]; var, EY = [], []
    for j in range(8): F = Z[j % 3]; F.pose(ZP[j % 4], 14 + 5 * (j % 3), curl=(42 + 8 * (j % 3), 34), thumb=(15, 20), spread=(13, 12), rot={'spine03': (6, 0, 7 - 4 * (j % 4)), 'neck01': (-16, 5 * (j % 3 - 1), 0), 'head': (-24 - 4 * (j % 2), 13 * (j % 3 - 1), 8 - 5 * (j % 4))}); var.append(snap([F.o, F.eyes, F.hair])); EY.append(np.array(F.ey))
    for F in Z: [setattr(o, 'hide_render', True) for o in (F.o, F.eyes, F.hair)]
    rs = np.random.RandomState(4); P = [(-7.6, -5, 0, 0.), (7.4, -9, 1, 1.), (.6, 6, 6, 2.)]; cz = 27.0
    for tr in range(9000):
        y = 8 + 430 * rs.rand() ** 1.6; x = rs.uniform(-1, 1) * (13 + .46 * (y + 34)); 
        if all(math.hypot(x - p[0], (y - p[1]) * .8) > 7.6 for p in P): P.append((x, y, rs.randint(8), rs.uniform(0, 6)))
        if len(P) > 170: break
    hd = Herd(var, [int(p[2]) for p in P]); b = blocks(-800, 800, -20, 470, 560, 26, (40, 70), 5); battle(b, -800, 800, 474, 560, 1.7); b.obj('wall', auto=30); V, F = boxes([(0, 300, -1)], [(900, 620, 1)]); mesh('ground', V, F, col=rgb('#4a5570')); LIGHT = .93
    def pic(i, t):
        sd = i // 2; M = []
        for k, (x, y, j, ph) in enumerate(P):
            st = t * 5.5 + ph * 3; p = A3(x + .6 * math.sin(st), y - 5.5 * t, .25 * abs(math.sin(st))); yw = -math.degrees(math.atan2(x, y + 60)) * .8 + 6 * math.sin(st * .7); rl = 5.0 * math.sin(st); hd.put(k, p, yaw=yw, roll=rl); m = np.array(hd.it[k][0].matrix_world if False else Matrix.Translation(Vector(p)) @ Matrix.Rotation(math.radians(yw), 4, 'Z') @ Matrix.Rotation(math.radians(rl), 4, 'Y')); M.append(EY[int(j)] @ m[:3, :3].T + m[:3, 3])
        look(cam_(), (0, -37 - 2 * t, cz), (0, 60, -9 + 3 * t), 25, roll=5 - 3 * t); lit = t >= LIGHT; fl = 0 <= t - LIGHT < .13 or 0 <= t - LIGHT - .50 < .09; sun('key', (.30, .74, .58)); sun('rim', (-.75, .6, .35)); sun('fill', (0, -1, .5)); Q = shoot(g.S); bg = nightmoon(H_, W2, .74, .10, .12, '#04120f', '#1f6a5a', '#eaf2b8', 4)
        if fl or (lit and t - LIGHT < .30): bg = bolt(bg, (W2 * .22, -40), (W2 * .34, H_ * .16), 7 + sd, 34, '#ffffff', '#9affc0', 3)
        im = ink(Q, bg, i, dict(rim='#b4ffce', shade='#2f7a6a', dark='#0a2420', black=.05, hatch=.16, lit=.30, half=.08)); im = fog(im, Q, 70, 620, '#2f8a74', .75, .80, .0); fr = np.clip((Q['f'] - .25) * 1.1, 0, 1)[..., None] * Q['a'][..., None] * (1.0 if fl else .72); im = im + (Q['col'] * np.array((.75, 1.0, .85), np.float32) - im) * fr * np.clip(1 - Q['z'] / 200, 0, 1)[..., None]; X, Y = grid(H_, W2)
        zf = (sm(.30, .52, Y / H_) * (1 - sm(.52, .72, Y / H_)) * (.6 + .4 * noise(H_, W2, 240 * g.u, 5, 3)) * .60)[..., None]; im = im * (1 - zf) + rgb('#6ad0ac') * zf; zf = (sm(.62, 1.0, Y / H_) * (.55 + .45 * noise(H_, W2, 200 * g.u, 9, 3)) * .45)[..., None]; im = im * (1 - zf) + rgb('#4fae92') * zf
        if not lit: im = im * (.10 + .12 * sm(0, LIGHT, t))
        m1 = np.zeros((H_, W2), np.uint8); vm = np.linalg.inv(np.array(cam_().matrix_world)); f_ = cam_().data.lens / 24 * W2; on_ = sm(.04, .46, t)
        for k, e in enumerate(M):
            if P[k][3] / 6.3 > on_ * 1.05 and not lit: continue
            for p in e:
                q_ = vm[:3, :3] @ p + vm[:3, 3]
                if q_[2] > -4: continue
                x, y = W2 / 2 + f_ * q_[0] / -q_[2], H_ / 2 - f_ * q_[1] / -q_[2]; xi, yi = int(x), int(y)
                if 0 <= xi < W2 and 0 <= yi < H_ and Q['z'][yi, xi] > -q_[2] - 2.2: cv2.circle(m1, (int(x * 8), int(y * 8)), int(max(1.6 * g.u, .30 * f_ / -q_[2]) * 8), 255, -1, cv2.LINE_AA, 3)
        s_ = cv2.resize(m1, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA).astype(np.float32) / 255; gl = cv2.resize(cv2.GaussianBlur(s_, (0, 0), 2.6 * g.u) * 1.7 + cv2.GaussianBlur(s_, (0, 0), 9 * g.u) * 2.2, (W2, H_)); im = 1 - (1 - np.clip(im, 0, 1)) * (1 - np.clip(gl[..., None] * rgb('#c8ff4a'), 0, 1)); im = over(im, m1, '#fbffd8')
        if fl: im = flash(im, .22, '#d8ffe8')
        return im
    def cam(t): k = 1.8 * math.exp(-max(0, t - LIGHT) * 7) * (t >= LIGHT); return dict(zoom=1.0 + .035 * t, dx=.009 * k * math.sin(t * 95), dy=.010 * k * math.cos(t * 83))
    return dict(n=66, pic=pic, cam=cam)
# ================================================================ W05: never say no
STAND = {**arm('R', (-.75, -.35, .55), (-.25, -.35, 1), (-.1, -.2, 1)), **arm('L', (.55, .1, -1), (.55, -.45, .25), (-.3, -.6, .1)), **leg('L', (.28, -.05, -1), (.05, .08, -1)), **leg('R', (-.28, .05, -1), (-.05, .10, -1))}
FALL = {**arm('R', (-.8, -.5, .6), (-.5, -.4, 1), (-.4, -.3, 1)), **arm('L', (.9, -.3, .5), (.6, -.5, .9), (.5, -.3, 1)), **leg('L', (.6, -.6, -.7), (.3, .3, -1)), **leg('R', (-.5, .2, -1), (-.3, .9, -.5))}
def W05(w, h):
    begin(w, h); H_, W2 = g.h, g.w; J = Folk('jan', False, '#2f8fd8', '#ffc72e', '#ffd24a'); NO = 1.45; ZAP = 2.16; CUT = 2.46; A_, B_ = [], []
    b = Bag(); n = 15
    for k in range(n): b.add(boxes([(0, 40 + 11 * k + 200, 5 * k + 2.5)], [(150 - 5.2 * k, 200, 2.5)]), rgb('#4d5a52') * (1.12 if k % 2 else .92))
    z0 = 5 * n; y0 = 40 + 11 * n + 30
    b.add(boxes([(0, y0 + 20, z0 + 16), (0, y0 + 46, z0 + 95), (-38, y0 + 14, z0 + 30), (38, y0 + 14, z0 + 30)], [(34, 26, 16), (40, 9, 95), (8, 30, 30), (8, 30, 30)]), '#5a6a60'); b.add(boxes([(0, y0 + 14, z0 + 33)], [(29, 22, 2)]), '#2b7a45')
    for k in range(-3, 4): b.add(tube([(k * 13, y0 + 46, z0 + 186), (k * 15, y0 + 46, z0 + 225 + 40 * math.cos(k * .5))], [7, .4], 6), '#6c7d72')
    for sd in (-1, 1):
        for q in range(5): x, y = sd * 128, 10 + 95 * q; b.add(tube([(x, y, -2), (x, y, 330)], 19, 12), rgb('#46524b') * (1.1 - .05 * q)); [b.add(tube([(x, y, z), (x, y, z + 9)], 25, 12), '#66776c') for z in (-2, 120, 300)]
        b.add(tube([(sd * 62, 34, 0), (sd * 62, 34, 26)], [5, 9], 10), '#66776c'); b.add(tube([(sd * 62, 34, 26), (sd * 62, 34, 36)], [9, 17], 12), '#8a9a8e')
    b.add(boxes([(0, 300, -2)], [(420, 520, 2)]), '#39443e'); yy = np.arange(-200, 40, 24.0); b.add(boxes(np.stack([yy * 0, yy, yy * 0 + .1], 1), np.tile((26, 11, .4), (len(yy), 1))), '#2b7a45'); A_.append(b.obj('hall', auto=35))
    b = blocks(-260, 260, 380, 690, 0, 17, seed=8); battle(b, -270, 270, 694); tower(b, -210, 60, 760, 0, 4); B_.append(b.obj('wall', auto=30))
    def pic(i, t):
        sd = i // 2
        if t < CUT:
            [setattr(o, 'hide_render', False) for o in A_]; [setattr(o, 'hide_render', True) for o in B_]; u = back((t - NO + .22) / .20, 1.8) if t > NO - .22 else 0; K = {k: np.asarray(STAND[k], float) for k in STAND}; idle = {**arm('R', (-.42, .05, -1), (-.15, -.20, -1), (-.1, -.2, -1))}; K = {k: (np.asarray(idle[k], float) * (1 - u) + K[k] * u if k in idle else K[k]) for k in K}; sh = 22 * math.sin((t - NO) * 17) * math.exp(-max(0, t - NO) * 3) * (t > NO - .1)
            J.pose(K, t, at=(-4.0, -34, 0), size=1.0, curl=(80 if t > NO - .3 else 30, 35), thumb=(50, 20), rot={'neck01': (-6, 0, sh * .4), 'head': (-12, 0, sh * .6)}); z = sm(0, CUT, t); look(cam_(), (7.5 - 2 * z, -70 + 7 * z, 7.0), (1.5, 100, 74 - 10 * z), 24, roll=3 - 2 * t); sun('key', (.35, .55, .75) if t < ZAP else (0, .8, .5)); sun('rim', (.2, .9, .35)); sun('fill', (-.3, -1, .2)); Q = shoot(g.S); q = proj((0, y0 + 60, z0 + 120)); k = ('hall', H_)
            if k not in _b: _b[k] = rays(grad(H_, W2, '#04120c', '#0f5a34', 1.0), .5, .33, '#2fbf6a', 30, 6, amt=.55)
            bg = glowat(_b[k].copy(), q[0], q[1], W2 * .42, '#7dff9a', .85 + .15 * math.sin(t * 9)); im = ink(Q, bg, i, dict(rim='#7dffa0', shade='#1f6a4a', dark='#04170f', light='#eaffe0', black=.07)); im = fog(im, Q, 160, 640, '#1f8a52', 1.0, .55)
            for sx in (-1, 1): x = proj((sx * 62, 34, 38)); im = flame(im, x[0], x[1], 64 * g.u * 1.5, sd + sx, ('#0f7a3a', '#4dff7a', '#eaffd8'))
            if t > ZAP: x = proj((-4.0, -34, 9)); im = bolt(im, q[:2], x[:2], sd * 5, 60, '#ffffff', '#4dff7a', 4); im = bolt(im, q[:2] + (40, 0), x[:2], sd * 5 + 2, 26, '#eaffd8', '#4dff7a', 2); im = negative(im) if ZAP <= t < ZAP + .045 else flash(im, min(.95, .25 + 2.6 * (t - ZAP)), '#d8ffe0')
            _b['say'] = proj((-4.0, -34, 17.5)); return im
        s = t - CUT; [setattr(o, 'hide_render', True) for o in A_]; [setattr(o, 'hide_render', False) for o in B_]; D = 1.55; q = s / D; p = A3(-34 + 40 * q, 70 - 345 * q, 728 + 165 * q - 222 * q * q); G = turn((1, .25, .1), 60 + 330 * q) @ turn((0, 0, 1), 30); K = {k: G @ np.asarray(v_, float) for k, v_ in FALL.items()}; w1 = .25 * math.sin(s * 26); K['upperarm01.R'] = K.get('upperarm01.R', np.zeros(3))
        J.pose(K, t, at=p, size=2.3, root=G, curl=(12, 12), thumb=(5, 5), spread=(16, 16), rot={'head': (-10, 0, 14 * math.sin(s * 14))}); look(cam_(), (26, -312 + 6 * s, 694 - 8 * s), (-8 + 12 * q, 0, 752 - 22 * q), 26, roll=-7 + 5 * s); sun('key', (.55, -.62, .55)); sun('rim', (-.85, .35, .25)); sun('fill', (.2, -1, -.4)); Q = shoot(g.S); bg = nightmoon(H_, W2, .66, .22, .20, '#070a22', '#33509a'); im = ink(Q, bg, i, PW); im = speed(im, .5, .40, i, 34, '#cfe0ff', .55, .34); x = proj(p + A3(0, 0, 8)); _b['x'] = (x[0] / W2, x[1] / H_); return flash(im, max(0, .8 - s * 7), '#d8ffe0')
    def cam(t): k = 1.8 * math.exp(-max(0, t - NO) * 10) * (t > NO) * .5 + 2.2 * math.exp(-max(0, t - ZAP) * 7) * (t > ZAP); return dict(zoom=1.0 + .015 * t, dx=.009 * k * math.sin(t * 95), dy=.010 * k * math.cos(t * 83))
    def post(im, i, t):
        h_, w_ = im.shape[:2]
        if t < CUT:
            im = topbox(im, 'RULE 2', t - .05)
            if t >= NO: x, y = _b['say'][0] / g.w * w_, _b['say'][1] / g.h * h_; bx, by = x + w_ * .30, y - h_ * .085; m = np.zeros((h_, w_), np.uint8); q = eout((t - NO) / .10); P = np.array([(x + w_ * .055, y - h_ * .004), (bx - w_ * .11, by + h_ * .012), (bx - w_ * .03, by + h_ * .028)]); im = poly(im, P, '#ffffff', 7 * w_ / 1080) if q >= 1 else im; im = LT.slam(im, words2('NO!', 150, w_, '#ffffff'), t - NO, bx, by, rot=-3, big=.3, shake=6, flash=False)
        else: s = t - CUT; im = LT.place(im, words('AAAAAH!', 150, w_, fill='#ffffff', shadow='#2a5ad0'), w_ * (.47 + .02 * math.sin(s * 60)), h_ * (.635 + .03 * s), .50 + .62 * eout(s / .6), rot=8 + 2 * math.sin(s * 47)) if s > .12 else im; k = np.clip((s - 1.42) / .16, 0, 1); im = im * (1 - k) + rgb('#04060f') * k
        return im
    return dict(n=102, pic=pic, cam=cam, post=post)
def flame(im, x, y, r, seed, cols):
    rs = np.random.RandomState(seed + 50); h, w = im.shape[:2]; im = glowat(im, x, y - r, r * 2.6, cols[1], .5)
    for k, c in enumerate(cols):
        s = 1 - .27 * k; n = 5; P = [(x - r * s, y)]
        for j in range(n): u = (j + .5) / n * 2 - 1; hgt = (1.9 - 1.2 * abs(u)) * r * s * rs.uniform(.75, 1.25); P += [(x + (u + rs.uniform(-.1, .1)) * r * s, y - hgt), (x + (u + 1 / n) * r * s, y - hgt * .45)]
        P[-1] = (x + r * s, y); P += [(x + r * .6 * s, y + r * .35 * s), (x - r * .6 * s, y + r * .35 * s)]; m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [(np.array(P) * 8).astype(np.int32)], 255, cv2.LINE_AA, 3); im = over(im, m, c)
    return im
SHOTS = dict(W04=W04, W05=W05, W06=W06, W07=W07)
