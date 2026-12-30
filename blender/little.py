# little.py - Noob W when he was small (30 Dec 2026): the baby with a pacifier, a school bag, a high chair, a birthday cake, a cupcake, the coffee table.
#   import little as LI; B = LI.Baby(); B.pose(v, T); B.v is the pose; LI.schoolbag(kid); C = LI.Cake(); C.at((x, y, z)); C.flame(T, k)
import math, random; import numpy as np, bpy
from mathutils import Vector, Matrix
import toon as TN, townsfolk as TF, face3d as F3, newkid as NK; from toon import loft, cloth, add_ink, Kid; from studio import mat, lin, empty, light; from cast import obj, cyl_mesh, sphere_mesh, rbox
D = bpy.data; PI = math.pi
def lathe(name, prof, m, parent=None, n=40, ink=.014, loc=(0, 0, 0)):
    V = [(r * math.cos(2 * PI * i / n), r * math.sin(2 * PI * i / n), z) for r, z in prof for i in range(n)]; F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(prof) - 1) for i in range(n)]
    me = D.meshes.new(name); me.from_pydata(V, [], F); [setattr(p, 'use_smooth', True) for p in me.polygons]; me.materials.append(m)
    import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    o = D.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.parent = parent; o.location = loc; (add_ink(o, ink) if ink else None); return o
class Baby:
    """one year old: a very big head, short legs that stand on their own little feet, three tiny hairs in the shape of a W, a pacifier"""
    SINK = .80
    def __init__(s, name='bb', scale=.50, head=1.72):
        yl = cloth('#ffc23a', name + '_yl', folds=.5, scale=3.0); wh = cloth('#fff6e2', name + '_wh', folds=.3); s.s = scale
        k = s.k = Kid(name, dict(skin=NK.SKIN, shirt='#ffc23a', shirt_m=yl, pants_m=yl, sleeve_m=yl, sleeve=.84, pants='#ffc23a', logo='W', phones=False, brow='#3a1f10', head=head, leg_w=.47), scale); HB = mat('#4a2714', .42); N = k.neck; n = name
        for x0, x1, z1, w in ((-.10, -.30, 1.62, .085), (.0, .02, 1.70, .095), (.10, .32, 1.62, .085)): NK.horn(n + '_w', [(x0, -.06, 1.18), (x0 * 1.6, -.12, 1.36), (x1 * .9, -.14, 1.50), (x1, -.10, z1)], w, w * .8, HB, N, ink=.012, n=16, k=14)
        for sx in (-1, 1): o = obj(n + '_ear', sphere_mesh(.13, 18), (sx * .635, .02, .58), (0, 0, 0), N, k.sk, scale=(.55, .8, 1)); add_ink(o, .012)
        s.feet = [rbox(n + '_foot', .47, .56, 0, .34, .15, wh, k.root, loc=(sx * .495, -.10, s.SINK), e=5, ink=.016) for sx in (-1, 1)]
        F3.upgrade(k); s.pac = empty(n + '_pac', (0, -.665, .235), N); a = obj(n + '_ps', sphere_mesh(.17, 24), (0, 0, 0), (0, 0, 0), s.pac, mat('#58c2f0', .35), scale=(1.15, .30, .85)); add_ink(a, .012); b = obj(n + '_pk', sphere_mesh(.075, 18), (0, -.075, 0), (0, 0, 0), s.pac, mat('#ffffff', .3)); add_ink(b, .010); tr = TN.torus_mesh(.095, .020) if hasattr(TN, 'torus_mesh') else None
        if tr: o = obj(n + '_pr', tr, (0, -.125, -.075), (PI / 2, 0, 0), s.pac, mat('#ff8a1f', .35)); add_ink(o, .008)
        s.root = k.root; s.neck = k.neck; s.head = k.head; s.fc = k.fc
    def pose(s, v, T=0.0, pac=True):
        q = dict(v); sk = s.s * q.get('s', 1.0); q['z'] = q.get('z', 0.0) - s.SINK * sk; s.k.T = T; s.k.pose(q, T); s.k.fc.draw(q, T); s.pac.scale = (1, 1, 1) if pac else (0, 0, 0); s.pac.location.y = -.665 - .012 * math.sin(T * 9)
        for f, sd, sx in zip(s.feet, 'LR', (-1, 1)): l = q.get('l' + sd, 0.0); f.location = (sx * .495, -.10 - 1.0 * math.sin(l), s.SINK + max(0, .55 * abs(math.sin(l)) if q.get('u' + sd, 0) else 0)); f.rotation_euler = (-.5 * l if q.get('u' + sd, 0) else 0, 0, 0)
    def reach(s, side, p): return s.k.reach(side, p, None)
    def free(s): s.k.free()
    def park(s): s.k.root.location = (0, -900, 0)
