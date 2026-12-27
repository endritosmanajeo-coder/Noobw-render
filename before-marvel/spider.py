# spider.py - The Spider Queen after the free comic from September 1941: red mask, blue blouse, red skirt, yellow cape and boots, bracelets that shoot web fluid
from heroes import *
SK, BLU, RED, YEL, NAV = '#e6b08e', '#2f6fc4', '#c62a33', '#f2c230', '#1a2348'
def bracelet():
    """middle of the wrist = 0, z along the arm to the hand, y = out of the palm"""
    b = Bag(); n = 40; w = np.arange(n) * 2 * math.pi / n
    def ring(prof, col): VV = np.concatenate([np.stack([np.cos(w) * r, np.sin(w) * r * .86, np.full(n, h)], 1) for h, r in prof]); FF = np.array([(k * n + j, k * n + (j + 1) % n, (k + 1) * n + (j + 1) % n, (k + 1) * n + j) for k in range(len(prof) - 1) for j in range(n)]); b.add((VV, FF), col)
    ring([(-.62, .40), (-.62, .50), (-.50, .54), (.40, .52), (.50, .48), (.50, .38)], '#d8a531'); ring([(-.38, .53), (-.36, .575), (-.26, .575), (-.24, .53)], '#8c5a14'); ring([(.16, .53), (.18, .565), (.27, .565), (.29, .53)], '#8c5a14')
    for j in range(10): a = j * 2 * math.pi / 10; b.add(superbox(.045, .045, .045, 2, 8, 6), '#fff0b0', M=M4(t=(math.cos(a) * .545, math.sin(a) * .47, -.06)))
    b.add(superbox(.24, .15, .36, 5, 16, 10), '#5b6478', M=M4(t=(0, .53, -.04))); b.add(tube([(0, .60, .18), (0, .62, .42), (0, .63, .62)], [.12, .10, .085], 14), '#c9d2e2'); b.add(tube([(0, .63, .60), (0, .63, .66)], [.105, .105], 14), '#8c5a14'); i0 = b.n; b.add(tube([(0, .63, .655), (0, .63, .67)], [.06, .06], 12), '#eafcff', 2.0)
    for q in (-1, 1): b.add(tube([(q * .34, .42, -.45), (q * .36, .47, .25)], .085, 10), '#9fe8f2'); b.add(tube([(q * .35, .45, .25), (q * .28, .56, .40), (q * .10, .62, .34)], .035, 8), '#c9d2e2')
    return b
def mitt(B, it=26):
    """toes melt together: a boot"""
    V = B.rest.copy(); m = np.clip(B.w('toe') * 1.6 + .5 * B.w('foot'), 0, 1); e = np.concatenate([B.F[:, [0, 1]], B.F[:, [1, 2]], B.F[:, [2, 3]], B.F[:, [3, 0]]]); i = np.concatenate([e[:, 0], e[:, 1]]); j = np.concatenate([e[:, 1], e[:, 0]]); c = np.bincount(i, minlength=len(V))[:, None]
    for _ in range(it): S_ = np.zeros_like(V); np.add.at(S_, i, V[j]); V = V + (S_ / np.maximum(c, 1) - V) * (m * .9)[:, None]
    B.V0 = B.V0.copy(); B.V0[B.u] = V + (V - V) ; B.M.v = B.V0; B.rest = V
