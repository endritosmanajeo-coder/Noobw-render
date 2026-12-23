# monstermom.py: the Tall Man's MOTHER (22 Dec 2026). Same skeleton as our best monster, but with curlers, a green face mask, lashes, pearls, a purple robe with fur and slippers. Our own design.
#   from monstermom import MonsterMom; MM = MonsterMom(2.0); MM.pose({...same channels as Monster...}, T)
import math, random; import numpy as np, bpy
from mathutils import Vector, Matrix, Quaternion, Euler
import toon as TN, townsfolk as TF; from toon import loft, cloth, add_ink; from studio import mat, lin, empty; from cast import Monster, obj, cyl_mesh, sphere_mesh
D = bpy.data; PI = math.pi
def face_mask(src, col='#9fdc93', skin='#d8d2c4'):
    """the skull keeps its skin, but the front of the face is covered with a green cream (object coordinates of the head)"""
    m = src.copy(); m.name = 'mm_skin'; nt = m.node_tree; b = nt.nodes.get('Principled BSDF'); N = nt.nodes.new; L = nt.links.new; I = b.inputs['Base Color']; tc = N('ShaderNodeTexCoord'); sp = N('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'], sp.inputs[0])
    def M(op, a, b_): n = N('ShaderNodeMath'); n.operation = op; [L(v, n.inputs[i]) if hasattr(v, 'links') or not isinstance(v, (int, float)) else setattr(n.inputs[i], 'default_value', v) for i, v in enumerate((a, b_))]; return n.outputs[0]
    no = N('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 9.0; L(tc.outputs['Object'], no.inputs['Vector']); x = M('MULTIPLY', sp.outputs['X'], 3.05); z = M('MULTIPLY', M('SUBTRACT', sp.outputs['Z'], 2.26), 1.52); r = M('ADD', M('ADD', M('MULTIPLY', x, x), M('MULTIPLY', z, z)), M('MULTIPLY', no.outputs[0], .30)); f = M('MULTIPLY', M('LESS_THAN', r, 1.12), M('LESS_THAN', sp.outputs['Y'], .02))
    mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; L(f, mx.inputs['Factor']); mx.inputs['A'].default_value = (*lin(skin), 1); mx.inputs['B'].default_value = (*lin(col), 1); L(mx.outputs['Result'], I); b.inputs['Roughness'].default_value = .55; return m
class MonsterMom(Monster):
    FILE = 'the_tall_man'
    def __init__(s, scale=2.0, robe='#7b4bb3', trim='#f3e9ff', roll='#35c6c0', hair='#2c1b3d'):
        super().__init__(scale); o = s.o; h = o['head']; s.extra = []; keep = lambda x: (s.extra.append(x), x)[1]
        for i, sl in enumerate(h.material_slots):
            if sl.material and sl.material.name.startswith('skin') and not sl.material.name.startswith('skin2'): sl.material = face_mask(sl.material)
        lip = mat('#d2324f', .35)
        for i, sl in enumerate(o['jaw'].material_slots):
            if sl.material and sl.material.name.startswith('skin2'): sl.material = lip
        H, RL, BK, PE = mat(hair, .5), mat(roll, .35), mat('#15101c', .4), mat('#fbf6ee', .18, .7); rb = cloth(robe, 'mm_robe', folds=.55, scale=2.2); wh = cloth(trim, 'mm_trim', folds=.8, scale=7.0); bl = cloth('#553080', 'mm_belt', folds=.4)
        cap = keep(obj('mm_hair', sphere_mesh(1.0, 40), (0, .115, 2.60), (0, 0, 0), h, H, scale=(.385, .455, .50))); add_ink(cap, .012); keep(obj('mm_bun', sphere_mesh(.17, 28), (0, .52, 2.72), (0, 0, 0), h, H))
        for x, y, z, rx, ry, L_ in ((0, -.18, 3.03, 0, PI / 2, .46), (0, .08, 3.12, 0, PI / 2, .52), (0, .34, 3.03, 0, PI / 2, .46), (-.40, .08, 2.78, PI / 2, 0, .40), (.40, .08, 2.78, PI / 2, 0, .40)):
            R = empty('mm_roll', (x, y, z), h, (rx, ry, 0)); a = keep(obj('mm_rp', cyl_mesh(.108, L_, 28, .02), (0, 0, 0), (0, 0, 0), R, RL)); add_ink(a, .010); keep(obj('mm_rh', cyl_mesh(.128, L_ * .60, 28, .03), (0, 0, 0), (0, 0, 0), R, H))
        for sd, sx in (('L', -1), ('R', 1)):                                  # long lashes on the upper lids, and earrings
            for q in (0, 1, 2): keep(TF.tube('mm_lash', [(sx * (.018 + .042 * q), -.085 + .012 * q, .096 - .012 * q), (sx * (.045 + .068 * q), -.125 + .012 * q, .148 - .010 * q), (sx * (.085 + .098 * q), -.140 + .015 * q, .225 - .022 * q)], .0068, BK, o['eyelid_upper.' + sd], ink=0, taper=(1.3, 1.0, .3)))
            ea = keep(obj('mm_ear', sphere_mesh(.055, 20), (sx * .355, -.02, 1.98), (0, 0, 0), h, PE)); add_ink(ea, .008)
        n = 15                                                                # a string of pearls where the neck begins
        for i in range(n): a = 2 * PI * i / n; p = keep(obj('mm_pearl', sphere_mesh(.062, 18), (.235 * math.sin(a), -.235 * math.cos(a) - .02, .28 + .05 * math.cos(a)), (0, 0, 0), h, PE)); add_ink(p, .008)
        ch = o['chest']; c0 = [(-.95, .60, .44, 0), (-.80, .64, .47, 0), (-.40, .78, .54, 0), (.10, .98, .56, 0), (.45, 1.10, .52, 0), (.70, .95, .44, 0), (.86, .62, .36, 0), (.95, .36, .27, 0)]
        keep(loft('mm_top', c0, rb, ch, n=48, e=3.2, ink=.018, close=(False, False))); f_ = keep(loft('mm_fur', [(.82, .40, .30, 0), (.86, .56, .42, 0), (.95, .60, .45, 0), (1.05, .50, .38, 0), (1.08, .36, .27, 0)], wh, ch, n=80, e=2.6, ink=.012)); TN.plush(f_, .035, 5, 15.0)
        for sx in (-1, 1): keep(TF.plate('mm_lapel', [(sx * .06, -.55), (sx * .20, -.55), (sx * .46, .82), (sx * .28, .86)], -.575, wh, ch, ink=.010, th=.06))
        sk = [(.10, 1.32, 1.06, 0), (.22, 1.36, 1.10, 0), (.60, 1.18, .95, 0), (1.2, .92, .74, 0), (1.75, .70, .56, 0), (2.10, .62, .48, 0), (2.35, .60, .46, 0)]; s.skirt = keep(loft('mm_skirt', sk, rb, s.root, n=56, e=2.8, ink=.020, close=(False, False))); hm = keep(loft('mm_hem', [(.03, 1.26, 1.00, 0), (.05, 1.40, 1.14, 0), (.20, 1.46, 1.19, 0), (.34, 1.38, 1.12, 0), (.36, 1.28, 1.02, 0)], wh, s.root, n=120, e=2.8, ink=.012)); TN.plush(hm, .05, 5, 13.0)
        keep(loft('mm_belt', [(2.02, .62, .49, 0), (2.04, .68, .55, 0), (2.28, .68, .55, 0), (2.30, .62, .49, 0)], bl, s.root, n=48, e=2.8, ink=.012))
        for sd in 'LR':                                                       # wide sleeves on both parts of the arm, fur at the end
            ua, fa = o['upperarm.' + sd], o['forearm.' + sd]; keep(loft('mm_slv', [(-1.02, .26, .26, 0), (-.5, .27, .27, 0), (0, .31, .31, 0), (.16, .27, .27, 0), (.24, .12, .12, 0)], rb, ua, n=30, e=2.2, ink=.014)); keep(loft('mm_slv2', [(-.86, .42, .42, 0), (-.5, .35, .35, 0), (.0, .27, .27, 0), (.12, .20, .20, 0)], rb, fa, n=30, e=2.2, ink=.014)); cu = keep(loft('mm_cuff', [(-.98, .36, .36, 0), (-.96, .46, .46, 0), (-.86, .48, .48, 0), (-.78, .43, .43, 0)], wh, fa, n=60, e=2.2, ink=.010)); TN.plush(cu, .03, 6, 16.0)
        s.all = list(s.all) + s.extra
    def show(s, names=None):
        super().show(names)
        for x in s.extra: x.hide_render = False

# ---------------------------------------------------------------- the giant version: only her head comes through the door, on a neck like a snake
class GiantHead:
    """GH = GiantHead(2.6); GH.place(loc, ry, pitch, roll, sq); GH.face(...); GH.neck(points)  -  loc = middle of the skull's chin side, ry like all characters (0 = looks to -y)"""
    C0 = Vector((0, 0, 1.95))                                              # pivot inside the skull
    def __init__(s, S=2.6, rings=56, n=22):
        s.S = S; mm = MonsterMom(1.0); s.mm = mm; h = s.h = mm.o['head']; keep = {h} | set(h.children_recursive); bpy.context.view_layer.update()
        me = h.data = h.data.copy(); import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z < 1.50], context='FACES'); bm.to_mesh(me); bm.free(); me.update()
        for o in list(mm.all):
            if o not in keep:
                try: D.objects.remove(o, do_unlink=True)
                except Exception: pass
        W = h.matrix_world.copy(); h.parent = None; h.matrix_world = Matrix(); s.r = {k: q for k, q in mm.r.items()}; s.o = mm.o; s.all = [o for o in keep if o.name in D.objects]
        for o in s.all:
            if o.name.startswith('mm_pearl'): o.hide_render = True
        F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(rings - 1) for j in range(n)]; nm = D.meshes.new('mm_neck'); nm.from_pydata([(0, 0, -.01 * k) for k in range(rings * n)], [], F); nm.materials.append(mat('#cfc7b4', .6)); [setattr(p, 'use_smooth', True) for p in nm.polygons]
        s.nm, s.R, s.n = nm, rings, n; s.no = D.objects.new('mm_neck', nm); bpy.context.scene.collection.objects.link(s.no); add_ink(s.no, .035); PE = mat('#fbf6ee', .18, .7); s.pe = [obj('mm_pearl2', sphere_mesh(1.0, 18), (0, -900, 0), (0, 0, 0), None, PE) for _ in range(17)]; [add_ink(p, .012) for p in s.pe]; s.all += [s.no] + s.pe; s.park()
    def park(s): s.h.matrix_world = Matrix.Translation((0, -900, 0)); s.show(False)
    def show(s, on):
        for o in s.all:
            for q in [o] + list(o.children): q.hide_render = not on or q.name.startswith('mm_pearl') and q.parent is not None and q.parent.name.startswith('head')
    def rot(s, n, *axdeg):
        q = s.r[n].copy()
        for ax, d in axdeg: q = q @ Quaternion(ax, math.radians(d))
        s.o[n].rotation_quaternion = q
    def place(s, loc, ry=0.0, pitch=0.0, roll=0.0, sq=0.0, S=None):
        """pitch + = looks down; sq + = squashed flat (from the top)"""
        S = S or s.S; k = Matrix.Diagonal((S * (1 + .45 * sq), S * (1 + .45 * sq), S * (1 - sq), 1)); s.M = Matrix.Translation(Vector(loc)) @ Matrix.Rotation(ry, 4, 'Z') @ Matrix.Rotation(pitch, 4, 'X') @ Matrix.Rotation(roll, 4, 'Y') @ k; s.h.matrix_world = s.M @ Matrix.Translation(-s.C0); s.show(True); return s.M
    def face(s, lid=.2, lidlow=0.0, eye=1.12, gx=0.0, gy=0.0, jaw=5.0, lids=None):
        X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1); s.rot('jaw', (X, jaw))
        for i, sd in enumerate('LR'):
            l = lids[i] if lids else lid; s.rot('eyelid_upper.' + sd, (X, 39 * l)); s.rot('eyelid_lower.' + sd, (X, -39 * lidlow)); s.rot('eyeball.' + sd, (Z, 26 * gx), (X, -22 * gy))
            for n in ('eyeball.' + sd, 'eyelid_upper.' + sd, 'eyelid_lower.' + sd): s.o[n].scale = (eye,) * 3
    def neck(s, anchor, bend=.9, r0=.165, r1=.27, T_=0.0, wob=0.0):
        """anchor = world points from far away to near; the last bit grows straight out of the skull"""
        up = (s.M.to_3x3() @ Vector((0, 0, 1))).normalized(); base = s.M @ (Vector((0, .05, 1.60)) - s.C0); S = s.M.to_3x3().col[0].length; in_ = s.M @ (Vector((0, .02, 1.88)) - s.C0); P = [Vector(a) for a in anchor] + [base - up * S * bend, base, in_]; P = [P[0] * 2 - P[1]] + P + [in_ + up * S * .3]; m = len(P) - 3; C = []          # the last bit goes up INTO the skull
        for k in range(s.R): x = m * k / (s.R - 1); i = min(m - 1, int(x)); f = x - i; a, b, c, d = P[i], P[i + 1], P[i + 2], P[i + 3]; C.append(.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3))
        C = np.array(C); tg = np.gradient(C, axis=0); tg /= np.linalg.norm(tg, axis=1)[:, None]; ref = np.array(s.M.to_3x3().col[0].normalized()); Xx = np.zeros_like(C); v = ref
        for k in range(s.R - 1, -1, -1): v = v - tg[k] * (v @ tg[k]); v /= np.linalg.norm(v); Xx[k] = v
        Yy = np.cross(tg, Xx); u = np.linspace(0, 1, s.R); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]); uo = np.minimum(1, u * m / (m - 1)); r = S * (r1 + (r0 - r1) * uo ** .7) * np.interp(u * m, [m - 1, m - .6, m], [1, .80, .55]) * (1 + .055 * np.sin(L / (S * .16) * 2 * PI)) * (1 + wob * np.sin(u * 12 - T_ * 14)); a = np.linspace(0, 2 * PI, s.n, endpoint=False); V = C[:, None] + r[:, None, None] * (np.cos(a)[None, :, None] * Xx[:, None] + np.sin(a)[None, :, None] * Yy[:, None]); s.nm.vertices.foreach_set('co', V.astype(np.float32).ravel()); s.nm.update()
        k = int(s.R * .86 * (m - 1) / m); c, x_, y_, R_ = C[k], Xx[k], Yy[k], r[k]                                       # her pearls
        for i, p in enumerate(s.pe): b = 2 * PI * i / len(s.pe); q = c + (R_ + .035 * S) * (math.cos(b) * x_ + math.sin(b) * y_); p.location = q; p.scale = (.052 * S,) * 3
        s.C = C; s.r_ = r
