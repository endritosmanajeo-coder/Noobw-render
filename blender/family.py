# Shared helpers for the family Shorts: timeline, voices -> mouths, camera, light, smear frames, capes, costumes, breakable vase.
import sys, os, json; sys.path.insert(0, '/home/claude/p29'); sys.path.insert(0, '/home/claude/bl')
from cast import *
import soundfile as sf
STATIC = [None]
def yaw_to(dx, dy): return math.atan2(dx, -dy)
def bump(t, d=0.35): return math.exp(-t / d) if t >= 0 else 0.0
def smear(root, now, before, h=2.2, gain=1.0, lim=1.1):
    """one-frame cartoon stretch along the movement (the 'elongated in-between' of old cartoons); now/before = positions one frame apart"""
    if STATIC[0] is None: STATIC[0] = empty('static')
    if root.parent is None: root.parent = STATIC[0]
    v = Vector(now) - Vector(before); sp = v.length; k = clamp((sp - 0.32) * 0.9 * gain, 0, lim)
    if k < 0.02: root.matrix_parent_inverse = Matrix(); return
    d = v / sp; q = 1 / math.sqrt(1 + 0.6 * k); M = Matrix([[(q if i == j else 0.0) + (1 + k - q) * d[i] * d[j] for j in range(3)] for i in range(3)]).to_4x4(); c = Vector(now) + Vector((0, 0, h)) - d * sp * 0.35
    root.matrix_parent_inverse = Matrix.Translation(c) @ M @ Matrix.Translation(-c)
class Cape:
    """cloth hanging from the shoulders; set(wind 0..1.2, T): 0 hangs down, 1 flies straight back"""
    NX, NZ = 17, 20
    def __init__(s, name, parent, m, w=1.02, L=3.0, top=1.93, back=0.56, flare=1.35, mw=None):
        s.w, s.L, s.top, s.back, s.fl = w, L, top, back, flare; s.o = grid_mesh(name, [(0, 0, 0)] * (s.NX * s.NZ), s.NX, s.NZ, m, parent); add_ink(s.o, 0.02); sd = s.o.modifiers.new('th', 'SOLIDIFY'); sd.thickness = 0.05; s.o.modifiers.move(len(s.o.modifiers) - 1, 0); s.set(0.0, 0.0)
    def set(s, wind, T, ph=0.0, side=0.0):
        V = []; y = s.back; z = s.top; dl = s.L / (s.NZ - 1); R = []
        for j in range(s.NZ):
            u = j / (s.NZ - 1); a = 0.10 + wind * 1.45 * min(1, u * 2.2 + 0.25) + (0.10 + 0.38 * wind) * u * math.sin(T * (5 + 9 * wind) - u * 5.0 + ph); R.append((y, z, u)); y += math.sin(a) * dl; z -= math.cos(a) * dl
        for y, z, u in R:
            for i in range(s.NX): x = (2 * i / (s.NX - 1) - 1); f = 0.07 * u * math.cos(x * 9.0 + 0.6 * math.sin(T * 3 + ph)); V.append((x * s.w * (1 + (s.fl - 1) * u) + side * u * u, y + f * (1 - 0.4 * wind) - 0.10 * (abs(x) ** 3) * (1 - u), z + f * 0.8 * wind))
        s.o.data.vertices.foreach_set('co', np.array(V, np.float32).ravel()); s.o.data.update()
def pan_hat(ch):
    st = mat('#7d8ba3', 0.3, 0.6); r = empty(ch.name + '_pan', (0, 0.03, 1.13), ch.neck, (-0.10, 0.07, 0))
    loft('pan', [(0.0, 0.80, 0.80, 0), (-0.03, 0.86, 0.86, 0), (0.03, 0.87, 0.87, 0), (0.07, 0.81, 0.81, 0), (0.40, 0.77, 0.77, 0), (0.52, 0.72, 0.72, 0), (0.58, 0.60, 0.60, 0), (0.585, 0.0, 0.0, 0)], st, r, n=48, e=2.0, ink=0.022)
    h = obj('pan_handle', cyl_mesh(0.085, 1.15, 16, 0.04), (0.98, 0.72, 0.18), (math.pi / 2, 0, -0.95), r, mat('#2b2d38', 0.45)); add_ink(h, 0.016); return r
