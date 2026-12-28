# newkid.py - the new kid of the family (28 Dec 2026): our own design, son of Mom and Dad. Hair in the shape of a W, orange headphones, a W on his chest.
#   from newkid import make_kid; W = make_kid(1)      styles 1 hoodie, 2 pajama, 3 scarf, 4 monster onesie
import math, random; import numpy as np, bpy
from mathutils import Vector
import toon as TN, townsfolk as TF, face3d as F3; from toon import loft, cloth, add_ink, Kid; from studio import mat, lin, empty; from cast import obj, cyl_mesh, sphere_mesh, cap_hair, rbox
D = bpy.data; PI = math.pi
def horn(name, pts, w, d, m, parent, ink=.016, n=26, k=22, tip=1.5, face=None):
    """one thick strand of hair: pts = 4 control points (Bezier) from the root to the tip, w/d = half width and depth at the root"""
    P = [Vector(p) for p in pts]; V = []; up = Vector(face) if face is not None else Vector((0, -1, 0))
    for i in range(k):
        u = i / (k - 1); a = (1 - u) ** 3; b = 3 * u * (1 - u) ** 2; c = 3 * u * u * (1 - u); e = u ** 3; C = P[0] * a + P[1] * b + P[2] * c + P[3] * e
        T = ((P[1] - P[0]) * (1 - u) ** 2 * 3 + (P[2] - P[1]) * 6 * u * (1 - u) + (P[3] - P[2]) * 3 * u * u).normalized(); X = T.cross(up).normalized(); Y = X.cross(T).normalized(); r = max(.0, (1 - u ** tip)) ** .82 * (1 + .22 * math.sin(PI * min(1, u * 1.6)))
        for j in range(n): f = 2 * PI * j / n; cs, sn = math.cos(f), math.sin(f); V.append(C + X * (w * r * abs(cs) ** .85 * (1 if cs > 0 else -1)) + Y * (d * r * abs(sn) ** .85 * (1 if sn > 0 else -1)))
    F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(k - 1) for j in range(n)] + [tuple(reversed(range(n)))]
    me = D.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], F); me.materials.append(m); [setattr(p, 'use_smooth', True) for p in me.polygons]
    import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    o = D.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.parent = parent; add_ink(o, ink); return o
def w_hair(ch, m, m2=None, big=1.0, fringe=True, sides=True, seed=4):
    """three big spikes = the letter W, from far away. m2 = colour of the middle spike"""
    n, N = ch.name, ch.neck; r = random.Random(seed); add_ink(cap_hair(n + '_hair', ch, m, front=1.02, back=.28, side=.60), .016); O = []; b = big
    O.append(horn(n + '_w1', [(-.30, -.12, 1.10), (-.50, -.16, 1.45), (-.78 * b, -.14, 1.62), (-.86 * b, -.12, 1.62 + .44 * b)], .30, .25, m, N)); O.append(horn(n + '_w3', [(.30, -.12, 1.10), (.50, -.16, 1.45), (.78 * b, -.14, 1.62), (.86 * b, -.12, 1.62 + .44 * b)], .30, .25, m, N)); O.append(horn(n + '_w2', [(0, -.16, 1.08), (-.03, -.22, 1.42), (.03, -.24, 1.62), (.02, -.18, 1.46 + .52 * b)], .30, .25, m2 or m, N))
    for x, y, z, tx, ty, tz, w in ((-.34, .24, 1.10, -.62, .46, 1.78, .27), (.34, .24, 1.10, .62, .46, 1.78, .27), (0, .28, 1.12, .02, .50, 1.92, .28), (-.22, .50, .90, -.36, .98, 1.22, .27), (.22, .50, .90, .36, .98, 1.22, .27), (0, .52, .70, 0, 1.02, .82, .30)): O.append(horn(n + '_wb', [(x, y, z), (x * 1.25, y * 1.25, z + .22), ((x + tx) / 2 * 1.15, (y + ty) / 2 * 1.1, (z + tz) / 2 + .12), (tx, ty, tz)], w, .23, m, N, face=(0, -1, .4)))
    if fringe:
        for x, tx, tz, w in ((-.40, -.50, .80, .17), (-.14, -.20, .74, .19), (.14, .10, .80, .18), (.40, .44, .84, .16)): O.append(horn(n + '_fr', [(x * .9, -.42, 1.20), (x, -.66, 1.18), (lerp_(x, tx, .5), -.72, 1.02), (tx, -.665, tz)], w, .085, m, N, ink=.013))
    if sides:
        for s in (-1, 1): O.append(horn(n + '_sd', [(s * .58, -.12, 1.02), (s * .68, -.20, .92), (s * .70, -.24, .74), (s * .655, -.30, .50)], .15, .085, m, N, ink=.013, face=(s, 0, 0)))
    return O
