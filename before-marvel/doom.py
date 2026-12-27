# doom.py - Dr. Doom after the free comic from 1940 (Science Comics, Fox): a mad scientist who shrinks people. Our own look: bald, goggles, coat with a high collar, rubber gloves
from heroes import *
def lathe(prof, n=28, M=None):
    w = np.arange(n) * 2 * math.pi / n; V = np.concatenate([np.stack([np.cos(w) * r, np.sin(w) * r, np.full(n, h)], 1) for h, r in prof]); F = np.array([(k * n + j, k * n + (j + 1) % n, (k + 1) * n + (j + 1) % n, (k + 1) * n + j) for k in range(len(prof) - 1) for j in range(n)]); return (V if M is None else V @ np.asarray(M)[:3, :3].T + np.asarray(M)[:3, 3]), F
def basis(z, up=(0, 0, 1)): z = nrm(z); x = nrm(np.cross(up, z)); return np.stack([x, np.cross(z, x), z], 1)
class Doom:
    def __init__(s, grin=1.0):
        P_ = dict(oldman=.85, male=.15, cheek_bones=1.3, nose_hump=1.0, nose_scale_vert=.5, chin_prominent=1.0, chin_jaw_drop=.4, head_rectangular=.6, eyebrows_left_down=.9, eyebrows_right_down=.9, neck_scale_horiz=-.3, torso_scale_horiz=-.2, hand_fingers_diameter=-.2, hand_scale=.5)
        G = dict(mouth_corner_puller=1.15 * grin, mouth_open=.95 * grin, mouth_retraction=.9 * grin, mouth_elevation=.9 * grin, mouth_depression=.5 * grin, nose_left_elevation=.7, nose_right_elevation=.7, neck_platysma=.5)
        B = s.B = Body(**P_, **G); V = B.rest; x, y, z = V.T; J = lambda b: B.R.h[B.R.i[b]]; hw = B.w('head', 'jaw', 'neck', 'oris', 'levator', 'special', 'risorius', 'tongue', 'eye', 'temporalis', 'orbicularis'); armw = B.w('upperarm', 'lowerarm', 'wrist', 'finger', 'metacarpal'); nk = J('neck01'); wr = {q: J('wrist.' + q) for q in 'LR'}; el = {q: J('lowerarm01.' + q) for q in 'LR'}; gl = np.full(len(V), -1.0)
        for q in 'LR': e = wr[q] - el[q]; sd = ((x > 0) == (q == 'L')) & (B.w('lowerarm', 'wrist', 'finger', 'metacarpal') > .3); gl = np.where(sd, ((V - el[q]) @ e / (e @ e) - .66) * 3, gl)
        coat = np.where(hw < .62, np.maximum(nk[2] + .12 - z, armw - .2), -1.); placket = np.minimum(.055 - np.abs(x - .10), np.where((y < 0) & (coat > 0) & (armw < .1), 1., -1.)); gband = np.minimum(gl, .10 - gl)
        s.o = regions(B.obj('doom', rgb('#cfae93')), '#cfae93', [(coat, '#4d3a72'), (placket, '#c6ff4a'), (gl, '#f0702a'), (gband, '#ffc04a')])
        b = Bag(); ez = [B.V0[e].mean(0) for e in B.eye]; s.lens = []
        for c in ez:
            c = c + np.array((np.sign(c[0]) * .05, 0, 0)); R_ = basis((np.sign(c[0]) * .16, -1, .02)); y0 = B.V0[B.eye[0]][:, 1].min(); o = np.array((c[0], y0 + .20, c[2])); M_ = M4(R_, o); b.add(lathe([(-.05, .36), (.16, .36), (.20, .40), (.34, .40), (.38, .36), (.38, .285), (.28, .28)], 32, M_), '#5a5468'); b.add(lathe([(.20, .415), (.22, .43), (.32, .43), (.34, .415)], 32, M_), '#c79a3c'); i0 = b.n; b.add(lathe([(.30, .285), (.35, .22), (.385, .12), (.40, .0)], 32, M_), '#eaff6a', 1.5); s.lens.append((i0, b.n, o, R_))
        c0, c1 = s.lens[0][2], s.lens[1][2]; b.add(tube([c0 + (c1 - c0) * q + np.array((0, -.20 - .06 * math.sin(q * math.pi), .02)) for q in np.linspace(.32, .68, 6)], .055, 8), '#c79a3c'); hv = V[B.w('head') > .6]; cen = np.array([0, hv[:, 1].mean() + .1, ez[0][2]]); a = np.linspace(-math.pi * .30, math.pi * 1.30, 34); R_ = []
        for q in a: d = np.array((math.cos(q), math.sin(q), 0)); m = hv[np.abs(hv[:, 2] - ez[0][2]) < .22]; rr = ((m - cen) @ d).max(); R_.append(cen + d * (rr + .03))
        b.add(tube(np.array(R_), .09, 8), '#2c2a38'); s.gog = b.obj('goggles', auto=35); s.gV = b.V.copy()
        t = Bag()
        for g in ('helper-upper-teeth', 'helper-lower-teeth'): f = B.M.faces(g); u, F = HU.compact(B.V0, f); s.__dict__.setdefault('tu', []).append(u); t.add((B.V0[u], F), '#fff6d6')
        s.teeth = t.obj('teeth'); s.tu = np.concatenate(s.tu)
        # wild hair at the sides and the back
        rs = np.random.RandomState(9); top = hv[:, 2].max(); cen2 = np.array([0, hv[:, 1].mean() + .15, top - 1.15]); hd = hv - cen2; hn = np.linalg.norm(hd, axis=1); R, D, L, T = [], [], [], []
        for i in range(2500):
            e = nrm(rs.normal(0, 1, 3))
            if e[2] > .42 or e[2] < -.45 or -e[1] > .18: continue
            p = hv[np.argmax(hd @ e / hn)]; e = nrm(p - cen2)
            if any(np.linalg.norm(p - q) < .19 for q in R): continue
            R.append(p - e * .04); D.append(e * (1.25, .9, .5) + np.array([0, .25, .55]) + rs.normal(0, .22, 3)); L.append(rs.uniform(.7, 1.35)); T.append(rs.uniform(.15, .24))
        s.H = locks(np.array(R), np.array(D), np.array(L), np.array(T), bend=(0, .1, .25), seed=4, n=7, curl=.5, flat=.4); VV, FF = lockmesh(s.H[0], s.H[1], s.H[2], s.H[4], s.H[5], np.array((0, .1, 1.0))); s.hair = mesh('hair', VV, FF, col=rgb('#d9d4ea'), emi=.012)
        # high collar
        n = 40; a = np.linspace(-math.pi * .5 + .42, math.pi * 1.5 - .42, n); P = []
        for h, r, tk in ((-.25, 1.02, 0), (.30, 1.10, 0), (.95, 1.30, 0), (1.45, 1.52, 0), (1.45, 1.44, 0), (.95, 1.22, 0), (.30, 1.02, 0), (-.25, .94, 0)):
            for q in a: f_ = .5 + .5 * math.sin(q); P.append((nk[0] + math.cos(q) * r * 1.08, nk[1] + .10 + math.sin(q) * r, nk[2] + h * (.55 + .60 * f_)))
        F = np.array([(k * n + j, k * n + j + 1, ((k + 1) % 8) * n + j + 1, ((k + 1) % 8) * n + j) for k in range(8) for j in range(n - 1)]); s.col = mesh('collar', np.array(P), F, col=rgb('#6b5398'), auto=40); s.cV = np.array(P)
    def pose(s, dirs, t=0.0, wild=.15, lens=1.0, xf=(1.0, (0, 0, 0)), **k):
        B = s.B; V = B.pose(dirs, **k); k_, o_ = xf; o_ = np.asarray(o_, float); mv0 = globals()['move']; move = lambda ob, X: mv0(ob, X * k_ + o_); s.xf = (k_, o_); move(s.o, V); rg = lambda b, X: X @ B.R.A[B.R.i[b]][:, :3].T + B.R.A[B.R.i[b]][:, 3]; move(s.gog, rg('head', s.gV)); move(s.teeth, B.X[s.tu]); move(s.col, rg('spine01', s.cV)); P, ss, r, ph, fl_, kk = s.H; q = rg('head', P.reshape(-1, 3)).reshape(P.shape) + (ss ** 1.5)[None, :, None] * np.stack([np.sin(t * 9 + ph), np.cos(t * 7 + ph * 2), np.sin(t * 8 + ph * 3)], -1)[:, None] * wild; move(s.hair, lockmesh(q, ss, r, fl_, kk, B.R.A[B.R.i['head']][:, :3] @ np.array((0, .1, 1.0)))[0])
        e = np.zeros(len(s.gV), np.float32)
        for i, (a, b, *_) in enumerate(s.lens): e[a:b] = 1.5 * (lens if np.isscalar(lens) else lens[i])
        s.gog.data.attributes['Emi'].data.foreach_set('value', e); return V
