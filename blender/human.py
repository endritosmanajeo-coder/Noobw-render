# human.py - 23 Dec 2026: a real human body and face (MakeHuman base mesh and shapes, all CC0) that we can bend into monsters.
#   M = Human(old=1, thin=1, face=dict(mouth_open=.5, smile=1))      # M.v = all points of the base mesh (feet at 0, up = +z, it looks to -y, 1 unit = 10 cm)
#   me = M.skin(levels=2, part=lambda c: c[:, 2] > 13)               # smooth skin of a part: V, F(quads), groups;  M.part('helper-l-eye') = eyeball points
import os
import numpy as np
R = '/home/claude/dl/mh/'; T_ = R + 'targets/'
FILES = dict(thin='universal-female-old-minmuscle-minweight', old='caucasian-female-old', young='caucasian-female-young', thin_m='universal-male-old-minmuscle-minweight', old_m='caucasian-male-old', mouth_open='expression_units_caucasian_mouth-open', smile='expression_units_caucasian_mouth-corner-puller', lips_up='expression_units_caucasian_mouth-elevation', lips_part='expression_units_caucasian_mouth-parling', lips_later='expression_units_caucasian_mouth-part-later', retract='expression_units_caucasian_mouth-retraction', grin='expression_units_caucasian_mouth-upward-retraction', sad='expression_units_caucasian_mouth-depression', eyeL='expression_units_caucasian_eye-left-opened-up', eyeR='expression_units_caucasian_eye-right-opened-up', shutL='expression_units_caucasian_eye-left-closure', shutR='expression_units_caucasian_eye-right-closure', browL='expression_units_caucasian_eyebrows-left-inner-up', browR='expression_units_caucasian_eyebrows-right-inner-up', brow2L='expression_units_caucasian_eyebrows-left-up', brow2R='expression_units_caucasian_eyebrows-right-up', platysma='expression_units_caucasian_neck-platysma', nose='expression_units_caucasian_nose-compression', age='head_head-age-incr', oval='head_head-oval', nofat='head_head-fat-decr', long='head_head-scale-vert-incr', cheekL='cheek_l-cheek-volume-decr', cheekR='cheek_r-cheek-volume-decr', boneL='cheek_l-cheek-bones-incr', boneR='cheek_r-cheek-bones-incr', neck='neck_neck-scale-vert-incr')
_c = {}
def base():
    if 'v' not in _c:
        V, F, G = [], [], []; g = ''
        for l in open(R + 'base.obj'):
            if l[:2] == 'v ': V.append([float(x) for x in l.split()[1:4]])
            elif l[:2] == 'g ': g = l.split()[1]
            elif l[:2] == 'f ': F.append([int(x.split('/')[0]) - 1 for x in l.split()[1:]]); G.append(g)
        V = np.array(V); _c['v'] = np.stack([V[:, 0], -V[:, 2], V[:, 1]], 1); _c['f'] = np.array([f if len(f) == 4 else f + [f[-1]] for f in F]); _c['g'] = np.array(G)
    return _c['v'], _c['f'], _c['g']
def target(n):
    if n not in _c:
        d = np.zeros_like(base()[0])
        for l in open(T_ + FILES[n] + '.target'):
            if l[0] in '#\n': continue
            i, x, y, z = l.split(); d[int(i)] = float(x), -float(z), float(y)
        _c[n] = d
    return _c[n]
class Human:
    def __init__(s, **k): v, s.f, s.g = base(); s.v0 = v.copy(); s.k = k; s.v = v + sum((target(n) * w for n, w in k.items()), np.zeros_like(v))
    def part(s, g): return np.unique(s.f[s.g == g])
    def faces(s, g='body', where=None):
        f = s.f[s.g == g]
        if where is not None: f = f[where(s.v[f].mean(1))]
        return f