def schoolbag(k, c1='#2f7fd0', c2='#ffcf3a'):
    B = k.body; a, b = cloth(c1, k.name + '_bag', folds=.3), mat(c2, .45); r = empty(k.name + '_bagr', (0, .52, 0), B); rbox('bag', .68, .30, .30, 1.72, .14, a, r, loc=(0, .30, 0), e=6, ink=.018); rbox('bagf', .60, .06, .42, .98, .08, a, r, loc=(0, .64, 0), e=6, ink=.014); rbox('bagb', .12, .05, .86, 1.08, .03, b, r, loc=(0, .72, 0), e=6, ink=.010)
    for sx in (-1, 1): TF.tube('bags', [(sx * .56, .02, 1.98), (sx * .56, -.40, 2.045), (sx * .56, -.545, 1.90), (sx * .60, -.55, 1.30), (sx * .74, -.52, .80), (sx * .98, -.10, .55)], .075, b, B, ink=.010)
    return r
def highchair(m_w=None):
    r = empty('hchair', (0, -900, 0)); w = m_w or mat('#f2e3c6', .5); c = mat('#ff7d6b', .5)
    for sx in (-1, 1):
        for sy in (-1, 1): TF.tube('hc_l', [(sx * .95, sy * .85, 0), (sx * .62, sy * .52, 2.35)], .085, w, r, ink=.012)
    for z, k in ((.8, .84),): [TF.tube('hc_b', [(sx * k, -.74, z), (sx * k, .74, z)], .05, w, r, ink=.010) for sx in (-1, 1)]
    rbox('hc_s', .74, .66, 2.30, 2.46, .06, c, r, e=5, ink=.014); rbox('hc_bk', .74, .09, 2.46, 4.1, .07, c, r, loc=(0, .66, 0), e=5, ink=.014); rbox('hc_t', 1.0, .46, 3.02, 3.14, .05, w, r, loc=(0, -.92, 0), e=5, ink=.014); return r
class Flame:
    def __init__(s, parent, loc, k=1.0, L=60):
        s.r = empty('flame', loc, parent); s.k = k; s.a = obj('fl1', sphere_mesh(.085, 18), (0, 0, .13), (0, 0, 0), s.r, mat('#ff8f1a', .5, emit=1.7), scale=(1, 1, 1.9)); s.b = obj('fl2', sphere_mesh(.048, 14), (0, 0, .10), (0, 0, 0), s.r, mat('#ffe88a', .5, emit=2.6), scale=(1, 1, 1.8)); s.l = light('POINT', (0, 0, .2), 0, (1.0, .66, .30), .12, name='flame_l'); s.l.parent = s.r; s.l.visible_camera = False; s.L = L; s.set(0, 0)
    def set(s, T, k=1.0): q = k * (1 + .10 * math.sin(T * 23) + .07 * math.sin(T * 37 + 1)); s.r.scale = (max(.001, s.k * k * (1 - .06 * math.sin(T * 29))),) * 2 + (max(.001, s.k * q),); s.r.rotation_euler = (.10 * math.sin(T * 11) * k, .12 * math.sin(T * 8 + 2) * k, 0); s.l.data.energy = s.L * q
