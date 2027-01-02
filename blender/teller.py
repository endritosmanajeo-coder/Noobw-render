# teller.py - 1 Jan 2027: THE TELLER. An old thing without eyes. When it opens its mouth, there is another face inside, and that one tells the story.
# Real human heads (MakeHuman, CC0), built on flesh.py
import math, os, numpy as np, bpy
from mathutils import Vector, Matrix
import flesh as FL, sculpt as SC, human as HU, colossus as CO, lidless as LL
D = bpy.data; PI = math.pi; S01 = CO.smooth01; two = FL.two
OUT = {'caucasian-male-old': 1.0, 'mouth-scale-horiz-incr': 1.9, 'head_head-scale-vert-incr': .5, 'head_head-age-incr': .8, 'universal-male-old-minmuscle-minweight': .6, 'chin-width-incr': .5, 'cheek_l-cheek-volume-decr': .8, 'cheek_r-cheek-volume-decr': .8, 'nose-scale-vert-decr': .5, **two('cheek-inner-decr', .8)}
INN = {'universal-male-old-minmuscle-minweight': .7, 'caucasian-male-old': .9, 'caucasian-female-old': .1, **two('eye-scale-incr', .9), **two('eye-height2-incr', .7), 'eyeL': .7, 'eyeR': .7, **two('eye-bag-incr', 1.0), **two('eye-bag-height-incr', 1.0), 'mouth-scale-horiz-incr': .5}
T_ = dict(long=.20, cut=2.4, neck=1.4, back=2.6)
def oshape(v, hang=0.0, sh=None):
    """a long old skull, hollow cheeks, closed round under the jaw"""
    v = v.copy(); x, y, z = v[:, 0].copy(), v[:, 1].copy(), v[:, 2].copy(); z = np.where(z < 0, z * (1 + T_['long'] * S01(-z / 5)), z * (1 + .16 * S01(z / 4))); ax = np.abs(x); sg = np.sign(x); front = S01((-y + .2) / 2.0)
    d = np.exp(-((ax - 3.1) / .9) ** 2 - ((z - 1.6) / 1.3) ** 2); x -= sg * .40 * d                                                                                      # temples
    return np.stack([x, y, z], 1)
def ishape(v, hang=0.0, sh=None):
    """the face inside: a small skull on a thin neck that goes back into the throat"""
    v = v.copy(); x, y, z = v[:, 0].copy(), v[:, 1].copy(), v[:, 2].copy(); n = S01((-3.7 - z) / 2.2) * S01((y + 3.2) / 1.6); x = x * (1 - .38 * n); y = y + 1.1 * n * S01((3.0 - y) / 3); return np.stack([x, y, z], 1)
