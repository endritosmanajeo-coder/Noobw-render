# touch.py: nobody walks through anybody. Measures in every shot how deep bodies, arms, giant shoes, legs, cars, houses and street furniture stick in each other, and whether the camera sees it.
#   things = {name: Thing(...)}; rows = check(things, pairs)      a Thing is made of tilted boxes and balls, all in world space
import math, fnmatch; import numpy as np
from mathutils import Vector
class Thing:
    __slots__ = ('name', 'kind', 'own', 'C', 'A', 'H', 'P', 'R')
    def __init__(s, name, kind, own=None): s.name, s.kind, s.own = name, kind, own or name; s.C, s.A, s.H, s.P, s.R = [], [], [], [], []          # boxes: centre, axes (rows), half sizes; balls: points, radius
    def box(s, M, lo, hi, shrink=.96):
        M = np.array(M); lo, hi = np.asarray(lo, float), np.asarray(hi, float); R = M[:3, :3]; sc = np.linalg.norm(R, axis=0); A = (R / np.maximum(sc, 1e-9)).T; s.C.append(M[:3, :3] @ ((lo + hi) / 2) + M[:3, 3]); s.A.append(A); s.H.append((hi - lo) / 2 * sc * shrink); return s
    def balls(s, P, r): s.P += [np.asarray(p, float) for p in P]; s.R += [float(r)] * len(P); return s
    def bound(s):
        q = [(c, np.linalg.norm(h)) for c, h in zip(s.C, s.H)] + list(zip(s.P, s.R)); lo = np.min([c - r for c, r in q], 0); hi = np.max([c + r for c, r in q], 0); return lo, hi
_BB = {}
def local_box(o):
    k = o.data.name
    if k not in _BB: n = len(o.data.vertices); co = np.empty(n * 3, np.float32); o.data.vertices.foreach_get('co', co); co = co.reshape(-1, 3); _BB[k] = (co.min(0), co.max(0))
    return _BB[k]
def tube_balls(t, k=2, shrink=.93):
    """a bent limb (toon.Tube) as a row of balls in world space"""
    R = len(t.st); co = np.empty(R * t.n * 3, np.float32); t.me.vertices.foreach_get('co', co); c = co.reshape(R, t.n, 3); mid = c.mean(1); w = float(np.median(np.linalg.norm(c - mid[:, None], axis=2).min(1)[R // 5:-(R // 5) or None])); M = np.array(t.o.matrix_world); p = (M[:3, :3] @ mid.T).T + M[:3, 3]; sc = np.linalg.norm(M[:3, 0]); return p[::k], w * sc * shrink
def ball_box(p, r, C, A, H):
    q = A @ (p - C); d = np.abs(q) - H
    if (d <= 0).all(): return r + float(-d.max())
    return r - float(np.linalg.norm(np.maximum(d, 0)))
def box_box(C1, A1, H1, C2, A2, H2):
    t = C2 - C1; ax = [*A1, *A2] + [np.cross(a, b) for a in A1 for b in A2]; best = 1e9
    for a in ax:
        n = np.linalg.norm(a)
        if n < 1e-4: continue
        a = a / n; o = (np.abs(A1 @ a) * H1).sum() + (np.abs(A2 @ a) * H2).sum() - abs(t @ a)
        if o <= 0: return o
        best = min(best, o)
    return best
def deep(a, b):
    """how deep a and b are in each other (0 = apart) and where"""
    best, at = 0.0, None
    for i in range(len(a.C)):
        for j in range(len(b.C)):
            d = box_box(a.C[i], a.A[i], a.H[i], b.C[j], b.A[j], b.H[j])
            if d > best: best = d; at = (a.C[i] if a.H[i].max() < b.H[j].max() else b.C[j])
    for x, y in ((a, b), (b, a)):
        for p, r in zip(x.P, x.R):
            for j in range(len(y.C)):
                d = ball_box(p, r, y.C[j], y.A[j], y.H[j])
                if d > best: best, at = d, p
    if a.P and b.P:
        P, Q = np.array(a.P), np.array(b.P); D = np.array(a.R)[:, None] + np.array(b.R)[None] - np.linalg.norm(P[:, None] - Q[None], axis=2); i, j = np.unravel_index(np.argmax(D), D.shape)
        if D[i, j] > best: best, at = float(D[i, j]), (P[i] + Q[j]) / 2
    return best, at
def seen(cam, p, lens=None):
    """is the point in the picture?"""
    q = cam.matrix_world.inverted() @ Vector(p); f = cam.data.lens; s = cam.data.sensor_width
    if q.z > -.3: return False
    return abs(q.x / -q.z * f / s) < .5 * 9 / 16 + .02 and abs(q.y / -q.z * f / s) < .52
def check(things, limits, ignore=()):
    """limits = {(kind, kind): allowed depth}. Returns rows (depth, name a, name b, place)"""
    T = list(things); B = [t.bound() for t in T]; rows = []
    for i in range(len(T)):
        for j in range(i + 1, len(T)):
            a, b = T[i], T[j]
            if a.own == b.own: continue
            lim = limits.get((a.kind, b.kind), limits.get((b.kind, a.kind)))
            if lim is None or any(fnmatch.fnmatch(f'{x.name}|{y.name}', g) for g in ignore for x, y in ((a, b), (b, a))): continue
            if (B[i][0] > B[j][1]).any() or (B[j][0] > B[i][1]).any(): continue
            d, at = deep(a, b)
            if d > lim: rows.append((d, a.name, b.name, at))
    return rows
def kid(ch, name):
    """a toon.Kid as things: trunk with head, and limbs"""
    vis = lambda o: o is not None and not o.hide_render; out = []; t = Thing(f'{name}.body', 'person', name)
    if vis(ch.torso): t.box(ch.torso.matrix_world, *local_box(ch.torso), .94)
    if vis(ch.head): t.box(ch.head.matrix_world, *local_box(ch.head), .92)
    out.append(t); l = Thing(f'{name}.limbs', 'person', name)
    for d in (ch.arm, ch.leg):
        for s in d.values():
            if vis(s.o): p, r = tube_balls(s); l.balls(p, r)
    if l.P: out.append(l)
    return out
