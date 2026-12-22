# cast.py - Dad, Mom, the Tall Man, the blanket and the props of "Mom vs Monster". Uses bl/toon.py (Noob W 2.0).
import sys, re, math, random; sys.path.insert(0, '/home/claude/bl')
from studio import *; import studio, toon as TN
from toon import loft, rbox, Tube, cloth, skin_mat, Kid, Act, add_ink, clamp
from mathutils import Vector, Matrix, Quaternion, Euler
import numpy as np
D = bpy.data
G3 = '/home/claude/assets/gpt3d/'

def glb(path):
    b = set(D.objects); bpy.ops.import_scene.gltf(filepath=path); return list(set(D.objects) - b)
def on_neck(objs, ch):
    for o in objs:
        if o.parent is None or o.parent not in objs: o.parent = ch.neck; o.matrix_parent_inverse.identity(); o.location = (0, 0, 0); o.rotation_mode = 'XYZ'; o.rotation_euler = (0, 0, 0); o.scale = (1, 1, 1)
def recolor(objs, hexc, rough=0.5):
    m = mat(hexc, rough)
    for o in objs:
        if o.type == 'MESH':
            for i in range(len(o.data.materials)): o.data.materials[i] = m
def grid_mesh(name, V, nx, ny, m, parent=None, closed=False, smooth=True):
    """V: (nx*ny, 3) points, row by row"""
    F = [(j * nx + i, j * nx + (i + 1) % nx, (j + 1) * nx + (i + 1) % nx, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx if closed else nx - 1)]
    me = D.meshes.new(name); me.from_pydata([tuple(map(float, v)) for v in V], [], F); me.update()
    for p in me.polygons: p.use_smooth = smooth
    o = D.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.parent = parent; me.materials.append(m); return o
def fur(name, base, n, length, m, parent, seed=1, droop=0.35, width=0.035):
    """soft short tufts on the outside of base points [(p, normal)]"""
    r = random.Random(seed); V, F = [], []
    for _ in range(n):
        p, nn = r.choice(base); p = Vector(p) + Vector((r.uniform(-.04, .04), r.uniform(-.04, .04), r.uniform(-.03, .03))); nn = (Vector(nn) + Vector((r.uniform(-.5, .5), r.uniform(-.5, .5), r.uniform(-.3, .4)))).normalized()
        L = length * r.uniform(0.6, 1.15); t = nn.cross(Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1)))).normalized() * width; q = p + nn * L + Vector((0, 0, -droop * L)); k = len(V); V += [p - t, p + t, q]; F.append((k, k + 1, k + 2))
    me = D.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], F); o = D.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.parent = parent; me.materials.append(m); return o
def cap_hair(name, ch, m, r=0.668, top=1.29, bev=0.27, front=0.99, back=0.35, side=0.62, n=56):
    """a clean hair shell on the head: high hairline in front, low at the back"""
    V = []; rings = [(0.02, top)] + [((r - bev) * k / 3, top) for k in (1, 2, 3)] + [(r - bev + bev * math.sin(a), top - bev + bev * math.cos(a)) for a in (0.3, 0.6, 0.9, 1.2, 1.571)]; K = len(rings) + 7
    for i in range(K):
        for j in range(n):
            a = 2 * math.pi * j / n; fr = -math.cos(a)                                   # fr = +1 at the front (-y)
            zb = lerp(side, front, clamp(fr) ** 0.6) if fr > 0 else lerp(side, back, clamp(-fr) ** 0.8)
            if i < len(rings): rr, z = rings[i]
            else: k = (i - len(rings) + 1) / 7; rr = r + 0.012 * math.sin(k * math.pi); z = lerp(top - bev, zb, k)
            z = max(z, zb); V.append((rr * math.sin(a), rr * math.cos(a), z))
    return grid_mesh(name, V, n, K, m, ch.neck, closed=True)

