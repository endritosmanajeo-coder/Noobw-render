# manyface.py - 30 Dec 2026: THE MANY, the scary one. A REAL human face (MakeHuman, CC0, the same way the Hanger was made), but wrong in another way:
# white, no nose (an eye sits there), fifteen human eyes with real lids, a smile from ear to ear with far too many teeth, long wet black hair.
#   import manyface as MF; G = MF.Many(); G.set(T, (10.2, 2.6, 6.2), k=.5, eyes=1 or list of 15, smile=1, open=.3, scare=0, target=(x, y, z)); G.park()        it looks to -x
import math, os, numpy as np, bpy, cv2
from mathutils import Vector, Matrix
import colossus as CO, sculpt as SC, human as HU
from studio import empty
D = bpy.data; PI = math.pi; S01 = CO.smooth01; EYEC = (1.271, -.674); PR = (1.14, .94); LIFT = .34
CO.KEYS.update(sad=dict(sad=1.0, lips_part=.5), gape=dict(mouth_open=1.0, retract=.6)); CO.MON.update(long=.62, thin=.02, hollow=1.05, temple=1.0, sink=.75); CO.FACE.update(old=.55, thin=1.0, age=.45)
_ms = CO.monster_shape; MZ = [-4.2]
def _shape(v, k):
    v = _ms(v, k); x, y, z = v[:, 0].copy(), v[:, 1].copy(), v[:, 2].copy(); ax = np.abs(x); lo = MZ[0] + .62; w = S01((1.30 - ax) / .55) * S01((z - lo) / .45) * S01((-.40 - z) / .6); b = -3.52 - .28 * np.clip((-.5 - z) / 3, 0, 1) + .22 * ax ** 2; v[:, 1] = y + (np.maximum(y, b) - y) * w; return v
def _widen(B, a=1.0):
    """the corners of the mouth go up to the ears"""
    x, y, z = B.T; ax = np.abs(x); c = .95; g = np.where(ax < c, (ax / c) ** 1.7, np.exp(-((ax - c) / .70) ** 2)); w = g * np.exp(-((z - MZ[0] - .20 * ax) / .62) ** 2) * S01((-y - .6) / 1.2); d = np.zeros_like(B); d[:, 0] = np.sign(x) * 1.42 * w * a; d[:, 1] = 1.12 * w * a; d[:, 2] = 1.12 * w * a; return d