def subdivide(v, f, n=1):
    """Catmull-Clark; returns the matrix-free steps so that several shapes can use the same faces: v may be (points, 3, shapes)"""
    for _ in range(n):
        N = len(v); tri = f[:, 2] == f[:, 3]; assert not tri.any(), 'only four-sided faces'
        e = np.sort(np.stack([f, np.roll(f, -1, 1)], -1).reshape(-1, 2), 1); eu, ei = np.unique(e, axis=0, return_inverse=True); ei = ei.reshape(-1, 4); nf, ne = len(f), len(eu); fp = v[f].mean(1); cnt = np.bincount(ei.ravel(), minlength=ne); sh = (ne,) + v.shape[1:]; fs = np.zeros(sh); np.add.at(fs, ei.ravel(), np.repeat(fp, 4, 0)); mid = v[eu].mean(1); inner = cnt == 2; sp = (slice(None),) + (None,) * (v.ndim - 1); ep = np.where(inner[sp], (v[eu].sum(1) + fs) / 4, mid)
        val = np.bincount(f.ravel(), minlength=N); Q = np.zeros_like(v); np.add.at(Q, f.ravel(), np.repeat(fp, 4, 0)); Q /= np.maximum(val, 1)[sp]; RR = np.zeros_like(v); ec = np.zeros(N); np.add.at(RR, eu.ravel(), np.repeat(mid, 2, 0)); np.add.at(ec, eu.ravel(), 1); RR /= np.maximum(ec, 1)[sp]; n_ = np.maximum(val, 1)[sp]; vp = (Q + 2 * RR + (n_ - 3) * v) / n_
        bd = ~inner; be = eu[bd]; bv = np.zeros(N, bool); bv[be.ravel()] = True; BS = np.zeros_like(v); bc = np.zeros(N); np.add.at(BS, be[:, 0], v[be[:, 1]]); np.add.at(BS, be[:, 1], v[be[:, 0]]); np.add.at(bc, be.ravel(), 1); vp = np.where(bv[sp], v * .75 + BS / np.maximum(bc, 1)[sp] * .25, vp)
        v = np.concatenate([vp, ep, fp]); a = N; b = N + ne; q = np.arange(nf) + b; f = np.concatenate([np.stack([f[:, i], ei[:, i] + a, q, ei[:, (i + 3) % 4] + a], 1) for i in range(4)])
    return v, f
def compact(v, f):
    u, i = np.unique(f, return_inverse=True); return u, i.reshape(f.shape)
# ---------------------------------------------------------------- the skeleton: 163 bones, every finger and toe (MakeHuman default rig, CC0)
import json, math
RIG = R + 'rigs/'
def rot(rx=0.0, ry=0.0, rz=0.0):
    """degrees; x = nod (+ forward/down for the head), y = lean to the side, z = turn"""
    a, b, c = [math.radians(q) for q in (rx, ry, rz)]; X = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]]); Y = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]]); Z = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]]); return Z @ Y @ X
class Rig:
    """r = Rig(human); X = r.pose({'upperarm01.L': (rx, ry, rz), ...}, stretch={'lowerarm01.L': (2.0, .8)}, move=(0, 0, 0)) -> all points of the base mesh in the new pose; r.J = where the joints are now"""
    def __init__(s, M):
        s.M = M; q = json.load(open(RIG + 'default.mhskel')); w = json.load(open(RIG + 'default_weights.mhw'))['weights']; B = q['bones']; J = {k: M.v[i].mean(0) for k, i in q['joints'].items()}; s.names = []; todo = [k for k in B if B[k]['parent'] is None]
        while todo: k = todo.pop(0); s.names.append(k); todo += [c for c in B if B[c]['parent'] == k]
        s.i = {k: n for n, k in enumerate(s.names)}; s.par = [s.i.get(B[k]['parent'], -1) for k in s.names]; s.h = np.array([J[B[k]['head']] for k in s.names]); s.t = np.array([J[B[k]['tail']] for k in s.names]); W = np.zeros((len(M.v), len(s.names)), np.float32)
        for k, lst in w.items():
            for v, x in lst: W[v, s.i[k]] = x
        t = W.sum(1); W[t < 1e-6, 0] = 1; s.W = W / W.sum(1)[:, None]; s.J = None
    def pose(s, P=None, stretch=None, move=(0, 0, 0), V=None):
        P = P or {}; stretch = stretch or {}; n = len(s.names); Rw = np.zeros((n, 3, 3)); pos = np.zeros((n, 3)); S = np.zeros((n, 3, 3)); A = np.zeros((n, 3, 4), np.float32)
        for i, k in enumerate(s.names):
            p = s.par[i]; r = P.get(k); L = np.eye(3) if r is None else r if isinstance(r, np.ndarray) else rot(*r); d = s.t[i] - s.h[i]; d = d / (np.linalg.norm(d) + 1e-9); a, th = stretch.get(k, (1.0, 1.0)); S[i] = th * np.eye(3) + (a - th) * np.outer(d, d)
            if p < 0: Rw[i] = L; pos[i] = s.h[i] + np.array(move)
            else: Rw[i] = Rw[p] @ L; pos[i] = pos[p] + Rw[p] @ S[p] @ (s.h[i] - s.h[p])
            m = Rw[i] @ S[i]; A[i, :, :3] = m; A[i, :, 3] = pos[i] - m @ s.h[i]
        s.J = {k: (pos[i].copy(), pos[i] + Rw[i] @ S[i] @ (s.t[i] - s.h[i])) for i, k in enumerate(s.names)}; s.Rw = Rw; s.A = A; V = s.M.v if V is None else V; B_ = (s.W @ A.reshape(n, 12)).reshape(-1, 3, 4); return np.einsum('nij,nj->ni', B_[:, :, :3], V) + B_[:, :, 3]