def horseshoe(name, ch, m, a0=0.86, zt=1.03, zb=0.52, thick=0.115):
    """half-bald dad hair: a soft band around the sides and the back, in clumps, fitted to the real head by ray casting"""
    from mathutils.bvhtree import BVHTree
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); T = BVHTree.FromObject(ch.head, dg); M = ch.neck.matrix_world.inverted() @ ch.head.matrix_world; Mi = M.inverted()
    def R(a, z):
        o = Mi @ Vector((3 * math.sin(a), -3 * math.cos(a), z)); d = (Mi.to_3x3() @ Vector((-math.sin(a), math.cos(a), 0))).normalized(); h = T.ray_cast(o, d)[0]
        return math.hypot(*(M @ h).xy) if h else 0.6
    n, kk = 260, 18; V = []
    for i in range(n):
        u = i / (n - 1); a = a0 + (2 * math.pi - 2 * a0) * u; e = min(u, 1 - u) / 0.075; cap = math.sqrt(max(0.0, 1 - (1 - min(1, e)) ** 2)); bk = math.sin(math.pi * u)   # a = 0 is the face, a = pi the back; cap rounds both ends
        cl = abs(math.sin(u * math.pi * 13.0)) ** 0.8; t = thick * (0.55 + 0.62 * cl) * cap; top = zt + 0.05 * bk + 0.085 * cl; bot = zb - 0.16 * bk - 0.10 * cl; mid = (top + bot) / 2; hh = (top - bot) / 2 * (0.30 + 0.70 * cap)
        for k in range(kk):
            f = 2 * math.pi * k / kk; z = mid + hh * math.cos(f); r = R(a, z) + (t * math.sin(f) ** 0.7 if 0 < f < math.pi else -0.05); V.append((r * math.sin(a), -r * math.cos(a), z))
    F = [(i * kk + k, i * kk + (k + 1) % kk, (i + 1) * kk + (k + 1) % kk, (i + 1) * kk + k) for i in range(n - 1) for k in range(kk)] + [tuple(range(kk)), tuple(reversed(range((n - 1) * kk, n * kk)))]
    me = D.meshes.new(name); me.from_pydata([tuple(map(float, v)) for v in V], [], F); me.update()
    for q in me.polygons: q.use_smooth = True
    import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    o = D.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.parent = ch.neck; me.materials.append(m); add_ink(o, 0.016); return o

