# robot.py - 27 Dec 2026: IRON MAN 1939, our own modern redesign of the free robot from Smash Comics 1: a walking ship boiler, 12 metres tall. 1 unit = 1 metre, feet on z = 0, it looks to -y.
import sys, os, math, time
sys.path[:0] = ['/home/claude/p44']
import numpy as np
from ink import *
from bodies import Body, HERO, nrm, swing, turn
A3 = lambda *v: np.array(v, float)
STEEL, DARK, EDGE, RUST = rgb('#6f959c'), rgb('#476770'), rgb('#9fc0c2'), rgb('#9a5a34')
# ---------------------------------------------------------------- small geometry kit: every part = [V, F, C, E]
def hash3(i, seed=0): i = i.astype(np.int64); h = (i[..., 0] * 374761393 + i[..., 1] * 668265263 + i[..., 2] * 2147483647 + seed * 1274126177) & 0x7fffffff; h = ((h ^ (h >> 13)) * 1274126177) & 0x7fffffff; return ((h ^ (h >> 16)) & 0xffff) / 65535.0
def vn(p, f=1.0, seed=0):
    p = np.asarray(p, float) * f; i = np.floor(p); u = p - i; u = u * u * (3 - 2 * u); o = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): o = o + hash3(i + (a, b, c), seed) * (u[..., 0] if a else 1 - u[..., 0]) * (u[..., 1] if b else 1 - u[..., 1]) * (u[..., 2] if c else 1 - u[..., 2])
    return o * 2 - 1
def steel(V, base=STEEL, seed=0, rust=1.0):
    n = vn(V, 1.1, seed) * .6 + vn(V, 3.1, seed + 1) * .4; st = vn(V * (5.5, 5.5, .55), 1.0, seed + 2); c = base[None] * (1 + .16 * n[:, None]); r = np.clip((st * .7 + n * .5 - .38) * 2.6, 0, 1)[:, None] * rust * .75; return np.clip(c * (1 - r) + RUST * r, 0, 1).astype(np.float32)
def part(V, F, col=None, emi=0.0, seed=0, rust=1.0):
    V = np.asarray(V, float); c = steel(V, STEEL if col is None else col, seed, rust) if (col is None or rust > 0) else np.tile(np.asarray(col, np.float32), (len(V), 1)); return [V, [tuple(int(q) for q in f) for f in F], c, np.full(len(V), emi, np.float32)]
def join(*ps):
    V, F, C, E, n = [], [], [], [], 0
    for p in ps:
        if p is None: continue
        V.append(p[0]); F += [tuple(q + n for q in f) for f in p[1]]; C.append(p[2]); E.append(p[3]); n += len(p[0])
    return [np.concatenate(V), F, np.concatenate(C), np.concatenate(E)]
def tr(p, M=None, t=(0, 0, 0)): q = list(p); q[0] = (p[0] @ np.asarray(M, float).T if M is not None else p[0]) + np.asarray(t, float); return q
def lathe(pr, n=40, sx=1.0, sy=1.0, pw=2.0, **k):
    """profile [(r, z)] turned around z; pw > 2 = squarer"""
    a = np.arange(n) / n * 2 * math.pi; s, c = np.sin(a), np.cos(a); e = 2 / pw; x = np.sign(s) * np.abs(s) ** e * sx; y = -np.sign(c) * np.abs(c) ** e * sy; V = np.array([[r * x[j], r * y[j], z] for r, z in pr for j in range(n)]); m = len(pr)
    F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)]; F += [tuple(range(n))[::-1], tuple((m - 1) * n + j for j in range(n))]; return part(V, F, **k)
def rbox(sx, sy, sz, r=.08, n=3, taper=0.0, **k):
    """box with round edges, middle at 0"""
    q = []; g = np.concatenate([-1 + (1 - np.cos(np.linspace(0, math.pi / 2, n))) * 0, []]); h = A3(sx, sy, sz) / 2; r = min(r, h.min() * .98); inn = h - r; t = np.linspace(0, math.pi / 2, n + 1); ed = np.sin(t)
    def axis(H): return np.concatenate([[-H + r - r * math.tan(a / 2 + 0) * 0 - r * math.sin(a) for a in t[::-1]], [H - r + r * math.sin(a) for a in t]])
    V, F = [], []
    for ax in range(3):
        for sg in (-1, 1):
            u, v = [(1, 2), (2, 0), (0, 1)][ax]; U, W_ = axis(h[u]), axis(h[v]); b = sum(len(w) for w in V); P = np.zeros((len(U), len(W_), 3)); P[..., u] = U[:, None]; P[..., v] = W_[None]; P[..., ax] = sg * h[ax]; c = np.clip(P, -inn, inn); d = P - c; L = np.linalg.norm(d, axis=-1, keepdims=True); P = c + d / np.maximum(L, 1e-9) * r; V.append(P.reshape(-1, 3)); m = len(W_)
            for i in range(len(U) - 1):
                for j in range(m - 1): f = (b + i * m + j, b + (i + 1) * m + j, b + (i + 1) * m + j + 1, b + i * m + j + 1); F.append(f if sg > 0 else f[::-1])
    V = np.concatenate(V)
    if taper: V[:, 0] *= 1 + taper * V[:, 2] / sz * 2 * .5; V[:, 1] *= 1 + taper * V[:, 2] / sz * 2 * .5
    return part(V, F, **k)
def box(sx, sy, sz, inset=0.0, **k):
    """8 points (or 12 with a cut top edge)"""
    x, y, z = sx / 2, sy / 2, sz / 2; q = [(-x, -y), (x, -y), (x, y), (-x, y)]; V = [(a, b, -z) for a, b in q] + [(a, b, z - inset) for a, b in q]; F = [(3, 2, 1, 0)] + [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)]
    if inset: V += [(a - math.copysign(inset, a), b - math.copysign(inset, b), z) for a, b in q]; F += [(4 + i, 4 + (i + 1) % 4, 8 + (i + 1) % 4, 8 + i) for i in range(4)] + [(8, 9, 10, 11)]
    else: F.append((4, 5, 6, 7))
    return part(V, F, **k)
def rod(a, b, r0, r1=None, n=14, **k):
    a, b = np.asarray(a, float), np.asarray(b, float); L = np.linalg.norm(b - a); p = lathe([(r0, 0), (r1 or r0, L)], n, **k); return tr(p, swing((0, 0, 1), b - a), a)
_rv = None
def rivets(P, N, r=.055, col=EDGE):
    """many round bolt heads as one part"""
    global _rv
    if _rv is None: a = np.arange(8) / 8 * 6.2832; _rv = (np.concatenate([[(math.cos(q), math.sin(q), 0) for q in a], [(math.cos(q) * .72, math.sin(q) * .72, .55) for q in a], [(0, 0, .78)]]), [(j, (j + 1) % 8, 8 + (j + 1) % 8, 8 + j) for j in range(8)] + [(8 + j, 8 + (j + 1) % 8, 16) for j in range(8)])
    V, F = [], []
    for i, (p, n) in enumerate(zip(P, N)): V.append(_rv[0] * r @ swing((0, 0, 1), n).T + p); F += [tuple(q + 17 * i for q in f) for f in _rv[1]]
    return part(np.concatenate(V), F, col=col, rust=0)
def torus(R, r, n=40, m=10, **k): a = np.arange(n) / n * 6.2832; b = np.arange(m) / m * 6.2832; V = np.array([((R + r * math.cos(q)) * math.cos(p), (R + r * math.cos(q)) * math.sin(p), r * math.sin(q)) for p in a for q in b]); return part(V, [(i * m + j, ((i + 1) % n) * m + j, ((i + 1) % n) * m + (j + 1) % m, i * m + (j + 1) % m) for i in range(n) for j in range(m)], **k)
def ico(r=1.0, sub=2, **k):
    import bmesh; b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=sub, radius=r); V = np.array([v.co[:] for v in b.verts]); F = [tuple(v.index for v in f.verts) for f in b.faces]; b.free(); return part(V, F, **k)
FR = np.stack([A3(1, 0, 0), A3(0, 0, 1), A3(0, -1, 0)], 1)                                                   # turns "up" (+z) of a part to "forward" (-y)
# ---------------------------------------------------------------- a leg or an arm: steel rings on a bent line (like the 1939 drawings)
def bend(a, k, b, n, soft=.42):
    """points and directions along shoulder -> elbow -> hand, with a round corner"""
    a, k, b = [np.asarray(q, float) for q in (a, k, b)]; L1, L2 = np.linalg.norm(k - a), np.linalg.norm(b - k); s = soft * min(L1, L2); p1 = k + (a - k) / L1 * s; p2 = k + (b - k) / L2 * s; q = np.linspace(0, 1, 60); C = np.concatenate([a + (p1 - a) * q[:, None], ((1 - q)[:, None] ** 2 * p1 + 2 * ((1 - q) * q)[:, None] * k + (q ** 2)[:, None] * p2)[1:], (p2 + (b - p2) * q[:, None])[1:]]); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]); t = np.linspace(0, d[-1], n); return np.stack([np.interp(t, d, C[:, i]) for i in range(3)], 1)
