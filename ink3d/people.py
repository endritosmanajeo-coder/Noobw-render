# people.py - everybody in the film, made from one body: different clothes, hair, size, faces. And poses with hands that hold things.
from fx import *; import kit as K2D
from model import ell, cap, box, smin, smax, tor, wob, skin_of, Part, mirror, only, tube, join
import model as MO_
ID4 = np.zeros((19, 4)); ID4[:, 0] = 1.
def rebuild(g, m=None, keep=None, add=(), move=None):                                        # takes parts off, puts parts on
    g = dict(g); mm = g['m'].copy() if m is None else m; k = np.ones(len(mm), bool) if keep is None else keep; v = g['v'] if move is None else move(g['v'], g).astype(F)
    if add: j = join(list(add)); j['v'] = j['v'] if move is None else move(j['v'], j).astype(F); o = len(v); g.update(v=np.ascontiguousarray(np.concatenate([v, j['v']])), f=np.ascontiguousarray(np.concatenate([g['f'][k], j['f'] + o])), m=np.concatenate([mm[k], j['m']]), p=np.concatenate([g['p'][k], j['p']]), **{q: np.ascontiguousarray(np.concatenate([g[q], j[q]])) for q in ('n', 'r', 'bi', 'bw')})
    else: g.update(v=np.ascontiguousarray(v), f=np.ascontiguousarray(g['f'][k]), m=mm[k], p=g['p'][k])
    return g
def headw(j): return (j['bw'] * (j['bi'] == BI['head'])).sum(1)
def bulk(ht=1., arm=1., leg=1., hd=1.):                                                      # thicker or thinner around the bones, bigger head
    def fn(v, j):
        v = v.astype(float).copy(); W_ = j['bw']; b = j['bi']; c = np.zeros_like(v); k = np.zeros(len(v))
        for n, nx, s in [('hips', 'spine', ht), ('spine', 'chest', ht), ('chest', 'neck', ht), ('neck', 'head', (1 + ht) / 2)] + [(q + s_, w + s_, z) for s_ in 'LR' for q, w, z in (('cla', 'arm', ht), ('arm', 'fore', arm), ('fore', 'hand', arm), ('thi', 'shi', leg), ('shi', 'foot', leg), ('foot', 'foot', leg))]:
            w = (W_ * (b == BI[n])).sum(1)[:, None]
            if w.max() <= 0: continue
            a, d = J0[n], J0[nx] - J0[n]; ln = d @ d; t = ((v - a) @ d / ln)[:, None] if ln > 1e-9 else np.zeros((len(v), 1)); p = a + d * np.clip(t, -.5, 1.5); c += w * (p + (v - p) * s)
        h = headw(j)[:, None]; q = J0['head'] + (v - J0['head']) * hd; c += h * q; rest = 1 - W_.sum(1)[:, None]; hw = sum((W_ * (b == BI['hand' + s_])).sum(1) for s_ in 'LR')[:, None]; return c + rest * v + hw * v
    return fn