def shorts_over(ch, hexc, dots, hy=0.60):
    m = cloth(hexc, ch.name + '_over', hex2=dots, pattern='dots', folds=0.3); return loft(ch.name + '_shorts', [(-0.16, 0.98, hy - 0.06, 0), (-0.10, 1.05, hy, 0), (0.24, 1.055, hy + 0.01, 0), (0.30, 1.01, hy - 0.04, 0)], m, ch.body, e=9, n=48, ink=0.018)
def collar(ch, m, r=(0.62, 0.50)): return loft(ch.name + '_collar', [(1.90, r[0], r[1], 0), (1.94, r[0] + 0.10, r[1] + 0.08, 0), (2.06, r[0] + 0.10, r[1] + 0.08, 0), (2.10, r[0], r[1], 0)], m, ch.body, e=3.0, ink=0.018)
def stick(o, parent):
    """parent to a monster bone and keep the place it has now"""
    bpy.context.view_layer.update(); o.parent = parent; o.matrix_parent_inverse = parent.matrix_world.inverted()
class Shards:
    """a vase in pieces: break_(t since the crash) throws them, floor at z=0"""
    def __init__(s, prof, m, na=9, inner=None, seed=4):
        r = random.Random(seed); s.P = []; n = len(prof); cuts = sorted({0, 3, 5, 7, 9, n - 1}); s.par = empty('shards', (0, 0, 0))
        for a, b in zip(cuts[:-1], cuts[1:]):
            for k in range(na):
                a0, a1 = 2 * math.pi * (k + r.uniform(-0.1, 0.1)) / na, 2 * math.pi * (k + 1 + r.uniform(-0.1, 0.1)) / na; V = []; W = 5; H_ = (b - a) + 1; c = Vector((0, 0, 0))
                for q in range(a, b + 1):
                    for i in range(W): t = a0 + (a1 - a0) * i / (W - 1); V.append(Vector((prof[q][0] * math.sin(t), -prof[q][0] * math.cos(t), prof[q][1])))
                c = sum(V, Vector()) / len(V); me = grid_mesh('shard', [tuple(v - c) for v in V], W, H_, m, s.par); uv = me.data.uv_layers.new(name='UVMap') if not me.data.uv_layers else me.data.uv_layers[0]
                for lp in me.data.loops: v = V[lp.vertex_index]; uv.data[lp.index].uv = ((math.atan2(v.x, -v.y) / (2 * math.pi)) % 1.0, v.z / 1.83)
                sd = me.modifiers.new('th', 'SOLIDIFY'); sd.thickness = 0.055; me.rotation_mode = 'XYZ'; ang = (a0 + a1) / 2; sp = r.uniform(1.2, 3.4); s.P.append((me, c.copy(), Vector((math.sin(ang) * sp + r.uniform(-.5, .5), -abs(math.cos(ang)) * sp * 0.9 - r.uniform(0.2, 1.4), r.uniform(1.5, 4.5))), [r.uniform(-9, 9) for _ in 'xyz']))
    def set(s, t, origin):
        """t < 0: hidden; origin = where the vase broke"""
        for me, c, v, w in s.P:
            if t is None: me.location = (0, -900, 0); continue
            g = 16.0; z0 = origin[2] + c.z; tf = (v.z + math.sqrt(v.z ** 2 + 2 * g * max(0.01, z0 - 0.05))) / g; q = min(t, tf); k = 1.0 if t < tf else 1.0; sl = 0.12 * (1 - math.exp(-max(0, t - tf) * 7)); me.location = (origin[0] + c.x + v.x * (q + sl), origin[1] + c.y + v.y * (q + sl), max(0.05, z0 + v.z * q - g / 2 * q * q)); me.rotation_euler = [a * q for a in w] if t < tf else [round(w[0] * tf / math.pi) * math.pi + 1.45, 0.1, w[2] * tf]
