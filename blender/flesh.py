# flesh.py - 31 Dec 2026: THE FLESH MOM. A giant of soft human flesh, bigger than a house, that has made itself look like Mom: it wants to be her.
# Real human face and hands (MakeHuman, CC0), far too much skin, folds, veins, moles; curlers made of rolled up skin, a dry green mask, smeared lipstick, eyes that never blink.
#   import flesh as FL; G = FL.Head(3); G.set(T, open=.4, smile=1); G.look((x, y, z)); G.o.matrix_world = ...        it looks to -y, the eyes are at z = 0, chin about -6, 1 unit = a tenth of the head
import math, os, glob, numpy as np, bpy
from mathutils import Vector, Matrix
import colossus as CO, sculpt as SC, human as HU
D = bpy.data; PI = math.pi; S01 = CO.smooth01; bump = lambda q: np.exp(-q)
HU.FILES.update({os.path.basename(f)[:-7]: os.path.basename(f)[:-7] for f in glob.glob(HU.T_ + '*.target')})
two = lambda n, w: {f'l-{n}': w, f'r-{n}': w}
MOMFACE = {'caucasian-female-young': .55, 'caucasian-female-old': .45, 'universal-male-old-averagemuscle-maxweight': 1.7, 'head-fat-incr': 1.9, 'neck-double-incr': 1.9, 'neck-scale-horiz-incr': 1.4, 'head-scale-horiz-incr': 1.4, 'mouth-scale-horiz-incr': 1.7, 'chin-width-incr': .8, 'nose-scale-horiz-incr': .3, 'nose-scale-vert-decr': .9, 'mouth-lowerlip-volume-incr': 1.4, 'mouth-upperlip-volume-incr': 1.2, 'eyebrows-trans-up': 1.0, **two('eye-scale-incr', 1.0), **two('eye-height2-incr', 1.0), 'eyeL': .8, 'eyeR': .8}
REALMOM = {'caucasian-female-young': 0.37, 'caucasian-female-old': 0.63, 'universal-male-old-averagemuscle-maxweight': 0.66, 'head-fat-incr': 1.14, 'neck-double-incr': 1.44, 'neck-scale-horiz-incr': 1.08, 'head-scale-horiz-incr': 0.54, 'mouth-scale-horiz-incr': 1.42, 'chin-width-incr': 0.3, 'mouth-lowerlip-volume-incr': 0.4, 'mouth-upperlip-volume-incr': 0.3, 'eyebrows-trans-up': 0.76, 'l-eye-scale-incr': 0.62, 'r-eye-scale-incr': 0.62, 'l-eye-height2-incr': 0.82, 'r-eye-height2-incr': 0.82, 'eyeL': 0.76, 'eyeR': 0.76, 'universal-female-old-averagemuscle-maxweight': 0.36, 'forehead-scale-vert-incr': 0.2}     # nearly a real woman: that is what makes it creepy
FLESH = {'caucasian-female-old': 1.0, 'head-fat-incr': .35, 'neck-double-incr': 1.6, 'neck-scale-horiz-incr': 1.1, 'head-scale-horiz-incr': .5, 'mouth-scale-horiz-incr': 1.9, 'chin-width-incr': .4, 'mouth-lowerlip-volume-incr': .1, 'eyeL': .45, 'eyeR': .45, **two('cheek-inner-decr', 1.0), **two('eye-bag-height-incr', 1.0), **two('eye-bag-incr', 1.0)}
KEYS = dict(open=dict(mouth_open=1.0), smile=dict(smile=1.0, retract=.7), wide=dict(eyeL=1.0, eyeR=1.0, browL=.5, browR=.5), shutL=dict(shutL=1.0), shutR=dict(shutR=1.0), grin=dict(grin=1.0), part=dict(lips_part=1.0))
ROLLS = [1.0]; CW = [None]; CUTZ = [2.95]; CUTF = [None]; EYECOL = [('#b9c4c2', '#4d6470'), .030]; HS = 4.35; ATT = ('fib', 'wri', 'vein', 'ao', 'joint', 'mat', 'big', 'fine', 'mask')
def fold(s, p=.62): """round rolls with sharp creases between them, 0..1"""; return np.abs(np.sin(PI * s)) ** p
def flesh_shape(v, hang=0.0, sh=(1.0, 1.0, 1.0)):
    v = v.copy(); x, y, z = v[:, 0].copy(), v[:, 1].copy(), v[:, 2].copy(); f = S01((2.3 - z) / 6.0); x = x * (1 + .50 * f * sh[0]); y = .6 + (y - .6) * (1 + .20 * f * sh[0]); ax = np.abs(x); sg = np.sign(x); front = S01((-y - .3) / 2.2)
    d = bump(((ax - 3.7) / 1.7) ** 2 + ((z + 1.9) / 2.1) ** 2) * front; d = d * sh[1]; x += sg * .75 * d; y -= .95 * d; z -= 1.15 * d                                               # the cheeks hang down like bags
    d = bump((x / 2.6) ** 2 + ((z + 4.1) / 1.3) ** 2) * front * sh[2]; y -= .9 * d; z -= .5 * d                                                                                # a heavy chin
    if hang: ax = np.abs(x); d = bump(((ax - 1.75) / 1.25) ** 2 + ((z - 1.0) / .55) ** 2) * front * hang; y -= .60 * d; z -= .55 * d
    n = S01((-3.9 - z) / 2.0); r = np.hypot(x, y - .8) + 1e-6; want = 5.2 + .55 * np.clip(-3.9 - z, 0, 9); g = np.where(np.abs(x) < 9, np.maximum(0, want - r), 0) * n * S01((9 - np.abs(x)) / 3); x += x / r * g; y += (y - .8) / r * g   # no neck
    return np.stack([x, y, z], 1)
def big_eyes(v, c, kx=1.38, kz=1.62, near=.34):
    """the eyes of the human grow and move together; c = middle of the right eye (x > 0)"""
    v = v.copy()
    for sg in (-1, 1):
        q = v - c * np.array((sg, 1, 1)); r = np.sqrt((q[:, 0] / 1.15) ** 2 + (q[:, 2] / .95) ** 2 + (q[:, 1] / 2.2) ** 2); w = np.exp(-(r / 1.35) ** 4); w2 = np.exp(-(r / 2.1) ** 4); v[:, 0] += q[:, 0] * (kx - 1) * w - sg * near * w2; v[:, 1] += q[:, 1] * (kx - 1) * w; v[:, 2] += q[:, 2] * (kz - 1) * w
    return v
def _attr(d, A, rest):
    for i, nm in enumerate(ATT): d.attributes.new(nm, 'FLOAT', 'POINT').data.foreach_set('value', (A[:, i] if i < A.shape[1] else np.zeros(len(A))).astype(np.float32))
    d.attributes.new('rest', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', rest.astype(np.float32).ravel())
def quads(name, P, F, m, parent=None):
    d = D.meshes.new(name); n = len(P); d.vertices.add(n); d.vertices.foreach_set('co', P.astype(np.float32).ravel()); d.loops.add(F.size); d.loops.foreach_set('vertex_index', F.ravel().astype(np.int32)); d.polygons.add(len(F)); d.polygons.foreach_set('loop_start', np.arange(0, F.size, F.shape[1], dtype=np.int32)); d.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); d.update(calc_edges=True); d.materials.append(m); o = D.objects.new(name, d); bpy.context.scene.collection.objects.link(o); o.parent = parent; return o
