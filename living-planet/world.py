# world.py (27 Dec 2026): a tiny planet that is glued together from the pieces of broken worlds. Every piece is its own thick chunk with its own land, things and colours,
# so the pieces can fly together, stay, or break apart. import world as W; w = W.World(); w.pose(u) (0 = scattered, 1 = one planet)
import sys, math, numpy as np, bpy; sys.path.insert(0, '/home/claude/p40'); from soft import *
R = 10.0
# ---------------------------------------------------------------- noise
_r = np.random.default_rng(7); _P = _r.permutation(512); _P = np.concatenate([_P, _P, _P]); _G = nrm(_r.normal(size=(512, 3)))
def perlin(p):
    p = np.asarray(p, float); i = np.floor(p).astype(int); f = p - i; i &= 511; u = f * f * f * (f * (f * 6 - 15) + 10); o = np.zeros(len(p))
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                h = _P[_P[_P[(i[:, 0] + a) & 511] + ((i[:, 1] + b) & 511) & 1023] + ((i[:, 2] + c) & 511) & 1023] & 511; g = _G[h]; d = f - (a, b, c); w = (u[:, 0] if a else 1 - u[:, 0]) * (u[:, 1] if b else 1 - u[:, 1]) * (u[:, 2] if c else 1 - u[:, 2]); o += w * (g * d).sum(1)
    return o * 1.6
def fbm(p, o=5, g=.5, ridge=False):
    s = np.zeros(len(p)); a = 1.0; t = 0
    for k in range(o): n = perlin(p * 2 ** k + 17.3 * k); s += a * ((1 - 2 * np.abs(n)) if ridge else n); t += a; a *= g
    return s / t
def ico(n):
    """a ball made of even triangles -> points, faces"""
    t = (1 + 5 ** .5) / 2; v = np.array([(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)], float); f = np.array([(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]); v = nrm(v)
    for _ in range(n):
        e = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1); q, inv = np.unique(e, axis=0, return_inverse=True); inv = inv.ravel(); m = nrm(v[q[:, 0]] + v[q[:, 1]]); k = len(f); a, b, c = inv[:k] + len(v), inv[k:2 * k] + len(v), inv[2 * k:] + len(v); v = np.concatenate([v, m]); f = np.concatenate([np.stack([f[:, 0], a, c], 1), np.stack([f[:, 1], b, a], 1), np.stack([f[:, 2], c, b], 1), np.stack([a, b, c], 1)])
    return v, f
# ---------------------------------------------------------------- one mesh with a colour, roughness and glow for every point
def paint_mat(name, bump=(9., .35)):
    m = D.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; L = nt.links.new
    def at(n): a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = n; return a
    c = at('Col'); r = at('Rgh'); e = at('Emi'); L(c.outputs['Color'], b.inputs['Base Color']); L(r.outputs['Fac'], b.inputs['Roughness']); L(e.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.0; b.inputs['Specular IOR Level'].default_value = .3
    if bump: tc = nt.nodes.new('ShaderNodeTexCoord'); no = nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = bump[0]; no.inputs['Detail'].default_value = 5; bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump[1]; bp.inputs['Distance'].default_value = .06; L(tc.outputs['Object'], no.inputs['Vector']); L(no.outputs[0], bp.inputs['Height']); L(bp.outputs['Normal'], b.inputs['Normal'])
    return m
def mesh(name, v, f, m, col=None, rgh=None, emi=None, smooth=True, parent=None):
    me = D.meshes.new(name); f = np.asarray(f, np.int32); k = f.shape[1]; me.vertices.add(len(v)); me.loops.add(f.size); me.polygons.add(len(f)); me.vertices.foreach_set('co', np.asarray(v, np.float32).ravel()); me.loops.foreach_set('vertex_index', f.ravel()); me.polygons.foreach_set('loop_start', np.arange(0, f.size, k, dtype=np.int32)); me.polygons.foreach_set('use_smooth', np.full(len(f), smooth)); me.update(calc_edges=True)
    n = len(v)
    if col is not None: a = me.attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.concatenate([np.broadcast_to(col, (n, 3)), np.ones((n, 1))], 1).astype(np.float32).ravel())
    if emi is not None: a = me.attributes.new('Emi', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.concatenate([np.broadcast_to(emi, (n, 3)), np.ones((n, 1))], 1).astype(np.float32).ravel())
    if rgh is not None: a = me.attributes.new('Rgh', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.broadcast_to(rgh, (n,)).astype(np.float32).ravel())
    me.materials.append(m); o = D.objects.new(name, me); SCENE().objects.link(o); o.parent = parent; return o
