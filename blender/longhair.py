# longhair.py - 23 Dec 2026: long black WET hair for the giant (p37): its mane, the ropes of hair that hang over the town, and one hero rope for close-ups.
#   import longhair as LH
#   mane = LH.Mane(points, normals, V=head_points, F=head_faces); mane.start(M_head); mane.step(T, M_head, wind, colliders)          # physics, once per film picture
#   field = LH.RopeField(points, top=190); field.pull(3, t0, 1.2); field.drag((30, 0, 0), t0); field.at(T, cam)
#   rope = LH.HeroRope((0, 8, 2.0)); rope.at(T, grips)
# The hot loops are in longhair.c. Everything is deterministic: same input, same hair.
import ctypes as C, hashlib, math, os, subprocess, time
os.environ.setdefault('OMP_WAIT_POLICY', 'PASSIVE'); os.environ.setdefault('GOMP_SPINCOUNT', '2000')          # other programs share the two cores: a waiting thread sleeps instead of spinning
import numpy as np
_d = os.path.dirname(os.path.abspath(__file__)); _so = _d + '/_longhair.so'
if not os.path.exists(_so) or os.path.getmtime(_so) < os.path.getmtime(_d + '/longhair.c'):
    _t = f'{_so}.{os.getpid()}'; subprocess.check_call(['gcc', '-O3', '-march=native', '-ffast-math', '-fopenmp', '-shared', '-fPIC', '-o', _t, _d + '/longhair.c', '-lm']); os.replace(_t, _so)