def lerp_(a, b, t): return a + (b - a) * t
def freckles(ch, col='#c98560'):
    m = mat(col, .6)
    for s in (-1, 1):
        for x, z in ((.36, .47), (.44, .53), (.44, .42)): obj('frk', sphere_mesh(.020, 10), (s * x, -math.sqrt(max(0, .628 ** 2 - x * x)) , z), (0, 0, 0), ch.neck, m, scale=(1, .35, 1))
def hood(ch, m, inner, z=0.0):
    """the hood lies behind the neck, with two strings"""
    B = ch.body; add = lambda *a, **k: loft(*a, **k); add(ch.name + '_hood', [(1.88, .60, .48, .06), (1.90, .74, .60, .08), (2.00, .84, .68, .12), (2.12, .84, .68, .15), (2.22, .74, .60, .17), (2.25, .62, .50, .17)], m, B, n=48, e=2.6, ink=.018); add(ch.name + '_hoodin', [(2.20, .62, .50, .17), (2.262, .60, .48, .17)], inner, B, n=48, e=2.6, ink=0)
    bk = loft(ch.name + '_hoodb', [(1.05, .10, .05, .55), (1.12, .34, .10, .56), (1.45, .58, .17, .57), (1.80, .66, .20, .54), (2.05, .62, .20, .50), (2.16, .42, .14, .48)], m, B, n=40, e=2.4, ink=.018); wh = mat('#fff7ea', .5)
    for s in (-1, 1): TF.tube(ch.name + '_str', [(s * .27, -.47, 1.93), (s * .29, -.545, 1.80), (s * .28, -.55, 1.55), (s * .30, -.555, 1.32)], .030, wh, B, ink=.010); a = obj(ch.name + '_tip', cyl_mesh(.045, .13, 16, .015), (s * .30, -.558, 1.27), (0, 0, 0), B, mat('#ff8a1f', .35)); add_ink(a, .010)
def pocket(ch, m):
    TF.plate(ch.name + '_pock', [(-.62, .08), (.62, .08), (.62, .20), (.42, .46), (-.42, .46), (-.62, .20)], -.505, m, ch.body, ink=.014, th=.05)
def cuffs(ch, m):
    pass
STY = {1: 'hoodie', 2: 'pajama', 3: 'scarf', 4: 'monster onesie'}
SKIN = '#f0b890'
def make_kid(style=1, name='w', scale=.8):
    HB = mat('#4a2714', .42); OR = '#ff8a1f'
    if style == 1:
        red = cloth('#e4392f', name + '_red', folds=.55, scale=3.0); rd2 = cloth('#c92c25', name + '_red2', folds=.45, scale=3.4)
        k = Kid(name, dict(skin=SKIN, shirt='#e4392f', shirt_m=red, sleeve_m=red, sleeve=.86, pants='#33406e', logo='W', phones=True, shoes='#fff3e2', sole='#e4392f', brow='#3a1f10', head=1.12), scale); w_hair(k, HB); hood(k, red, rd2); pocket(k, rd2)
    elif style == 2:
        yl = cloth('#ffb11f', name + '_yl', folds=.5, scale=3.0); k = Kid(name, dict(skin=SKIN, shirt='#ffb11f', shirt_m=yl, pants_m=yl, sleeve_m=yl, sleeve=.84, pants='#ffb11f', logo='W', phones=True, shoes='#7b4bb3', sole='#5a3390', brow='#3a1f10', head=1.12), scale); w_hair(k, HB, big=1.12, seed=7)
        st = mat('#fff3cf', .6); r = random.Random(3)
        for x, z in ((-.76, 1.72), (.74, 1.66), (-.80, 1.05), (.80, 1.00), (-.70, .38), (.68, .34), (-.10, .24), (.25, 1.82), (-.35, 1.84)):
            star(name + '_st', (x, -.507, z), .10, st, k.body, r.uniform(0, 1))
        for s in (-1, 1): slipper_face(k, s)
    elif style == 3:
        wh = cloth('#f6f3ee', name + '_wh', folds=.5, scale=3.0); rdm = cloth('#e0322c', name + '_scarf', folds=.7, scale=5.0); BK = mat('#1b1826', .38); WS = mat('#f4f1ff', .4)
        k = Kid(name, dict(skin=SKIN, shirt='#f6f3ee', shirt_m=wh, sleeve_m=wh, sleeve=.84, pants='#2a2c3e', phones=False, shoes='#ffffff', sole='#e0322c', brow='#1b1826', head=1.12), scale); w_hair(k, BK, WS); text_w(k, '#e0322c')
        lo = loft(name + '_scf', [(1.90, .66, .54, 0), (1.94, .82, .68, 0), (2.04, .88, .74, .01), (2.16, .84, .70, .01), (2.24, .72, .58, .01)], rdm, k.body, n=60, e=2.5, ink=.018); TN.plush(lo, .03, 5, 7.0)
        for x, rz, L in ((.80, -.16, 1.30), (.60, .06, .80)): rbox(name + '_end', .17, .05, -L, 0, .05, rdm, k.body, loc=(x, -.62, 2.0), e=5, ink=.014, rot=(-.10, rz, 0))
        for s in 'LR': k.slv[s].o.data.materials[0] = wh
    else:
        tl = cloth('#2fb5a4', name + '_tl', folds=.5, scale=3.0); be = cloth('#f7f0d6', name + '_be', folds=.3, scale=3.0)
        k = Kid(name, dict(skin=SKIN, shirt='#2fb5a4', shirt_m=tl, pants_m=tl, sleeve_m=tl, sleeve=.90, pants='#2fb5a4', phones=False, shoes='#2fb5a4', sole='#1f8a7d', brow='#3a1f10', head=1.12), scale); [add_ink(cap_hair(name + '_hair', k, HB, front=1.02, back=.28, side=.60), .012)] + [horn(name + '_fr', [(x * .9, -.42, 1.16), (x, -.64, 1.14), (lerp_(x, tx, .5), -.70, 1.00), (tx, -.660, tz)], w_, .075, HB, k.neck, ink=.012) for x, tx, tz, w_ in ((-.36, -.46, .80, .15), (-.12, -.18, .74, .17), (.14, .10, .80, .16), (.36, .40, .84, .14))]
        TF.plate(name + '_bel', [(.60 * math.cos(a), .92 + .72 * math.sin(a)) for a in np.linspace(0, 2 * PI, 40, endpoint=False)], -.505, be, k.body, ink=.012, th=.03); text_w(k, '#2fb5a4', y=-.545)
        monster_hood(k, tl)
    F3.upgrade(k); freckles(k); return k