def rings(a, k, b, r, segs=9, n=28, up=(0, 1, 0)):
    """r = radii from start to end (list). Same number of points every time -> can move"""
    prof = [(.0, .84), (.10, .985), (.32, 1.03), (.68, 1.03), (.90, .985)]; m = segs * len(prof) + 1; ts = np.array([(s + p[0]) / segs for s in range(segs) for p in prof] + [1.0]); rr = np.array([p[1] for s in range(segs) for p in prof] + [.84]) * np.interp(ts, np.linspace(0, 1, len(r)), r); C = bend(a, k, b, 200); P = np.stack([np.interp(ts, np.linspace(0, 1, 200), C[:, i]) for i in range(3)], 1); D = np.stack([np.gradient(C[:, i]) for i in range(3)], 1); D = np.stack([np.interp(ts, np.linspace(0, 1, 200), D[:, i]) for i in range(3)], 1); D /= np.linalg.norm(D, axis=1, keepdims=True)
    x = np.cross(np.asarray(up, float), D[0]); x = nrm(x if np.linalg.norm(x) > 1e-3 else np.cross((1, 0, 0), D[0])); X = []
    for i in range(m): x = nrm(x - D[i] * (x @ D[i])); X.append(x)
    X = np.array(X); Y = np.cross(D, X); an = np.arange(n) / n * 6.2832; return (P[:, None] + (X[:, None] * np.cos(an)[None, :, None] + Y[:, None] * np.sin(an)[None, :, None]) * rr[:, None, None]).reshape(-1, 3), m, n
def ring_faces(m, n): return [(i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n)[::-1] for i in range(m - 1) for j in range(n)]
def ik(a, b, L1, L2, pole):
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; D = min(np.linalg.norm(d), (L1 + L2) * .9995); u = nrm(d); x = (L1 ** 2 - L2 ** 2 + D * D) / (2 * D); h = math.sqrt(max(L1 ** 2 - x * x, 1e-9)); p = np.asarray(pole, float); p = nrm(p - u * (p @ u)); return a + u * x + p * h, a + u * D
# ---------------------------------------------------------------- the big parts
TA, TB, PW = 2.35, 1.9, 2.7                                                                                  # half width and half depth of the boiler, squarer than a circle
HZ0, HZ1, HT = 6.75, 9.05, .50                                                                               # hatch: lower and upper edge, half angle
def body_r(z):
    """how fat the boiler is at this height"""
    return np.interp(z, (5.5, 5.75, 6.2, 7.2, 8.4, 9.3, 9.75, 10.0), (.72, .86, .94, 1.0, 1.04, .98, .80, .55))
def shell(th, z, off=0.0): s, c = np.sin(th), np.cos(th); e = 2 / PW; r = body_r(z); x = np.sign(s) * np.abs(s) ** e * (TA * r + off); y = -np.sign(c) * np.abs(c) ** e * (TB * r + off); return np.stack([x, y, z + 0 * x], -1)
def shell_n(th, z): d = .01; a = shell(th + d, z) - shell(th - d, z); b = shell(th, z + d) - shell(th, z - d); n = np.cross(a, b); return n / np.linalg.norm(n, axis=-1, keepdims=True)
def band(z0, z1, off, th0=-math.pi, th1=math.pi, n=96, **k):
    """a raised steel strip around the boiler, with thickness"""
    t = np.linspace(th0, th1, n + 1); q = [shell(t, np.full_like(t, z), o) for z, o in ((z0, -.05), (z0, off), ((z0 + z1) / 2, off), (z1, off), (z1, -.05))]; V = np.concatenate(q); m = n + 1; return part(V, [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(4) for j in range(n)], **k)
def strip(th, z0, z1, w, off, n=20, **k):
    z = np.linspace(z0, z1, n + 1); q = [shell(np.full_like(z, th + dt), z, o) for dt, o in ((-w, -.05), (-w, off), (w, off), (w, -.05))]; V = np.concatenate(q); m = n + 1; return part(V, [(i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1) for i in range(3) for j in range(n)], **k)
def torso():
    zs = np.concatenate([np.linspace(5.5, HZ0, 14), np.linspace(HZ0, HZ1, 22)[1:], np.linspace(HZ1, 10.0, 12)[1:]]); th = np.concatenate([np.linspace(-math.pi, -HT, 40), np.linspace(-HT, HT, 15)[1:], np.linspace(HT, math.pi, 40)[1:-1]]); n = len(th); V = np.concatenate([shell(th, np.full_like(th, z)) for z in zs]); F = []
    for i in range(len(zs) - 1):
        for j in range(n):
            a, b = th[j], th[(j + 1) % n]; hole = HZ0 - 1e-6 <= zs[i] and zs[i + 1] <= HZ1 + 1e-6 and a >= -HT - 1e-6 and j + 1 < n and b <= HT + 1e-6
            if not hole: F.append((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))
    F.append(tuple((len(zs) - 1) * n + j for j in range(n))); ps = [part(V, F, seed=1)]
    for z0, z1, o, c in ((5.62, 5.86, .13, DARK), (6.28, 6.5, .10, DARK), (9.34, 9.56, .12, DARK)): ps.append(band(z0, z1, o, col=c, seed=3))
    P, N = [], []
    for z in (5.74, 6.39, 9.45):
        t = np.linspace(-math.pi, math.pi, 41)[:-1]; P.append(shell(t, np.full_like(t, z), .12)); N.append(shell_n(t, np.full_like(t, z)))
    for q in (-2.35, -1.45, -.78, .78, 1.45, 2.35): ps.append(strip(q, 6.45, 9.4, .055, .07, col=DARK, seed=5)); z = np.linspace(6.7, 9.2, 10); t = np.full_like(z, q); P.append(shell(t, z, .06)); N.append(shell_n(t, z))
    # frame of the hatch
    fr = [band(HZ0 - .16, HZ0 + .02, .16, -HT - .07, HT + .07, 24, col=EDGE, seed=6), band(HZ1 - .02, HZ1 + .16, .16, -HT - .07, HT + .07, 24, col=EDGE, seed=6), strip(-HT - .035, HZ0 - .16, HZ1 + .16, .045, .16, col=EDGE, seed=6), strip(HT + .035, HZ0 - .16, HZ1 + .16, .045, .16, col=EDGE, seed=6)]; ps += fr
    # the room inside: dark walls, burning back
    x = shell(np.array([HT]), np.array([7.9]))[0]; y0 = -TB * 1.03; X, Yb = x[0], .35; q = [(-X, y0, HZ0), (X, y0, HZ0), (X, y0, HZ1), (-X, y0, HZ1), (-X, Yb, HZ0), (X, Yb, HZ0), (X, Yb, HZ1), (-X, Yb, HZ1)]; ps.append(part(q, [(0, 1, 5, 4), (3, 7, 6, 2), (0, 4, 7, 3), (1, 2, 6, 5)], col=rgb('#7a3a18'), rust=0, emi=.35)); ps.append(part([(-X, Yb - .02, HZ0), (X, Yb - .02, HZ0), (X, Yb - .02, HZ1), (-X, Yb - .02, HZ1)], [(0, 1, 2, 3)], col=rgb('#ffb648'), rust=0, emi=1.0))
    for i in range(4): ps.append(rod((-X, Yb - .15, HZ0 + .45 + i * .45), (X, Yb - .15, HZ0 + .45 + i * .45), .045, col=rgb('#5a2410'), rust=0))
    ps.append(rivets(np.concatenate(P), np.concatenate(N), .062)); return join(*ps)
