# bw3.py - Battleworld shots: W03 the border, W08 the sun is alive, W09 nobody remembers, only a few
from bw2 import *
from ep2_3d import _b
import world as WO
q4 = lambda vf: (vf[0], np.c_[vf[1], vf[1][:, 2]] if vf[1].shape[1] == 3 else vf[1])
def fp(F, K, t, G=np.eye(3), at=(0, 0, 0), size=1.0, **k): return F.pose({b: G @ np.asarray(v, float) for b, v in K.items()}, t, at=at, size=size, root=G, **k)
def field(x0, x1, y0, y1, nx, ny, f, col, name, **k):
    x, y = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(y0, y1, ny)); z = f(x, y); V = np.stack([x, y, z], -1).reshape(-1, 3); i = np.arange(nx * ny).reshape(ny, nx); return mesh(name, V, np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4), col=col(V), **k)
# ================================================================ W03: the border
WALK = {**arm('R', (-.30, .10, -1), (-.10, -.25, -1), (0, -.3, -1)), **arm('L', (.30, .10, -1), (.12, -.30, -1), (0, -.3, -1)), **leg('L', (.12, -.18, -1), (.03, .12, -1)), **leg('R', (-.12, .22, -1), (-.05, .35, -1))}
TOUCH = {**arm('R', (-.22, -1, -.02), (.05, -1, .10), (.02, -1, .05)), **arm('L', (.45, .30, -1), (.30, -.25, -1), (.1, -.3, -1)), **leg('L', (.12, -.45, -1), (.03, .02, -1)), **leg('R', (-.12, .40, -1), (-.05, .62, -1))}
ZAPP = {**arm('R', (-.75, .20, .75), (-.45, .25, 1), (-.3, .1, 1)), **arm('L', (.80, .10, .55), (.45, .10, 1), (.4, 0, 1)), **leg('L', (.25, -.75, -.8), (.10, -.10, -1)), **leg('R', (-.25, .05, -1), (-.10, .35, -1))}
def W03(w, h):
    begin(w, h); H_, W2 = g.h, g.w; J = Folk('jan', False, '#ff7a2e', '#ffe04a', '#5a3322'); HITT = 1.50; rs = np.random.RandomState(5); bx = lambda *a: boxes(*a)
    gr = lambda x, y: 1.2 * np.sin(x * .05) * np.cos(y * .04) + 14 * sm(60, 700, y) * np.sin(y * .012 + x * .01) - 1.2 * (np.abs(x) < 6)
    field(-560, 0, -70, 1300, 90, 110, gr, lambda V: np.clip(rgb('#79bf45') * (1 + .16 * np.sin(V[:, :1] * .11 + np.sin(V[:, 1:2] * .07) * 2) + .08 * np.sin(V[:, 1:2] * .23)), 0, 1), 'meadow')
    b = Bag(); tv, tf = q4(WO.lathe([(1.2, 0), (1.0, 8), (7.5, 9), (9.5, 14), (8.0, 20), (4.5, 26), (0, 29)], 10)); rv = np.array([(-.5, -.5, 0), (.5, -.5, 0), (.5, .5, 0), (-.5, .5, 0), (-.5, 0, .5), (.5, 0, .5)]); rf = np.array([(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3, 3), (1, 2, 5, 5)])
    for k in range(95):
        y = 40 + 1000 * rs.rand() ** 1.4; x = -rs.uniform(16, 60 + .55 * y); z = float(gr(np.array(x), np.array(y)))
        if rs.rand() < .74: s_ = rs.uniform(.8, 1.6); C = np.where((tv[:, 2] > 8.5)[:, None], rgb(('#2f8a34', '#4aa53a', '#1f7436')[k % 3]), rgb('#7a4a28')); b.add((tv * s_ + (x, y, z), tf), C)
        else: an = turn((0, 0, 1), rs.uniform(-30, 30)); V, F = bx([(0, 0, 7)], [(10, 8, 7)]); b.add((V @ an.T + (x, y, z), F), '#f3e6c8'); b.add((rv * (24, 20, 20) @ an.T + (x, y, z + 14), rf), '#c2452e'); V, F = bx([(-4, -8.2, 7), (4, -8.2, 7)], [(1.8, .3, 2.4)] * 2); b.add((V @ an.T + (x, y, z), F), '#ffd46a', .7)
    cx_, cy_, cz_ = -92, 330, 22                                                                             # the castle on its hill
    V, F = superbox(80, 80, 40, 2.4, 30, 16); b.add((V + (cx_, cy_ + 10, -4), F), '#5fa03c')
    for x, y, r_, h_ in ((0, 0, 15, 118), (-34, -14, 10, 72), (34, -14, 10, 78), (-20, 22, 9, 96), (22, 22, 9, 88)): b.add(tube([(cx_ + x, cy_ + y, cz_ - 10), (cx_ + x, cy_ + y, cz_ + h_)], r_, 14), '#e6dfcf'); b.add(tube([(cx_ + x, cy_ + y, cz_ + h_ - 2), (cx_ + x, cy_ + y, cz_ + h_ + 5)], r_ * 1.22, 14), '#cfc6b2'); b.add(tube([(cx_ + x, cy_ + y, cz_ + h_ + 5), (cx_ + x, cy_ + y, cz_ + h_ + 5 + r_ * 3.2)], [r_ * 1.3, .2], 14), '#3560b8'); b.add(bx([(cx_ + x, cy_ + y - r_ - .4, cz_ + h_ * .72)], [(1.7, .5, 4.5)]), '#ffd46a', .7)
    b.add(bx([(cx_, cy_ - 16, cz_ + 22)], [(34, 6, 26)]), '#dcd4c2'); b.add(bx([(cx_, cy_ - 22.4, cz_ + 10)], [(7, .8, 14)]), '#5a3a24'); b.obj('left', auto=35)
    n = Bag(); n.add(bx([(300, 600, -1)], [(300, 680, 1)]), '#2a1c4c'); yy = np.arange(-60, 1200, 18.0); n.add(bx(np.stack([yy * 0 + 300, yy, yy * 0 + .1], 1), np.tile((300, .28, .15), (len(yy), 1))), '#b04aff', .75); xx = np.arange(16, 600, 18.0); n.add(bx(np.stack([xx, xx * 0 + 600, xx * 0 + .1], 1), np.tile((.28, 680, .15), (len(xx), 1))), '#3ad6ff', .75)
    for k in range(120):
        y = 30 + 1100 * rs.rand() ** 1.25; x = rs.uniform(22, 60 + .55 * y); a, c, hh_ = rs.uniform(9, 17), rs.uniform(9, 17), rs.uniform(50, 130) + 170 * rs.rand() ** 3 + .10 * y; n.add(bx([(x, y, hh_ / 2)], [(a, c, hh_ / 2)]), rgb(('#3a2a6e', '#2c2560', '#4a2a74')[k % 3])); cl = ('#ff4fb8', '#3ae0ff', '#ffd24a', '#a86bff')[rs.randint(4)]; m = int(hh_ / 7); zz = 4 + 7 * np.arange(m); on_ = rs.rand(m) < .62
        for sx in (-1, 1): z1 = zz[on_]; n.add(bx(np.stack([z1 * 0 + x + sx * a * .5, z1 * 0 + y - c - .3, z1], 1), np.tile((a * .36, .3, 1.9), (len(z1), 1))), cl, .85) if len(z1) else None
        z1 = zz[::2]; n.add(bx(np.stack([z1 * 0 + x - a - .3, z1 * 0 + y, z1], 1), np.tile((.3, c * .75, 1.7), (len(z1), 1))), cl, .8)
        if rs.rand() < .3: n.add(tube([(x, y, hh_), (x, y, hh_ + 22)], [.8, .2], 6), '#ff4f6a', .9)
    n.obj('right', auto=30); cars = [mesh(f'fc{k}', *superbox(4.6, 1.8, 1.1, 3, 14, 8), col=rgb(('#ff4fb8', '#3ae0ff', '#ffd24a')[k % 3]), emi=.7) for k in range(9)]; cp = [(rs.uniform(26, 90), rs.uniform(60, 420), rs.uniform(26, 110), rs.choice((-1, 1)) * rs.uniform(40, 90)) for _ in cars]
    def pic(i, t):
        sd = i // 2
        for o, (x, y, z, v_) in zip(cars, cp): o.location = Vector((22 + (x - 22 + v_ * t) % 120, y, z))
        G = turn((0, 0, 1), 78); u = np.clip((t - .55) / .75, 0, 1); u = u * u * (3 - 2 * u); K = {k: np.asarray(WALK[k], float) * (1 - u) + np.asarray(TOUCH[k], float) * u for k in WALK}; s = t - HITT; z_ = back(s / .14, 2.2) if s > 0 else 0; K = {k: K[k] * (1 - z_) + np.asarray(ZAPP[k], float) * z_ for k in K}; fly = max(0, s); x0 = -13.5 + 3.2 * u - (8.5 * fly * (1 - .50 * fly)) * (fly > 0); sh = .5 * math.sin(t * 90) * math.exp(-fly * 5) * (s > 0)
        fp(J, K, t * (4 if s > 0 else 1), G, at=(x0 + sh, 0, 11 * fly - 16 * fly * fly if s > 0 and 11 * fly > 16 * fly * fly else 0), curl=(18 + 50 * (s <= 0) * (1 - u) if s <= 0 else 6, 35 if s <= 0 else 6), thumb=(15, 20) if s <= 0 else (0, 0), spread=(4, 4) if s <= 0 else (18, 18), rot={'spine03': (8 * u - 26 * z_, 0, 0), 'neck01': (4 * u - 10 * z_, 0, -8), 'head': (4 * u - 14 * z_, 0, -14)})
        look(cam_(), (-1.6, -39 + 2.6 * t, 11.6), (-1.6 + .3 * t, 60, 25.5), 25, roll=1.5 - 1.2 * t); sun('key', (-.45, -.70, .62)); sun('rim', (.95, .10, .25)); sun('fill', (.2, -1, .1)); Q = shoot(g.S); Q['r'] = Q['r'] * np.where(Q['z'] < 62, 1.0, .30); c = proj((0, 1300, 0)); xc = c[0]; k = ('b3', H_)
        if k not in _b:
            X, Y = grid(H_, W2); d = grad(H_, W2, '#2f8fe8', '#dff4ff', .9); d = rays(d, .15, .30, '#7cc4ff', 18, 3, amt=.35); d = cumulus(d, .40, ('#8fc4f0', '#cfe9fb', '#ffffff'), 5, (70, 170), 9); nn = grad(H_, W2, '#0a0524', '#7a2a9a', 1.1); m = np.zeros((H_, W2), np.uint8); r3 = np.random.RandomState(3); [cv2.circle(m, (int(r3.uniform(0, W2)), int(r3.uniform(0, H_ * .5))), int(r3.uniform(1, 3.2)), 255, -1, cv2.LINE_AA) for _ in range(150)]; nn = over(nn, m, '#ffe9ff'); mo = circle(H_, W2, W2 * .78, H_ * .17, W2 * .11); nn = glowat(nn, W2 * .78, H_ * .17, W2 * .25, '#ff6ad0', .6); nn = over(nn, mo, '#ffc4ea'); _b[k] = d, nn
        d, nn = _b[k]; X, Y = grid(H_, W2); f = sm(-2, 2, X - xc)[..., None]; bg = d * (1 - f) + nn * f; im = ink(Q, bg, i, dict(rim='#ff7ad8', shade='#3f4aa8', dark='#141238', lines=.85, black=.06)); im = fog(im, Q, 260, 1250, '#cfeaff', 1.0, .55) * (1 - f) + fog(im, Q, 200, 1250, '#8a2fb0', 1.0, .50) * f
        a0 = 1 if s <= 0 else 1.6 * math.exp(-fly * 2) + .9; P0, P1 = proj((0, -34, 0)), proj((0, 1300, 0)); red = s > 0; cg, cw = ('#ff3a2a', '#ffd0c0') if red else ('#39ff7a', '#e8ffe0'); L = np.zeros((H_, W2), np.float32); L += np.exp(-np.abs(X - xc) / (16 * g.u)) * (Y < P1[1] + 4); q = np.clip((Y - P1[1]) / max(1, H_ * 1.02 - P1[1]), 0, 1); xl = xc + (P0[0] - xc) * np.clip((Y - P1[1]) / max(1, P0[1] - P1[1]), 0, 3); L += np.exp(-np.abs(X - xl) / ((16 + 46 * q) * g.u)) * (Y >= P1[1]); L *= (.80 + .20 * np.sin(Y * .03 / g.u - t * 30)) * a0; wd = cv2.GaussianBlur(cv2.resize(L, None, fx=.25, fy=.25), (0, 0), 14 * g.u); wd = cv2.resize(wd, (W2, H_)); hide = 1 - Q['a'] * (Q['z'] < 60) * .85; im = 1 - (1 - np.clip(im, 0, 1)) * (1 - np.clip((L * .8 + wd * 1.1) * hide, 0, 1)[..., None] * rgb(cg)); im = im * (1 - (np.clip(L - .62, 0, 1) * 2.2 * hide).clip(0, 1)[..., None]) + rgb(cw) * (np.clip(L - .62, 0, 1) * 2.2 * hide).clip(0, 1)[..., None]
        if s > 0:
            x = proj((-.5, -1, 13.4)); im = burst(im, x[0], x[1], W2 * (.09 + .30 * eout(s / .12)), [(1.0, '#ff3a2a'), (.72, '#ffd23a'), (.44, '#ffffff')], 15, sd, lw=7) if s < .20 else im
            for k in range(3): a = 2.2 + k * .9 + sd; im = bolt(im, x[:2], x[:2] + W2 * np.array((math.cos(a) * .34, math.sin(a) * .26)), sd * 5 + k, 11, '#ffffff', '#ff5a3a', 1, amt=max(0, 1 - s / .7)) if s < .7 else im
            im = negative(im) if s < .045 else im; im = im * (1 - .20 * math.exp(-s * 2.2)) + rgb('#ff2a1a') * .20 * math.exp(-s * 2.2)
        return im
    def cam(t): k = 2.2 * math.exp(-max(0, t - HITT) * 7) * (t > HITT); return dict(zoom=1.0 + .02 * t + .03 * min(1, k), dx=.010 * k * math.sin(t * 95), dy=.011 * k * math.cos(t * 83), rot=.4 * k * math.sin(t * 61))
    def post(im, i, t): im = topbox(im, 'RULE 1', t - .05); return LT.slam(im, words('NOPE!', 210, im.shape[1], fill='#ff4a2e', low='#ffb02e', shadow='#4a0c14'), t - HITT - .06, im.shape[1] * .47, im.shape[0] * .27, rot=-5, big=2.6, shake=16, flash=False) if t > HITT + .06 else im
    return dict(n=76, pic=pic, cam=cam, post=post)