CO.monster_shape, CO.widen = _shape, _widen
# the other thirteen eyes: x, z on the face, size, turned, which eye of the human it copies
EX = [(0.0, 1.14, .90, 0.0, 1), (0.0, -1.98, .78, .10, -1), (-1.74, 1.10, .62, -.28, -1), (1.78, 1.04, .68, .25, 1), (-1.00, 2.24, .60, -.12, -1), (1.06, 2.30, .66, .15, 1), (-2.42, .14, .52, -.75, -1), (2.44, .20, .50, .80, 1), (-2.06, -1.90, .60, .45, -1), (2.10, -1.84, .64, -.42, 1), (-2.02, 1.98, .38, -.45, -1), (2.12, 1.96, .36, .45, 1), (.05, 3.00, .46, .05, 1)]
def _mesh(name, P, F, m, A, rest, parent):
    d = D.meshes.new(name); n = len(P); d.vertices.add(n); d.vertices.foreach_set('co', P.astype(np.float32).ravel()); d.loops.add(F.size); d.loops.foreach_set('vertex_index', F.ravel().astype(np.int32)); d.polygons.add(len(F)); d.polygons.foreach_set('loop_start', np.arange(0, F.size, 4, dtype=np.int32)); d.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); d.update(calc_edges=True); d.materials.append(m)
    for i, nm in enumerate(('fib', 'wri', 'vein', 'ao', 'joint', 'mat', 'big', 'fine')): d.attributes.new(nm, 'FLOAT', 'POINT').data.foreach_set('value', A[:, i].astype(np.float32))
    d.attributes.new('rest', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', rest.astype(np.float32).ravel()); o = D.objects.new(name, d); bpy.context.scene.collection.objects.link(o); o.parent = parent; return o
class Many:
    NU, NL = 25, 23
    def __init__(s, levels=3, hair=True, part=1.0):
        h = CO.real_head(1); c0 = h['eyes']['helper-l-eye'].mean(0); print('eyes at', c0.round(2)); CO.HMID = CO.HMID + np.array((0, (c0[1] + CO.MON['sink'] * .62 * .93 + 2.243) / CO.HS, (c0[2] - EYEC[1]) / CO.HS)); h = CO.real_head(1); print('now', h['eyes']['helper-l-eye'].mean(0).round(2)); V, K = h['V'], h['keys']['open']; q = (np.abs(V[:, 0]) < .25) & (V[:, 1] < -2.2) & (V[:, 2] < -2.9) & (V[:, 2] > -6.5); i = np.nonzero(q)[0]; i = i[np.argsort(-V[i, 2])]; dz = K[i, 2]; j = int(np.argmin(np.diff(dz))); MZ[0] = float(V[i[j:j + 2], 2].mean()); print('mouth at', round(MZ[0], 2))
        s.r = empty('manyface', (0, -2000, 0)); s.r.rotation_mode = 'XYZ'; s.skin = CO.skin_mat('manyskin', a='#c9cbc4', b='#8d9490', vein='#34405c', deep='#0b0608', joint='#7a4a4a', wet=.55); tex = CO.eye_tex('/home/claude/p37/build/eye_many.png', seed=11, iris=.20, pup=.030, col=('#c8cbb0', '#6d6a48')); f = s.f = CO.Face(levels, s.skin, tex=tex); f.o.parent = s.r; f.o.scale = (1.14, 1, 1)
        V = (f.V + f.N0 * f.dis[:, None]).astype(np.float32); N = f.N0; K = f.K; sh = K.pop('shut'); K['shutL'] = sh * (f.V[:, :1] > 0); K['shutR'] = sh * (f.V[:, :1] <= 0)
        # ---- the face as a height field, seen from the front
        R = .04; X0, Z0 = -3.6, -8.0; W, H = 180, 310; fr = (N[:, 1] < -.10) & (V[:, 1] < -.3); G = np.full((H, W), 9.0, np.float32); np.minimum.at(G, (np.clip(((V[fr, 2] - Z0) / R).astype(int), 0, H - 1), np.clip(((V[fr, 0] - X0) / R).astype(int), 0, W - 1)), V[fr, 1]); m = (G < 5).astype(np.float32); bl = lambda a, q: cv2.GaussianBlur(a, (0, 0), q); G = np.where(m > 0, G, bl(G * m, 4) / (bl(m, 4) + 1e-4)).astype(np.float32); G5 = bl(G, 6); gz, gx = np.gradient(bl(G, 9), R)
        def at(M, x, z): u, v = np.clip((np.ravel(x) - X0) / R - .5, 0, W - 1.001), np.clip((np.ravel(z) - Z0) / R - .5, 0, H - 1.001); i, j = u.astype(int), v.astype(int); u, v = u - i, v - j; return (M[j, i] * (1 - u) + M[j, i + 1] * u) * (1 - v) + (M[j + 1, i] * (1 - u) + M[j + 1, i + 1] * u) * v
        nor = lambda x, z: (lambda n: n / np.linalg.norm(n, axis=1)[:, None])(np.stack([.42 * at(gx, x, z), -np.ones(np.size(x)), .42 * at(gz, x, z)], 1))          # a little flatter than the skin: all of them look out of the window
        tp = {}
        for sg in (-1, 1):                                                       # the real eye of the human with its lids, cut out as a patch
            dx, dz_ = V[:, 0] - EYEC[0] * sg, V[:, 2] - EYEC[1]; rh = np.hypot(dx / PR[0], dz_ / PR[1]); kv = (rh < 1) & (V[:, 1] < -1.25); fs = f.F[kv[f.F].all(1)]; u, fi = HU.compact(V, fs); a, b, y, rho = dx[u], dz_[u], V[u, 1], rh[u]; Q = lambda a, b: np.stack([np.ones_like(a), a, b, a * a, b * b, a * b], 1); ri = (rho > .80) & (N[u, 1] < -.1); co = np.linalg.lstsq(Q(a[ri], b[ri]), y[ri], rcond=None)[0]; w = 1 - S01((rho - .60) / .38); hh = -(y - Q(a, b) @ co) * w - .07 * (1 - w); tp[sg] = dict(u=u, F=fi, a=a, b=b, h=hh, w=w, A=f.A[u].copy(), sh=sh[u] * w[:, None], wi=K['wide'][u] * w[:, None], h0=float(-(-2.243 - co[0])), r=.6305)
        s.pt = []; e0 = f.eyes[0].data.materials[0]; f.eyes[1].data.materials[0] = e0; s.em = e0
        for i, (x0, z0, k, ro, sg) in enumerate(EX):
            q = tp[sg]; ca, sa = math.cos(ro), math.sin(ro); X, Z = x0 + k * (q['a'] * ca - q['b'] * sa), z0 + k * (q['a'] * sa + q['b'] * ca); n = nor(X, Z); P = np.stack([X, at(G5, X, Z), Z], 1) + n * (q['h'] * k + LIFT * k * q['w'])[:, None]; nc = nor([x0], [z0])[0]; uc = np.array((ca, 0, sa)); uc = uc - nc * (uc @ nc); uc /= np.linalg.norm(uc); vc = np.array((-sa, 0, ca)); vc = vc - nc * (vc @ nc) - uc * (vc @ uc); vc /= np.linalg.norm(vc); fr3 = lambda d: k * (d[:, :1] * uc + d[:, 2:3] * vc - d[:, 1:2] * nc)
            A = q['A'] * q['w'][:, None]; A[:, 3] = .82 * q['A'][:, 3] * (1 - S01((np.hypot(q['a'] / PR[0], q['b'] / PR[1]) - .34) / .52)); A[:, 6] = SC.noise(P.astype(np.float32), .30, 3); A[:, 7] = q['A'][:, 7]; o = _mesh(f'many_eye{i}', P, q['F'], s.skin, A, P, f.o); c = np.array((x0, float(at(G5, [x0], [z0])[0]), z0)) + nc * (q['h0'] * k + LIFT * k); e = CO.eyeball(f'many_ball{i}', q['r'] * k, tex, f.o, tuple(c), 40); e.data.materials[0] = e0; near = np.argsort(((f.V - c) ** 2).sum(1))[:60]; s.pt.append(dict(o=o, P=P.astype(np.float32), sh=fr3(q['sh']).astype(np.float32), wi=fr3(q['wi']).astype(np.float32), e=e, c=c, near=near, k=k))
            dx, dz_ = f.V[:, 0] - x0, f.V[:, 2] - z0; rf = np.hypot((dx * ca + dz_ * sa) / (PR[0] * k), (-dx * sa + dz_ * ca) / (PR[1] * k)); f.V[:, 1] += (.62 * k * (1 - S01((rf - .50) / .34)) * (f.V[:, 1] < -.3)).astype(np.float32)
        # ---- the edge of the lips: pairs of points that part when the mouth opens
        KO = K['open'][:, 2]; U, L = [], []
        for x in np.linspace(-.93, .93, 41):
            q = np.nonzero((np.abs(f.V[:, 0] - x) < .035) & (np.abs(f.V[:, 2] - MZ[0]) < .55))[0]
            if len(q) < 6: continue
            yf = f.V[q, 1].min(); q = q[f.V[q, 1] < yf + .32]; q = q[np.argsort(-f.V[q, 2])]; g = np.diff(KO[q]); j = int(np.argmin(g))
            if g[j] > -.05: continue
            U.append(q[max(0, j - 1)]); L.append(q[min(len(q) - 1, j + 2)])
        s.U, s.L = np.array(U), np.array(L); print('lip points', len(U)); yy = at(G5, f.V[:, 0], f.V[:, 2]); ins = (np.abs(f.V[:, 0]) < 1.25) & (np.abs(f.V[:, 2] - MZ[0]) < 1.5) & (f.V[:, 1] > yy + .42) & (f.V[:, 1] < 1.8); A = f.A.copy(); A[ins, 3] = 1.0; f.d.attributes['ao'].data.foreach_set('value', A[:, 3].astype(np.float32)); [setattr(o, 'hide_render', True) for o, _, _ in f.teeth]
        # ---- far too many teeth
        nt = s.NU + s.NL; ang = np.linspace(0, 2 * PI, 10, endpoint=False); s.ring = np.stack([np.sign(np.cos(ang)) * np.abs(np.cos(ang)) ** .6, np.sign(np.sin(ang)) * np.abs(np.sin(ang)) ** .7], 1); s.lev = np.array([(0, .80), (.30, 1.0), (.68, .98), (.90, .82), (1.0, .42)]); nl, na = len(s.lev), 10; F = []; r = np.random.default_rng(6); s.jit = r.normal(0, 1, (nt, 4))
        for t in range(nt):
            b = t * (nl * na + 1); F += [(b + i * na + j, b + i * na + (j + 1) % na, b + (i + 1) * na + (j + 1) % na, b + (i + 1) * na + j) for i in range(nl - 1) for j in range(na)] + [(b + (nl - 1) * na + j, b + (nl - 1) * na + (j + 1) % na, b + nl * na) for j in range(na)]
        d = D.meshes.new('many_teeth'); d.from_pydata([(0, 0, 0)] * (nt * (nl * na + 1)), [], F); d.polygons.foreach_set('use_smooth', [True] * len(F)); ga = np.tile(np.r_[np.repeat(s.lev[:, 0], na), 1.0], nt); d.attributes.new('g', 'FLOAT', 'POINT').data.foreach_set('value', ga.astype(np.float32)); tm = D.materials.new('many_tooth'); tm.use_nodes = True; nt_ = tm.node_tree; b = nt_.nodes['Principled BSDF']; a_ = nt_.nodes.new('ShaderNodeAttribute'); a_.attribute_name = 'g'; cr = nt_.nodes.new('ShaderNodeValToRGB'); el = cr.color_ramp.elements; el[0].color = (*CO.lin('#3a1a14'), 1); el[0].position = .05; el[1].color = (*CO.lin('#d9cda4'), 1); el[1].position = .5; nt_.links.new(a_.outputs['Fac'], cr.inputs[0]); nt_.links.new(cr.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .25; b.inputs['Coat Weight'].default_value = .9; b.inputs['Coat Roughness'].default_value = .08; d.materials.append(tm); s.t = D.objects.new('many_teeth', d); bpy.context.scene.collection.objects.link(s.t); s.t.parent = f.o
        s.M = None
        if hair: s._hair(part)
        else: s._hood()
        s.all = [o for o in s.r.children_recursive]; s.park()
    def _hair(s, part=1.0):
        import longhair as LH
        s.M = LH.Mane(*CO.scalp(7000), part=part, cover=0, hairs=15000, guides=320, strings=1300, length=(15, 20), rad=.011); s.PH = np.diag([8.0 * 1.14, 8.0, 8.0, 1.0]); s.M.start(s.PH, settle=1.6, T=0.0, colliders=[]); s.M.draw(); s.ho = s.M.hair; s.ho.parent = s.r; s.ho.matrix_parent_inverse = Matrix.Identity(4); s.ho.matrix_basis = Matrix.Diagonal((1 / 8, 1 / 8, 1 / 8, 1))
    def _hood(s, n=120, m=26):
        """cheap black hair: a dark mass behind the head and wet strands that hang down beside the face"""
        from cast import obj, sphere_mesh
        bk = D.materials.new('many_hood'); bk.use_nodes = True; b = bk.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.0012, .0012, .002, 1); b.inputs['Roughness'].default_value = 1.0; b.inputs['Specular IOR Level'].default_value = 0; h = obj('many_hood', sphere_mesh(1, 40), (0, 2.2, -.6), (0, 0, 0), s.f.o, bk, scale=(3.9, 2.6, 5.4)); obj('many_hood2', sphere_mesh(1, 40), (0, 2.6, -6.0), (0, 0, 0), s.f.o, bk, scale=(4.6, 2.2, 5.0))
        r = np.random.default_rng(12); s.hn, s.hm = n, m; sg = np.where(np.arange(n) % 2, 1.0, -1.0); a = np.abs(r.normal(0, 1, n)); u = np.linspace(0, 1, m)[None]; out = (2.75 + .55 * np.minimum(a, 2.2))[:, None]; x = sg[:, None] * (1.3 + (out - 1.3) * np.minimum(1, u * 3.2) ** .7 + .22 * np.sin(u * 5 + r.random((n, 1)) * 6) * u + r.normal(0, .16, (n, 1))); y = (-2.2 + 1.5 * np.minimum(a, 2.0))[:, None] - .5 * np.sin(np.minimum(1, u * 2.2) * PI) + .15 * np.sin(u * 7 + r.random((n, 1)) * 6); z = 4.5 - u * (9.5 + 4.5 * r.random((n, 1))); s.hC = np.stack([x, y, z], -1); s.hr = (r.uniform(.035, .10, (n, 1)) * (1 - .8 * u ** 2.5)); s.hp = r.random((n, 1)) * 6.28; q = 6; F = [(i * m * q + j * q + c, i * m * q + j * q + (c + 1) % q, i * m * q + (j + 1) * q + (c + 1) % q, i * m * q + (j + 1) * q + c) for i in range(n) for j in range(m - 1) for c in range(q)]
        d = D.meshes.new('many_hair'); d.from_pydata([(0, 0, 0)] * (n * m * q), [], F); d.polygons.foreach_set('use_smooth', [True] * len(F)); w = D.materials.new('many_wet'); w.use_nodes = True; b = w.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.004, .004, .006, 1); b.inputs['Roughness'].default_value = .32; b.inputs['Coat Weight'].default_value = .7; d.materials.append(w); s.hh = D.objects.new('many_hair', d); bpy.context.scene.collection.objects.link(s.hh); s.hh.parent = s.f.o; an = np.linspace(0, 2 * PI, q, endpoint=False); s.ha = np.stack([np.cos(an), np.sin(an)], 1)
    def _sway(s, T, blow=0.0):
        u = np.linspace(0, 1, s.hm)[None]; C = s.hC.copy(); C[..., 0] += .22 * u ** 2 * np.sin(T * 1.5 + s.hp) + .10 * u * np.sin(T * 3.1 + 2 * s.hp); C[..., 1] += .12 * u * np.sin(T * 1.9 + s.hp) - blow * u ** 1.5 * (2.5 + np.sin(s.hp)); C[..., 2] += blow * u ** 2 * 4.0; V = np.repeat(C[:, :, None], 6, 2); V[..., 0] += s.ha[None, None, :, 0] * s.hr[..., None]; V[..., 1] += s.ha[None, None, :, 1] * s.hr[..., None]; s.hh.data.vertices.foreach_set('co', V.astype(np.float32).ravel()); s.hh.data.update()
    def park(s): s.r.location = (0, -2000, 0); s.show(False)
    def show(s, on):
        if getattr(s, 'on', None) != on: s.on = on; tt = {q[0].name for q in s.f.teeth}; [setattr(o, 'hide_render', not on) for o in s.all if o.name not in tt]
    def glow(s, g):
        """the eyes shine a little in the dark"""
        s.em.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = g
    def set(s, T, loc, k=.5, rz=0.0, tilt=0.0, nod=0.0, eyes=1.0, smile=1.0, open=.3, scare=0.0, target=None, pup=.030, blink=1.0, shake=1.0, blow=0.0):
        s.show(True)
        if s.M is None: s._sway(T, blow)
        s.r.location = loc; s.r.scale = (k,) * 3; s.r.rotation_euler = (nod, tilt, -PI / 2 + rz); f = s.f; ey = list(eyes) if hasattr(eyes, '__len__') else [eyes] * 15; cl = []
        for i in range(15): ph = (i * 2.399) % 2.7; cl.append(1 - ey[i] * (1 - blink * (1 - scare) * math.exp(-(((T * .8 + ph) % 2.7 - 1.3) / .05) ** 2)))
        w = 1.1 * scare; j = shake * np.sin(T * 61.0); X = f.set(shutL=cl[0] - .25 * scare, shutR=cl[1] - .25 * scare, wide=w + .15, smile=smile * (1 - scare), wide_mouth=smile * (1 - .80 * scare), sad=1.25 * scare, open=open * (1 - scare) + scare * (.62 + .16 * j)); s.r.update_matrix_world() if hasattr(s.r, 'update_matrix_world') else None
        for q, c in zip(s.pt, cl[2:]): dv = (X[q['near']] - f.V[q['near']]).mean(0); q['o'].data.vertices.foreach_set('co', (q['P'] + q['sh'] * (c - .25 * scare) + q['wi'] * (w + .15) + dv).astype(np.float32).ravel()); q['o'].data.update(); q['e'].location = tuple(q['c'] + dv)
        if target is not None:
            Mi = (Matrix.LocRotScale(Vector(loc), s.r.rotation_euler, Vector((k, k, k))) @ Matrix.Diagonal((1.14, 1, 1, 1))).inverted(); g = Mi @ Vector(target)
            for e in list(f.eyes) + [q['e'] for q in s.pt]: v = (g - e.location).normalized(); a = max(-.62, min(.62, math.atan2(v.x, -v.y))); b = max(-.45, min(.45, math.asin(max(-1, min(1, v.z))))); e.rotation_euler = (-b, 0, a)
        f.pupil(pup); s._teeth(X, open)
    def _teeth(s, X, open):
        U, L = X[s.U], X[s.L]; o = np.argsort(U[:, 0]); U = U[o]; L = L[np.argsort(L[:, 0])]; sm = lambda a: np.stack([np.convolve(np.pad(a[:, c], 3, 'edge'), np.ones(7) / 7, 'valid') for c in range(3)], 1); U, L = sm(U), sm(L)
        def par(C, u): l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; u = u * l[-1]; return np.stack([np.interp(u, l, C[:, c]) for c in range(3)], 1), l[-1]
        O = []; nl = len(s.lev)
        for n, C, E, dn, b in ((s.NU, U, L, -1, 0), (s.NL, L, U, 1, s.NU)):
            u = (np.arange(n) + .5) / n; P, ln = par(C, u); Q, _ = par(E, u); tg = np.gradient(P, axis=0); tg[:, 2] *= .5; tg /= np.linalg.norm(tg, axis=1)[:, None] + 1e-9; nn = np.stack([tg[:, 1], -tg[:, 0], 0 * u], 1); nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-9; J = s.jit[b:b + n]; gap = np.abs(P[:, 2] - Q[:, 2]); hl = (.60 * gap + .16) * (1 + .13 * J[:, 0]); wd = ln / n * .53 * (1 + .10 * J[:, 1]); up = np.array((0, 0, dn)) + .10 * J[:, 2:3] * tg; root = P - nn * .16 - np.array((0, 0, dn)) * .13
            for i in range(n):
                for g, q in s.lev: O.append(root[i] + up[i] * hl[i] * g + (s.ring[:, :1] * tg[i] * wd[i] + s.ring[:, 1:] * nn[i] * wd[i] * .55) * q)
                O.append((root[i] + up[i] * hl[i] * 1.02)[None])
        s.t.data.vertices.foreach_set('co', np.concatenate(O).astype(np.float32).ravel()); s.t.data.update()