class Spider:
    def __init__(s):
        P_ = dict(female=1, fmuscle=.8, stomach_tone=.6, upperarm_muscle=.35, upperarm_shoulder_muscle=.35, lowerarm_muscle=.3, hip_scale_horiz_less=.35, chin_prominent=.2, eyebrows_left_down=.45, eyebrows_right_down=.45, mouth_corner_puller=.25)
        B = s.B = Body(**P_); mitt(B); V = B.rest; x, y, z = V.T; J = lambda b: B.R.h[B.R.i[b]]; zh, kn = J('upperleg01.L')[2], J('lowerleg01.L')[2]; hw = B.w('head', 'jaw', 'neck', 'oris', 'levator', 'special', 'risorius', 'tongue', 'eye', 'temporalis', 'orbicularis'); handw = B.w('finger', 'metacarpal', 'wrist'); armw = B.w('upperarm', 'lowerarm') + handw; nk = J('neck01')[2]; ez = B.V0[B.eye[0]][:, 2].mean(); s.ez = ez; no = np.where(armw > .3, -1.0, 1.0); wr = {q: J('wrist.' + q) for q in 'LR'}; el = {q: J('lowerarm01.' + q) for q in 'LR'}
        fd = np.full(len(V), 1.0)
        for q in 'LR': e = wr[q] - el[q]; sd = ((x > 0) == (q == 'L')) & (B.w('lowerarm', 'wrist', 'finger', 'metacarpal') > .3); fd = np.where(sd, (.93 - (V - el[q]) @ e / (e @ e)) * 3, fd)
        blouse = np.minimum(np.minimum(nk - .10 - z, z - zh - .9), fd); blouse = np.where(hw > .6, -1, blouse); leg_ = np.minimum(zh + 1.2 - z, no); boot = np.minimum(kn - .5 - z, no); belt = np.minimum(np.minimum(zh + 1.75 - z, z - zh - 1.30), no); strip = np.minimum(np.minimum(.26 - np.abs(x), blouse), np.where(y < 0, 1., -1.)); mask = np.minimum(.27 - np.abs(z - ez - .02 - .10 * np.abs(x)), np.where((hw > .5) & (y < J('head')[1] + .35), 1., -1.)); collar = np.minimum(np.minimum(nk + .08 - z, z - nk + .16), np.where(armw < .1, 1., -1.))
        s.o = regions(B.obj('spider', rgb(SK)), SK, [(leg_, NAV), (blouse, BLU), (strip, '#ef8a2a'), (belt, '#e9c04a'), (boot, YEL), (collar, YEL), (mask, RED)])
        eb = Bag(); s.eu = []
        for e in B.eye: f = B.M.f[np.isin(B.M.f, e).all(1)]; u, F = HU.compact(B.V0, f); s.eu.append(u); eb.add((B.V0[u], F), '#ffffff', 1.2)
        s.eyes = eb.obj('eyes'); s.eu = np.concatenate(s.eu)
        # skirt: pleats, from the skirt shape of the free body
        f = B.M.faces('helper-skirt'); s.ku, _ = HU.compact(B.V0, f); K = B.V0[s.ku]; cx, cy = K[np.abs(K[:, 2] - zh) < .8][:, :2].mean(0); Kc = K - (cx, cy, 0); th = np.arctan2(Kc[:, 1], Kc[:, 0]); n, m = 72, 9; P = []
        for q, z_ in enumerate(np.linspace(zh + 1.42, zh - 1.35, m)):
            for i in range(n): a = i * 2 * math.pi / n; d_ = np.abs((th - a + math.pi) % (2 * math.pi) - math.pi) + np.abs(K[:, 2] - z_) * .8; j = np.argsort(d_)[:6]; r = np.hypot(Kc[j, 0], Kc[j, 1]).mean() + .05 + (q / (m - 1)) ** 1.2 * (.42 + .20 * (i % 4 - 1.5) / 1.5); P.append((cx + math.cos(a) * r, cy + math.sin(a) * r, z_))
        F = np.array([(q * n + i, q * n + (i + 1) % n, (q + 1) * n + (i + 1) % n, (q + 1) * n + i) for q in range(m - 1) for i in range(n)]); s.kV = np.array(P); s.skirt = mesh('skirt', s.kV, F, col=rgb(RED), auto=30); s.kf = follow(K, s.kV); s.kq = np.repeat(np.linspace(0, 1, m), n)
        b = Bag(); s.br = {}
        for q in 'LR':
            e = nrm(wr[q] - el[q]); pl = B.pal0[q]; pl = nrm(pl - e * (pl @ e)); xx = np.cross(pl, e); c = wr[q] - e * .42; bb = bracelet(); BV, BF, BC, BE = np.concatenate(bb.V), np.concatenate(bb.F), np.concatenate(bb.C), np.concatenate(bb.E); BV = BV * .92 @ np.stack([xx, pl, e], 1).T + c; i0 = b.n; b.V.append(BV); b.F.append(BF + b.n); b.C.append(BC); b.E.append(BE); b.n += len(BV); s.br[q] = (i0, b.n, c + pl * .63 * .92 + e * .66 * .92, e, pl)
        s.brac = b.obj('bracelets', auto=35); s.bV = b.V.copy()
        hv = V[B.w('head') > .6]; top = hv[:, 2].max(); cen = np.array([0, hv[:, 1].mean() + .12, top - 1.05]); rs = np.random.RandomState(6); R, D, L, T = [], [], [], []; hd = hv - cen; hn = np.linalg.norm(hd, axis=1)
        for i in range(2500):
            e = nrm(rs.normal(0, 1, 3))
            if e[2] < -.55: continue
            p = hv[np.argmax(hd @ e / hn)]; e = nrm(p - cen); fr = -e[1]
            if fr > .30 and e[2] < .56 - .25 * abs(e[0]): continue
            if fr > -.15 and e[2] < .05: continue
            if any(np.linalg.norm(p - q) < .24 for q in R): continue
            R.append(p - e * .05); D.append(e * (.7, .5, .7) + np.array([e[0] * .4, .55, .25]) + rs.normal(0, .10, 3)); L.append(rs.uniform(3.0, 4.6) * (.55 if fr > .35 else 1)); T.append(rs.uniform(.28, .40))
        s.H = locks(np.array(R), np.array(D), np.array(L), np.array(T), bend=(0, .25, -1.15), seed=3, n=11, curl=.55, flat=.34); VV, FF = lockmesh(s.H[0], s.H[1], s.H[2], s.H[4], s.H[5], np.array((0, .2, 1.0))); s.hair = mesh('hair', VV, FF, col=rgb('#241f3a'), emi=.012)
        s.cn, s.cm = 34, 26; F = np.array([(j * s.cn + i, j * s.cn + i + 1, (j + 1) * s.cn + i + 1, (j + 1) * s.cn + i) for j in range(s.cm - 1) for i in range(s.cn - 1)]); s.cape = mesh('cape', np.random.rand(s.cn * s.cm, 3), F, col=rgb(YEL)); m_ = s.cape.modifiers.new('s', 'SUBSURF'); m_.levels = m_.render_levels = 1; s.nz = nk
    def bra(s): return None
    def pose(s, dirs, t=0.0, wind=(0, 1, .2), gust=.5, flare=1.0, clen=8.6, **k):
        B = s.B; V = B.pose(dirs, **k); move(s.o, V); E_ = B.X[s.eu]; h_ = len(E_) // 2; fw = B.frame('head') @ np.array((0, -1.0, 0)); up = B.frame('head') @ np.array((0, 0, 1.0)); E_ = np.concatenate([(q - q.mean(0) - np.outer((q - q.mean(0)) @ up, up) * .45) * 1.18 + q.mean(0) + fw * .08 for q in (E_[:h_], E_[h_:])]); move(s.eyes, E_); w = np.asarray(wind, float)
        rg = lambda b, X: X @ B.R.A[B.R.i[b]][:, :3].T + B.R.A[B.R.i[b]][:, 3]
        X = s.bV.copy(); s.noz = {}
        for q, (a, b, p, e, pl) in s.br.items(): bn = 'lowerarm02.' + q; X[a:b] = rg(bn, s.bV[a:b]); s.noz[q] = (rg(bn, p[None])[0], B.frame(bn) @ e, B.frame(bn) @ pl)
        move(s.brac, X); D_ = B.X[s.ku] - B.V0[s.ku]; i_, w_ = s.kf; K = s.kV + (D_[i_] * w_[..., None]).sum(1); K = K + (s.kq ** 2)[:, None] * (w * gust * .55 * (1 + .5 * np.sin(t * 9 + s.kV[:, 0] * 2.2 + s.kV[:, 1]))[:, None]); move(s.skirt, K)
        P, ss, r, ph, fl_, kk = s.H; Rh = B.R.A[B.R.i['head']][:, :3]; q = rg('head', P.reshape(-1, 3)).reshape(P.shape); sway = np.sin(t * 7 + ph)[:, None, None]; q = q + (ss ** 1.5)[None, :, None] * (w * gust * (2.4 + .9 * sway) + np.array((.4, 0, .5)) * gust * np.sin(t * 6.3 + ph * 3)[:, None, None]); move(s.hair, lockmesh(q, ss, r, fl_, kk, Rh @ np.array((0, .2, 1.0)))[0])
        # cape: hangs from both shoulders over the back and flies with the wind
        l, r_ = B.J['upperarm01.L'][0], B.J['upperarm01.R'][0]; nk = B.J['neck01'][0]; Rc = B.frame('spine01'); bk = Rc @ np.array((0, 1.0, 0)); upc = Rc @ np.array((0, 0, 1.0)); u = np.linspace(-1, 1, s.cn); v = np.linspace(0, 1, s.cm); U, W_ = np.meshgrid(u, v); mid = nk + bk * .15 + upc * .15; sh = (l - r_) / 2; at = mid + U[..., None] * sh * .80 + bk * ((1 - U ** 2) * .55 + .15)[..., None] + upc * (.40 - .35 * np.abs(U) ** 2)[..., None]; out = nrm(sh); down = np.array((0, 0, -1.0)); g = nrm(down * 1.0 + w * gust * 1.7 + bk * .30); L = clen * W_
        X = at + g * L[..., None] + out * (U * W_ ** 1.1 * 3.3 * flare)[..., None]; nn = nrm(np.cross(out, g)); nn = nn if nn @ bk > 0 else -nn; fold = np.sin(U * 9.5 + t * 3.0) * .50 * W_ ** .8 + np.sin(U * 4.0 - W_ * 5.5 + t * 8.5) * .75 * W_ ** 1.3 * (.4 + gust); X = X + nn * fold[..., None] + nn * (.9 * W_ ** .7)[..., None] + np.array((0, 0, 1.0)) * (np.sin(W_ * 6.0 - t * 9 + U * 2) * .35 * W_ * gust)[..., None]; move(s.cape, X.reshape(-1, 3)); return V