_G = {}
def hair_cap(z0=1.598, k=.95, gx=1.): v, n, f = skin_of(lambda p: smax(ell(p, (0, 1.640, -.024), (.1385 * gx, .150, .1485)), F(z0) + F(k) * p.z - p.y, .012), (-.17, 1.40, -.20), (.17, 1.82, .15), .0062); return Part(v, n, f, 6, only(len(v), 'head'), np.stack([np.arctan2(v[:, 0], v[:, 2] + .02) * 1.6, np.clip((1.80 - v[:, 1]) / .36, 0, 1), np.full(len(v), 41.)], -1), 18)
def lk(a, b, c, r, s=9): return tube([a, b, c], r, 6, 'head', s, part=17 + (s % 2))
def sdf(fn, b0, b1, m, bone, part, h=.0065, r=None): v, n, f = skin_of(fn, b0, b1, h); return Part(v, n, f, m, only(len(v), bone), r, part)
def body(kind, h=.0105):
    if (kind, h) in _G: return _G[kind, h]
    g = MO_.human(h, False); m = g['m'].copy()
    if kind == 'hero': o = rebuild(g, m, g['m'] != 15)
    elif kind == 'bare': m[(m == 10) | (m == 12)] = 4; o = rebuild(g, m, g['m'] != 15); o['hands'] = {k: dict(q, m=np.full(len(q['m']), 4, np.uint8)) for k, q in g['hands'].items()}
    elif kind == 'kid': m[(m == 10) | (m == 12)] = 4; o = rebuild(g, m, (g['m'] != 15) & (g['m'] != 8)); o['hands'] = {k: dict(q, m=np.full(len(q['m']), 4, np.uint8)) for k, q in g['hands'].items()}; o['v'] = np.ascontiguousarray(bulk(1., 1., 1., 1.10)(o['v'], o).astype(F))
    elif kind == 'mimi':
        m[(m == 10) | (m == 12)] = 1; m[m == 3] = 1; m[m == 11] = 1; m[m == 9] = 1; keep = (g['m'] != 6) & (g['m'] != 15) & (g['m'] != 8); A_ = [hair_cap(1.590, 1.0, 1.03)]
        for q in (-1, 1): A_ += [sdf(lambda p: ell(p, (q * .152, 1.700, -.045), (.062, .066, .060)) + F(.006) * wob(p, 45), (min(q * .08, q * .23), 1.61, -.13), (max(q * .08, q * .23), 1.79, .04), 6, 'head', 19 + (q > 0)), sdf(lambda p: tor((p - (q * .112, 1.685, -.040)).rot('z', q * 1.2), (0, 0, 0), .026, .011), (min(q * .06, q * .17), 1.62, -.10), (max(q * .06, q * .17), 1.75, .02), 0, 'head', 21 + (q > 0)), lk((q * .118, 1.68, .040), (q * .142, 1.60, .058), (q * .118, 1.520, .070), .020, 60 + (q > 0))]
        for i, x in enumerate((-.095, -.066, -.036, -.006, .024, .054, .083, .104)): A_.append(lk((x * .6, 1.752 - abs(x) * .25, .052 - abs(x) * .2), (x * 1.08, 1.735 - abs(x) * .25, .150 - abs(x) * .40), (x * 1.18, 1.640 - (i % 2) * .008 - abs(x) * .2, .142 - abs(x) * .50), .031, i))
        o = rebuild(g, m, keep, A_, bulk(1.12, 1.05, 1.08, 1.62)); o['hands'] = {k: dict(q, m=np.full(len(q['m']), 4, np.uint8)) for k, q in g['hands'].items()}
    elif kind == 'mo':
        m[m == 10] = 1; m[m == 12] = 4; keep = (g['m'] != 6) & (g['m'] != 8) & (g['m'] != 15); A_ = [sdf(lambda p: smin(smax(ell(p, (0, 1.690, -.020), (.152, .105, .158)), F(1.665) - p.y, .012), smax(ell(p, (0, 1.672, .105), (.125, .016, .088)), F(.06) - p.z, .01), .01), (-.18, 1.62, -.20), (.18, 1.82, .22), 2, 'head', 18), sdf(lambda p: ell(p, (0, 1.712, .128), (.022, .026, .012)), (-.04, 1.67, .10), (.04, 1.75, .16), 24, 'head', 19, .004)]
        o = rebuild(g, m, keep, A_, bulk(1.34, 1.42, 1.28, 1.02)); o['hands'] = {k: dict(q, m=np.full(len(q['m']), 4, np.uint8)) for k, q in g['hands'].items()}
    else:                                                                                   # mom, doctor: long hair
        m[(m == 10)] = 1; m[m == 12] = 4; keep = (g['m'] != 6) & (g['m'] != 8) & (g['m'] != 15); A_ = [hair_cap(1.585, 1.0, 1.02)] + [lk((q * .10, 1.72, .045), (q * .165, 1.60, .055), (q * (.13 if kind == 'mom' else .150), 1.40, .055), .034, 60 + (q > 0)) for q in (-1, 1)] + [lk((-.02, 1.765, .05), (q * .10, 1.745, .125), (q * .125, 1.63, .100), .036, 7 + q) for q in (-1, 1)]
        A_ += [lk((0, 1.72, -.14), (.04, 1.62, -.26), (.03, 1.36, -.20), .062, 33)] if kind == 'mom' else [lk((x, 1.70, -.10), (x * 1.5, 1.58, -.17), (x * 1.5, 1.40, -.13), .052, 33 + i) for i, x in enumerate((-.10, -.05, 0, .05, .10))]
        o = rebuild(g, m, keep, A_, bulk(.96, .92, .95, 1.0)); o['hands'] = {k: dict(q, m=np.full(len(q['m']), 4, np.uint8)) for k, q in g['hands'].items()}
    _G[kind, h] = o; return o
