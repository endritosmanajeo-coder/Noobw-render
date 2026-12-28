# model.py - builds our people out of soft shapes (signed distances -> skin of triangles), with bones. All from our own head.
import numpy as np, os, sys, time, pickle; from skimage.measure import marching_cubes; from math import *
F = np.float32
def vec(*a): return np.array(a, F)
class P:                                                                                    # points of a grid
    def __init__(s, X, Y, Z): s.x, s.y, s.z = X, Y, Z
    def __sub__(s, c): return P(s.x - F(c[0]), s.y - F(c[1]), s.z - F(c[2]))
    def rot(s, ax, a):
        c, n = F(cos(a)), F(sin(a)); x, y, z = s.x, s.y, s.z
        return P(x, c * y + n * z, c * z - n * y) if ax == 'x' else P(c * x - n * z, y, c * z + n * x) if ax == 'y' else P(c * x + n * y, c * y - n * x, z)
    def mir(s): return P(np.abs(s.x), s.y, s.z)
ln = lambda x, y, z: np.sqrt(x * x + y * y + z * z)
def ell(p, c, r): q = p - c; a = ln(q.x / F(r[0]), q.y / F(r[1]), q.z / F(r[2])); b = ln(q.x / F(r[0] ** 2), q.y / F(r[1] ** 2), q.z / F(r[2] ** 2)) + F(1e-6); return a * (a - 1) / b
def box(p, c, h, r=.01): q = p - c; a, b, d = np.abs(q.x) - F(h[0] - r), np.abs(q.y) - F(h[1] - r), np.abs(q.z) - F(h[2] - r); return ln(np.maximum(a, 0), np.maximum(b, 0), np.maximum(d, 0)) + np.minimum(np.maximum(a, np.maximum(b, d)), 0) - F(r)
def cap(p, a, b, ra, rb=None):
    rb = ra if rb is None else rb; a, b = vec(*a), vec(*b); d = b - a; q = p - a; t = np.clip((q.x * d[0] + q.y * d[1] + q.z * d[2]) / F(d @ d), 0, 1); return ln(q.x - d[0] * t, q.y - d[1] * t, q.z - d[2] * t) - (F(ra) + F(rb - ra) * t)
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / F(k), 0, 1); return b + (a - b) * h - F(k) * h * (1 - h)
def smax(a, b, k): return -smin(-a, -b, k)
def tor(p, c, R, r, sx=1., sz=1., tilt=0.): q = (p - c).rot('x', tilt); return np.sqrt((np.sqrt((q.x / F(sx)) ** 2 + (q.z / F(sz)) ** 2) - F(R)) ** 2 + q.y ** 2) - F(r)
_rs = np.random.default_rng(5); _nw = _rs.normal(size=(9, 3)) * 1.0; _np = _rs.uniform(0, 6.28, 9)
def wob(p, f): return sum(np.sin(p.x * F(w[0] * f) + p.y * F(w[1] * f) + p.z * F(w[2] * f) + F(h)) for w, h in zip(_nw, _np)) / 9
def skin_of(fn, b0, b1, h):
    n = [int(ceil((b1[i] - b0[i]) / h)) + 1 for i in range(3)]; ax = [np.asarray(b0[i] + np.arange(n[i]) * h, F) for i in range(3)]; X, Y, Z = np.meshgrid(*ax, indexing='ij'); d = fn(P(X, Y, Z)); d = np.pad(d, 1, constant_values=1.); v, f, nn, _ = marching_cubes(d, 0., spacing=(h, h, h)); v = v + np.array(b0) - h
    e = F(h * .7); q = lambda dx, dy, dz: fn(P(v[:, 0].astype(F) + dx, v[:, 1].astype(F) + dy, v[:, 2].astype(F) + dz)); g = np.stack([q(e, 0, 0) - q(-e, 0, 0), q(0, e, 0) - q(0, -e, 0), q(0, 0, e) - q(0, 0, -e)], -1); g /= np.linalg.norm(g, axis=1, keepdims=True) + 1e-9
    a = v[f[:, 1]] - v[f[:, 0]]; b = v[f[:, 2]] - v[f[:, 0]]; c = np.cross(a, b); w = np.einsum('ij,ij->i', c, g[f[:, 0]]) < 0; f = f.copy(); f[w] = f[w][:, [0, 2, 1]]; return v.astype(F), g.astype(F), f.astype(np.int32)