_L = C.CDLL(_so); fp = np.ctypeslib.ndpointer(np.float32, flags='C'); ip = np.ctypeslib.ndpointer(np.int32, flags='C'); f32 = lambda a: np.ascontiguousarray(a, np.float32); i32 = lambda a: np.ascontiguousarray(a, np.int32); f3 = C.c_float * 3
def _st(name, spec): return type(name, (C.Structure,), {'_fields_': [(q, (C.c_int if k == 'i' else C.c_float if k == 'f' else f3)) for k, names in spec for q in names.split()]})
Par = _st('Par', [('i', 'ns np sub it npin ncol nlink head style'), ('f', 'dt t'), ('3', 'g'), ('f', 'drag bend damp comp ground mug katt krep vis'), ('3', 'wind'), ('f', 'gust turb sc partk facey stickd vmax grip')])
GP = _st('GP', [('i', 'ng np nc m ncol'), ('f', 'sc rad rootlen'), ('3', 'cam'), ('f', 'px len smooth')])
_L.sim.argtypes = [C.POINTER(Par), fp, fp, fp, fp, fp, ip, fp, fp, fp, fp, ip, fp, ip, fp, fp, fp, fp, fp]; _L.deep.argtypes = [C.c_int, fp, C.c_int, fp, fp, ip, fp, fp]
_L.grow.argtypes = [C.POINTER(GP), fp, fp, fp, fp, fp, fp, ip, fp, fp, fp]
def nrm(a): a = np.asarray(a, float); return a / (np.linalg.norm(a, axis=-1, keepdims=True) + 1e-12)
def smo(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
I4 = np.eye(4)
# ---------------------------------------------------------------- things the hair cannot go through
def egg(c, r, M=None, R=None, mu=.25, mar=0.0, stick=0.0):
    """ball or egg: centre c, half sizes r (number or three), M = matrix it moves with (4x4, may contain a scale)"""
    r = np.full(3, r, float) if np.isscalar(r) else np.asarray(r, float); L = np.eye(4); L[:3, 3] = c; L[:3, :3] = np.eye(3) if R is None else R; return dict(k=0, q=[*r, 0], L=L, M=I4 if M is None else np.array(M, float), mu=mu, mar=mar, stick=stick, b=r.max() * 1.6 + 2)
def ball(c, r, M=None, **k): return egg(c, r, M, **k)
def capsule(a, b, ra, rb=None, M=None, mu=.25, mar=0.0):
    a, b = np.asarray(a, float), np.asarray(b, float); rb = ra if rb is None else rb; h = np.linalg.norm(b - a) / 2; z = nrm(b - a); x = nrm(np.cross(z, (0, 1, 0) if abs(z[1]) < .9 else (1, 0, 0))); L = np.eye(4); L[:3, 0], L[:3, 1], L[:3, 2], L[:3, 3] = x, np.cross(z, x), z, (a + b) / 2; return dict(k=1, q=[ra, rb, h, 0], L=L, M=I4 if M is None else np.array(M, float), mu=mu, mar=mar, stick=0.0, b=h + max(ra, rb) * 1.5 + 4)
def box(c, half, M=None, R=None, round=.15, mu=.4, mar=0.0):
    half = np.asarray(half, float); L = np.eye(4); L[:3, 3] = c; L[:3, :3] = np.eye(3) if R is None else R; return dict(k=2, q=[*half, round], L=L, M=I4 if M is None else np.array(M, float), mu=mu, mar=mar, stick=0.0, b=np.linalg.norm(half) + 4)
TMP = '/dev/shm/p37/hair_cache'
class Grid:
    """distance to a real mesh (the head) in its own space: .d[x][y][z] < 0 inside. Kept in TMP, so the same head costs nothing the second time"""
    def __init__(s, V, F, h=.12, pad=1.0, band=.75, keep=True):
        V = np.asarray(V, np.float32); F = np.asarray(F, np.int32); f = f"{TMP}/grid_{hashlib.md5(V.tobytes() + F.tobytes() + str((h, pad, band, 2)).encode()).hexdigest()[:16]}.npz"
        if keep and os.path.exists(f): q = np.load(f); s.o, s.h, s.d = q['o'], float(q['h']), q['d'].astype(np.float32); s.n = np.array(s.d.shape); return
        from scipy.spatial import cKDTree; from scipy import ndimage as nd
        T = np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]]) if F.shape[1] == 4 else F; fn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); N = nrm(np.stack([np.bincount(T.ravel(), np.repeat(fn[:, i], 3), len(V)) for i in range(3)], 1)); used = np.unique(T); P, N = V[used].astype(float), N[used]; tree = cKDTree(P)
        def signed(G, wk=2): dd, ii = tree.query(G, workers=wk); w = G - P[ii]; pl = (w * N[ii]).sum(1); sg = np.where(pl < 0, -1.0, 1.0); near = np.clip((dd - h * .6) / (h * 1.2), 0, 1); return np.where(dd < h * 1.8, pl * (1 - near) + sg * dd * near, sg * dd)
        s.o = P.min(0) - pad; s.h = h; k = 5; nc = np.ceil((P.max(0) + pad - s.o) / (h * k)).astype(int) + 1; s.n = (nc - 1) * k + 1; ax = lambda n, st: np.stack(np.meshgrid(*[s.o[i] + st * np.arange(n[i]) for i in range(3)], indexing='ij'), -1).reshape(-1, 3)
        c = signed(ax(nc, h * k)).reshape(nc); d = nd.zoom(c, s.n / nc, order=1, mode='nearest', grid_mode=False); q = np.abs(d) < band + h * k * .9; G = np.argwhere(q); d[q] = signed(s.o + G * h)                      # exact near the skin, rough far away
        lab, _ = nd.label(d > h * .35); d = np.where((d > 0) & (lab != lab[0, 0, 0]), -np.abs(d) * .5 - .01, d); s.d = nd.gaussian_filter(d, .5).astype(np.float32)    # closed holes (nose, mouth) count as inside
        if keep: os.makedirs(TMP, exist_ok=True); np.savez(f + f'.{os.getpid()}.npz', o=s.o, h=h, d=s.d.astype(np.float16)); os.replace(f + f'.{os.getpid()}.npz', f); s.d = s.d.astype(np.float16).astype(np.float32)
    def closed(s, r=.7):
        """the same head with its hollows filled (eye sockets, under the nose, behind the ears): heavy locks span over them and never get caught"""
        from scipy import ndimage as nd
        g = object.__new__(Grid); g.o, g.h, g.n = s.o, s.h, s.n; pad = int(np.ceil(r / s.h)) + 2; d = np.pad(s.d, pad, mode='edge'); e = nd.distance_transform_edt(d < r) * s.h; c = e >= r + s.h * .5; q = (nd.distance_transform_edt(~c) - nd.distance_transform_edt(c)) * s.h; q = nd.gaussian_filter(q, 1.1)[pad:-pad, pad:-pad, pad:-pad]; g.d = np.minimum(s.d, q + .02).astype(np.float32); return g
    def at(s, p): from scipy.ndimage import map_coordinates; return map_coordinates(s.d, ((np.asarray(p, float) - s.o) / s.h).reshape(-1, 3).T, order=1, mode='nearest').reshape(np.shape(p)[:-1])
def mesh_of(o):
    """points and triangles of a Blender mesh object, in its own space (for the real, wrinkled skin of the giant: V, F = mesh_of(face.o))"""
    me = o.data; me.calc_loop_triangles(); V = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', V); F = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', F); return V.reshape(-1, 3), F.reshape(-1, 3)
def grid_col(i, g, M, mu=.25, mar=0.0, stick=0.0): return dict(k=3, q=[i, 0, 0, 0], L=I4, M=np.array(M, float), mu=mu, mar=mar, stick=stick, b=float(np.linalg.norm(np.maximum(np.abs(g.o), np.abs(g.o + g.h * (g.n - 1))))) + .1, g=g)
def pack(now, before=None):
    """collider list -> the table the C code reads. A collider that moves needs its place at the last picture: before = the list of the last picture (same order)"""
    n = len(now); T = np.zeros((n, 40), np.float32); G = [c['g'] for c in now if c['k'] == 3]; gi, gf, S, off, gn = [], [], [], 0, 0
    for i, c in enumerate(now):
        p = before[i] if before is not None and i < len(before) else c; T[i, :4] = c['k'], c['mu'], c['mar'], c['stick']; T[i, 4:8] = c['q']; T[i, 8:20] = (p['M'] @ p['L'])[:3].ravel(); T[i, 20:32] = (c['M'] @ c['L'])[:3].ravel(); T[i, 32] = c['b']; T[i, 33] = c.get('who', 0)
        if c['k'] == 3: T[i, 4] = gn; gn += 1
    for g in G: gi.append([off, *g.n]); gf.append([*g.o, g.h]); S.append(g.d.ravel()); off += g.d.size
    return T, (S[0] if len(S) == 1 else np.concatenate(S) if S else np.zeros(1, np.float32)), i32(gi or [[0, 0, 0, 0]]), f32(gf or [[0, 0, 0, 1]])