SK = (246, 200, 168); HB = (38, 34, 56)
LOOK = dict(hero=dict(col=COOL, size=1., face=dict(skin=SK, hair=HB, iris=(60, 170, 200))), bare=dict(col=COOL, size=1., face=dict(skin=SK, hair=HB, iris=(60, 170, 200))),
  kid=dict(col=dict(style=1., pal={**COOL['pal'], 1: (92, 112, 156), 2: (58, 66, 104), 3: (70, 66, 86), 11: (200, 196, 206), 9: (236, 236, 240)}), size=.87, face=dict(skin=SK, hair=HB, iris=(60, 170, 200), plaster=0)),
  mimi=dict(col=dict(style=3., pal={0: (232, 70, 84), 1: (255, 206, 92), 2: (255, 236, 180), 4: (250, 208, 178), 5: (250, 208, 178), 6: HB, 7: (122, 134, 220), 9: (255, 250, 236), 14: (255, 255, 255)}), size=.60, face=dict(skin=(250, 208, 178), hair=HB, iris=(60, 170, 170), cute=1, plaster=0, blush=1., brow=-.3)),
  mo=dict(col=dict(style=4., pal={0: (240, 196, 84), 1: (58, 78, 138), 2: (40, 52, 98), 3: (44, 50, 84), 4: (150, 98, 72), 5: (150, 98, 72), 6: (50, 38, 46), 7: (110, 90, 100), 8: (240, 196, 84), 9: (60, 56, 70), 11: (46, 42, 58), 15: (36, 32, 48)}), size=1.13, face=dict(skin=(150, 98, 72), hair=(50, 38, 46), iris=(96, 62, 40), plaster=0, stache=1, brow=.3)),
  mom=dict(col=dict(style=2.3, pal={0: (236, 150, 160), 1: (120, 170, 206), 2: (70, 100, 140), 3: (70, 82, 118), 4: SK, 5: SK, 6: HB, 7: (122, 134, 220), 9: (250, 250, 250), 11: (236, 236, 240), 14: (246, 246, 250), 15: (70, 60, 80)}), size=.95, face=dict(skin=SK, hair=HB, iris=(60, 140, 170), plaster=0, brow=-.2, tired=.6)),
  doc=dict(col=dict(style=2.3, pal={0: (110, 190, 190), 1: (244, 247, 252), 2: (214, 222, 234), 3: (74, 92, 124), 4: (176, 118, 86), 5: (176, 118, 86), 6: (44, 30, 40), 7: (120, 96, 110), 9: (250, 250, 250), 11: (90, 80, 96), 14: (110, 190, 190), 15: (70, 60, 80)}), size=.97, face=dict(skin=(176, 118, 86), hair=(44, 30, 40), iris=(90, 60, 40), plaster=0, brow=-.3, glasses=1)))
def topless(g): k = ~np.isin(g['p'], (7, 8, 9, 10, 11, 12)); return dict(g, f=np.ascontiguousarray(g['f'][k]), m=g['m'][k], p=g['p'][k])       # without legs: for people under a blanket
def armsonly(g): b = [BI[n + s] for s in 'LR' for n in ('arm', 'fore', 'hand')]; w = (g['bw'] * np.isin(g['bi'], b)).sum(1); k = (w[g['f']] > .55).all(1); return dict(g, f=np.ascontiguousarray(g['f'][k]), m=g['m'][k], p=g['p'][k])       # only the arms: for pictures through his own eyes
class Who(Actor):
    def __init__(s, kind, h=.0105, seed=0, bed=0): L_ = LOOK[kind]; s.g = body(kind, h); s.g = armsonly(s.g) if bed == 2 else topless(s.g) if bed else s.g; s.col, s.size, s.kind = L_['col'], L_['size'], kind; s.fk_ = L_['face']; s.face = None; s.flash = 0.; s.seed = seed; s.tails = [Tail(s, i) for i in range(2)] if kind in ('hero', 'bare') and bed != 2 else []; s.hl = s.hr = 'fist'; s.buf = {}
    def look(s, **k): s.face = face(**{**s.fk_, **k}); return s
