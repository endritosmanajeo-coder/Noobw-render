# boneman.py - 30 Dec 2026: NINE NINE NINE, a giant made of 999 real human bones (shapes: MyoHub/myo_sim, Apache 2.0, see bones.py).
# One huge skull. In its eye holes sit two small skulls with living eyes, and THEY speak. Its teeth are fingers. A crown of hands. A neck like a centipede. All heads turn at the same time.
import math, numpy as np, bpy, bones as BN
from mathutils import Vector, Matrix, Quaternion
D = bpy.data; PI = math.pi
lin = lambda h: tuple(((int(h[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 if int(h[i:i + 2], 16) / 255 > .04045 else int(h[i:i + 2], 16) / 255 / 12.92 for i in (1, 3, 5))
def T_(x, y, z): m = np.eye(4); m[:3, 3] = (x, y, z); return m
def S_(a, b=None, c=None): b = a if b is None else b; c = a if c is None else c; return np.diag([a, b, c, 1.0])
def R_(ax, a): c, s = math.cos(a), math.sin(a); m = np.eye(4); i, j = ((1, 2), (2, 0), (0, 1))['xyz'.index(ax)]; m[i, i] = m[j, j] = c; m[i, j] = -s; m[j, i] = s; return m
def look(p, to, up=(0, 0, 1)):
    """a frame at p whose -y looks at `to`"""
    y = np.asarray(p, float) - np.asarray(to, float); y /= np.linalg.norm(y) + 1e-9; x = np.cross(y, up); x /= np.linalg.norm(x) + 1e-9; z = np.cross(x, y); m = np.eye(4); m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = x, y, z, p; return m
def along(a, b, hint=(0, -1, 0)):
    """a frame at a whose -z runs to b; returns the frame and the length"""
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; L = np.linalg.norm(d) + 1e-9; z = -d / L; y = -np.asarray(hint, float); y = y - z * (y @ z); n = np.linalg.norm(y); y = y / n if n > 1e-4 else np.cross(z, (1, 0, 0)); x = np.cross(y, z); m = np.eye(4); m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = x, y, z, a; return m, L
def bone_mat(name='bone', hi='#e6dcc0', mid='#ab946c', dirt='#22150b', deep='#040302', rough=.55, crack=1.0, scale=1.0):
    """old bone: dirt in every hollow, stains, thin cracks, tiny pores"""
    m = D.materials.new(name); m.use_nodes = True; N = m.node_tree; b = N.nodes['Principled BSDF']; A = lambda n: (lambda q: (setattr(q, 'attribute_name', n), q)[1])(N.nodes.new('ShaderNodeAttribute')).outputs; L = N.links.new
    def math_(op, a, c, k=None): q = N.nodes.new('ShaderNodeMath'); q.operation = op; q.use_clamp = True; [L(v, q.inputs[i]) if hasattr(v, 'links') else setattr(q.inputs[i], 'default_value', v) for i, v in enumerate((a, c) if k is None else (a, c, k))]; return q.outputs[0]
    def mix(f, a, c): q = N.nodes.new('ShaderNodeMix'); q.data_type = 'RGBA'; L(f, q.inputs[0]) if hasattr(f, 'links') else setattr(q.inputs[0], 'default_value', f); [L(v, q.inputs[i]) if hasattr(v, 'links') else setattr(q.inputs[i], 'default_value', (*lin(v), 1)) for i, v in ((6, a), (7, c))]; return q.outputs[2]
    rest = A('rest')['Vector']; oi = N.nodes.new('ShaderNodeObjectInfo').outputs['Random']; ad = N.nodes.new('ShaderNodeVectorMath'); ad.operation = 'ADD'; L(rest, ad.inputs[0]); cv = N.nodes.new('ShaderNodeCombineXYZ'); L(math_('MULTIPLY', oi, 1.0), cv.inputs[0]); mu = N.nodes.new('ShaderNodeVectorMath'); mu.operation = 'SCALE'; L(cv.outputs[0], mu.inputs[0]); mu.inputs[3].default_value = 40; L(mu.outputs[0], ad.inputs[1]); P = ad.outputs[0]
    def noise(s, d=5, r=.6): q = N.nodes.new('ShaderNodeTexNoise'); L(P, q.inputs['Vector']); q.inputs['Scale'].default_value = s * scale; q.inputs['Detail'].default_value = d; q.inputs['Roughness'].default_value = r; return q.outputs['Fac' if 'Fac' in q.outputs else 0]
    def ramp(x, a, c): q = N.nodes.new('ShaderNodeMapRange'); L(x, q.inputs[0]); q.inputs[1].default_value = a; q.inputs[2].default_value = c; q.interpolation_type = 'SMOOTHSTEP'; return q.outputs[0]
    cav, ao = A('cav')['Fac'], A('ao')['Fac']; col = mix(ramp(noise(2.2), .34, .70), mid, hi); col = mix(math_('MULTIPLY', ramp(noise(7.0, 7, .7), .52, .74), .55), col, '#5a3f22'); col = mix(math_('MULTIPLY', ramp(cav, .05, .85), .80), col, dirt)
    vo = N.nodes.new('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = 2.6 * scale; wa = N.nodes.new('ShaderNodeVectorMath'); wa.operation = 'ADD'; L(P, wa.inputs[0]); nc = N.nodes.new('ShaderNodeTexNoise'); L(P, nc.inputs['Vector']); nc.inputs['Scale'].default_value = 5 * scale; sc = N.nodes.new('ShaderNodeVectorMath'); sc.operation = 'SCALE'; sc.inputs[3].default_value = .34 / scale; L(nc.outputs['Color'], sc.inputs[0]); L(sc.outputs[0], wa.inputs[1]); L(wa.outputs[0], vo.inputs['Vector']); ck = math_('MULTIPLY', math_('SUBTRACT', 1.0, ramp(vo.outputs['Distance'], .0, .016)), ramp(noise(1.1, 2), .50, .62)); col = mix(math_('MULTIPLY', ck, .85 * crack), col, '#120a05'); col = mix(ramp(ao, .42, .95), col, deep); L(col, b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = .35; bu = N.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = .5; bu.inputs['Distance'].default_value = .03; h = N.nodes.new('ShaderNodeMath'); h.operation = 'SUBTRACT'; L(noise(26, 6, .75), h.inputs[0]); L(math_('MULTIPLY', ck, .9 * crack), h.inputs[1]); L(h.outputs[0], bu.inputs['Height']); L(bu.outputs[0], b.inputs['Normal']); return m
def eye_mat(name='boneeye', col='#e9e4d2', iris='#8aa0a0', glow=.5):
    """a real wet eye: white, a pale iris, a pupil like a pin (the front looks to -y)"""
    m = D.materials.new(name); m.use_nodes = True; N = m.node_tree; b = N.nodes['Principled BSDF']; L = N.links.new; g = N.nodes.new('ShaderNodeTexCoord'); s = N.nodes.new('ShaderNodeSeparateXYZ'); L(g.outputs['Object'], s.inputs[0]); r = N.nodes.new('ShaderNodeVectorMath'); r.operation = 'LENGTH'; c = N.nodes.new('ShaderNodeCombineXYZ'); L(s.outputs[0], c.inputs[0]); L(s.outputs[2], c.inputs[1]); L(c.outputs[0], r.inputs[0]); q = N.nodes.new('ShaderNodeValToRGB'); e = q.color_ramp.elements; e[0].position = .15; e[0].color = (0, 0, 0, 1); e[1].position = .19; e[1].color = (*lin(iris), 1)
    for p, h in ((.42, iris), (.47, '#2a2f30'), (.53, col), (.80, '#e0d2b8'), (1.0, '#b9a088')): k = e.new(p); k.color = (*lin(h), 1)
    L(r.outputs['Value'], q.inputs[0]); L(q.outputs[0], b.inputs['Base Color']); L(q.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = glow; b.inputs['Roughness'].default_value = .08; b.inputs['Coat Weight'].default_value = 1.0; return m
# ---- the parts as Blender meshes, shared by all copies
class Parts:
    def __init__(s, mat, big):
        s.P = BN.parts(); s.m, s.big, s.me = mat, big, {}
    def mesh(s, k, warp=None, name=None):
        n = name or k
        if n in s.me: return s.me[n]
        p = s.P[k]; V = p['V'].copy(); V = warp(V) if warp else V; d = D.meshes.new('b_' + n); F = p['F']; d.vertices.add(len(V)); d.vertices.foreach_set('co', V.astype(np.float32).ravel()); d.loops.add(F.size); d.loops.foreach_set('vertex_index', F.ravel()); d.polygons.add(len(F)); d.polygons.foreach_set('loop_start', np.arange(0, F.size, 3, dtype=np.int32)); d.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); d.update(calc_edges=True)
        for a in ('cav', 'ao'): d.attributes.new(a, 'FLOAT', 'POINT').data.foreach_set('value', p[a].astype(np.float32))
        d.attributes.new('rest', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', p['V'].astype(np.float32).ravel()); d.materials.append(s.big if k.isupper() else s.m); s.me[n] = d; return d
SOCK = np.array((.345, -.50, .165))                                                       # middle of the giant's eye hole (decimetres), mirrored for the other side
def warp_skull(V):
    """the giant's skull: longer, narrower at the temples, eye holes much too big"""
    V = V.copy(); x, y, z = V[:, 0], V[:, 1], V[:, 2]; ax = np.abs(x); fr = np.clip((-y - .05) / .25, 0, 1)
    for sg in (-1, 1): dx, dz = x - SOCK[0] * sg, z - SOCK[2]; r = np.hypot(dx / 1.02, dz / .92) + 1e-6; k = .34 * np.exp(-((r - .155) / .17) ** 2) * fr * np.clip(r / .07, 0, 1); V[:, 0] += dx / r * k * .33; V[:, 2] += dz / r * k * .36
    up = np.clip((z - .30) / .8, 0, 1); V[:, 2] += .34 * up ** 1.3; V[:, 0] *= 1 - .10 * np.clip((z - .1) / .6, 0, 1) * np.clip(1 - np.abs(z - .55) / .6, 0, 1); V[:, 2] -= .10 * np.clip((-z - .05) / .4, 0, 1); return V
def warp_jaw(V): V = V.copy(); V[:, 2] -= .10 + .14 * np.clip((-V[:, 2] - .30) / .5, 0, 1); V[:, 0] *= 1 + .06 * np.clip(-V[:, 2] / .8, 0, 1); return V
# ---- small maths for a thousand bones at once
def quat(M):
    """(n,4,4) -> places, quaternions (w,x,y,z), sizes"""
    S = np.linalg.norm(M[:, :3, :3], axis=1); R = M[:, :3, :3] / S[:, None, :]; t = np.trace(R, axis1=1, axis2=2); q = np.stack([1 + t, 1 + R[:, 0, 0] - R[:, 1, 1] - R[:, 2, 2], 1 - R[:, 0, 0] + R[:, 1, 1] - R[:, 2, 2], 1 - R[:, 0, 0] - R[:, 1, 1] + R[:, 2, 2]], 1); k = q.argmax(1); a, b, c = R[:, 2, 1] - R[:, 1, 2], R[:, 0, 2] - R[:, 2, 0], R[:, 1, 0] - R[:, 0, 1]; d, e, f = R[:, 1, 0] + R[:, 0, 1], R[:, 0, 2] + R[:, 2, 0], R[:, 2, 1] + R[:, 1, 2]
    Q = np.select([k[:, None] == i for i in range(4)], [np.stack(v, 1) for v in ((q[:, 0], a, b, c), (a, q[:, 1], d, e), (b, d, q[:, 2], f), (c, e, f, q[:, 3]))]); return M[:, :3, 3].copy(), Q / np.linalg.norm(Q, axis=1)[:, None], S
def unquat(p, q, s):
    w, x, y, z = q.T; M = np.zeros((len(p), 4, 4)); M[:, 3, 3] = 1; R = np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w), 2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w), 2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], 1).reshape(-1, 3, 3); M[:, :3, :3] = R * s[:, None, :]; M[:, :3, 3] = p; return M
def slerp(a, b, u):
    d = (a * b).sum(1); b = np.where(d[:, None] < 0, -b, b); d = np.abs(d).clip(0, .99999); th = np.arccos(d); sn = np.sin(th) + 1e-9; q = (np.sin((1 - u) * th) / sn)[:, None] * a + (np.sin(u * th) / sn)[:, None] * b; return q / np.linalg.norm(q, axis=1)[:, None]
def spline(P, n):
    """n places on a smooth way through the points P, evenly spread, and the direction at each"""
    P = np.asarray(P, float); m = len(P); u = np.linspace(0, m - 1, 40 * m); k = np.minimum(u.astype(int), m - 2); f = (u - k)[:, None]; g = lambda i: P[np.clip(i, 0, m - 1)]; a, b, c, d = g(k - 1), g(k), g(k + 1), g(k + 2); C = .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; s = np.linspace(0, L[-1], n); X = np.stack([np.interp(s, L, C[:, i]) for i in range(3)], 1); t = np.gradient(X, axis=0) if n > 1 else np.array([C[-1] - C[0]]); return X, t / np.linalg.norm(t, axis=1)[:, None], L[-1]
MCL, PHL = (.68, .65, .57, .53), ((.40, .25, .17), (.46, .30, .18), (.43, .29, .18), (.34, .20, .16)); MCX = (-.27, -.09, .09, .25)
def gaze(p, to, f, mx=.44):
    """where an eye can really look: not further than mx to the side of the direction f of its head"""
    f = f / np.linalg.norm(f); d = np.asarray(to, float) - p; d /= np.linalg.norm(d) + 1e-9; c = float(np.clip(d @ f, -1, 1)); a = math.acos(c)
    if a <= mx: return p + d * 5
    g = d - f * c; n = np.linalg.norm(g); return p + 5 * (f * math.cos(mx) + g / (n + 1e-9) * math.sin(mx))
class Nine:
    K = 2.06
    def __init__(s, arms=8, crown=9, warts=14, neck=26, cages=3, col=None, seed=7):
        s.pt = Parts(bone_mat('bone'), bone_mat('bigbone', scale=.8)); s.rn = np.random.default_rng(seed); s.o, s.nm, s.balls = [], [], []; s.col = col or bpy.context.scene.collection; N = s.new; s.eye = eye_mat(); J = lambda q: [N(k) for k in q]; hand = lambda: J([k for i in range(4) for k in (FM[i], *BN.PHAL[i])] + ['1mc', 'thumbprox', 'thumbdist'] + list(BN.CARP)); FM = BN.FINGER; r = s.rn
        s.sk, s.jw = N('SKULL', warp_skull), N('JAW', warp_jaw); s.ey = [J(('skull', 'jaw')) for _ in range(2)]; s.th = [[J(BN.PHAL[int(r.integers(0, 4))]) for _ in range(n)] for n in (10, 9)]; s.cr = [dict(f=J(('radius', 'ulna')), h=hand()) for _ in range(crown)]; s.nk = [J((f'vt{2 + i % 9}', 'rib20' if i % 2 else 'rib22', 'rib21' if i % 2 else 'rib23')) for i in range(neck)]
        s.cg = [dict(v=J([f'vt{i}' for i in range(12)]), r=J([f'rib{i:02d}' for i in range(24)]), sc=J(('scapL', 'scapR', 'clavL', 'clavR'))) for _ in range(cages)]; s.lu = J([f'vl{i % 5}' for i in range(10)] + ['sacrum', 'l_pelvis', 'r_pelvis']); s.ar = [dict(u=N('humerus'), m=N('r_femur' if i % 2 else 'humerus'), f=J(('radius', 'ulna')), h=hand()) for i in range(arms)]; s.wt = [J(['skull', 'jaw'] + [f'vc{1 + j % 6}' for j in range(8)]) for _ in range(warts)]
        bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=18, radius=1); b = bpy.context.object; me = b.data; D.objects.remove(b); me.materials.append(s.eye); [setattr(p, 'use_smooth', True) for p in me.polygons]
        for i in range(4 + 2 * warts): o = D.objects.new('nine_ball', me); s.col.objects.link(o); o.visible_shadow = False; s.balls.append(o)
        s.n = len(s.o); s.M = np.tile(np.eye(4), (s.n, 1, 1)); s.B = np.tile(np.eye(4), (len(s.balls), 1, 1)); s.jit = r.normal(0, 1, (s.n, 4)); s.all = s.o + s.balls; print('bones', s.n)
    def new(s, k, warp=None): o = D.objects.new('nine_' + k, s.pt.mesh(k, warp)); s.col.objects.link(o); s.o.append(o); s.nm.append(k); return len(s.o) - 1
    # ---- parts
    def _finger(s, ix, W, ln, a, k):
        """three bones, bent by a[0..2] towards the palm (-y)"""
        for i, l, b in zip(ix, ln, a): W = W @ R_('x', -b); s.M[i] = W @ s.Z90 @ S_(k); W = W @ T_(0, 0, -l * k)
        return W
    Z90 = R_('z', PI / 2)
    def hand(s, ix, W, k, curl=.3, spread=.12, side=1, thumb=.5, T=0.0, wig=0.0, seed=0):
        """W: the wrist, fingers along -z, palm to -y. curl: one number or five (0 straight, 1 fist)"""
        c = list(curl) if hasattr(curl, '__len__') else [curl] * 5; tips = []
        for f in range(4):
            q = ix[4 * f:4 * f + 4]; sp = (f - 1.4) * spread * side; w = wig * math.sin(T * (3.1 + .4 * f) + f * 1.3 + seed); B = W @ T_(MCX[f] * side * k, 0, -.30 * k) @ R_('y', -sp * .5); s.M[q[0]] = B @ T_(0, 0, -MCL[f] * .5 * k) @ s.Z90 @ S_(k); g = c[f] + w; tips.append(s._finger(q[1:], B @ T_(0, 0, -MCL[f] * k) @ R_('y', -sp), PHL[f], (1.45 * g, 1.75 * g, 1.15 * g), k))
        g = c[4] + wig * .6 * math.sin(T * 2.7 + seed); B = W @ T_(-.30 * side * k, -.08 * k, -.22 * k) @ R_('y', .75 * side * (1 - .5 * g)) @ R_('x', -.35 - .5 * g); s.M[ix[16]] = B @ S_(k); B = B @ T_(0, 0, -.36 * k) @ R_('x', -.35 * g); s.M[ix[17]] = B @ S_(k); B = B @ T_(0, 0, -.31 * k) @ R_('x', -.8 * g); s.M[ix[18]] = B @ S_(k); tips.append(B @ T_(0, 0, -.18 * k))
        for j, i in enumerate(ix[19:27]): s.M[i] = W @ T_((-.20 + .135 * (j % 4)) * side * k, 0, (-.06 - .13 * (j // 4)) * k) @ R_('z', 1.1 * j) @ S_(k)
        return [t[:3, 3] for t in tips]
    def fore(s, ix, a, b, hint, k):
        """two bones from the elbow a to the wrist b; returns the wrist frame"""
        W, L = along(a, b, hint); z = L / 2.45; [s.M.__setitem__(i, W @ T_(dx * k, 0, 0) @ S_(k, k, z)) for i, dx in zip(ix, (.13, -.10))]; w = W.copy(); w[:3, 3] = b; return w
    def long(s, i, a, b, hint, k, ln): W, L = along(a, b, hint); s.M[i] = W @ S_(k, k, L / ln)
    def arm(s, i, sh, wr, bend, F, Nr, k=1.0, curl=.3, side=1, T=0.0, wig=0.0, spread=.14, ln=(3.4, 3.2, 2.6)):
        """shoulder, wrist, which way the elbows go, where the fingers point, where the palm looks"""
        a = s.ar[i]; S, W = np.asarray(sh, float), np.asarray(wr, float); v = W - S; D_ = np.linalg.norm(v) + 1e-6; t = sum(ln) * k; h = np.asarray(bend, float); h = h - v * (h @ v) / D_ ** 2; h /= np.linalg.norm(h) + 1e-9; f1, f2 = ln[0] / sum(ln), (ln[0] + ln[1]) / sum(ln); lo, hi = 0.0, t
        for _ in range(18):
            m = .5 * (lo + hi); E1, E2 = S + v * f1 * .8 + h * m, S + v * (f2 * .92 + .06) + h * m * .72; q = np.linalg.norm(E1 - S) + np.linalg.norm(E2 - E1) + np.linalg.norm(W - E2); lo, hi = (m, hi) if q < t else (lo, m)
        s.long(a['u'], S, E1, h, 1.12 * k, 3.05); s.long(a['m'], E1, E2, h, 1.0 * k, 4.3 if i % 2 else 3.05); s.fore(a['f'], E2, W, h, 1.12 * k); w, _ = along(W, W + np.asarray(F, float), Nr); return s.hand(a['h'], w, 1.9 * k, curl, spread, side, .5, T, wig, i), E1, E2
    def cage(s, c, W, k, splay=.5, T=0.0, breath=.05):
        q = s.cg[c]; P = s.pt.P; c0 = np.array((0, .1, 2.9)); G = W @ S_(k)
        for i in q['v'] + q['sc']: s.M[i] = G @ T_(*(P[s.nm[i]]['at'] - c0))
        for j, i in enumerate(q['r']): a = P[s.nm[i]]['at'] - c0; sg = 1 if a[0] > 0 else -1; pv = np.array((.28 * sg, .50, a[2] + .30)); th = sg * (splay * (1 + .10 * s.jit[i, 0]) + breath * math.sin(T * 2.1 - j * .25)); s.M[i] = G @ T_(*pv) @ R_('z', th) @ R_('y', -.10 * sg * splay * s.jit[i, 1]) @ T_(*(a - pv))
    # ---- everything
    def head(s, W, jaw=5, teeth=0.0, eL=None, eR=None, jL=0.0, jR=0.0, T=0.0, es=.60, crown=1.0, wave=.25, reach=1.0, eup=None, wide=1.0, dead=0.0):
        """W: frame of the giant's skull (looks to -y). eL, eR: what the two eyes look at. jL, jR: their little jaws. teeth 0 folded .. 1 stretched out"""
        K = s.K; H = W @ S_(K); JW = H @ T_(0, 0, .0) @ R_('x', math.radians(jaw)); s.M[s.sk] = H; s.M[s.jw] = JW
        for e, (sg, to, jj) in enumerate(((1, eL, jL), (-1, eR, jR))):                                                                     # his left eye is on the right side of the picture
            c = (H @ np.array((SOCK[0] * sg, SOCK[1] + .10, SOCK[2] - .015, 1)))[:3]; to_ = np.asarray(to, float) if to is not None else (W @ np.array((0, -30., 0, 1)))[:3]; k_ = math.floor(T * 2.1 + .37 * e); to_ = to_ + np.array((math.sin(37.7 * k_ + e * 11), 0, math.sin(91.3 * k_ + e * 7))) * .035 * np.linalg.norm(to_ - W[:3, 3]); f = -W[:3, 1]; d = to_ - c; d /= np.linalg.norm(d); d = f * .75 + d * .75; Q = look(c, c + d, W[:3, 2] if eup is None else eup) @ S_(es); s.M[s.ey[e][0]] = Q @ T_(0, .14, -.04); s.M[s.ey[e][1]] = Q @ T_(0, .14, -.04) @ R_('x', math.radians(3 + 26 * jj))
            for b, x in enumerate((-1, 1)): p = (Q @ np.array((.335 * x, -.33, .13, 1)))[:3]; s.B[2 * e + b] = look(p, gaze(p, to_, -Q[:3, 1]), W[:3, 2]) @ R_('x', -1.35 * dead) @ S_(.150 * wide * es / .6)
        for up, G, row in ((1, H, s.th[0]), (0, JW, s.th[1])):                                                                             # fingers instead of teeth
            n = len(row)
            for i, ix in enumerate(row):
                u = ((i + .5) / n * 2 - 1); a = u * 1.28; o = np.array((math.sin(a), -math.cos(a), 0)); x = (.385 if up else .36) * math.sin(a); y = -.70 + .40 * (1 - math.cos(a)) + (.02 if up else .05); z = (-.335 if up else -.735); sgz = -1 if up else 1; tw = teeth * (1 + .25 * math.sin(T * 9 + i * 1.7)); th = (.62 - .95 * tw, 1.42 - 1.35 * tw, 1.95 - 1.75 * tw); p = np.array((x, y + .06, z)); L = (.40, .27, .17); k = 1.30 / K * (1 + .06 * s.jit[ix[0], 0]); t_ = np.array((math.cos(a), math.sin(a), 0))
                for j in range(3): d = o * math.cos(th[j]) + np.array((0, 0, sgz)) * math.sin(th[j]); q = p + d * L[j] * k * (1 + .55 * teeth * reach); M, l = along(p, q, t_); s.M[ix[j]] = G @ M @ S_(k, k, k * (1 + .55 * teeth * reach)); p = q
        n = len(s.cr)
        for i, c in enumerate(s.cr):                                                                                                       # the crown of hands
            u = i / max(1, n - 1) * 2 - 1; a = u * 1.18; o = np.array((math.sin(a), .16 + .22 * abs(u), math.cos(a))); b0 = np.array((.50 * math.sin(a), .28, .55 + .62 * math.cos(a) - .12)); sw = .10 * math.sin(T * 1.3 + i) * wave; o = o + np.array((math.cos(a), 0, -math.sin(a))) * sw; ln = (1.02 + .22 * math.sin(i * 2.3)) * (.25 + .75 * crown); p0 = (H @ np.array((*b0, 1)))[:3]; p1 = (H @ np.array((*(b0 + o * ln), 1)))[:3]; hn = W[:3, 1]; w = s.fore(c['f'], p0, p1, -hn, .80); s.hand(c['h'], w, 1.05, .55 - .45 * crown + .10 * math.sin(T * 1.9 + i * 1.1) * wave, .20, 1 if i % 2 else -1, .5, T, .10 * wave, i)
        return H
    def neck(s, P, k0=1.5, k1=1.1, T=0.0, hint=(0, -1, 0), rib=1.0):
        X, t, L = spline(P, len(s.nk)); 
        for i, ix in enumerate(s.nk): u = i / (len(s.nk) - 1); k = k0 + (k1 - k0) * u; M, _ = along(X[i], X[i] - t[i], hint); s.M[ix[0]] = M @ S_(k); w = .25 * math.sin(T * 5 - i * .55); [s.M.__setitem__(ix[j], M @ R_('z', (.35 + w) * sg) @ T_(.55 * sg * k, .10 * k, -.1 * k) @ S_(k * .85 * rib)) for j, sg in ((1, -1), (2, 1))]
    def lumbar(s, P, k=1.2, hint=(0, -1, 0)):
        X, t, L = spline(P, 11); [s.M.__setitem__(ix, along(X[i], X[i] - t[i], hint)[0] @ S_(k)) for i, ix in enumerate(s.lu[:10])]; M = along(X[10], X[10] - t[10], hint)[0] @ S_(k); [s.M.__setitem__(ix, M) for ix in s.lu[10:]]
    def wart(s, i, p, to, root=None, k=.58, up=(0, 0, 1), jaw=.2):
        """a small head on its own little neck. root: where the neck grows out"""
        p = np.asarray(p, float); Q = look(p, to, up) @ S_(k); ix = s.wt[i]; s.M[ix[0]] = Q; s.M[ix[1]] = Q @ R_('x', math.radians(3 + 24 * jaw)); [s.B.__setitem__(4 + 2 * i + b, look((Q @ np.array((.335 * x, -.33, .13, 1)))[:3], to, up) @ S_(.115 * k / .58)) for b, x in enumerate((-1, 1))]
        r = np.asarray(root, float) if root is not None else p + np.array((0, 2.6, -.8)); a = (Q @ np.array((0, .30, -.25, 1)))[:3]; X, t, L = spline([a, a + (Q[:3, 1] * .55 - Q[:3, 2] * .75) * k, r + (a - r) * .30 + np.array((0, 0, .15)), r], 8); kk = min(1.9, 1.10 * L / 8 / .24) * 1.0
        for j, q in enumerate(ix[2:]): s.M[q] = along(X[j], X[j] + t[j], -Q[:3, 1])[0] @ S_(min(kk, .95 * k * 1.9), min(kk, .95 * k * 1.9), kk)
    def draw(s, M=None, balls=True):
        M = s.M if M is None else M
        for o, m in zip(s.o, M): o.matrix_world = Matrix(m.tolist())
        for o, m in zip(s.balls, s.B): o.matrix_world = Matrix(m.tolist()) if balls else Matrix.Translation((0, -900, 0))
    def show(s, on): [setattr(o, 'hide_render', not on) for o in s.all]
    def park(s): s.draw(np.tile(T_(0, -900, 0), (s.n, 1, 1)), False); s.show(False)
# ---- it builds itself out of loose bones, and it falls apart
def _ein(u): return u * u * u
class Show(Nine):
    """a Nine that can put itself together: plan(...) once, then built(M, t)"""
    def groups(s):
        c = [np.array(q['v'] + q['sc']) for q in s.cg]; r = [np.array(q['r']) for q in s.cg]; hd = [np.array([s.sk, s.jw] + [i for row in s.th for f in row for i in f]), np.array([i for e in s.ey for i in e])]
        return dict(spine=np.array(s.lu), cagev=c, cager=r, neck=np.array([i for q in s.nk for i in q]), arms=[np.array([a['u'], a['m']] + a['f'] + a['h']) for a in s.ar], warts=[np.array(w) for w in s.wt], crown=[np.array(q['f'] + q['h']) for q in s.cr], head=hd)
    def plan(s, times, mid=(2.0, 6.0), sides=(-2.4, 6.4), y=(-1.0, 6.0), z=.35, seed=9):
        """times: dict name -> (first, last) arrival in seconds, or a list for arms/warts/crown"""
        r = np.random.default_rng(seed); n = s.n; s.ta = np.zeros(n); s.fl = np.full(n, .46); sd = np.where(r.random(n) < .5, 0, 1); s.p0 = np.stack([np.array(sides)[sd] + r.normal(0, .35, n), r.uniform(*y, n), np.full(n, z) + .1 * r.random(n)], 1); s.pin = s.p0 + np.stack([np.where(sd == 0, 2.6, -2.6), 0 * sd, 0 * sd - .15], 1); G = s.groups(); q = r.normal(0, 1, (n, 4)); s.q0 = q / np.linalg.norm(q, axis=1)[:, None]; s.ax = r.normal(0, 1, (n, 3)); s.arc = r.uniform(.4, 1.6, n)
        sp = lambda ix, a, b: s.ta.__setitem__(ix, a + (b - a) * np.arange(len(ix)) / max(1, len(ix) - 1))
        for k in ('spine', 'neck'): sp(G[k], *times[k])
        for ix in G['cagev']: sp(ix, *times['cagev'])
        for ix in G['cager']: o = np.argsort([-s.pt.P[s.nm[i]]['at'][2] for i in ix]); sp(ix[o], *times['cager'])
        for nm in ('arms', 'warts', 'crown'):
            for g, ix in enumerate(G[nm]):
                t0 = times[nm][g // 2 if nm != 'crown' else g]; s.ta[ix] = t0 - np.linspace(.18, 0, len(ix)) if nm != 'arms' else t0 - np.r_[.16, .11, .06, .06, np.linspace(.04, 0, len(ix) - 4)]
                if nm == 'arms': s.p0[ix, 0] = np.array(sides)[g % 2] + r.normal(0, .3, len(ix))
        s.ta[G['head'][0]] = times['head']; s.fl[G['head'][0]] = .62; s.p0[G['head'][0]] = (mid[0], mid[1], .5); s.pin[G['head'][0]] = (mid[0], mid[1], -4); s.ta[G['head'][1]] = times['eyes']; s.fl[G['head'][1]] = .16; s.hg = G
        for k in ('spine', 'neck'): s.p0[G[k]] = np.array((mid[0], mid[1], .4)) + r.normal(0, .5, (len(G[k]), 3)) * (1.6, .3, .2)
        s.bs = np.array([s.ey[0][0]] * 2 + [s.ey[1][0]] * 2 + [w[0] for w in s.wt for _ in (0, 1)])
    def built(s, t, M=None):
        """the matrices at t seconds after the start; s.M must hold the finished pose"""
        M = s.M if M is None else M; p1, q1, sc = quat(M); u = np.clip((t - (s.ta - s.fl)) / s.fl, 0, 1); e = u ** 2.2; w = np.clip((t - (s.ta - s.fl - .55)) / .55, 0, 1); w = 1 - (1 - w) ** 2; a = s.pin + (s.p0 - s.pin) * w[:, None]; hid = w <= 0; p = a + (p1 - a) * e[:, None]; p[:, 2] += s.arc * 4 * e * (1 - e) * .9; roll = np.stack([np.cos(3 * w), 0 * w, np.sin(3 * w), 0 * w], 1); q0 = s._qm(roll, s.q0); q = slerp(q0, q1, e)
        d = np.clip(t - s.ta, 0, 9); on = (u >= 1); p += (s.ax * (.10 * np.exp(-d / .06) * np.sin(d * 70) * on * (d < .4))[:, None]); p[hid, 2] = -60; O = unquat(p, q, sc); B0 = np.linalg.inv(M[s.bs]) @ s.B; s.Bt = O[s.bs] @ B0; return O
    @staticmethod
    def _qm(a, b): w, x, y, z = a.T; W, X, Y, Z = b.T; return np.stack([w * W - x * X - y * Y - z * Z, w * X + x * W + y * Z - z * Y, w * Y - x * Z + y * W + z * X, w * Z + x * Y - y * X + z * W], 1)
    def put(s, M, B=None):
        for o, m in zip(s.o, M): o.matrix_world = Matrix(m.tolist())
        for o, m in zip(s.balls, s.B if B is None else B): o.matrix_world = Matrix(m.tolist())