def depth(P, cols):
    """smallest distance of every point to the colliders (< 0 = inside)"""
    T, S, gi, gf = pack(cols); P = f32(np.reshape(P, (-1, 3))); D = np.empty(len(P), np.float32); _L.deep(len(P), P, len(cols), T, S, gi, gf, D); return D
def head_egg(M=None, **k): return egg((0, .7, 1.9), (3.4, 4.3, 3.6), M, **k)
def egg_scalp(n=16000, seed=1):
    """points and normals of the hairy part of a plain egg-shaped head, until the real head is there"""
    r = np.random.default_rng(seed); u = nrm(r.normal(0, 1, (n * 5, 3))); R = np.array([3.4, 4.3, 3.6]); w = np.linalg.norm(u * np.array([R[1] * R[2], R[0] * R[2], R[0] * R[1]]), axis=1); u = u[r.random(len(u)) < w / w.max()]; P = u * R + (0, .7, 1.9); N = nrm(u / R); q = hairline(P) > 0; return P[q][:n], N[q][:n]
def hairline(P):
    """> 0 where hair grows (head units): forehead free, in front of the ears free, down to the neck behind"""
    x, y, z = np.asarray(P, float).T; f = smo(-3.6, 1.6, y); return z - (3.45 - .10 * x ** 2 * (1 - f) + (-.55 - 3.45) * f)
def fps(P, k, seed=0):
    """k points of P that are spread evenly"""
    P = np.asarray(P, np.float32); r = np.random.default_rng(seed); i = int(r.integers(len(P))); out = [i]; d = ((P - P[i]) ** 2).sum(1)
    for _ in range(min(k, len(P)) - 1): i = int(d.argmax()); out.append(i); np.minimum(d, ((P - P[i]) ** 2).sum(1), out=d)
    return np.array(out)
# ---------------------------------------------------------------- the one look for all wet hair
MOON = np.array([-.35, .80, .48]) / np.linalg.norm([-.35, .80, .48]); MOONC = (.62, .76, 1.0)
_M = {}
def hair_mat(name='wethair', sharp=.10, soft=.30, mix=.55, col=(.006, .008, .014)):
    """black wet hair: a thin sharp line of light (the water) over a softer one (the hair itself)"""
    import bpy
    if name in _M and name in bpy.data.materials: return _M[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF']); L = nt.links.new
    def hair(r, rr, c):
        h = nt.nodes.new('ShaderNodeBsdfHairPrincipled'); h.model = 'CHIANG'; h.parametrization = 'COLOR'; I = h.inputs; I['Color'].default_value = (*c, 1); I['Roughness'].default_value = r; I['Radial Roughness'].default_value = rr; I['Coat'].default_value = 0; I['IOR'].default_value = 1.55; I['Offset'].default_value = math.radians(2); I['Random Roughness'].default_value = .25; return h
    a, b = hair(sharp, .25, col), hair(soft, .35, col); mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = mix; L(b.outputs[0], mx.inputs[1]); L(a.outputs[0], mx.inputs[2]); L(mx.outputs[0], nt.nodes['Material Output'].inputs['Surface']); _M[name] = m; return m
class Strands:
    """a Blender hair object whose curves all move every picture"""
    def __init__(s, name, sizes, m, parent=None):
        import bpy
        s.n = int(np.sum(sizes)); hc = s.hc = bpy.data.hair_curves.new(name); hc.add_curves([int(q) for q in sizes]); hc.materials.append(m); s.o = bpy.data.objects.new(name, hc); bpy.context.scene.collection.objects.link(s.o); s.o.parent = parent; s.r = hc.attributes.new('radius', 'FLOAT', 'POINT') if 'radius' not in hc.attributes else hc.attributes['radius']
    def set(s, P, R):
        s.hc.attributes['position'].data.foreach_set('vector', np.ravel(P)); s.hc.attributes['radius'].data.foreach_set('value', np.ravel(R)); s.hc.points[0].position = s.hc.points[0].position; s.hc.update_tag()
    def show(s, on): s.o.hide_render = s.o.hide_viewport = not on
# ---------------------------------------------------------------- the mane
KS = 28
# wet strands that lie on the face: (x, z) seen from the front in head units, on the skin; side -1 (the viewer's left) is the covered eye. kind, way, length
FACE = [
    ('heavy', [(-.10, 3.05), (-.42, 2.2), (-.86, 1.25), (-1.16, .35), (-1.28, -.7), (-1.22, -1.9), (-1.05, -3.2), (-.90, -4.5), (-.80, -5.9), (-.84, -7.2)], 27),
    ('heavy', [(.62, 3.1), (.30, 2.35), (-.28, 1.55), (-.92, .72), (-1.62, -.35), (-2.05, -1.55), (-1.85, -3.0), (-1.45, -4.6), (-1.3, -6.4)], 29),
    ('mid', [(-.95, 3.0), (-1.32, 1.9), (-1.45, .85), (-1.02, -.35), (-.74, -1.6), (-.70, -2.9), (-.40, -4.15), (-.22, -5.3), (-.36, -7.0)], 24),
    ('heavy', [(.42, 3.1), (.98, 2.35), (1.70, 1.45), (2.18, .45), (2.30, -.75), (2.02, -2.0), (1.55, -3.4), (1.18, -4.9), (1.10, -6.6)], 28),
    ('mid', [(1.35, 2.9), (1.95, 1.7), (2.05, .55), (1.93, -.55), (2.20, -1.6), (1.75, -2.9), (1.38, -4.3), (1.45, -6.0)], 25),
    ('thin', [(.16, 3.05), (.52, 1.95), (.78, .95), (.60, .05), (.46, -1.0), (.80, -2.2), (1.02, -3.4), (.72, -4.5), (.62, -5.9)], 20),
    ('thin', [(1.05, 3.0), (1.18, 1.8), (1.66, .65), (1.72, -.45), (1.52, -1.5), (1.70, -2.7), (1.30, -4.0), (.95, -5.4)], 18),
    ('thin', [(-.55, 3.05), (-.18, 2.1), (-.30, 1.1), (-.62, .2), (-.52, -.9), (-.72, -2.2), (-1.0, -3.6), (-.62, -4.9), (-.55, -6.3)], 19)]
KIND = dict(heavy=(6, 30, .17), mid=(3, 22, .10), thin=(1, 13, .03), wisp=(1, 6, .015))        # strings, hairs in a string, width of the lock
def spline(p, n):
    """smooth line through points -> n points at equal distances, length"""
    p = np.asarray(p, float); q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); o = []
    for i in range(len(p) - 1): t = np.linspace(0, 1, 40, endpoint=False)[:, None]; a, b, c, d = q[i:i + 4]; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    o = np.vstack(o + [p[-1:]]); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(o, axis=0), axis=1))]; u = np.linspace(0, l[-1], n); return np.stack([np.interp(u, l, o[:, k]) for k in range(o.shape[1])], 1), l[-1]