HINGE = shell(np.array([-HT]), np.array([7.9]), .20)[0]
def door():
    """the hatch, in body coordinates (closed); turns around HINGE"""
    g = .025; t = np.linspace(-HT + g, HT - g, 17); z = np.linspace(HZ0 + .05, HZ1 - .05, 15); n, m = len(t), len(z); o = np.concatenate([shell(t, np.full_like(t, q), .10) for q in z]); i_ = np.concatenate([shell(t, np.full_like(t, q), -.12) for q in z]); V = np.concatenate([o, i_]); F = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(m - 1) for j in range(n - 1)]; K = n * m; F += [tuple(q + K for q in f[::-1]) for f in F]
    ed = [j for j in range(n)] + [i * n + n - 1 for i in range(1, m)] + [(m - 1) * n + j for j in range(n - 2, -1, -1)] + [i * n for i in range(m - 2, 0, -1)]; F += [(ed[(q + 1) % len(ed)], ed[q], ed[q] + K, ed[(q + 1) % len(ed)] + K) for q in range(len(ed))]; ps = [part(V, F, col=rgb('#7fa6ab'), seed=9)]
    P = [shell(np.array([a]), np.array([b]), .10)[0] for a in np.linspace(-HT + .07, HT - .07, 8) for b in (HZ0 + .16, HZ1 - .16)] + [shell(np.array([a]), np.array([b]), .10)[0] for a in (-HT + .07, HT - .07) for b in np.linspace(HZ0 + .42, HZ1 - .42, 6)]; ps.append(rivets(P, [shell_n(np.array([math.atan2(p[0], -p[1]) * .75]), np.array([p[2]]))[0] for p in P], .06))
    c = shell(np.array([0.0]), np.array([7.95]), .10)[0]; ps += [tr(torus(.40, .055, 32, 8, col=EDGE, seed=2), FR, c + (0, -.16, 0)), tr(lathe([(.12, 0), (.12, .2)], 14, col=DARK), FR, c)]
    for a in (0, 60, 120): v = A3(math.cos(math.radians(a)), 0, math.sin(math.radians(a))) * .39; ps.append(rod(c + (0, -.16, 0) - v, c + (0, -.16, 0) + v, .035, col=EDGE, rust=0))
    for zz in (HZ0 + .55, 7.9, HZ1 - .55): ps.append(rod(shell(np.array([-HT + .12]), np.array([zz]), -.17)[0], shell(np.array([HT - .12]), np.array([zz]), -.17)[0], .07, col=DARK, seed=4))
    for aa in (-.25, .25): ps.append(rod(shell(np.array([aa]), np.array([HZ0 + .2]), -.17)[0], shell(np.array([aa]), np.array([HZ1 - .2]), -.17)[0], .07, col=DARK, seed=4))
    for zz in (HZ0 + .4, HZ1 - .4): ps.append(rod(HINGE + (0, 0, zz - 7.9 - .2), HINGE + (0, 0, zz - 7.9 + .2), .09, col=DARK))
    return join(*ps)
HS = .86                                                                                                       # size of the head
HC = A3(0, -.42, 9.72)                                                                                        # neck point
def head():
    """neck at 0. Cylinder, round lamps, a mouth like an oven door"""
    ps = [lathe([(.95, -.10), (1.0, 0), (.98, .18), (.84, .22)], 44, col=DARK, seed=11), lathe([(.86, .15), (.90, .22), (.90, 1.62), (.86, 1.70), (.70, 1.98), (.42, 2.18), (.0001, 2.25)], 48, seed=12), lathe([(.95, .92), (.97, .95), (.97, 1.06), (.95, 1.09)], 48, col=DARK, seed=13), lathe([(.95, 1.60), (.985, 1.63), (.985, 1.75), (.93, 1.78)], 48, col=DARK, seed=13)]
    a = np.arange(26) / 26 * 6.2832; ps.append(rivets(np.stack([np.sin(a) * .98, -np.cos(a) * .98, np.full(26, 1.69)], 1), np.stack([np.sin(a), -np.cos(a), a * 0], 1), .045)); ps.append(rbox(.16, 1.9, .30, .06, col=DARK, seed=15)); ps[-1] = tr(ps[-1], None, (0, .05, 2.10))
    for s in (-1, 1):
        d = nrm(A3(s * .47, -.88, 0)); R = swing((0, 0, 1), d); p = A3(s * .40, -.80, 1.32); ps += [tr(lathe([(.355, -.15), (.355, .16), (.30, .20), (.235, .12)], 32, col=EDGE, seed=16), R, p), tr(lathe([(.31, -.02), (.31, .02)], 28, col=rgb('#120b08'), rust=0), R, p)]
        ps.append(tr(lathe([(.33, 0), (.33, .24), (.25, .30)], 24, col=DARK, seed=17), swing((0, 0, 1), (s, 0, 0)), (s * .86, 0, 1.25))); ps.append(tr(lathe([(.12, 0), (.12, .42), (.06, .48)], 16, col=EDGE), swing((0, 0, 1), (s, 0, 0)), (s * .86, 0, 1.25)))
        b = rbox(.98, .42, .20, .05, col=DARK, seed=18); ps.append(tr(b, turn((0, 0, 1), s * 27) @ turn((0, 1, 0), -s * 20), (s * .42, -.90, 1.60)))                             # angry brows
    # mouth: slots with fire behind
    ps.append(tr(rbox(1.30, .26, .74, .06, col=DARK, seed=19), None, (0, -.84, .55)))
    for i, x in enumerate(np.linspace(-.52, .52, 9)): h_ = .56 - .30 * abs(x) / .52; ps.append(tr(rbox(.062, .10, h_, .015, col=rgb('#ff7a1e'), rust=0, emi=.9), None, (x, -.975, .80 - .5 * h_ - .10 * abs(x))))
    ps.append(tr(rbox(1.42, .20, .13, .04, col=EDGE, seed=20), None, (0, -.90, .92)))
    return join(*ps)
def eye(s): d = nrm(A3(s * .47, -.88, 0)); return tr(lathe([(.232, .03), (.205, .09), (.12, .135), (.0001, .15)], 28, col=rgb('#ffb347'), rust=0, emi=1.0), swing((0, 0, 1), d), (s * .40, -.80, 1.32))
def shoulder(s):
    """middle of the ball at 0"""
    ps = [lathe([(1.30, -.95), (1.36, -.85), (1.40, -.35), (1.30, .25), (1.02, .78), (.55, 1.10), (.0001, 1.2)], 44, sx=.92, sy=1.0, seed=21), lathe([(1.44, -.72), (1.47, -.68), (1.47, -.48), (1.44, -.44)], 44, sx=.92, sy=1.0, col=DARK, seed=22)]
    a = np.arange(22) / 22 * 6.2832; ps.append(rivets(np.stack([np.sin(a) * 1.47 * .92, -np.cos(a) * 1.47, np.full(22, -.58)], 1), np.stack([np.sin(a), -np.cos(a), a * 0], 1), .06)); a = np.arange(14) / 14 * 6.2832; ps.append(rivets(np.stack([np.sin(a) * .80 * .92, -np.cos(a) * .80, np.full(14, .98)], 1), np.stack([np.sin(a) * .6, -np.cos(a) * .6, a * 0 + 1], 1), .05))
    for q in (-1, 1): ps.append(tr(rbox(.16, 2.3, .14, .04, col=DARK, seed=23), None, (q * .0, 0, 1.18)) if q > 0 else None)
    return join(*ps)
def cuff():
    """thick steel sleeve of the forearm; from elbow side (z 0) to the hand (z 1.7)"""
    ps = [lathe([(.74, 0), (.82, .05), (.92, .7), (1.04, 1.5), (1.06, 1.66), (.92, 1.72), (.6, 1.72)], 40, seed=25), lathe([(1.09, 1.32), (1.13, 1.36), (1.14, 1.56), (1.10, 1.60)], 40, col=DARK, seed=26), lathe([(.86, .10), (.90, .13), (.92, .30), (.88, .33)], 40, col=DARK, seed=26)]; a = np.arange(16) / 16 * 6.2832; ps.append(rivets(np.stack([np.sin(a) * 1.135, -np.cos(a) * 1.135, np.full(16, 1.46)], 1), np.stack([np.sin(a), -np.cos(a), a * 0], 1), .065))
    for q in (0, 180): x, y = math.sin(math.radians(q + 90)), math.cos(math.radians(q + 90)); ps.append(rod((x * .92, y * .92, .2), (x * 1.13, y * 1.13, 1.3), .09, col=EDGE))
    return join(*ps)
def pelvis():
    ps = [lathe([(1.0, -.95), (1.35, -.75), (1.62, -.25), (1.66, .25), (1.5, .5)], 48, sx=1.12, sy=.92, pw=2.5, seed=31), lathe([(1.70, -.10), (1.76, -.06), (1.76, .20), (1.70, .24)], 48, sx=1.12, sy=.92, pw=2.5, col=DARK, seed=32), tr(rbox(1.15, .5, 1.3, .12, col=DARK, seed=33), None, (0, -1.28, -.55))]; ps.append(rivets([A3(x, -1.55, z) for x in (-.42, .42) for z in (-1.0, -.6, -.2)], [A3(0, -1, 0)] * 6, .07)); return join(*ps)
def foot():
    """ankle at 0 (1.15 above the ground); toes to -y"""
    ps = [tr(rbox(1.95, 3.3, .34, .10, col=DARK, seed=35), None, (0, -.55, -.98)), tr(rbox(1.72, 3.0, .75, .30, 5, seed=36), None, (0, -.50, -.55)), tr(rbox(1.30, 1.5, .62, .28, 5, seed=37), None, (0, .05, -.12)), tr(rbox(1.80, .95, .86, .34, 5, col=rgb('#83a9ad'), seed=38), None, (0, -1.60, -.52)), tr(rbox(1.90, .16, .30, .05, col=DARK, seed=39), None, (0, -1.08, -.10))]
    P = [A3(s * .985, y, -.98) for s in (-1, 1) for y in np.linspace(-2.0, .9, 9)] + [A3(x, -2.21, -.98) for x in np.linspace(-.8, .8, 6)]; N = [A3(s, 0, 0) for s in (-1, 1) for y in range(9)] + [A3(0, -1, 0)] * 6; ps.append(rivets(P, N, .065)); ps.append(rivets([A3(x, -1.10, .05) for x in np.linspace(-.7, .7, 5)], [A3(0, -.2, 1)] * 5, .06))
    for q in np.linspace(-1.95, 1.0, 9): ps.append(tr(rbox(2.02, .17, .14, .03, col=rgb('#2c4248'), rust=0), None, (0, q, -1.12)))
    ps.append(lathe([(.86, -.05), (.95, 0), (.95, .22), (.86, .27)], 36, col=EDGE, seed=40)); return join(*ps)
