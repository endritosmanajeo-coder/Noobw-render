# nighttown_street.py - 23 Dec 2026: the wet ground of nighttown.py. Real cobblestones (about 8000), a round place at (0, 8), gutters full of water, curbs, slabs, drains, leaves.
#   mats(m) makes the materials, ground(H) builds everything.  height(x, y) = top of the stones (0 near the middle, dips where the puddles are), WATER = height of the water
# The puddles are real: the street sinks a little, a sheet of water lies at one height, stones look out of it at the shore.
import math, random
import numpy as np
import bpy
from nighttown_kit import *
import nighttown_tex as X

Y0, Y1, YE = -34.0, 118.0, 150.0                     # start, end of the street, end of the road behind the gate
WATER = -.085; PLACE = (0.0, 8.0, 6.35)
# puddles: x, y, half width, half length, depth, turn
PUDDLES = [(-2.2, 1.2, 2.3, 2.9, .15, .3), (3.4, -4.2, 1.7, 3.0, .14, -.2), (-3.0, -9.0, 1.9, 2.4, .13, .5), (4.3, 5.4, 1.5, 1.8, .12, .2), (-4.5, 10.8, 1.25, 1.9, .12, -.4), (1.2, 17.2, 2.6, 2.0, .14, .2), (-3.6, 22.5, 1.8, 3.2, .15, .1), (3.6, 27.5, 1.9, 3.6, .15, -.15), (-1.2, 35, 2.5, 3.0, .14, .3), (4.2, 42, 1.6, 3.4, .14, 0), (-3.8, 47, 1.9, 4.0, .15, .1), (.8, 56, 2.8, 4.2, .15, .1), (-3.0, 68, 2.2, 5.0, .15, 0), (3.2, 76, 2.2, 5.0, .15, 0), (-1.0, 90, 3.0, 6.0, .15, .1), (2.0, 106, 3.0, 6.0, .15, 0), (-2.5, -18, 2.2, 4.0, .15, 0), (2.8, -25, 2.4, 4.0, .15, 0)]
HOLES = [(-3.2, 14.9, 1.0), (3.4, -10.6, 1.0), (4.3, 33.0, 1.0), (-4.2, 61.0, 1.0)]                                                    # manholes: x, y, radius
DRAINS = [(6.82, 2.2), (-6.82, -6.4), (-6.82, 19.6), (6.82, 24.0), (-6.82, 41.0), (6.82, 57.0)]
_N = None
def _low(x, y, seed=0):
    """slow bumps, about -1..1"""
    return .5 * np.sin(x * .83 + y * .31 + 1.7 + seed) * np.cos(y * .47 - x * .22 + seed) + .5 * np.sin(x * .39 - y * .77 + 2.1 * seed) * np.cos(x * 1.13 + .4)
def height(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); h = .022 - .045 * (np.abs(x) / 6.6) ** 2.2 + .016 * _low(x, y) + .010 * _low(x * 2.3, y * 2.3, 1.0)
    for px, py, a, b, d, t in PUDDLES:
        c, s_ = math.cos(t), math.sin(t); u, v = (x - px) * c + (y - py) * s_, -(x - px) * s_ + (y - py) * c; r = np.sqrt((u / a) ** 2 + (v / b) ** 2) * (1 + .24 * _low(x * 1.7, y * 1.7, 2.0) + .10 * _low(x * 4.1, y * 4.1, 3.0)); k = np.clip((1.08 - r) / .62, 0, 1); h = h - d * k * k * (3 - 2 * k)
    return h


