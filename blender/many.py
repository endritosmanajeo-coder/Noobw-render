# many.py - 30 Dec 2026: THE MANY. A completely new monster: one huge black hairy face with fifteen eyes, a grin full of needles and crooked branches on its head. It says "us".
#   import many as MN;  G = MN.Many(); G.set(T, (9.8, 3.4, 5.9), eyes=1, grin=1, jaw=0, scare=0, look=(0, 0));  G.park()        it looks to -x
import math, random; import numpy as np, bpy; from mathutils import Vector, Matrix
import furry as FU, townsfolk as TF; from studio import mat, lin, empty; from cast import obj, sphere_mesh; from toon import add_ink
D = bpy.data; PI = math.pi; RX, RY, RZ = 1.55, 2.75, 2.55
EY = [(-.78, .42, .50), (.80, .50, .55), (0, 1.18, .37), (-1.55, 1.02, .30), (1.62, 1.12, .33), (-.60, 1.68, .23), (.66, 1.76, .26), (-2.02, .30, .22), (2.08, .40, .24), (-1.25, 1.80, .17), (1.32, 1.88, .18), (.02, 2.02, .16), (-1.95, 1.42, .14), (2.0, 1.52, .15), (.02, .22, .20)]
def sx(y, z): return -RX * np.sqrt(np.clip(1 - (np.asarray(y, float) / RY) ** 2 - (np.asarray(z, float) / RZ) ** 2, .02, 1))
def _me(name, V, F, m, parent, smooth=True):
    me = D.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], F); me.materials.append(m); [setattr(p, 'use_smooth', smooth) for p in me.polygons]; o = D.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.parent = parent; return o