# ---------------------------------------------------------------- Dad
def make_dad():
    pj = cloth('#dfe9f7', 'pyjama', hex2='#3f6cb4', pattern='stripes', folds=0.3)
    d = Kid('dad', dict(skin='#eab08a', shirt='#dfe9f7', pants='#dfe9f7', shirt_m=pj, pants_m=pj, sleeve_m=pj, sleeve=0.84, belly=0.17, shoes='#7a4a34', sole='#5b3525', brow='#4a2c1c', stubble='#6b4a3a', head=1.12), 1.02)
    B = d.body; bt = mat('#f7f3e8', 0.4); tr = mat('#3f6cb4', 0.7)
    fy = lambda z: -(0.5 + 0.17 * 1.8 * (np.interp(z, (0.35, 0.7, 1.05, 1.4, 1.7), (0.7, 1.0, 0.8, 0.3, 0.0))))
    for z in (0.40, 0.84, 1.28): obj('dad_btn', cyl_mesh(0.075, 0.05, 20, 0.015), (0, float(fy(z)) - 0.005, z), (math.pi / 2, 0, 0), B, bt)
    rbox('dad_placket', 0.11, 0.03, 0.05, 1.72, 0.03, tr, B, loc=(0, -0.50, 0), e=6, ink=0.0).hide_render = True
    for sx in (-1, 1): rbox('dad_flap', 0.17, 0.035, -0.20, 0.17, 0.03, tr, B, loc=(sx * 0.27, -0.515, 1.86), e=6, ink=0.012, rot=(0.10, sx * 0.36, 0))
    HM = mat('#5b3822', 0.45); horseshoe('dad_sides', d, HM)
    for k, (x, y, r_) in enumerate(((-0.12, -0.05, -0.5), (0.02, 0.0, 0.05), (0.14, 0.05, 0.55))):                                # three brave hairs on top
        cu = D.curves.new('dad_strand', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.022; cu.bevel_resolution = 2; cu.use_fill_caps = True; sp = cu.splines.new('BEZIER'); sp.bezier_points.add(1)
        p0, p1 = sp.bezier_points; p0.co = (x, y, 1.20); p0.handle_right = (x, y, 1.42); p0.handle_left = (x, y, 1.1); p1.co = (x + 0.32 * math.sin(r_), y - 0.08, 1.50); p1.handle_left = (x + 0.1 * math.sin(r_), y, 1.52); p1.handle_right = (x + 0.4 * math.sin(r_), y, 1.46)
        o = D.objects.new('dad_strand', cu); bpy.context.scene.collection.objects.link(o); o.parent = d.neck; cu.materials.append(HM)
    d.mu = {}; d.fc.mdy = 30.0
    for sx in (-1, 1):                                                                  # moustache: two bushy halves that can bristle or droop
        piv = empty(f'dad_mu{sx}', (sx * 0.02, -0.645, 0.475), d.neck); piv.scale = (0.80, 0.85, 0.74); secs = [(0.0, 0.10, 0.075, 0), (0.05, 0.125, 0.095, 0), (0.16, 0.115, 0.09, 0), (0.27, 0.085, 0.07, 0.03), (0.35, 0.045, 0.045, 0.06), (0.385, 0.012, 0.015, 0.075)]
        h = loft(f'dad_muh{sx}', secs, HM, piv, n=20, e=2.4, ink=0.013, rot=(0, sx * math.radians(98), 0)); d.mu[sx] = piv
    return d
def moustache(d, m):
    """m: +1 proud and up, 0 rest, -1 hanging down"""
    for sx, p in d.mu.items(): p.rotation_euler = (0, -sx * 0.42 * m, 0)
def make_plunger():
    P = empty('plunger'); wood = mat('#c98f55', 0.5); red = mat('#c8372d', 0.35)
    a = obj('pl_stick', cyl_mesh(0.075, 2.0, 20, 0.03), (0, 0, 0.75), (0, 0, 0), P, wood); add_ink(a, 0.016)
    b = loft('pl_cup', [(1.62, 0.10, 0.10, 0), (1.70, 0.17, 0.17, 0), (1.80, 0.26, 0.26, 0), (1.95, 0.38, 0.38, 0), (2.12, 0.44, 0.44, 0), (2.17, 0.47, 0.47, 0), (2.21, 0.47, 0.47, 0), (2.22, 0.40, 0.40, 0), (2.10, 0.34, 0.34, 0), (1.92, 0.22, 0.22, 0)], red, P, n=32, e=2.0, ink=0.018, close=(True, True)); return P
def hold(ch, side, thing, rx=0.0, ry=0.0, rz=0.0, off=(0, 0, 0)):
    """put a prop in an arm end; it follows the forearm"""
    Me, wr = ch.wr[side]; thing.parent = ch.body; thing.matrix_parent_inverse.identity()
    thing.matrix_basis = Matrix.Translation(wr) @ Me.to_3x3().to_4x4() @ Euler((rx, ry, rz)).to_matrix().to_4x4() @ Matrix.Translation(off)

# ---------------------------------------------------------------- Mom
def make_mom():
    rb = cloth('#ff8fb0', 'robe', folds=0.55, scale=3.4); wh = cloth('#fff4ea', 'robe_trim', folds=0.8, scale=9.0); belt = cloth('#d85f88', 'robe_belt', folds=0.4)
    m = Kid('mom', dict(skin='#f2c29c', shirt='#ff8fb0', pants='#f2c29c', pants_m=skin_mat('#f2c29c', 'mom_legs'), leg_w=0.27, shirt_m=rb, sleeve_m=rb, sleeve=0.84, brow='#4a2a1c', lashes=True, mask='#a9dca0', lip='#b8324a', head=1.12), 1.0)
    B = m.body
    m.skirt = loft('mom_skirt', [(-1.12, 1.16, 0.78, 0), (-1.10, 1.21, 0.83, 0), (-0.95, 1.20, 0.82, 0), (-0.6, 1.12, 0.70, 0), (0.0, 1.05, 0.575, 0), (0.42, 1.03, 0.545, 0), (0.60, 1.02, 0.53, 0)], rb, B, n=44, e=6, ink=0.022, close=(False, False))
    hem = loft('mom_hem', [(-1.235, 1.10, 0.72, 0), (-1.225, 1.20, 0.82, 0), (-1.16, 1.265, 0.885, 0), (-1.06, 1.275, 0.895, 0), (-0.98, 1.25, 0.87, 0), (-0.945, 1.19, 0.81, 0)], wh, B, n=96, e=9, ink=0.014); TN.plush(hem, 0.045, 5, 16.0)
    b = loft('mom_belt', [(0.46, 1.03, 0.545, 0), (0.48, 1.075, 0.59, 0), (0.68, 1.075, 0.59, 0), (0.70, 1.03, 0.545, 0)], belt, B, n=44, e=9, ink=0.016)
    for sx, a in ((-1, 0.32), (1, -0.32)): rbox('mom_tie', 0.10, 0.05, -0.72, 0.0, 0.05, belt, B, loc=(0.22 + 0.05 * sx, -0.64, 0.56), e=5, ink=0.014, rot=(-0.08, a, 0))
    obj('mom_knot', sphere_mesh(0.15, 20), (0.22, -0.64, 0.58), (0, 0, 0), B, belt, scale=(1.1, 0.7, 0.9))
    for sx in (-1, 1): rbox('mom_lapel', 0.14, 0.075, -0.80, 0.80, 0.07, wh, B, loc=(sx * 0.30, -0.53, 1.28), e=5, ink=0.014, rot=(0, -sx * 0.40, 0))
    rbox('mom_neckfur', 0.72, 0.52, 1.92, 2.10, 0.08, wh, B, e=3.2, ink=0.014)
    H = mat('#6a3b22', 0.45); PK = mat('#ff5fa2', 0.35); cap = cap_hair('mom_hair', m, H); add_ink(cap, 0.016); m.rollers = []
    for (x, y, z, rx, ry, L) in ((0, -0.40, 1.33, 0, math.pi / 2, 0.62), (0, 0.02, 1.43, 0, math.pi / 2, 0.70), (0, 0.43, 1.32, 0, math.pi / 2, 0.62), (-0.66, 0.05, 1.05, math.pi / 2, 0, 0.56), (0.66, 0.05, 1.05, math.pi / 2, 0, 0.56)):
        R = empty('mom_roll', (x, y, z), m.neck, (rx, ry, 0)); m.rollers.append(R); a = obj('mom_rp', cyl_mesh(0.165, L, 28, 0.03), (0, 0, 0), (0, 0, 0), R, PK); add_ink(a, 0.014)
        obj('mom_rh', cyl_mesh(0.195, L * 0.60, 28, 0.05), (0, 0, 0), (0, 0, 0), R, H)
    SL = mat('#ff7db4', 0.8); SL2 = cloth('#ffa3cb', 'slip_fur', folds=0.5, scale=14); m.slip = {}
    for side in 'LR':                                                                   # fluffy slippers with a pompom
        an = m.shoe[side]; rbox(f'mom_sl_sole{side}', 0.50, 0.70, -0.25, -0.14, 0.05, mat('#fff1e4', 0.7), an, loc=(0, -0.16, 0), e=3.4, ink=0.016)
        o = loft(f'mom_sl{side}', [(z, x * f, y * f, oy) for (z, x, y, oy) in [(lerp(-0.15, 0.27, k / 26), 0, 0, 0) for k in range(27)] for f in (1,)] if False else [(-0.15 + 0.42 * k / 26, 0.50 * math.sqrt(max(0.003, 1 - max(0, (k / 26 - 0.35) / 0.65) ** 2.4)), 0.67 * math.sqrt(max(0.003, 1 - max(0, (k / 26 - 0.35) / 0.65) ** 2.0)), -0.17 - 0.16 * (k / 26) ** 2) for k in range(27)], SL2, an, n=84, e=2.8, ink=0.0); TN.plush(o, 0.05, 3 if side == 'L' else 4, 11.0)
        pp = obj(f'mom_pom{side}', sphere_mesh(0.17, 48).copy(), (0, -0.56, 0.27), (0, 0, 0), an, cloth('#ffffff', 'pom', folds=0.6, scale=12)); TN.plush(pp, 0.04, 9, 22.0)
    return m

# ---------------------------------------------------------------- the Tall Man (GPT Pack 15), now with living eyes, lids, jaw and springs
class Monster:
    FILE = 'the_tall_man'                                                           # any of monsters15: all share this skeleton
    B0 = dict(x=0.0, y=0.0, z=0.0, ry=0.0, s=1.0, bend=0.0, mid=0.0, reach=0.0, reachL=0.0, reachR=0.0, spread=0.0, hy=0.0, hp=0.0, ht=0.0, jaw=6.0, lid=0.35, lidlow=0.0, eye=1.0, gx=0.0, gy=0.0, hs=1.0, tr=0.0, fing=0.0)
    def __init__(s, scale=1.55):
        s.s = scale; s.root = empty('tm_root', (0, -900, 0)); imp = glb(G3 + f'monsters15/{s.FILE}.glb'); s.o = {re.sub(r'\.\d{3}$', '', o.name): o for o in imp}; s.all = imp
        for o in imp:
            if o.parent is None or o.parent not in imp: o.parent = s.root; o.matrix_parent_inverse.identity(); o.location = (0, 0, 0)
        for n, o in s.o.items():
            if o.rotation_mode != 'QUATERNION': o.rotation_mode = 'QUATERNION'
        s.r = {n: o.rotation_quaternion.copy() for n, o in s.o.items()}; s.l = {n: o.location.copy() for n, o in s.o.items()}
        for n in ('head', 'chest', 'belly', 'upperarm.L', 'upperarm.R', 'forearm.L', 'forearm.R', 'hand.L', 'hand.R', 'thigh.L', 'thigh.R', 'shin.L', 'shin.R', 'foot.L', 'foot.R'):
            if s.o.get(n) and s.o[n].type == 'MESH': add_ink(s.o[n], 0.016)
    def q(s, n, ax, deg): return Quaternion(ax, math.radians(deg))
    def rot(s, n, *axdeg):
        q = s.r[n].copy()
        for ax, d in axdeg: q = q @ Quaternion(ax, math.radians(d))
        s.o[n].rotation_quaternion = q
    def pose(s, v, T=0.0):
        g = lambda k: v.get(k, s.B0[k]); tr = g('tr'); j = [tr * 0.05 * math.sin(T * 24 * a + b) for a, b in ((2.2, 0.4), (2.8, 1.1))] if tr else (0, 0)
        s.root.location = (g('x') + j[0], g('y'), g('z')); s.root.rotation_euler = (0, 0, g('ry')); s.root.scale = (s.s * g('s'),) * 3; X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
        s.rot('belly', (X, 40 * g('bend'))); s.rot('chest', (X, 26 * g('bend') + 18 * g('mid'))); s.rot('neck', (Z, g('hy')), (X, g('hp') + j[1] * 30), (Y, g('ht')))
        s.o['head'].scale = (g('hs'),) * 3; s.rot('jaw', (X, g('jaw')))
        for sd, sx, ph in (('L', -1, 0.0), ('R', 1, 1.4)):
            r = g('reach') + g('reach' + sd); s.rot('upperarm.' + sd, (X, -70 * r - 2.5 * math.sin(T * 0.8 + ph)), (Y, sx * 14 * g('spread'))); s.rot('forearm.' + sd, (X, -32 * r)); s.rot('hand.' + sd, (X, 14 * math.sin(T * 1.3 + ph) * 0.4 - 26 * g('fing')))
            s.rot('eyelid_upper.' + sd, (X, 39 * g('lid'))); s.rot('eyelid_lower.' + sd, (X, -39 * g('lidlow'))); s.rot('eyeball.' + sd, (Z, 26 * g('gx')), (X, -22 * g('gy')))
            for n in ('eyeball.' + sd, 'eyelid_upper.' + sd, 'eyelid_lower.' + sd): s.o[n].scale = (g('eye'),) * 3
    def act(s, A, t, T=None): v = A.at(t); s.pose(v, t if T is None else T); return v
    def show(s, names=None):
        for n, o in s.o.items(): o.hide_render = names is not None and not any(n.startswith(k) for k in names)
    def park(s): s.root.location = (0, -900, 0); s.show()
def TMAct(keys, base=None): b = dict(Monster.B0); b.update(base or {}); return Act(keys, b)

# ---------------------------------------------------------------- the blanket: a living quilt over the bed
class Blanket:
    """grid over the mattress. bumps = [(x, height, width)] for whoever is under it; the top edge sits at y=edge. Units as in the brief."""
    NX, NY = 64, 70
    def __init__(s, x0=-1.75, x1=5.75, zt=2.4):
        s.x0, s.x1, s.zt = x0, x1, zt; NX, NY = s.NX, s.NY; s.U, s.Vv = np.meshgrid(np.linspace(0, 1, NX), np.linspace(0, 1, NY)); m = s.mat(); F = [(j * NX + i, j * NX + i + 1, (j + 1) * NX + i + 1, (j + 1) * NX + i) for j in range(NY - 1) for i in range(NX - 1)]
        me = D.meshes.new('blanket'); me.from_pydata([(0, 0, 0)] * (NX * NY), [], F); uv = me.uv_layers.new(name='UVMap')
        for p in me.polygons:
            p.use_smooth = True
            for l in p.loop_indices: vi = me.loops[l].vertex_index; uv.data[l].uv = ((vi % NX) / (NX - 1), (vi // NX) / (NY - 1))
        s.me = me; s.o = D.objects.new('blanket', me); bpy.context.scene.collection.objects.link(s.o); me.materials.append(m); add_ink(s.o, 0.02)
        lining = cloth('#fff2dc', 'lining', folds=0.4); s.roll = Tube('blanket_roll', None, lining, lambda u: (0.17, 0.13), n=18, rings=60, e=2.4, end='round', cap=0.1, ink=0.018)
        for o_ in (s.o, s.roll.o):                                                      # smooth folds: no straight segments on the outline
            sb = o_.modifiers.new('sm', 'SUBSURF'); sb.levels = 1; sb.render_levels = 1; o_.modifiers.move(len(o_.modifiers) - 1, 0)
        s.set([])
    def mat(s):
        from PIL import Image as PI, ImageDraw as PD
        W, Hh, n, k = 1024, 1024, 7, 7; im = PI.new('RGB', (W, Hh), '#1f4e79'); d = PD.Draw(im); C = ['#f2a541', '#2e6fa7', '#e4572e', '#f7ead0', '#3aa59b', '#7b5ea7']; r = random.Random(11); cw, chh = W / n, Hh / k
        for a in range(n):
            for b in range(k):
                x, y = a * cw, b * chh; c = C[(a * 2 + b * 3 + r.randint(0, 1)) % len(C)]; d.rectangle((x, y, x + cw, y + chh), fill=c); t = (a + b) % 3; dk = tuple(int(int(c[i:i + 2], 16) * 0.80) for i in (1, 3, 5)); lt = '#fff6e4'
                if t == 0:
                    pts = [(x + cw / 2 + (0.34 if q % 2 == 0 else 0.15) * cw * math.sin(q * math.pi / 5), y + chh / 2 - (0.34 if q % 2 == 0 else 0.15) * chh * math.cos(q * math.pi / 5)) for q in range(10)]; d.polygon(pts, fill=lt)
                elif t == 1:
                    for q in range(1, 6): d.rectangle((x + cw * (q / 6 - 0.03), y, x + cw * (q / 6 + 0.03), y + chh), fill=dk)
                else:
                    for q in range(9): d.ellipse((x + cw * ((q % 3 + 0.5) / 3) - 9, y + chh * ((q // 3 + 0.5) / 3) - 9, x + cw * ((q % 3 + 0.5) / 3) + 9, y + chh * ((q // 3 + 0.5) / 3) + 9), fill=lt)
        for a in range(n + 1):                                                          # stitches
            for q in range(0, Hh, 26): d.line((a * cw - 8, q, a * cw - 8, q + 14), fill='#ffffff', width=3); d.line((a * cw + 8, q, a * cw + 8, q + 14), fill='#ffffff', width=3)
        for b in range(k + 1):
            for q in range(0, W, 26): d.line((q, b * chh - 8, q + 14, b * chh - 8), fill='#ffffff', width=3); d.line((q, b * chh + 8, q + 14, b * chh + 8), fill='#ffffff', width=3)
        im.save('/home/claude/p29/build/quilt.png'); m = D.materials.new('quilt'); m.use_nodes = True; nt = m.node_tree; b_ = nt.nodes['Principled BSDF']; t = nt.nodes.new('ShaderNodeTexImage'); t.image = D.images.load('/home/claude/p29/build/quilt.png')
        nt.links.new(t.outputs[0], b_.inputs['Base Color']); b_.inputs['Roughness'].default_value = 0.9; b_.inputs['Specular IOR Level'].default_value = 0.12
        if 'Sheen Weight' in b_.inputs: b_.inputs['Sheen Weight'].default_value = 0.4
        return m
    def set(s, bumps, edge=4.35, rise=1.0, T=0.0, shake=0.0, foot=-1.52, lift=0.0, knees=2.9, sag=0.10):
        """bumps [(x, top height above the mattress, half width)]; rise 0..1 pulls the edge up; shake trembles; lift floats the whole sheet (0..1) while it falls"""
        U, V = s.U, s.Vv; X = s.x0 + (s.x1 - s.x0) * U; vf = 0.13; Vt = np.clip((V - vf) / (1 - vf), 0, 1); Y = foot + (edge - foot) * Vt; Hh = np.zeros_like(X); base = 0.16
        for b in bumps:
            x, h, w = b[:3]; kx = np.exp(-((X - x) / w) ** 4); up = np.clip((Y + 0.9) / (knees + 0.9), 0, 1); up = up * up * (3 - 2 * up); dip = 1 - sag * np.exp(-((Y - (knees + edge) / 2) / 0.42) ** 2); Hh = np.maximum(Hh, max(0.0, h - base) * rise * kx * up * dip)
        q = np.abs(np.sin(U * math.pi * 7)) ** 0.45 * np.abs(np.sin(V * math.pi * 7)) ** 0.45; Z = s.zt + base + Hh + 0.085 * q                       # puffy quilt squares
        Z = Z + 0.045 * np.sin(X * 2.3 + 1.1 * np.sin(Y * 1.7)) * np.sin(Y * 1.9 + 0.8)                                                               # lazy wrinkles
        side = np.maximum(np.clip((s.x0 + 0.62 - X) / 0.62, 0, 1), np.clip((X - (s.x1 - 0.62)) / 0.62, 0, 1)); Z = Z - 1.45 * side ** 1.4 + 0.05 * side * np.sin(Y * 4.0)
        fk = np.clip((vf - V) / vf, 0, 1); Z = np.where(fk > 0, np.minimum(Z, s.zt + base + 0.085 * q) * (1 - fk) + fk * 0.95 - 0.0, Z); Y = Y - 0.10 * np.sin(np.minimum(fk, 1) * math.pi / 2) - 0.03 * fk * np.sin(X * 5)   # hangs down over the foot end
        if shake: Z = Z + shake * 0.045 * np.sin(T * 24 * 2.4 + X * 5.0) * np.clip(Hh, 0, 1) + shake * 0.03 * np.sin(T * 24 * 3.1 + Y * 6.0) * np.clip(Hh, 0, 1); X = X + shake * 0.02 * np.sin(T * 24 * 2.9 + Y * 3)
        if lift: Z = Z + lift * (2.4 + 0.9 * np.sin(U * 5 + T * 14) * np.sin(V * 4 + T * 9)); Y = Y - 0.6 * lift * V
        co = np.stack([X, Y, Z], 2); s.co = co; s.me.vertices.foreach_set('co', co.astype(np.float32).ravel()); s.me.update()
        e = co[-1]; P = e[:: 3]; s.roll.follow([tuple(p + np.array((0, 0.02, 0.05))) for p in (e[2], e[10], e[20], e[32], e[44], e[54], e[-3])], (0, 1, 0), (0, 1, 0)) if False else s._roll(e)
    def _roll(s, e):
        """the folded-over edge follows the top row of the sheet exactly"""
        n = s.roll.n; us = np.clip(s.roll.us, 0, 1); idx = us * (len(e) - 1); pos = np.stack([np.interp(idx, np.arange(len(e)), e[:, k]) for k in range(3)], 1) + np.array((0, 0.0, 0.03)); t = np.gradient(pos, axis=0); t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
        pos = pos + t * s.roll.ex[:, None]; Xa = np.tile(np.array((0, 1.0, 0)), (len(us), 1)); Ya = np.cross(t, Xa); co = pos[:, None] + Xa[:, None] * (s.roll.hx[:, None] * s.roll.ux[None])[..., None] + Ya[:, None] * (s.roll.hy[:, None] * s.roll.uy[None])[..., None]
        s.roll.me.vertices.foreach_set('co', co.astype(np.float32).ravel()); s.roll.me.update()
    def edge_z(s, x): i = int(round(clamp((x - s.x0) / (s.x1 - s.x0)) * (s.NX - 1))); return float(s.co[-1, i, 2])