def knee(): return join(tr(rbox(1.15, .5, 1.25, .22, 5, col=rgb('#83a9ad'), seed=41), None, (0, 0, 0)), rivets([A3(x, -.25, z) for x in (-.38, .38) for z in (-.42, .42)], [A3(0, -1, 0)] * 4, .075), tr(lathe([(.24, 0), (.24, .12), (.18, .16)], 20, col=DARK), FR, (0, -.22, 0)))
def chimney(): return join(lathe([(.30, 0), (.30, 2.6), (.38, 2.62), (.38, 2.85), (.30, 2.87), (.30, 3.2), (.42, 3.24), (.42, 3.42), (.24, 3.42)], 26, seed=45), lathe([(.35, .9), (.36, .92), (.36, 1.1), (.35, 1.12)], 26, col=DARK), part([(math.cos(a) * .24, math.sin(a) * .24, 3.43) for a in np.arange(16) / 16 * 6.2832], [tuple(range(16))], col=rgb('#ff7a22'), rust=0, emi=.9))
# hand: wrist at 0, fingers to +z', palm looks to -y', thumb on +x' (side = 1). curl 0 = flat, 1 = fist
FX = [-.60, -.20, .20, .60]; FL = [(.62, .52, .42), (.70, .58, .46), (.68, .56, .45), (.56, .46, .38)]
def _hand_parts():
    ps = [tr(rbox(1.72, .62, 1.45, .14, 3, seed=51), None, (0, 0, .82)), tr(rbox(1.35, .72, .35, .10, 3, col=DARK, seed=52), None, (0, 0, .10)), rivets([A3(x, .31, 1.32) for x in (-.6, -.2, .2, .6)] + [A3(x, .31, .4) for x in (-.55, .55)], [A3(0, 1, 0)] * 6, .075)]; pal = join(*ps); seg = []
    for i in range(4):
        for j in range(3): L = FL[i][j]; w = .37 - .025 * j; seg.append(join(tr(rbox(w, .40 - .03 * j, L * .98, .09, 3, seed=60 + i * 3 + j, col=STEEL if j != 1 else rgb('#83a9ad')), None, (0, 0, L * .5)), tr(rod((-w * .53, 0, 0), (w * .53, 0, 0), .205 - .012 * j, col=DARK, n=16), None, (0, 0, 0))))
    for j, (L, w) in enumerate(((.62, .44), (.56, .40), (.44, .36))): seg.append(join(tr(rbox(w, .44 - .03 * j, L * .98, .10, 3, seed=80 + j), None, (0, 0, L * .5)), rod((-w * .53, 0, 0), (w * .53, 0, 0), .22, col=DARK, n=16)))
    return pal, seg
_hp = None
def hand(curl=0.0, side=1, thumb=None, fan=0.0):
    global _hp
    if _hp is None: _hp = _hand_parts()
    pal, seg = _hp; out = [pal]; k = 0; c = np.broadcast_to(curl, (4,)); th = float(np.mean(c)) if thumb is None else thumb
    for i in range(4):
        R = turn((0, 1, 0), FX[i] * fan * 22); p = A3(FX[i] * 1.03, 0, 1.55)
        for j in range(3): R = R @ turn((1, 0, 0), 6 + c[i] * (84, 92, 62)[j]); out.append(tr(seg[k], R, p)); p = p + R @ A3(0, 0, FL[i][j]); k += 1
    R = turn((0, 1, 0), 62 - 34 * th) @ turn((0, 0, 1), 18 + 40 * th); p = A3(.78, -.12, .42)
    for j, L in enumerate((.62, .56, .44)): R = R @ (turn((1, 0, 0), (10, 8, 8)[j] + th * (34, 26, 30)[j]) if j == 0 else turn((0, 1, 0), -th * (0, 46, 44)[j]) @ turn((1, 0, 0), 8 + 10 * th)); out.append(tr(seg[k], R, p)); p = p + R @ A3(0, 0, L); k += 1
    q = join(*out)
    if side < 0: q = list(q); q[0] = q[0] * (-1, 1, 1); q[1] = [f[::-1] for f in q[1]]
    return q
def M4(R=None, t=(0, 0, 0)): m = np.eye(4); m[:3, :3] = np.eye(3) if R is None else R; m[:3, 3] = t; return m
def setm(o, m): o.matrix_world = Matrix([[float(x) for x in r] for r in m])
class Robot:
    UA, FA, TH, SH = 2.35, 2.55, 2.45, 2.35                                                                     # upper arm, forearm, thigh, shin
    def __init__(s):
        mk = lambda n, p, a=34: mesh(n, p[0], p[1], col=p[2], emi=p[3], auto=a); s.o = dict(torso=mk('torso', torso()), door=mk('door', door()), pelvis=mk('pelvis', pelvis()), head=mk('head', head()))
        s.eyec = eye(1)[2].copy()
        for q, n in ((-1, 'R'), (1, 'L')):                                                                     # its left hand is on +x
            s.o['sh' + n] = mk('sh' + n, shoulder(q)); s.o['cuff' + n] = mk('cuff' + n, cuff()); s.o['foot' + n] = mk('foot' + n, foot()); s.o['knee' + n] = mk('knee' + n, knee()); s.o['ch' + n] = mk('ch' + n, chimney()); s.o['eye' + n] = mk('eye' + n, eye(q)); h = hand(.3, -q); s.o['hand' + n] = mk('hand' + n, h)
            V, m, k = rings((0, 0, 0), (0, .5, -2), (0, 0, -4), [.66] * 3, 7); s.o['arm' + n] = mesh('arm' + n, V, ring_faces(m, k), col=steel(V, STEEL, 90), auto=50); V, m, k = rings((0, 0, 0), (0, -.5, -2), (0, 0, -4), [.9] * 3, 9); s.o['leg' + n] = mesh('leg' + n, V, ring_faces(m, k), col=steel(V, STEEL, 91), auto=50)
        s.pose()
    def eyes(s, lv, col='#ffb347'):
        for n in 'LR': me = s.o['eye' + n].data; c = np.tile(rgb('#2b1a12') * (1 - min(lv, 1)) + rgb(col) * min(lv, 1), (len(me.vertices), 1)); setcol(me, c, min(1.0, lv)); me.update()
    def pose(s, at=(0, 0, 0), yaw=0.0, lean=(0, 0, 0), head=(0, 0, 0), feet=None, hands=None, open_=0.0, hip=0.0, kpole=None):
        """at = where the hips are (0,0,0 = standing); lean = degrees (x forward, y side, z turn) of the boiler; feet {'L': (pos, pitch, yaw)} ankles; hands {'L': (pos, R 3x3 of the hand, curl, elbow pole)}; open_ = hatch 0..1"""
        Y = turn((0, 0, 1), yaw); O = np.asarray(at, float); P0 = O + Y @ A3(0, 0, 6.0 + hip); setm(s.o['pelvis'], M4(Y, P0)); R = Y @ turn((0, 0, 1), lean[2]) @ turn((0, 1, 0), lean[1]) @ turn((1, 0, 0), lean[0]); B = P0 + Y @ A3(0, 0, .25); b = lambda p: B + R @ (np.asarray(p, float) - A3(0, 0, 5.5)); s.R, s.b = R, b; setm(s.o['torso'], M4(R, b((0, 0, 0))))
        D = turn((0, 0, 1), -open_ * 118); setm(s.o['door'], M4(R @ D, b(HINGE - D @ HINGE))); H = R @ turn((0, 0, 1), head[2]) @ turn((0, 1, 0), head[1]) @ turn((1, 0, 0), head[0]); s.H = H; s.hp = b(HC)
        for n in ('head', 'eyeL', 'eyeR'): setm(s.o[n], M4(H * HS, s.hp))
        for q, n in ((-1, 'R'), (1, 'L')):
            S0 = b((q * 3.08, .0, 8.98)); f = (feet or {}).get(n) or (O + Y @ A3(q * 1.25, 0, 1.15), 0, 0); fp = np.asarray(f[0], float); FRm = Y @ turn((0, 0, 1), f[2]) @ turn((1, 0, 0), f[1]); hp = P0 + Y @ A3(q * 1.0, 0, -.55); k, e = ik(hp, fp + FRm @ A3(0, 0, .15), s.TH, s.SH, (kpole or {}).get(n, Y @ A3(q * .12, -1, 0))); V, _, _ = rings(hp, k, e, [1.0, .92, .84], 9, up=Y @ A3(1, 0, 0)); move(s.o['leg' + n], V); setm(s.o['foot' + n], M4(FRm, fp)); d = nrm(e - hp); f_ = nrm(k - (hp + e) / 2 + Y @ A3(0, -.02, 0)); f_ = nrm(f_ - d * (f_ @ d)); kR = np.stack([np.cross(-f_, -d), -f_, -d], 1); setm(s.o['knee' + n], M4(kR, k + f_ * .74 * 1.0))
            hd = (hands or {}).get(n) or (S0 + R @ A3(q * .35, -.5, -4.4), None, .55, None); wp = np.asarray(hd[0], float); pole = R @ A3(q * .75, .8, -.1) if hd[3] is None else np.asarray(hd[3], float); el, w = ik(S0, wp, s.UA, s.FA, pole); fd = nrm(w - el); V, _, _ = rings(S0 + (el - S0) * .22, el, w, [.70, .66, .62], 7, up=R @ A3(0, 1, 0)); move(s.o['arm' + n], V)
            HR = hd[1] if hd[1] is not None else swing(R @ A3(0, 0, 1), fd) @ R; cR = swing(HR @ A3(0, 0, 1), fd) @ HR; setm(s.o['cuff' + n], M4(cR, w - fd * 1.72)); g = hand(hd[2] if not isinstance(hd[2], dict) else hd[2]['c'], -q, **({} if not isinstance(hd[2], dict) else {k_: v for k_, v in hd[2].items() if k_ != 'c'})); move(s.o['hand' + n], g[0]); setm(s.o['hand' + n], M4(HR, w)); ud = nrm(el - S0); sR = swing(R @ A3(0, 0, -1), nrm(ud * .55 + R @ A3(0, 0, -.6))) @ R; setm(s.o['sh' + n], M4(sR, S0 + R @ A3(0, 0, .12))); s.__dict__['w' + n], s.__dict__['HR' + n], s.__dict__['el' + n] = w, HR, el
            setm(s.o['ch' + n], M4(R @ turn((0, 1, 0), q * 7) @ turn((1, 0, 0), -7), b((q * 1.35, 1.35, 8.9))))