def flesh_mat(name='flesh', s=1.0, a='#ccac9d', b='#a8796e', pale='#e4d2c4', red='#923d3a', vein='#4d4a6b', deep='#22090b', wet=.85, sss=.24, rad=.45, mask='#c3cbb6', mask2='#93a088', lips='#6d0d16', flake=1.7, ring='#5e2430', scalp='#140b09', fine=1.0, bs_=.42, ck_=1.0):
    """living skin: pink, blotchy, blue veins, red in the creases, wet, light goes into it"""
    m = D.materials.new(name); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes['Principled BSDF']; L = nt.links.new; lin = CO.lin
    def at(n, t='Fac'): q = nt.nodes.new('ShaderNodeAttribute'); q.attribute_name = n; return q.outputs[t]
    def mix(f, x, y):
        q = nt.nodes.new('ShaderNodeMix'); q.data_type = 'RGBA'; q.clamp_factor = True
        for i, z in ((6, x), (7, y)): (setattr(q.inputs[i], 'default_value', (*lin(z), 1)) if isinstance(z, str) else L(z, q.inputs[i]))
        L(f, q.inputs[0]); return q.outputs[2]
    def mr(x, a0, a1, b0=0.0, b1=1.0): q = nt.nodes.new('ShaderNodeMapRange'); L(x, q.inputs[0]); [setattr(q.inputs[i + 1], 'default_value', z) for i, z in enumerate((a0, a1, b0, b1))]; return q.outputs[0]
    def noise(sc, det=4, rough=.6): q = nt.nodes.new('ShaderNodeTexNoise'); L(at('rest', 'Vector'), q.inputs['Vector']); q.inputs['Scale'].default_value = sc * s; q.inputs['Detail'].default_value = det; q.inputs['Roughness'].default_value = rough; return q.outputs['Fac']
    def ma(op, x, y): q = nt.nodes.new('ShaderNodeMath'); q.operation = op; [(setattr(q.inputs[i], 'default_value', z) if isinstance(z, float) else L(z, q.inputs[i])) for i, z in enumerate((x, y))]; return q.outputs[0]
    def cells(sc_, lo, feat='DISTANCE_TO_EDGE'): vo = nt.nodes.new('ShaderNodeTexVoronoi'); L(at('rest', 'Vector'), vo.inputs['Vector']); vo.inputs['Scale'].default_value = sc_ * s; vo.feature = feat; return mr(vo.outputs['Distance'], 0, lo)
    n1, n2, n3 = noise(.55, 5, .62), noise(2.3, 4, .6), noise(7.0, 3, .6); c = mix(mr(n1, .36, .64), a, b); c = mix(mr(n2, .50, .74, 0, .60), c, pale); c = mix(mr(n3, .55, .80, 0, .45), c, red); c = mix(mr(at('joint'), .15, 1.0, 0, .85), c, ring); c = mix(mr(at('vein'), .12, .85, 0, .50), c, vein); c = mix(mr(at('fib'), -.3, .3, 0, .22), c, pale)
    mo = cells(.62, .055, 'F1'); c = mix(mr(mo, .75, 1.0, .72, 0), c, '#4a241c')                                                                                         # moles
    ck = ma('MULTIPLY', mr(cells(.95, .018), .0, 1.0), mr(cells(2.6, .020), -.35, .6)); pn = noise(1.15, 6, .68); mk = ma('MULTIPLY', ma('MULTIPLY', mr(ma('ADD', at('mask'), ma('MULTIPLY', ma('SUBTRACT', pn, .52), flake)), .42, .47), ck), mr(at('mask'), .02, .12)); c = mix(ma('MULTIPLY', mk, .96), c, mix(mr(n3, .35, .70), mask, mask2))      # the green mask, dry and cracked
    lp = ma('MULTIPLY', mr(ma('ADD', at('mat'), ma('MULTIPLY', ma('SUBTRACT', noise(1.6, 6, .72), .5), 2.0)), .36, .60), mr(at('mat'), .02, .12)); c = mix(ma('MULTIPLY', lp, .90), c, lips); c = mix(mr(at('big'), .30, .75, 0, .93), c, scalp); c = mix(mr(at('ao'), .12, .75, 0, .90), c, deep); L(c, bs.inputs['Base Color'])
    bs.inputs['Subsurface Weight'].default_value = sss; bs.inputs['Subsurface Radius'].default_value = (1.0, .28, .16); bs.inputs['Subsurface Scale'].default_value = rad / s
    L(ma('ADD', ma('ADD', mr(n2, .35, .7, .30, .50), ma('MULTIPLY', lp, -.14)), ma('MULTIPLY', mk, .40)), bs.inputs['Roughness']); L(mr(mk, 0, 1, wet, 0.02), bs.inputs['Coat Weight']); bs.inputs['Coat Roughness'].default_value = .14; bs.inputs['Specular IOR Level'].default_value = .45
    h = ma('ADD', ma('ADD', ma('MULTIPLY', cells(8.5 * fine, .10), .20 * ck_), ma('MULTIPLY', mk, .9)), ma('ADD', ma('MULTIPLY', cells(21.0 * fine, .16), .22 * ck_), ma('MULTIPLY', noise(30.0 * fine, 4, .75), .50))); bu = nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = bs_; bu.inputs['Distance'].default_value = .06 / s / fine; L(h, bu.inputs['Height']); L(bu.outputs[0], bs.inputs['Normal']); L(bu.outputs[0], bs.inputs['Coat Normal']); return m
def skin(X, F, rest=None, s=1.0, seed=0, lines=None):
    """colour data for any piece of flesh: lines, veins, creases"""
    n = len(X); T3 = SC.tris(F); N = SC.normals(X, T3); sm = SC.Smooth(F, n); Dn = np.tile(np.float32([1, 0, 0]), (n, 1)) if lines is None else lines.astype(np.float32); Dn = Dn - N * (Dn * N).sum(1)[:, None]; Dn /= np.linalg.norm(Dn, axis=1)[:, None] + 1e-6; q = X * s + seed * 17; l1, l2 = SC.lines(q, Dn, 2.6, .10, 8), SC.lines(q, Dn, 6.5, .05, 8); ve = SC.ridge(q, .42, 1.5) * S01(SC.noise(q + 9, .30, 2) * 2.4 + .45); dis = (l1 * .075 + l2 * .026 + .035 * ve + .010 * SC.noise(q, 8., 3)) / s
    Y = X + N * dis[:, None].astype(np.float32); Vs, Vb = sm(Y, 12), sm(Y, 70); ao = np.clip(((Vs - Y) * N).sum(1) * 7 * s, 0, 1) * .5 + np.clip(((Vb - Y) * N).sum(1) * 2.3 * s, 0, 1) * .8; return Y, np.stack([l1 * .5 + l2 * .4, l2, ve, np.clip(ao, 0, 1), .30 * S01(SC.noise(q, .3, 3) * 3 - .2), 0 * ve, 0 * ve, 0 * ve, 0 * ve], 1)
def roll(name, m, L=4.6, R=1.25, turns=2.2, seed=1, parent=None, nt_=170, nx=80):
    """a curler: a sheet of skin, rolled up; lies along x"""
    r_ = np.random.default_rng(seed); th = np.linspace(0, 2 * PI * turns, nt_); r = .16 + (R - .16) * (th / th[-1]) ** .92; t = .86 * (R - .16) / turns; e = np.minimum(1, np.minimum((np.arange(nt_) + .6) / 7, (nt_ - np.arange(nt_) - .4) / 9)) ** .5; X, F = [], []
    path = np.concatenate([np.stack([th, r + t / 2 * e], 1), np.stack([th, r - t / 2 * e], 1)[::-1]]); m_ = len(path); xs = np.linspace(-1, 1, nx); w = np.sqrt(np.clip(1 - ((np.abs(xs) - .90) / .10).clip(0, 1) ** 2, 0, 1)); rc = np.concatenate([r, r[::-1]])
    for i, x in enumerate(xs): rr = rc + (path[:, 1] - rc) * w[i]; k = 1 + .05 * math.sin(3 * x + seed) + .03 * np.sin(path[:, 0] * 1.3 + 4 * x); X.append(np.stack([np.full(m_, x * L / 2) + .07 * L * .5 * np.sin(path[:, 0] * .9 + seed) * abs(x) ** 3, np.cos(path[:, 0]) * rr * k, np.sin(path[:, 0]) * rr * k], 1))
    X = np.concatenate(X).astype(np.float32); X += .05 * R * np.stack([SC.noise(X + 31 * j, .9 / R, 2) for j in range(3)], 1); F = np.array([(i * m_ + j, i * m_ + (j + 1) % m_, (i + 1) * m_ + (j + 1) % m_, (i + 1) * m_ + j) for i in range(nx - 1) for j in range(m_)], np.int32); Y, A = skin(X, F, s=1.6, seed=seed, lines=np.stack([0 * X[:, 0], -X[:, 2], X[:, 1]], 1)); ins = np.tile(np.clip((th[-1] - path[:, 0] - 5.4) / 1.2, 0, 1), nx) * (np.abs(X[:, 0]) < L * .47); A[:, 3] = np.clip(A[:, 3] + .55 * ins, 0, 1); A[:, 4] = np.clip(A[:, 4] + .35, 0, 1); o = quads(name, Y, F, m, parent); _attr(o.data, A, X * 1.0 + seed * 5); return o