def web2d(im, cx, cy, R, prog, seed=0, lw=9, col='#f7fbff', ink_='#0b0a18', arms=13, rings=9):
    """a spider web splashed on the glass; prog 0..1"""
    h, w = im.shape[:2]; u = w / 1080; rs = np.random.RandomState(seed); a = np.sort(np.linspace(0, 2 * math.pi, arms, endpoint=False) + rs.uniform(-.13, .13, arms)); ln = rs.uniform(.85, 1.45, arms) * R; c = np.array([cx * w, cy * h]); m1 = np.zeros((h, w), np.uint8); m2 = m1.copy(); pr = eout(prog, 2.5); pt = lambda i, r: c + np.array([math.cos(a[i % arms]), math.sin(a[i % arms])]) * r
    def ln_(p, q, wd): [cv2.line(m, tuple(int(v * 8) for v in p), tuple(int(v * 8) for v in q), 255, max(1, int(k)), cv2.LINE_AA, 3) for m, k in ((m1, wd * u), (m2, (wd + 9) * u))]
    for i in range(arms): p0 = c; [ln_(pt(i, ln[i] * pr * s0), pt(i, ln[i] * pr * s1), lw * (1.25 - .6 * s1)) for s0, s1 in zip(np.linspace(0, .9, 10), np.linspace(.1, 1, 10))]
    for k in range(1, rings + 1):
        r = (k / rings) ** 1.25 * R * .98
        for i in range(arms):
            if rs.rand() < .10 and k > 2: continue
            if r > ln[i] * pr or r > ln[(i + 1) % arms] * pr: continue
            p, q = pt(i, r * rs.uniform(.97, 1.03)), pt(i + 1, r * rs.uniform(.97, 1.03)); mid = (p + q) / 2 + (c - (p + q) / 2) * (.16 + .05 * math.sin(i)); P = [(1 - s_) ** 2 * p + 2 * s_ * (1 - s_) * mid + s_ ** 2 * q for s_ in np.linspace(0, 1, 7)]; [ln_(P[j], P[j + 1], lw * .62) for j in range(6)]
    cv2.circle(m1, tuple(int(v * 8) for v in c), int(R * .045 * 8), 255, -1, cv2.LINE_AA, 3); cv2.circle(m2, tuple(int(v * 8) for v in c), int((R * .045 + 6 * u) * 8), 255, -1, cv2.LINE_AA, 3); f2 = (m2.astype(np.float32) / 255)[..., None]; f1 = (m1.astype(np.float32) / 255)[..., None]; im = im * (1 - f2) + rgb(ink_) * f2; return im * (1 - f1) + rgb(col) * f1