class Bag:
    """collects many small shapes into one mesh"""
    def __init__(s): s.v, s.f, s.c, s.e, s.r, s.n = [], [], [], [], [], 0
    def add(s, v, f, c, e=(0, 0, 0), r=.7):
        v = np.asarray(v, float); s.v.append(v); s.f.append(np.asarray(f) + s.n); s.c.append(np.broadcast_to(np.asarray(c, float), (len(v), 3))); s.e.append(np.broadcast_to(np.asarray(e, float), (len(v), 3))); s.r.append(np.full(len(v), r)); s.n += len(v)
    def make(s, name, m, smooth=False, parent=None): return mesh(name, np.concatenate(s.v), np.concatenate(s.f), m, np.concatenate(s.c), np.concatenate(s.r), np.concatenate(s.e), smooth, parent) if s.v else None
def frame(d, spin=0.):
    """a place on the planet: x, y along the ground, z up"""
    z = nrm(d); a = np.array((0, 0, 1.)) if abs(z[2]) < .9 else np.array((1., 0, 0)); x = nrm(np.cross(a, z)); y = np.cross(z, x); c, s_ = math.cos(spin), math.sin(spin); return np.stack([c * x + s_ * y, -s_ * x + c * y, z], 1)
def tri(q): q = np.asarray(q); return np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
BOX = np.array([(x, y, z) for z in (0, 1) for y in (-.5, .5) for x in (-.5, .5)], float); BF = tri([(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)])
def boxsharp(): v = BOX[BF].reshape(-1, 3); return v, np.arange(len(v)).reshape(-1, 3)
def lathe(prof, n=10):
    """(radius, height) list -> turned shape"""
    p = np.asarray(prof, float); a = np.linspace(0, 2 * PI, n, endpoint=False); v = np.stack([p[:, 0, None] * np.cos(a), p[:, 0, None] * np.sin(a), np.broadcast_to(p[:, 1, None], (len(p), n))], -1).reshape(-1, 3); q = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(p) - 1) for j in range(n)]; return v, tri(q)
# ---------------------------------------------------------------- the lands
H = hexc
LANDS = ['jungle', 'city', 'ice', 'volcano', 'desert', 'castle', 'neon', 'sea', 'mesa', 'dead', 'meadow', 'mushroom', 'steel', 'snowpeaks']
def land(kind, p, e):
    """kind, points on the unit ball, distance from the border -> height, colour, roughness, glow"""
    n = fbm(p * 3.1, 5); m = fbm(p * 9 + 5, 4); q = np.clip(e / .055, 0, 1); q = q * q * (3 - 2 * q); G = np.zeros((len(p), 3)); mix = lambda a, b, t: np.asarray(H(a)) * (1 - np.clip(t, 0, 1)[:, None]) + np.asarray(H(b)) * np.clip(t, 0, 1)[:, None]; r = np.full(len(p), .85)
    if kind == 'jungle': h = .10 + .30 * n + .10 * m; c = mix('#0d4a16', '#3f9b2a', .5 + 1.6 * m)
    elif kind == 'city': h = .10 + .02 * m; c = mix('#3a3f4b', '#565c6b', .5 + m)
    elif kind == 'ice': h = .16 + .22 * n + .16 * fbm(p * 7, 4, ridge=True); c = mix('#7fc4e8', '#f4fbff', .45 + 1.5 * m); r[:] = .35
    elif kind == 'volcano': k = fbm(p * 6 + 3, 5, ridge=True); h = .06 + .25 * n + .16 * (k - .5); c = mix('#120d0e', '#3a2a28', .5 + m); g = np.clip((.36 - np.abs(k - .60) * 9), 0, 1) ** 1.5; G = g[:, None] * np.array((9.0, 1.7, .15)) * q[:, None]
    elif kind == 'desert': h = .10 + .10 * np.abs(np.sin(p[:, 0] * 22 + 5 * n)) + .10 * n; c = mix('#c98b3c', '#f2c877', .5 + 1.2 * m)
    elif kind == 'castle': h = .12 + .22 * n; c = mix('#3f7d2c', '#87b93f', .5 + 1.5 * m)
    elif kind == 'neon': h = .08 + .02 * m; c = mix('#1a1030', '#2c1a4d', .5 + m); r[:] = .3
    elif kind == 'sea': h = -.06 + .02 * m; c = mix('#0a3f86', '#1c86c9', .5 + 1.8 * m); r[:] = .12
    elif kind == 'mesa': k = np.round((.5 + n) * 6) / 6; h = .02 + .42 * (k - .3); c = mix('#9a3f1d', '#e2854a', .5 + .8 * np.sin(h * 90))
    elif kind == 'dead': h = .04 + .20 * n + .10 * m; c = mix('#1b1917', '#453c36', .5 + 1.3 * m)
    elif kind == 'meadow': h = .10 + .20 * n; c = mix('#5aa632', '#b7dc55', .5 + 1.5 * m)
    elif kind == 'mushroom': h = .10 + .22 * n; c = mix('#3a1f5c', '#8a4bb0', .5 + 1.5 * m)
    elif kind == 'steel': h = .10 + .10 * np.round(fbm(p * 12, 2) * 3) / 3; c = mix('#59646e', '#9fb0bb', .5 + m); r[:] = .3
    else: k = fbm(p * 5 + 9, 5, ridge=True); h = .10 + .95 * np.clip(k - .42, 0, 1) + .1 * n; c = mix('#4d5a66', '#ffffff', (h - .24) * 6)
    return h * q - .10 * (1 - q), c, r, G