# ---- bones: rest position, arms half down. +x is his left side, +z is the front
BN = ['hips', 'spine', 'chest', 'neck', 'head', 'claL', 'armL', 'foreL', 'handL', 'claR', 'armR', 'foreR', 'handR', 'thiL', 'shiL', 'footL', 'thiR', 'shiR', 'footR']; BI = {n: i for i, n in enumerate(BN)}
A = .80                                                                                     # angle of the arms below the horizontal
def joints(hs=1.):
    J = dict(hips=(0, .94, 0), spine=(0, 1.04, -.005), chest=(0, 1.19, -.01), neck=(0, 1.405, -.012), head=(0, 1.475, .0), claL=(.03, 1.36, 0), armL=(.165, 1.355, -.01)); ux, uy = cos(A), -sin(A); a = J['armL']; J['foreL'] = (a[0] + .265 * ux, a[1] + .265 * uy, -.012); J['handL'] = (a[0] + .515 * ux, a[1] + .515 * uy, .0); J['thiL'] = (.092, .90, 0); J['shiL'] = (.105, .485, .004); J['footL'] = (.110, .085, -.018)
    for n in list(J): n.endswith('L') and J.__setitem__(n[:-1] + 'R', (-J[n][0],) + J[n][1:])
    return {n: np.array(J[n], float) for n in BN}
def ss(a, b, x): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
J0 = joints(); LEG, SHO, HEAD = 1.10, .020, .90
def warp(v, wh=None):                                                                       # rest shape -> grown up shape. wh: how much a point belongs to the head
    v = np.array(v, float); y = v[..., 1].copy(); v[..., 0] += np.sign(v[..., 0]) * SHO * ss(.05, .17, np.abs(v[..., 0])) * ss(1.02, 1.28, y) + np.sign(v[..., 0]) * SHO * ss(.17, .30, np.abs(v[..., 0])) * (1 - ss(1.02, 1.28, y)) * ss(.80, .9, y) * (np.abs(v[..., 0]) > .235); v[..., 1] = np.where(y < .94, y * LEG, y + .94 * (LEG - 1))
    if wh is not None: c = np.array([0, 1.475 + .94 * (LEG - 1), 0]); k = (1 + (HEAD - 1) * wh)[..., None]; v = c + (v - c) * k
    return v
PAR = dict(spine='hips', chest='spine', neck='chest', head='neck', claL='chest', armL='claL', foreL='armL', handL='foreL', claR='chest', armR='claR', foreR='armR', handR='foreR', thiL='hips', shiL='thiL', footL='shiL', thiR='hips', shiR='thiR', footR='shiR')
def chain(v, bones, rs):                                                                    # soft change from one bone to the next
    n = len(v); W = np.zeros((n, 19), F); k = np.ones(n)
    for i, b in enumerate(bones):
        if i + 1 < len(bones): j = J0[bones[i + 1]]; d0 = j - J0[b]; nxt = J0[bones[i + 2]] - j if i + 2 < len(bones) else d0; d = d0 / np.linalg.norm(d0) + nxt / np.linalg.norm(nxt); d /= np.linalg.norm(d); s = ss(-rs[i], rs[i], (v - j) @ d); W[:, BI[b]] += k * (1 - s); k = k * s
        else: W[:, BI[b]] += k
    return W
def pack(W): i = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, i, 1); return i.astype(np.int32), (w / w.sum(1, keepdims=True)).astype(F)
class Part:
    def __init__(s, v, n, f, mat, W, r=None, part=0): s.v, s.n, s.f, s.r = v, n, f, (v if r is None else r).astype(F); s.m = np.full(len(f), mat, np.uint8) if np.isscalar(mat) else mat.astype(np.uint8); s.W = W; s.p = np.full(len(f), part, np.uint8)
def mirror(q, part=None):
    S = np.array([-1, 1, 1], F); W = q.W.copy()
    for a in ('cla', 'arm', 'fore', 'hand', 'thi', 'shi', 'foot'): W[:, [BI[a + 'L'], BI[a + 'R']]] = W[:, [BI[a + 'R'], BI[a + 'L']]]
    o = Part(q.v * S, q.n * S, q.f[:, [0, 2, 1]], 0, W, q.r * (S if q.r is not None and np.allclose(q.r, q.v) else 1)); o.m = q.m.copy(); o.p = np.full(len(q.f), q.p[0] + 1 if part is None else part, np.uint8); return o
