# nighttown_house.py - 23 Dec 2026: old crooked houses for nighttown.py. Every house is built out of parts: floors that stick out over the street, real window holes with frames, sills and shutters,
# timber beams, bay windows, balconies, dormers, chimneys, gutters, and roofs out of single tiles (about 900 per house).
#   mats(m);  h = House(H, k, spec).build()     spec = dict(side=-1 (left) / 1, y=(from, to), kind='E' (gutter to the street) or 'G' (gable to the street), ...), see PLAN in nighttown.py
# Local axes of a house: x along the front, y into the house (the front looks to -y), z up. h.out(x, y, z) = that point in the world, with the crooked shape already in it.
import math, random
import numpy as np
import bpy
from nighttown_kit import *
import nighttown_tex as X

X0, DEEP = 11.3, 13.0
ROOFS = dict(rust=('#87452f', '#74392a', '#9a5439', '#63352b', '#7d4a38'), slate=('#46525e', '#3b4650', '#566470', '#4d5660', '#3f4c5a'), brown=('#6b5140', '#5a4437', '#7a604b', '#4e4038', '#66524a'), moss=('#5d5a44', '#4f5440', '#6d5c48', '#474e3e', '#6a5140'))
L3 = lambda h: np.array(lin(h), np.float32)


def mats(m):
    I = m['_img']; ash, bri, win = image('nt_ashlar', X.ashlar()), image('nt_brick', X.brickwall()), image('nt_windows', X.windows()); I['win'] = win; I['ash'] = ash
    def block(name, im, sc, r0, r1, st, dist):
        n = Nodes(name); q = n.tex(im, n.uv(sc), None); z = n.new('SeparateXYZ'); n.L(n.pos(), z.inputs[0]); c = n.tint(q.outputs['Color']); c = n.scale(c, n.mr(z.outputs[2], .3, 4.5, .55, 1.0)); m[name] = n.set(c, n.mr(q.outputs['Alpha'], .2, .8, r0, r1), n.bump(q.outputs['Alpha'], st, dist), .5)
    block('ashlar', ash, 1 / 9.0, .24, .50, .75, .07); block('brick', bri, 1 / 7.2, .30, .55, .6, .04)
    n = Nodes('beam'); t = n.tex(I['wood'], n.uv(.11, .8)); m['beam'] = n.set(n.scale(n.attr('tint'), n.mr(t, .25, .8, .55, 1.5)), n.mr(t, .3, .8, .30, .55), n.bump(t, .5, .03), .5)
    n = Nodes('paint'); t = n.tex(I['wood'], n.uv(.15, .9)); m['paint'] = n.set(n.scale(n.attr('tint'), n.mr(t, .2, .75, .66, 1.2)), .34, None, .5)
    n = Nodes('roof'); t = n.tex(I['slate'], n.uv(.55)); m['roof'] = n.set(n.scale(n.attr('tint'), n.mr(t, .25, .8, .60, 1.45)), n.mr(t, .3, .8, .20, .40), n.bump(t, .55, .03), .6)
    n = Nodes('zinc', .30, .5, .75); m['zinc'] = n.set(n.scale(n.attr('tint'), n.mr(n.tex(I['granite'], n.uv(.7)), .3, .8, .7, 1.3)), .32)
    n = Nodes('dark', 1.0, 0.0); m['dark'] = n.set((.004, .005, .007))
    def glow(name, im, k, base='#0c1218', ext='REPEAT'):
        """picture that shines: how much is the object's property 'lit' (0..1) times the tint of the window"""
        n = Nodes(name); c = n.tint(n.tex(im, n.uv(1.0), ext=ext)); m[name] = n.set(base, .07, None, .9, None, c, n.math('MULTIPLY', n.attr('lit', 'Fac', 'OBJECT'), k)); return n
    glow('glass', win, 1.55); [glow('shop_' + q, image('nt_shop_' + q, X.shopwin(q, i)), 1.5) for i, q in enumerate(('clock', 'bread', 'lamp'))]
    for q, a in (('icons', X.icons()), ('posters', X.posters())): n = Nodes(q); m[q] = n.set(n.tint(n.tex(image('nt_' + q, a), n.uv(1.0))), .45, None, .4)


def plaster(m, name, a, W, H, off=0.0):
    I = m['_img']; n = Nodes(name); q = n.tex(image('nt_' + name, a), n.uv(1 / W, 1 / H, .5 + off, 0), None); d = n.tex(I['plaster'], n.uv(1 / 5.5)); c = n.scale(n.tint(q.outputs['Color']), n.mr(d, .3, .8, .70, 1.24)); m[name] = n.set(c, n.mr(q.outputs['Alpha'], .2, .9, .58, .18), n.bump(d, .55, .05), .45); return m[name]


# ---------------------------------------------------------------- roof tiles
def _tile():
    w, L = .29, .98; b = [(-w, .17), (-.24, .07), (-.15, .015), (0, 0), (.15, .015), (.24, .07), (w, .17)]; P = b + [(w, L), (-w, L)]; n = len(b); V = [(x, y, 0) for x, y in P]; N = [(x * .55, -.12 if y < .5 else .02, 1) for x, y in P]; U = [(x, y) for x, y in P]
    V2 = [(x, y, 0) for x, y in b] + [(x * .97, y + .012, -.075) for x, y in b]; d = np.array([(x * 1.2, -.6, .35) for x, y in b]); N2 = np.concatenate([d, d * [1, 1, .1]]); i = np.arange(n - 1); nm = lambda q: np.array(q, float) / np.linalg.norm(np.array(q, float), axis=1)[:, None]
    return join([S(V, nm(N), U, [np.arange(n + 2)[None]]), S(V2, nm(N2), [(v[0], v[1] + v[2]) for v in V2], [np.stack([i, i + n, i + n + 1, i + 1], 1)])])
TILE = _tile(); RW, RH = .60, .58                                    # one tile and the step between tiles


def tile_field(L, Sl, r, pal, skip=None, moss=.5, sag=None):
    """matrices (in the plane of the roof: u along the gutter, v up, n out) and colours of all tiles of a roof side L x Sl"""
    nr, nc = int(Sl / RH) + 1, int(L / RW) + 1; j, i = [a.ravel() for a in np.meshgrid(np.arange(nr), np.arange(nc + 1), indexing='ij')]; u = i * RW + .5 * RW * (j % 2); v = j * RH - .06; k = (u > .12) & (u < L - .06) & (v < Sl - .25)
    if skip is not None: k &= ~skip(u, v)
    k &= r.random(len(u)) > .006; u, v, j = u[k], v[k], j[k]; n = len(u); slip = r.random(n) < .022; P = np.stack([u + r.normal(0, .012, n), v - slip * r.uniform(.05, .28, n), .10 + r.normal(0, .010, n) + slip * .02], 1); M = Ms(P, r.normal(0, .020, n) + slip * r.normal(0, .16, n), -.068 + r.normal(0, .012, n), r.normal(0, .018, n)); c = np.stack([L3(q) for q in pal]); C = c[r.integers(0, len(c), n)] * r.uniform(.66, 1.30, (n, 1)); f = r.uniform(0, 6, 4)
    g = np.sin(u * .9 + f[0]) * np.cos(v * .7 + f[1]) + .6 * np.sin(u * 2.3 + f[2]) * np.sin(v * 1.9 + f[3]) + r.normal(0, .35, n) - v / Sl * .7; g = np.clip((g - .55) / .6, 0, 1)[:, None] * moss; C = C * (1 - g) + L3('#5c6a35') * g; return M, C.astype(np.float32)


