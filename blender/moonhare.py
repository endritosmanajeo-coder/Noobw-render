# moonhare.py - 28 Dec 2026: THE MOON HARE, so big that the two crescent moons over the town are its closed eyes. Body from sculpt.py with real fur, long arms, fingers that lie on the roofs.
#   import moonhare as MH;  G = MH.Hare(); G.place((0, 150, 0), k=10); G.eyes(.16)  (0 = shut, .16 = moon, 1 = wide open);  G.body(False) hides everything but the eyes
#   S = MH.BellySky(); S.set(T, breath)                       a sky of breathing fur over the street
import os, math, numpy as np, bpy; from mathutils import Vector, Matrix
import sculpt as SC, furry as FU; from studio import mat, lin, light, empty
D = bpy.data; CA = '/home/claude/p50/build/'
def _mesh(name, me, m, parent=None):
    q = D.meshes.new(name); V, F = np.asarray(me['V'], np.float32), np.asarray(me['F'], np.int32); q.vertices.add(len(V)); q.vertices.foreach_set('co', V.ravel()); k = F.shape[1]; q.loops.add(F.size); q.loops.foreach_set('vertex_index', F.ravel()); q.polygons.add(len(F)); q.polygons.foreach_set('loop_start', np.arange(0, F.size, k, dtype=np.int32)); q.update(calc_edges=True); q.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); q.materials.append(m); o = D.objects.new(name, q); bpy.context.scene.collection.objects.link(o); o.parent = parent; return o
def shape():
    f = CA + 'hare.npz'
    if os.path.exists(f) and os.path.getmtime(f) > os.path.getmtime(__file__): q = np.load(f); return dict(V=q['V'], F=q['F'])
    S = SC.Sculpt(); S.bone('b', (0, 0, 0), (0, 0, 9)); b = 'b'
    S.egg((0, 1.4, 2.6), (6.2, 4.8, 4.6), 2.2, b); S.egg((0, .2, 6.0), (4.5, 3.9, 3.4), 2.2, b); S.egg((0, -1.9, 8.0), (2.9, 2.8, 2.4), 1.8, b); S.egg((0, -3.5, 9.7), (3.35, 2.9, 2.55), 1.2, b); S.egg((0, -5.5, 8.95), (1.75, 1.5, 1.15), 1.1, b)
    for q in (-1, 1):
        S.egg((q * 2.1, -4.7, 8.75), (1.35, 1.3, 1.0), .9, b); S.egg((q * 1.55, -5.55, 10.75), (1.15, .75, .42), .6, b)                       # cheeks and brows
        S.chain([(q * 1.45, -2.9, 11.6), (q * 2.15, -2.5, 13.8), (q * 3.05, -2.4, 16.0), (q * 3.75, -2.9, 18.0), (q * 3.85, -3.9, 19.4)], [.62, .95, 1.02, .72, .16], .6, b)      # ears, the tips hang to the front
        S.chain([(q * 3.6, -.8, 7.2), (q * 6.1, -2.6, 6.6), (q * 7.0, -5.0, 5.7), (q * 5.2, -8.0, 4.6), (q * 3.3, -9.7, 3.35)], [1.55, 1.15, .92, .72, .55], .9, b)
        for i, (x, y) in enumerate(((1.35, -10.0), (1.30, -10.75), (1.38, -11.5), (1.62, -12.15))): S.chain([(q * 3.1, -9.8 - .12 * i, 3.2), (q * (x + 1.15), y - .1, 3.05), (q * (x + .25), y - .15, 2.62), (q * (x - .10), y - .18, 1.75), (q * (x - .02), y - .18, 1.25)], [.42, .30, .27, .21, .06], .22, b)
        S.chain([(q * 3.3, -9.6, 3.3), (q * 3.9, -8.9, 2.6), (q * 3.5, -8.6, 1.9)], [.40, .28, .12], .3, b)
        S.egg((q * 4.6, -1.2, 1.2), (2.4, 3.6, 1.7), 1.4, b)
    me = SC.largest(S.build(.17, soft=.5, fq=(1.2, 1.6, .5, .3), pad=1.2)); np.savez(f, V=me['V'], F=me['F']); return dict(V=me['V'], F=me['F'])