class Many:
    NM, UT, LT, NT = 41, 19, 18, 7
    def __init__(s, hairs=15000):
        s.r = empty('many', (0, -2000, 0)); s.r.rotation_mode = 'XYZ'; skin = mat('#120b1a', .8, spec=.35); n, k = 64, 40; r = np.random.default_rng(3); ph = r.random(12) * 6.28; V = []
        for j in range(k):
            b = -PI / 2 + PI * j / (k - 1)
            for i in range(n): a = 2 * PI * i / n; d = np.array([math.cos(b) * math.cos(a), math.cos(b) * math.sin(a), math.sin(b)]); q = 1 + .035 * math.sin(5 * d[1] + ph[0]) * math.sin(4 * d[2] + ph[1]) + .02 * math.sin(11 * d[1] + 7 * d[2] + ph[2]); q = 1 + (q - 1) * (.25 if d[0] < -.45 else 1); V.append((RX * d[0] * q * (1.25 if d[0] > 0 else 1), RY * d[1] * q, RZ * d[2] * q))
        F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(k - 1) for i in range(n)]; s.b = _me('many_b', V, F, skin, s.r); s.b.data.update()
        face = lambda P, N: np.where((P[:, 0] < -.35) & ((P[:, 1] / 2.35) ** 2 + ((P[:, 2] - .10) / 2.25) ** 2 < 1), 0.0, 1.0); s.fur = FU.Fur(s.b, hairs, 1.15, c1='#150e20', c2='#5a3580', tint=lambda P, N: np.random.default_rng(5).random(len(P)) ** 2.2, keep=face, rad=.034, seg=5, droop=.35, jit=.30, name='many_fur')
        AM, OR, BK = mat('#ffb000', .35, emit=.85), mat('#ff3a06', .35, emit=.70), mat('#0a0610', .25); s.e = []
        for i, (y, z, q) in enumerate(EY): x = float(sx(y, z)); e = empty('many_e', (x + .10 * q, y, z), s.r); w = obj('many_w', sphere_mesh(1, 26), (0, 0, 0), (0, 0, 0), e, OR if i in (2, 7, 10, 12) else AM, scale=(q * .62, q, q)); add_ink(w, .022); p = obj('many_p', sphere_mesh(1, 18), (-q * .56, 0, 0), (0, 0, 0), e, BK, scale=(q * .16, q * .20, q * .70)); h = obj('many_h', sphere_mesh(1, 10), (-q * .66, -q * .30, q * .36), (0, 0, 0), e, mat('#ffffff', .2, emit=1.5), scale=(q * .05, q * .13, q * .16)); s.e.append((e, p, w, q, 2.1 + 6.28 * random.Random(i).random(), y, z))
        M = s.NM; s.m = _me('many_m', [(0, 0, 0)] * (M * 4), [(j * M + i, j * M + i + 1, (j + 1) * M + i + 1, (j + 1) * M + i) for j in range(3) for i in range(M - 1)], mat('#4a0a2c', .6, emit=.35), s.r); T_ = s.NT; nt = s.UT + s.LT; s.t = _me('many_t', [(0, 0, 0)] * (nt * (T_ + 1)), [(q * (T_ + 1) + i, q * (T_ + 1) + (i + 1) % T_, q * (T_ + 1) + T_) for q in range(nt) for i in range(T_)], mat('#fff4d8', .35, emit=.55), s.r); add_ink(s.t, .014); br = mat('#1a1122', .7); rr = random.Random(8)
        for sg in (-1, 1):                                                            # two crooked branches
            P = [(0.1, sg * 1.15, 2.1), (.1, sg * 1.45, 3.0), (0, sg * 1.30, 3.7), (.1, sg * 1.85, 4.5), (0, sg * 1.70, 5.3)]; TF.tube('many_a', P, .17, br, s.r, ink=.02)
            for a, d, l in ((1, (0, .9, .5), .9), (2, (0, -.8, .75), .8), (3, (0, .9, .35), .9), (3, (0, -.7, .8), .7)): p = P[a]; TF.tube('many_a2', [p, (p[0], p[1] + sg * d[1] * l * .55, p[2] + d[2] * l * .5), (p[0], p[1] + sg * d[1] * l, p[2] + d[2] * l * 1.25)], .085, br, s.r, ink=.016)
        s.all = [o for o in s.r.children_recursive]; s.park()
    def park(s): s.r.location = (0, -2000, 0)
    def set(s, T, loc, k=1.0, rz=0.0, tilt=0.0, eyes=1.0, grin=1.0, jaw=0.0, scare=0.0, look=(0, 0), wind=0.0):
        s.r.location = loc; s.r.scale = (k,) * 3; s.r.rotation_euler = (tilt, 0, rz)
        for i, (e, p, w, q, ph, y, z) in enumerate(s.e):
            op = (eyes[i] if hasattr(eyes, '__len__') else eyes); bl = 1 - math.exp(-(((T * .9 + ph) % 2.9 - 1.4) / .045) ** 2) * (1 - scare); o_ = max(.04, op * bl); j = 1 + .32 * scare; e.scale = (max(.05, min(1, op * 3)) * j, j, o_ * j); e.rotation_euler = (0, 0, 0); c = 1 - .62 * scare; p.scale = (q * .16, q * .20 * (1 + .5 * scare) * c, q * .70 * c); gy, gz = look; p.location = (-q * (.60 - .10 * (gy * gy + gz * gz)), q * .40 * gy, q * .34 * gz); [setattr(x, 'hide_render', op < .03) for x in e.children]
        s.m.hide_render = s.t.hide_render = grin < .03; g = max(.02, grin); W = 2.12 * (.42 + .58 * min(1, g)) * (1 - .12 * scare); a = np.linspace(-1, 1, s.NM); up = lambda a: -1.16 + .58 * scare + (.92 * a * a) * min(1, g) * (1 - scare) - (.80 * a * a + .07 * np.sin(a * 11 + T * 26)) * scare; th = lambda a: (.10 + .62 * min(1.0, g) + .55 * jaw) * np.sqrt(np.clip(1 - a * a, 0, 1)) + .02; y = a * W; zu = up(a); zl = zu - th(a); rows = [zu, zu * .67 + zl * .33, zu * .33 + zl * .67, zl]
        s.m.data.vertices.foreach_set('co', np.concatenate([np.stack([sx(y, z) - .05, y, z], -1) for z in rows]).astype(np.float32).ravel()); s.m.data.update(); O = []; T_ = s.NT; an = np.linspace(0, 2 * PI, T_, endpoint=False)
        for n, sg in ((s.UT, -1), (s.LT, 1)):
            for i in range(n):
                u = -1 + 2 * (i + .5 + (0 if sg < 0 else .0)) / n; h = th(np.array(u)); yy = u * W; z0 = up(np.array(u)) if sg < 0 else up(np.array(u)) - h; ln = float(h) * (.80 + .18 * math.sin(i * 2.4)) * (1 - .25 * jaw); wd = W / n * .92; x0 = float(sx(yy, z0)) - .07; O += [(x0 + .05 * math.sin(q), yy + wd * math.cos(q), z0 - sg * .03 + .05 * math.sin(q) * 0) for q in an]; O.append((x0 - .10, yy + .05 * math.sin(i * 1.7), float(z0 + sg * ln)))
        s.t.data.vertices.foreach_set('co', np.array(O, np.float32).ravel()); s.t.data.update(); s.fur.comb(T, wind=(1.6 * scare + wind, .25 * math.sin(T * 2.2), .10), sway=.10)