STAND = lambda: (Clip('135_01').at(.3)[0].astype(float), Clip('135_01').at(.3)[1])
_st = [None]
def rest():                                                                                 # standing straight, arms down, looking to +z
    if _st[0] is None: K = Clip('135_01'); q, r = K.at(.3); q, r = place(q, r, (0, 0, 0), -K.yaw(.3)); _st[0] = q.astype(float), r
    return _st[0][0].copy(), _st[0][1].copy()
def turnall(q, r, axis, a, c): e = ax(axis, a); R_ = qm(e[None])[0]; return qmul(np.tile(e, (19, 1)), q), R_ @ (r - np.array(c)) + np.array(c)
def grab(q, r, side, target, size=1., pole=(0, -1, -.3), hand=None):                            # an arm reaches for a point (target in world, r = hips in world)
    a, b, c = BI['arm' + side], BI['fore' + side], BI['hand' + side]; f_ = lambda q_: fk(q_, np.zeros(3))[0] * size + r; p = f_(q); S_, T_ = p[a], np.array(target, float); l1, l2 = np.linalg.norm(p[b] - p[a]), np.linalg.norm(p[c] - p[b]); d = T_ - S_; n = np.linalg.norm(d); n2 = min(n, (l1 + l2) * .998); u = d / (n + 1e-9); x = (l1 * l1 + n2 * n2 - l2 * l2) / (2 * n2); h_ = math.sqrt(max(0, l1 * l1 - x * x)); po = np.array(pole, float); po = nrm(po - u * (po @ u)); E_ = S_ + u * x + po * h_; T_ = S_ + u * n2
    def to(q, i, d1): d0 = nrm(f_(q)[{a: b, b: c}[i]] - f_(q)[i]); v = np.cross(d0, nrm(d1)); an = math.atan2(np.linalg.norm(v), float(d0 @ nrm(d1))); return q if an < 1e-5 else bend(q, **{BN[i]: (v if np.linalg.norm(v) > 1e-9 else (0, 0, 1), an)})
    q = to(q, a, E_ - S_); q = to(q, b, T_ - f_(q)[b]); return q if hand is None else bend(q, **{'hand' + side: hand})
def noeyes(b): k = b['m'] != 14; return dict(b, f=np.ascontiguousarray(b['f'][k]), m=b['m'][k], p=b['p'][k])
_NE = {}
def golden(g, k, eyes=1.):                                                                    # k: the night inside becomes warm. eyes 0: we draw them ourselves
    b = g.__dict__.setdefault('g_full', g.g); g.g = b if eyes > .06 else _NE.setdefault(id(b), noeyes(b)); p = g.d0['col']['pal']; m_ = lambda a, b, q: tuple(int(lerp(x, y, q)) for x, y in zip(a, b)); g.col = dict(g.d0['col'], pal={**p, 13: m_(p[13], (330, 310, 290), k), 11: m_(p[11], (255, 220, 130), k), 14: m_((24, 18, 52), (255, 255, 255), eyes)}); return g
def softeyes(V, g, blink=0., col=(255, 250, 230), s=1., lx=0., ly=0.):                          # round and friendly, not two cuts of light any more
    for q in (-1, 1):
        c = np.array([q * .050 + lx, .128 + ly, .112]); P_ = g.bone('head', c); n = g.bone('head', c + np.array([q * .03, 0, .1])) - P_
        if n @ (np.asarray(V.eye) - P_) <= .12 * np.linalg.norm(n) * np.linalg.norm(np.asarray(V.eye) - P_): continue
        L_ = [V.pt(g.bone('head', c + np.array([cos(a) * .0165 * s, sin(a) * .0245 * s * max(.10, 1 - blink), -.010 * abs(cos(a))]))) for a in np.linspace(0, 2 * pi, 15)[:-1]]; o = V.pt(P_)
        if min(z[2] for z in L_) < .2: continue
        r_ = V.f / o[2] * g.size * .024; T2.glow(V.c, o[0], o[1], r_ * 4.2, (200, 190, 255), .55); V.c.drawPath(poly([(z[0], z[1]) for z in L_], True), T2.fil(col, 1, False))
