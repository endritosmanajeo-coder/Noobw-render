# ---- the dark place under his bed. It is much bigger than it looks from outside.
UO = Vector((0, 200, 0)); SLZ = 8.6                                                          # everything lies far away from the bedroom; the slats are 8.6 high
def U_(x, y, z=0.0): return Vector((UO.x + x, UO.y + y, z))
TOYS = [o for o in D.objects if o.type == 'MESH' and any(q in o.name.lower() for q in ('toy', 'ball', 'rocket', 'block', 'teddy', 'dino', 'ring'))]; print('toys', [o.name for o in TOYS][:30])
def _under():
    m = HM_; old = set(D.objects); K = BD.Kit('ub'); A = lambda sh, mt, x, y, z, **k: K.add(sh, mt, Matrix.Translation(UO) @ BD.T(x, y, z, **k)); rr = np.random.default_rng(5)
    K.add(BD.flat([(-19, -27, 0), (19, -27, 0), (19, 11, 0), (-19, 11, 0)], [(0, 0), (0, 38 / 17), (38 / 17, 38 / 17), (38 / 17, 0)]), m['floor'], Matrix.Translation(UO)); K.add(BD.flat([(-19, -27, 0), (-19, -27, 26), (19, -27, 26), (19, -27, 0)], [(0, 0), (0, 26), (38, 26), (38, 0)]), m['wall'], Matrix.Translation(UO)); A(BD.rbox(38, .3, 1.6, .05, 2), m['cream'], 0, -26.8, .8)
    for sx in (-1, 1): K.add(BD.flat([(sx * 19, -27, 0), (sx * 19, 11, 0), (sx * 19, 11, 26), (sx * 19, -27, 26)][::-sx], [(0, 0), (0, 38), (26, 38), (26, 0)]), m['wall'], Matrix.Translation(UO))
    for i in range(11): A(BD.rbox(1.45, 18.0, .34, .05, 2), m['oak'], -10.5 + 2.1 * i, 1.0, SLZ + .17, rz=rr.normal(0, .006))                                                                    # slats
    for sx in (-1, 1): A(BD.rbox(.5, 18.6, 2.0, .08, 2), m['wood'], sx * 11.2, 1.0, SLZ + .2); A(BD.rbox(1.3, 1.3, SLZ + 1.2, .18, 3), m['wood'], sx * 10.6, -7.6, (SLZ + 1.2) / 2); A(BD.rbox(1.3, 1.3, SLZ + 1.2, .18, 3), m['wood'], sx * 10.6, 9.4, (SLZ + 1.2) / 2)
    A(BD.rbox(23.0, .5, 2.0, .08, 2), m['wood'], 0, 9.9, SLZ + .2); A(BD.rbox(23.0, .5, 2.2, .10, 2), m['wood'], 0, -8.3, SLZ + .35); K.add(BD.flat([(15, 10.6, 0), (15, 10.6, 14), (-15, 10.6, 14), (-15, 10.6, 0)], [(0, 0), (0, 14), (30, 14), (30, 0)]), m['wall'], Matrix.Translation(UO)); A(BD.rbox(30, .22, 1.5, .05, 2), m['cream'], 0, 10.5, .75)
    o = K.make()
    # the mattress from below, with the weight of somebody who sleeps
    nx, ny = 150, 130; x = np.linspace(-11, 11, nx); y = np.linspace(-8.1, 10, ny); X, Y = np.meshgrid(x, y, indexing='ij'); g = lambda cx, cy, a, b, h, q=0: h * np.exp(-(((X - cx) * math.cos(q) + (Y - cy) * math.sin(q)) / a) ** 2 - ((-(X - cx) * math.sin(q) + (Y - cy) * math.cos(q)) / b) ** 2)
    S = g(.2, 5.2, 1.5, 1.4, 1.5) + g(0, 2.2, 2.6, 2.0, 3.6) + g(-.2, -1.0, 2.1, 2.4, 2.9) + g(-1.5, -3.9, .8, 2.3, 1.1, -.12) + g(1.3, -3.7, .8, 2.3, 1.1, .16) + g(2.9, 1.8, .7, 2.0, .8, .5)
    bd = np.abs(((X + 10.5 + 1.05) % 2.1) - 1.05) / 1.05; gap = np.clip((bd - .70) / .25, 0, 1); gap = gap * gap * (3 - 2 * gap); Z = SLZ + .46 - S * .55 * gap - .10 * gap; Z = np.maximum(Z, SLZ - 2.1)                     # between the slats the mattress comes down
    k2 = BD.Kit('ub_mat'); k2.add(BD.grid(np.stack([X, Y, Z - SLZ], -1)[:, ::-1], uv=(3.2, 3.2)), m['pil1']); mt = k2.make(M=Matrix.Translation(UO + Vector((0, 0, SLZ))))
    # the blanket hangs down at both sides, moonlight comes in below it
    bl = []
    for sx in (-1, 1):
        v = np.linspace(0, 1, 40); u = np.linspace(0, 1, 170); Uu, Vv = np.meshgrid(u, v, indexing='ij'); ph = 2.0 * sx; f = .30 * np.sin(Uu * 44 + ph + 1.5 * np.sin(Uu * 9)) + .16 * np.sin(Uu * 97 + 3 * ph); low = 1.7 + .55 * np.sin(Uu * 11 + ph) + .25 * np.sin(Uu * 31); P3 = np.stack([sx * (11.9 + f * (.25 + .9 * Vv) + .5 * Vv), -8.0 + 19 * Uu, (SLZ + 2) * (1 - Vv) + low * Vv], -1); k3 = BD.Kit(f'ub_bl{sx}'); k3.add(BD.grid(P3 if sx > 0 else P3[:, ::-1], uv=(6, 2.4)), m['pil2']); q = k3.make(M=Matrix.Translation(UO)); so = q.modifiers.new('s', 'SOLIDIFY'); so.thickness = .12; bl.append(q)
    return [q for q in D.objects if q not in old], mt, bl