_hairs = FL.hairs
def nohair(name, P, *a, **k): return _hairs(name, P if np.size(P) else np.zeros((1, 3, 3)) + np.array((0, 50, 0)), *a, **k)
import inspect, textwrap
_t = textwrap.dedent(inspect.getsource(FL.Head._teeth)); _a = _t.index('U[:, 2] = U[:, 2] * .62'); _b = _t.index('U = U[np.argsort(U[:, 0])]'); _t = _t[:_a] + 'L[:, 2] -= .05; ' + _t[_b:]; _ns = dict(vars(FL)); exec(_t, _ns)
class Outer(FL.Head):
    _teeth = _ns['_teeth']
    def __init__(s, levels=2, m=None, **k):
        old = FL.flesh_shape, FL.ROLLS[0]; FL.flesh_shape = oshape; FL.hairs = nohair; FL.ROLLS[0] = 0.0; FL.CUTZ[0] = T_['cut']; kw = dict(sh=(0, 0, 0), folds=1.0, brow=.55, eyek=(1.0, 1.0, .0, 1.0), lash=(2, .05, .002), jk=(1.6, .92, 1.0, .2), iris=.1, hairs_=(0, 1, 2, .01)); kw.update(k)
        try: super().__init__(levels, m, face=OUT, **kw)
        finally: FL.flesh_shape, FL.ROLLS[0] = old; FL.CUTZ[0] = 2.95; FL.hairs = _hairs
        # no eyes: both lids shut, then the skin is ironed flat and grows over the hollow
        V = s.V + s.K['shutL'] + s.K['shutR']; x, y, z = s.V.T; ex, ez = abs(float(s.eyes0[0][0])), float(s.eyes0[0][2]); r = np.hypot((np.abs(x) - ex) / 1.25, z - ez) / s.eye_r; w = (S01((2.6 - r) / .9) * S01((-y - .2) / 1.2) * S01((np.abs(x) - .42) / .55))[:, None].astype(np.float32); q = V.copy()
        for _ in range(14): q = V * (1 - w) + s.sm(q, 12) * w
        q[:, 1] += (.55 * np.exp(-(r / 1.25) ** 2) * w[:, 0]); s.V = q.astype(np.float32); s.dis = s.dis * (1 - .30 * w[:, 0]) * (1 - .90 * (ns := np.exp(-(x / .85) ** 2) * np.exp(-((z + 1.5) / 1.6) ** 2) * S01((-y - 1.3) / 1.0))).astype(np.float32); A_ = s.A.copy(); A_[:, :2] *= (1 - .85 * ns)[:, None]; FL._attr(s.o.data, A_, s.V); s.N0 = SC.normals(s.V, s.T3); [s.K.__setitem__(k_, s.K[k_] * (1 - w)) for k_ in ('smile', 'grin', 'joker', 'open', 'part')]
        g = S01((-y + .2) / 1.8); mx = s.mz; ax = np.abs(x); s.K['open'][:, 0] += np.sign(x) * .46 * np.exp(-((ax - .9) / 1.25) ** 2) * np.exp(-((z - mx + .3) / 2.3) ** 2) * g * (1 - w[:, 0])                # the mouth opens wide, not only long
        nb = (S01((z - s.mz - .35) / .7) * S01((1.9 - np.abs(x)) / .8) * S01((-y - .8) / 1.0))[:, None].astype(np.float32); s.K['open'] = (s.K['open'] * (1 - nb) + s.sm(s.K['open'].astype(np.float32), 40) * nb).astype(np.float32)
        # like a vulture: the neck goes back from under the jaw, so the jaw can hang down in front of the chest
        jaw = np.linalg.norm(s.K['open'], axis=1); jaw = S01(jaw / (.30 * jaw.max())); wn = S01((-s.V[:, 2] - 4.6) / 3.2) * (1 - jaw); wn = np.asarray(s.sm(np.repeat(wn[:, None], 3, 1).astype(np.float32), 30))[:, :1]; s.V = (s.V + wn * np.float32((0, T_['back'], -T_['neck']))).astype(np.float32); s.N0 = SC.normals(s.V, s.T3)
        # the eyes are still there, under the skin: they move when it listens
        for o in (*s.eyes, s.lash): o.hide_render = True
        s.dead = [*s.eyes, s.lash]; s.all = [o for o in s.all if o not in s.dead]; s.gaze = (0.0, 0.0); s.BL = []
        for e in s.eyes: c = np.array(e.location, float) + (0, .80, .05); R = s.eye_r * 1.75; i = np.nonzero((np.hypot(s.V[:, 0] - c[0], s.V[:, 2] - c[2]) < 2.1 * R) & (s.V[:, 1] < c[1] + .4))[0]; s.BL.append((c, R, i))
        s.set()
    def set(s, **k):
        """the skin lies on the eyeballs and the bump of the eye moves under it"""
        B = s.V
        if getattr(s, 'BL', None):
            V = s.V.copy(); gx, gz = s.gaze; g = np.array((math.sin(gx), -math.cos(gx) * math.cos(gz), math.sin(gz))); g /= np.linalg.norm(g)
            for c, R, i in s.BL:
                q = V[i] - c; r2 = q[:, 0] ** 2 + q[:, 2] ** 2; d = np.stack([q[:, 0], -np.sqrt(np.maximum(0, R * R - r2)), q[:, 2]], 1); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9; Re = R * (1 + .13 * np.exp(-(np.arccos(np.clip(d @ g, -1, 1)) / .46) ** 2)); yb = np.where(r2 < (R * .985) ** 2, c[1] - np.sqrt(np.maximum(0, Re * Re - r2)), c[1] + 3 * (np.sqrt(r2) - .985 * R)); a_, b_ = -V[i, 1], -yb; kk = .34; h = np.clip(.5 + .5 * (a_ - b_) / kk, 0, 1); V[i, 1] = -(b_ * (1 - h) + a_ * h + kk * h * (1 - h))
            s.V = V.astype(np.float32)
        try: return super().set(**k)
        finally: s.V = B
    def feel(s, x=0.0, z=0.0): s.gaze = (x, z)