# ---------- things that shine and break
def strips(P_, W_, eye):                                                                     # ribbons that look at the camera. P_: (n, k, 3) points, W_: (n, k) width
    n, k, _ = P_.shape; T_ = np.gradient(P_, axis=1); sd = np.cross(T_, np.asarray(eye, float) - P_); sd /= np.linalg.norm(sd, axis=2, keepdims=True) + 1e-9; V_ = np.stack([P_ - sd * W_[..., None], P_ + sd * W_[..., None]], 2).reshape(-1, 3); i = (np.arange(n)[:, None] * k + np.arange(k - 1)[None]).reshape(-1) * 2; f_ = np.concatenate([np.stack([i, i + 1, i + 2], 1), np.stack([i + 1, i + 3, i + 2], 1), np.stack([i, i + 2, i + 1], 1), np.stack([i + 1, i + 2, i + 3], 1)]); N_ = np.tile([0, 1., 0], (len(V_), 1)); return dict(v=np.ascontiguousarray(V_.astype(F)), n=N_.astype(F), r=np.zeros((len(V_), 3), F), f=np.ascontiguousarray(f_.astype(np.int32)), m=np.full(len(f_), 14, np.uint8), p=np.zeros(len(f_), np.uint8))
def aura(a, t, k, eye, col=(96, 250, 232), n=64, h=.62, wind=(0, 0, 0)):                        # power: flames around the whole body
    if k <= .02: return []
    rs = np.random.default_rng(7); bn = rs.integers(0, 19, n); of = rs.normal(0, .06, (n, 3)); ph = rs.random(n); u = (t * (1.7 + ph * .9) + ph * 7) % 1; base = a.p[bn] + of * a.size; H_ = h * a.size * k * (.45 + .9 * ph) * np.sin(pi * u) ** .6; s = np.linspace(0, 1, 7); w = np.array(wind, float) * .05; P_ = base[:, None] + (np.array([0, 1., 0]) + w)[None, None] * (H_[:, None] * s[None])[..., None] + np.stack([np.sin(t * 13 + ph[:, None] * 40 + s[None] * 5), 0 * s[None] + 0 * ph[:, None], np.cos(t * 11 + ph[:, None] * 30 + s[None] * 5)], -1) * (s[None] * H_[:, None] * .22)[..., None]; near = np.linalg.norm(np.asarray(eye) - a.p[1]) < 2.4 * a.size; W_ = (.030 if near else .046) * a.size * k * (1 - s[None]) ** .8 * (.5 + .8 * ph[:, None]) * np.sin(pi * u)[:, None] ** .5
    back = P_ - nrm(np.asarray(eye) - a.p[1])[None, None] * .16 * a.size; o = [(strips(back, W_ * 1.9, eye), {14: col}, 1., 0)]; j = slice(0, n // 3); o.append((strips(back[j] + nrm(np.asarray(eye) - a.p[1]) * .03 * a.size, W_[j] * .8, eye), {14: (236, 255, 252)}, 1., 0)); return o
def cracks(c, r, k, seed=1, col=(150, 120, 255)):                                            # the roof breaks: lines run away from the blow
    if k <= 0: return []
    rs = np.random.default_rng(seed); Q_ = []
    def ray(p, a, l, w, dp=0):
        x = [np.array(p, float)]; n = max(3, int(l / (.22 * r / 2)))
        for i in range(n): a += rs.normal(0, .30); x.append(x[-1] + np.array([cos(a), 0, sin(a)]) * l / n)
        Q_.append((np.array(x), w)); [ray(x[int(len(x) * q)], a + rs.choice([-1, 1]) * rs.uniform(.5, 1.), l * .45, w * .6, dp + 1) for q in (.4, .65)] if dp < 2 else None
    [ray(c, i * 2 * pi / 9 + rs.normal(0, .15), r * rs.uniform(.6, 1.1), .055 * r / 2) for i in range(9)]; m, m2 = Mesh(), Mesh()
    for x, w in Q_:
        d = np.linalg.norm(x - np.array(c), axis=1); L_ = r * 1.6 * k; x = x[d < L_]
        if len(x) < 2: continue
        t_ = np.gradient(x, axis=0); s = np.stack([-t_[:, 2], 0 * t_[:, 0], t_[:, 0]], 1); s /= np.linalg.norm(s, axis=1, keepdims=True) + 1e-9; ww = w * (1 - np.linspace(0, 1, len(x)) ** 1.5 * .9)
        for M_, z, y in ((m, 1., .016), (m2, .42, .020)): v = np.stack([x - s * (ww * z)[:, None], x + s * (ww * z)[:, None]], 1).reshape(-1, 3); v[:, 1] = y; i = np.arange(len(x) - 1) * 2; f_ = np.concatenate([np.stack([i, i + 1, i + 2], 1), np.stack([i + 1, i + 3, i + 2], 1)]); a_ = np.cross(v[f_[0, 1]] - v[f_[0, 0]], v[f_[0, 2]] - v[f_[0, 0]])[1]; M_.add(v, np.tile([0, 1., 0], (len(v), 1)), f_ if a_ > 0 else f_[:, [0, 2, 1]], 14)
    return [(m.done(), {14: (22, 12, 34)}, 1., 0), (m2.done(), {14: col}, 1., 0)] if m.V else []
def ring3(c, r, w, col=(190, 255, 250), y=.03, n=48): a = np.linspace(0, 2 * pi, n + 1); v = np.concatenate([np.stack([np.cos(a) * (r - w), a * 0, np.sin(a) * (r - w)], 1), np.stack([np.cos(a) * r, a * 0, np.sin(a) * r], 1)]) + np.array([c[0], c[1] + y, c[2]]); i = np.arange(n); f_ = np.concatenate([np.stack([i, i + n + 2, i + n + 1], 1), np.stack([i, i + 1, i + n + 2], 1)]); f_ = np.concatenate([f_, f_[:, [0, 2, 1]]]); return (Mesh().add(v, np.tile([0, 1., 0], (len(v), 1)), f_, 14).done(), {14: col}, 1., 0)
def zap(V, a, b, t, col=(120, 255, 240), n=9, amp=.10, w=5., a_=1., seed=0):                     # electricity between two points
    rs = np.random.default_rng(int(t * 24) * 31 + seed); a, b = np.array(a, float), np.array(b, float); P_ = [a + (b - a) * i / n + (rs.normal(0, amp, 3) if 0 < i < n else 0) for i in range(n + 1)]; q = [V.pt(p) for p in P_]
    if any(p[2] < .1 for p in q): return
    pa = poly([(p[0], p[1]) for p in q], False); [V.c.drawPath(pa, T2.stk(cc, w * z, aa * a_, False, mode=PLUS)) for cc, z, aa in ((col, 3.4, .28), (col, 1.4, .8), ((255, 255, 255), .55, 1.))]
def sparks_(V, p, t, n=40, s=1., seed=5, col=(255, 230, 160), life=.6, v=(0, 0, 0)):              # hot dots with tails
    if t < 0 or t > life: return
    rs = np.random.default_rng(seed); d = rs.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); sp = rs.uniform(2, 9, n) * s; f_ = lambda i, u: np.array(p) + (d[i] * sp[i] + np.array(v)) * (1 - math.exp(-4 * u)) / 4 + np.array([0, -6., 0]) * u * u * .5; a = (1 - t / life)
    for i in range(n): q, o = V.pt(f_(i, t)), V.pt(f_(i, max(0, t - .035))); q[2] > .2 and o[2] > .2 and V.c.drawLine(q[0], q[1], o[0], o[1], T2.stk(mix(col, (255, 255, 255), .5 * a), max(.6, .012 * s * V.f / q[2]), a, False, mode=PLUS))
def zoomblur(a, x, y, k, n=5):                                                              # the whole picture rushes to the hit
    if k < .002: return
    acc = a.astype(np.uint16); h, w = a.shape[:2]
    for i in range(1, n): z = 1 + k * i / (n - 1); M_ = np.array([[z, 0, x * (1 - z)], [0, z, y * (1 - z)]], np.float32); acc += cv2.warpAffine(a, M_, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    a[:] = (acc // n).astype(np.uint8)