UBS, UMAT, UBL = _under(); print('under the bed', len(UBS), round(time.time() - t0, 1), flush=True)
def snore(T, k=1.0): a = .5 + .5 * math.sin(2 * PI * T / 1.9); UMAT.scale = (1, 1, 1 + .22 * k * a)
# ---- old blankets round their shoulders, like children at a sleepover
def shawl(name, mt, h=3.0, r=1.0, seed=1, k=1.0, n=220, m=96, knees=1.0, neck=.42):
    """a blanket from the neck down to the floor; h = height of the neck, r = width"""
    rr = np.random.default_rng(seed); a = np.linspace(0, 2 * PI, n, endpoint=False); pr = np.array([(neck, 1.06), (.66 - .42 * .55 + neck * .55, 1.02), (1.18, .93), (1.58, .78), (1.72, .55), (1.86, .30), (2.10, .10), (2.50, .025), (2.95, .016), (3.25, .012)]); l = np.r_[0, np.cumsum(np.hypot(*np.diff(pr, axis=0).T))]; q = np.linspace(0, l[-1], m); R0, Z0 = np.interp(q, l, pr[:, 0]), np.interp(q, l, pr[:, 1]); ker = np.ones(9) / 9; sm = lambda c: np.convolve(np.pad(c, 4, 'edge'), ker, 'valid'); R0, Z0 = sm(R0), sm(Z0); A, V = np.meshgrid(a, np.linspace(0, 1, m), indexing='ij'); R1, Z1 = R0[None] * r, Z0[None] * h
    p = rr.uniform(0, 6.28, 6); amp = .035 + .26 * np.clip((V - .12) / .6, 0, 1) ** 1.3; f = np.abs(np.sin(6.5 * A + p[0] + .9 * np.sin(2 * A + p[1]) + .8 * V)) ** .8 - .6 + .38 * np.sin(17 * A + p[2] + 2.2 * np.sin(3 * A + p[3]) - 1.5 * V) + .16 * np.sin(39 * A + p[4]); R = R1 + amp * f * r; kn = sum(np.exp(-((np.angle(np.exp(1j * (A - c)))) / .38) ** 2) for c in (-PI / 2 - .62, -PI / 2 + .62)) * np.exp(-((V - .56) / .17) ** 2) * .62 * knees * r
    R = R + kn; Z = Z1 + .045 * np.sin(11 * A + p[5] + 9 * V) * np.clip((V - .8) / .1, 0, 1) + .03 * np.clip(f, 0, 1) * np.clip((V - .75) / .1, 0, 1); P3 = np.stack([R * np.cos(A) * 1.14, R * np.sin(A) * .88, np.maximum(Z, .015)], -1); K = BD.Kit(name); K.add(BD.grid(P3[:, ::-1] * k, wrap=True, uv=(4.0, 2.6)), mt); o = K.make(); so = o.modifiers.new('s', 'SOLIDIFY'); so.thickness = .07; so.offset = -1; o.location = (0, -900, 0); return o
# ---- lights down there: one warm torch in the middle, cold moonlight from below the blanket
for n_, k_, c_, s_ in (('u_key', 'AREA', (1.0, .80, .52), .8), ('u_rim', 'AREA', (.42, .62, 1.0), 4.0), ('u_rim2', 'AREA', (.42, .62, 1.0), 4.0), ('u_fill', 'AREA', (.50, .62, 1.0), 6.0), ('u_bg', 'AREA', (1.0, .70, .42), 5.0)): LS_[n_] = light(k_, (0, -900, 0), 0, c_, s_, name=n_); LS_[n_].visible_camera = False
def dark(key=1.0, rim=1.0, fill=1.0, bg=1.0):
    """the light of the group: torch in the middle"""
    lgt('u_rim', U_(-11.5, 4, 2.6), U_(0, 1, 3.4), 420 * rim, 4.0); lgt('u_rim2', U_(11.5, 6, 3.0), U_(0, 1, 3.4), 260 * rim, 4.0); lgt('u_fill', U_(0, -15, 7.5), U_(0, 2, 4), 34 * fill, 7.0); lgt('u_bg', U_(0, 5.5, 1.0), U_(0, 9, 8), 26 * bg, 4.0); lgt('u_key', U_(0, 0, .6), U_(0, 2.5, 5.5), 330 * key, 1.2)