# ---------------------------------------------------------------- materials
def mats(m):
    g, pl, sl, wd = (image('nt_' + n, getattr(X, n)(), True) for n in ('granite', 'plaster', 'slate', 'wood')); rp, wm = image('nt_ripple', X.ripple(), True), image('nt_wetmap', X.wetmap(), True); m['_img'] = dict(granite=g, plaster=pl, slate=sl, wood=wd, ripple=rp, wetmap=wm)
    def stone(name, sc, lo=.62, hi=1.34, r0=.17, r1=.42, bump=.55, dist=.035, pools=0.0, paint=None):
        n = Nodes(name); a = n.tex(g, n.uv(sc)); c = n.scale(n.attr('tint'), n.mr(a, .25, .8, lo, hi)); ro = n.mr(a, .3, .75, r0, r1); st = bump
        if paint is not None: p = n.tex(paint, n.uv(1 / 22.6, 1 / 152.0, .5, 34 / 152.0), None, 'CLIP'); c = n.mix(n.math('MULTIPLY', p.outputs['Alpha'], n.mr(a, .28, .5, .45, 1)), c, p.outputs['Color']); ro = n.math('ADD', ro, n.math('MULTIPLY', p.outputs['Alpha'], .10))
        if pools: w = n.mr(n.tex(wm, n.uv(1 / 15, 1 / 15, 0, 0, n.pos())), .56, .63); c = n.scale(c, n.mr(w, 0, 1, 1, .62)); ro = n.mix_f(w, ro, .035); st = n.mr(w, 0, 1, bump, .02)
        b = n.new('Bump'); n.inp(b.inputs['Strength'], st); b.inputs['Distance'].default_value = dist; n.L(a, b.inputs['Height']); m[name] = n.set(c, ro, b.outputs[0], .5); return n
    Nodes.mix_f = lambda s, f, a, b: s.mr(f, 0, 1, a, b)
    m['_stone'] = stone; stone('slab', .42, .66, 1.30, .22, .46, .45, .03, pools=1); stone('stone', .40, .60, 1.34, .30, .58, .6, .035)
    n = Nodes('mortar', .30); m['mortar'] = n.set(n.scale(n.attr('tint'), n.mr(n.tex(g, n.uv(.9)), .3, .8, .5, 1.5)), .28, None, .5)
    n = Nodes('water'); nt = n.nt; b = n.new('Bump'); b.inputs['Strength'].default_value = .055; b.inputs['Distance'].default_value = .05; fl = n.new('Value'); fl.name = 'flow'; v = n.new('CombineXYZ'); n.L(fl.outputs[0], v.inputs[1]); ad = n.new('VectorMath', operation='ADD'); n.L(n.uv(.16, .16, 0, 0, n.pos()), ad.inputs[0]); n.L(v.outputs[0], ad.inputs[1]); n.L(n.tex(rp, ad.outputs[0]), b.inputs['Height'])
    fr = n.new('Fresnel'); fr.inputs['IOR'].default_value = 1.45; n.L(b.outputs[0], fr.inputs['Normal']); gl = n.new('BsdfAnisotropic') if False else n.new('BsdfGlossy'); gl.inputs['Roughness'].default_value = .025; gl.inputs['Color'].default_value = (.95, .97, 1, 1); n.L(b.outputs[0], gl.inputs['Normal']); tr = n.new('BsdfTransparent'); tr.inputs['Color'].default_value = (.46, .54, .55, 1); mx = n.new('MixShader'); n.L(n.math('ADD', n.math('MULTIPLY', fr.outputs[0], 1.15), .03, True), mx.inputs[0]); n.L(tr.outputs[0], mx.inputs[1]); n.L(gl.outputs[0], mx.inputs[2]); n.L(mx.outputs[0], nt.nodes['Material Output'].inputs['Surface']); nt.nodes.remove(n.b); m['water'] = n.m; m['_flow'] = fl.outputs[0]
    n = Nodes('leaf', .34); m['leaf'] = n.set(n.attr('tint'), .32, None, .5)
    n = Nodes('iron', .36, .5, .0); m['iron'] = n.set(n.scale(n.attr('tint'), n.mr(n.tex(g, n.uv(.8)), .3, .8, .7, 1.3)), .30, None, .7)