def join(L):
    v = np.concatenate([q.v for q in L]); n = np.concatenate([q.n for q in L]); r = np.concatenate([q.r for q in L]); o = np.cumsum([0] + [len(q.v) for q in L[:-1]]); f = np.concatenate([q.f + k for q, k in zip(L, o)]); bi, bw = pack(np.concatenate([q.W for q in L])); W_ = np.concatenate([q.W for q in L]); return dict(v=warp(v, W_[:, BI['head']]).astype(F), n=n, r=r, f=np.ascontiguousarray(f.astype(np.int32)), m=np.concatenate([q.m for q in L]), p=np.concatenate([q.p for q in L]), bi=np.ascontiguousarray(bi), bw=np.ascontiguousarray(bw))
def only(n, b): W = np.zeros((n, 19), F); W[:, BI[b]] = 1; return W
def tube(Pt, rad, mat, bone, seed=0, flat=.55, m=8, part=9, twist=0., W=None):                  # one lock of hair, thick in the middle, sharp at the end
    Pt = np.asarray(Pt, float); k = 12; t = np.linspace(0, 1, k); n = len(Pt) - 1; from_ = np.array([np.sum([comb(n, i) * (1 - u) ** (n - i) * u ** i * Pt[i] for i in range(n + 1)], 0) for u in t]); T = np.gradient(from_, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); ref = from_[0] - np.array([0, 1.60, 0]); ref /= np.linalg.norm(ref) + 1e-9; V, N, R_ = [], [], []
    for i in range(k):
        u = np.cross(T[i], ref); u /= np.linalg.norm(u) + 1e-9; w = np.cross(u, T[i]); r = rad * (sin(pi * min(1, .28 + t[i] * .62)) ** .8) * (1 - t[i] ** 3.2)
        for j in range(m): a = 2 * pi * j / m + twist * t[i]; d = u * cos(a) + w * sin(a) * flat; V.append(from_[i] + d * r); q = u * cos(a) + w * sin(a) / flat * .8; N.append(q / np.linalg.norm(q)); R_.append((cos(a) * .5 + .5, t[i], seed))
    f = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + j) for i in range(k - 1) for j in range(m)] + [((i + 1) * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m) for i in range(k - 1) for j in range(m)]; V, N, f = np.array(V, F), np.array(N, F), np.array(f, np.int32); a, b, c = V[f[0, 0]], V[f[0, 1]], V[f[0, 2]]; f = f if np.cross(b - a, c - a) @ N[f[0, 0]] > 0 else f[:, [0, 2, 1]]; return Part(V, N, f, mat, only(len(V), bone) if W is None else W(V), np.array(R_, F), part)