class Mane:
    """the giant's hair. scalp points and normals, V, F = the real head mesh (all in head space). part 0..1: 0 = the face is nearly closed by hair, .5 = one eye looks out, 1 = open.
    cover -1 / +1 = which eye is hidden (seen from the front: -1 = left), 0 = no strands stuck on the face"""
    EARS = [((-3.12, .55, -1.75), (.62, 1.25, 1.75)), ((3.12, .55, -1.75), (.62, 1.25, 1.75))]
    def __init__(s, scalp_points, scalp_normals, V=None, F=None, hairs=32000, guides=560, pts=56, m=42, length=(25, 30), part=.5, cover=-1, rad=.0085, strings=2600, seed=4, scale=8.0, mat=None, name='mane', core=True):
        from scipy.spatial import cKDTree
        t0 = time.time(); r = np.random.default_rng(seed); P = np.asarray(scalp_points, float); N = nrm(scalp_normals); s.name, s.sc, s.part, s.seed, s.cover, s.mat, s.rad, s.m, s.np = name, scale, part, seed, cover, mat, rad, m, pts; s.grid = Grid(V, F) if V is not None else None
        for c, q in s.EARS if s.grid is not None else []: P, N = (lambda k: (P[k], N[k]))(np.linalg.norm((P - c) / q, axis=1) > 1.0); g = s.grid; X_ = np.stack(np.meshgrid(*[g.o[i] + g.h * np.arange(g.n[i]) for i in range(3)], indexing='ij'), -1); u = (X_ - c) / q; k0 = np.linalg.norm(u, axis=-1) + 1e-6; g.d = np.minimum(g.d, (k0 * (k0 - 1) / (np.linalg.norm(u / q, axis=-1) + 1e-6)).astype(np.float32))
        s.hull = s.grid.closed() if s.grid is not None else None
        # ---- three levels: locks (moved by physics), strings (wet bundles), single hairs. The parting is a crooked line, a little to the side of the free eye
        off = -.32 * cover; line = lambda y: off * smo(1.5, -2.5, y) + .10 * np.sin(y * 1.9 + .6) + .05 * np.sin(y * 4.7); sd = np.where(P[:, 0] < line(P[:, 1]), -1.0, 1.0); s.gap = lambda p: np.abs(p[:, 0] - line(p[:, 1])) + 3 * smo(.8, 2.5, p[:, 1])
        far = lambda p, q: p + np.stack([q * 50.0, 0 * q, 0 * q], 1)                          # left and right hair never mix
        q = r.permutation(len(P)); gi, si = q[fps(P[q], guides, seed)], q[fps(P[q], strings, seed + 1)]; s.g0 = g0 = guides; R0, N0, S0 = P[gi], N[gi], sd[gi]; tg = cKDTree(far(R0, S0)); ts = cKDTree(far(P[si], sd[si])); _, sg = tg.query(far(P[si], sd[si])); top = np.clip((R0[:, 2] - P[:, 2].min()) / np.ptp(P[:, 2]), 0, 1)
        # ---- clusters: some locks stick together, there are gaps between the clusters, every cluster is combed a little differently (so they cross)
        nc = guides // 4; ci = fps(far(R0, S0), nc, seed + 2); _, clu = cKDTree(far(R0, S0)[ci]).query(far(R0, S0)); lo, hi = length; ln = lo + (hi - lo) * np.clip(.75 * r.random(nc)[clu] + .25 * r.random(guides), 0, 1); y = R0[:, 1]; back, fr = smo(.9, 3.0, y), smo(-.4, -2.6, y)
        a = r.uniform(.25, 1.15, nc)[clu] * (1 - .92 * back) * (1 - .45 * fr) + .10 * r.normal(0, 1, nc)[clu] * back; D = np.stack([S0 * a, -.45 * fr + .9 * back, np.full(guides, -.85)], 1); D = nrm(D - N0 * (D * N0).sum(1)[:, None]); an = (r.normal(0, .26, nc)[clu] + r.normal(0, .07, guides))[:, None]; D = nrm(D * np.cos(an) + np.cross(N0, D) * np.sin(an) + N0 * .08)
        k = 6; dd, jj = tg.query(far(R0, S0), k + 1); jj, dd = jj[:, 1:], dd[:, 1:]; same = clu[jj] == clu[:, None]; LK = np.where(dd > 20, -1, jj); LD = np.stack([np.where(same, .10, .22), np.where(same, .17, 1.3), np.where(same, 1.0, .05)], 2) * [scale, scale, 1]
        # ---- strands that lie on the face come after the normal locks
        sp = s._face(P, N, r) if cover and s.grid is not None else []; e = len(sp); s.ng = ng = guides + e
        s.root = np.vstack([R0] + [q['p'][:1] for q in sp]); s.nor = np.vstack([N0] + [q['n'][None] for q in sp]); s.side = np.r_[S0, [q['side'] for q in sp]]; s.len = np.r_[ln, [q['len'] for q in sp]]; s.dir = np.vstack([D] + [nrm(q['p'][1:2] - q['p'][:1]) for q in sp]); s.LK = i32(np.vstack([LK, np.full((e, k), -1)])); s.LD = f32(np.concatenate([LD, np.ones((e, k, 3))]))
        s.cw = np.r_[r.random(nc)[clu] * .8 + .2 * r.random(guides), np.full(e, -1.0)]        # place of each lock inside its curtain, -1 = the gap does not move it
        # ---- points along a lock: closer together near the head
        a = np.linspace(0, 1, pts); a = .55 * a + .45 * a ** 1.55; d = np.diff(a); s.L = np.zeros((ng, pts), np.float32); s.L[:, :-1] = d[None] * s.len[:, None] * scale; s.W = np.ones((ng, pts), np.float32); s.W[:, 1:] = 1 / np.maximum(.2, np.r_[d, d[-1:]][1:] * pts)[None]; s.W[:, :2] = 0; s.AL = np.full((ng, pts), 2e-6, np.float32); s.arc = arc = np.cumsum(np.c_[np.zeros(ng), s.L[:, :-1]], 1) / scale
        s.MG = (.05 + (.03 + .15 * np.r_[top, np.zeros(e)][:, None] ** 1.4 + .08 * r.random((ng, 1))) * smo(.2, 3.4, arc)) * scale; s.GT, s.GW = np.zeros((ng, pts, 3), np.float32), np.zeros((ng, pts), np.float32)
        for i, q in enumerate(sp):
            j = g0 + i; f = arc[j] / q['way']; u = np.minimum(f, 1) * (len(q['p']) - 1); at = lambda y: np.interp(u, np.arange(len(q['p'])), y); s.GT[j] = np.stack([at(q['p'][:, c]) for c in range(3)], 1); s.GW[j] = (14 + 110 * at(q['touch'])) * np.where(f < 1, 1 - smo(q['hold'], 1.0, f), 0); s.MG[j] = (q['off'] - .02) * scale
        s.MG = f32(s.MG); s.PI = i32(np.stack([np.arange(ng) * pts, np.arange(ng) * pts + 1], 1).ravel())
        s._hairs(r, P, N, sd, hairs, strings, sg, si, tg, ts, top, clu, nc, sp, far, core)
        tt = np.linspace(0, 1, m); s.tt = f32(.62 * tt + .38 * tt ** 1.7); s.hP = np.empty((s.nc, m, 3), np.float32); s.hR = np.empty((s.nc, m), np.float32); s.hair = None; s.X = s.V = None; s.gr = np.array([0, 0, -62.0]); s.took = {}
        s.par = dict(drag=.55, bend=.10, damp=.10, mug=.5, katt=7.0, krep=14.0, vis=2.2, gust=.5, turb=2.0, stickd=5.5, grip=1.2, sub=14, it=2, ground=0.0); print(f'mane: {guides} locks + {e} on the face, {s.strings} strings, {hairs} hairs, {time.time() - t0:.1f}s', flush=True)
    def _hairs(s, r, P, N, sd, hairs, strings, sg, si, tg, ts, top, clu, nc, sp, far, core):
        """the table of the single hairs: each one knows its root, its string and its lock (columns: see grow() in longhair.c)"""
        g0, e = s.g0, len(sp); T0 = s.dir; Nn = nrm(s.nor - T0 * (s.nor * T0).sum(1)[:, None]); Bn = np.cross(T0, Nn); disc = lambda k, pw=.5: (lambda a, q: np.stack([np.cos(a) * q, np.sin(a) * q], 1))(r.random(k) * 2 * np.pi, r.random(k) ** pw)
        st_g, st_p = sg, P[si]; melt = np.where(r.random(strings) < .5, r.uniform(.6, .97, strings), r.uniform(0, .45, strings)); srad = r.uniform(.020, .052, strings); wav = r.uniform(.03, .13, strings) * np.where(r.random(strings) < .14, 2.2, 1); lrad = np.r_[r.uniform(.12, .27, g0), [q['w'] for q in sp]]; lwav = np.r_[r.uniform(.10, .42, nc)[clu], np.zeros(e)]
        dense = 1 + 2.6 * np.exp(-(s.gap(P) / .45) ** 2) + 1.2 * smo(-2.0, -3.1, P[:, 1]); c = r.choice(len(P), hairs, p=dense / dense.sum()); j = r.normal(0, .05, (hairs, 3)); hp = P[c] + j - N[c] * (j * N[c]).sum(1)[:, None]; hs = sd[c]; _, st = ts.query(far(hp, hs))
        for i, q in enumerate(sp):
            k, nh, _ = KIND[q['kind']]; b = len(st_g); st_g = np.r_[st_g, np.full(k, g0 + i)]; st_p = np.vstack([st_p, q['p'][0] + r.normal(0, .05, (k, 3))]); melt = np.r_[melt, r.uniform(.2, .9, k)]; srad = np.r_[srad, r.uniform(.022, .044, k) * (1 if k > 1 else .7)]; wav = np.r_[wav, r.uniform(.02, .06, k)]; h = b + np.repeat(np.arange(k), nh); st = np.r_[st, h]; hp = np.vstack([hp, st_p[h] + r.normal(0, .04, (len(h), 3))]); hs = np.r_[hs, np.full(len(h), q['side'])]
        ns, n = len(st_g), len(st); slen = 1 - .34 * r.random(ns) ** 1.5; tw = r.normal(0, .5, ns); spd = disc(ns, .55); g = st_g[st]; spec = g >= g0; topa = np.r_[top, np.full(e, -.1)]; K = np.zeros((n + (ns if core else 0), KS), np.float32)
        def common(q, g, st): q[:, 8:10] = spd[st]; q[:, 14] = st + 1; q[:, 18] = lrad[g]; q[:, 19] = melt[st]; q[:, 22] = wav[st]; q[:, 23] = tw[st]; q[:, 24] = lwav[g]; q[:, 25] = g
        def local(q, o, g): q[:, 5], q[:, 6], q[:, 7] = (o * T0[g]).sum(1), (o * Nn[g]).sum(1), (o * Bn[g]).sum(1)
        q = K[:n]; q[:, 0] = q[:, 1] = q[:, 2] = g; mix = s.root[g].copy(); e_ = np.nonzero(~spec)[0]; ge = g[e_]; _, nn = tg.query(far(hp[e_], hs[e_]), 4); o1 = np.where(nn[:, 0] == ge, nn[:, 1], nn[:, 0]); o2 = np.where((nn[:, 1] != ge) & (nn[:, 1] != o1), nn[:, 1], nn[:, 2]); near = lambda j: 1 / np.maximum(np.linalg.norm(hp[e_] - s.root[j], axis=1), .03) ** 2 * (np.abs(s.side[j] - hs[e_]) < 1); w = np.stack([near(ge), near(o1), near(o2)], 1); w /= w.sum(1)[:, None] + 1e-9
        q[e_, 1], q[e_, 2], q[e_, 3], q[e_, 4] = o1, o2, w[:, 1], w[:, 2]; mix[e_] = s.root[ge] * w[:, :1] + s.root[o1] * w[:, 1:2] + s.root[o2] * w[:, 2:]; local(q, hp - mix, g); common(q, g, st); q[:, 10:12] = disc(n); q[:, 12] = slen[st] * (1 - .18 * r.random(n) ** 2.0); l = r.random(n); q[:, 13] = np.where(l < .035, r.uniform(.25, 1.0, n), np.where(l < .16, r.uniform(.02, .10, n), 0)) * np.where(spec, .22, 1)
        q[:, 15] = np.arange(n); q[:, 16] = r.uniform(.75, 1.15, n) * np.where(q[:, 13] > .2, .75, 1); q[:, 17] = srad[st]; q[:, 21] = np.maximum(.012, .03 + .12 * topa[g]) * r.random(n) + .010
        if core: q = K[n:]; g = st_g; q[:, 0] = q[:, 1] = q[:, 2] = g; local(q, st_p - s.root[g], g); common(q, g, np.arange(ns)); q[:, 12] = slen * .96; q[:, 15] = n + np.arange(ns); q[:, 16] = srad * .60 / s.rad; q[:, 17] = srad; q[:, 20] = 1; q[:, 21] = np.maximum(.012, .02 + .05 * topa[g])
        s.K, s.nc, s.strings = K, len(K), ns
    def _skin(s, x, z, off):
        """y of the face at x, z, seen from the front, a little in front of the skin"""
        ys = np.arange(-6.2, 2.5, .04); d = s.grid.at(np.stack([np.repeat(x[:, None], len(ys), 1), np.repeat(ys[None], len(x), 0), np.repeat(z[:, None], len(ys), 1)], -1)) < off; return np.where(d.any(1), ys[np.argmax(d, 1)], np.nan)
    def _face(s, P, N, r):
        """the strands of FACE and some thin wisps, laid on the real skin; where the face is hollow they span over it like wet strings"""
        out = []; todo = [(k, [(-s.cover * x, z) for x, z in p], l) for k, p, l in FACE]; free = -s.cover * 1.27
        for i in range(15):                                                                   # single wisps wander over forehead, temple and cheek, never over the free eye
            x = r.uniform(-2.3, 2.3); z = 3.0 - .10 * x * x; p = [(x, z)]; d = r.uniform(-.5, .5) + .12 * x
            for _ in range(int(r.integers(3, 8))): d = .55 * d + r.normal(0, .42); x += d * .55; z -= r.uniform(.45, .85); p.append((float(np.clip(x, -2.3, 2.3)), z))
            todo.append(('wisp', [(a + (.55 if a > free else -.55) * math.exp(-((a - free) / .45) ** 2 - ((b + .67) / .75) ** 2), b) for a, b in p], None))
        for kind, p, l in todo:
            off = dict(heavy=.075, mid=.055, thin=.035, wisp=.022)[kind]; q, _ = spline(p, 90); y = s._skin(q[:, 0], q[:, 1], off); ok = ~np.isnan(y); y = np.interp(np.arange(90), np.arange(90)[ok], y[ok]); t = y.copy()
            for _ in range(700): t[1:-1] = np.minimum(y[1:-1], .5 * (t[:-2] + t[2:]))         # pulled tight over the bumps of the face
            f, sag = dict(heavy=(.8, .16), mid=(.7, .22), thin=(.5, .30), wisp=(.1, .45))[kind]; yy = t + np.minimum((y - t) * (1 - f), sag); yy = np.convolve(np.pad(yy, 3, 'edge'), np.ones(7) / 7, 'valid'); yy = np.minimum(yy, y); p3 = np.stack([q[:, 0], yy, q[:, 1]], 1); touch = np.exp(-((y - yy) / .10) ** 2); l3 = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p3, axis=0), axis=1))]; u = np.linspace(0, l3[-1], 90); p3 = np.stack([np.interp(u, l3, p3[:, c]) for c in range(3)], 1)
            j = np.linalg.norm(P - p3[0], axis=1).argmin(); out.append(dict(kind=kind, p=p3, n=N[j], way=l3[-1], touch=np.interp(u, l3, touch), off=off, w=KIND[kind][2], side=1.0 if p3[0, 0] > 0 else -1.0, len=l if l else l3[-1] * r.uniform(1.0, 1.25), hold=.72 if l else .97))
        return out
    # ---- physics
    def widths(s):
        """the gap in front of the face for every lock: eyes, mouth, below (head units), from part"""
        p = float(np.clip(s.part, 0, 1)); k = np.interp(p, (0, .5, 1), (.12, 1.0, 1.35)); own = s.side * (s.cover or 0) > 0; o = []
        for hid in (own, ~own): h = hid[:, None]; a = np.where(h, [.30, .72, .30], [2.30, 1.35, .60]); w = (a + (np.array([2.4, 1.7, 1.2]) - a) * smo(.55, 1, p)) * k * np.where(h, .72 + .75 * s.cw[:, None], .92 + .42 * s.cw[:, None]); w[s.cw < 0] = 0; o.append(w)
        return f32(np.c_[s.side, o[0], o[1], s.cw < 0])
    def head(s, M, hull=False):
        """collider list of the head: normal locks touch the head with filled hollows, the strands on the face touch the real skin"""
        if s.grid is None: return [head_egg(M, mu=.22, stick=1.0)]
        return [{**grid_col(0, s.hull, M, mu=.22, stick=1.0), 'who': 1}, {**grid_col(1, s.grid, M, mu=.3, stick=0), 'who': 2}] if hull else [grid_col(0, s.grid, M)]
    def pins(s, M): a = np.stack([s.root, s.root + s.dir * (s.L[:, :1] / s.sc)], 1).reshape(-1, 3); return f32(a @ M[:3, :3].T + M[:3, 3])
    def _sim(s, dt, T, M0, M1, wind, c0, c1, **k):
        q = {**s.par, **k}; tab, S, gi, gf = pack(s.head(M1, True) + list(c1), s.head(M0, True) + list(c0)); A, B = s.pins(M0), s.pins(M1)
        p = Par(ns=s.ng, np=s.np, sub=q['sub'], it=q['it'], npin=len(s.PI), ncol=len(tab), nlink=s.LK.shape[1], head=0, style=1, dt=dt, t=T, g=f3(*[float(x) for x in q.get('g', s.gr)]), wind=f3(*[float(x) for x in wind]), sc=s.sc, partk=9.0, facey=-1.5, vmax=600.0, comp=0, **{a: q[a] for a in ('drag', 'bend', 'damp', 'ground', 'mug', 'katt', 'krep', 'vis', 'gust', 'turb', 'stickd', 'grip')})
        _L.sim(C.byref(p), s.X, s.V, s.L, s.W, s.AL, s.PI, A, B, tab, S, gi, gf, s.LK, s.LD, s.MG, s.widths(), s.GT, s.GW)
    def start(s, M_head, settle=3.0, wind=(0, 0, 0), colliders=(), T=0.0, **k):
        """lay the hair over the head, let it hang and come to rest"""
        t0 = time.time(); M = np.array(M_head, float); hd = s.head(M, True)[:1]; R, t = M[:3, :3], M[:3, 3]; x = s.root @ R.T + t; d = nrm(s.dir @ R.T); X = np.empty((s.ng, s.np, 3)); X[:, 0] = x; G = s.GT @ R.T + t; e = .02 * s.sc; rr = np.random.default_rng(s.seed + 9); o = s.root @ R.T; tu = np.arctan2(o[:, 1], o[:, 0]) + rr.normal(0, .5, s.ng); cu = rr.normal(0, 1, s.ng)
        for i in range(1, s.np):
            x = x + d * s.L[:, i - 1:i]; q = depth(x, hd); g = nrm(np.stack([depth(x + np.eye(3)[a] * e, hd) - q for a in range(3)], 1)); x = x + g * np.maximum(0, s.MG[:, i] - q)[:, None] * (np.abs(q) < 60)[:, None]; x = np.where(s.GW[:, i:i + 1] > 0, G[:, i], x); zg = s.par['ground'] + s.MG[:, i] * .3; low = x[:, 2] < zg; x[:, 2] = np.maximum(x[:, 2], zg); X[:, i] = x; d = nrm(x - X[:, i - 1]); d = nrm(d * .75 + np.array([0, 0, -.25])) if i > 2 else d
            if low.any(): tu += rr.normal(0, .35, s.ng) + .12 * cu; d[low] = np.stack([np.cos(tu), np.sin(tu), 0 * tu], 1)[low]
        s.X, s.V = f32(X), np.zeros((s.ng, s.np, 3), np.float32); n = int(round(settle * 24))
        for i in range(n): f = i / max(1, n); s._sim(1 / 24, T, M, M, wind, colliders, colliders, **{**dict(drag=4.0 * (1 - f) + s.par['drag'] * 1.5 * f, sub=10), **k})
        s.M, s.cols, s.T = M, list(colliders), T; s.took['start'] = time.time() - t0; return s
    def step(s, T, M_head, wind=(0, 0, 0), colliders=(), cam=None, px=0.0, draw=True, **k):
        """one film picture further (1/24 s)"""
        t0 = time.time(); M = np.array(M_head, float); colliders = list(colliders); old = s.cols if len(s.cols) == len(colliders) else colliders; s._sim(1 / 24, T, s.M, M, wind, old, colliders, **k); s.M, s.cols, s.T = M, colliders, T; s.took['sim'] = time.time() - t0
        if draw: s.draw(cam, px)
    # ---- the single hairs
    def draw(s, cam=None, px=0.0):
        """cam = place of the camera, px = smallest hair thickness: radius per unit of distance (half a pixel is best)"""
        t0 = time.time(); M = s.M; hd = s.head(M) + s.cols; tab, S, gi, gf = pack(hd); N = f32(s.nor @ (M[:3, :3].T / s.sc)); c = (0, 0, 0) if cam is None else [float(q) for q in cam]; p = GP(ng=s.ng, np=s.np, nc=s.nc, m=s.m, ncol=len(hd), sc=s.sc, rad=s.rad, rootlen=1.0, cam=f3(*c), px=px if cam is not None else 0, len=float(s.len[:s.g0].mean()), smooth=0); _L.grow(C.byref(p), s.X, N, s.K, s.tt, tab, S, gi, gf, s.hP, s.hR); s.took['grow'] = time.time() - t0
        if s.hair is None: s.mat = s.mat or hair_mat(); s.hair = Strands(s.name, [s.m] * s.nc, s.mat)
        t0 = time.time(); s.hair.set(s.hP, s.hR); s.took['blender'] = time.time() - t0
    def show(s, on): s.hair and s.hair.show(on)