# ---------------------------------------------------------------- one cobblestone, as a small pillow
def _pillow(k, edge=.055, deep=.19, rnd=.13):
    u = np.array(k); P = np.zeros((len(u), len(u), 3)); a, b = np.meshgrid(u, u, indexing='ij'); q = np.maximum(np.abs(a), np.abs(b)); r = 1 - rnd * (np.abs(a * b)) ** 3; P[..., 0], P[..., 1] = a * r * .5, b * r * .5; P[..., 2] = -edge * np.clip((q - .45) / .55, 0, 1) ** 2.4; top = net(P, np.stack([P[..., 0] * .55, P[..., 1] * .5], -1)); n = len(u) - 1
    rim = np.concatenate([P[:-1, 0], P[-1, :-1], P[:0:-1, -1], P[0, :0:-1]]); lo = rim * [.97, .97, 1] - [0, 0, deep]; m = len(rim); d = rim * [1, 1, 0]; d /= np.linalg.norm(d, axis=1)[:, None]; V = np.concatenate([rim, lo]); i = np.arange(m); j = (i + 1) % m; side = S(V, np.concatenate([d * .75 + [0, 0, .66], d]), V[:, :2] + V[:, 2:] * .7, [np.stack([i, i + m, j + m, j], 1)]); return join([top, side])


TONES = np.array([lin(c) for c in ('#5b636d', '#737679', '#7c7468', '#6d5c57', '#8d8d88', '#4d545e', '#676c70')])
def cobbles(H, m):
    r = np.random.default_rng(5); K = Kit('cobbles'); near, far = _pillow((-1, -.70, 0, .70, 1)), _pillow((-1, -.62, .62, 1)); px, py, pr = PLACE; xs, ys, rz, sx, sy, tone = [], [], [], [], [], []
    nb, bw, dy = 4, 3.26, .50; ns = 6                                              # four rows of arches
    for b in range(nb):
        for j in range(int((YE - Y0) / dy)):
            u = (np.arange(ns) + .5) / ns + r.normal(0, .012, ns); t = 2 * u - 1; x = (b - (nb - 1) / 2) * bw + t * bw / 2; y = Y0 + j * dy + 1.05 * (1 - t ** 2) + r.normal(0, .02, ns); xs.append(x); ys.append(y); rz.append(np.arctan2(-2.1 * t, bw / 2) + r.normal(0, .035, ns)); sx.append(np.full(ns, bw / ns) * np.sqrt(1 + (2.1 * t / (bw / 2)) ** 2) ** .5); sy.append(np.full(ns, dy) * np.sqrt(1 / (1 + (2.1 * t / (bw / 2)) ** 2)) ** .5); tone.append(r.integers(0, 7, ns))
    xs, ys, rz, sx, sy, tone = (np.concatenate(q) for q in (xs, ys, rz, sx, sy, tone)); keep = (np.hypot(xs - px, ys - py) > pr + .30) & (np.abs(xs) < 6.42)
    for hx_, hy, hr in HOLES: keep &= np.hypot(xs - hx_, ys - hy) > hr + .38
    A = [q[keep] for q in (xs, ys, rz, sx, sy, tone)]; light_ = np.ones(len(A[0]))
    R, X_ = [], []                                                                 # the round place: rings with a star of pale stones
    for j in range(1, 13):
        rr = .26 + j * .50; n = max(6, int(round(2 * PI * rr / .56))); a = (np.arange(n) + .5 * (j % 2)) / n * 2 * PI + r.normal(0, .010, n); s8 = np.abs(((a - PI / 2) / (2 * PI) * 8) % 1 - .5) * 2; pale = (s8 > 1 - .30 * (1 - rr / 6.9)) | (j == 12); R.append((px + rr * np.cos(a), py + rr * np.sin(a), a + PI / 2, np.full(n, 2 * PI * rr / n), np.full(n, .50), np.where(pale, 4, np.where(j % 4 == 0, 5, r.integers(0, 3, n))))); X_.append(np.where(pale, 1.45, .92))
    for hx_, hy, hr in HOLES: n = 13; a = np.arange(n) / n * 2 * PI; rr = hr + .24; R.append((hx_ + rr * np.cos(a), hy + rr * np.sin(a), a + PI / 2, np.full(n, 2 * PI * rr / n), np.full(n, .42), np.full(n, 5))); X_.append(np.ones(n))
    xs, ys, rz, sx, sy, tone = (np.concatenate([A[i]] + [q[i] for q in R]) for i in range(6)); light_ = np.concatenate([light_] + X_); n = len(xs)
    e = .05; h = height(xs, ys); gx, gy = (height(xs + e, ys) - height(xs - e, ys)) / (2 * e), (height(xs, ys + e) - height(xs, ys - e)) / (2 * e); c, s_ = np.cos(rz), np.sin(rz); tx = np.arctan(gy * c - gx * s_) + r.normal(0, .035, n); ty = -np.arctan(gx * c + gy * s_) + r.normal(0, .035, n)
    M = Ms(np.stack([xs, ys, h + r.normal(0, .010, n)], 1), rz, tx, ty, np.stack([(sx - .055) * r.uniform(.95, 1.03, n), (sy - .055) * r.uniform(.95, 1.03, n), np.ones(n)], 1)); C = TONES[tone.astype(int)] * (light_ * r.uniform(.78, 1.22, n))[:, None] * .82
    def put_(sel, shape):
        q = shape; V = np.einsum('nij,kj->nki', M[sel][:, :3, :3], q.V) + M[sel][:, None, :3, 3]; K.many(shape, m['cobble'], M[sel], C[sel]); K.U[-1] = V[..., :2].reshape(-1, 2).astype(np.float32)          # uv = place on the street, so the paint fits
    nr = (ys > -16) & (ys < 46); put_(nr, near); put_(~nr, far); H['stones'] = n
    gx_ = np.linspace(-7.2, 7.2, 37); gy_ = np.arange(Y0, YE + .1, .4); G = np.stack([*np.meshgrid(gx_, gy_, indexing='ij'), 0 * gx_[:, None] * gy_[None]], -1); G[..., 2] = height(G[..., 0], G[..., 1]) - .085; K.add(net(G, G[..., :2]), m['mortar'], tint=lin('#4a443b')); K.make()