# ---------------------------------------------------------------- the world around it
PALR = dict(shade='#1d6a80', dark='#06202a', light='#eafcff', rim='#ff8a2e', rimw=1.0, lines=.75)
def fast(S):
    """windows and lamps must not count as lights: no sandy noise, 3 times faster"""
    mat().cycles.emission_sampling = 'NONE'; S.cycles.use_light_tree = False
def proj(cam, p, w=W, h=H):
    """place in the picture (0..1, 0..1) of a point; third = distance"""
    q = np.array(cam.matrix_world.inverted()) @ np.append(np.asarray(p, float), 1); f = cam.data.lens / cam.data.sensor_width; d = max(1e-3, -q[2]); return .5 + q[0] / d * f, .5 - q[1] / d * f * w / h, d
def street(seed=3, x0=6.4, yy=-26):
    """stones, kerbs and two rows of old houses with lit windows"""
    rs = np.random.RandomState(seed); g = []
    for iy in range(46):
        for ix in range(-9, 10): g.append(tr(box(.72, .42, .30, .05, col=rgb('#4d6b74') * rs.uniform(.86, 1.12), rust=0), turn((0, 0, 1), rs.uniform(-2, 2)), (ix * .74 + (iy % 2) * .37, -15.5 + iy * .43, -.15 + rs.uniform(-.03, .03))))
    g = join(*g); o1 = mesh('stones', g[0], g[1], col=g[2], auto=30); ps = [part([(-60, -60, -.10), (60, -60, -.10), (60, 60, -.10), (-60, 60, -.10)], [(0, 1, 2, 3)], col=rgb('#1c2f38'), rust=0)]
    for sd in (-1, 1):
        ps.append(tr(box(3.2, 90, .34, col=rgb('#5b7a82'), rust=0), None, (sd * (x0 + 2.2), 0, .02))); y = yy
        for k in range(9):
            b, h = rs.uniform(6.5, 9.0), rs.uniform(13, 23); c = rgb(('#28505c', '#21414c', '#305a63')[k % 3]); x = sd * (x0 + 1.2 + 5); ps.append(tr(box(10, b - .15, h, col=c, rust=0), None, (x, y + b / 2, h / 2))); f = x - sd * 5; ps.append(tr(box(.8, b + .1, .5, col=c * 1.25, rust=0), None, (f, y + b / 2, h - .6))); ps.append(tr(box(.45, b, .28, col=c * 1.25, rust=0), None, (f, y + b / 2, 4.2)))
            for iz in range(int((h - 5) / 2.9)):
                for iw in range(3):
                    on = rs.rand() < .42; wc = rgb('#ffb54a') if on else rgb('#0c1d24'); yw, zw = y + b * (iw + .5) / 3, 6.2 + iz * 2.9; ps.append(part([(f - sd * .02, yw + a_, zw + c_) for a_, c_ in ((-.55, -.85), (.55, -.85), (.55, .85), (-.55, .85))], [(0, 1, 2, 3)], col=wc, rust=0, emi=.85 if on else 0)); ps.append(tr(box(.22, 1.5, .16, col=c * 1.4, rust=0), None, (f, yw, zw - .97))); ps.append(tr(box(.10, .07, 1.7, col=c * 1.2, rust=0), None, (f - sd * .03, yw, zw))); ps.append(tr(box(.10, 1.1, .07, col=c * 1.2, rust=0), None, (f - sd * .03, yw, zw)))
            y += b
    q = join(*ps); o2 = mesh('houses', q[0], q[1], col=q[2], emi=q[3], auto=30); o2.visible_shadow = False; print('street', len(g[0]), len(q[0])); return o1, o2
class Puffs:
    """clouds of smoke, steam or dust: n balls in one object. set(P (n,3), r (n,))"""
    def __init__(s, name, n, col, sub=2, seed=0):
        b = ico(1.0, sub, rust=0, col=rgb(col)); s.b = b[0]; s.n = n; s.k = len(b[0]); F = [tuple(q + i * s.k for q in f) for i in range(n) for f in b[1]]; s.q = np.stack([s.b * (1 + .10 * vn(s.b * 1.6 + i * 7.3, 1.0, seed)[:, None]) for i in range(n)]); s.o = mesh(name, np.zeros((n * s.k, 3)), F, col=np.tile(rgb(col), (n * s.k, 1)))
    def set(s, P, r): r = np.maximum(np.asarray(r, float), 1e-4); move(s.o, (s.q * r[:, None, None] + np.asarray(P, float)[:, None]).reshape(-1, 3))
def smoke_at(p0, t, n=9, seed=0, rise=2.6, size=.55, wind=(1.1, .5, 0), life=1.5):
    """an endless trail from a chimney: groups of 3 balls make one cloud"""
    rs = np.random.RandomState(seed + 50); g = np.arange(n) // 3; m = (n + 2) // 3; j = rs.uniform(-1, 1, (n, 3)); u = ((g / m + t / life) % 1.0); P = np.asarray(p0, float) + np.outer(u * life, (0, 0, rise)) + np.outer(u ** 1.5 * life, wind) + j * (.10 + .85 * u[:, None]) * (1, 1, .7); return P, size * (.55 + 1.7 * u) * rs.uniform(.7, 1.15, n) * np.where(u > .88, (1 - u) / .12, 1) * np.minimum(1, .3 + u * 6)
def spot(im, cx, cy, r, col, amt=1.0, beams=0, seed=0, keep=False):
    """light added on the finished drawing"""
    h, w = im.shape[:2]; x, y = grid(h, w); X, Y = x - cx * w, y - cy * h; d = np.hypot(X, Y) / (r * w); g = np.exp(-d * d * 1.6) * .75 + np.exp(-d * 2.2) * .35
    if beams: a = np.arctan2(Y, X); rs = np.random.RandomState(seed); b = sum(np.clip(np.cos((a - rs.uniform(-3.14, 3.14))) - math.cos(rs.uniform(.05, .13)), 0, 1) * 160 for _ in range(beams)); g = g + np.clip(b, 0, 1) * np.exp(-d * .8) * .55 * np.clip(d * 3, 0, 1)
    if keep: return np.clip(im + g[..., None] * rgb(col) * amt * (.10 + 1.0 * im), 0, 1)                         # dark things stay dark in front of the light
    return 1 - (1 - np.clip(im, 0, 1)) * (1 - np.clip(g[..., None] * rgb(col) * amt, 0, 1))
def sky(w, h, cx=.5, cy=.3, fr=0, warm=.55):
    im = grad(h, w, '#03121b', '#0e5a6c', .8); im = rays(im, cx, cy, '#14718a', 18, 4, turn=.02 * fr); t = np.linspace(0, 1, h, dtype=np.float32)[:, None] * np.ones((1, w), np.float32); return halft(im, '#ff8a2e', np.clip((t - .60) * 1.9, 0, .85) * warm / .55, 15)
