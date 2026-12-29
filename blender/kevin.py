# kevin.py - 29 Dec 2026: A MOUNTAIN THAT IS A MONSTER. Grass is his fur, pine trees are his hair, the bare earth is his face. The face is one skin with a slit for the mouth and is bent new in every picture, so he can roar, pout, cry and smile.
#   import kevin as KV;  K = KV.Mountain('kevin');  K.place((0, 200, -12), k=6.5)            # 1 unit of the sculpture * k, he looks to -y; kind 'mom' = pink cherry trees, curlers, lashes
#   K.pose(T, op=1, ba=1, er=1, k=1.5)      op mouth open 0..1, wd mouth width, sm smile(+)/sad(-), pk pout, br brows up, ba brows angry(+)/sad(-), lid, lidlow 0..1, lt sad lids, gx gy look, pu pupil, er ears up(+1)/down(-1), k glow of the eyes
#   H = KV.Hand('l'); H.pose(M, curl=(.3, .3, .3), spread=.2, thumb=.3)        a chunky hand of earth;  A = KV.Arm(); A.set(a, b, r0, r1)
import os, math, numpy as np, bpy
from mathutils import Vector, Matrix, Quaternion, Euler
from mathutils.bvhtree import BVHTree
import sculpt as SC, furry as FU
from studio import mat, lin, light, empty, obj, sphere_mesh, cyl_mesh
from toon import add_ink, loft, rbox
D = bpy.data; PI = math.pi; CA = os.environ.get('KEVIN_CACHE', '/home/claude/p53/build/'); lerp = lambda a, b, u: a + (b - a) * u
PAL = dict(kevin=dict(clay=('#b9683c', '#cf8450', '#a85a35', '#dd9c66', '#c2734a'), grass=('#256b35', '#8bd04f'), under='#2f6b35', iris=('#ffd23a', '#f08a1c'), lip='#8d3f2c', nose='#94492c', tree='pine'),
           mom=dict(clay=('#d98f7a', '#eeb09a', '#c97b6c', '#f6c9b2', '#e39c88'), grass=('#a83f77', '#ff9cc6'), under='#96406f', iris=('#7be0d6', '#1c8fa8'), lip='#d6244f', nose='#c0685a', tree='cherry'))
clip01 = lambda x: float(min(1., max(0., x)))
def _m(name, V, F, m, parent=None):
    q = D.meshes.new(name); V, F = np.asarray(V, np.float32), np.asarray(F, np.int32); q.vertices.add(len(V)); q.vertices.foreach_set('co', V.ravel()); k = F.shape[1]; q.loops.add(F.size); q.loops.foreach_set('vertex_index', F.ravel()); q.polygons.add(len(F)); q.polygons.foreach_set('loop_start', np.arange(0, F.size, k, dtype=np.int32)); q.update(calc_edges=True); q.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); q.materials.append(m); o = D.objects.new(name, q); bpy.context.scene.collection.objects.link(o); o.parent = parent; return o
def attr(o, name, X):
    X = np.asarray(X, np.float32); a = o.data.attributes.new(name, 'FLOAT_VECTOR' if X.ndim == 2 else 'FLOAT', 'POINT'); a.data.foreach_set('vector' if X.ndim == 2 else 'value', X.ravel())
def setco(o, V): o.data.vertices.foreach_set('co', np.asarray(V, np.float32).ravel()); o.data.update()
def clay_mat(name, cols, lip=None, scale=1.0, bump=.35):
    """layers of earth, like a cut hill; the pattern sticks to the rest position ('rest')"""
    m = D.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes.new, nt.links.new; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .82; b.inputs['Specular IOR Level'].default_value = .2
    at = N('ShaderNodeAttribute'); at.attribute_name = 'rest'; nz = N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = .22 * scale; nz.inputs['Detail'].default_value = 3; L(at.outputs['Vector'], nz.inputs['Vector']); sp = N('ShaderNodeSeparateXYZ'); L(at.outputs['Vector'], sp.inputs[0])
    a = N('ShaderNodeMath'); a.operation = 'MULTIPLY_ADD'; a.inputs[1].default_value = .115 * scale; L(sp.outputs['Z'], a.inputs[0]); n2 = N('ShaderNodeMath'); n2.operation = 'MULTIPLY'; n2.inputs[1].default_value = .55; L(nz.outputs['Fac'], n2.inputs[0]); L(n2.outputs[0], a.inputs[2]); fr = N('ShaderNodeMath'); fr.operation = 'FRACT'; L(a.outputs[0], fr.inputs[0])
    r = N('ShaderNodeValToRGB'); r.color_ramp.interpolation = 'EASE'; pos = (0, .16, .20, .42, .47, .68, .72, .92, .97); ci = (0, 0, 1, 1, 2, 2, 3, 3, 0); e = r.color_ramp.elements; e[0].position, e[1].position = 0, 1
    for p, c in zip(pos[1:], ci[1:]): q = e.new(p); q.color = (*lin(cols[c]), 1)
    e[0].color = (*lin(cols[0]), 1); e[len(e) - 1].color = (*lin(cols[0]), 1); L(fr.outputs[0], r.inputs[0])
    f = N('ShaderNodeTexNoise'); f.inputs['Scale'].default_value = 1.6 * scale; f.inputs['Detail'].default_value = 6; L(at.outputs['Vector'], f.inputs['Vector']); mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'SOFT_LIGHT'; mx.inputs['Factor'].default_value = .55; L(r.outputs[0], mx.inputs[6]); L(f.outputs['Color'], mx.inputs[7]); out = mx.outputs[2]
    if lip:
        la = N('ShaderNodeAttribute'); la.attribute_name = 'lip'; m2 = N('ShaderNodeMix'); m2.data_type = 'RGBA'; L(la.outputs['Fac'], m2.inputs['Factor']); L(out, m2.inputs[6]); m2.inputs[7].default_value = (*lin(lip), 1); out = m2.outputs[2]
    L(out, b.inputs['Base Color']); bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .25; L(f.outputs['Fac'], bp.inputs['Height']); L(bp.outputs[0], b.inputs['Normal']); return m