def edges(H, m):
    """gutters, curbs, slabs"""
    r = np.random.default_rng(6); K = Kit('pavement'); pal = np.array([lin(c) for c in ('#8b8a83', '#7c7f80', '#96917f', '#80786c', '#8f9494')])
    for q in (-1, 1):
        L = 1.35; ny = int((Y1 - Y0) / L); y = Y0 + (np.arange(ny) + .5) * L; dr = np.array([min([abs(yy - d[1]) for d in DRAINS if d[0] * q > 0] + [9]) > .9 for yy in y]); y = y[dr]; n = len(y); K.many(bx(.66, L - .05, .22, .05), m['stone'], Ms(np.stack([np.full(n, q * 6.80), y, -.225 + r.normal(0, .008, n)], 1), r.normal(0, .006, n), 0, q * -.05), pal[r.integers(0, 5, n)] * r.uniform(.45, .68, (n, 1)))
        L = 2.15; ny = int((Y1 - Y0) / L); y = Y0 + (np.arange(ny) + .5) * L; K.many(bx(.46, L - .035, .62, .075), m['slab'], Ms(np.stack([q * 7.38 + r.normal(0, .012, ny), y, .11 + r.normal(0, .010, ny)], 1), r.normal(0, .004, ny), r.normal(0, .004, ny), 0), pal[r.integers(0, 5, ny)] * r.uniform(.72, 1.05, (ny, 1)))
        x = 7.64
        for w in (1.18, 1.30, 1.24):
            y = Y0
            Q = {}
            while y < Y1 + .2: l = float(r.choice((1.05, 1.35, 1.65, 1.95, 2.3))); Q.setdefault(l, []).append(y + l / 2); y += l
            for l, ys in Q.items(): n = len(ys); K.many(bx(round(w - .035, 3), round(l - .035, 3), .30, .035), m['slab'], Ms(np.stack([np.full(n, q * (x + w / 2)), ys, .25 + r.normal(0, .009, n)], 1), r.normal(0, .004, n), r.normal(0, .006, n), r.normal(0, .006, n)), pal[r.integers(0, 5, n)] * r.uniform(.66, 1.05, (n, 1)), r.uniform(0, 9, (n, 2)))
            x += w
        K.add(quad([(q * 7.1, Y0, .30), (q * 11.6, Y0, .30), (q * 11.6, Y1, .30), (q * 7.1, Y1, .30)], [(0, 0), (4, 0), (4, 90), (0, 90)], (0, 0, 1)), m['mortar'], tint=lin('#3c382f'))
    K.make()
    w = put('nt_water', None); K = Kit('water'); K.add(quad([(-7.14, Y0, WATER), (7.14, Y0, WATER), (7.14, YE, WATER), (-7.14, YE, WATER)], [(0, 0), (1, 0), (1, 1), (0, 1)], (0, 0, 1)), m['water']); D.objects.remove(w); o = K.make(); o.visible_shadow = False; H['water'] = o