class Cake:
    def __init__(s):
        r = s.r = empty('cake', (0, -900, 0)); pk, cr, wh = mat('#ff8fb8', .4), mat('#e9b872', .7), mat('#fff8ee', .35); lathe('ck_p', [(0, 0), (1.35, 0), (1.42, .06), (1.42, .10), (0, .10)], wh, r); lathe('ck_1', [(1.12, .10), (1.14, .16), (1.14, .62), (1.10, .72), (0, .72)], cr, r); lathe('ck_2', [(1.165, .42), (1.19, .52), (1.185, .70), (1.10, .80), (0, .82)], pk, r); lathe('ck_3', [(.72, .80), (.75, .86), (.75, 1.20), (.70, 1.30), (0, 1.32)], wh, r)
        for i in range(12): a = 2 * PI * i / 12; o = obj('ck_d', sphere_mesh(.10, 14), (1.13 * math.cos(a), 1.13 * math.sin(a), .40 - .05 * (i % 2)), (0, 0, 0), r, pk, scale=(1, 1, 1.5)); q = obj('ck_c', sphere_mesh(.10, 14), (.92 * math.cos(a), .92 * math.sin(a), .88), (0, 0, 0), r, mat(('#ffd23a', '#58c2f0', '#7ad07a')[i % 3], .35)); add_ink(q, .008)
        import studio; studio.text('ck_n', '1', (0, -.06, 1.62), .95, mat('#ff4d5e', .4), r, extrude=.07); TF.tube('ck_w', [(0, 0, 1.98), (0, 0, 2.10)], .022, mat('#2b2230', .6), r, ink=0); s.f = Flame(r, (0, 0, 2.08), 1.5, 120)
    def at(s, p, k=1.0, rz=0.0): s.r.location = p; s.r.scale = (k,) * 3; s.r.rotation_euler = (0, 0, rz)
    def flame(s, T, k=1.0): s.f.set(T, k)
class Cupcake:
    """his own little cake: one tiny candle"""
    def __init__(s):
        r = s.r = empty('cup', (0, -900, 0)); lathe('cu_p', [(0, 0), (.24, 0), (.34, .36), (.31, .37), (0, .34)], mat('#58c2f0', .55), r, n=28); wh = mat('#fff3e4', .4)
        for z, q in ((.40, .36), (.55, .29), (.69, .20), (.81, .10)): o = obj('cu_i', sphere_mesh(1, 24), (0, 0, z), (0, 0, 0), r, wh, scale=(q, q, .13)); add_ink(o, .010)
        for i in range(9): a = i * 2.4; z = .42 + .045 * i; q = .35 - .024 * i; obj('cu_s', sphere_mesh(.032, 8), (q * math.cos(a), q * math.sin(a), z + .05), (0, 0, 0), r, mat(('#ff4d5e', '#ffd23a', '#58c26a', '#b06be0')[i % 4], .4))
        o = obj('cu_c', cyl_mesh(.040, .42, 14, .006), (0, 0, 1.06), (0, 0, 0), r, mat('#ff6fa0', .45)); add_ink(o, .008); s.f = Flame(r, (0, 0, 1.27), .95, 70)
    def on(s, M): s.r.matrix_world = M
    def flame(s, T, k=1.0): s.f.set(T, k)
    def park(s): s.r.matrix_world = Matrix.Translation((0, -900, 0))
def coffeetable():
    """low table with a mean sharp corner"""
    r = empty('ctable', (0, -900, 0)); w, d = mat('#8a5a34', .38), mat('#6d4426', .45); rbox('ct_t', 1.75, 1.05, 1.42, 1.62, .03, w, r, e=24, ink=.018); rbox('ct_u', 1.55, .88, .50, .60, .03, d, r, e=24, ink=.014)
    for sx in (-1, 1):
        for sy in (-1, 1): rbox('ct_l', .12, .12, 0, 1.42, .03, d, r, loc=(sx * 1.52, sy * .84, 0), e=12, ink=.014)
    return r