def text_w(k, col, y=-.512):
    from studio import text; text(k.name + '_logo', 'W', (0, y, .92), 1.05, mat(col, .6), k.body, extrude=.016)
def star(name, p, r, m, parent, a0=0.0):
    pts = [(p[0] + (r if i % 2 == 0 else r * .45) * math.sin(a0 + i * PI / 5), p[2] + (r if i % 2 == 0 else r * .45) * math.cos(a0 + i * PI / 5)) for i in range(10)]; TF.plate(name, pts, p[1], m, parent, ink=0, th=.012)
def slipper_face(k, s):
    an = k.shoe['L' if s < 0 else 'R']; wh, bk = mat('#ffffff', .25), mat('#15101c', .3)
    for e in (-1, 1): a = obj('sl_eye', sphere_mesh(.15, 20), (e * .19, -.52, .12), (0, 0, 0), an, wh); add_ink(a, .012); obj('sl_pu', sphere_mesh(.065, 14), (e * .17, -.655, .13), (0, 0, 0), an, bk)
    for e in (-1, 0, 1): a = obj('sl_t', sphere_mesh(.055, 12), (e * .17, -.71, -.13), (0, 0, 0), an, wh, scale=(1, .8, 1.3)); add_ink(a, .008)
def monster_hood(k, m):
    N = k.neck; V = []; nn, R = 56, []; wh = mat('#fffaf0', .35)
    rings = [(.02, 1.42)] + [(.42 * q / 3, 1.42) for q in (1, 2, 3)] + [(.42 + .34 * math.sin(a), 1.08 + .34 * math.cos(a)) for a in (.3, .6, .9, 1.2, 1.571)]; K = len(rings) + 8
    for i in range(K):
        for j in range(nn):
            a = 2 * PI * j / nn; fr = -math.cos(a); zb = 1.06 if fr > .62 else lerp_(-.02, 1.06, max(0, min(1, (fr - .30) / .32)) ** .7) if fr > .30 else -.02
            if i < len(rings): rr, z = rings[i]
            else: q = (i - len(rings) + 1) / 8; rr = .76 + .02 * math.sin(q * PI); z = lerp_(1.08, zb, q)
            V.append((rr * math.sin(a), rr * math.cos(a), max(z, zb)))
    from toon import INK_ON; from cast import grid_mesh; o = grid_mesh(k.name + '_hd', V, nn, K, m, N, closed=True); sd = o.modifiers.new('th', 'SOLIDIFY'); sd.thickness = .05; sd.offset = -1; add_ink(o, .018)
    for s in (-1, 1): a = obj('hd_eye', sphere_mesh(.23, 26), (s * .34, -.36, 1.50), (0, 0, 0), N, wh); add_ink(a, .014); obj('hd_pu', sphere_mesh(.10, 18), (s * .32, -.555, 1.55), (0, 0, 0), N, mat('#15101c', .3)); horn('hd_horn', [(s * .50, .08, 1.30), (s * .62, .08, 1.52), (s * .74, .06, 1.66), (s * .70, .02, 1.86)], .13, .13, mat('#ffcf5a', .4), N)
    for i in range(7):
        a = lerp_(-.86, .86, i / 6); x, y = .75 * math.sin(a), -.75 * math.cos(a); t = horn('hd_t', [(x, y, 1.14), (x, y - .01, 1.08), (x, y - .01, 1.00), (x * .99, y, .93)], .085, .04, wh, N, ink=.010, n=14, k=10, face=(math.sin(a), -math.cos(a), 0))