def irons(H, m):
    """manhole lids and drains"""
    K = Kit('irons'); r = random.Random(4); blk = lin('#4a4c50')
    for x, y, R in HOLES:
        h = float(height(x, y)) + .012; A = at(K, T(x, y, h, rz=r.uniform(0, 3)), blk); A(cyl(R, R, .02, 34), m['iron'], 0, 0, -.022); A(torus(R - .05, .035, 34, 6), m['iron'], 0, 0, 0)
        for i in range(-4, 5): L = 2 * math.sqrt(max(.01, (R - .14) ** 2 - (i * .19) ** 2)); A(bx(round(L, 2), .10, .05, .02), m['iron'], 0, i * .19, .0)
    for x, y in DRAINS:
        A = at(K, T(x, y, -.115), blk); A(bx(.70, 1.7, .03, .01), m['mortar'], 0, 0, -.16, tint=(.01, .01, .012)); [A(bx(.66, .09, .10, .02), m['iron'], 0, -.72 + i * .18, 0) for i in range(9)]; [A(bx(.07, 1.7, .11, .02), m['iron'], q * .32, 0, 0) for q in (-1, 1)]
    K.make()


def _leaf(k):
    r = random.Random(k); n = 6; P = []
    for i in range(n + 1):
        t = i / n; w = .5 * math.sin(PI * t ** .8) ** .8 * (.62 + .1 * r.random()) + .012; z = .10 * math.sin(t * 3 + k) ; P.append([(-w, t - .5, z + .10 * w * (1 + .5 * k % 2)), (0, t - .5, z), (w, t - .5, z + .13 * w)])
    q = net(np.array(P).transpose(1, 0, 2)); q.N[q.N[:, 2] < 0] *= -1; return q
def leaves(H, m, n=560, near=()):
    """wet leaves: most of them in the gutters, some float in the puddles"""
    r = np.random.default_rng(8); K = Kit('leaves'); P = []; pal = np.array([lin(c) for c in ('#8a5a26', '#a4702c', '#6e4420', '#93481f', '#5a4a22', '#b58a3a')])
    while len(P) < n:
        k = r.random(); y = r.uniform(-20, 70) if r.random() < .8 else r.uniform(-28, 116)
        if k < .42: x = r.choice([-1, 1]) * r.uniform(6.45, 7.1); z = WATER + .012
        elif k < .70: x = r.choice([-1, 1]) * r.uniform(7.3, 11.1); z = .425
        elif k < .86: p = PUDDLES[r.integers(len(PUDDLES))]; a = r.uniform(0, 6.3); q = r.uniform(.5, 1.25); x, y = p[0] + p[2] * q * math.cos(a), p[1] + p[3] * q * math.sin(a); z = max(WATER + .01, float(height(x, y)) + .02)
        elif near and k < .97: c = near[r.integers(len(near))]; a = r.uniform(0, 6.3); q = 4.5 * r.random() ** .5; x, y = c[0] + q * math.cos(a), c[1] + q * math.sin(a); z = .425 if abs(x) > 7.3 else float(height(x, y)) + .02
        else: x = r.uniform(-6.3, 6.3); z = float(height(x, y)) + .02
        if abs(x) < 11.2: P.append((x, y, z))
    P = np.array(P)
    for k in range(4): s = np.arange(n) % 4 == k; c = int(s.sum()); K.many(_leaf(k), m['leaf'], Ms(P[s], r.uniform(0, 6.3, c), r.normal(0, .10, c), r.normal(0, .10, c), r.uniform(.26, .46, c)), pal[r.integers(0, 6, c)] * r.uniform(.5, 1.0, (c, 1)))
    K.make()


def ground(H, marks=()):
    m = H['m']; im = image('nt_paint', X.street_paint(list(marks), -11.3, 11.3, Y0, Y1)); m['_stone']('cobble', .46, .60, 1.36, .13, .36, .60, .035, paint=im); cobbles(H, m); edges(H, m); irons(H, m)