def hairs(name, P, m, r=.016, parent=None, q=5):
    """thick wet hairs: P = (n, k, 3) points"""
    n, k = P.shape[:2]; t = np.gradient(P, axis=1); t /= np.linalg.norm(t, axis=2)[..., None] + 1e-9; u = np.cross(t, (.3, .2, 1.)); u /= np.linalg.norm(u, axis=2)[..., None] + 1e-9; v = np.cross(t, u); a = np.linspace(0, 2 * PI, q, endpoint=False); rr = (r * (1 - np.linspace(0, 1, k) ** 3 * .9))[None, :, None, None]; X = P[:, :, None] + rr * (np.cos(a)[None, None, :, None] * u[:, :, None] + np.sin(a)[None, None, :, None] * v[:, :, None]); F = [(i * k * q + j * q + c, i * k * q + j * q + (c + 1) % q, i * k * q + (j + 1) * q + (c + 1) % q, i * k * q + (j + 1) * q + c) for i in range(n) for j in range(k - 1) for c in range(q)]; return quads(name, X.reshape(-1, 3), np.array(F, np.int32), m, parent)
def hair_mat(c=(.010, .006, .005)):
    m = D.materials.new('flesh_hair'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = .30; b.inputs['Coat Weight'].default_value = .6; return m
class Head:
    NU, NL, low = 26, 24, -.24
    def __init__(s, levels=3, m=None, parent=None, amp=1.0, face=None, brow=.35, hang=0.0, curlers=False, paint=False, sh=(.18, 1.25, .55), hairs_=(1700, 5.0, 14.0, .021), folds=1.15, eyek=(1.02, 1.12, .0, 1.06), lash=(4, .16, .008), jk=(1.6, .92, 1.35, .30), iris=.105):
        face = face or FLESH; M = s.M = HU.Human(**face); e = M.v[M.part('helper-l-eye')].mean(0); hm = np.array((0, -.60, e[2])); to = s.to = lambda p: (p - hm) * HS; ec0 = flesh_shape(to(M.v[M.part('helper-l-eye')]).mean(0)[None], hang, sh)[0]; shape = lambda v: big_eyes(flesh_shape(v, hang, sh), ec0, *eyek[:3]); shp = {}
        for n, k in KEYS.items(): q = dict(face); [q.__setitem__(a, q.get(a, 0) + b) for a, b in k.items()]; shp[n] = HU.Human(**q).v - M.v
        f = M.faces('body', (lambda c: CUTF[0](c, e)) if CUTF[0] else lambda c: (c[:, 2] > e[2] - CUTZ[0]) & (np.abs(c[:, 0]) < 3.4)); u, fc = HU.compact(M.v, f); st = np.stack([to(M.v[u])] + [d[u] * HS for d in shp.values()], -1); st, F = HU.subdivide(st, fc, levels); B0 = st[..., 0]; V = shape(B0); K = {n: shape(B0 + st[..., i + 1]) - V for i, n in enumerate(shp)}; F = F.astype(np.int32); T3 = SC.tris(F); n = len(V); sm = s.sm = SC.Smooth(F, n)
        V = V.astype(np.float32); N = SC.normals(sm(V, 30), T3); x, y, z = V.T; ax = np.abs(x); front = S01((-y + .2) / 1.8); W1, W2 = SC.noise(V, .22, 2), SC.noise(V + 40, .5, 2); s.eyes0 = [shape(to(M.v[M.part(g)]).mean(0)[None])[0] for g in ('helper-r-eye', 'helper-l-eye')]; ex, ez = abs(float(s.eyes0[0][0])), float(s.eyes0[0][2]); eye = np.hypot(ax - ex, (z - ez) * 1.10) / (1.32 * eyek[0] / 1.38); s.eye_r = eyek[3] * float(np.ptp(to(M.v[M.part('helper-l-eye')]), axis=0)[0] / 2)
        # ---- where is the mouth
        q = np.nonzero((ax < .25) & (y < -2.5) & (z < ez - 1.6) & (z > ez - 5.5))[0]; q = q[np.argsort(-V[q, 2])]; j = int(np.argmin(np.diff(K['open'][q, 2]))); s.mz = mz = float(V[q[j:j + 2], 2].mean()); lipd = np.linalg.norm(K['part'], axis=1); cw = s.cw = float(np.percentile(ax[lipd > .5 * lipd.max()], 96)) if lipd.max() > 0 else 2.2
        if CW[0]: cw = s.cw = CW[0]
        g = np.where(ax < cw, (ax / cw) ** 1.8, np.exp(-((ax - cw) / 1.25) ** 2)); w = g * np.exp(-((z - mz - .16 * ax) / 1.05) ** 2) * S01((-y - .4) / 1.6); d = np.zeros((n, 3)); d[:, 0] = np.sign(x) * jk[0] * w; d[:, 1] = jk[1] * w; d[:, 2] = jk[2] * w; ck = bump(((ax - cw - .9) / 1.2) ** 2 + ((z - mz - 1.9) / 1.0) ** 2) * front; d[:, 1] -= jk[3] * ck; d[:, 2] += .55 * ck; K['joker'] = d; ew = (1 - np.exp(-(np.hypot((ax - ex) / 1.15, z - ez - .1) / (s.eye_r * 1.75)) ** 4))[:, None]; [K.__setitem__(n_, K[n_] * ew) for n_ in ('smile', 'joker', 'grin', 'open', 'part')]           # the mouth smiles, the eyes never do; the corners go far out and up, the cheeks make apples
        # ---- the big folds
        d = np.zeros(n); q = (z - ez - 2.6 + .035 * x ** 2 + 1.1 * W1 + .5 * W2) / 1.05; d += .46 * brow * folds * (fold(q) - .55) * front * S01((z - ez - 2.2) / .9) * S01((7.6 - z) / 2.5) * S01((5.5 - ax) / 2)
        q = (-3.8 - z - .040 * x ** 2 * (y < 1) + 1.5 * W1 + .4 * W2) / 1.75; d += ROLLS[0] * (1.30 + .10 * np.clip(-3.8 - z, 0, 8)) * (fold(q, .55) - .45) * S01((-3.3 - z) / 1.3)
        ra = np.hypot(ax - 1.0, (z + .3) * .80); q = (ra - 2.35 + .9 * W1 + .35 * W2) / 1.30; d += .34 * folds * (fold(q) - .5) * front * S01((ra - 2.0) / .6) * S01((5.6 - ra) / 1.6) * S01((ez - .3 - z) / 1.0) * S01((z - mz + 1.5) / 1.2) * S01((np.hypot(ax * .6, z - mz) - 1.0) / .8)
        q = (eye - 1.15 + .25 * W2) / .42; d += .12 * (fold(q) - .4) * front * S01((eye - 1.12) / .25) * S01((2.5 - eye) / .7)
        d *= amp; V1 = V + N * d[:, None].astype(np.float32); V1 = V1 * .35 + sm(V1, 2) * .65; N1 = SC.normals(V1, T3)
        hor = np.tile(np.float32([1, 0, 0]), (n, 1)); er = np.stack([(ax - ex) * np.sign(x), 0 * x, z - ez], 1); er /= np.linalg.norm(er, axis=1)[:, None] + 1e-6; mo = np.stack([x * .5, 0 * x, z - mz], 1); mo /= np.linalg.norm(mo, axis=1)[:, None] + 1e-6; we = np.exp(-(eye / 1.9) ** 2)[:, None]; wm = np.exp(-(np.hypot(x * .5, z - mz) / 1.5) ** 2)[:, None]
        Dn = np.cross(er, (0, 1., 0)) * we * 1.4 + mo * wm * 1.5 + hor * .8; Dn -= N1 * (Dn * N1).sum(1)[:, None]; Dn /= np.linalg.norm(Dn, axis=1)[:, None] + 1e-6; l1, l2 = SC.lines(V1, Dn, 2.6, .10, 8), SC.lines(V1, Dn, 6.5, .05, 8); ve = SC.ridge(V1, .42, 1.5) * S01(SC.noise(V1 + 9, .30, 2) * 2.4 + .45); po = SC.noise(V1, 8.0, 3); big = SC.noise(V1, .30, 3); clean = np.clip((eye - .80) / .4, 0, 1)
        s.dis = ((l1 * .085 * (.35 + we[:, 0] + .8 * wm[:, 0]) + l2 * .026 + .035 * ve + .010 * po) * clean).astype(np.float32); s.V = V1.astype(np.float32); s.F, s.T3, s.N0 = F, T3, N1; s.K = {k: d_.astype(np.float32) for k, d_ in K.items()}
        X = s.V + N1 * s.dis[:, None]; Vs, Vb = sm(X, 12), sm(X, 90); ao = np.clip(((Vs - X) * N1).sum(1) * 7, 0, 1) * .5 + np.clip(((Vb - X) * N1).sum(1) * 2.3, 0, 1) * .8; r1 = np.hypot((ax - ex) / 1.12, z - ez); er_ = s.eye_r
        lp = np.clip(1.25 - np.hypot(np.maximum(0, ax - cw * .22) / (.40 * cw), (z - mz + .02 + .10 * np.exp(-(ax / .16) ** 2) * (z > mz)) / .52), 0, 1) * front * (y < -1.5)                                              # Mom's small red lips, painted in the middle of a much bigger mouth
        mk = np.clip((1 - np.hypot(x / 3.35, (z - ez + 1.05) / 4.15)) / .10, 0, 1) * front * S01((r1 - er_ * 1.30) / .22) * np.clip((np.hypot(ax / (.80 * cw), (z - mz) / .80) - 1) / .15, 0, 1) * (1 - .75 * np.clip(ao * 1.3, 0, 1)); mk = mk * (1 - .55 * np.exp(-((np.hypot(ax / 1.25, (z - mz) / 1.1) - cw * 1.05) / .35) ** 2))
        dv = (V1 - np.array((0, .5, .9), np.float32)); dv /= np.linalg.norm(dv, axis=1)[:, None]; scalp = S01((dv[:, 2] - .30 - .55 * np.clip(-dv[:, 1], 0, 1) + .55 * np.clip(dv[:, 1], 0, 1) + .10 * W2) / .10) if hairs_[0] else 0 * x; s.scalp = scalp; mk = mk * (1 - scalp); (lp, mk) = (lp, mk) if paint else (0 * lp, 0 * mk)
        s.A = np.stack([l1 * .5 + l2 * .4, l2, ve, np.clip(ao, 0, 1), np.clip(.95 * np.exp(-((eye - .95) / .40) ** 2) * front + .4 * np.exp(-((ax - .4) / .8) ** 2 - ((z - ez + 1.7) / .7) ** 2) * front + .20 * S01(big * 3 - .2), 0, 1), lp, scalp, po, mk], 1).astype(np.float32)
        s.m = m or flesh_mat(); s.o = quads('fleshhead', X, F, s.m, parent); _attr(s.o.data, s.A, s.V); s.n = n; print('flesh head', n, 'points, eye', s.eyes0[1].round(2), 'r', round(s.eye_r, 2), 'mouth', round(mz, 2), 'half', round(cw, 2), 'box', X.min(0).round(1), X.max(0).round(1), flush=True)
        # ---- eyes: wide open, tiny pupils
        tex = CO.eye_tex(f'/home/claude/p56/build/eye_flesh{int(iris * 1000)}b{abs(hash(EYECOL[0])) % 9999 if ROLLS[0] != 1 else ""}.png', seed=5, iris=iris, pup=EYECOL[1], col=EYECOL[0]); s.eyes = [CO.eyeball(f'flesh_eye{i}', s.eye_r, tex, s.o, tuple(q), 40) for i, q in enumerate(s.eyes0)]; e0 = s.eyes[0].data.materials[0]; s.eyes[1].data.materials[0] = e0; s.em = e0
        # ---- teeth: pairs of points on the lips that part when the mouth opens
        KO = K['open'][:, 2]; U, L_ = [], []
        for xx in np.linspace(-cw * .97, cw * .97, 45):
            q = np.nonzero((np.abs(s.V[:, 0] - xx) < .07) & (np.abs(s.V[:, 2] - mz) < 1.0))[0]
            if len(q) < 6: continue
            q = q[s.V[q, 1] < s.V[q, 1].min() + .55]; q = q[np.argsort(-s.V[q, 2])]; g = np.diff(KO[q]); j = int(np.argmin(g))
            if g[j] > -.06: continue
            U.append(q[max(0, j - 1)]); L_.append(q[min(len(q) - 1, j + 2)])
        s.U, s.L = np.array(U), np.array(L_); print('lip points', len(U)); nt = s.NU + s.NL; ang = np.linspace(0, 2 * PI, 10, endpoint=False); s.ring = np.stack([np.sign(np.cos(ang)) * np.abs(np.cos(ang)) ** .55, np.sign(np.sin(ang)) * np.abs(np.sin(ang)) ** .7], 1); s.lev = np.array([(0, .86), (.30, 1.0), (.68, 1.0), (.92, .88), (1.0, .55)]); nl, na = len(s.lev), 10; F = []; r = np.random.default_rng(6); s.jit = r.normal(0, 1, (nt, 4))
        for t in range(nt): b = t * (nl * na + 1); F += [(b + i * na + j, b + i * na + (j + 1) % na, b + (i + 1) * na + (j + 1) % na, b + (i + 1) * na + j) for i in range(nl - 1) for j in range(na)] + [(b + (nl - 1) * na + j, b + (nl - 1) * na + (j + 1) % na, b + nl * na, b + nl * na) for j in range(na)]
        F = [f if f[2] != f[3] else f[:3] for f in F]; d = D.meshes.new('flesh_teeth'); d.from_pydata([(0, 0, 0)] * (nt * (nl * na + 1)), [], F); d.polygons.foreach_set('use_smooth', [True] * len(F)); d.attributes.new('g', 'FLOAT', 'POINT').data.foreach_set('value', np.tile(np.r_[np.repeat(s.lev[:, 0], na), 1.0], nt).astype(np.float32)); tm = D.materials.new('flesh_tooth'); tm.use_nodes = True; nt_ = tm.node_tree; b = nt_.nodes['Principled BSDF']; a_ = nt_.nodes.new('ShaderNodeAttribute'); a_.attribute_name = 'g'; cr = nt_.nodes.new('ShaderNodeValToRGB'); el = cr.color_ramp.elements; el[0].color = (*CO.lin('#5a2c22'), 1); el[0].position = .10; el[1].color = (*CO.lin('#dccfa6'), 1); el[1].position = .46; nt_.links.new(a_.outputs['Fac'], cr.inputs[0]); q = nt_.nodes.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value = 2.6; q.inputs['Detail'].default_value = 5; tc = nt_.nodes.new('ShaderNodeTexCoord'); nt_.links.new(tc.outputs['Object'], q.inputs['Vector']); mm = nt_.nodes.new('ShaderNodeMapRange'); [setattr(mm.inputs[i + 1], 'default_value', z) for i, z in enumerate((.48, .72, 0, .55))]; nt_.links.new(q.outputs['Fac'], mm.inputs[0]); mx = nt_.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; nt_.links.new(mm.outputs[0], mx.inputs[0]); nt_.links.new(cr.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (*CO.lin('#6b4f2a'), 1); nt_.links.new(mx.outputs[2], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .22; b.inputs['Coat Weight'].default_value = .9; b.inputs['Coat Roughness'].default_value = .08; d.materials.append(tm); s.t = D.objects.new('flesh_teeth', d); bpy.context.scene.collection.objects.link(s.t); s.t.parent = s.o; F = np.array([(k * 400 + i * 10 + j, k * 400 + i * 10 + (j + 1) % 10, k * 400 + (i + 1) * 10 + (j + 1) % 10, k * 400 + (i + 1) * 10 + j) for k in range(2) for i in range(39) for j in range(10)]); gu = D.materials.new('flesh_gum'); gu.use_nodes = True; b = gu.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*CO.lin('#57282b'), 1); b.inputs['Roughness'].default_value = .30; b.inputs['Coat Weight'].default_value = 1.0; b.inputs['Coat Roughness'].default_value = .08; b.inputs['Subsurface Weight'].default_value = .2; b.inputs['Subsurface Scale'].default_value = .2; s.gums = quads('flesh_gums', np.zeros((800, 3)), F, gu, s.o); s.tl = (.50, .34); s.gum = .10; s.rU, s.rL = s.V[s.U], s.V[s.L]
        gm = D.materials.new('flesh_tongue'); gm.use_nodes = True; b = gm.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*CO.lin('#5e2a2c'), 1); b.inputs['Roughness'].default_value = .3; b.inputs['Coat Weight'].default_value = .8; g = 'helper-tongue'; u2, f2 = HU.compact(M.v, M.f[M.g == g]); a = to(M.v[u2]); q, f3 = HU.subdivide(np.stack([shape(a), shape(a + shp['open'][u2] * HS)], -1), f2, 2); s.tg = (quads(g, q[..., 0], f3.astype(np.int32), gm, s.o), q[..., 0].astype(np.float32), (q[..., 1] - q[..., 0]).astype(np.float32))
        # ---- curlers of rolled skin, eyelashes, thin wet hair
        s._teeth(X); s.extra = [s.spit]; hm_ = hair_mat(); s.hm = hm_; r = np.random.default_rng(3); top = float(X[:, 2].max())
        from scipy.spatial import cKDTree
        c0 = np.array((0, .5, .9)); D_ = X - c0; D_ /= np.linalg.norm(D_, axis=1)[:, None]; tree = s.tree = cKDTree(D_); on = lambda d, h=0.0: (lambda i: X[i] + N1[i] * h)(tree.query(d / np.linalg.norm(d, axis=-1, keepdims=True))[1])
        if curlers:
            cm = flesh_mat('flesh_curl', s=1.5, a='#cf8f88', b='#a85560', pale='#e2b5a8', red='#7f222e', wet=.8, sss=.35)
            for i, (loc, rot, L__, R_) in enumerate((((0, -1.75, top - .10), (.15, .05, .03), 4.3, 1.12), ((-3.95, -.75, ez + 2.35), (.05, .1, PI / 2 + .22), 2.7, 1.10), ((3.95, -.75, ez + 2.35), (.05, -.1, -PI / 2 - .22), 2.7, 1.10))): o = roll(f'flesh_curler{i}', cm, L__, R_, 2.2, i + 1, s.o); o.location = loc; o.rotation_euler = rot; s.extra.append(o)
            P = []
            for i in range(620):                                                                                             # her hair is wound around them
                k = 0 if i < 330 else 1 + i % 2; o = s.extra[k]; bpy.context.view_layer.update(); Rr = 1.12 if k == 0 else 1.10; wL = 1.25 if k == 0 else .62; x0 = r.uniform(-1, 1) * wL; a0 = r.uniform(0, 6.28); a = np.linspace(a0, a0 + r.uniform(1.5, 3.2), 11); rr = Rr * r.uniform(1.03, 1.13); q = np.stack([x0 + .10 * np.sin(a * 2 + a0), np.cos(a) * rr, np.sin(a) * rr], 1); M_ = np.array(o.matrix_basis); P.append(q @ M_[:3, :3].T + M_[:3, 3])
            s.band = hairs('flesh_band', np.array(P), hm_, .034, s.o); s.extra.append(s.band)
        P = []
        for sg, c, key in zip((-1, 1), s.eyes0, ('shutR', 'shutL')):
            kd = s.K[key][:, 2]
            if abs(kd).max() < 1e-3 or (np.sign(s.V[np.argmin(kd), 0]) != sg): kd = s.K['shutL' if key == 'shutR' else 'shutR'][:, 2]
            for a in np.linspace(-.92, .92, lash[0]):
                xx = c[0] + a * s.eye_r * .95; q = np.nonzero((np.abs(s.V[:, 0] - xx) < .10) & (np.abs(s.V[:, 2] - c[2]) < 2.2) & (s.V[:, 1] < c[1]))[0]
                if len(q) < 3: continue
                b0 = s.V[q[np.argmin(kd[q])]].astype(float); d = np.array((a * .75, -.62, .62 - .25 * abs(a))); u = np.linspace(0, 1, 9)[:, None]; ln = lash[1] * (1 + .37 * r.random()); P.append(b0 + d * u * ln + np.array((0, 0, .42)) * u ** 2 + r.normal(0, .02, 3) * u)
        s.lash = hairs('flesh_lash', np.array(P), hm_, lash[2], s.o); s.extra.append(s.lash)
        P = []; ncl = 90; cl = [(r.uniform(28, 150), r.uniform(0, 1)) for _ in range(ncl)]
        for i in range(hairs_[0]):                                                                                         # combed flat and wet from the middle to the sides, then it hangs in strings
            k = i % (2 * ncl); sd = -1 if k % 2 else 1; b0, q0 = cl[k // 2]; b0 = b0 + r.normal(0, 1.2); q1 = 58 + 34 * q0 + r.normal(0, 1.5); c = np.radians(np.linspace(0, q1, 9)); b = np.radians(b0 + (0 if b0 > 70 else -10 * (70 - b0) / 40) * np.linspace(0, 1, 9)); d = np.stack([sd * np.sin(c), -np.cos(c) * np.cos(b), np.cos(c) * np.sin(b)], 1); A_ = on(d, .05 + .10 * r.random()); ln = r.uniform(hairs_[1], hairs_[2]) * (.55 + .8 * q0); u = np.linspace(0, 1, 11)[1:, None]; e = A_[-1]; w = np.array((sd * .5, -.15, 0)) * u ** .7 + np.array((0, 0, -1.)) * u * ln + np.stack([.22 * np.sin(u[:, 0] * (5 + 3 * q0) + 7 * q0), .22 * np.cos(u[:, 0] * (4 + 3 * q0) + 5 * q0), 0 * u[:, 0]], 1) * u; P.append(np.concatenate([A_, e + w]))
        if hairs_[0]:
            q_ = np.nonzero((X[:, 1] < 0) & (N1[:, 1] < -.05) & (X[:, 2] > -7))[0]; q_ = q_[::3]; ft = cKDTree(X[q_][:, [0, 2]]); fy = X[q_, 1]
            for g in range(15):
                sd = -1 if g % 2 else 1; c0_ = sd * r.uniform(24, 62) if g else 15.0; b0 = r.uniform(58, 80); L_ = r.uniform(4.0, 10.5) if g else 9.0; dx = r.uniform(.2, 1.3) * sd if g else .55; fw = r.uniform(.25, .9)
                for _ in range(int(r.uniform(8, 22)) if g else 11):
                    c1 = c0_ + r.normal(0, 1.6 if g else 2.6); b = np.radians(np.linspace(b0, 26, 8)); c = np.radians(np.linspace(c1 * .3, c1, 8)); d = np.stack([np.sin(c), -np.cos(c) * np.cos(b), np.cos(c) * np.sin(b)], 1); A_ = on(d, .07 + .08 * r.random()); u = np.linspace(0, 1, 12)[1:, None]; e = A_[-1]; w = np.array((dx, -fw, 0)) * u ** .6 + np.array((0, 0, -1.)) * u * L_ * r.uniform(.8, 1.1) + np.stack([.34 * np.sin(u[:, 0] * 5 + g + .25 * r.normal()), .10 * np.cos(u[:, 0] * 5 + g), 0 * u[:, 0]], 1) * u; h_ = np.concatenate([A_, e + w]); i_ = ft.query(h_[:, [0, 2]])[1]; ys = fy[i_] - .10 - .10 * r.random(); k_ = np.hypot(np.abs(h_[:, 0]) - ex, h_[:, 2] - ez) < s.eye_r * 1.1; h_[:, 1] = np.minimum(h_[:, 1], np.where(h_[:, 2] > -5.4, ys, 9)); h_[8:, 1] = np.convolve(np.pad(h_[:, 1], 2, 'edge'), np.ones(5) / 5, 'valid')[8:] - .06; h_[:, 1] = np.minimum(h_[:, 1], np.where(h_[:, 2] > -5.4, ys + .03, 9)); P.append(h_)
        s.hP = np.array(P); s.hr = hairs_[3]; s.hair = hairs('flesh_strands', s.hP, hm_, hairs_[3], s.o, 4); s.extra.append(s.hair); s.all = [s.o, *s.eyes, s.t, s.gums, s.tg[0], *s.extra]
    def curl_rows(s, X, N, L=2.5, R=.78):
        """fourteen small curlers in rows, like a real mother at night, but rolled out of her own skin"""
        cm = flesh_mat('flesh_curl', s=1.9, a='#dba09c', b='#b8606a', pale='#eec4b8', red='#8f2a35', wet=.7, sss=.35); base = [roll(f'flesh_curler{i}', cm, L, R, 2.1, i + 1, s.o, 110, 44) for i in range(3)]; out = []; c0 = np.array((0, .5, .9)); D_ = X - c0; D_ /= np.linalg.norm(D_, axis=1)[:, None]; rg = np.random.default_rng(4); k = 0
        for c, bs in ((0, (47, 72, 97, 122)), (46, (52, 80, 110)), (-46, (52, 80, 110)), (82, (66, 104)), (-82, (66, 104))):
            for b in bs:
                a, e = math.radians(c), math.radians(b + rg.normal(0, 2)); d = np.array((math.sin(a), -math.cos(a) * math.cos(e), math.cos(a) * math.sin(e))); i = int(np.argmax(D_ @ d)); n = N[i] * .5 + d * .5; n /= np.linalg.norm(n); sd = np.array((0, -math.cos(e) - 1e-3, 0)) if c == 0 else np.array((d[0], 0, -.9)); sd = np.array((0, -1., 0)) if c == 0 else sd; sd = sd - n * (sd @ n); sd /= np.linalg.norm(sd); ax = np.cross(sd, n); ax += rg.normal(0, .07, 3); ax -= n * (ax @ n); ax /= np.linalg.norm(ax); o = base[k % 3] if k < 3 else D.objects.new(f'flesh_curler{k}', base[k % 3].data)
                if k >= 3: bpy.context.scene.collection.objects.link(o); o.parent = s.o
                M_ = np.eye(4); M_[:3, 0], M_[:3, 2], M_[:3, 1] = ax, n, np.cross(n, ax); M_[:3, 3] = X[i] + n * R * .72; o.matrix_local = Matrix(M_.tolist()); out.append(o); k += 1
        return out
    def set(s, T=0.0, jelly=0.0, pup=.040, **k):
        """open, smile, joker, wide, shutL, shutR, grin, part; jelly = the flesh wobbles"""
        X = s.V.copy()
        for n, w in k.items():
            if abs(w) > 1e-4: X += s.K[n] * w
        if jelly: x, y, z = s.V.T; w = S01((.5 - z) / 5) * jelly; X[:, 2] += w * (.35 * np.sin(T * 9 + x * .5) + .18 * np.sin(T * 14 + z * .8)); X[:, 0] += w * .22 * np.sin(T * 7.5 + z * .7)
        N = SC.normals(X, s.T3); X += N * s.dis[:, None]; s.o.data.vertices.foreach_set('co', X.ravel()); s.o.data.update(); o, p, dp = s.tg; o.data.vertices.foreach_set('co', (p + dp * k.get('open', 0) + np.float32((0, .5, -.12))).ravel()); o.data.update(); s.em.node_tree.nodes['pup'].inputs[1].default_value = pup; s._teeth(X); return X
    def _teeth(s, X):
        U, L = X[s.U].copy(), X[s.L].copy(); U[:, 2] = U[:, 2] * .62 + (s.rU[:, 2] + .12) * .38; dl = L[:, 2] - s.rL[:, 2]; L[:, 2] = s.rL[:, 2] - .10 + dl * .55 + dl.min() * .30; U = U[np.argsort(U[:, 0])]; L = L[np.argsort(L[:, 0])]; sm = lambda a: np.stack([np.convolve(np.pad(a[:, c], 3, 'edge'), np.ones(7) / 7, 'valid') for c in range(3)], 1); U, L = sm(U), sm(L)
        def par(C, u): l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; u = u * l[-1]; return np.stack([np.interp(u, l, C[:, c]) for c in range(3)], 1), l[-1]
        O = []; s.gp = []
        for n, C, E, dn, b in ((s.NU, U, L, -1, 0), (s.NL, L, U, 1, s.NU)):
            ww = np.array(([1.35, 1.05, 1.02, .92, .92, 1.10, 1.25, 1.2, 1.1, 1.05, 1.0, 1.0, 1.0] if dn < 0 else [.86, .92, 1.02, .95, .98, 1.15, 1.25, 1.2, 1.1, 1.05, 1.0, 1.0])); ww = np.r_[ww[::-1], ww][:n] * (1 + .05 * s.jit[b:b + n, 3]); ww /= ww.sum(); u = np.cumsum(ww) - ww / 2; P, ln = par(C, u); Q, _ = par(E, u); tg = np.gradient(P, axis=0); tg[:, 2] *= .5; tg /= np.linalg.norm(tg, axis=1)[:, None] + 1e-9; nn = np.stack([tg[:, 1], -tg[:, 0], 0 * u], 1); nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-9; J = s.jit[b:b + n]; gap = np.abs(P[:, 2] - Q[:, 2]); wd = ln * ww * .495; hl = s.tl[0 if dn < 0 else 1] * (1 - .30 * np.abs(2 * u - 1) ** 2) * (1 + .07 * J[:, 0]) + .16; up = np.array((0, 0, dn)) + .05 * J[:, 2:3] * tg; bk = .26 if dn < 0 else .40; root = P - nn * bk - np.array((0, 0, dn)) * (.16 - s.gum); s.gp.append((P, nn, dn, bk))
            for i in range(n):
                for g, q in s.lev: O.append(root[i] + up[i] * hl[i] * g + (s.ring[:, :1] * tg[i] * wd[i] + s.ring[:, 1:] * nn[i] * wd[i] * .55) * q)
                O.append((root[i] + up[i] * hl[i] * 1.02)[None])
        s.t.data.vertices.foreach_set('co', np.concatenate(O).astype(np.float32).ravel()); s.t.data.update(); G_ = []; a = np.linspace(0, 2 * PI, 10, endpoint=False)
        for P, nn, dn, bk in s.gp:
            q = np.linspace(0, 1, 40); o = np.linspace(0, 1, len(P)); P, nn = (np.stack([np.interp(q, o, k[:, c]) for c in range(3)], 1) for k in (P, nn)); c = P - nn * (bk + .10) - np.array((0, 0, dn)) * (.30 - s.gum); G_.append((c[:, None] + np.cos(a)[None, :, None] * nn[:, None] * .15 + np.sin(a)[None, :, None] * np.array((0, 0, .24)) * (1 + .05 * np.sin(q * 160))[:, None, None]).reshape(-1, 3))
        A_, B_ = s.gp[0][0], s.gp[1][0]; ks = np.linspace(.16, .84, 7); ia, ib = (ks * (len(A_) - 1)).astype(int), (ks * (len(B_) - 1)).astype(int); u = np.linspace(0, 1, 9); s.spitP = np.stack([A_[i] * (1 - u[:, None]) + B_[j] * u[:, None] + np.array((0, .12, 0)) + .07 * np.sin(u * PI)[:, None] * np.array((math.sin(k * 3.), .3, 0)) for k, (i, j) in enumerate(zip(ia, ib))]); s._spit()
        s.gums.data.vertices.foreach_set('co', np.concatenate(G_).astype(np.float32).ravel()); s.gums.data.update()
    def _spit(s):
        P = s.spitP; n, k = P.shape[:2]; a = np.linspace(0, 2 * PI, 5, endpoint=False); q = np.linspace(-1, 1, k); rr = (.010 + .022 * np.abs(q) ** 3 + .012 * np.exp(-((q - .2) / .12) ** 2))[None, :, None, None]; X = P[:, :, None] + rr * (np.cos(a)[None, None, :, None] * np.array((1., 0, 0)) + np.sin(a)[None, None, :, None] * np.array((0, 1., 0)))
        if not hasattr(s, 'spit'):
            F = np.array([(i * k * 5 + j * 5 + c, i * k * 5 + j * 5 + (c + 1) % 5, i * k * 5 + (j + 1) * 5 + (c + 1) % 5, i * k * 5 + (j + 1) * 5 + c) for i in range(n) for j in range(k - 1) for c in range(5)]); m = D.materials.new('flesh_spit'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.75, .74, .70, 1); b.inputs['Alpha'].default_value = .42; b.inputs['Roughness'].default_value = .06; b.inputs['Coat Weight'].default_value = 1; s.spit = quads('flesh_spit', X.reshape(-1, 3), F, m, s.o)
        s.spit.data.vertices.foreach_set('co', X.reshape(-1, 3).astype(np.float32).ravel()); s.spit.data.update()
    def look(s, p=None, x=0.0, z=0.0):
        for e in s.eyes:
            if p is not None: q = (s.o.matrix_world.inverted() @ Vector(p) - e.location).normalized(); a = max(-.7, min(.7, math.atan2(q.x, -q.y))); b = max(s.low, min(.5, math.asin(max(-1, min(1, q.z))))); e.rotation_euler = (-b, 0, a)
            else: e.rotation_euler = (z, 0, x)
    def show(s, on): [setattr(o, 'hide_render', not on) for o in s.all]
# ---------------------------------------------------------------- long soft tubes: fingers with far too many knuckles, arms like sausages
def curve(P, n):
    """smooth line through the points P, n places with the same distance -> places, directions, length"""
    P = np.asarray(P, float); k = len(P); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1) ** .5)]; u = np.linspace(0, t[-1], max(200, 40 * k)); m = np.gradient(P, t, axis=0); i = np.clip(np.searchsorted(t, u, 'right') - 1, 0, k - 2); h = (t[i + 1] - t[i])[:, None]; s = ((u - t[i]) / (t[i + 1] - t[i]))[:, None]; C = P[i] * (2 * s ** 3 - 3 * s ** 2 + 1) + m[i] * h * (s ** 3 - 2 * s ** 2 + s) + P[i + 1] * (3 * s ** 2 - 2 * s ** 3) + m[i + 1] * h * (s ** 3 - s ** 2); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; w = np.linspace(0, l[-1], n); X = np.stack([np.interp(w, l, C[:, j]) for j in range(3)], 1); T = np.gradient(X, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; return X, T, l[-1]
def frames(T, up=(0, 0, 1)):
    """side and back directions along a line, without twisting"""
    n = len(T); U = np.empty_like(T); u = np.cross(np.cross(T[0], up), T[0]); u = u if np.linalg.norm(u) > 1e-3 else np.cross(T[0], (1, 0, 0)); u /= np.linalg.norm(u); U[0] = u
    for i in range(1, n): u = u - T[i] * (u @ T[i]); u /= np.linalg.norm(u) + 1e-9; U[i] = u
    return np.cross(T, U), U
class Limb:
    """L = Limb('finger', mat, 40, r=.95, joints=[4, 8, 12, ...]); L.pose(points) lays it along a line; the first point is the root, the last one the tip.   kind: 'finger' (knuckles, a nail) or 'arm' (rolls of fat)"""
    def __init__(s, name, m, length, r=.95, joints=None, nu=56, step=None, tip=True, taper=1.0, kind='finger', seed=0, fat=1.0, parent=None, nail=None, hair=0, sc=None):
        step = step or r * .115; nv = int(length / step); s.nu, s.nv, s.length, s.r = nu, nv, length, r; w = np.linspace(0, length, nv); ph = np.linspace(0, 2 * PI, nu, endpoint=False); s.ph = ph; WW, PH = np.meshgrid(w, ph, indexing='ij'); back = np.cos(PH); R = r * (1 + (taper - 1) * WW / length); rng = np.random.default_rng(seed); near = np.zeros_like(WW); sc = sc or .95 / r
        if kind == 'finger':
            joints = np.arange(r * 3.2, length - r * 1.2, r * 3.9) if joints is None else np.asarray(joints, float)
            for j in joints: near = np.maximum(near, np.exp(-((WW - j) / (r * .62)) ** 2))
            R = R * (.93 + .15 * near * (.55 + .45 * back) + .05 * np.sin(WW / r * 1.7 + seed)) * (1 + .06 * np.where(back < 0, -back, 0) * (1 - near))
            for j in joints: R -= r * .085 * np.exp(-((WW - j) / (r * .085)) ** 2) * S01((-back + .15) / .5)                                              # the crease on the soft side
        else:
            q = np.cumsum(rng.uniform(.75, 1.3, 400)) * r * .82; k = np.searchsorted(q, WW + .22 * r * np.sin(PH + seed) + .10 * r * np.sin(2 * PH + WW / r)); k = np.clip(k, 1, 399); a = (WW + .22 * r * np.sin(PH + seed) + .10 * r * np.sin(2 * PH + WW / r) - q[k - 1]) / (q[k] - q[k - 1]); R = R * (.86 + .26 * fat * np.clip(np.sin(PI * np.clip(a, 0, 1)), 0, 1) ** .52)
        if tip: e = np.clip((length - WW) / (r * 1.05), 0, 1); R = R * np.sqrt(1 - (1 - e) ** 2 * .9999)
        fz = 1.0 if kind != 'finger' else (.90 - .20 * np.exp(-((length - WW) / (R[0, 0] * .9)) ** 2)) * np.where(back < 0, .90, 1.0); wx = 1.0 if kind != 'finger' else 1 + .05 * near
        X = np.stack([R * np.sin(PH) * wx, WW, R * np.cos(PH) * fz], -1).reshape(-1, 3).astype(np.float32); i, j = np.meshgrid(np.arange(nv - 1), np.arange(nu), indexing='ij'); F = np.stack([i * nu + j, i * nu + (j + 1) % nu, (i + 1) * nu + (j + 1) % nu, (i + 1) * nu + j], -1).reshape(-1, 4).astype(np.int32)[:, ::-1]; s.F = F
        T3 = SC.tris(F); N = SC.normals(X, T3); wn = SC.noise(X * sc * .5, 1.0, 2)[:, None]; X = X + N * wn * .07 * r; ring = np.stack([np.cos(PH), 0 * PH, -np.sin(PH)], -1).reshape(-1, 3); al = np.tile(np.float32([0, 1, 0]), (len(X), 1)); nr = near.reshape(-1); D1 = ring * (.15 + nr[:, None]) + al * (1 - nr[:, None]) * .8; Y, A = skin(X, F, s=sc, seed=seed, lines=D1); q = X * sc + 5; N = SC.normals(X, T3); kn = SC.lines(q, (ring - N * (ring * N).sum(1)[:, None]).astype(np.float32), 3.2, .07, 8); bk = np.clip(back.reshape(-1), 0, 1); Y = Y + N * (kn * nr * bk * .105 * r)[:, None].astype(np.float32); A[:, 0] += .5 * kn * nr * bk; A[:, 3] = np.clip(A[:, 3] + np.clip(-kn * nr * bk * .9, 0, .4), 0, 1); A[:, 4] = np.clip(A[:, 4] * .7 + .55 * nr * (.35 + .65 * bk), 0, 1)
        if kind == 'arm': cr = np.clip(1 - np.sin(PI * np.clip(a, 0, 1)) ** .5, 0, 1).reshape(-1) ** 2; A[:, 3] = np.clip(A[:, 3] + .8 * cr, 0, 1); A[:, 4] = np.clip(A[:, 4] + .5 * cr, 0, 1)
        s.O = np.stack([Y[:, 0], Y[:, 2]], 1).reshape(nv, nu, 2); s.dy = (Y[:, 1] - WW.reshape(-1)).reshape(nv, nu); s.w = w; s.o = quads(name, Y, F, m, parent); _attr(s.o.data, A, X * sc + seed * 3); s.all = [s.o]; s.nl = None; s.ho = None
        s.rt = r * (taper if kind == 'finger' else 1.0)
        if nail: s.nl = CO.nail_obj(name + '_nail', s.rt * .86, s.rt * 1.45, s.rt * .30, seed + 5, nail); s.all.append(s.nl)
        if hair:
            i = rng.integers(int(nv * .02), int(nv * .97), hair); a = rng.normal(0, .55, hair); s.hi, s.ha, s.hd = i, a, rng.normal(0, .35, (hair, 2)); s.hl = r * rng.uniform(.25, .8, hair); s.hr = r * .012; s.ho = hairs(name + '_hair', np.zeros((hair, 6, 3)) + np.linspace(0, 1, 6)[None, :, None], D.materials.get('flesh_hair') or hair_mat(), s.hr, parent); s.all.append(s.ho)
    def pose(s, P, up=(0, 0, 1), swell=None, twist=0.0):
        """swell = list of (place 0..1, width, how much): something moves inside"""
        C, T, L = curve(P, s.nv); S_, U = frames(T, up); O = s.O; k = 1.0
        if twist: a_ = (twist * S01((np.linspace(0, 1, s.nv) - .55) / .38))[:, None]; S_, U = S_ * np.cos(a_) - U * np.sin(a_), S_ * np.sin(a_) + U * np.cos(a_)
        if swell is not None:
            u = np.linspace(0, 1, s.nv); k = np.ones(s.nv)
            for a, b, h in swell: k = k + h * np.exp(-((u - a) / b) ** 2)
            k = k[:, None, None]
        X = C[:, None] + (O[..., :1] * S_[:, None] + O[..., 1:] * U[:, None]) * k + s.dy[..., None] * T[:, None]; s.C, s.T, s.S, s.U = C, T, S_, U; s.o.data.vertices.foreach_set('co', X.astype(np.float32).ravel()); s.o.data.update()
        if s.nl: e = C[-1]; M = np.eye(4); t = T[-1]; u = U[-1]; q = np.cross(t, u); M[:3, 0], M[:3, 1], M[:3, 2] = q, t, u; M[:3, 3] = e - t * s.rt * .42 + u * s.rt * .12; s.nl.matrix_world = Matrix(M.tolist())
        if s.ho is not None:
            i, a = s.hi, s.ha; b = S_[i] * np.sin(a)[:, None] + U[i] * np.cos(a)[:, None]; r_ = np.hypot(O[i, (np.round((a % (2 * PI)) / (2 * PI) * s.nu).astype(int)) % s.nu, 0], O[i, (np.round((a % (2 * PI)) / (2 * PI) * s.nu).astype(int)) % s.nu, 1]); p0 = C[i] + b * (r_ * .985)[:, None]; d = b * .8 + T[i] * (.75 + s.hd[:, :1]) + S_[i] * s.hd[:, 1:]; v = np.linspace(0, 1, 6)[None, :, None]; Q = p0[:, None] + d[:, None] * v * s.hl[:, None, None] - np.float32((0, 0, 1)) * (v ** 2 * .35 * s.hl[:, None, None]); t = np.gradient(Q, axis=1); t /= np.linalg.norm(t, axis=2)[..., None] + 1e-9; u = np.cross(t, (.3, .2, 1.)); u /= np.linalg.norm(u, axis=2)[..., None] + 1e-9; w = np.cross(t, u); an = np.linspace(0, 2 * PI, 5, endpoint=False); rr = (s.hr * (1 - np.linspace(0, 1, 6) ** 3 * .9))[None, :, None, None]; Z = Q[:, :, None] + rr * (np.cos(an)[None, None, :, None] * u[:, :, None] + np.sin(an)[None, None, :, None] * w[:, :, None]); s.ho.data.vertices.foreach_set('co', Z.astype(np.float32).ravel()); s.ho.data.update()
        return C
    def park(s): [setattr(o, 'hide_render', True) for o in s.all]
    def show(s, on=True): [setattr(o, 'hide_render', not on) for o in s.all]
# ---------------------------------------------------------------- a real, fat human hand
def turn(ax, a): ax = np.asarray(ax, float); ax = ax / np.linalg.norm(ax); c, q = math.cos(a), math.sin(a); K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); return np.eye(3) + q * K + (1 - c) * K @ K
class Hand:
    """space: wrist at 0, fingers to -y, back of the hand +z, thumb on -x for side 1 (+x for side -1); about 18 units long.  pose(W 4x4, curl=[(a, b, c)] * 4 in degrees, thumb=(a, b, c), spread=(...)) -> finger roots and tips"""
    HS = 10.0
    def __init__(s, side=1, m=None, levels=3, name=None, puff=.05, nail=None):
        s.side = side; M = HU.Human(**{'caucasian-female-old': .4, 'caucasian-male-old': .6, 'universal-male-old-averagemuscle-maxweight': 2.4}); s.M = M; Rg = s.R = HU.Rig(M); nm = Rg.names; J = {n: (Rg.h[i].copy(), Rg.t[i].copy()) for i, n in enumerate(nm)}; hb = [i for i, n in enumerate(nm) if n.endswith('.L') and n.startswith(('finger', 'metacarpal', 'wrist', 'lowerarm02'))]; f = M.faces('body'); f = f[(Rg.W[:, hb].sum(1)[f] > .35).all(1)]; s.u, s.fc = HU.compact(M.v, f)
        W0 = J['wrist.L'][0]; d = SC.nrm(J['finger3-1.L'][0] - W0); lat = J['finger2-1.L'][0] - J['finger5-1.L'][0]; up = SC.nrm(np.cross(d, lat)); lx = SC.nrm(np.cross(up, d)); A = np.stack([lx, -d, np.cross(lx, -d)], 1); s.W0, s.A0 = W0, A; loc = lambda p: ((p - W0) @ A) * s.HS; th = loc(J['finger1-3.L'][1]); s.fz = 1.0; V0 = loc(M.v[s.u]); bk = loc(J['finger3-2.L'][0]); s.flip = np.array([1., 1, 1])
        if th[0] * side > 0: s.flip[0] = -1
        s.back = 1.0                                                                       # which way is the back of the hand: the nail side, the finger tips bend to the palm
        tip = loc(J['finger3-3.L'][1]); s.back = 1.0 if tip[2] <= bk[2] + 1e-6 else -1.0; s.flip[2] = s.back; s.neg = s.flip.prod() < 0; s.lat = lx; s.levels = levels; P0 = s._pts({}); F = s.F; n = len(P0); T3 = SC.tris(F); sm = SC.Smooth(F, n); N = SC.normals(sm(P0, 6), T3); P0 = P0 + N * puff * s.HS * .5; s.puff = puff
        dorsal = S01((N[:, 2] + .1) / .6); Y, A_ = skin(P0, F, s=.62, seed=4, lines=np.stack([np.ones(n), 0 * N[:, 0], 0 * N[:, 0]], 1)); jt = np.zeros(n)
        for i in range(1, 6):
            for k in (1, 2, 3): c = s._loc(J[f'finger{i}-{k}.L'][0]); jt = np.maximum(jt, np.exp(-(np.linalg.norm(P0 - c, axis=1) / (1.15 if k == 1 else .95)) ** 2))
        for i in range(1, 6): c = s._loc(J[f'finger{i}-3.L'][1]); jt = np.maximum(jt, .8 * np.exp(-(np.linalg.norm(P0 - c, axis=1) / 1.1) ** 2))
        A_[:, 4] = np.clip(A_[:, 4] * .7 + .6 * jt * (.4 + .6 * dorsal), 0, 1); s.dis = np.einsum('ij,ij->i', Y - P0, N)[:, None].astype(np.float32); s.o = quads(name or f'fleshhand{side}', Y, F, m, None); _attr(s.o.data, A_, P0 * .62); s.J = J; s.T3 = T3; s.all = [s.o]; s.nail = []
        for i in range(1, 6): o = CO.nail_obj(f'fleshnail{side}{i}', .80 if i > 1 else 1.0, 1.35, .28, 30 + i, nail or CO.nail_mat()); s.all.append(o); s.nail.append(o)
        s.sm = sm
    def _loc(s, p): return ((p - s.W0) @ s.A0) * s.HS * s.flip
    def _pts(s, P):
        X = s.R.pose(P) if P else s.M.v; Y, F = HU.subdivide(s._loc(X[s.u]), s.fc, s.levels)
        if not hasattr(s, 'F'): s.F = (F[:, ::-1] if s.neg else F).astype(np.int32)
        return Y.astype(np.float32)
    def pose(s, W, curl=None, thumb=(10, 15, 10), spread=(0, 0, 0, 0), wave=0.0):
        curl = curl or [(12, 18, 10)] * 4; P = {}; lx = s.A0[:, 0]; n_ = s.A0[:, 2] * s.back; sg = 1.0
        for i in range(4):
            for k in range(3): P[f'finger{i + 2}-{k + 1}.L'] = turn(lx, sg * math.radians(curl[i][k]) * s.back) @ (turn(n_, math.radians(spread[i])) if k == 0 else np.eye(3))
        d1 = SC.nrm(s.J['finger1-2.L'][0] - s.J['finger1-1.L'][0]); ta = SC.nrm(np.cross(d1, n_))
        for k in range(3): P[f'finger1-{k + 1}.L'] = turn(ta, math.radians(thumb[k]))
        X = s._pts(P); N = SC.normals(s.sm(X, 6), s.T3); X = X + N * s.puff * s.HS * .5; N = SC.normals(X, s.T3); X = X + N * s.dis; s.o.data.vertices.foreach_set('co', X.astype(np.float32).ravel()); s.o.data.update(); W = np.asarray(W, float); s.o.matrix_world = Matrix(W.tolist()); out = []
        for i in range(1, 6):
            a, b = [s._loc(s.R.J[f'finger{i}-3.L'][q]) for q in (0, 1)]; r0 = s._loc(s.R.J[f'finger{i}-1.L'][0]); t = SC.nrm(b - a); L_ = np.array((1., 0, 0)); u = SC.nrm(np.cross(np.cross(t, (0, 0, 1.)) if abs(t[2]) < .95 else np.cross(t, (0, -1., 0)), t)) if i > 1 else SC.nrm(np.cross(np.cross(t, (-.75 * s.side, 0, .65)), t)); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2] = np.cross(t, u), t, u; q = np.linalg.norm(X - (b - t * .3), axis=1) < 1.6; h = float(np.percentile((X[q] - b) @ u, 90)) if q.any() else .8; M[:3, 3] = b - t * .55 + u * (h - .50); s.nail[i - 1].matrix_world = Matrix((W @ M).tolist()); out.append(((W @ np.r_[r0, 1])[:3], (W @ np.r_[b, 1])[:3]))
        return out
    def show(s, on=True): [setattr(o, 'hide_render', not on) for o in s.all]