# ================================================================ W08: the sun is alive
def tongues(h, w, cx, cy, R, t, seed, n, hgt, sway=.5):
    """a ring of flames as one closed shape"""
    rs = np.random.RandomState(seed); P = []; a0 = t * (.10 if seed % 2 else -.08)
    for k in range(n):
        a = a0 + k * 2 * math.pi / n; d = 2 * math.pi / n; H1 = hgt * (.62 + .38 * rs.rand() + .30 * math.sin(t * (6 + 3 * rs.rand()) + rs.uniform(0, 6))); b = sway * d * math.sin(t * 5 + k * 1.7 + rs.uniform(0, 1))
        for u, r in ((0, 0), (.18, .10), (.34, .34), (.48, .66), (.60, 1.0), (.62, .70), (.70, .40), (.84, .14)): P.append((cx + math.cos(a + d * u + b * r ** 1.5) * (R + H1 * r), cy + math.sin(a + d * u + b * r ** 1.5) * (R + H1 * r)))
    m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [(np.array(P) * 8).astype(np.int32)], 255, cv2.LINE_AA, 3); return m
def W08(w, h):
    begin(w, h); H_, W2 = g.h, g.w; ex = dict(eyebrows_left_inner_up=1.0, eyebrows_right_inner_up=1.0, cheek_bones=.5, mouth_depression=.8); hb = {**HERO, **ex}; B1_, B2_ = Body(**hb, eye_left_closure=1.0, eye_right_closure=1.0), Body(**hb, eye_left_opened_up=.35, eye_right_opened_up=.35); k_ = ('head', 'jaw', 'neck', 'oris', 'levator', 'special', 'risorius', 'tongue', 'eye', 'temporalis', 'orbicularis'); wt = B1_.w(*k_); V1, V2 = B1_.rest, B2_.rest; wt = np.where(V1[:, 2] > B1_.R.h[B1_.R.i['head']][2] + .1, 1.0, wt); F = B1_.F; F = F[(wt[F] > .55).all(1)] if isinstance(F, np.ndarray) else np.array([f for f in F if (wt[list(f)] > .55).all()]); u, F = HU.compact(V1, F); V1, V2 = V1[u], V2[u]
    hv = V1; zt = hv[:, 2].max(); cen = np.array([0, hv[:, 1].mean() + .25, zt - 1.35]); SC = 57.0; T_ = lambda X: (X - cen) * SC * np.array((1.12, .92, 1.0)) + A3(0, -34, 0); keep = (T_(V1)[F][:, :, 2] > -67).all(1); F = F[keep]; face = mesh('face', T_(V1), F, col=rgb('#ffc63a')); eb = Bag(); eu = []
    for q in B2_.eye: f = B2_.M.f[np.isin(B2_.M.f, q).all(1)]; u2, f2 = HU.compact(B2_.V0, f); eb.add((T_(B2_.V0[u2]), f2), '#fffbe0', 1.2)
    eye = eb.obj('eyes'); v, f = WO.ico(5); ball = mesh('ball', v * 100 + (0, 42, 0), f, col=rgb('#ff9a24') * (1 + .10 * np.sin(v[:, :1] * 9 + np.sin(v[:, 2:] * 7) * 2))); FACE, NAME, OPEN, BURN = .80, 2.40, 3.55, 5.25
    def pic(i, t):
        o = back((t - OPEN) / .55, 1.1) if t > OPEN else 0; bl = math.exp(-((t - 4.72) / .06) ** 2); o = np.clip(o * (1 - bl), 0, 1.05); dn = 1.0 * sm(OPEN + .2, OPEN + .7, t); br = sm(BURN - .1, BURN + .5, t); V = T_(V1 * (1 - o) + V2 * o); tl = 3.2 * math.sin(t * 1.6); R_ = turn((0, 1, 0), tl) @ turn((1, 0, 0), 6 * dn - 2); move(face, V @ R_.T); eye.hide_render = bool(o < .10); move(eye, eb.V @ R_.T)
        rise = eout(np.clip(t / 1.1, 0, 1), 3); z = sm(1.0, 3.2, t) * .55 + sm(BURN - .3, 7.6, t) * .45; look(cam_(), (0, -410 + 145 * z, 0), (0, 0, -34 * (1 - z) + 4 * z + 92 * (1 - rise)), 27, roll=3 - .8 * t); sun('key', (-.45, -.80, .55)); sun('rim', (.62, .62, -.48)); sun('fill', (.3, -1, 0)); Q = shoot(g.S); c = proj((0, 42, 0)); e = proj((0, 42, 100)); R = abs(e[1] - c[1]) * 1.02; k = ('sbg', H_)
        if k not in _b: _b[k] = grad(H_, W2, '#4a0a1e', '#ff6a1a', 1.0), rays(np.zeros((H_, W2, 3), np.float32), .5, .46, '#ffffff', 34, 7, amt=1.0)[..., :1]
        a, b_ = _b[k]; pul = 1 + .035 * math.sin(t * 7.5) ** 3 * (1 + 1.2 * br); bg = a * (1 - .30 * b_) + rgb('#ffb03a') * .30 * b_; bg = bg * (1 - .35 * br) + rgb('#8a0f12') * .35 * br; bg = glowat(bg, c[0], c[1], R * 2.0, '#ff9a2a', .80)
        for sdd, n, hg, cl in ((11, 17, .95 + .55 * br, '#7a1010'), (12, 17, .90 + .52 * br, '#e8391a'), (14, 21, .66 + .40 * br, '#ff8a1f'), (17, 24, .40 + .26 * br, '#ffd23a')):
            m = tongues(H_, W2, c[0], c[1], R * .94 * pul, t, sdd if sdd != 12 else 11, n, R * hg)
            if cl == '#7a1010': m = cv2.dilate(m, np.ones((3, 3), np.uint8), iterations=max(2, int(7 * g.u))); cl = '#1c0610'
            bg = over(bg, m, cl)
        im = ink(Q, bg, i, dict(rim='#fff0a0', shade='#c8361a', dark='#6a1210', light='#fff6d0', ink='#2a0610', lit=.30, half=.06, black=.02, hatch=.12, lines=1.15)); x1 = proj(A3(0, -40, 0) + A3(-1, 0, 0) * 0)
        if t > OPEN + .55:                                                                                   # tears of fire
            for sx in (-1, 1):
                p = eb.V[(eb.V[:, 0] * sx > 0)] @ R_.T; p0 = p.mean(0) + (0, -10, -9); t_ = t - OPEN - .55; pr = np.clip(t_ / .9, 0, 1); a_, b2 = proj(p0), proj(p0 + A3(3 * sx, -4, -62 * pr)); m = np.zeros((H_, W2), np.uint8); cv2.line(m, (int(a_[0] * 8), int(a_[1] * 8)), (int(b2[0] * 8), int(b2[1] * 8)), 255, int(15 * g.u), cv2.LINE_AA, 3); cv2.circle(m, (int(b2[0] * 8), int(b2[1] * 8)), int(13 * g.u * 8), 255, -1, cv2.LINE_AA, 3); im = over(im, cv2.dilate(m, np.ones((5, 5), np.uint8)), '#8a1a10', .9); im = over(im, m, '#fff6b0'); im = glowat(im, b2[0], b2[1], 40 * g.u, '#ffd23a', .6)
        gl = 1.25 * (1 - sm(FACE - .15, FACE + .75, t)); im = glowat(im, c[0], c[1], R * 1.35, '#fff2b8', gl) if gl > .02 else im
        rs = np.random.RandomState(3); m = np.zeros((H_, W2), np.uint8)                                      # sparks
        for q in range(46): ph = rs.uniform(0, 1); a1 = rs.uniform(0, 6.28); s = (ph + t * rs.uniform(.25, .6)) % 1; r = R * (1.0 + 1.5 * s); cv2.circle(m, (int((c[0] + math.cos(a1 + .3 * s) * r) * 8), int((c[1] + math.sin(a1 + .3 * s) * r - R * .5 * s * s) * 8)), int(max(.8, (1 - s) * rs.uniform(3, 8) * g.u) * 8), 255, -1, cv2.LINE_AA, 3)
        im = over(im, m, '#fff0a0', .9); y0 = H_ * (1.035 - .085 * rise + .16 * z); k = ('skyl', H_)
        if k not in _b:
            r2 = np.random.RandomState(6); P = [(-20, 400)]; x = -20.0
            while x < W2 + 20:
                ty = r2.randint(3); wd = r2.uniform(26, 70) * g.u; hg = r2.uniform(30, 150) * g.u
                if ty == 0: P += [(x, -hg), (x + wd, -hg)]
                elif ty == 1: P += [(x, -hg * .7), (x + wd / 2, -hg * 1.45), (x + wd, -hg * .7)]
                else: P += [(x, -hg * .5), (x + wd * .3, -hg * .5), (x + wd * .3, -hg * .9), (x + wd * .7, -hg * .9), (x + wd * .7, -hg * .5), (x + wd, -hg * .5)]
                x += wd
            P += [(W2 + 20, 400)]; _b[k] = np.array(P)
        P = _b[k] + (0, y0); im = poly(im, P, '#1c0610', 0); return flash(im, max(0, .5 - t * 5), '#fff2b8')
    def cam(t): k = 1.4 * math.exp(-max(0, t - NAME) * 10) * (t >= NAME) + 1.2 * math.exp(-max(0, t - BURN) * 6) * (t >= BURN); return dict(zoom=1.0 + .006 * t + .010 * max(0, math.sin(t * 7.5)) ** 3, dx=.008 * k * math.sin(t * 95), dy=.009 * k * math.cos(t * 83))
    def post(im, i, t):
        h_, w_ = im.shape[:2]
        if NAME <= t < OPEN + 1.2: im = LT.slam(im, words('THE HUMAN\nTORCH', 178, w_, fill='#ffe04a', low='#ff7a1a', shadow='#7a1010'), t - NAME, w_ * .47, h_ * .185, rot=3); im = LT.slam(im, words2('THE SUN IS', 80, w_), t - NAME - .02, w_ * .27, h_ * .058, rot=3, big=2.0, shake=6, flash=False)
        return im
    return dict(n=182, pic=pic, cam=cam, post=post)