class World:
    def __init__(s, lod=7, seed=4, thick=.24, things=1.0, order=None):
        rg = np.random.default_rng(seed); n = len(LANDS); i = np.arange(n) + .5; ph = np.arccos(1 - 2 * i / n); th = PI * (1 + 5 ** .5) * i; s.seeds = nrm(np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1) + rg.normal(0, .13, (n, 3))); s.kind = list(order or LANDS); s.mat = paint_mat('land'); s.thing = paint_mat('thing', None); s.ob = []; s.rg = rg
        v, f = ico(lod); wob = v + .055 * np.stack([fbm(v * 4 + 3 * k, 3) for k in range(3)], 1); d = wob @ s.seeds.T; o = np.argsort(-d, 1); own, sec = o[:, 0], o[:, 1]; s.v, s.f, s.own = v, f, own; s.edge = (np.take_along_axis(d, o[:, :1], 1) - np.take_along_axis(d, o[:, 1:2], 1))[:, 0]; fo = own[f]; s.h = np.zeros(len(v))
        for k in range(n):
            t = f[(fo == k).sum(1) >= 2]; idx = np.unique(t); new = np.full(len(v), -1); new[idx] = np.arange(len(idx)); t = new[t]; p = v[idx]; e = np.where(own[idx] == k, s.edge[idx], 0); h, c, r, g = land(s.kind[k], p, e); s.h[idx] = np.where(own[idx] == k, h, s.h[idx]); top = p * (R + h * R * .32)[:, None]; m = len(idx)
            ed = np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), 1); eo = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]); q, inv, cnt = np.unique(ed, axis=0, return_inverse=True, return_counts=True); b = eo[cnt[inv.ravel()] == 1]
            cen = nrm(s.seeds[k]); bot = p * (R * (1 - thick) + .035 * R * fbm(p * 8 + k, 3))[:, None]; bot = bot + (cen * R * (1 - thick) - bot) * .10; bi = np.unique(b); mp = np.full(m, -1); mp[bi] = np.arange(len(bi)); rows = 6; q_ = np.linspace(0, 1, rows)[:, None, None]; out_ = nrm(p[bi] - cen * (p[bi] @ cen)[:, None]); S_ = top[bi][None] * (1 - q_) + bot[bi][None] * q_; nz = np.stack([fbm(S_[r_] * .55 + 7 * k, 4) for r_ in range(rows)]); amp = np.sin(np.linspace(0, PI, rows))[:, None]; S_ = S_ + out_[None] * (nz * 1.1 * amp - .22 * amp)[..., None]; ns = len(bi); sf = []
            for r_ in range(rows - 1): a_, b_ = mp[b[:, 0]] + r_ * ns, mp[b[:, 1]] + r_ * ns; sf += [np.stack([b_, a_, a_ + ns], 1), np.stack([b_, a_ + ns, b_ + ns], 1)]
            V = np.concatenate([top, bot, S_.reshape(-1, 3)]); F = np.concatenate([t, t[:, ::-1] + m] + [x + 2 * m for x in sf]); sp_ = S_.reshape(-1, 3); srk = np.asarray(H('#4a372d')) * (1 + 1.1 * fbm(sp_ * 1.3, 3))[:, None]; scr = np.clip(1 - np.abs(fbm(sp_ * .55 + 3 * k, 4)) * 10, 0, 1)[:, None] ** 1.4; rock = np.asarray(H('#4a372d')) * (1 + 1.1 * fbm(p * 14, 3))[:, None]; C = np.concatenate([c, np.clip(rock, .01, 1)]); hot = np.array((.10, 2.6, .55)); cr = np.clip(1 - np.abs(fbm(p * 5 + 3 * k, 4)) * 11, 0, 1)[:, None] ** 1.5; E = np.concatenate([g, hot * (.02 + 1.5 * cr)]); near = np.clip(1 - e / .012, 0, 1)[:, None]; E[:m] += near * hot * 1.1; C = np.concatenate([C, np.clip(srk, .01, 1)]); E = np.concatenate([E, hot * (.03 + 1.9 * scr)])
            root = empty(f'piece{k}'); ob = mesh(f'land{k}', V, F, s.mat, C, np.concatenate([r, np.full(m + len(sp_), .9)]), E, True, root); bag = Bag(); s.grow(bag, k, things); th_ = bag.make(f'things{k}', s.thing, False, root); s.ob.append(root)
    def ground(s, d): """height of the land in this direction"""; i = np.argmax(s.v @ nrm(d)); return R + s.h[i] * R * .32
    def spots(s, k, n, inner=.05, seed=1):
        rg = np.random.default_rng(seed * 100 + k); i = np.where((s.own == k) & (s.edge > inner))[0]; i = rg.permutation(i)[:n]; return i, rg
    def grow(s, B, k, amt):
        kind = s.kind[k]
        def pl(i, v, spin=0., up=0.): d = s.v[i]; return np.asarray(v) @ frame(d, spin).T + d * (R + s.h[i] * R * .32 + up)
        bx, bf = boxsharp()
        if kind in ('city', 'neon', 'steel'):
            I, g = s.spots(k, int((330 if kind != 'steel' else 120) * amt), .03); cen = s.seeds[k]
            for i in I:
                near = np.clip((s.v[i] @ cen - .86) / .14, 0, 1); hh = (.22 + 1.75 * near ** 2 * g.uniform(.5, 1.1) + g.uniform(0, .25)); w = g.uniform(.13, .24); v = bx * (w, w * g.uniform(.8, 1.2), hh);
                if kind == 'city': c = np.asarray(H('#7d8797')) * g.uniform(.55, 1.15); B.add(pl(i, v), bf, c, r=.4)
                elif kind == 'neon': c = np.asarray(H('#241640')); B.add(pl(i, v), bf, c, r=.25)
                else: c = np.asarray(H('#8fa2b0')) * g.uniform(.6, 1.1); B.add(pl(i, v * (1, 1, .45)), bf, c, r=.3)
                nw = int(hh / .11)
                for z in range(nw):
                    if g.random() < (.55 if kind == 'city' else .35): col = ((5.0, 3.2, 1.2) if kind == 'city' else ((6, .5, 4.2), (.4, 3.8, 6), (4.2, 1.0, 6))[g.integers(3)]) if kind != 'steel' else (.4, 2.2, 3.5); q = bx * (w * 1.04, w * g.uniform(.5, 1.25), .035) + (0, 0, .05 + z * .11); B.add(pl(i, q), bf, (.05, .05, .05), np.array(col) * g.uniform(.4, 1.0), .5)
        elif kind == 'jungle':
            I, g = s.spots(k, int(900 * amt), .035); vv, ff = lathe([(0, 0), (.03, 0), (.03, .12), (.17, .12), (.12, .24), (.15, .24), (.02, .46), (0, .46)], 6)
            for i in I: a = g.uniform(.6, 1.5); B.add(pl(i, vv * a, g.uniform(0, 6)), ff, np.asarray(H('#1f7a26')) * g.uniform(.5, 1.5) * (1, 1, .8), r=.8)
        elif kind == 'ice':
            I, g = s.spots(k, int(110 * amt), .05); vv, ff = lathe([(.0, 0), (.16, 0), (.13, .35), (0, .95)], 5)
            for i in I: a = g.uniform(.3, 1.35); t = rx(g.uniform(-.35, .35)) @ ry(g.uniform(-.35, .35)); B.add(pl(i, vv * a @ t.T, g.uniform(0, 6)), ff, np.asarray(H('#bfe9ff')) * g.uniform(.8, 1.05), (.02, .10, .16), .12)
        elif kind == 'volcano':
            i = int(np.argmax(s.v @ s.seeds[k])); vv, ff = lathe([(2.3, -.2), (1.7, .35), (1.05, 1.15), (.62, 1.95), (.50, 2.05), (.40, 1.85), (0, 1.80)], 26); nz = 1 + .16 * fbm(vv * 1.7, 4); vv = vv * np.stack([nz, nz, np.ones_like(nz)], 1); e = np.zeros((len(vv), 3)); e[vv[:, 2] < 0] = 0; e[-52:] = (14, 3.2, .3); B.add(pl(i, vv), ff, np.asarray(H('#2a1d1b')), e, .9)
        elif kind == 'desert':
            I, g = s.spots(k, 60, .11); vv, ff = lathe([(1, 0), (0, 1.02)], 4); done = []
            for i in I:
                if all(s.v[i] @ s.v[j] < .985 for j in done): done.append(i); a = (1.35, .95, .7, .55)[min(3, len(done) - 1)]; B.add(pl(i, vv * a, .6, -.05), ff, H('#e0b25f'), r=.8)
                if len(done) > 3: break
        elif kind in ('castle', 'meadow'):
            I, g = s.spots(k, int(300 * amt), .04, 3); tv, tf = lathe([(0, 0), (.03, 0), (.03, .1), (.13, .15), (.16, .26), (.10, .37), (0, .40)], 7); rv = np.array([(-.5, -.5, 0), (.5, -.5, 0), (.5, .5, 0), (-.5, .5, 0), (-.5, 0, .5), (.5, 0, .5)]); rf = np.array([(0, 1, 5), (0, 5, 4), (2, 3, 4), (2, 4, 5), (0, 4, 3), (1, 2, 5)])
            for i in I:
                if g.random() < .72: B.add(pl(i, tv * g.uniform(.6, 1.2), g.uniform(0, 6)), tf, np.asarray(H('#2f7d2a')) * g.uniform(.6, 1.5), r=.85)
                else: z = g.uniform(0, 6); B.add(pl(i, bx * (.26, .22, .18), z), bf, np.asarray(H('#f0e2c4')) * g.uniform(.75, 1.05), r=.8); B.add(pl(i, rv * (.32, .28, .30) + (0, 0, .18), z), rf, np.asarray(H('#b5432e')) * g.uniform(.6, 1.2), r=.7); B.add(pl(i, bx * (.05, .235, .06) + (0, 0, .07), z), bf, (.1, .05, .02), (5, 2.6, .7), .5)
            if kind == 'castle':
                i = int(np.argmax(s.v @ s.seeds[k])); st, ro = np.asarray(H('#b9b2a4')), np.asarray(H('#34508f')); tw = lambda r_, h_: lathe([(r_, -.2), (r_, h_), (r_ * 1.25, h_), (r_ * 1.25, h_ + .14), (r_ * .1, h_ + .14)], 12); co = lambda r_, h_, t_: lathe([(r_ * 1.35, h_), (0, h_ + t_)], 12)
                for x, y, r_, h_ in ((0, 0, .36, 2.1), (.72, .72, .2, 1.15), (-.72, .72, .2, 1.15), (.72, -.72, .2, 1.15), (-.72, -.72, .2, 1.15), (.38, 0, .16, 2.55)):
                    a, b = tw(r_, h_); B.add(pl(i, a + (x, y, 0)), b, st, r=.85); a, b = co(r_, h_ + .12, r_ * 2.9); B.add(pl(i, a + (x, y, 0)), b, ro, r=.5)
                for x, y, a_, b_ in ((0, .72, 1.44, .16), (0, -.72, 1.44, .16), (.72, 0, .16, 1.44), (-.72, 0, .16, 1.44)): B.add(pl(i, bx * (a_, b_, .75) + (x, y, 0)), bf, st * .9, r=.85)
                for z in range(5): B.add(pl(i, bx * (.1, .76, .13) + (0, 0, .5 + z * .34)), bf, (.1, .05, .02), (6, 3.2, .9), .5)
        elif kind == 'mushroom':
            I, g = s.spots(k, int(110 * amt), .05); vv, ff = lathe([(.05, 0), (.045, .30), (.23, .30), (.20, .42), (.10, .52), (0, .54)], 12)
            for i in I: a = g.uniform(.5, 2.0); e = np.zeros((len(vv), 3)); e[24:36] = np.array(((.2, 2.6, 2.2), (2.6, .5, 1.8))[g.integers(2)]) * .8; c = np.tile(np.asarray(H('#e9d9c8')), (len(vv), 1)); c[24:] = H(('#d8433a', '#4bd0c0', '#e07ad0')[g.integers(3)]); B.add(pl(i, vv * a, g.uniform(0, 6)), ff, c, e, .5)
        elif kind == 'dead':
            I, g = s.spots(k, int(140 * amt), .07); vv, ff = lathe([(.05, 0), (.03, .3), (0, .62)], 5)
            for i in I: t = rx(g.uniform(-.6, .6)) @ ry(g.uniform(-.6, .6)); B.add(pl(i, vv * g.uniform(.5, 1.3) @ t.T, 0), ff, np.asarray(H('#151210')), r=.95)
            for i in s.spots(k, int(420 * amt), .07, 5)[0]: w = .022; [B.add(pl(i, bx * (w, w, w) + (x, 0, .10)), bf, (.1, 0, 0), (12, .6, .2), .5) for x in (-.03, .03)]
        elif kind == 'mesa':
            I, g = s.spots(k, 80, .09); done = []
            for i in I:
                if all(s.v[i] @ s.v[j] < .988 for j in done):
                    done.append(i); a = g.uniform(.5, 1.0); pr = [(.62, -.2), (.55, .3), (.42, .34), (.40, .75), (.44, .78), (.41, 1.05), (0, 1.07)]; vv, ff = lathe(pr, 14); vv = vv * a; vv[:, :2] *= (1 + .25 * fbm(vv * 3 + i, 3))[:, None]; c = np.stack([np.asarray(H('#a8451f')) * (1 + .5 * math.sin(z * 14)) for z in vv[:, 2]]); B.add(pl(i, vv), ff, np.clip(c, 0, 1), r=.9)
                if len(done) > 6: break
        elif kind == 'sea':
            I, g = s.spots(k, 3, .10); vv, ff = lathe([(.5, -.12), (.36, .05), (.12, .13), (0, .14)], 12)
            for i in I: B.add(pl(i, vv * g.uniform(.6, 1.2)), ff, H('#ecd08c'), r=.9)
    def wall(s, k, h=1.5, t=.5, col='#6b5a4a'):
        """a huge stone wall round land k"""
        e = s.edge; on = np.where((s.own == k) & (e < .030) & (e > .012))[0]; c = s.seeds[k]; F = frame(c); xy = s.v[on] @ F; a = np.arctan2(xy[:, 1], xy[:, 0]); o = np.argsort(a); on, a = on[o], a[o]; B = Bag(); bx, bf = boxsharp(); g = np.random.default_rng(3); P = []
        for q in np.linspace(-PI, PI, 200, endpoint=False): j = np.argmin(np.abs(np.angle(np.exp(1j * (a - q))))); P.append(s.v[on[j]])
        P = np.array(P); P = nrm(sum(np.roll(P, z, 0) for z in range(-3, 4))); s.ring = P
        for i in range(len(P)):
            d = nrm(P[i] + P[(i + 1) % len(P)]); x = P[(i + 1) % len(P)] - P[i]; L_ = np.linalg.norm(x) * R; z = d; x = nrm(x - z * (x @ z)); y = np.cross(z, x); M = np.stack([x, y, z], 1); rows = 5
            for r_ in range(rows): hh = h / rows; q = bx * (L_ * 1.12 * g.uniform(.9, 1.06), t * g.uniform(.9, 1.15), hh * .97) + ((L_ * .5 if r_ % 2 else 0), g.uniform(-.02, .02), r_ * hh - .25); B.add(q @ M.T + d * (R - .05), bf, np.asarray(H(col)) * g.uniform(.6, 1.2), r=.9)
            if i % 2 == 0: B.add((bx * (L_ * .9, t * 1.05, .16) + (0, 0, h - .25)) @ M.T + d * (R - .05), bf, np.asarray(H(col)) * g.uniform(.6, 1.1), r=.9)
        return B.make('wall', s.thing, False, s.ob[k])
    def pose(s, u, far=2.4, spin=1.0, seed=2):
        """u = one number or one per piece. 1 = together"""
        g = np.random.default_rng(seed); u = np.broadcast_to(np.asarray(u, float), (len(s.ob),))
        for k, o in enumerate(s.ob): a = 1 - u[k]; ax = nrm(g.normal(size=3)); sp = g.uniform(.6, 1.6) * spin * a; c = nrm(s.seeds[k] + g.normal(0, .25, 3) * min(1, a * 2)); o.location = c * R * far * g.uniform(.7, 1.3) * a; o.rotation_mode = 'AXIS_ANGLE'; o.rotation_axis_angle = (sp, *ax)