def eye_mat(iris):
    m = D.materials.new('kv_eye'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes.new, nt.links.new; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .12; b.inputs['Specular IOR Level'].default_value = .5
    tc = N('ShaderNodeTexCoord'); vn = N('ShaderNodeVectorMath'); vn.operation = 'NORMALIZE'; L(tc.outputs['Object'], vn.inputs[0]); sp = N('ShaderNodeSeparateXYZ'); L(vn.outputs[0], sp.inputs[0]); ac = N('ShaderNodeMath'); ac.operation = 'ARCCOSINE'; ng = N('ShaderNodeMath'); ng.operation = 'MULTIPLY'; ng.inputs[1].default_value = -1; L(sp.outputs['Y'], ng.inputs[0]); L(ng.outputs[0], ac.inputs[0])
    def at(n): q = N('ShaderNodeAttribute'); q.attribute_type = 'OBJECT'; q.attribute_name = n; return q.outputs['Fac']
    def edge(src, thr, soft=.03):
        s1 = N('ShaderNodeMath'); s1.operation = 'SUBTRACT'; L(src, s1.inputs[0]); (L(thr, s1.inputs[1]) if not isinstance(thr, float) else setattr(s1.inputs[1], 'default_value', thr)); s2 = N('ShaderNodeMath'); s2.operation = 'MULTIPLY_ADD'; s2.use_clamp = True; s2.inputs[1].default_value = 1 / soft; s2.inputs[2].default_value = .5; L(s1.outputs[0], s2.inputs[0]); return s2.outputs[0]      # 0 inside, 1 outside
    def mix(f, a, c): q = N('ShaderNodeMix'); q.data_type = 'RGBA'; L(f, q.inputs['Factor']); [(L(v, q.inputs[i]) if hasattr(v, 'links') else setattr(q.inputs[i], 'default_value', (*lin(v), 1))) for i, v in ((6, a), (7, c))]; return q.outputs[2]
    dv = N('ShaderNodeMath'); dv.operation = 'DIVIDE'; L(ac.outputs[0], dv.inputs[0]); dv.inputs[1].default_value = .78; gr = mix(dv.outputs[0], iris[0], iris[1]); white = '#fff4dc'; c = mix(edge(ac.outputs[0], .80), mix(edge(ac.outputs[0], .74, .05), gr, '#5b2c12'), white); c = mix(edge(ac.outputs[0], at('pu')), '#120a10', c); L(c, b.inputs['Base Color']); L(c, b.inputs['Emission Color']); L(at('k'), b.inputs['Emission Strength']); return m
def pine(rr):
    """one little pine: 3 cones and a trunk -> V, F(tri), colour index"""
    h = rr.uniform(1.9, 3.3); w = h * rr.uniform(.24, .32); V, F, C = [], [], []; n = 8
    def cone(z0, z1, r, c):
        k = len(V); a0 = rr.uniform(0, 6)
        for i in range(n): a = a0 + 2 * PI * i / n; V.append((r * math.cos(a), r * math.sin(a), z0 + .05 * (i % 2)))
        V.append((0, 0, z1)); V.append((0, 0, z0 + .12)); [F.append((k + i, k + (i + 1) % n, k + n)) for i in range(n)]; [F.append((k + (i + 1) % n, k + i, k + n + 1)) for i in range(n)]; C.extend([c] * (n + 2))
    cone(-.35, h * .30, w * .22, 0); cone(h * .12, h * .62, w, 1); cone(h * .38, h * .83, w * .76, 2); cone(h * .62, h, w * .50, 3); return np.array(V), np.array(F), np.array(C)
def cherry(rr):
    """a round tree full of pink flowers"""
    V, F, C = [], [], []; h = rr.uniform(1.5, 2.4); n = 8; k0 = 0
    def ball(c, r, col):
        k = len(V); rows = 5
        for j in range(rows + 1):
            for i in range(n): t = PI * j / rows; a = 2 * PI * (i + .5 * (j % 2)) / n; V.append((c[0] + r * math.sin(t) * math.cos(a), c[1] + r * math.sin(t) * math.sin(a), c[2] - r * math.cos(t)))
        for j in range(rows):
            for i in range(n): a, b_, c_, d = k + j * n + i, k + j * n + (i + 1) % n, k + (j + 1) * n + (i + 1) % n, k + (j + 1) * n + i; F.append((a, b_, c_)); F.append((a, c_, d))
        C.extend([col] * ((rows + 1) * n))
    ball((0, 0, .3), .16, 0); ball((0, 0, h * .55), h * .42, 1); ball((h * .26, .05, h * .42), h * .28, 2); ball((-h * .24, -.1, h * .50), h * .30, 3); ball((.02, -h * .2, h * .78), h * .26, 2); return np.array(V), np.array(F), np.array(C)
X_, Z_, ZC, B0_, AW, ZE, XE = 9.3, 9.7, 16.6, -.34, .74, 19.6, 4.15
REST = dict(op=0., wd=1., sm=0., pk=0., br=0., ba=0., lid=.10, lidlow=.08, lt=0., gx=0., gy=0., pu=.36, er=.2, erl=None, k=.35, ch=0., yaw=0., nod=0., tilt=0., breath=0., wind=0., shake=0., tears=0.)
class Mountain:
    def __init__(s, kind='kevin', hairs=42000, trees=430, seed=5):
        s.kind = kind; s.P_ = p = PAL[kind]; s.r = empty('kv_' + kind, (0, -9000, 0)); s.piv = empty('kv_piv', (0, 0, 6), s.r); s.g = empty('kv_g', (0, 0, -6), s.piv); g = s.g; s.kk = 1.; s.all = []
        f = CA + f'mount_{kind}.npz'
        if os.path.exists(f) and os.path.getmtime(f) > os.path.getmtime(__file__) - 9e9 and not os.environ.get('NEWK'): q = np.load(f); V, F, UV, UF = q['V'], q['F'], q['UV'], q['UF']
        else:
            S = SC.Sculpt(); S.bone('b', (0, 0, 0), (0, 0, 9)); b = 'b'; S.egg((0, 3, 2), (17.5, 12, 9), 4, b); S.egg((0, 1.5, 11), (12.8, 10, 9), 4, b); S.egg((0, 0, 19.5), (11, 8.8, 8.2), 3.5, b); S.egg((-1.2, 1.2, 27), (6.2, 5.6, 4.4), 3, b)
            (S.egg((2.7, 1.6, 30.2), (3.0, 2.8, 3.0), 2.2, b) if kind == 'kevin' else S.egg((-.4, 1.4, 29.6), (4.4, 3.6, 2.6), 2.6, b)); [S.egg((q * 12.5, 1.5, 11.5), (5.4, 5.4, 6.2), 3.2, b) for q in (-1, 1)]
            u = SC.largest(S.build(.42)); UV, UF = u['V'], u['F']; S.egg((0, -8.5, 12.9), (7.5, 7.0, 5.6), .8, b, cut=True); me = SC.largest(S.build(.26)); V, F, n_ = me['V'], me['F'], me['N']; V = V + n_ * ((SC.noise(V, .30, 3) - .5) * 1.0)[:, None]; np.savez(f, V=V, F=F, UV=UV, UF=UF)
        s.b = _m('kv_body', V, F, mat(p['under'], .95), g); bv = BVHTree.FromPolygons([tuple(v) for v in UV], [tuple(int(i) for i in t) for t in UF]); s.bv = bv; s.bv2 = BVHTree.FromPolygons([tuple(v) for v in V.astype(float)], [tuple(int(i) for i in t) for t in F]); dep = lambda x, z: (lambda h: h[0].y if h[0] else 0.)(bv.ray_cast(Vector((x, -40, z)), Vector((0, 1, 0)))); s.dep = dep
        inface = lambda P, m=1.0: ((P[:, 0] / (X_ * m)) ** 2 + ((P[:, 2] - ZC) / (Z_ * m)) ** 2 < 1) & (P[:, 1] < 1.5); s.fur = FU.Fur(s.b, hairs, .95, c1=p['grass'][0], c2=p['grass'][1], tint=lambda P, N: np.clip(.45 + .9 * (SC.noise(P.astype(np.float32), .25, 3) - .5) + .25 * np.random.default_rng(1).random(len(P)), 0, 1), rad=.055, seg=4, droop=.55, jit=.28, keep=lambda P, N: np.where(inface(P, .935), 0, np.where(inface(P, 1.06), 1.15, 1.)) * np.where(P[:, 2] < -3, 0, 1) * np.where(P[:, 1] < 0, np.clip(((P[:, 0] / 5.4) ** 2 + ((P[:, 2] - 5.6) / 3.0) ** 2 - .55) / .6, .42, 1), 1), name='kv_fur')
        # ---- the face: a grid with a slit
        M = 141; a = np.linspace(-1, 1, M); n1, n2 = 46, 84; bl = B0_ - (B0_ + 1) * (1 - np.linspace(0, 1, n1)) ** 1.35; bu = B0_ + (1 - B0_) * np.linspace(0, 1, n2) ** 1.25; ins = np.abs(a) < AW; iu = np.arange(n2 * M).reshape(n2, M); il = np.empty((n1, M), int); k = n2 * M
        for j in range(n1 - 1): il[j] = np.arange(k, k + M); k += M
        il[-1] = iu[0]; nw = int(ins.sum()); il[-1][ins] = np.arange(k, k + nw); k += nw; A = np.zeros(k); B = np.zeros(k); up = np.zeros(k, bool); A[iu] = a[None]; B[iu] = bu[:, None]; up[iu] = True; A[il] = a[None]; B[il] = bl[:, None]; up[il[:-1]] = False; up[il[-1][ins]] = False
        q = lambda I: np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4); Q = np.concatenate([q(iu), q(il)]); s.A, s.B, s.up = A, B, up; s.x0 = X_ * A * np.sqrt(1 - B * B / 2); s.z0 = ZC + Z_ * B * np.sqrt(1 - A * A / 2); s.zs = ZC + Z_ * B0_ * np.sqrt(1 - A * A / 2); rim = np.sqrt((s.x0 / X_) ** 2 + ((s.z0 - ZC) / Z_) ** 2)
        s.y0 = np.array([dep(x, z) for x, z in zip(s.x0, s.z0)]); s.y0 += np.where(rim > .80, ((rim - .80) / .20) ** 2 * 1.35, 0) - .45; s.iu, s.il = iu[0][ins], il[-1][ins]; s.a_in = a[ins]; s.d = np.abs(s.z0 - s.zs); s.fm = clay_mat('kv_clay', p['clay'], p['lip']); s.f = _m('kv_face', np.stack([s.x0, s.y0, s.z0], 1), Q, s.fm, g); attr(s.f, 'rest', np.stack([s.x0, s.y0, s.z0], 1)); lw = 1.05 if kind == 'mom' else .42; attr(s.f, 'lip', np.clip(1.25 - s.d / lw, 0, 1) * np.clip((AW * 1.02 - np.abs(A)) / .05, 0, 1) * (1. if kind == 'mom' else .75))
        # ---- inside of the mouth
        n = 2 * nw - 2; s.nb = n; rg = 7; BF = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(rg - 1) for i in range(n)]; bm = D.materials.new('kv_mouth'); bm.use_nodes = True; nt = bm.node_tree; at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'dp'; r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = (*lin(p['lip']), 1); r.color_ramp.elements[1].color = (*lin('#1a0710'), 1); q1 = r.color_ramp.elements.new(.22); q1.color = (*lin('#7a1f2c'), 1); q2 = r.color_ramp.elements.new(.6); q2.color = (*lin('#4a0f1c'), 1); nt.links.new(at.outputs['Fac'], r.inputs[0]); nt.links.new(r.outputs[0], nt.nodes['Principled BSDF'].inputs['Base Color']); nt.nodes['Principled BSDF'].inputs['Roughness'].default_value = .5
        s.bag = _m('kv_bag', np.zeros((n * rg, 3)), BF, bm, g); attr(s.bag, 'dp', np.repeat(np.linspace(0, 1, rg), n)); s.rg = rg; s.tongue = obj('kv_tongue', sphere_mesh(1., 28), (0, 0, 0), (0, 0, 0), g, mat('#e0606c', .4)); s.tongue.scale = (3.3, 2.9, .95); add_ink(s.tongue, .05); s.uv = obj('kv_uvula', sphere_mesh(1., 20), (0, 0, 0), (0, 0, 0), g, s.tongue.data.materials[0]); s.uv.scale = (.55, .5, 1.15); add_ink(s.uv, .06)
        tm = mat('#f1e4c3', .45); s.teeth = []
        for i, (a_, w, h) in enumerate(((-.52, .62, 1.35), (-.35, .78, 1.75), (-.13, .92, 1.55), (.12, .92, 1.65), (.34, .78, 1.5), (.52, .62, 1.3))): s.teeth.append((rbox('kv_tu', w, .42, -h, .16, .22, tm, g, e=3.2, ink=.05, top=1.12), a_, 1, .75, h))
        for i, (a_, w, h) in enumerate(((-.40, .62, 1.0), (-.18, .75, 1.1), (.05, .72, .95), (.27, .68, 1.15))): s.teeth.append((rbox('kv_tl', w, .40, -.20, h, .22, tm, g, e=3.2, ink=.05, top=.88), a_, 0, .85, h))
        if kind == 'kevin':
            for a_ in (-.585, .565): s.teeth.append((loft('kv_tk', [(-.6, .62, .55, 0), (.2, .66, .58, 0), (1.1, .52, .48, -.04), (1.9, .30, .28, -.02), (2.3, .06, .06, .04)], tm, g, n=22, e=2.2, ink=.05), a_, 2, -.30, 9))
        # ---- eyes, lids, brows, nose, ears
        s.em = eye_mat(p['iris']); s.eyes = []; lidm = mat(p['clay'][2], .8); fw = mat('#ffffff', .2, emit=2.2); ye = dep(XE, ZE); s.ye = ye; R = 2.55
        for sd in (-1, 1):
            c = empty('kv_e', (sd * XE, ye + .55, ZE), g); e = obj('kv_ball', sphere_mesh(R, 44), (0, 0, 0), (0, 0, 0), c, s.em); add_ink(e, .07); e['pu'] = .36; e['k'] = .3
            hl = []; L = []
            for r_, dv in ((.46, (-.30, -.86, .40)), (.20, (.02, -.98, .10))): dv = Vector(dv).normalized(); o = obj('kv_hl', sphere_mesh(r_, 16), dv * R * 1.005, (0, 0, 0), c, fw); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(dv); o.scale = (1, 1, .10); hl.append(o)
            for top in (1, -1):
                n_t, n_p = 34, 18; V = []; [V.append((1.065 * R * math.cos(PI * i / n_t), 1.065 * R * math.sin(PI * i / n_t) * -math.cos(PI * j / n_p) * 1., top * 1.065 * R * math.sin(PI * i / n_t) * math.sin(PI * j / n_p))) for i in range(n_t + 1) for j in range(n_p + 1)]; Fq = [(i * (n_p + 1) + j, (i + 1) * (n_p + 1) + j, (i + 1) * (n_p + 1) + j + 1, i * (n_p + 1) + j + 1) for i in range(n_t) for j in range(n_p)]; Fq = [t[::-1] for t in Fq] if top == 1 else Fq
                o = _m('kv_lid', V, Fq, lidm, c); add_ink(o, .075); L.append(o)
            la = []
            if kind == 'mom':
                for i, u_ in enumerate((-.62, -.25, .15, .55, .85)): x_ = u_ * R * sd; y_ = -math.sqrt(max(0, 1.08 ** 2 * R * R - x_ * x_)); t_ = loft('kv_lash', [(0, .16, .13, 0), (.8, .12, .10, -.18), (1.6, .03, .03, -.55)], mat('#2a1430', .6), L[0], n=8, e=2, ink=0); t_.location = (x_, y_, .05); t_.rotation_euler = (math.radians(62), 0, -u_ * .5 * sd); la.append(t_)
            S = SC.Sculpt(); S.bone('b', (0, 0, 0), (0, 0, 1)); S.chain([(-2.9 * sd, .25, -.15), (-1.0 * sd, -.2, .35), (1.2 * sd, -.2, .40), (3.0 * sd, .5, -.25)], [.62, .95, .92, .42], .6, 'b'); m_ = S.build(.16, log=False); w = _m('kv_brow', m_['V'], m_['F'], mat(p['under'], .9), g); bf = FU.Fur(w, 1500, .85, c1=p['grass'][0], c2=p['grass'][1], rad=.05, seg=4, droop=.45, jit=.3, name='kv_browfur'); s.eyes.append(dict(sd=sd, c=c, e=e, L=L, w=w, bf=bf))
        nm = clay_mat('kv_nose', (p['nose'],) * 5, None, 1.6, .5); S = SC.Sculpt(); S.bone('b', (0, 0, 0), (0, 0, 1)); S.egg((0, 0, 0), (1.95, 1.35, 1.35), .5, 'b'); [S.egg((q * 1.25, .1, -.35), (.95, 1.0, .85), .5, 'b') for q in (-1, 1)]; S.egg((.5, -.8, .7), (.8, .6, .5), .4, 'b'); m_ = S.build(.11, log=False); s.nose = _m('kv_nose', m_['V'], m_['F'], nm, g); attr(s.nose, 'rest', m_['V']); add_ink(s.nose, .06); s.yn = dep(0, 16.4)
        s.ears = []; ec = clay_mat('kv_ear', p['clay'], None, 1.2, .3)
        for sd in (-1, 1):
            S = SC.Sculpt(); S.bone('b', (0, 0, 0), (0, 0, 1)); S.egg((0, 0, 3.6), (2.9, .95, 3.9), .8, 'b'); S.egg((0, .1, .4), (1.5, 1.2, 1.7), .9, 'b'); S.chain([(0, .1, 6.0), (.2 * sd, .3, 8.6)], [1.7, .30], .9, 'b'); S.egg((0, -1.25, 3.9), (1.95, 1.15, 3.1), .6, 'b', cut=True); m_ = SC.largest(S.build(.17, log=False)); e = empty('kv_earp', (sd * 9.4, .4, 23.6), g); o = _m('kv_ear', m_['V'], m_['F'], ec, e); attr(o, 'rest', m_['V'] + np.float32([sd * 9, 0, 20])); N_ = m_['N']
            fz = FU.Fur(o, 4200, .85, c1=p['grass'][0], c2=p['grass'][1], rad=.05, seg=4, droop=.5, jit=.25, keep=lambda P, N: np.where((N[:, 1] < -.15) & (np.abs(P[:, 0]) < 2.2 * np.clip(1.25 - np.abs(P[:, 2] - 3.9) / 4.6, 0, 1)), 0, 1), name='kv_earfur'); s.ears.append((e, sd, fz))
        # ---- the forest
        rr = np.random.default_rng(seed); s.trees = []; TV, TF, TC, TB, TH = [], [], [], [], []; k = 0; made = 0; tri = 0
        while made < trees and tri < 60000:
            tri += 1; x, y = rr.uniform(-17, 17), rr.uniform(-9, 11); h = s.bv2.ray_cast(Vector((x, y, 60)), Vector((0, 0, -1)))
            if h[0] is None: continue
            P_ = np.array(h[0]); nz = h[1].z
            if nz < .30 or P_[2] < 11: continue
            if P_[2] < 24 and rr.random() > .20: continue
            if ((P_[0] / (X_ * 1.10)) ** 2 + ((P_[2] - ZC) / (Z_ * 1.03)) ** 2 < 1) and P_[1] < 0: continue
            if kind == 'mom' and P_[2] > 23.5 and P_[1] < 4.5 and rr.random() < .80: continue
            if any((q[0] - P_[0]) ** 2 + (q[1] - P_[1]) ** 2 < .52 for q in s.trees): continue
            tv, tf, tc = (pine if p['tree'] == 'pine' else cherry)(rr); s.trees.append(P_); tilt = np.array([h[1].x, h[1].y]) * .35; tv = tv + np.stack([tv[:, 2] * tilt[0], tv[:, 2] * tilt[1], 0 * tv[:, 2]], 1); TV.append(tv + P_); TF.append(tf + k); TC.append(tc + 4 * rr.integers(0, 2)); TB.append(np.full(len(tv), made)); TH.append(np.clip(tv[:, 2], 0, 9)); k += len(tv); made += 1
        V = np.concatenate(TV); F = np.concatenate(TF); n = SC.normals(V.astype(np.float32), F); nv = len(V); VI = V + n * .055; F2 = np.concatenate([F, F[:, ::-1] + nv]); tm = D.materials.new('kv_tree'); tm.use_nodes = True; nt = tm.node_tree; at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'cl'; nt.links.new(at.outputs['Color'], nt.nodes['Principled BSDF'].inputs['Base Color']); nt.nodes['Principled BSDF'].inputs['Roughness'].default_value = .8
        s.tr = _m('kv_trees', np.concatenate([V, VI]), F2, tm, g); from studio import ink_mat; s.tr.data.materials.append(ink_mat()); s.tr.data.polygons.foreach_set('material_index', np.r_[np.zeros(len(F), np.int32), np.ones(len(F), np.int32)]); s.tr.data.polygons.foreach_set('use_smooth', np.zeros(2 * len(F), bool) if p['tree'] == 'pine' else np.ones(2 * len(F), bool)); cl = {'pine': ('#6b4a2c', '#1f6a41', '#2b7f4b', '#3d9a58', '#6b4a2c', '#26744f', '#348c58', '#4fae66'), 'cherry': ('#6b4338', '#f27fb0', '#ff9fc6', '#ffc4dd', '#6b4338', '#e86aa2', '#ff8fbd', '#ffb3d2')}[p['tree']]; pc = np.array([lin(c) for c in cl], np.float32)[np.concatenate(TC)]; ca = s.tr.data.color_attributes.new('cl', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', np.concatenate([np.c_[pc, np.ones(nv)]] * 2).astype(np.float32).ravel()); s.tV = np.concatenate([V, VI]); tb = np.concatenate(TB); s.tb = np.r_[tb, tb]; s.th = np.r_[np.concatenate(TH), np.concatenate(TH)]; s.tp = rr.uniform(0, 6.3, made); s.nt = made
        s.extra = []
        if kind == 'mom':
            cm = mat('#35c9c1', .45); cd = mat('#1f8f95', .5); tm2 = mat('#fff1d6', .6)
            for i, (x, y, z, L_, r_, rz) in enumerate(((0, -4.8, 28.6, 5.2, 2.15, 0), (0, .3, 32.3, 4.8, 2.05, .04), (-7.0, -1.6, 26.6, 2.9, 1.9, .35), (7.0, -1.6, 26.6, 2.9, 1.9, -.35))): e = empty('kv_curl', (x, y, z), g); e.rotation_euler = (0, (.28 if x < 0 else -.28) if x else 0, rz); o = obj('kv_cy', cyl_mesh(r_, 2 * L_, 40, .18), (0, 0, 0), (0, PI / 2, 0), e, cm); add_ink(o, .07); [add_ink(obj('kv_cr', cyl_mesh(r_ * 1.10, .55, 40, .1), (q * L_ * .93, 0, 0), (0, PI / 2, 0), e, cd), .06) for q in (-1, 1)]; [obj('kv_ch', cyl_mesh(.26, .1, 12, .0), (q * L_ / 3.2, -r_ * math.cos(w_) * 1.005, r_ * math.sin(w_) * 1.005), (PI / 2 - w_, 0, 0), e, cd) for q in (-2, -1, 0, 1, 2) for w_ in (-.7, 0., .7)]; s.extra.append(e)
        else:
            h = s.bv2.ray_cast(Vector((-9.2, -2.0, 60)), Vector((0, 0, -1)))[0]; t = s.tent = empty('kv_tent', (h.x, h.y, h.z - .1), g); t.rotation_euler = (0, 0, -.25); V = [(-.95, -.8, 0), (.95, -.8, 0), (.95, .9, 0), (-.95, .9, 0), (0, -.8, 1.35), (0, .9, 1.35)]; o = _m('kv_tentm', np.array(V), np.array([(0, 4, 5), (0, 5, 3), (1, 2, 5), (1, 5, 4), (3, 5, 2), (0, 1, 4)]), mat('#ff7a2e', .7, emit=.35), t); o.data.polygons.foreach_set('use_smooth', np.zeros(6, bool)); add_ink(o, .05); o = _m('kv_tentd', np.array([(-.42, -.83, .02), (.42, -.83, .02), (0, -.83, .95)]), np.array([(0, 1, 2)]), mat('#fff0a8', .5, emit=3.5), t)
        s.all = [o for o in s.r.children_recursive]; s.v = dict(REST); s.pose(0.)
    def place(s, loc, k=6.5, rz=0., rx=0.): s.r.location = loc; s.r.scale = (k,) * 3; s.r.rotation_euler = (rx, 0, rz); s.kk = k
    def show(s, on=True): [setattr(o, 'hide_render', not on) for o in s.all]
    def park(s): s.r.location = (0, -9000, 0); s.show(False)
    def world(s, p): bpy.context.view_layer.update(); return s.g.matrix_world @ Vector(p)
    def pose(s, T=0., **kw):
        v = dict(REST); v.update(kw); s.v = v; op, sm = v['op'], v['sm']; s.piv.rotation_euler = (v['nod'], v['tilt'], v['yaw']); s.piv.scale = (1 - .012 * v['breath'], 1 - .012 * v['breath'], 1 + .02 * v['breath'])
        A, d, x0, z0, up = s.A, s.d, s.x0, s.z0, s.up; W = AW * v['wd']; q = np.abs(A) / W; m = np.clip(1 - q ** 2.2, 0, 1) ** .60; x, y, z = x0.copy(), s.y0.copy(), z0.copy(); ax = np.abs(x0)
        f3 = np.exp(-(d / 3.) ** 2); fl = np.exp(-(d / 6.8) ** 2.6); z += -op * 1.0 * np.exp(-(q / 1.4) ** 4) * np.where(up, f3, fl); z += np.where(up, op * 2.3 * m * np.exp(-(d / 3.4) ** 1.7), -op * 4.9 * m * fl); y += np.where(up, 0, op * 1.1 * m * fl)
        c = np.where(q <= 1, q * q, np.exp(-((q - 1) / .30) ** 2)); z += sm * 1.55 * (c - .34) * np.exp(-(d / 2.6) ** 2) * np.exp(-(np.maximum(0, q - 1) / .4) ** 2); x += np.sign(A) * np.maximum(0, sm) * .5 * c * f3
        y -= v['pk'] * 1.5 * np.exp(-(q / .9) ** 4) * np.exp(-(d / 1.7) ** 2) * np.where(up, .75, 1.15); lipw = np.clip((1.12 - q) / .16, 0, 1); y -= .60 * np.exp(-(d / .62) ** 2) * lipw; y += .35 * np.exp(-((d - 1.35) / .5) ** 2) * lipw
        zl = ZE + 2.95 + 1.2 * v['br'] + v['ba'] * .95 * (ax - XE) / 2.6; y -= 1.05 * np.exp(-((z0 - zl) / 1.0) ** 2) * np.exp(-((ax - XE) / 3.3) ** 4); y += .8 * np.exp(-(((ax - XE) ** 2 + (z0 - ZE) ** 2) / 2.7 ** 2) ** 3)
        ch = .45 + .9 * max(0, sm) + v['ch']; y -= ch * np.exp(-(((ax - 6.5) / 2.1) ** 2 + ((z0 - 14.7 - .5 * max(0, sm)) / 1.7) ** 2)); y -= .55 * np.exp(-((ax / 3.0) ** 2 + ((z0 - 9.4) / 1.4) ** 2))
        rim = np.sqrt((x0 / X_) ** 2 + ((z0 - ZC) / Z_) ** 2); hold = np.clip((1 - rim) / .10, 0, 1); x, y, z = x0 + (x - x0) * hold, s.y0 + (y - s.y0) * hold, z0 + (z - z0) * hold; P = np.stack([x, y, z], 1); setco(s.f, P); s.PF = P
        U, Lw = P[s.iu], P[s.il]; loop = np.concatenate([U, Lw[-2:0:-1]]); cen = loop.mean(0); cen[0] = 0; R = []
        for j, (sc, dy) in enumerate(((1., .0), (1.0, .55), (.97, 1.6), (.90, 3.0), (.74, 4.6), (.45, 5.8), (.0, 6.2))): r_ = loop.copy(); r_[:, 0] = cen[0] + (loop[:, 0] - cen[0]) * sc; r_[:, 2] = cen[2] + (loop[:, 2] - cen[2]) * sc; r_[:, 1] = np.maximum(loop[:, 1], cen[1] - .8) * (1 - min(1, j / 3)) + cen[1] * min(1, j / 3) + dy; R.append(r_)
        setco(s.bag, np.concatenate(R)); s.U, s.Lw = U, Lw; i0 = len(U) // 2; tg = clip01((U[i0, 2] - Lw[i0, 2]) / 2.2); s.tongue.location = (0, Lw[i0, 1] + 3.3 + 1.6 * (1 - tg), Lw[i0, 2] - .15 - .35 * (op < .2)); s.tongue.scale = (3.3, 2.9, .95 * max(.15, min(1., tg * 1.3))); s.tongue.rotation_euler = (-.22 * op, 0, 0); s.tongue.hide_render = s.uv.hide_render = op < .06; s.uv.location = (.25 * math.sin(T * 23) * v['shake'], cen[1] + 4.0, U[i0, 2] - .9 - .25 * op); s.uv.rotation_euler = (0, .35 * math.sin(T * 23) * v['shake'], 0)
        for o, a_, kind_, dy, h_ in s.teeth:
            i = int(np.argmin(np.abs(s.a_in - a_ * (.55 + .45 * v['wd'])))); p = (U if kind_ == 1 else Lw)[i]; o.location = (p[0], p[1] + dy + (.0 if kind_ != 2 else -.1), p[2] + (.12 if kind_ == 1 else -.1)); t2 = (U if kind_ == 1 else Lw); j1, j2 = max(0, i - 6), min(len(t2) - 1, i + 6); o.rotation_euler = (0, -math.atan2(t2[j2, 2] - t2[j1, 2], t2[j2, 0] - t2[j1, 0]) * .6, math.atan2(t2[j2, 1] - t2[j1, 1], t2[j2, 0] - t2[j1, 0]) * .8); gp = clip01((U[i, 2] - Lw[i, 2]) * .88 / h_) if kind_ != 2 else 1.; o.location.y += (.65 if kind_ == 0 else .35 if kind_ == 1 else 0) * (1 - gp); o.scale = (1, 1, max(.05, gp)); o.hide_render = kind_ != 2 and (op < .05 or gp < .16)                      # a tooth is never longer than the gap, so it cannot come through the lip
        s.nose.location = (0, s.yn - .95, 16.2 + .5 * op + .25 * sm)
        for e in s.eyes:
            sd = e['sd']; e['e'].rotation_mode = 'QUATERNION'; e['e'].rotation_quaternion = Quaternion((0, 0, 1), .55 * v['gx']) @ Quaternion((1, 0, 0), -.50 * v['gy']); e['e']['pu'] = float(v['pu']); e['e']['k'] = float(v['k']); e['e'].update_tag(); lt = v['lt'] - .75 * v['ba']; e['c'].rotation_euler = (0, 0, -sd * .07)
            for o, th in zip(e['L'], (math.radians(lerp(-62, 78, v['lid'])), math.radians(lerp(64, -42, v['lidlow'])))): o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Quaternion((0, 1, 0), sd * .42 * lt * (1 if o is e['L'][0] else .3)) @ Quaternion((1, 0, 0), th)
            e['w'].location = (sd * (XE + .05), s.ye - 1.55, ZE + 3.25 + 1.45 * v['br'] - (1.15 * v['ba'] if v['ba'] > 0 else -.35 * v['ba'])); e['w'].rotation_euler = (0, -sd * .42 * v['ba'], sd * .18); e['bf'].comb(0.)
        for i, (e, sd, fz) in enumerate(s.ears): er = v['er'] if (i == 0 or v['erl'] is None) else v['erl']; e.rotation_euler = (.15 + .3 * v['wind'], sd * (lerp(2.25, .55, (er + 1) / 2) + .03 * math.sin(T * 2.1 + sd)), -sd * .35); fz.comb(round(T * 8) / 8)
        bpy.context.view_layer.update(); w_ = v['wind']; s.fur.comb(T, (0, .5 * w_, .25 * w_), sway=.05 + .10 * abs(w_)); h2 = s.th ** 1.6 * .085; ph = s.tp[s.tb]; sx = h2 * (.10 * np.sin(T * 1.7 + ph) + v['shake'] * .9 * np.sin(T * 31 + ph * 5)); sy = h2 * (.08 * np.cos(T * 1.5 + ph) + 1.6 * w_ + v['shake'] * .7 * np.sin(T * 27 + ph * 3)); X = s.tV.copy(); X[:, 0] += sx; X[:, 1] += sy; setco(s.tr, X); return v
# ---------------------------------------------------------------- a hand and an arm
class Hand:
    """right-angled local frame: wrist at the origin, fingers along +z, the inside of the hand looks to -y, thumb to +x (side 'r': mirrored)"""
    def __init__(s, side='l', kind='kevin'):
        p = PAL[kind]; s.q = 1 if side == 'l' else -1; f = CA + f'mount_hand_{side}.npz'; S = SC.Sculpt(); s.J = []; S.bone('p', (0, 0, 0), (0, 0, 3)); q = s.q
        S.egg((0, 0, 1.5), (2.25, 1.25, 2.1), .9, 'p'); S.cone((0, .1, -1.6), (0, 0, .6), 1.5, 1.6, .9, 'p'); s.base = []
        for i, (x, z) in enumerate(((1.45, 2.75), (0, 3.15), (-1.45, 2.75))): J = [np.array([q * x, 0, z]) + np.array([0, 0, d]) for d in (0, 1.35, 2.5, 3.5)]; s.base.append(J)
        t0 = np.array([q * 1.75, -.35, .9]); td = SC.nrm((q * .80, -.25, .62)); s.base.append([t0, t0 + td * 1.35, t0 + td * 2.5])
        for i, J in enumerate(s.base):
            rs = (.86, .76, .70, .60) if i < 3 else (.92, .78, .62)
            for j in range(len(J) - 1): nm = f'f{i}{j}'; S.bone(nm, J[j], J[j + 1]); S.cone(J[j], J[j + 1], rs[j], rs[j + 1], .35, nm); (S.egg(J[j], (rs[j] * 1.08,) * 3, .3, nm) if j else None)
        s.me = SC.largest(S.build(.15, soft=.5, log=False)); s.r = empty('kv_hand', (0, -9000, 0)); s.cm = clay_mat('kv_handclay', p['clay'], None, 1.4, .3); s.o = _m('kv_handm', s.me['V'], s.me['F'], s.cm, s.r); attr(s.o, 'rest', s.me['V'] * 1.0 + np.float32([0, 0, 11])); add_ink(s.o, .06); nm_ = mat('#efe0bd', .45); s.nail = [loft('kv_nail', [(-.30, .42, .13, 0), (.05, .50, .17, 0), (.36, .40, .13, 0), (.52, .12, .05, .02)], nm_, s.r, n=18, e=2.4, ink=.035) for _ in range(4)]; s.all = [s.o] + s.nail
        back = lambda P, N: np.where((N[:, 1] > .25) & (P[:, 2] < 3.1) & (P[:, 2] > -1.4), 1, 0); s.fur = None
    def pose(s, M, curl=(.2, .2, .2), spread=.15, thumb=.2, tc=.2):
        """curl 0 = straight, 1 = fist; one number or three joints for every finger"""
        q = s.q; new = {}
        ends = []
        for i in range(3):
            c = curl[i]; c = (c * 1.25, c * 1.45, c * 1.0) if not isinstance(c, (tuple, list)) else c; J = s.base[i]; p = J[0].copy(); ang = 0.; sp = (1, 0, -1)[i] * q * spread
            for j in range(3): ang += c[j]; L = np.linalg.norm(J[j + 1] - J[j]); d = np.array([math.sin(sp) * math.cos(ang), -math.sin(ang), math.cos(sp) * math.cos(ang)]); new[f'f{i}{j}'] = (p, p + d * L); p = p + d * L
            ends.append((p, d, ang, sp))
        J = s.base[3]; p = J[0].copy(); td = SC.nrm(J[1] - J[0])
        for j in range(2): a_ = thumb * (1.1 if j == 0 else .2) + tc * j; ax = Vector((0, .75, -.35 * q)).normalized(); d = np.array((Quaternion(ax, -q * a_) @ Vector(td))); d = np.array(Quaternion((1, 0, 0), .55 * thumb) @ Vector(d)); L = np.linalg.norm(J[j + 1] - J[j]); new[f'f3{j}'] = (p, p + d * L); p = p + d * L
        ends.append((p, d, None, None)); X = SC.move(s.me, new); setco(s.o, X); s.r.matrix_world = M; s.tips = [Vector(e[0]) for e in ends]
        for i, (p, d, ang, sp) in enumerate(ends):
            d = Vector(d); bk = Vector((0, 1, 0)) if i < 3 else Vector((q * .55, .75, .1)); bk = (bk - bk.dot(d) * d).normalized(); x = bk.cross(d).normalized(); o = s.nail[i]; R = Matrix((x, bk, d)).transposed().to_4x4(); o.matrix_basis = Matrix.Translation(Vector(p) - d * .10 + bk * (.50 if i < 3 else .52)) @ R
    def tip(s, i): bpy.context.view_layer.update(); return s.r.matrix_world @ s.tips[i]
    def show(s, on=True): [setattr(o, 'hide_render', not on) for o in s.all]
    def park(s): s.r.matrix_world = Matrix.Translation((0, -9000, 0)); s.show(False)
class Arm:
    """a grassy arm between two points, bends like a real one"""
    N1, N2 = 26, 26
    def __init__(s, kind='kevin', hairs=5200):
        p = PAL[kind]; n1, n2 = s.N1, s.N2; F = [(j * n2 + i, j * n2 + (i + 1) % n2, (j + 1) * n2 + (i + 1) % n2, (j + 1) * n2 + i) for j in range(n1 - 1) for i in range(n2)]; V = [(math.cos(2 * PI * i / n2), math.sin(2 * PI * i / n2), j) for j in range(n1) for i in range(n2)]; s.o = _m('kv_arm', V, F, mat(p['under'], .95), None); s.f = FU.Fur(s.o, hairs, 1., c1=p['grass'][0], c2=p['grass'][1], rad=.055, seg=4, droop=.55, jit=.28, name='kv_armfur'); P = s.f.P; s.u = np.clip(P[:, 2] / (n1 - 1), 0, 1); s.a = np.arctan2(P[:, 1], P[:, 0]); s.j = np.random.default_rng(3).normal(0, .25, (len(P), 3)); s.L0 = s.f.L.copy() / s.f.L.mean(); s.all = [s.o, s.f.o]
    def set(s, A, B, r0, r1, bend=(0, 0, -1), sag=.18, T=0., L=1.0):
        A, B = np.asarray(A, float), np.asarray(B, float); Dv = B - A; ln = np.linalg.norm(Dv); mid = (A + B) / 2 + SC.nrm(bend) * ln * sag; u = np.linspace(0, 1, s.N1)[:, None]; C = (1 - u) ** 2 * A + 2 * u * (1 - u) * mid + u * u * B; t = np.gradient(C, axis=0); t /= np.linalg.norm(t, axis=1)[:, None] + 1e-9; ref = np.array([0, 1., .2]); e1 = np.cross(t, ref); e1 /= np.linalg.norm(e1, axis=1)[:, None]; e2 = np.cross(t, e1); r = (r0 + (r1 - r0) * u[:, 0]) * (1 + .10 * np.sin(u[:, 0] * PI * 2.)); a = 2 * PI * np.arange(s.N2) / s.N2; ring = np.cos(a)[None, :, None] * e1[:, None] + np.sin(a)[None, :, None] * e2[:, None]; setco(s.o, (C[:, None] + ring * r[:, None, None]).reshape(-1, 3))
        k = s.u * (s.N1 - 1); i0 = np.clip(k.astype(int), 0, s.N1 - 2); w = (k - i0)[:, None]; g = lambda q: q[i0] * (1 - w) + q[i0 + 1] * w; nrm_ = np.cos(s.a)[:, None] * g(e1) + np.sin(s.a)[:, None] * g(e2); rr = r[i0] * (1 - w[:, 0]) + r[i0 + 1] * w[:, 0]; f = s.f; f.P = g(C) + nrm_ * rr[:, None]; f.N = nrm_; dd = nrm_ + s.j + .35 * g(t); f.d = dd / np.linalg.norm(dd, axis=1)[:, None]; f.L = s.L0 * L; f.last = None; f.comb(T)
    def show(s, on=True): [setattr(o, 'hide_render', not on) for o in s.all]
    def park(s): s.show(False)