class House:
    def __init__(s, H, k, sp):
        s.H, s.k, s.sp, s.m = H, k, sp, H['m']; s.side = sp['side']; y0, y1 = sp['y']; s.W = W = y1 - y0 - .10; s.yc = (y0 + y1) / 2; s.D = sp.get('D', DEEP); s.r = np.random.default_rng(300 + k); s.py = random.Random(300 + k); s.M0 = T(s.side * X0, s.yc, 0, rz=PI / 2 if s.side < 0 else -PI / 2)
        s.fl = sp.get('fl', [6.6, 5.5, 5.2]); s.J = np.cumsum([0] + list(sp.get('jet', [.45] * (len(s.fl) - 1)))[:len(s.fl) - 1]); s.z = [0.0] + list(np.cumsum(s.fl)); s.HH = s.z[-1]; s.kind = sp.get('kind', 'E'); s.walls = sp.get('walls', ['plaster'] * len(s.fl)); s.pitch = rad(sp.get('pitch', 55)); s.over = .95
        s.jt = float(s.J[-1]); s.half = (s.D + s.jt) / 2 if s.kind == 'E' else W / 2; s.rise = s.half * math.tan(s.pitch); s.top = s.HH + s.rise; q = s.r.uniform; s.lx, s.ly = sp.get('lean', (q(-.45, .45), q(-.10, .30))); s.sag = q(.18, .50); s.f = q(0, 6.3, 6)
        s.near = -13 < s.yc < 40; s.fr = L3(sp.get('frame', '#d9cfb8')); s.beamc = L3(sp.get('beam', '#4a3425')); s.pal = ROOFS[sp.get('roof', 'slate')]; s.lamps, s.chim, s.extra = [], [], {}
        s.K, s.G, s.A, s.g = Kit(f'house{k}', s.warp), Kit(f'house{k}_glass', s.warp), None, None; s.A, s.g = at(s.K), at(s.G); s.Q = Kit(f'house{k}_lantern', s.warp); s.wins = []; s.cells = s.py.sample(range(24), 24)
    # ---- crooked
    def warp(s, V):
        x, y, z = V[:, 0], V[:, 1], V[:, 2]; t = np.clip(z / s.top, 0, 1.4); f = s.f; k = np.clip(z / 5, 0, 1); u, L = (x / s.W, 1) if s.kind == 'E' else ((y - s.D / 2) / (s.D + 1), 1); w = np.clip((z - s.HH + .6) / max(1, s.rise), 0, 1); o = V.copy()
        o[:, 0] = x + s.lx * t ** 1.6 + k * (.050 * np.sin(z * .55 + f[0]) + .035 * np.sin(z * 1.3 + x * .5 + f[1])); o[:, 1] = y - s.ly * t ** 1.6 + k * (.045 * np.sin(x * .7 + z * .4 + f[2]) + .03 * np.sin(z * .9 + f[3])); o[:, 2] = z + k * (.055 * np.sin(x * .62 + f[4]) + .02 * np.sin(x * 1.9 + f[5])) - s.sag * w * np.cos(np.clip(u, -.5, .5) * PI); return o
    def out(s, x, y, z): return s.M0 @ Vector(s.warp(np.array([[x, y, z]], np.float32))[0].tolist())
    # ---- flat parts with holes
    def wall(s, A, x0, x1, z0, z1, holes, mat, dep=.38, tint=(1, 1, 1), step=3.4, top=None, split=()):
        """holes = [(x0, x1, z0, z1, round)]; top = function x -> height of the upper edge (gable)"""
        def cuts(a, b, c):
            q = sorted({round(v, 4) for v in [a, b] + [v for v in c if a < v < b]}); o = [q[0]]
            for v in q[1:]: n = max(1, int(math.ceil((v - o[-1]) / step))); b0 = o[-1]; o += [b0 + (v - b0) * (i + 1) / n for i in range(n)]
            return o
        xs = cuts(x0, x1, [v for h in holes for v in h[:2]] + list(split)); P, U = [], []
        for a, b in zip(xs[:-1], xs[1:]):
            c = (a + b) / 2; hs = sorted([h[2:4] for h in holes if h[0] < c < h[1]]); zs = [z0]; ta, tb = (z1, z1) if top is None else (top(a + 1e-4), top(b - 1e-4)); lo = z0
            for h0, h1 in hs + [(None, None)]:
                e = min(ta, tb) if h0 is None else h0; q = cuts(lo, max(lo + 1e-3, e), []) if e > lo else [lo]
                for u, v in zip(q[:-1], q[1:]):
                    v0, v1 = (ta, tb) if h0 is None and v == q[-1] else (v, v); P.append([(a, 0, u), (b, 0, u), (b, 0, v1), (a, 0, v0)]); U.append([(a, u), (b, u), (b, v1), (a, v0)])
                if h0 is None and e <= lo: P.append([(a, 0, lo), (b, 0, lo), (b, 0, tb), (a, 0, ta)]); U.append([(a, lo), (b, lo), (b, tb), (a, ta)])
                lo = h1
        A(quads(P, U, (0, -1, 0)), mat, tint=tint); t2 = np.asarray(tint, np.float32) * .85
        for h in holes:
            a, b, c, e, rd = (*h, 0)[:5]; w = b - a; sp_ = e - min(rd * w / 2, e - c) if rd else e; d = dep; A(quads([[(a, 0, c), (a, d, c), (a, d, sp_), (a, 0, sp_)]], [[(a, c), (a + d, c), (a + d, sp_), (a, sp_)]], (1, 0, 0)), mat, tint=t2); A(quads([[(b, 0, c), (b, d, c), (b, d, sp_), (b, 0, sp_)]], [[(b, c), (b - d, c), (b - d, sp_), (b, sp_)]], (-1, 0, 0)), mat, tint=t2); A(quads([[(a, 0, c), (b, 0, c), (b, d, c), (a, d, c)]], [[(a, c), (b, c), (b, c + d), (a, c + d)]], (0, 0, 1)), mat, tint=t2)
            if not rd: A(quads([[(a, 0, e), (b, 0, e), (b, d, e), (a, d, e)]], [[(a, e), (b, e), (b, e - d), (a, e - d)]], (0, 0, -1)), mat, tint=t2)
            else:
                n = 7; an = np.linspace(PI, 0, 2 * n - 1); cx = (a + b) / 2; rz = e - sp_; ax, az = cx + w / 2 * np.cos(an), sp_ + rz * np.sin(an)
                for lo_, co in ((range(0, n - 1), (a, e)), (range(n - 1, 2 * n - 2), (b, e))): A(quads([[(co[0], 0, co[1]), (ax[i], 0, az[i]), (ax[i + 1], 0, az[i + 1]), (co[0], 0, co[1])] for i in lo_], [[(co[0], co[1]), (ax[i], az[i]), (ax[i + 1], az[i + 1]), (co[0], co[1])] for i in lo_], (0, -1, 0)), mat, tint=tint)
                Q = np.stack([np.stack([ax, 0 * ax, az], 1), np.stack([ax, 0 * ax + d, az], 1)], 1); NN = np.stack([-np.cos(an), 0 * an, -np.sin(an)], 1); q = net(Q, np.stack([np.stack([ax, az], 1), np.stack([ax, az + d], 1)], 1), np.repeat(NN[:, None], 2, 1)); A(_face(q), mat, tint=t2)
    # ---- windows
    def lit(s, k=None):
        """brightness and colour of the light in one window"""
        r = s.py; p = s.sp.get('lit', .62) if k is None else k
        if r.random() > p: return np.array((.030, .034, .042)) * r.uniform(.4, 1.4)
        return np.array(r.choice([(1.0, .86, .66), (1.0, .80, .56), (1.0, .92, .78), (1.0, .72, .46), (.96, .84, .70)])) * r.choice([1.0, .92, .8, .62, .40])
    def glass(s, g, x0, x1, z0, z1, y, tint=None, cell=None, mat='glass'):
        c = s.cells[len(s.wins) % 24] if cell is None else cell; a, b, c1, d = X.cell(c) if mat == 'glass' else (0, 0, 1, 1); t = s.lit() if tint is None else tint; s.wins.append(((x0 + x1) / 2, (z0 + z1) / 2, float(np.mean(t)))); g(quads([[(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]], [[(a, b), (c1, b), (c1, d), (a, d)]], (0, -1, 0)), s.m[mat], tint=t)
    def window(s, A, g, x, z, w, h, trim='board', shut=None, box=False, rd=0.0, dep=.38, tint=None, cell=None, bars=2, sill=True, frame=None, glass=True):
        """window in the hole (x, z = middle of the lower edge)"""
        m = s.m; f = s.fr if frame is None else frame; y = dep * .55; F = lambda *a, **k: A(*a, tint=f * s.py.uniform(.88, 1.06), **k); b = lambda *a: bx(*[round(q, 2) for q in a[:3]], .03, False); r1 = min(rd * w / 2, h)
        if glass: s.glass(g, x - w / 2, x + w / 2, z, z + h, y + .06, tint, cell)
        for q in (-1, 1): F(b(.17, .16, h - r1), m['paint'], x + q * (w / 2 - .07), y, z + (h - r1) / 2)
        F(b(w, .16, .19), m['paint'], x, y, z + .09); F(b(.14, .15, h - .1), m['paint'], x, y - .01, z + h / 2)
        if not rd: F(b(w, .16, .17), m['paint'], x, y, z + h - .08)
        else: A.tube([(x + (w / 2 - .07) * math.cos(a), y, z + h - r1 + (r1 - .07) * math.sin(a)) for a in np.linspace(0, PI, 11)], .085, m['paint'], 5, tint=f, cap=False)
        for i in range(bars): F(b(w - .1, .10, .085), m['paint'], x, y, z + h * ((i + 1) / (bars + 1) if bars != 1 else .66))
        st = L3('#8f8b80') * s.py.uniform(.8, 1.1)
        if sill: A(b(w + .62, .50, .17), m['stone'], x, -.10, z - .085, tint=st); A(b(w + .34, .22, .13), m['stone'], x, -.09, z - .23, tint=st * .85)
        if trim == 'board':
            for q in (-1, 1): F(b(.25, .11, h + .06 - r1), m['paint'], x + q * (w / 2 + .10), -.05, z + (h - r1) / 2)
            if rd: A.tube([(x + (w / 2 + .10) * math.cos(a), -.05, z + h - r1 + (r1 + .10) * math.sin(a)) for a in np.linspace(0, PI, 11)], .11, m['paint'], 5, tint=f, cap=False)
            else: F(b(w + .56, .12, .27), m['paint'], x, -.055, z + h + .12); F(b(w + .84, .30, .12), m['paint'], x, -.12, z + h + .31)
        elif trim == 'stone':
            if rd: s.ring(A, x, z + h - r1, w / 2, r1, .42, 9, .14, st)
            else: [A(b(.86, .17, .50), m['stone'], x + q * (w / 2 + .02 - .22), -.07, z + h + .24, rx=0, ry=-q * .04, tint=st * s.py.uniform(.85, 1.1)) for q in (-1, 1)]; A(b(.42, .24, .62), m['stone'], x, -.10, z + h + .30, tint=st)
            for q in (-1, 1): [A(b(.44 if i % 2 else .30, .13, h / 6 - .04), m['stone'], x + q * (w / 2 + (.20 if i % 2 else .13)), -.05, z + (i + .5) * h / 6, tint=st * s.py.uniform(.8, 1.1)) for i in range(int(round((h - r1) / (h / 6))))]
        if shut:
            c = L3(shut)
            for q in (-1, 1): s.leaf(A.to(x + q * (w / 2 + .26), -.09, z + .02, rz=q * s.py.choice([.02, .05, .30]) , ry=s.py.gauss(0, .008) + (s.py.choice((-1, 1)) * .05 if s.py.random() < .10 else 0)), q * w / 4, w / 2 - .02, h - .02, c * s.py.uniform(.85, 1.1))
        if box:
            wd = L3('#5b4330'); A(b(w + .3, .62, .50), m['beam'], x, -.62, z - .16, tint=wd); [A.bar((x + q * w * .38, -.1, z - .75), (x + q * w * .38, -.6, z - .42), .035, m['iron'], tint=(.03, .03, .035)) for q in (-1, 1)]
            for i in range(9): a = s.py.uniform(-.5, .5); s.twig(A, x + (i - 4) / 9 * (w + .1), -.62 + s.py.uniform(-.12, .12), z + .06, a)
    def twig(s, A, x, y, z, a):
        c = L3(s.py.choice(['#5a5a33', '#6b5a30', '#46552f', '#7a5b35'])); h = s.py.uniform(.35, .8); A(cyl(.03, .012, 1.0, 4), s.m['leaf'], x, y, z, ry=a, rx=s.py.uniform(-.3, .3), s=(1, 1, h), tint=c * .6)
        for i in range(3): A(bx(.20, .13, .02, .005), s.m['leaf'], x + math.sin(a) * h * (.5 + .2 * i), y, z + h * (.45 + .22 * i), rz=s.py.uniform(0, 6), ry=s.py.uniform(-.7, .7), rx=.4, tint=c * s.py.uniform(.8, 1.3))
    def leaf(s, A, xo, w, h, c, K=None):
        """one shutter with slats; the hinge is at x = 0, xo = middle of the leaf"""
        m = s.m['paint']; b = lambda *a: bx(*[round(q, 2) for q in a], .02, True); [A(b(.13, .10, h), m, xo + q * (w / 2 - .065), 0, h / 2, tint=c) for q in (-1, 1)]; [A(b(w - .2, .09, .15), m, xo, 0, z_, tint=c * .95) for z_ in (.075, h * .5, h - .075)]; n = max(6, int(h / .24)); zz = np.arange(n) * (h - .1) / n + .06; dz = (h - .1) / n; a, d = xo - w / 2 + .1, xo + w / 2 - .1
        A(quads([[(a, -.045, z0), (d, -.045, z0), (d, .03, z0 + dz * 1.02), (a, .03, z0 + dz * 1.02)] for z0 in zz], [[(a, z0), (d, z0), (d, z0 + dz), (a, z0 + dz)] for z0 in zz], (0, -.96, .28)), m, tint=c * .86); A(quads([[(a, .035, .05), (d, .035, .05), (d, .035, h - .05), (a, .035, h - .05)]], [[(0, 0), (w, 0), (w, h), (0, h)]], (0, 1, 0)), m, tint=c * .7)
    def ring(s, A, x, z, rx, rz, t, n, dep, c, y=0.0):
        """wedge stones round an arch: inner half width rx, height rz, thickness t"""
        e = np.linspace(PI, 0, n + 1)
        for i in range(n):
            a0, a1 = e[i] - .012, e[i + 1] + .012; key = i == n // 2; tt = t * (1.28 if key else 1.0); P = [(rx * math.cos(a0), rz * math.sin(a0)), (rx * math.cos(a1), rz * math.sin(a1)), ((rx + tt) * math.cos(a1), (rz + tt) * math.sin(a1)), ((rx + tt) * math.cos(a0), (rz + tt) * math.sin(a0))]; A(sh(prism([(round(p, 3), round(q, 3)) for p, q in P[::-1]], round(dep + .22 + (.08 if key else 0), 3), .035, 1)), s.m['stone'], x, y + .22, z, tint=c * s.py.uniform(.78, 1.12))
    # ---- door, lantern, shop, open hall
    def door(s, A, g, x, w=2.7, h=5.1, z0=.86, col='#5b3a26', lamp=True):
        m = s.m; c = L3(col); y = .46; n = 5; r1 = w / 2; b = lambda *a: bx(*[round(q, 2) for q in a], .025, False); st = L3('#8a867b')
        for i in range(n): xx = (i + .5) / n * w - w / 2; top = h - r1 + math.sqrt(max(0, r1 ** 2 - (abs(xx) - .0) ** 2)); A(b(w / n - .02, .12, top - .02), m['beam'], x + xx, y, z0 + top / 2, tint=c * s.py.uniform(.8, 1.15))
        for zz in (.9, 3.0): A(b(w - .3, .04, .13), m['iron'], x, y - .075, z0 + zz, tint=(.035, .035, .04)); [A(ball(6), m['iron'], x + q * w * .22, y - .10, z0 + zz, s=.05, tint=(.06, .06, .06)) for q in (-2, -1, 0, 1, 2) if abs(q) < 3 and abs(q * .22) < .45]
        A(torus(.14, .03, 14, 5), m['iron'], x + w * .30, y - .12, z0 + 2.2, rx=PI / 2, tint=(.16, .12, .05)); s.glass(g, x - .42, x + .42, z0 + 3.5, z0 + 4.25, y - .068, s.lit(.8) * .8, 8); [A(b(.05, .05, .80), m['iron'], x + q * .21, y - .10, z0 + 3.88, tint=(.03, .03, .03)) for q in (-1, 0, 1)]
        s.ring(A, x, z0 + h - r1, w / 2, r1, .52, 11, .16, st); [A(b(.62 if i % 2 else .46, .20, (h - r1) / 5 - .03), m['stone'], x + q * (w / 2 + (.31 if i % 2 else .23)), -.09, z0 + (i + .5) * (h - r1) / 5, tint=st * s.py.uniform(.78, 1.1)) for q in (-1, 1) for i in range(5)]
        A(bx(round(w + 1.5, 2), 1.5, .26, .06), m['slab'], x, -.62, .52, tint=st * .9); A(bx(round(w + .7, 2), .95, .26, .06), m['slab'], x, -.34, .76, tint=st)
        if lamp: s.lantern(A, g, x + w / 2 + .95, 5.0)
    def lantern(s, A, g, x, z, out=.85):
        """iron arm with a small lantern"""
        m = s.m; k = (.030, .031, .035); A(bx(.22, .06, .70, .02), m['iron'], x, -.03, z + .35, tint=k); A.tube([(x, -.05, z + .60), (x, -.40, z + .82), (x, -out, z + .62), (x, -out, z + .42)], .035, m['iron'], 5, 5, k); A.tube([(x, -.05, z + .15), (x, -.36, z + .30), (x, -.55, z + .74)], .022, m['iron'], 5, 4, k); lamphead(m, A, at(s.Q, g.M0), x, -out, z - .28, .72)
        s.lamps.append(('wall', (x, -out - .02, z + .02)))
    def shop(s, A, g, what, x0, x1, zt, col):
        """ground floor with big windows made of small panes"""
        m = s.m; c = L3(col); b = lambda *a: bx(*[round(q, 2) for q in a], .035, False); P = lambda *a, **k: A(*a, tint=c * s.py.uniform(.9, 1.08), **k); dw = 2.5; W = x1 - x0; gw = (W - dw - .8) / 2; P(b(W, .36, .55), m['paint'], (x0 + x1) / 2, -.14, zt + .10); P(b(W + .3, .62, .16), m['paint'], (x0 + x1) / 2, -.26, zt + .45)
        for q in (-1, 1):
            X_ = (x0 + x1) / 2 + q * (dw / 2 + .2 + gw / 2); s.glass(g, X_ - gw / 2, X_ + gw / 2, 1.9, zt - .2, .10, np.array((1, .88, .70)) * 1.0, mat='shop_' + what); P(b(gw + .3, .42, 1.42), m['paint'], X_, -.06, 1.1); P(b(gw + .4, .60, .14), m['paint'], X_, -.18, 1.86); [P(b(.62, .06, .62), m['paint'], X_ + e * gw / 4, -.28, 1.12) for e in (-1, 1)]
            nx = max(3, int(gw / .85)); [P(b(.09, .14, zt - 2.0), m['paint'], X_ + (i / nx - .5) * gw, .02, (zt + 1.7) / 2) for i in range(1, nx)]; [P(b(gw, .12, .08), m['paint'], X_, .02, zz) for zz in np.linspace(1.9, zt - .2, 4)[1:3]]; [P(b(.34, .40, zt - .3), m['paint'], X_ + e * (gw / 2 + .12), -.10, (zt + .5) / 2) for e in (-1, 1)]
        x = (x0 + x1) / 2; s.glass(g, x - dw / 2 + .5, x + dw / 2 - .5, 2.6, zt - .9, .66, np.array((1, .86, .66)) * .9, mat='shop_' + what); P(b(dw - .1, .16, zt - .9), m['paint'], x, .80, (zt + .75) / 2); [P(b(.14, .12, zt - 3.3), m['paint'], x + q, .60, (zt + 1.6) / 2) for q in (-.72, 0, .72)]; [P(b(dw - .9, .12, .12), m['paint'], x, .60, zz) for zz in (2.55, zt - .9)]; A(bx(round(dw + .3, 2), 1.5, .28, .05), m['slab'], x, -.1, .55, tint=L3('#8a867b')); P(b(dw, .3, .5), m['paint'], x, .5, zt - .35); A(b(dw, .1, .5), m['iron'], x, .52, 1.05, tint=(.1, .08, .04)); s.lamps.append(('shop', (x, -1.1, zt - 1.2)))
    def hall(s, A, g, holes, mat, zt):
        """open hall behind arches: floor, back wall with a door and a window, beams"""
        m = s.m; W = s.W - .5; d = 4.6; A(quads([[(-W / 2, 0, .42), (W / 2, 0, .42), (W / 2, d, .42), (-W / 2, d, .42)]], [[(0, 0), (W, 0), (W, d), (0, d)]], (0, 0, 1)), m['slab'], tint=L3('#7b786f')); B = A.to(0, d, 0); hl = [(-1.2, 1.4, .5, 5.2, 1), (2.9, 4.7, 2.0, 5.0)]; s.wall(B, -W / 2, W / 2, .3, zt, hl, mat, tint=(.8, .8, .8)); s.door(B, g, .1, 2.6, 4.7, .5, '#3f5a4a', False); s.window(B, g, 3.8, 2.0, 1.8, 3.0, 'board', tint=np.array((1, .82, .6)) * .9)
        for q in (-1, 1): A(quads([[(q * W / 2, 0, .3), (q * W / 2, d, .3), (q * W / 2, d, zt), (q * W / 2, 0, zt)]], [[(0, 0), (d, 0), (d, zt), (0, zt)]], (-q, 0, 0)), mat, tint=(.7, .7, .7))
        A(quads([[(-W / 2, 0, zt), (W / 2, 0, zt), (W / 2, d, zt), (-W / 2, d, zt)]], [[(0, 0), (W, 0), (W, d), (0, d)]], (0, 0, -1)), m['beam'], tint=s.beamc); [A(bx(.32, 4.6, .36, .04), m['beam'], x, d / 2, zt - .18, tint=s.beamc * 1.3) for x in np.linspace(-W / 2 + .6, W / 2 - .6, 8)]; A.bar((0, 2.2, zt), (0, 2.2, zt - 1.0), .03, m['iron'], tint=(.03, .03, .03)); lamphead(m, A, at(s.Q, g.M0), 0, 2.2, zt - 2.0, .85); s.lamps.append(('hall', (0, 2.2, zt - 1.65)))
    # ---- things on the front
    def sign(s, A, x, z, i, reach=2.5):
        m = s.m; k = (.032, .032, .037); A.bar((x, 0, z + 1.75), (x, -reach, z + 1.75), .045, m['iron'], tint=k); A.tube([(x, 0, z + .55), (x, -.7, z + .75), (x, -1.25, z + 1.3), (x, -1.9, z + 1.72)], .035, m['iron'], 5, 5, k); A.tube([(x, -reach, z + 1.75), (x, -reach - .18, z + 1.95), (x, -reach - .02, z + 2.08), (x, -reach + .08, z + 1.95)], .03, m['iron'], 5, 4, k); B = A.to(x, -reach + .95, z + .72, ry=0, rx=s.py.uniform(-.05, .05)); B(bx(.12, 1.62, 1.62, .04), m['beam'], tint=L3('#4b3626')); [B.bar((0, q * .55, .8), (0, q * .55, 1.05), .02, m['iron'], tint=k) for q in (-1, 1)]
        for q in (-1, 1): p = [(q * .068, e * .72, f * .72) for e, f in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; u = [((i + (.03 if e < 0 else .97)) / 5, .03 if f < 0 else .97) for e, f in ((-q, -1), (q, -1), (q, 1), (-q, 1))]; B(quad(p, u, (q, 0, 0)), m['icons'])
    def balcony(s, A, x, z, w=4.2, d=1.5):
        m = s.m; k = (.030, .031, .036); st = L3('#87837a'); A(bx(round(w, 2), d, .24, .05), m['stone'], x, -d / 2, z - .12, tint=st); [A(sh(prism([(-.1, 0), (.12, 0), (.12, -.9), (-.1, -.9)], .001, .0005, 1)), m['stone'], x, 0, z) for _ in ()]
        for q in (-1, 1): X_ = x + q * (w / 2 - .5); A.tube([(X_, 0, z - 1.35), (X_, -.35, z - 1.1), (X_, -.75, z - .55), (X_, -d + .15, z - .30)], .09, m['iron'], 6, 5, k)
        n = int(w / .30); hb = 1.45; bal = [(0, 0, 0), (0, -.07, .25), (0, -.09, .5), (0, -.02, .9), (0, 0, hb)]; sb = sh(tube(curve(bal, 3), .024, 5), 'bal'); P = [(x - w / 2 + .08 + (w - .16) * i / n, -d + .08, 0) for i in range(n + 1)]; nd = int(d / .30); A.K.many(sb, m['iron'], np.array(A.M0)[None] @ Ms([(a, b, z) for a, b, _ in P]), np.tile(k, (len(P), 1)))
        for q in (-1, 1): A.K.many(sb, m['iron'], np.array(A.M0)[None] @ Ms([(x + q * (w / 2 - .08), -d + .08 + (d - .1) * i / nd, z) for i in range(1, nd + 1)], q * PI / 2), np.tile(k, (nd, 1)))
        e = w / 2 - .08; [A.tube([(x - e, 0, zz), (x - e, -d + .08, zz), (x + e, -d + .08, zz), (x + e, 0, zz)], rr, m['iron'], 5, 0, k) for zz, rr in ((z + hb, .05), (z + .12, .032))]
        for i in range(12): s.twig(A, x + s.py.uniform(-.42, .42) * w, -d + .34, z + .42, s.py.uniform(-.6, .6))
        A(bx(round(w * .86, 2), .40, .42, .04), m['beam'], x, -d + .36, z + .22, tint=L3('#6a4a34'))
    def oriel(s, A, g, x, z, h=5.0, w=2.5, d=1.55, col=None):
        """bay window on a stepped foot, with a curved roof"""
        m = s.m; c = L3(col or '#5f6b5c'); a_ = .85; b = lambda *a: bx(*[round(q, 2) for q in a], .035, False)
        for i, (e, zz) in enumerate(((.92, -.18), (.72, -.52), (.48, -.90), (.24, -1.28))): A(sh(prism([(-(w / 2 + a_) * (.45 + .55 * e), 0), ((w / 2 + a_) * (.45 + .55 * e), 0), ((w / 2 + a_) * (.45 + .55 * e), .36), (-(w / 2 + a_) * (.45 + .55 * e), .36)], round(d * e + .05, 3), .10, 1)), m['stone'], x, 0, z + zz - .18, tint=L3('#837e73') * (1 - .08 * i))
        L = math.hypot(a_, d); planes = [(x, -d, 0.0, w), (x - w / 2 - a_ / 2, -d / 2, math.atan2(-d, a_), L), (x + w / 2 + a_ / 2, -d / 2, math.atan2(d, a_), L)]
        for i, (px, py, rz, ww) in enumerate(planes):
            B, bg = A.to(px, py, 0, rz=rz), g.to(px, py, 0, rz=rz); wh = 2 if i == 0 else 1; hw = (ww - .5) / wh - .14; hs = [((j - (wh - 1) / 2) * (hw + .22) - hw / 2, (j - (wh - 1) / 2) * (hw + .22) + hw / 2, z + 1.35, z + h - .75) for j in range(wh)]; s.wall(B, -ww / 2, ww / 2, z, z + h, hs, m['paint'], .22, c)
            for q in hs: s.window(B, bg, (q[0] + q[1]) / 2, q[2], hw, q[3] - q[2], None, dep=.22, bars=3, sill=False, tint=np.array((1, .84, .62)) * s.py.choice((1.0, .9, .75)))
            B(b(ww + .1, .16, .22), m['paint'], 0, -.05, z + 1.22, tint=c * 1.25); B(b(ww + .15, .24, .20), m['paint'], 0, -.08, z + h - .42, tint=c * 1.25); B(b(ww + .1, .14, .22), m['paint'], 0, -.05, z + .11, tint=c * 1.15); [B(b(.17, .14, h), m['paint'], q * (ww / 2 - .06), -.03, z + h / 2, tint=c * 1.2) for q in (-1, 1)]; [B(b(round(hw * .72, 2), .05, .62), m['paint'], (q[0] + q[1]) / 2, -.03, z + .68, tint=c * .82) for q in hs]
        o = .28; E = [(x - w / 2 - a_ - o, 0), (x - w / 2 - o * .5, -d - o), (x + w / 2 + o * .5, -d - o), (x + w / 2 + a_ + o, 0)]; rh = 2.3; P = [[(x + (ex - x) * k, ey * k, z + h - .12 + rh * (1 - k) ** 1.7 * 1.0) for k in np.linspace(1, .02, 7)] for ex, ey in E]; N_ = net(np.array(P), [[(i * 1.6, j * .4) for j in range(7)] for i in range(4)])
        for i in range(3): q = net(np.array([np.array(P[i]) * (1 - u) + np.array(P[i + 1]) * u for u in np.linspace(0, 1, 4)]), [[(i * 1.7 + u * 1.7, j * .42) for j in range(7)] for u in np.linspace(0, 1, 4)]); A(_face(q, up=True), m['roof'], tint=L3(s.pal[0]) * .95)
        A(sh(prism([(ex - x, ey) for ex, ey in E], .14, .03, 1)), m['paint'], x, 0, z + h - .06, rx=-PI / 2, tint=c * 1.2); A(ball(8), m['zinc'], x, -.12, z + h + rh + .05, s=(.14, .14, .3), tint=(.4, .4, .42))
    # ---- roof
    def slope(s, M, L, Sl, skip=None, moss=.5, own=False):
        """one roof side with tiles. M: (u along the gutter, v up the roof, n out) -> house"""
        Mt, C = tile_field(L, Sl, s.r, s.pal, skip, moss); W_ = np.array(M, np.float32)[None] @ Mt; n = len(W_)
        if own: return W_, C
        s.K.many(TILE, s.m['roof'], W_, C, s.r.uniform(0, 5, (n, 2)))
    def deck(s, M, L, Sl, t=.10, K=None):
        A = at(K or s.K, M); nx, ny = 5, 4; f = lambda n: [[(u, v, n) for v in np.linspace(-.02, Sl, ny)] for u in np.linspace(0, L, nx)]; uv = [[(u, v) for v in np.linspace(0, Sl, ny)] for u in np.linspace(0, L, nx)]; A(_face(net(f(-.01), uv), up=True), s.m['beam'], tint=(.03, .022, .017)); A(_face(net(f(-t - .02), uv), up=False), s.m['beam'], tint=s.beamc * .9)
    def dormer(s, xd, w=2.3, h=2.5, yf=None):
        """little house on the front side of an E roof"""
        A, g, m = s.A, s.g, s.m; t = math.tan(s.pitch); y0 = -s.jt; yf = y0 + 1.5 if yf is None else yf; zs = lambda y: s.HH + (y - y0) * t; z0 = zs(yf); zt = z0 + h; B, bg = A.to(0, yf, 0), g.to(0, yf, 0); ye = y0 + (zt - s.HH) / t; p = rad(52); rr = w / 2 * math.tan(p); yr = y0 + (zt + rr - s.HH) / t; c = s.fr * .8 if s.py.random() < .5 else L3('#6f6a5c'); hl = [(xd - w / 2 + .38, xd + w / 2 - .38, z0 + .42, zt - .22)]
        s.wall(B, xd - w / 2, xd + w / 2, z0 - .3, zt, hl, m['paint'], .2, c, top=lambda x: zt + rr * (1 - abs(x - xd) / (w / 2)), split=(xd,)); s.window(B, bg, xd, hl[0][2], w - .76, h - .64, None, dep=.2, bars=1, sill=True)
        for q in (-1, 1): X_ = xd + q * w / 2; A(quad([(X_, yf, z0 - .3), (X_, yf, zt), (X_, ye, zt)], [(0, 0), (0, h), (ye - yf, h)], (q, 0, 0)), m['beam'], tint=s.beamc * 1.6)
        ov, of = .30, .42; Sl = (w / 2 + ov) / math.cos(p); Ls = yr - yf + of
        for q in (-1, 1):
            U = Vector((0, q, 0)); V_ = Vector((-q * math.cos(p), 0, math.sin(p))); N_ = Vector((q * math.sin(p), 0, math.cos(p))); O = Vector((xd + q * (w / 2 + ov), yf - of if q > 0 else yr, zt - ov * math.tan(p))); M = Matrix((( U.x, V_.x, N_.x, O.x), (U.y, V_.y, N_.y, O.y), (U.z, V_.z, N_.z, O.z), (0, 0, 0, 1)))
            if M.determinant() < 0: raise ValueError('dormer axes')
            s.slope(M, Ls, Sl, moss=.4); s.deck(M, Ls, Sl); B(bx(round(Sl, 2), .10, .20, .02), m['paint'], xd + q * (w / 4 + ov / 2), -of - .03, zt + rr / 2 - ov * math.tan(p) / 2 + .02, ry=q * p, tint=c * 1.1)
        s.ridge([(xd, yf - of, zt + rr + .10), (xd, yr, zt + rr + .10)]); a = (s.W / 2 + xd - w / 2 - .1, s.W / 2 + xd + w / 2 + .1); vv = lambda y: (y - y0 + s.over) / math.cos(s.pitch); s.skips.append((a[0], a[1], vv(yf), vv(ye) + .2, xd + s.W / 2, w / 2, vv(yr)))
    def ridge(s, P):
        P = np.array(P, float); d = P[1] - P[0]; L = np.linalg.norm(d); n = max(1, int(L / .72)); rz = math.atan2(d[1], d[0]); a = np.linspace(-1.25, 1.25, 7); prof = lambda r_, x: np.stack([np.full(7, x), r_ * np.sin(a), r_ * np.cos(a) - .16], 1); q = net(np.stack([prof(.235, 0), prof(.215, .80)]), [[(0, i * .1) for i in range(7)], [(.8, i * .1) for i in range(7)]]); q = _face(q, up=True); e = np.stack([prof(.235, 0), prof(.16, 0)]); f = net(e); f = S(f.V, np.tile([-1., 0, .2], (14, 1)), f.U, f.F); c = np.stack([L3(z_) for z_ in s.pal]); X_ = P[0] + d * ((np.arange(n) + .02) / n)[:, None] + s.r.normal(0, .012, (n, 3)); T_ = c[s.r.integers(0, len(c), n)] * s.r.uniform(.7, 1.15, (n, 1)); M = Ms(X_, rz + s.r.normal(0, .02, n), 0, -math.asin(d[2] / L) + s.r.normal(0, .015, n), np.array([L / n / .74, 1, 1])); s.K.many(q, s.m['roof'], M, T_); s.K.many(f, s.m['roof'], M, T_ * .7)
    def chimney(s, x, y, w=1.15, d=1.0, up=2.3, pots=2):
        A, m = s.A, s.m; t = math.tan(s.pitch); zr = (s.HH + (y + s.jt) * t if y < (s.D - s.jt) / 2 else s.HH + (s.D - y) * t) if s.kind == 'E' else s.HH + (s.W / 2 - abs(x)) * t; z0, z1 = zr - 1.4, s.top + up * s.py.uniform(.7, 1.05); B = A.to(x, y, z0, ry=s.py.gauss(0, .022), rx=s.py.gauss(0, .018)); hh = round(z1 - z0, 2); c = np.array((1, 1, 1)) * s.py.uniform(.75, 1.05)
        B(bx(w, d, hh, .03), m['brick'], 0, 0, hh / 2, tint=c); B(bx(w + .22, d + .22, .22, .04), m['stone'], 0, 0, hh - .55, tint=L3('#6f6a60')); B(bx(w + .30, d + .30, .20, .05), m['stone'], 0, 0, hh + .06, tint=L3('#7a756a')); B(bx(w + .16, d + .16, .16, .04), m['zinc'], 0, 0, 1.4 + .25, tint=(.18, .19, .2))
        for i in range(pots): xx = (i - (pots - 1) / 2) * w / max(1, pots) * .9; B(sh(lathe([(.0, 0), (.20, 0), (.165, .55), (.20, .62), (.20, .70), (.13, .70), (.12, .3), (0, .3)], 9), 'pot'), m['roof'], xx, 0, hh + .14, tint=L3(s.py.choice(('#a05a3a', '#8a4c34', '#7d6a55')))); s.chim.append((x + xx, y, z0 + hh + .9))
    def gutter(s, x0, x1, y, z, pipe=1, J=None):
        A, m = s.A, s.m; c = np.array((.23, .25, .27)); a = np.linspace(PI, 2 * PI, 7); q = net(np.array([[(x, y + .19 * math.cos(b), z + .19 * math.sin(b)) for b in a] for x in np.linspace(x0, x1, 5)]), [[(x, b * .2) for b in a] for x in np.linspace(x0, x1, 5)]); A(_face(q, ref=(0, 0, -1), center=(y, z)), m['zinc'], tint=c); q2 = S(q.V * [1, 1, 1] + [0, 0, .0], -_face(q, ref=(0, 0, -1), center=(y, z)).N, q.U, [_face(q, ref=(0, 0, -1), center=(y, z)).F[0][:, ::-1]]); A(q2, m['zinc'], tint=c * .5); [A(sh(torus(.20, .022, 14, 4), 'ghook'), m['iron'], x, y, z, ry=PI / 2, tint=(.05, .05, .05)) for x in np.arange(x0 + .6, x1, 1.6)]
        if pipe:
            xe = (x1 - .30) if pipe > 0 else (x0 + .30); P = [(xe, y, z - .15), (xe, y, z - .42), (xe, -s.J[-1] - .19, z - 1.25)]
            for f in range(len(s.fl) - 1, 0, -1): P += [(xe, -s.J[f] - .19, s.z[f] + .1), (xe, -s.J[f - 1] - .19, s.z[f] - .75)]
            P += [(xe, -.19, .95), (xe, -.24, .70), (xe, -.55, .52)]; A.tube(P, .115, m['zinc'], 8, 0, c * .9); [A(sh(torus(.13, .028, 12, 4), 'phook'), m['zinc'], xe, -s.J[f] - .19, s.z[f] + s.fl[f] * e, tint=c * .8) for f in range(len(s.fl)) for e in (.30, .72)]; s.extra['pipe'] = (xe, -.55, .5)
    # ---- all together
    def build(s):
        sp, m, A, g, r = s.sp, s.m, s.A, s.g, s.py; W, D_ = s.W, s.D; nf = len(s.fl); x0, x1 = -W / 2, W / 2; plan = []
        for f in range(nf):                                                       # where are the windows
            n = sp.get('n', [3] * nf)[f] if isinstance(sp.get('n'), (list, tuple)) else sp.get('n', 3 if W > 9.6 else 2); hw = min(2.15, W / n * .58) * sp.get('ws', 1.0); hh = min(3.45, s.fl[f] * .60); z0 = s.z[f] + (1.55 if f else 2.15); xs = [(i - (n - 1) / 2) * (W - .5) / (n + .02) for i in range(n)]; plan.append([dict(x=x, z=z0, w=hw, h=hh, rd=sp.get('arch', 0) if f == 0 else 0, kind='w') for x in xs])
        gr = sp.get('ground', 'door'); G0 = plan[0]
        if gr == 'door': i = sp.get('door', len(G0) // 2); G0[i].update(kind='door')
        if gr == 'arcade': n = 3; w = (W - 1.0) / n - 1.25; plan[0] = G0 = [dict(x=(i - 1) * (W - .6) / 3, z=.42, w=w, h=5.55, rd=1.0, kind='arc') for i in range(n)]
        if gr == 'gate': plan[0] = G0 = [dict(x=-W * .16, z=.42, w=4.4, h=5.6, rd=1.0, kind='gate'), dict(x=W * .32, z=2.3, w=1.7, h=2.9, rd=0, kind='w')]
        if gr.startswith('shop'): plan[0] = G0 = [dict(x=0, z=.42, w=W - .9, h=5.5, rd=0, kind='shop')]
        for key, kind in (('ori', 'ori'), ('balc', 'balc'), ('dad', 'dad')):
            if key in sp: f, i = sp[key]; plan[f][i]['kind'] = kind
        if 'dad' in sp: f, i = sp['dad']; plan[f][i].update(w=3.0, h=3.9, z=s.z[f] + 1.35)
        for f in range(nf):
            for q in plan[f]:
                if q['kind'] == 'balc': q.update(z=s.z[f] + .30, h=4.3, w=2.2)
        # painted front
        hol = [(q['x'] - q['w'] / 2, q['x'] + q['w'] / 2, q['z'], q['z'] + q['h']) for F in plan for q in F if q['kind'] in ('w', 'balc', 'dad')]; ph = s.top + .6; near = s.near; c1, c2 = sp.get('col', ('#c9ab7c', '#b08f62')); nm = f'plaster{s.k}'; plaster(m, nm, X.facade(W + .02, ph, hol, 40 + s.k, c1, c2, sp.get('old', '#8c8a7a'), 40 if near else 24, sp.get('brick', .7), damp=sp.get('damp', 1.0)), W + .02, ph); nm2 = f'side{s.k}'; plaster(m, nm2, X.facade(D_ + 2.5, ph, (), 90 + s.k, c1, c2, sp.get('old', '#8c8a7a'), 20, sp.get('brick', .7) * 1.4), D_ + 2.5, ph); s.mw = lambda f: m[nm] if s.walls[f] in ('plaster', 'timber') else m[s.walls[f]]; tw = lambda f: np.array(sp.get('tint', (1, 1, 1)), np.float32) if s.walls[f] not in ('plaster', 'timber') else np.ones(3, np.float32)
        trim, shut = sp.get('trim', 'board'), sp.get('shut')
        for f in range(nf):
            B, bg = A.to(0, -s.J[f], 0), g.to(0, -s.J[f], 0); mat, tn = s.mw(f), tw(f); holes = [(q['x'] - q['w'] / 2, q['x'] + q['w'] / 2, q['z'], q['z'] + q['h'], q['rd'] if q['kind'] in ('w', 'arc', 'gate') else 0) for q in plan[f] if q['kind'] in ('w', 'arc', 'gate', 'balc', 'dad')]
            for q in plan[f]:
                if q['kind'] == 'door': q.update(w=2.7, h=5.1, z=.86); holes.append((q['x'] - 1.35, q['x'] + 1.35, .5, .86 + 5.1, 1.0))
                if q['kind'] == 'shop': holes.append((-q['w'] / 2, q['w'] / 2, .3, 6.0, 0))
            dep = .95 if gr == 'arcade' and f == 0 else .38; s.wall(B, x0, x1, s.z[f], s.z[f + 1], holes, mat, dep, tn)
            for q in plan[f]:
                k = q['kind']; x, z, w, h = q['x'], q['z'], q['w'], q['h']; tm = trim if s.walls[f] != 'timber' else 'board'
                if k == 'w': s.window(B, bg, x, z, w, h, tm, shut if f else sp.get('shut0'), box=sp.get('box', False) and f == 1, rd=q['rd'])
                if k == 'balc': s.window(B, bg, x, z, w, h, tm, None, bars=3, sill=False, tint=np.array((1, .85, .64)) * .95); s.balcony(B, x, z - .05)
                if k == 'ori': s.oriel(B, bg, x, s.z[f] + .25, min(5.0, s.fl[f] - .2), col=sp.get('oric'))
                if k == 'door': s.door(B, bg, x, col=sp.get('doorc', '#5b3a26'), lamp=sp.get('lan', True))
                if k == 'dad': s.extra['dad'] = (x, -s.J[f], z, w, h); [s.window(B, bg, x, z, w, h, 'board', None, glass=False, bars=0) for _ in ()]; st = s.fr; [B(bx(.25, .13, round(h, 2), .03), m['paint'], x + e * (w / 2 + .10), -.05, z + h / 2, tint=st) for e in (-1, 1)]; B(bx(round(w + .6, 2), .14, .28, .03), m['paint'], x, -.06, z + h + .12, tint=st); B(bx(round(w + .95, 2), .34, .13, .03), m['paint'], x, -.14, z + h + .32, tint=st); B(bx(round(w + .75, 2), .62, .18, .04), m['stone'], x, -.12, z - .09, tint=L3('#9a958a'))
                if k == 'shop': s.shop(B, bg, gr.split(':')[1], -w / 2, w / 2, 6.0, sp.get('shopc', '#2f4a44'))
                if k == 'gate': s.gate(B, bg, x, z, w, h)
            if gr == 'arcade' and f == 0: st = L3('#87827a'); [s.ring(B, q['x'], q['z'] + q['h'] - q['w'] / 2, q['w'] / 2, q['w'] / 2, .5, 11, .12, st) for q in G0]; s.hall(at(s.K, B.M0 @ T(0, .95, 0)), at(s.G, bg.M0 @ T(0, .95, 0)), holes, m[nm2], 6.35); [B(bx(1.5, 1.2, .5, .06), m['stone'], x, .42, .62, tint=st * .9) for x in ((-1.5) * (W - .6) / 3, -.5 * (W - .6) / 3, .5 * (W - .6) / 3, 1.5 * (W - .6) / 3)]; [B(bx(1.55, 1.25, .26, .05), m['stone'], x, .42, .42 + 5.55 - q['w'] / 2 - .05, tint=st) for x in ((-1.5) * (W - .6) / 3, -.5 * (W - .6) / 3, .5 * (W - .6) / 3, 1.5 * (W - .6) / 3)]
            if s.walls[f] == 'timber': s.timber(B, f, holes, plan[f])
            if f:                                                                # this floor sticks out
                a, b = s.J[f - 1], s.J[f]
                if b - a > .05: A(quads([[(x0, -b, s.z[f]), (x1, -b, s.z[f]), (x1, -a, s.z[f]), (x0, -a, s.z[f])]], [[(x0, 0), (x1, 0), (x1, b - a), (x0, b - a)]], (0, 0, -1)), m['beam'], tint=s.beamc * .8); n = int(W / .95); [A(bx(.30, round(b - a + .3, 2), .34, .05), m['beam'], (i + .5) * (W - .4) / n - (W - .4) / 2, -(a + b) / 2 - .02, s.z[f] - .19, tint=s.beamc * r.uniform(.8, 1.3)) for i in range(n)]
                A(bx(round(W + .06, 2), .22, .40, .05, False), m['beam'] if s.walls[f] == 'timber' else m['stone'], 0, -b - .04, s.z[f] + .14, tint=s.beamc * 1.1 if s.walls[f] == 'timber' else L3('#8a867b'))
        if gr not in ('arcade',) and not gr.startswith('shop'):                       # stone foot
            e = [(-W / 2, W / 2)]
            for q in G0:
                if q['kind'] in ('door', 'gate'): a, b = q['x'] - q['w'] / 2 - .55, q['x'] + q['w'] / 2 + .55; e = [(u, v) for p, z in e for u, v in ((p, min(z, a)), (max(p, b), z)) if v - u > .2]
            [A(bx(round(v - u, 2), .34, 1.35, .07, False), m['ashlar'], (u + v) / 2, -.06, .70, tint=(1.0, 1.0, 1.0)) for u, v in e]
        if s.walls[0] in ('plaster',) and sp.get('quoin', s.k % 3 == 0):
            for q in (-1, 1): [A(bx(.95 if i % 2 else .62, .18, .56, .05, False), m['stone'], q * (W / 2 - (.46 if i % 2 else .30)), -.05, 1.65 + i * .60, tint=L3('#87837a') * r.uniform(.8, 1.1)) for i in range(int((s.z[1] - 1.7) / .60))]
        # sides and back
        for q in (-1, 1):
            for f in range(nf): a, b = -s.J[f], D_; ny = 3; [A(quads([[(q * W / 2, u, s.z[f]), (q * W / 2, v, s.z[f]), (q * W / 2, v, s.z[f + 1]), (q * W / 2, u, s.z[f + 1])]], [[(u - D_ / 2, s.z[f]), (v - D_ / 2, s.z[f]), (v - D_ / 2, s.z[f + 1]), (u - D_ / 2, s.z[f + 1])]], (q, 0, 0)), m[nm2] if s.walls[f] in ('plaster', 'timber') else mat, tint=tw(f)) for u, v in zip(np.linspace(a, b, ny + 1)[:-1], np.linspace(a, b, ny + 1)[1:])]
        S_ = A.to(0, D_, 0, rz=PI), g.to(0, D_, 0, rz=PI)
        for f in range(nf):
            S_[0](quads([[(a, 0, s.z[f]), (b, 0, s.z[f]), (b, 0, s.z[f + 1]), (a, 0, s.z[f + 1])] for a, b in zip(np.linspace(x0, x1, 4)[:-1], np.linspace(x0, x1, 4)[1:])], [[(a, s.z[f]), (b, s.z[f]), (b, s.z[f + 1]), (a, s.z[f + 1])] for a, b in zip(np.linspace(x0, x1, 4)[:-1], np.linspace(x0, x1, 4)[1:])], (0, -1, 0)), m[nm2], tint=(.9, .9, .9)); [s.flatwin(*S_, x, s.z[f] + 1.8, 1.7, 2.7) for x in (-W * .27, W * .27)]
        for q, f in sp.get('sidewin', []): B = A.to(q * W / 2, 0, 0, rz=q * PI / 2), g.to(q * W / 2, 0, 0, rz=q * PI / 2); [s.flatwin(*B, q * y, s.z[f] + 1.7, 1.7, 2.7, .75) for y in (2.0, 6.0)]
        (s.roofE if s.kind == 'E' else s.roofG)(nm, nm2)
        if 'sign' in sp: s.sign(A.to(0, 0, 0), sp.get('signx', W * .36), 8.6 if gr != 'arcade' else 8.8, sp['sign'])
        return s.finish()
    def gate(s, A, g, x, z, w, h):
        """wide door for carts"""
        m = s.m; c = L3(s.sp.get('doorc', '#46543f')); r1 = w / 2; y = .34; n = 10; b = lambda *a: bx(*[round(q, 2) for q in a], .02, False)
        for i in range(n): xx = (i + .5) / n * w - w / 2; t = h - r1 + math.sqrt(max(0, r1 ** 2 - xx ** 2)); A(b(w / n - .015, .10, t), m['beam'], x + xx, y, z + t / 2, tint=c * s.py.uniform(.75, 1.15))
        for q in (-1, 1): [A(b(w / 2 - .2, .10, .22), m['beam'], x + q * w / 4, y - .09, z + zz, tint=c * .8) for zz in (.5, 2.1, 3.4)]; A(b(.16, .10, 3.2), m['beam'], x + q * w / 4, y - .10, z + 1.9, ry=q * .62, tint=c * .8); [A(b(.9, .03, .09), m['iron'], x + q * (w / 2 - .5), y - .15, z + zz, tint=(.03, .03, .03)) for zz in (.5, 3.4)]
        st = L3('#857f73'); s.ring(A, x, z + h - r1, w / 2, r1, .6, 13, .18, st); [A(b(.80 if i % 2 else .60, .26, (h - r1) / 5 - .03), m['stone'], x + q * (w / 2 + (.40 if i % 2 else .30)), -.10, z + (i + .5) * (h - r1) / 5, tint=st * s.py.uniform(.78, 1.1)) for q in (-1, 1) for i in range(5)]; s.lantern(A, g, x + w / 2 + 1.05, 4.9)
    def flatwin(s, A, g, x, z, w, h, lit=.45):
        m = s.m; b = lambda *a: bx(*[round(q, 2) for q in a], .03, False); s.glass(g, x - w / 2, x + w / 2, z, z + h, -.03, s.lit(lit)); [A(b(.2, .16, h + .3), m['paint'], x + q * w / 2, -.05, z + h / 2, tint=s.fr * .8) for q in (-1, 1)]; [A(b(w + .4, .2, .2), m['paint'], x, -.06, zz, tint=s.fr * .8) for zz in (z, z + h)]; A(b(.12, .1, h), m['paint'], x, -.06, z + h / 2, tint=s.fr * .75); A(b(w, .1, .1), m['paint'], x, -.06, z + h * .6, tint=s.fr * .75)
    def timber(s, A, f, holes, plan):
        m = s.m; r = s.py; W = s.W; z0, z1 = s.z[f], s.z[f + 1]; c = s.beamc; b = lambda *a: bx(*[round(q, 2) for q in a], .035, False); B = lambda sx, sy, sz, x, z, ry=0.0: A(b(sx, sy, sz), m['beam'], x, -.07, z, ry=ry, tint=c * r.uniform(.72, 1.25)); xs = [-W / 2 + .19, W / 2 - .19]; hs = sorted(h[:4] for h in holes)
        for a, e, u, v in hs: xs += [a - .19, e + .19]; B(e - a + .76, .20, .28, (a + e) / 2, u - .16); B(e - a + .76, .20, .28, (a + e) / 2, v + .16)
        xs = sorted(xs); xs = [x for i, x in enumerate(xs) if i == 0 or x - xs[i - 1] > .30]; [B(.34, .24, z1 - z0 - .3, x, (z0 + z1) / 2) for x in xs]; B(W + .02, .26, .42, 0, z1 - .20); B(W + .02, .26, .38, 0, z0 + .52); zm = hs[0][2] - .16 if hs else (z0 + z1) / 2
        for a, e in zip(xs[:-1], xs[1:]):
            mid = (a + e) / 2; w = e - a
            if any(h[0] < mid < h[1] for h in hs):                                        # cross under the window
                h = z_ = None; lo, hi = z0 + .70, zm - .14; L = math.hypot(w - .3, hi - lo); k = math.atan2(hi - lo, w - .3)
                if hi - lo > .4: [A(b(L, .15, .20), m['beam'], mid, -.045, (lo + hi) / 2, ry=q * k, tint=c * r.uniform(.8, 1.2)) for q in (-1, 1)]
            elif w > .75:
                lo, hi = z0 + .72, z1 - .42; k = math.atan2(hi - lo, w - .3); L = math.hypot(hi - lo, w - .3); q = 1 if mid < 0 else -1; A(b(L, .16, .26), m['beam'], mid, -.05, (lo + hi) / 2, ry=-q * k, tint=c * r.uniform(.8, 1.2)); B(w - .3, .18, .26, mid, (lo + hi) / 2) if w > 1.3 else None
    def roofE(s, nm, nm2):
        sp, m, A = s.sp, s.m, s.A; W, D_ = s.W, s.D; p, t = s.pitch, math.tan(s.pitch); y0, ym = -s.jt, (D_ - s.jt) / 2; s.skips = []; gb = .55; L = W + 2 * gb if sp.get('free', False) else W + .10; Sl = (s.half + s.over) / math.cos(p); c = s.beamc
        for q in (-1, 1): P = [(q * W / 2, y0, s.HH), (q * W / 2, D_, s.HH), (q * W / 2, ym, s.top)]; A(quad(P, [(a[1] - D_ / 2, a[2]) for a in P], (q, 0, 0)), m[nm2])
        for x in sp.get('dorm', []): s.dormer(x * W)
        def skip(u, v):
            k = np.zeros(len(u), bool); uu = u - (L - W) / 2
            for a, b, v0, v1, xc, hw, vr in s.skips: k |= (uu > a) & (uu < b) & (v > v0 - .3) & (v < v1); k |= (v >= v1) & (v < vr) & (np.abs(uu - xc) < hw * np.clip((vr - v) / max(.1, vr - v1), 0, 1) - .15)
            return k
        cp, si = math.cos(p), math.sin(p); F = Matrix(((1, 0, 0, -L / 2), (0, cp, -si, y0 - s.over), (0, si, cp, s.HH - s.over * t), (0, 0, 0, 1))); Bk = Matrix(((-1, 0, 0, L / 2), (0, -cp, si, D_ + s.over), (0, si, cp, s.HH - s.over * t), (0, 0, 0, 1))); s.F, s.L, s.Sl = F, L, Sl
        if sp.get('crush'): s.tiles = s.slope(F, L, Sl, skip, own=True)
        else: s.slope(F, L, Sl, skip); s.deck(F, L, Sl)
        s.slope(Bk, L, Sl); s.deck(Bk, L, Sl); s.ridge([(-L / 2, ym, s.top + .12), (L / 2, ym, s.top + .12)]); n = int(W / .95); z_ = s.HH - s.over * t
        for i in range(n): x = (i + .5) * (W - .5) / n - (W - .5) / 2; [A(bx(.20, 1.5, .26, .03), m['beam'], x, yy, zz, rx=rr, tint=c * s.py.uniform(.8, 1.3)) for yy, zz, rr in ((y0 - .35, s.HH - .35 * t - .30, p),)]
        A(bx(round(L, 2), .10, .30, .03), m['paint'], 0, y0 - s.over + .02, z_ - .02, tint=s.fr * .55)
        if sp.get('free'):
            for q in (-1, 1): [A(bx(.12, round(Sl, 2), .34, .03), m['paint'], q * (L / 2 + .02), yy, zz, rx=rr, tint=s.fr * .6) for yy, zz, rr in ((y0 - s.over + (s.half + s.over) / 2, z_ + (s.half + s.over) / 2 * t - .02, p), (D_ + s.over - (s.half + s.over) / 2, z_ + (s.half + s.over) / 2 * t - .02, -p))]
        s.gutter(-L / 2 + .05, L / 2 - .05, y0 - s.over - .16, z_ - .02, sp.get('pipe', 1 if s.k % 2 else -1)); [s.chimney(x * W, ym + sp.get('chy', .9) * (1 if i % 2 == 0 else -1.6), pots=2 if i % 2 == 0 else 1) for i, x in enumerate(sp.get('chim', [-.3]))]
    def roofG(s, nm, nm2):
        sp, m, A, g = s.sp, s.m, s.A, s.g; W, D_ = s.W, s.D; p, t = s.pitch, math.tan(s.pitch); f = len(s.fl) - 1; y0 = -s.jt; st = sp.get('gable', 'plain'); mat = s.mw(f); tn = np.array(sp.get('tint', (1, 1, 1))) if s.walls[f] not in ('plaster', 'timber') else (1, 1, 1); B, bg = A.to(0, y0, 0), g.to(0, y0, 0); c = s.beamc; w2 = W / 2; zz = s.HH
        line = lambda x: zz + (w2 - abs(x)) * t
        if st == 'plain': top = line; sp_ = [0.0]
        if st == 'step': n = max(4, int(s.rise / 1.7)); sw = w2 / n; top = lambda x: zz + (min(n - 1, int((w2 - abs(x)) / sw)) + 1) * s.rise / n + .35; sp_ = [q * (w2 - i * sw) for i in range(n) for q in (-1, 1)]
        if st == 'bell': top = lambda x: zz + .55 + (s.rise + .35) * (1 - (abs(x) / w2) ** .62) if abs(x) > w2 * .34 else zz + .55 + (s.rise + .35) * (1 - .34 ** .62) + 1.25 * math.sqrt(max(0, 1 - (abs(x) / (w2 * .34)) ** 2)) + .25; sp_ = [q * w2 * v for v in (.06, .13, .2, .27, .31, .3401, .3399, .4, .48, .58, .68, .78, .88, .95) for q in (-1, 1)] + [0.0]
        ww = min(1.7, W * .18); hl = [(-ww / 2, ww / 2, zz + 1.35, zz + 1.35 + 2.7, 1.0 if st != 'plain' else 0)] if s.rise > 5.5 else []
        if W > 10.5 and st != 'bell': hl = [(q * 1.9 - ww / 2, q * 1.9 + ww / 2, zz + 1.2, zz + 3.6, 0) for q in (-1, 1)] + [(-.55, .55, zz + 5.3, zz + 6.9, 1.0)]
        s.wall(B, -w2, w2, zz, s.top, hl, mat, .34, tn, top=top, split=sp_); [s.window(B, bg, (a + b) / 2, e, b - a, h - e, 'board' if s.walls[f] != 'stone' else 'stone', rd=q, dep=.34, bars=2) for a, b, e, h, q in hl]
        if s.walls[f] == 'timber': [B(bx(round(2 * (w2 - (h / t)) + .1, 2), .22, .32, .035, False), m['beam'], 0, -.07, zz + h, tint=c * 1.1) for h in (.25, 1.05, 4.6) if w2 - h / t > .6]; [B(bx(.30, .2, round(max(.3, line(x) - zz - .4), 2), .035, False), m['beam'], x, -.07, zz + (line(x) - zz) / 2, tint=c) for x in ((-w2 * .62, w2 * .62) if W > 10.5 else (-w2 * .45, w2 * .45))]
        if st != 'plain':                                                           # stones on the edge of the gable
            stc = L3('#8d897e')
            if st == 'step':
                for i in range(n): [B(bx(round(sw + .16, 2), .62, .20, .05), m['stone'], q * (w2 - (i + .5) * sw), .16, top(w2 - (i + .5) * sw) + .08, tint=stc * s.py.uniform(.8, 1.1)) for q in (-1, 1)]
            else:
                e = sorted(set(sp_ + [-w2, w2])); [B(bx(round(math.hypot(b - a, top(b - 1e-3) - top(a + 1e-3)) + .06, 2), .60, .19, .04), m['stone'], (a + b) / 2, .14, (top(a + 1e-3) + top(b - 1e-3)) / 2 + .07, ry=-math.atan2(top(b - 1e-3) - top(a + 1e-3), b - a), tint=stc * s.py.uniform(.85, 1.1)) for a, b in zip(e[:-1], e[1:]) if b - a > 1e-3]
            B(ball(10), m['stone'], 0, .15, top(0) + .55, s=.36, tint=stc); B(cyl(.16, .10, .4, 8), m['stone'], 0, .15, top(0) + .1, tint=stc)
        of = .95 if st == 'plain' else -.30; Sl = (w2 + s.over) / math.cos(p); Ls = D_ - y0 + of + .4; ya = y0 - of; s.skips = []
        for q in (-1, 1):
            U = Vector((0, q, 0)); V_ = Vector((-q * math.cos(p), 0, math.sin(p))); N_ = Vector((q * math.sin(p), 0, math.cos(p))); O = Vector((q * (w2 + s.over), ya if q > 0 else ya + Ls, s.HH - s.over * t)); M = Matrix(((U.x, V_.x, N_.x, O.x), (U.y, V_.y, N_.y, O.y), (U.z, V_.z, N_.z, O.z), (0, 0, 0, 1))); s.slope(M, Ls, Sl); s.deck(M, Ls, Sl)
            if st == 'plain':
                A(bx(round(Sl + .1, 2), .12, .42, .03), m['paint'], q * (w2 + s.over) / 2, ya - .03, s.HH + (s.rise - s.over * t) / 2 - .02, ry=q * p, tint=s.fr * .62); n = int(Sl / 1.5)
                for i in range(1, n): e = i / n; A(bx(.2, 1.0, .2, .03), m['beam'], q * (w2 + s.over) * (1 - e), ya + .45, s.HH - s.over * t + e * (s.rise + s.over * t) - .34, tint=c * 1.2)
            z_ = s.HH - s.over * t; a = np.linspace(PI, 2 * PI, 7); xg = q * (w2 + s.over + .12); q3 = net(np.array([[(xg + .17 * math.cos(b), y, z_ - .02 + .17 * math.sin(b)) for b in a] for y in (ya, ya + Ls)]), [[(0, 0)] * 7, [(Ls, 0)] * 7]); q3 = _face(q3, up=False); A(q3, m['zinc'], tint=(.2, .22, .24)); A(S(q3.V, -q3.N, q3.U, [q3.F[0][:, ::-1]]), m['zinc'], tint=(.1, .11, .12))
        s.ridge([(0, ya, s.top + .12), (0, ya + Ls, s.top + .12)]); P = [(-w2, D_, s.HH), (w2, D_, s.HH), (0, D_, s.top)]; A(quad(P, [(a_[0], a_[2]) for a_ in P], (0, 1, 0)), m[nm2]); [s.chimney(x * W, D_ * (.30 + .38 * i), pots=2) for i, x in enumerate(sp.get('chim', [-.22]))]
        if st == 'plain' and s.k % 2: A.bar((0, ya + .05, s.top + .1), (0, ya + .05, s.top + 1.6), .05, m['iron'], tint=(.04, .04, .05)); A(ball(8), m['iron'], 0, ya + .05, s.top + 1.7, s=.14, tint=(.25, .19, .08))
    def finish(s):
        o = s.K.make(None, s.M0); g = s.G.make(None, s.M0); g['lit'] = 1.0; s.o, s.glass_o = o, g; g.visible_shadow = True; s.H['win'][s.k] = g; e = s.H['house'][s.k] = dict(o=o, glass=g, h=s, side=s.side, y=s.yc, y0=s.sp['y'][0], y1=s.sp['y'][1], W=s.W, D=s.D, eave=s.HH, top=s.top, M=s.M0)
        q = s.Q.make(None, s.M0) if s.Q.nv else None
        if q: q['lit'] = 1.0
        s.lan_o = e['lantern'] = q
        for kind, p in s.lamps: s.H['spots'].append((kind, tuple(s.out(*p)), s.k))
        s.H['smoke_pts'] += [tuple(s.out(*p)) for p in s.chim]; return s


def _face(q, up=None, ref=None, center=None):
    """turn a net so that it looks up (True), down (False) or away from the line through center"""
    F = q.F[0]; V = q.V; k = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); N = q.N
    if up is not None: s_ = 1 if up else -1; flip = k[:, 2].sum() * s_ < 0; ns = N[:, 2].sum() * s_ < 0
    elif center is not None: m = V[F].mean(1); d = m[:, 1:] - np.array(center); flip = (k[:, 1:] * d).sum() < 0; d2 = V[:, 1:] - np.array(center); ns = (N[:, 1:] * d2).sum() < 0
    else: m = (k * N[F[:, 0]]).sum(); flip = m < 0; ns = False
    return S(V, -N if ns else N, q.U, [F[:, ::-1] if flip else F])


def lamphead(m, A, g, x, y, z, k=1.0):
    """six-sided lantern, z = foot; the glass belongs to the lit part g"""
    c = (.030, .031, .036); n = 6; a = np.arange(n) / n * 2 * PI + PI / 6; r0, r1, h = .27 * k, .46 * k, 1.0 * k; lo = [(x + r0 * math.cos(t), y + r0 * math.sin(t), z + .12 * k) for t in a]; hi = [(x + r1 * math.cos(t), y + r1 * math.sin(t), z + .12 * k + h) for t in a]
    P = [[lo[i], lo[(i + 1) % n], hi[(i + 1) % n], hi[i]] for i in range(n)]
    for i in range(n): t = a[i] + PI / n; g(quad(P[i], [(0, 0), (1, 0), (1, 1), (0, 1)], (math.cos(t), math.sin(t), -.2)), m['lampglass'], tint=(1, 1, 1)); A.bar(lo[i], hi[i], .030 * k, m['iron'], 4, tint=c)
    A(cyl(r0 * 1.15, r0 * 1.15, .10 * k, 6), m['iron'], x, y, z + .03 * k, rz=PI / 6, tint=c); A(cyl(.05 * k, r0 * .9, .16 * k, 6), m['iron'], x, y, z - .10 * k, tint=c); A(sh(lathe([(r1 * 1.22, 0), (r1 * 1.24, .05), (r1 * .80, .30), (r1 * .36, .46), (r1 * .34, .62), (r1 * .46, .66), (r1 * .16, .84), (.05, .98), (.0, 1.0)], 12), 'lampcap'), m['iron'], x, y, z + .12 * k + h, s=k, rz=PI / 12, tint=c); A(cyl(r1 * .95, r1 * .95, .03, 6), m['iron'], x, y, z + .10 * k + h, rz=PI / 6, tint=(.12, .10, .07))