def stars(n=2600, rad=900., seed=1, size=(.5, 1.7)):
    g = np.random.default_rng(seed); d = nrm(g.normal(size=(n, 3))); B = Bag(); v, f = np.array([(-1, 0, -.6), (1, 0, -.6), (0, 0, 1.0)]), np.array([(0, 1, 2)])
    for i in range(n): b = g.random() ** 5 * 5 + .25; c = np.array(((1, .85, .7), (.7, .85, 1), (1, 1, 1))[g.integers(3)]) * b; F = frame(d[i]); q = v[:, [0, 2, 1]] * g.uniform(*size); B.add(q @ F.T + d[i] * rad, f, (0, 0, 0), c, 1)
    return B.make('stars', paint_mat('star', None))
def nebula(S, a=(.004, .010, .022), b=(.02, .16, .10), c=(.10, .03, .20), seed=0., gain=1.0):
    """a dark sky with soft green and violet clouds"""
    nt = S.world.node_tree; N = nt.nodes.new; L = nt.links.new; bg = nt.nodes['Background']; tc = N('ShaderNodeTexCoord'); o = None
    def cloud(sc, off, lo, hi):
        mp = N('ShaderNodeMapping'); mp.inputs['Location'].default_value = (off + seed, off * .7, 1.3 * off); n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = 7; n.inputs['Roughness'].default_value = .62; n.inputs['Distortion'].default_value = .9; r = N('ShaderNodeMapRange'); r.inputs[1].default_value = lo; r.inputs[2].default_value = hi; r.interpolation_type = 'SMOOTHSTEP'; L(tc.outputs['Generated'], mp.inputs[0]); L(mp.outputs[0], n.inputs['Vector']); L(n.outputs[0], r.inputs[0]); return r.outputs[0]
    m1 = N('ShaderNodeMix'); m1.data_type = 'RGBA'; m1.inputs[6].default_value = (*a, 1); m1.inputs[7].default_value = (*b, 1); L(cloud(1.7, 3.1, .50, .82), m1.inputs[0]); m2 = N('ShaderNodeMix'); m2.data_type = 'RGBA'; m2.blend_type = 'ADD'; m2.inputs[7].default_value = (*c, 1); L(m1.outputs[2], m2.inputs[6]); L(cloud(1.25, 9.7, .52, .85), m2.inputs[0]); L(m2.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = gain
def air_shell(r, col, k=3.2, power=1.0, name='air'):
    """a thin shining skin of air: bright at the rim, nothing in the middle"""
    v, f = ico(5); m = D.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); L = nt.links.new; N = nt.nodes.new; o = N('ShaderNodeOutputMaterial'); mx = N('ShaderNodeMixShader'); tr = N('ShaderNodeBsdfTransparent'); em = N('ShaderNodeEmission'); em.inputs[0].default_value = (*col, 1); em.inputs[1].default_value = power; lw = N('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5; pw = N('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = k
    L(lw.outputs['Facing'], pw.inputs[0]); L(pw.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); L(mx.outputs[0], o.inputs[0]); ob = mesh(name, v * r, f, m); ob.visible_shadow = False; return ob