def slam(im, fr, cx, cy, hot='#ffb03a', inv=False):
    """impact picture: only ink and light"""
    g = im.mean(-1); g = cv2.GaussianBlur(g.astype(np.float32), (0, 0), 1.2); m = sm(.20, .24, g)[..., None]; b = rgb('#fff6e2') if not inv else rgb('#0a0d10'); k = rgb('#0a0d10') if not inv else rgb(hot); o = k * (1 - m) + b * m; h2 = sm(.45, .50, g)[..., None] * (0 if inv else 1); warm = sm(.02, .10, im[..., 0] - im[..., 2])[..., None]; o = o * (1 - warm * m) + rgb(hot) * warm * m; return speed(o, cx, cy, fr, 90, '#fff6e2' if inv else '#0a0d10', 1.0, .30)
# ---------------------------------------------------------------- S04a: the foot comes down
IMP = 8 / 24                                                                                                   # the moment it hits
def scene_a(w=W, h=H, n=44):
    S, cam = start(w=w, h=h, spp=4, over=OV); fast(S); R = Robot(); street(); w2, h2 = int(w * OV), int(h * OV); rs = np.random.RandomState(8); fx, fy = -1.15, -4.6                          # where the foot lands
    NB = 90; an = np.sort(rs.uniform(0, 6.283, NB)); hb = rs.uniform(.35, 1.25, NB) * np.where(np.arange(NB) % 4 == 0, 1.25, .75); wb = rs.uniform(.06, .17, NB); drop = Puffs('drops', 60, '#dff8ff', 1, 6); setcol(drop.o.data, np.tile(rgb('#dff8ff'), (len(drop.o.data.vertices), 1)), .8); wa = rs.uniform(0, 6.283, 60); wv = np.stack([np.sin(wa) * rs.uniform(1.2, 4.2, 60), -np.cos(wa) * rs.uniform(1.2, 4.2, 60), rs.uniform(3, 8.5, 60)], 1); wr_ = rs.uniform(.03, .085, 60)
    crown = mesh('crown', np.zeros((NB * 8, 3)), [(i * 8 + j * 2, i * 8 + j * 2 + 1, i * 8 + j * 2 + 3, i * 8 + j * 2 + 2) for i in range(NB) for j in range(3)], col=rgb('#bfeaf6'), emi=.70); hb = hb * (1 - .62 * np.clip(np.cos(an), 0, 1)); ck = []
    for i in range(15):
        a = i / 15 * 6.283 + rs.uniform(-.15, .15); L = rs.uniform(2.0, 4.6) * (1 - .55 * max(0, math.cos(a))); p = A3(math.sin(a) * .9, -math.cos(a) * 1.7 - .5, 0); d = A3(math.sin(a), -math.cos(a), 0); q = [p]; wd = [.085]
        for k in range(5): d = nrm(d + rs.uniform(-.5, .5, 3) * (1, 1, 0)); p = p + d * L / 5; q.append(p); wd.append(.085 * (1 - (k + 1) / 5.0))
        q = np.array(q); sd = np.stack([-np.gradient(q[:, 1]), np.gradient(q[:, 0]), q[:, 2] * 0], 1); sd /= np.linalg.norm(sd, axis=1, keepdims=True) + 1e-9; wd = np.array(wd)[:, None]; ck.append(part(np.concatenate([q + sd * wd, q - sd * wd]), [(j, j + 6, j + 7, j + 1) for j in range(5)], col=rgb('#05090c'), rust=0))
    ck = join(*ck); crack = mesh('crack', ck[0], ck[1], col=ck[2]); setm(crack, M4(None, (fx, fy, -50)))
    ND = 30; da = rs.uniform(0, 6.283, ND); dv = np.stack([np.sin(da) * rs.uniform(1.5, 5, ND), -np.cos(da) * rs.uniform(1.5, 5, ND), rs.uniform(4, 9.5, ND)], 1); dp = np.stack([np.sin(da) * 1.2, -np.cos(da) * 2.1 - .5, np.full(ND, .1)], 1); deb = Puffs('debris', ND, '#5f7f88', 1, 5); deb.q = deb.q * rs.uniform(.6, 1.3, (ND, 1, 3)); dr = rs.uniform(.07, .24, ND)
    dust = Puffs('dust', 26, '#9db9bf', 3, 3); du = rs.uniform(0, 6.283, 26); ds = rs.uniform(.8, 1.3, 26); sm1, sm2 = Puffs('smL', 15, '#7d9ca3', 3, 1), Puffs('smR', 15, '#7d9ca3', 3, 2)
    sun('key', (.62, -.62, .52)); sun('rim', (-.90, .42, .22)); sun('fill', (-.2, -1, -.35))
    def pic(i, t):
        q = t / IMP; z = 2.35 * (1 - min(q, 1) ** 2.4); aft = max(0.0, t - IMP); pit = 20 * (1 - min(q, 1) ** 1.5); dip = -.55 * sm(0, .10, aft) * math.exp(-aft * 2.2) if aft else 0
        up = sm(.54, 1.02, t); bod = A3(0, -2.35 + .55 * (1 - min(q, 1)), -.62 + .45 * (1 - min(q, 1)) + dip); fp = A3(fx, fy - .15 * (1 - min(q, 1)), 1.15 + z); hd = (30 * up + 4, 0, 6 - 10 * up)
        R.pose(at=bod, lean=(13 - 5 * up, -3, 7), head=hd, feet=dict(R=(fp, pit, 6), L=((1.45, 1.35, 1.15), 0, -10)), hands=dict(R=((-3.9, -1.2 - .3 * up, 5.4 + dip), None, .85, None), L=((3.9, -3.2 + .6 * up, 5.2 + dip), None, .85, None)))
        lv = 0.0 if t < 1.0 else (1.0 if t < 1.05 else .12 if t < 1.13 else 1.0); R.eyes(lv)
        a = aft / .55; V = []; hh = 4 * a * (1 - a) if 0 < a < 1 else 0                                         # water crown, stones, dust
        for k in range(NB):
            c, s_ = math.sin(an[k]), -math.cos(an[k]); b0 = A3(c * 1.12, s_ * 2.0 - .55, 0); o = A3(c, s_, 0); sd = A3(-s_, c, 0); rr = .15 + 1.5 * a
            for j, (u_, wd) in enumerate(((0, 1), (.45, .85), (.8, .45), (1.0, .06))): p = b0 + o * rr * (.30 + 1.25 * u_ ** 2.2) + A3(0, 0, hb[k] * hh * u_); V += [p - sd * wb[k] * wd, p + sd * wb[k] * wd]
        Q = np.stack([np.sin(wa) * 1.15, -np.cos(wa) * 2.0 - .5, np.full(60, .1)], 1) + wv * aft - A3(0, 0, 7) * aft * aft + (fx, fy, 0); drop.set(Q, np.where((Q[:, 2] > 0) & (t >= IMP - 1e-6) & (Q[:, 1] > -7.6), wr_, 0)); V = np.array(V) + (fx, fy, .02); move(crown, V if hh > 0 else V * 0 - (0, 0, 50)); setm(crack, M4(np.eye(3) * min(1.0, .45 + aft * 6), (fx, fy, .085 if t >= IMP - 1e-6 else -50)))
        P = dp + dv * aft - A3(0, 0, 7) * aft * aft; P[:, 2] = np.maximum(P[:, 2], .08); hit = t >= IMP - 1e-6; P = P + (fx, fy, 0); deb.set(P, np.where(hit & (P[:, 1] > -7.1), dr, 0)); rr = 1.4 + 4.2 * eout(aft / .8, 3); DP = np.stack([np.sin(du) * rr * ds * .9 + fx, -np.cos(du) * rr * ds * .8 + fy + .2, .25 + .55 * aft * ds], 1); dust.set(DP, (np.minimum(aft * 7, 1) * .58 * ds * (1 - .55 * sm(.3, 1.2, aft)) * sm(-7.0, -6.0, DP[:, 1])) if hit else ds * 0)
        for q_, o_ in ((1, sm1), (-1, sm2)): Q, r_ = smoke_at(R.b((q_ * 1.8, 1.8, 12.45)), t, 15, 4 + q_, rise=3.4, size=.62, wind=(1.5 * q_, 2.4, 0), life=1.7); o_.set(Q, r_)
        e = up * up * (3 - 2 * up); sh = 0 if not hit else .30 * math.exp(-aft * 6.5); jx, jz = sh * wob(t, 9, 1), sh * wob(t, 11, 2); a_ = lerp((-.55, -8.85, .30), (2.3, -12.4, .9), e); b_ = lerp((-.98, -4.6, 2.25 - .55 * min(q, 1)), (-.15, -3.1, 9.2), e)       # the camera: on the ground, then it whips up the leg
        look(cam, a_ + (jx, 0, abs(jz)), b_ + (jx * 1.5, 0, jz * 1.5), lerp(19, 28, e), roll=-6 + 10 * e + 6 * sh * wob(t, 8, 3)); hx, hy, _ = proj(cam, R.hp + A3(0, 0, 1), w2, h2)
        im = ink(shoot(S), sky(w2, h2, hx, hy, i, .55 - .25 * e), i, {**PALR, 'lines': .95})
        if lv > .5: im = spot(im, hx, hy, .30, '#ff8a24', .85, 7, i // 2)
        return im
    def post(im, i, t):
        im = rain(im, i, 170, ang=9, amt=.42)
        if t < IMP - 1e-6: im = speed(im, .45, -.35, i, 46, '#dff6ff', .55, .75)
        elif i in (8, 9): im = slam(im, i, .45, .58, inv=(i == 9))
        elif .56 < t < 1.0: m = 4 * (t - .56) * (1.0 - t) / .44 ** 2; k = int(h * .055 * m) | 1; im = cv2.blur(im, (1, k)) if k > 2 else im
        return im
    def cm(t): aft = t - IMP; k = .030 * math.exp(-aft * 7) if aft >= -1e-6 else 0; return dict(zoom=1.06 + (.10 * math.exp(-aft * 9) if aft >= -1e-6 else 0) + .03 * sm(.95, 1.8, t), dx=k * wob(t, 12, 5), dy=k * wob(t, 13, 6) * 1.4, rot=k * 40 * wob(t, 10, 7))
    return dict(S=S, cam=cam, R=R, pic=pic, post=post, cam2=cm, n=n)
# ---------------------------------------------------------------- the man of 1939: suit, coat, hat
class Man:
    SC = .104
    def __init__(s, name='man'):
        import human as HU
        B = s.B = Body(male=1, torso_scale_horiz=.4); w = B.w; r = B.rest; c = np.tile(rgb('#141c23'), (len(r), 1)); hands = w('wrist', 'finger', 'metacarpal') > .5; c[hands] = rgb('#d79a74'); c[(w('head', 'neck02', 'neck03', 'jaw', 'levator', 'special', 'oculi', 'orbic', 'risor', 'temporalis', 'tongue', 'eye') > .5)] = rgb('#d79a74'); c[(w('foot', 'toe') > .4)] = rgb('#120d0c'); c[(w('upperleg', 'lowerleg') > .5) & (w('foot', 'toe') < .4)] = rgb('#10171d'); s.o = B.obj(name, c, sub=0)
        f = B.M.faces('helper-skirt', lambda p: p[:, 2] > -3.4); s.u, F = HU.compact(B.V0, f); s.coat = mesh(name + '_coat', B.V0[s.u], F, col=rgb('#18222a')); h = join(lathe([(1.62, 0), (1.78, .10), (1.70, .16), (.98, .14), (.98, .20), (.94, .95), (.70, 1.22), (.30, 1.12), (.0001, 1.10)], 30, sx=.88, sy=1.06, col=rgb('#1c1512'), rust=0), lathe([(1.0, .14), (1.02, .16), (1.02, .42), (1.0, .44)], 30, sx=.88, sy=1.06, col=rgb('#0d0a0a'), rust=0)); s.hat = mesh(name + '_hat', h[0], h[1], col=h[2], auto=35); s.top = B.rest[:, 2].max()
    def set(s, p, face, step=0.0, hold=1.0, bow=0.0, lift=0.0, show=True):
        """p = place of the feet; face = direction he looks (x, y); step = walked steps; hold = hand on the hat 0..1"""
        for o in (s.o, s.coat, s.hat): o.hide_render = not bool(show)
        a = math.pi * step; A, K = 27 * math.sin(a), lambda v: math.radians(v); D = {}
        for q, sg in (('L', 1), ('R', -1)):
            t_ = sg * A * min(1, step * 4); kn = 12 + 42 * max(0, math.cos(a) * sg) * min(1, step * 4); u_ = (.07 * sg, -math.sin(K(t_ + 6)), -math.cos(K(t_ + 6))); l_ = (.04 * sg, -math.sin(K(t_ + 6 - kn)), -math.cos(K(t_ + 6 - kn))); D[f'upperleg01.{q}'] = D[f'upperleg02.{q}'] = u_; D[f'lowerleg01.{q}'] = D[f'lowerleg02.{q}'] = l_; D[f'upperarm01.{q}'] = D[f'upperarm02.{q}'] = (.28 * sg, math.sin(K(t_ * .9)), -1); D[f'lowerarm01.{q}'] = D[f'lowerarm02.{q}'] = (.10 * sg, -.35 + math.sin(K(t_ * .7)), -1)
        for k_, v in (('upperarm01.R', (-.75, -.35, .40)), ('upperarm02.R', (-.75, -.35, .40)), ('lowerarm01.R', (.75, -.12, .80)), ('lowerarm02.R', (.75, -.12, .80))): D[k_] = np.asarray(D[k_], float) * (1 - hold) + np.asarray(v, float) * hold
        V = s.B.pose(D, rot={'spine03': (bow, 0, 0), 'spine01': (bow, 0, 0), 'neck02': (-bow * .5, 0, 0)}, curl=(35, 30)); R = turn((0, 0, 1), math.degrees(math.atan2(face[0], -face[1]))); lo = V[:, 2].min(); T = lambda q: (np.asarray(q) - (0, 0, lo)) @ R.T * s.SC + np.asarray(p, float) + (0, 0, lift); move(s.o, T(V)); move(s.coat, T(s.B.X[s.u] * 1.0)); H = s.B.frame('head'); hb = s.B.J['head'][0]; q = hb + H @ (A3(0, -.30, s.top - .72) - s.B.R.h[s.B.R.i['head']]); setm(s.hat, M4(R @ H @ turn((1, 0, 0), 7) * s.SC, T(q)))
# ---------------------------------------------------------------- S04b: the hatch, the man, the punch
C1, C2 = 50, 59                                                                                                # cuts: head, punch
def scene_b(w=W, h=H, n=80):
    S, cam = start(w=w, h=h, spp=4, over=OV); fast(S); R = Robot(); street(seed=5); M = Man(); w2, h2 = int(w * OV), int(h * OV); st = Puffs('steam', 30, '#c3dcdf', 3, 9); rs = np.random.RandomState(4); sm1, sm2 = Puffs('smL', 15, '#7d9ca3', 3, 1), Puffs('smR', 15, '#7d9ca3', 3, 2); cl = np.arange(30) // 5; su = np.stack([np.where(cl % 2 == 0, 1, -1) * (.6 + .4 * rs.uniform(0, 1, 30)), rs.uniform(-1, 1, 30), rs.uniform(-1, 1, 30)], 1); sp_ = (cl // 2 + .5) / 3 + rs.uniform(-.10, .10, 30); jt = rs.uniform(-.34, .34, (30, 3))
    zf = nrm(A3(-.80, -.60, .05)); yb = A3(0, 0, -1); xb = nrm(np.cross(yb, zf)); yb = np.cross(zf, xb); HL = np.stack([xb, yb, zf], 1); fist = np.stack([A3(1, 0, 0), A3(0, 0, 1), A3(0, -1, 0)], 1)
    def pic(i, t):
        f = i; extra = None; steam = np.zeros(30); SPt = np.zeros((30, 3)); pal = {**PALR, 'lines': .9}
        if f < C1:                                                                                             # the giant lifts him up like a toy
            op = .30 + .78 * back(f / 13, 1.4) if f < 14 else 1.08 - .08 * sm(14, 18, f); op = op if f < 39 else op * (1 - ein((f - 39) / 7, 2.2)); op = max(0.0, op); hs = (f - 46) if f >= 46 else None; kick = .16 * math.exp(-hs * .6) if hs is not None else 0
            up = 1 - eout(f / 15, 2.4); away = sm(31, 41, f); pc = A3(.62, -3.02, 7.16) + A3(0, 0, -3.1) * up + A3(0, 0, -.10 * math.sin(min(max(f - 13, 0) / 5, 1) * 3.14)) + A3(2.0, -.8, -2.6) * away; wr = pc - zf * .82; R.pose(lean=(1.5 + 6 * kick * 3, 0, -2), head=(20 - 4 * away, 0, -6), at=(0, kick, 0), open_=op, hands=dict(L=(wr, HL, dict(c=.10 + .30 * away, fan=.5, thumb=.05), (1.2, -.2, -.6)), R=((-4.0, -.8, 5.6), None, .7, None))); R.eyes(.30)
            top = pc[2] + .34; k = sm(15, 33, f); a_, b_ = A3(.62, -3.05, top), A3(.0, -.62, 7.56); p = a_ * (1 - k) + b_ * k; p[2] = lerp(top, 7.56, sm(.18, .42, k)) if f < 34 else 7.56; fd = nrm(b_ - a_); M.set(p, (fd[0], fd[1]), step=3.0 * k, hold=1 - sm(30, 36, f) * .6, bow=6 * k * (1 - k) * 4, lift=.05 * abs(math.sin(3.0 * k * math.pi)), show=f < 47)
            c = R.b((0, -2.1, 7.9)); e = f / 47; look(cam, lerp((2.5, -13.4, 10.3), (1.5, -12.2, 9.6), e) + A3(wob(t, 9, 1), 0, wob(t, 11, 2)) * kick * .9, lerp((.0, -2.2, 8.0), (.02, -2.0, 8.75), sm(0, .55, e)), 43, roll=-3 + 4 * e); sun('key', (-.35, -.72, .75)); sun('rim', (-.25, .93, .25)); sun('fill', (.3, -1, -.2)); g = min(1, op)
            steam = (.34 + .20 * su[:, 1]) * (.55 + .75 * min(1, t * 1.6)) * (sm(0, .10, t + .05) * (1 - sm(.55, 1.1, t))) if f < 30 else (.55 * sm(46, 47, f) * (1 - sm(49, 60, f)) * (.6 + .8 * sp_)); u_ = min(1.3, t * 1.5) if f < 30 else min(1.5, (f - 45) * .12); side = np.where(su[:, 0] > 0, 1, -1); SPt = c + np.stack([side * (1.35 + .9 * u_ * (1 + su[:, 1] * .4)), -.35 - .9 * u_ * (1 + su[:, 2] * .5), -1.0 + 2.3 * sp_ + .9 * u_], 1) + jt * (.7 + .6 * u_)
            cx, cy, _ = proj(cam, R.b((.0, -1.4, 7.9)), w2, h2); extra = (cx, cy, .30, '#ff9a30', .62 * g, 9)
        elif f < C2:                                                                                           # awake
            q = f - C1; M.set((0, 0, -50), (0, 1), show=False); lv = 0.0 if q < 2 else (1.0 if q < 3 else .2 if q < 4 else 1.0); R.pose(lean=(6, 0, 4), head=(16 - 10 * sm(1, 5, q), -4 + 4 * sm(2, 6, q), 10 - 8 * sm(2, 7, q)), hands=dict(R=((-4.2, 1.0, 7.0), None, 1.0, None))); R.eyes(lv, '#ffc24d'); c = R.hp + R.H @ A3(0, 0, .95); look(cam, c + (-1.7 + .05 * q, -7.3 + .10 * q, -1.3), c + (.05, 0, -.05), 40, roll=5); sun('key', (.75, -.35, .60)); sun('rim', (-.85, .40, .30)); sun('fill', (.2, -1, -.2))
            u_ = np.clip((q - 1.5) / 7, 0, 1); side = np.where(su[:, 0] > 0, 1, -1); SPt = c + np.stack([side * (1.15 + 3.2 * eout(u_ * (.5 + .7 * sp_), 2)), .3 + su[:, 1] * .3, .2 + su[:, 2] * .35 + 1.3 * u_ * sp_], 1) + jt * (.4 + u_); steam = (.20 + .60 * u_) * (.6 + .6 * sp_) * (u_ > 0)
            cx, cy, _ = proj(cam, R.hp + R.H @ A3(0, -.8, 1.13), w2, h2); extra = (cx, cy, .34, '#ff8a24', 1.05 * lv, 11) if lv > .1 else None
        else:                                                                                                  # and it hits
            q = f - C2; a = sm(-1, 2.6, q); b = np.clip((q - 3) / 6.6, 0, 1); b = b * b * (1.35 - .35 * b); tw = 30 * a * (1 - b) - 52 * b; M.set((0, 0, -50), (0, 1), show=False); cp = A3(-1.1, -8.3, 9.0); p0, p1, p2 = A3(-3.9, -1.6, 7.0), A3(-4.75, .15, 8.55), A3(-.78, -6.60, 9.40); wr = (p0 * (1 - a) + p1 * a) * (1 - b) + p2 * b + A3(-.6, 0, .25) * 4 * b * (1 - b); over = max(0, q - 10); wr = wr + A3(0, .10 * math.sin(min(over, 4) / 4 * 3.14), 0)
            FRt = turn((0, 0, 1), -26 * (1 - b)) @ fist @ turn((1, 0, 0), 26 * a * (1 - b)); R.pose(at=(0, .5 * a * (1 - b) - 1.3 * b, -.25 * a * (1 - b)), lean=(2 - 5 * a * (1 - b) + 20 * b, 0, -tw), head=(10 + 8 * b, 0, tw * .75), hands=dict(R=(wr, FRt, 1.0, (-1, .5, .25)), L=((3.9, -2.6 + 2.6 * b, 6.9), None, .95, None))); R.eyes(1.0, '#ffc24d'); jj = .10 * math.exp(-over * .5) if q >= 10 else .015; look(cam, cp + A3(wob(t, 9, 1), 0, wob(t, 12, 2)) * jj, lerp((-.75, -1.0, 9.0), (-1.05, -1, 9.0), b), 19.5, roll=7 - 12 * b); sun('key', (.35, .10, .95)); sun('rim', (-.72, .42, .40)); sun('fill', (.5, -.6, -.5)); st.set(np.zeros((30, 3)) - 90, np.zeros(30)); cx, cy, _ = proj(cam, R.hp + R.H @ A3(0, -.8, 1.13), w2, h2); extra = (cx, cy, .24, '#ff8a24', .9 * (1 - b), 7); pal['lines'] = 1.0
        if f < C2: st.set(SPt, steam)
        for q_, o_ in ((1, sm1), (-1, sm2)): Q, r_ = smoke_at(R.b((q_ * 1.8, 1.8, 12.45)), t + 1, 15, 4 + q_, rise=3.4, size=.62, wind=(1.5 * q_, 2.4, 0), life=1.7); o_.set(Q, r_)
        pal['rimw'] = 0.0 if f >= C2 + 10 else 1.0; im = ink(shoot(S), sky(w2, h2, .5, .30 if f < C1 else .45, i, .30), i, pal)
        if extra: im = spot(im, *extra[:5], extra[5], i // 2, keep=f < C1)
        return im
    def post(im, i, t):
        im = rain(im, i, 110, ang=9, amt=.34)
        if i in (46, 47): im = slam(im, i, .48, .45, inv=(i == 47))
        if i == 52: im = 1 - (1 - np.clip(im, 0, 1)) * .72
        q = i - C2
        if 5 <= q < 10: im = speed(im, .44, .47, i, 80, '#ffe9c4', .85, .30 - .02 * q)
        if q in (10, 11):                                                                                    # the fist hits the lens: a white and a black picture
            z, k = ('#fff6e2', '#0a0d10') if q == 10 else ('#0a0d10', '#ffb03a'); o = np.broadcast_to(rgb(z), im.shape).astype(np.float32).copy(); o = speed(o, .5, .47, i, 170, k, 1.0, .10); ln_ = sm(.10, .02, im.mean(-1))[..., None] * (.0 if q == 10 else .0); im = o * (1 - ln_)
        if q >= 12: im = im * (1 - .55 * sm(12, 20, q))
        return im
    def cm(t):
        i = round(t * FPS); z = 1.05; k = 0
        if i >= 46 and i < C1: k = .028 * math.exp(-(i - 46) * .55)
        elif C1 <= i < C2: z = 1.04 + .05 * eout((i - C1) / 9, 2)
        elif i >= C2 + 10: k = .05 * math.exp(-(i - C2 - 10) * .45); z = 1.10
        return dict(zoom=z + k * 1.2, dx=k * wob(t, 12, 5), dy=k * wob(t, 13, 6) * 1.4, rot=k * 40 * wob(t, 10, 7))
    return dict(S=S, cam=cam, R=R, M=M, pic=pic, post=post, cam2=cm, n=n)
def test(d, ids, out, w=540, h=960):
    t0 = time.time(); ims = []
    for i in ids: im = d['pic'](i // 2 * 2, i // 2 * 2 / FPS); im = cam2(im.astype(np.float32), out=(w, h), **d['cam2'](i / FPS)); ims.append(paper(d['post'](im, i, i / FPS), i)); print(i, round(time.time() - t0, 1), flush=True)
    cv2.imwrite(out, np.hstack(ims), [1, 90])
if __name__ == '__main__':
    w = sys.argv[1] if len(sys.argv) > 1 else 'still'
    if w == 'still':
        S, cam = start(w=540, h=960, spp=4); R = Robot(); sun('key', (-.65, -.55, .75)); sun('rim', (.95, .45, .15)); sun('fill', (.3, -1, .1)); look(cam, (5.5, -20, 1.2), (0, 0, 7.6), 27); a = paper(ink(shoot(S), sky(540, 960), 0, PALR)); R.pose(open_=1.0, head=(14, 0, -8), lean=(6, 0, 0)); look(cam, (1.0, -12.5, 9.0), (0, 0, 10.2), 30); b = paper(ink(shoot(S), sky(540, 960), 0, PALR)); cv2.imwrite('/home/claude/p44/t/robot_a.jpg', np.hstack([a, b]), [1, 92])
    if w == 'bt': test(scene_b(540, 960), [int(q) for q in sys.argv[2].split(',')], '/home/claude/p44/t/robot_sb.jpg')
    if w in ('a', 'b'): d = scene_a() if w == 'a' else scene_b(); run('S04' + w, d['n'], d['pic'], cam=d['cam2'], post=d['post'])
    if w == 'at': test(scene_a(540, 960), [int(q) for q in sys.argv[2].split(',')], '/home/claude/p44/t/robot_sa.jpg')