from math import comb
def _unused(): pass
def human(h=.0085, hood=True, kind='bear', big=1., cache=True):
    fn_ = f'cache_{kind}_{int(hood)}_{int(h * 1e4)}.pkl'
    if cache and os.path.exists(fn_) and os.path.getmtime(fn_) > os.path.getmtime(__file__): return pickle.load(open(fn_, 'rb'))
    L = []; ux, uy = cos(A), -sin(A); sh, el, wr = J0['armL'], J0['foreL'], J0['handL']; al = lambda t: sh + np.array([ux, uy, 0]) * t
    # body of the hoodie
    def torso(p):
        q = p.mir(); d = ell(p, (0, 1.235, -.012), (.178, .175, .118)); d = smin(d, ell(p, (0, 1.04, -.002), (.150, .16, .104)), .10); d = smin(d, ell(q, (.120, 1.325, -.014), (.075, .062, .07)), .06); d = smin(d, cap(p, (0, 1.36, -.02), (0, 1.43, -.012), .070, .062), .05); hem = tor(p, (0, .938, 0), .143, .028, 1.08, .82); d = smin(d, hem, .022); d = smax(d, .905 - p.y, .02); w = np.exp(-((p.y - 1.0) / F(.075)) ** 2) + .6 * np.exp(-((p.y - 1.29) / F(.08)) ** 2) * np.clip(q.x * 9 - .5, 0, 1); return d + F(.0075) * np.sin(p.y * 95 + 9 * wob(p, 7) + 3 * p.x) * w + F(.004) * wob(p, 26)
    v, n, f = skin_of(torso, (-.24, .89, -.17), (.24, 1.47, .17), h); W = chain(v, ['hips', 'spine', 'chest', 'neck'], [.07, .08, .05]); k = (ss(.09, .17, np.abs(v[:, 0])) * ss(1.17, 1.32, v[:, 1])).astype(F); 
    for s, b, a in ((1, 'claL', 'armL'), (-1, 'claR', 'armR')): q = k * (v[:, 0] * s > 0); W *= (1 - q)[:, None]; e = ss(.13, .22, v[:, 0] * s); W[:, BI[b]] += q * (1 - e * .6); W[:, BI[a]] += q * e * .6
    L.append(Part(v, n, f, 1, W, part=0))
    # sleeve, pushed up to the elbow, many folds
    def sleeve(p):
        a, b = al(.0), al(.375); d = cap(p, al(-.005), al(.27), .066, .058); d = smin(d, cap(p, al(.27), b, .060, .060), .02); t = (p.x - F(sh[0])) * F(ux) + (p.y - F(sh[1])) * F(uy); cuff = np.abs(t - F(.385)) - F(.020); q = p - al(.385); rad = np.sqrt(np.maximum(ln(q.x, q.y, q.z) ** 2 - (q.x * F(ux) + q.y * F(uy)) ** 2, 0)); d = smin(d, np.maximum(rad - F(.060), cuff), .012); w = np.exp(-((t - .27) / F(.075)) ** 2) * 1.2 + np.exp(-((t - .34) / F(.05)) ** 2) * .9 + .45 * np.exp(-((t - .05) / F(.06)) ** 2); return smax(d + F(.0068) * np.sin(t * 150 + 7 * wob(p, 9)) * w + F(.004) * wob(p, 24), t - F(.405), .006)
    v, n, f = skin_of(sleeve, (.07, .98, -.10), (.52, 1.47, .09), h); q = Part(v, n, f, 1, chain(v, ['claL', 'armL', 'foreL'], [.05, .055])); r = v.copy(); q.r = np.stack([r[:, 0], r[:, 1] + 3, r[:, 2]], -1); q.p[:] = 1; L += [q, mirror(q, 2)]
    # forearm with bandage, glove
    fore = lambda p: cap(p, al(.36), al(.505), .040, .030) + F(.0012) * np.sin(((p.x - F(sh[0])) * F(ux) + (p.y - F(sh[1])) * F(uy)) * 420)
    v, n, f = skin_of(fore, (.36, .93, -.06), (.58, 1.15, .06), h * .8); W = chain(v, ['foreL', 'handL'], [.02]); t = (v - sh) @ np.array([ux, uy, 0]); r = np.stack([v[:, 2], t, v[:, 0] * 0], -1); q = Part(v, n, f, 10, W, r, 3); L += [q, mirror(q, 4)]
    def fist(p):
        q = (p - wr).rot('z', -A); d = box(q, (.047, 0, .004), (.045, .019, .042), .016)                      # x along the arm, y back of the hand, z thumb side
        for i in range(4): z = .031 - i * .0205; d = smin(d, cap(q, (.082, .010, z), (.098, -.012, z), .0125, .0125), .006); d = smin(d, cap(q, (.098, -.012, z), (.070, -.032, z), .0115, .011), .005); d = smin(d, cap(q, (.070, -.032, z), (.050, -.022, z), .010), .005)
        d = smin(d, cap(q, (.030, -.006, .044), (.062, -.030, .046), .0145, .0125), .010); return smin(d, cap(q, (.062, -.030, .046), (.084, -.040, .022), .0125, .0105), .006)
    def openh(p):
        q = (p - wr).rot('z', -A); d = box(q, (.045, 0, .0), (.044, .016, .040), .014)
        for i in range(4): z = .031 - i * .0205; g = (z - .001) * 5.2; l = (.066, .074, .070, .056)[i]; a = (.084, .0, z); m = (.084 + l * .5, -.002, z + g * l * .5); e = (.084 + l, -.012, z + g * l); d = smin(d, cap(q, a, m, .0118, .0108), .007); d = smin(d, cap(q, m, e, .0108, .0088), .004)
        d = smin(d, cap(q, (.022, -.004, .036), (.052, -.010, .068), .0145, .012), .010); return smin(d, cap(q, (.052, -.010, .068), (.078, -.014, .086), .012, .0095), .004)
    for nm, g in (('fist', fist), ('open', openh)):
        v, n, f = skin_of(g, (wr[0] - .05, wr[1] - .19, -.075), (wr[0] + .19, wr[1] + .06, .115), .0052); t = (v - wr) @ np.array([ux, uy, 0]); mt = np.where(t[f].mean(1) < .068, 12, 4); q = Part(v, n, f, mt, only(len(v), 'handL'), v, 5); L.append((nm, q, mirror(q, 6)))
    # trousers
    hp, kn, an = J0['thiL'], J0['shiL'], J0['footL']
    def leg(p):
        d = cap(p, (.088, .885, -.004), kn + [.0, .02, .006], .098, .073); d = smin(d, cap(p, kn, an + [0, .075, .004], .071, .066), .035); d = smin(d, ell(p, (.056, .900, -.004), (.098, .080, .100)), .05); d = smax(d, p.y - F(.948), .01); d = smin(d, box(p.rot('y', .0), (.182, .655, .006), (.022, .075, .058), .012), .012); y = p.y; w = np.exp(-((y - .49) / F(.075)) ** 2) + 1.5 * np.exp(-((y - .165) / F(.055)) ** 2) + .5 * np.exp(-((y - .82) / F(.06)) ** 2); d = d + F(.0085) * np.sin(y * 105 + 8 * wob(p, 7) + 2 * p.z) * w + F(.0045) * wob(p, 22); return smax(d, .135 - y, .01)
    v, n, f = skin_of(leg, (-.06, .12, -.14), (.24, 1.0, .13), h); W = chain(v, ['hips', 'thiL', 'shiL'], [.075, .06]); k = ss(.03, -.03, v[:, 0]).astype(F) * .5; b = W[:, BI['thiL']] * k; W[:, BI['thiL']] -= b; W[:, BI['thiR']] += b; q = Part(v, n, f, 3, W, part=7); L += [q, mirror(q, 8)]
    # shoes: high, thick sole
    def shoe(p):
        q = (p - (an[0], 0, 0)).rot('y', -.12); d = ell(q, (0, .062, .035), (.047, .052, .125)); d = smin(d, ell(q, (0, .055, .115), (.049, .040, .062)), .03); d = smin(d, cap(q, (0, .075, -.030), (0, .165, -.022), .049, .055), .035); d = smax(d, q.y - F(.178), .012); d = smin(d, box(q, (0, .083, .075), (.022, .010, .055), .008) , .012); return np.maximum(d, .030 - q.y)
    sole = lambda p: smax(smin(ell((p - (an[0], 0, 0)).rot('y', -.12), (0, .02, .080), (.057, .09, .100)), ell((p - (an[0], 0, 0)).rot('y', -.12), (0, .02, -.022), (.052, .09, .072)), .05), np.abs(p.y - F(.0195)) - F(.0195), .008)
    for g, m, b1 in ((shoe, 11, .19), (sole, 9, .05)): v, n, f = skin_of(g, (.02, -.01, -.12), (.21, b1, .22), .0068); W = chain(v, ['shiL', 'footL'], [.03]) if m == 11 else only(len(v), 'footL'); r = v - np.array([an[0], 0, 0], F); r[:, 0] += .10; q = Part(v, n, f, m, W, r, 9 if m == 11 else 11); mq = mirror(q, 10 if m == 11 else 12); mq.r = q.r.copy(); L += [q, mq]
    # belt with a buckle
    v, n, f = skin_of(lambda p: box(P(0 * p.x, p.y, 0 * p.z), (0, .0, 0), (1, 1, 1)) * 0 + np.maximum(np.abs(np.sqrt((p.x / 1.12) ** 2 + (p.z / .92) ** 2) - F(.142)) - F(.010), np.abs(p.y - F(.893)) - F(.016)), (-.19, .87, -.16), (.19, .94, .16), .0075); L.append(Part(v, n, f, 7 if 0 else 14 if 0 else 15, only(len(v), 'hips'), part=13))
    # head
    def skull(p): d = ell(p, (0, 1.632, -.012), (.124, .138, .134)); d = smin(d, ell(p, (0, 1.560, .030), (.092, .075, .090)), .06); d = smin(d, ell(p, (0, 1.505, .070), (.030, .028, .030)), .055); d = smin(d, ell(p.mir(), (.052, 1.548, .066), (.046, .040, .040)), .04); d = smin(d, ell(p, (0, 1.563, .1235), (.0085, .015, .017)), .014); return smin(d, cap(p, (0, 1.40, -.02), (0, 1.50, -.012), .046, .048), .03)
    v, n, f = skin_of(skull, (-.15, 1.38, -.17), (.15, 1.80, .16), .0062); c = np.array([0, 1.61, -.035]); ns = (v - c) / np.array([.125, .150, .135]) ** 1; ns[:, 1] *= .55; ns /= np.linalg.norm(ns, axis=1, keepdims=True); k = (ss(.0, .05, v[:, 2]) * ss(1.49, 1.52, v[:, 1]))[:, None]; n = n * (1 - k * .82) + ns * k * .82; n /= np.linalg.norm(n, axis=1, keepdims=True); fc = v[f].mean(1); mt = np.where((fc[:, 2] > -.005) & (fc[:, 1] > 1.478), 5, 4); W = chain(v, ['neck', 'head'], [.03]); L.append(Part(v, n.astype(F), f, mt, W, part=14))
    ear = lambda p: np.maximum(ell(p.rot('y', 0), (.128, 1.590, -.012), (.018, .036, .025)), -ell(p, (.146, 1.592, -.004), (.012, .022, .014)))
    if not hood: v, n, f = skin_of(ear, (.09, 1.53, -.06), (.17, 1.65, .04), .005); q = Part(v, n, f, 4, only(len(v), 'head'), part=15); L += [q, mirror(q, 16)]
    # hair: fringe and, without the hood, the whole wild head
    rs = np.random.default_rng(11); H_ = []; lock = lambda a, b, c, r, s: H_.append(tube([a, b, c], r, 6, 'head', s, part=17 + (s % 2)))
    for i, (x, tx, ty, r) in enumerate(((-.105, -.128, 1.585, .030), (-.082, -.098, 1.628, .032), (-.058, -.052, 1.602, .034), (-.026, -.030, 1.640, .032), (.004, .020, 1.612, .035), (.034, .050, 1.642, .031), (.060, .078, 1.606, .033), (.085, .110, 1.626, .030), (.106, .130, 1.580, .029))): lock((x * .55, 1.752 - abs(x) * .28, .050 - abs(x) * .2), (x * 1.12, 1.742 - abs(x) * .30, .152 - abs(x) * .42), (tx, ty, .140 - abs(tx) * .48), r, i)
    if not hood:
        v, n, f = skin_of(lambda p: smax(ell(p, (0, 1.640, -.024), (.1375, .149, .1475)), F(1.598) + F(.95) * p.z - p.y, .012), (-.15, 1.42, -.19), (.15, 1.81, .15), .0062); L.append(Part(v, n, f, 6, only(len(v), 'head'), np.stack([np.arctan2(v[:, 0], v[:, 2] + .02) * 1.6, np.clip((1.80 - v[:, 1]) / .36, 0, 1), np.full(len(v), 41.)], -1), 18))
        for q in (-1, 1): lock((q * .118, 1.68, .030), (q * .146, 1.61, .050), (q * .122, 1.525, .062), .021, 60 + (q > 0)); lock((q * .120, 1.67, -.005), (q * .158, 1.60, .010), (q * .140, 1.50, .020), .023, 62 + (q > 0))
        for i in range(46):
            a = 2.399 * i; e = .04 + .96 * (i / 45) ** .85; th = e * 2.12; d = np.array([sin(th) * cos(a), cos(th), sin(th) * sin(a)])
            if (d[2] > .30 and d[1] < .80) or (d[1] < -.15 and d[2] > -.25): continue
            b = np.array([0, 1.635, -.014]) + d * np.array([.118, .130, .126]); o = d + np.array([.22, .42 if d[1] > .15 else -.75, -.55]); o /= np.linalg.norm(o); ln_ = (.10 + .10 * rs.random()) * (1 if d[1] > -.1 else .62); lock(b - d * .02, b + d * .060 + o * .03, b + o * ln_ + d * .02, .040 + .016 * rs.random(), 100 + i)
    L += H_
    if hood:
        def hd(p):
            o = ell(p, (0, 1.640, -.030), (.178, .186, .182)); o = smin(o, ell(p, (0, 1.70, -.135), (.075, .080, .085)), .08); o = smin(o, ell(p, (0, 1.455, -.052), (.128, .085, .108)), .07); i = ell(p, (0, 1.640, -.030), (.163, .171, .168)); i = smin(i, ell(p, (0, 1.46, -.040), (.105, .085, .09)), .07); d = smax(o, -i, .008); cut = ell(p, (0, 1.618, .185), (.132, .158, .150)); d = smax(d, -cut, .012); r = np.abs(ell(p, (0, 1.618, .185), (.132, .158, .150))) ; rim = ln(np.maximum(np.abs(o + F(.008)), 0), r, 0) - F(.0115); d = smin(d, rim, .010); return d + F(.003) * wob(p, 20) + F(.004) * np.sin(p.y * 80 + 6 * wob(p, 8)) * np.exp(-((p.y - 1.47) / F(.05)) ** 2)
        v, n, f = skin_of(hd, (-.22, 1.36, -.26), (.22, 1.86, .17), .0078); W = chain(v, ['chest', 'neck', 'head'], [.04, .05]); fc = v[f].mean(1); ins = (((fc - np.array([0, 1.640, -.030])) / np.array([.1705, .1785, .175])) ** 2).sum(1) < 1; r = v.copy(); r[:, 1] += 3; L.append(Part(v, n, f, np.where(ins & (fc[:, 1] > 1.50), 2, 1), W, r, 19))
        er = lambda p: smin(np.maximum(ell(p, (.118, 1.822, -.028), (.062, .060, .036)), -ell(p, (.122, 1.826, .014), (.040, .038, .026))), ell(p, (.106, 1.785, -.03), (.045, .04, .03)), .02)
        v, n, f = skin_of(er, (.03, 1.73, -.08), (.20, 1.90, .03), .0062); fc = v[f].mean(1); r = v.copy(); r[:, 1] += 3; q = Part(v, n, f, 1, only(len(v), 'head'), r, 20); L += [q, mirror(q, 21)]; v, n, f = skin_of(lambda p: ell(p, (.121, 1.824, -.010), (.043, .041, .021)), (.06, 1.76, -.05), (.18, 1.89, .03), .0045); q = Part(v, n, f, 0, only(len(v), 'head'), part=24); L += [q, mirror(q, 25)]
    # scarf around the neck
    v, n, f = skin_of(lambda p: smin(tor(p, (0, 1.428, .000), .100, .043, 1.06, 1.0, .10), tor(p, (0, 1.388, .010), .112, .036, 1.06, 1.02, .16), .012) + F(.006) * np.sin(np.arctan2(p.x, p.z) * 7 + p.y * 60) + F(.004) * wob(p, 25), (-.20, 1.31, -.18), (.20, 1.51, .21), .0078); r = np.stack([np.zeros(len(v)), .665 + .008 * np.arctan2(v[:, 0], v[:, 2]), v[:, 1]], -1); L.append(Part(v, n, f, 8, chain(v, ['chest', 'neck'], [.06]), r, 22))
    base = [q for q in L if isinstance(q, Part)]; o = join(base); hands = {}
    for nm, a, b in [q for q in L if not isinstance(q, Part)]: hands[nm + 'L'], hands[nm + 'R'] = join([a]), join([b])
    o['hands'] = hands; pickle.dump(o, open(fn_, 'wb')); return o
J1 = {b: warp(J0[b]) for b in BN}                                                          # joints of the grown up shape (the maths of the movements uses these)
if __name__ == '__main__':
    for hd in (True, False): t = time.time(); o = human(hood=hd); print('hood', hd, len(o['v']), 'points', len(o['f']), 'triangles', round(time.time() - t, 1), 's', {k: len(q['f']) for k, q in o['hands'].items()})