class Folk:
    """a small person from 1940: Jan or Wanda"""
    def __init__(s, name, woman, suit, trim, hair):
        B = s.B = Body(**(dict(female=1, fmuscle=.3, hip_scale_horiz_less=.3) if woman else dict(male=1, muscle=.6, ideal=.7, torso_vshape=.4)), eyebrows_left_inner_up=.9, eyebrows_right_inner_up=.9, mouth_open=.45, eye_left_opened_up=.8, eye_right_opened_up=.8); V = B.rest; x, y, z = V.T; J = lambda b: B.R.h[B.R.i[b]]; hw = B.w('head', 'jaw', 'neck', 'oris', 'levator', 'special', 'risorius', 'tongue', 'eye', 'temporalis', 'orbicularis'); hand = B.w('finger', 'metacarpal') + .5 * B.w('wrist'); armw = B.w('upperarm', 'lowerarm') + hand; nk = J('neck01')[2]; zh, kn = J('upperleg01.L')[2], J('lowerleg01.L')[2]; no = np.where(armw > .3, -1., 1.)
        s.o = regions(B.obj(name, rgb('#eab893')), '#eab893', [(np.where(hw < .6, np.maximum(nk + .05 - z, armw - .3), -1.), suit), (np.minimum(.30 - np.abs(z - zh - 1.5), no), trim), (np.minimum(kn - .8 - z, no), trim), (np.minimum(np.minimum(nk + .1 - z, z - nk + .22), np.where(armw < .1, 1., -1.)), trim), (hand - .5, '#eab893')])
        e = Bag(); s.eu = []
        for q in B.eye: f = B.M.f[np.isin(B.M.f, q).all(1)]; u, F = HU.compact(B.V0, f); s.eu.append(u); e.add((B.V0[u], F), '#ffffff')
        s.eyes = e.obj(name + 'eyes'); s.eu = np.concatenate(s.eu); p = Bag()
        for q in B.eye: c = B.V0[q]; o = np.array((c[:, 0].mean(), c[:, 1].min() - .004, c[:, 2].mean() + .01)); p.add(superbox(.062, .03, .068, 2, 14, 10), '#17121f', M=M4(t=o))
        s.pup = p.obj(name + 'pup'); s.pV = p.V.copy(); hv = V[B.w('head') > .6]; top = hv[:, 2].max(); cen = np.array([0, hv[:, 1].mean() + .12, top - 1.05]); hd = hv - cen; hn = np.linalg.norm(hd, axis=1); rs = np.random.RandomState(2 + woman); R, D, L, T = [], [], [], []
        for i in range(2500):
            d = nrm(rs.normal(0, 1, 3)); 
            if d[2] < -.5: continue
            q = hv[np.argmax(hd @ d / hn)]; d = nrm(q - cen); fr = -d[1]
            if fr > .28 and d[2] < .58: continue
            if fr > -.12 and d[2] < .10: continue
            if any(np.linalg.norm(q - w) < .24 for w in R): continue
            R.append(q - d * .05); D.append(d * (.9, .5, .7) + np.array([d[0] * .5, .45, .15]) + rs.normal(0, .08, 3)); L.append(rs.uniform(1.9, 2.5) if woman else rs.uniform(.55, .9)); T.append(rs.uniform(.27, .36))
        s.H = locks(np.array(R), np.array(D), np.array(L), np.array(T), bend=(0, .1, -1.2 if woman else -.3), seed=3, n=8, curl=.3, flat=.4); VV, FF = lockmesh(s.H[0], s.H[1], s.H[2], s.H[4], s.H[5], np.array((0, .1, 1.0))); s.hair = mesh(name + 'hair', VV, FF, col=rgb(hair), emi=.012); s.name = name
    def pose(s, dirs, t=0.0, at=(0, 0, 0), size=1.0, look_=(0, 0), **k):
        """stands on its feet at 'at', made smaller by size"""
        B = s.B; V = B.pose(dirs, **k); z0 = V[:, 2].min(); o = np.array((B.J['spine05'][0][0], B.J['spine05'][0][1], z0)); T_ = lambda X: (X - o) * size + np.asarray(at, float); rg = lambda b, X: X @ B.R.A[B.R.i[b]][:, :3].T + B.R.A[B.R.i[b]][:, 3]; move(s.o, T_(V)); move(s.eyes, T_(B.X[s.eu])); move(s.pup, T_(rg('head', s.pV + np.array((look_[0], 0, look_[1]))))); P, ss, r, ph, fl_, kk = s.H; q = rg('head', P.reshape(-1, 3)).reshape(P.shape) + (ss ** 1.5)[None, :, None] * np.stack([np.sin(t * 6 + ph), np.cos(t * 5 + ph), 0 * ph], -1)[:, None] * .08; move(s.hair, T_(lockmesh(q, ss, r, fl_, kk, B.R.A[B.R.i['head']][:, :3] @ np.array((0, .1, 1.0)))[0])); s.T_ = T_; return V
    def hide(s, h): [setattr(o, 'hide_render', bool(h)) for o in (s.o, s.eyes, s.pup, s.hair)]