def _ball(name, r, m, parent, n=56):
    """a ball of skin with veins and the bump of the cornea in front"""
    u, v = np.meshgrid(np.linspace(0, 2 * PI, n, endpoint=False), np.linspace(.02, PI - .02, n // 2), indexing='ij'); d = np.stack([np.sin(v) * np.sin(u), -np.cos(v) * 1.0, np.sin(v) * np.cos(u)], -1); c = np.exp(-(np.arccos(np.clip(-d[..., 1], -1, 1)) / .42) ** 2); P = d * (r * (1 + .060 * c))[..., None]; k = n // 2; F = np.array([(i * k + j, i * k + j + 1, ((i + 1) % n) * k + j + 1, ((i + 1) % n) * k + j) for i in range(n) for j in range(k - 1)], np.int32); P = P.reshape(-1, 3).astype(np.float32); A = np.zeros((len(P), 9), np.float32); A[:, 2] = SC.ridge(P + 30, .9, 1.4) * .9; A[:, 4] = .45 * np.clip(1 - c.ravel(), 0, 1); o = FL.quads(name, P, F, m, parent); FL._attr(o.data, A, P + 30); return o
class Teller:
    """set(T, gape, say, ...) ; sit(matrix)"""
    def __init__(s, levels=2, skin=None, skin2=None):
        s.h = Outer(levels, skin or FL.flesh_mat('teller', a='#c9b9a6', b='#a08a78', pale='#ded2c0', red='#7d4038', vein='#55506a', deep='#1c0c0a', wet=.55)); old = FL.CUTZ[0], FL.ROLLS[0], FL.flesh_shape; FL.CUTZ[0] = 1.55; FL.ROLLS[0] = 0.0; FL.flesh_shape = ishape
        try: s.i = FL.Head(levels, skin2 or FL.flesh_mat('teller_in', a='#d9cfc6', b='#b79d97', pale='#ece6de', red='#9a4a48', vein='#5a5f86', deep='#22090b', wet=.95), face=INN, sh=(0, 0, 0), folds=.8, brow=.35, eyek=(1.06, 1.16, .0, 1.10), lash=(2, .05, .002), iris=.12, hairs_=(300, .7, 2.3, .02))
        finally: FL.CUTZ[0], FL.ROLLS[0], FL.flesh_shape = old
        b = D.materials.new('throat'); b.use_nodes = True; n = b.node_tree.nodes['Principled BSDF']; n.inputs['Base Color'].default_value = (.035, .006, .006, 1); n.inputs['Roughness'].default_value = .35; n.inputs['Coat Weight'].default_value = .5; s.hole = None; s.k = .41; s.i.o.parent = s.h.o; s.all = s.h.all + s.i.all
        hm = skin2 or s.i.m; nm = LL.nail_mat() if hasattr(LL, 'nail_mat') else CO.mat('nail58', '#5a4a30', .35) if hasattr(CO, 'mat') else None; s.hands = [LL.LongHand(sg, hm, max(1, levels - 1), f'inhand{sg}', puff=-.004, nail=nm) for sg in (1, -1)]; s.hall = [o for h in s.hands for o in h.all]; s.hon = True
    def set(s, T=0.0, gape=0.0, say=0.0, peek=1.0, lids=0.0, smile=0.0, **k):
        s.h.set(T=T, open=2.1 * gape, smile=smile, **k); m = s.h.mz; c = Vector((0, -.75 - 1.0 * peek, m - .10 - 1.02 * gape)); s.i.set(T=T, open=.55 * say, part=.35 * say, shutL=lids, shutR=lids, wide=.5); [setattr(o, 'hide_render', gape < .10) for o in s.i.all]; s.i.o.matrix_basis = Matrix.Translation(c + Vector((0, 1.5 * max(0.0, 1 - gape / .55), 0))) @ Matrix.Rotation(.10 * math.sin(T * 1.3), 4, 'Z') @ Matrix.Scale(s.k, 4)
    def hold(s, on=True, up=0.0, M=None, T=0.0):
        """two small hands hold on to the lower lip, like somebody who looks out of a window"""
        if on != s.hon: [setattr(o, 'hide_render', not on) for o in s.hall]; s.hon = on
        if not on: return
        M = M or s.h.o.matrix_world; L = s.h.o.data.vertices; q = [Vector(L[int(i)].co) for i in s.h.L]; q = sorted(q, key=lambda v: v.x)
        for h, sg in zip(s.hands, (1, -1)):
            v = min(q, key=lambda v: abs(v.x - sg * 1.05)); c = v + Vector((0, -.50, -.62 - up)); f = [(66 + 2 * math.sin(T * 2 + sg), 20, 12), (68, 18, 12), (68, 18, 12), (66, 20, 14)]; h.aim(tuple(c), k=.082, down=(-.12 * sg, -1.0, .10), palm=(0, 0, -1.0), curl=f, thumb=(20, 14, 10), spread=(6, 1, -4, -9))
            for o in h.all: o.matrix_world = M @ o.matrix_world
    def show(s, on): [setattr(o, 'hide_render', not on) for o in s.all]