# ================================================================ W09: nobody remembers
CALM = {**arm('R', (-.22, .02, -1), (-.08, -.16, -1), (0, -.1, -1)), **arm('L', (.22, .02, -1), (.08, -.16, -1), (0, -.1, -1)), **leg('L', (.10, 0, -1), (.02, .04, -1)), **leg('R', (-.10, 0, -1), (-.02, .04, -1))}
HOPE = {**arm('R', (-.24, .02, -1), (-.10, -.30, -1), (0, -.2, -1)), **arm('L', (.30, -.45, -.9), (-.55, -.65, .55), (-.6, -.3, .4)), **leg('L', (.10, 0, -1), (.02, .04, -1)), **leg('R', (-.10, 0, -1), (-.02, .04, -1))}
def W09(w, h):
    begin(w, h); H_, W2 = g.h, g.w; FEW, COME = 2.10, 2.95; Fs = [Folk('a1', False, '#8a90a0', '#6a7080', '#4a4038'), Folk('a2', True, '#9a90a4', '#7a7086', '#2f2a30')]; WD = Folk('wanda', True, '#f3efe2', '#c23a6a', '#241a1e'); var = []
    for j in range(6): F = Fs[j % 2]; F.pose(CALM, j * .5, curl=(26, 26), thumb=(20, 20), rot={'neck01': (-3, 0, 3 * (j - 2.5)), 'head': (-8, 2 * (j % 3 - 1), 2 * (j - 2.5))}); setcol(F.eyes.data, rgb('#d8ffe0'), .85); var.append(snap([F.o, F.eyes, F.hair]))
    for F in Fs: F.hide(True)
    rs = np.random.RandomState(8); P = []
    for r in range(15):
        d = 9.5 + 1.0 * r; m = int(3 + 1.25 * r) + 2
        for k in range(-m, m + 1):
            x = (k + .5 * (r % 2)) * 9.4; y = -13 + 11.5 * r
            if abs(x) < 4 and r in (1,): continue
            if r == 0 and abs(x) < 9.5: continue
            P.append((x + rs.uniform(-.7, .7), y + rs.uniform(-.7, .7), rs.randint(6), rs.uniform(0, 6)))
    hd = Herd(var, [int(p[2]) for p in P]); V, F_ = boxes([(0, 300, -1)], [(900, 620, 1)]); mesh('ground', V, F_, col=rgb('#4a5570')); [hd.put(k, (x, y, 0), yaw=-math.degrees(math.atan2(x, y + 70)) * .5) for k, (x, y, _, _) in enumerate(P)]
    def pic(i, t):
        sd = i // 2; u = sm(FEW - .10, FEW + .45, t); K = {k: np.asarray(CALM[k], float) * (1 - u) + np.asarray(HOPE[k], float) * u for k in CALM}; q = np.clip((t - COME + .15) / 1.5, 0, 1); WD.pose(K, t, at=(0, -1.5, 0), curl=(24, 20 + 20 * u), thumb=(18, 18), look_=(.03 * u, .045 * u), rot={'neck01': (4 - 12 * u, 0, 6 * u), 'head': (8 - 22 * u, 0, 12 * u)})
        z = sm(.2, FEW + .5, t); look(cam_(), lerp((3, -78, 40), (-1.5, -27.5 - 2.0 * sm(COME, COME + 1, t), 14.4), z), lerp((0, 40, 6), (.4, 0, 15.6 + 1.6 * sm(COME, COME + 1, t)), z), lerp(27, 31, z), roll=float(lerp(5, -2, z))); cx = (.86 - .50 * q ** .85, .02 + .155 * q ** 1.1); warm = sm(COME, COME + .7, t); sun('key', (.62, -.52, .60) if t > COME else (-.55, -.45, .72)); sun('rim', (-.8, .4, .3)); sun('fill', (.2, -1, .1)); Q = shoot(g.S); k = ('b9', H_)
        if k not in _b: s_ = starsky(H_, W2, 5, 260, '#04120f', '#1f6a5a', '#123f3a'); _b[k] = rays(s_, .5, .20, '#2f9a7a', 24, 4, amt=.35)
        bg = _b[k].copy()
        if t > COME - .15:
            hx, hy = cx[0] * W2, cx[1] * H_; r = (16 + 62 * q ** 1.6) * g.u; bg = glowat(bg, hx, hy, r * 9, '#ff9a3a', .9)
            for s_, c_ in ((1.0, '#ff5a1f'), (.70, '#ffb02e'), (.40, '#fff6d0')): a = math.atan2(-.155, .50); dx, dy = math.cos(-.30), -math.sin(.52); L = r * (15 * s_ + 1.2 * math.sin(sd * 2.1)); nx, ny = -dy, dx; bg = poly(bg, [(hx + nx * r * s_, hy + ny * r * s_), (hx + dx * L + nx * r * .3 * s_, hy + dy * L), (hx + dx * L * 1.15, hy + dy * L * 1.12), (hx - nx * r * s_, hy - ny * r * s_)], c_, 0, a=.95)
            bg = over(bg, circle(H_, W2, hx, hy, r * 1.12), '#2a0d10'); bg = over(bg, circle(H_, W2, hx, hy, r), '#e9eef8'); bg = over(bg, circle(H_, W2, hx + r * .25, hy + r * .2, r * .72), '#aab6cc'); bg = over(bg, circle(H_, W2, hx - r * .2, hy + r * .1, r * .36), '#2a0d10'); bg = over(bg, circle(H_, W2, hx - r * .2, hy + r * .1, r * .27), '#7dffb0'); bg = star(bg, hx - r * .5, hy - r * .4, r * 1.5, .8)
        im = ink(Q, bg, i, dict(rim='#8affc0' if t < COME else '#ffd08a', shade='#2f6a6a', dark='#0a2226', black=.06)); fz = Q['z'] > (28 if t > FEW else 200); im2 = im * .55 + rgb('#1f5a50') * .22; f = (Q['a'] * fz)[..., None] * u * .85; im = im * (1 - f) + im2 * f; im = fog(im, Q, 60, 300, '#2f8a74', .9, .75, .6); im = im * (1 + .10 * warm * rgb('#ffb060'))
        if q > .93: im = flash(im, (q - .93) / .07 * .9, '#fff2d0')
        return im
    def cam(t): k = .35 * sm(COME, COME + 1.4, t); return dict(zoom=1.0 + .010 * t, dx=.006 * k * math.sin(t * 95), dy=.007 * k * math.cos(t * 83))
    return dict(n=118, pic=pic, cam=cam)
SHOTS = dict(W03=W03, W08=W08, W09=W09)