def eye_mat():
    m = D.materials.new('hare_eye'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new; o = N('ShaderNodeOutputMaterial'); e = N('ShaderNodeEmission'); at = N('ShaderNodeAttribute'); at.attribute_type = 'OBJECT'; at.attribute_name = 'k'; tc = N('ShaderNodeTexCoord'); nz = N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.6; nz.inputs['Detail'].default_value = 5; L(tc.outputs['Object'], nz.inputs['Vector']); r = N('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .40; r.color_ramp.elements[1].position = .60; r.color_ramp.elements[0].color = (.90, .80, .54, 1); r.color_ramp.elements[1].color = (1, .93, .72, 1); L(nz.outputs['Fac'], r.inputs[0]); L(r.outputs[0], e.inputs['Color']); L(at.outputs['Fac'], e.inputs['Strength']); L(e.outputs[0], o.inputs[0]); return m
class Hare:
    def __init__(s, hairs=52000):
        s.r = empty('hare', (0, -2000, 0)); s.skin = mat('#1a1826', .9); s.b = _mesh('hare_b', shape(), s.skin, s.r); s.fur = FU.Fur(s.b, hairs, .85, c1='#2a2438', c2='#4a3f55', rad=.022, seg=4, droop=.7, jit=.22, keep=lambda P, N: np.where(P[:, 1] < -9.2, .22, np.where(P[:, 1] < -7, .5, 1.0)) * np.where(P[:, 2] < .3, 0, 1) * np.where((P[:, 1] < -4.2) & (np.hypot(np.abs(P[:, 0]) - 1.62, P[:, 2] - 10.15) < 1.35), .10, 1), name='hare_fur')
        s.eye = []; em = eye_mat(); pm = mat('#120d18', .5); n = 48; s.n = n
        for q in (-1, 1):
            me = D.meshes.new('hare_e'); me.from_pydata([(0, 0, 0)] * (2 * n), [], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]); me.materials.append(em); o = D.objects.new('hare_e', me); bpy.context.scene.collection.objects.link(o); o.parent = s.r; o.location = (q * 1.62, -6.95, 10.15); o['k'] = 3.0; o.visible_shadow = False
            pu = D.meshes.new('hare_p'); a = np.linspace(0, 2 * math.pi, 40, endpoint=False); pu.from_pydata([(math.cos(x), 0, math.sin(x)) for x in a], [], [tuple(range(40))]); pu.materials.append(pm); p = D.objects.new('hare_p', pu); bpy.context.scene.collection.objects.link(p); p.parent = o; p.location = (0, -.05, 0); p.visible_shadow = False; s.eye.append((o, p, q))
        s.eyes(.16)
    def place(s, loc, k=10.0, rz=0.0, rx=0.0): s.r.location = loc; s.r.scale = (k,) * 3; s.r.rotation_euler = (rx, 0, rz)
    def body(s, on=True): s.b.hide_render = not on; s.fur.show(on)
    def eyes(s, op=.16, R=1.05, k=3.0, pupil=0.0, gx=0.0, gz=0.0, turn=.10, op2=None):
        """op = how far they are open"""
        n = s.n; x = np.linspace(-1, 1, n); c = np.sqrt(np.maximum(0, 1 - x * x))
        for i, (o, p, q) in enumerate(s.eye):
            u = op if (i == 0 or op2 is None) else op2; V = np.zeros((2 * n, 3)); V[:n, 0] = V[n:, 0] = x * R; V[:n, 2] = -c * R; V[n:, 2] = (2 * max(.001, u) - 1) * c * R; o.data.vertices.foreach_set('co', V.astype(np.float32).ravel()); o.data.update(); o['k'] = float(k); o.update_tag(); o.rotation_euler = (0, q * turn * (1 - min(1, u)), 0); p.hide_render = pupil < .02; p.scale = (max(.001, pupil) * R * .24, 1, max(.001, pupil) * R * .24); p.location = (gx * R * .4, -.05, gz * R * .4)
    def moons(s, c, size, gap=None, op=.16, k=2.4, far=True):
        """only the two moons, in the sky at the world point c; size = half the width of one moon"""
        s.body(False); g = gap or size * 3.1; K = g / 3.24; s.r.scale = (K,) * 3; s.r.rotation_euler = (0, 0, 0); s.r.location = Vector(c) - Vector((0, -6.95, 10.15)) * K; s.eyes(op, R=size / K, k=k)
    def park(s): s.r.location = (0, -2000, 0); s.r.scale = (1,) * 3
class BellySky:
    """a ceiling of fur: a wide shallow egg that hangs over the street and breathes"""
    def __init__(s, hairs=64000, L=5.2):
        n1, n2 = 90, 60; u = np.linspace(-1, 1, n1); v = np.linspace(-1, 1, n2); U, W = np.meshgrid(u, v); s.r = empty('belly', (0, -2000, 0)); r2 = U ** 2 * .9 + W ** 2 * .75; V = np.stack([U * 46, W * 60, 26 * r2 + 1.6 * np.sin(U * 5 + W * 3) + 1.1 * np.sin(W * 9 - U * 4)], -1).reshape(-1, 3); F = np.array([(j * n1 + i, (j + 1) * n1 + i, (j + 1) * n1 + i + 1, j * n1 + i + 1) for j in range(n2 - 1) for i in range(n1 - 1)]); s.m = mat('#2c2338', .9); s.b = _mesh('belly_b', dict(V=V, F=F), s.m, s.r)
        me = s.b.data; me.calc_loop_triangles(); nz = me.vertices[len(V) // 2].normal.z; (me.flip_normals() if nz > 0 else None); s.fur = FU.Fur(s.b, hairs, L, c1='#5b4a78', c2='#a58fc0', tint=lambda P, N: np.clip(.45 + .55 * np.sin(P[:, 0] * .21 + 1.3 * np.sin(P[:, 1] * .13)), 0, 1), rad=.085, seg=5, droop=.55, jit=.20, name='belly_fur', aim=lambda P, N: N + np.stack([.35 * np.sin(P[:, 1] * .09), .9 + 0 * P[:, 0], 0 * P[:, 0]], 1), sh=(.62, .5))
    def set(s, T, br=0.0, loc=(0, 40, 50)): s.r.location = (loc[0], loc[1], loc[2] - 5.0 * br); s.r.scale = (1 + .05 * br, 1 + .05 * br, 1 - .10 * br); s.fur.comb(T, (0, -.25 * br, 0), sway=.10)
    def park(s): s.r.location = (0, -2000, 0)
