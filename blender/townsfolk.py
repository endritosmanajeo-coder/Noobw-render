# townsfolk.py - the people of our town (22 Dec 2026), built on toon.Kid like Noob, Dad and Mom.
#   import townsfolk as TF
#   P = TF.people()                      # all seven; TF.people('zig') or TF.people(['pim', 'granny']) builds only those
#   P['zig'].pose(dict(aL=2.6, lR=.5), T);  P['zig'].fc.draw(dict(o=1.2, w=1), T);  P['zig'].act(A, t)
#   c = TF.cat();  TF.cat_pose(c, 'sit' | 'run', T);  c['root'].location = (x, y, 0)
# Same pose channels as Noob. Skirts and apron follow the legs; paddle and briefcase follow the hand. Build after reset_scene().
import sys, math, random
for _p in ('/home/claude/bl', '/home/claude/p29'):
    if _p not in sys.path: sys.path.insert(0, _p)
import bpy, numpy as np
from mathutils import Vector, Matrix, Euler
import studio
from studio import mat, lin, obj, empty, cyl_mesh, sphere_mesh, torus_mesh, cone_mesh
from toon import Kid, loft, rbox, Tube, cloth, add_ink, clamp
from cast import cap_hair, horseshoe, grid_mesh
import looks as LK
D = bpy.data
HR = 0.62          # head radius in neck space; eyes z .50-.84, brows to .97, open mouth .15-.48: nothing may cover these

# ---------------------------------------------------------------- materials
def two_tone(name, c1, c2, split=None, bands=0, rough=0.86):
    """colours along the UV height (works on torso lofts and on limb tubes): split=u -> c1 above u, c2 below; bands=n -> n stripes"""
    m = cloth(c1, name, folds=0.25); nt = m.node_tree; N = nt.nodes; Lk = nt.links.new
    tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); Lk(tc.outputs['UV'], sp.inputs[0]); val = sp.outputs['Y']
    if bands:
        mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = bands; Lk(val, mu.inputs[0])
        fr = N.new('ShaderNodeMath'); fr.operation = 'FRACT'; Lk(mu.outputs[0], fr.inputs[0]); val = fr.outputs[0]; split = 0.5
    gt = N.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = split; Lk(val, gt.inputs[0])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs['A'].default_value = (*lin(c1), 1); mx.inputs['B'].default_value = (*lin(c2), 1); Lk(gt.outputs[0], mx.inputs['Factor'])
    hsv = next(n for n in N if n.type == 'HUE_SAT'); Lk(mx.outputs['Result'], hsv.inputs['Color']); return m

# ---------------------------------------------------------------- small builders
def tube(name, pts, r, m, parent, ink=0.01, smooth=True, taper=None, closed=False):
    """a round wire through points; taper = radius factor per point"""
    cu = D.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 4; cu.use_fill_caps = True
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        sp.points[i].co = (*p, 1)
        if taper: sp.points[i].radius = taper[i]
    sp.use_cyclic_u = closed; tmp = D.objects.new(name + '_c', cu); bpy.context.scene.collection.objects.link(tmp)
    me = D.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get())); D.objects.remove(tmp, do_unlink=True); D.curves.remove(cu)
    for p in me.polygons: p.use_smooth = smooth
    o = D.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.parent = parent; me.materials.clear(); me.materials.append(m)
    if ink: add_ink(o, ink)
    return o
def ball(name, r, loc, m, parent, scale=(1, 1, 1), rot=(0, 0, 0), ink=0.016):
    o = obj(name, sphere_mesh(r, 28).copy(), loc, rot, parent, m, scale=scale)
    if ink: add_ink(o, ink / max(0.2, min(scale)))
    return o
def on_head(a, z, r=HR + 0.02): return (r * math.sin(a), -r * math.cos(a), z)          # a = angle round the head, 0 = nose
def disc(name, r, m, parent, loc, rot=(math.pi / 2, 0, 0), th=0.03, ink=0.0):
    o = obj(name, cyl_mesh(r, th, 40, th * 0.3).copy(), loc, rot, parent, m)
    if ink: add_ink(o, ink)
    return o
def plate(name, pts, y, m, parent, ink=0.01, th=0.03):
    """flat shape on the chest: pts = (x, z) outline"""
    n = len(pts); V = [(x, y, z) for x, z in pts] + [(x, y - th, z) for x, z in pts]
    F = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    me = D.meshes.new(name); me.from_pydata(V, [], F); o = D.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.parent = parent; me.materials.append(m)
    import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    if ink: add_ink(o, ink)
    return o

# ---------------------------------------------------------------- things that move with the body
def on_pose(k, fn):
    """run fn(v) after every pose (act() and reach() go through pose too)"""
    old = k.pose
    def pose(v, T=0.0): old(v, T); fn(v)
    k.pose = pose; pose(dict(k.v or {}))
def follow_legs(k, o, reach=1.0):
    """skirt / apron: the cloth below the hips is pushed by the legs so they never cut through"""
    n = len(o.data.vertices); base = np.empty(n * 3, np.float32); o.data.vertices.foreach_get('co', base); base = base.reshape(-1, 3).copy()
    def f(v):
        co = base.copy(); x, y, z = base[:, 0], base[:, 1], base[:, 2]; h = np.clip(-z, 0, None); t = np.clip(x / 0.7 + 0.5, 0, 1); t = t * t * (3 - 2 * t)
        aL, aR = v.get('lL', 0.0), v.get('lR', 0.0); a = aL * (1 - t) + aR * t
        af = np.maximum(a, 0.85 * max(aL, aR, 0.0)); ab = np.minimum(a, 0.85 * min(aL, aR, 0.0)); front = np.clip(0.5 - y / 0.6, 0, 1)      # the forward leg lifts the whole front
        d = -(np.sin(af) * (0.25 + 0.75 * front) + np.sin(ab) * (0.25 + 0.75 * (1 - front))) * h * reach
        kn = max(v.get('kL', 0.0) - aL, v.get('kR', 0.0) - aR, 0.0); d = d + np.sin(min(kn, 1.5)) * np.clip(h - 0.95, 0, None) * (1 - front)
        co[:, 1] += d; co[:, 2] += (1 - np.cos(a)) * h * 0.5; o.data.vertices.foreach_set('co', co.ravel()); o.data.update()
    on_pose(k, f)
def skirt(k, name, m, top, bottom, hx0, hy0, hx1, hy1, reach=1.0):
    S = []
    for i in range(12):
        u = i / 11; S.append((bottom + (top - bottom) * u, hx1 + (hx0 - hx1) * u ** 0.8, hy1 + (hy0 - hy1) * u ** 0.8, 0))
    o = loft(name, S, m, k.body, n=48, e=6, ink=0.022, close=(False, True)); follow_legs(k, o, reach); return o

def narrow(k, tw, shx, hipx):
    """slimmer body: narrow torso, arms and legs moved in (reach() still works)"""
    k.torso.scale.x = tw; k.c.sh['L'].location.x, k.c.sh['R'].location.x = -shx, shx; k.c.hip['L'].location.x, k.c.hip['R'].location.x = -hipx, hipx
    def reach(side, target, v, pole=(0, 0.6, -1)):
        bpy.context.view_layer.update(); off = Vector(((-1 if side == 'L' else 1) * (shx - 1.49), 0, 0)); M = k.c.body.matrix_world
        W = Kid.reach(k, side, Vector(target) - M.to_3x3() @ off, v, pole); Ms, Me, wr = k.fix[side]; Tm = Matrix.Translation(off); k.fix[side] = (Tm @ Ms, Tm @ Me, wr + off); k.pose(k.v if v is None else v); return W + off
    k.reach = reach; k.pose(dict(k.v or {}))

def add_hair(k, style, color, z=0.0, color2=None, s=(1, 1, 1)):
    for key, me in list(LK._HMESH.items()):                               # drop meshes from an older scene (after reset_scene)
        try: me.name
        except ReferenceError: del LK._HMESH[key]
    o = LK.add_hair(k, style, color, color2=color2); o.location.z = z; o.scale = s; return o

# ---------------------------------------------------------------- the seven
def make_zig():
    hood = cloth('#35b558', 'zig_hood', folds=0.4); dk = cloth('#238a40', 'zig_hood_dk')
    k = Kid('zig', dict(skin='#f4c08e', shirt='#35b558', pants='#2f5fc4', shirt_m=hood, sleeve_m=hood, sleeve=0.86, shoes='#d8342c', brow='#8a3a12'), 0.8); B = k.body
    add_hair(k, '01_wave_quiff', '#c9541c', z=0.05, s=(1.0, 1.0, 1.1))
    loft('zig_hoodback', [(1.45, 0.55, 0.10, 0.52), (1.62, 0.82, 0.25, 0.62), (1.95, 0.92, 0.30, 0.64), (2.20, 0.80, 0.24, 0.66), (2.30, 0.55, 0.12, 0.64)], hood, B, e=3.0, ink=0.02)
    tube('zig_neckline', [(0.86 * math.sin(a), -0.53 * math.cos(a) if math.cos(a) > 0 else -0.62 * math.cos(a), 2.02 - 0.34 * max(0, math.cos(a)) ** 3) for a in np.linspace(0, 2 * math.pi, 48, endpoint=False)], 0.09, dk, B, closed=True)
    for sx in (-1, 1):
        tube('zig_string', [(sx * 0.17, -0.56, 1.66), (sx * 0.20, -0.57, 1.25), (sx * 0.22, -0.56, 0.98)], 0.028, mat('#f6f2e8', 0.6), B)
        ball('zig_tip', 0.055, (sx * 0.22, -0.56, 0.94), mat('#f6f2e8', 0.6), B, (1, 1, 1.5))
    plate('zig_pocket', [(-0.78, 0.14), (0.78, 0.14), (0.78, 0.40), (0.50, 0.74), (-0.50, 0.74), (-0.78, 0.40)], -0.505, dk, B, ink=0.016, th=0.045)
    fm = mat('#b9683c', 0.6)
    for sx in (-1, 1):
        for a, z in ((0.44, 0.47), (0.53, 0.50), (0.51, 0.43)): disc('zig_freckle', 0.022, fm, k.neck, on_head(sx * a, z, HR + 0.002), (math.pi / 2, 0, sx * a), th=0.008)
    return k

def make_pim():
    pink = cloth('#ff5c9d', 'pim_dress', folds=0.45); leg = cloth('#5b3fa8', 'pim_leggings'); wh = cloth('#fff4f8', 'pim_trim'); yl = mat('#ffd93d', 0.4)
    k = Kid('pim', dict(skin='#c98a5e', shirt='#ff5c9d', pants='#5b3fa8', shirt_m=pink, pants_m=leg, leg_w=0.34, arm_w=0.40, sleeve=0.34, sleeve_m=pink, shoes='#ffd93d', brow='#25130c', lashes=True), 0.8); B = k.body
    narrow(k, 0.92, 1.33, 0.42)
    add_hair(k, '02_orbital_buns', '#2b1710', color2='#ff5c9d')
    skirt(k, 'pim_skirt', pink, 0.55, -0.72, 0.935, 0.52, 1.22, 0.84)
    band = loft('pim_band', [(0.42, 0.94, 0.53, 0), (0.45, 0.975, 0.565, 0), (0.60, 0.975, 0.565, 0), (0.63, 0.94, 0.53, 0)], wh, B, n=44, e=9, ink=0.014)
    for sx in (-1, 1): plate('pim_collar', [(sx * 0.04, 2.0), (sx * 0.52, 2.0), (sx * 0.44, 1.76), (sx * 0.20, 1.68)], -0.505, wh, B, ink=0.012, th=0.04)
    for i in range(5): a = i * 2 * math.pi / 5; disc('pim_petal', 0.085, wh, B, (0.085 * math.sin(a) - 0.40, -0.53, 1.20 + 0.085 * math.cos(a)), th=0.04, ink=0.008)
    disc('pim_heart', 0.07, yl, B, (-0.40, -0.56, 1.20), th=0.04, ink=0.008)
    return k

def make_otto():
    st = two_tone('otto_stripes', '#e23b32', '#fbf6ec', bands=5); sl = two_tone('otto_sleeve', '#e23b32', '#fbf6ec', bands=2); skin = '#ffd0a6'
    legs = two_tone('otto_shorts', '#8a5a33', skin, split=0.52, rough=0.7)
    k = Kid('otto', dict(skin=skin, shirt='#e23b32', pants='#8a5a33', shirt_m=st, sleeve_m=sl, pants_m=legs, sleeve=0.40, belly=0.22, leg_w=0.485, shoes='#2f7ec2', brow='#5a3416', head=1.18), 0.8); B = k.body
    add_hair(k, '16_corkscrew_curls', '#8a4f22', z=0.06)
    r = random.Random(5); cm = next(iter(k.hair_obj.data.materials))
    for i, (a, z) in enumerate(((-0.75, 1.17), (-0.45, 1.23), (-0.15, 1.20), (0.15, 1.24), (0.45, 1.19), (0.75, 1.18), (-0.3, 1.38), (0.05, 1.42), (0.4, 1.37))):
        ball('otto_curl', 0.17 + 0.03 * r.random(), on_head(a, z + 0.06, 0.60 if z < 1.3 else 0.40), cm, k.neck, (1, 1, 0.9))
    loft('otto_waist', [(-0.06, 1.01, 0.515, 0), (-0.03, 1.035, 0.545, 0), (0.26, 1.035, 0.66, -0.07), (0.30, 1.01, 0.635, -0.07)], cloth('#8a5a33', 'otto_waist'), B, n=48, e=9, ink=0.016)
    return k

def make_baker():
    bl = cloth('#3d7fd9', 'baker_shirt'); wh = cloth('#fbfaf4', 'baker_white', folds=0.45); tr = cloth('#4a4c5c', 'baker_trousers'); HM = mat('#5a2f14', 0.45)
    k = Kid('baker', dict(skin='#eda47c', shirt='#3d7fd9', pants='#4a4c5c', shirt_m=bl, sleeve_m=bl, pants_m=tr, sleeve=0.55, belly=0.24, arm_w=0.50, shoes='#2b2522', brow='#5a2f14', head=1.14), 1.06); B = k.body
    k.fc.mdy = 44.0; horseshoe('baker_sides', k, HM, zt=1.00, zb=0.55, thick=0.09)
    fy = lambda z: -(0.5 + 0.24 * 1.8 * float(np.interp(z, (0.0, 0.35, 0.7, 1.05, 1.4, 1.7, 2.0), (0.0, 0.7, 1.0, 0.8, 0.3, 0.0, 0.0))))
    nx, nz = 17, 22; V = []
    for j in range(nz):
        z = -1.0 + 2.5 * j / (nz - 1); w = 0.84 if z < 0.75 else max(0.54, 0.84 - (z - 0.75) * 1.3)
        for i in range(nx):
            u = 2 * i / (nx - 1) - 1; x = u * w; V.append((x, fy(max(0.0, z)) - 0.055 + 0.05 * u * u - (0.05 if z < 0 else 0), z))
    ap = grid_mesh('baker_apron', V, nx, nz, wh, B); add_ink(ap, 0.012); md = ap.modifiers.new('th', 'SOLIDIFY'); md.thickness = 0.035; ap.modifiers.move(len(ap.modifiers) - 1, 0); follow_legs(k, ap, 1.15)
    for sx in (-1, 1): tube('baker_strap', [(sx * 0.46, fy(1.48) - 0.05, 1.46), (sx * 0.56, -0.54, 1.80), (sx * 0.60, -0.42, 2.01), (sx * 0.60, 0.0, 2.05)], 0.055, wh, B)
    tube('baker_tie', [(x, y, 0.72) for x, y in ((-0.83, fy(0.7) - 0.0), (-1.03, -0.5), (-1.035, 0.53), (1.035, 0.53), (1.03, -0.5), (0.83, fy(0.7)))], 0.05, wh, B, smooth=True)
    plate('baker_pocket', [(-0.40, 0.10), (0.40, 0.10), (0.40, 0.50), (-0.40, 0.50)], fy(0.35) - 0.10, wh, B, ink=0.014)
    loft('baker_band', [(1.05, 0.655, 0.655, 0), (1.08, 0.685, 0.685, 0), (1.44, 0.685, 0.685, 0), (1.47, 0.64, 0.64, 0)], wh, k.neck, n=56, e=2.0, ink=0.02)
    hat = loft('baker_hat', [(1.42, 0.62, 0.62, 0), (1.60, 0.66, 0.66, 0), (1.80, 0.80, 0.80, 0), (2.02, 0.89, 0.89, 0), (2.22, 0.86, 0.86, 0), (2.38, 0.70, 0.70, 0), (2.48, 0.44, 0.44, 0), (2.52, 0.08, 0.08, 0)], wh, k.neck, n=96, e=2.0, ink=0.022)
    for v in hat.data.vertices: a = math.atan2(v.co.x, v.co.y); f = 1 + 0.07 * (abs(math.sin(a * 4.5)) ** 0.5 - 0.5) * clamp((v.co.z - 1.5) / 0.3); v.co.x *= f; v.co.y *= f
    for sx in (-1, 1):                                                  # the huge curled moustache
        pts = [(0.02, 0.51), (0.14, 0.495), (0.28, 0.465), (0.43, 0.445), (0.58, 0.465), (0.71, 0.515), (0.80, 0.585), (0.81, 0.66), (0.755, 0.70), (0.70, 0.675), (0.71, 0.625)]
        P = [on_head(sx * a, z, HR + 0.075 + (0.05 if i > 6 else 0)) for i, (a, z) in enumerate((x / 1.0, z) for x, z in pts)]
        tube(f'baker_mu{sx}', P, 0.082, HM, k.neck, ink=0.014, taper=(0.9, 1.15, 1.2, 1.1, 0.95, 0.78, 0.62, 0.50, 0.40, 0.32, 0.24))
    return k

def make_granny():
    lil = cloth('#b58fe0', 'granny_cardi', folds=0.55, scale=5.0); dk = cloth('#9a72c9', 'granny_rib'); sk = cloth('#5c4a7d', 'granny_skirt', folds=0.45); wh = cloth('#fdf8ee', 'granny_blouse'); GH = mat('#c9cbd6', 0.42, 0.5)
    k = Kid('granny', dict(skin='#f3c3a1', shirt='#b58fe0', pants='#e7b596', shirt_m=lil, sleeve_m=lil, sleeve=0.88, pants_m=cloth('#d9b3a0', 'granny_tights'), leg_w=0.32, arm_w=0.40, shoes='#e8708f', sole='#fbe3c8', brow='#8d8f9c', lashes=True, lip='#a03a55', head=1.16), 0.85); B = k.body
    narrow(k, 0.90, 1.31, 0.42)
    c = cap_hair('granny_hair', k, GH, front=1.02, back=0.28, side=0.66); add_ink(c, 0.016)
    for sx in (-1, 1):
        ball('granny_wave', 0.30, (sx * 0.30, -0.42, 1.19), GH, k.neck, (1.25, 0.85, 0.62), (0, sx * 0.35, sx * 0.5))
        ball('granny_side', 0.24, (sx * 0.62, 0.06, 0.80), GH, k.neck, (0.55, 1.1, 1.15))
    ball('granny_bun', 0.38, (0, 0.14, 1.56), GH, k.neck, (1.05, 1.0, 0.88)); tube('granny_pin', [(-0.52, 0.10, 1.74), (0.52, 0.18, 1.42)], 0.028, mat('#d9a441', 0.3, metal=0.7), k.neck)
    gm = mat('#c0912f', 0.3, metal=0.6); R = HR + 0.055
    for sx in (-1, 1):
        a0, z0 = sx * 0.325, 0.665
        tube('granny_rim', [on_head(a0 + 0.29 * math.cos(t), z0 + 0.20 * math.sin(t), R) for t in np.linspace(0, 2 * math.pi, 40, endpoint=False)], 0.016, gm, k.neck, ink=0.006, closed=True)
        tube('granny_arm', [on_head(sx * a, z, r) for a, z, r in ((0.615, 0.67, R), (0.95, 0.69, R), (1.30, 0.70, R + 0.04), (1.62, 0.62, R + 0.05))], 0.016, gm, k.neck, ink=0.006)
    tube('granny_bridge', [on_head(-0.035, 0.69, R), on_head(0, 0.715, R + 0.015), on_head(0.035, 0.69, R)], 0.015, gm, k.neck, ink=0.006)
    plate('granny_front', [(-0.30, 2.0), (0.30, 2.0), (0.0, 1.20)], -0.503, wh, B, th=0.02)
    for sx in (-1, 1): tube('granny_edge', [(sx * 0.33, -0.53, 2.0), (sx * 0.04, -0.53, 1.18), (sx * 0.04, -0.53, 0.1)], 0.04, dk, B)
    for z in (1.02, 0.70, 0.38): disc('granny_btn', 0.065, wh, B, (0.14, -0.525, z), th=0.04, ink=0.008)
    ball('granny_brooch', 0.09, (-0.50, -0.52, 1.50), mat('#ffd35c', 0.25, metal=0.5), B, (1, 0.6, 1.2))
    skirt(k, 'granny_skirt', sk, 0.20, -1.56, 0.93, 0.53, 1.14, 0.78, reach=1.0)
    pm = cloth('#fff0f4', 'granny_pom', folds=0.6, scale=12)
    for s_ in 'LR': ball(f'granny_pom{s_}', 0.20, (0, -0.60, 0.12), pm, k.shoe[s_], (1, 1, 0.85))
    return k

def make_guard():
    sh = cloth('#f4f1e6', 'guard_shirt'); nv = cloth('#2b3552', 'guard_trousers'); org = cloth('#ff7a12', 'guard_vest', folds=0.25); ref = mat('#e8f26a', 0.3, emit=0.12); silv = mat('#e6ebf0', 0.2, metal=0.3)
    k = Kid('guard', dict(skin='#8d5a3b', shirt='#f4f1e6', pants='#2b3552', shirt_m=sh, sleeve_m=sh, pants_m=nv, sleeve=0.82, shoes='#1f2029', brow='#160d08'), 1.0); B = k.body
    loft('guard_vest', [(0.02, 1.0, 0.52, 0), (0.06, 1.015, 0.545, 0), (1.80, 1.015, 0.545, 0), (1.99, 0.93, 0.50, 0), (2.04, 0.70, 0.38, 0)], org, B, n=48, e=11, ink=0.022)
    for z in (0.34, 0.80):
        loft('guard_stripe', [(z, 1.02, 0.55, 0), (z + 0.01, 1.03, 0.562, 0), (z + 0.19, 1.03, 0.562, 0), (z + 0.20, 1.02, 0.55, 0)], ref, B, n=48, e=11, ink=0.0)
    for sx in (-1, 1): plate('guard_brace', [(sx * 0.46, 0.98), (sx * 0.66, 0.98), (sx * 0.66, 1.88), (sx * 0.46, 1.88)], -0.548, ref, B, ink=0.0, th=0.012)
    plate('guard_neck', [(-0.34, 2.02), (0.34, 2.02), (0.0, 1.45)], -0.55, sh, B)
    tube('guard_zip', [(0, -0.56, 0.06), (0, -0.56, 1.44)], 0.022, silv, B)
    H = mat('#1c120d', 0.6); c = cap_hair('guard_hair', k, H, r=0.645, top=1.25, front=1.03, back=0.40, side=0.68); add_ink(c, 0.012)
    cm = cloth('#f7f7f2', 'guard_capm', folds=0.2); om = cloth('#ff7a12', 'guard_capo'); N = k.neck
    loft('guard_capband', [(1.04, 0.67, 0.67, 0), (1.07, 0.70, 0.70, 0), (1.22, 0.70, 0.70, 0), (1.24, 0.68, 0.68, 0)], om, N, n=56, e=2.0, ink=0.018)
    loft('guard_cap', [(1.22, 0.70, 0.70, 0), (1.30, 0.80, 0.80, 0), (1.44, 0.79, 0.79, 0), (1.56, 0.66, 0.66, 0), (1.63, 0.40, 0.40, 0), (1.66, 0.05, 0.05, 0)], cm, N, n=56, e=2.0, ink=0.02)
    br = [(0.66 * math.sin(a), -0.66 * math.cos(a)) for a in np.linspace(-1.05, 1.05, 17)] ; out = [(x * (1 + 0.40 * math.cos(math.asin(clamp(x / 0.66, -1, 1)) * 1.45)), y * (1 + 0.40 * math.cos(math.asin(clamp(x / 0.66, -1, 1)) * 1.45))) for x, y in br]
    V = [(x, y, 1.085) for x, y in br] + [(x, y, 1.075) for x, y in out]; b = grid_mesh('guard_brim', V, 17, 2, mat('#22283a', 0.4), N, smooth=False); md = b.modifiers.new('th', 'SOLIDIFY'); md.thickness = 0.045; md.offset = 0; add_ink(b, 0.016)
    disc('guard_badge', 0.09, mat('#ffd35c', 0.25, metal=0.5), N, (0, -0.71, 1.15), th=0.04, ink=0.01)
    P = empty('guard_paddle', (0, 0, 0), B); red = mat('#e0261f', 0.35); wm = mat('#ffffff', 0.45)
    h = obj('guard_stick', cyl_mesh(0.075, 1.45, 20, 0.02).copy(), (0, -0.72, 0), (math.pi / 2, 0, 0), P, silv); add_ink(h, 0.014)
    disc('guard_sign', 0.62, red, P, (0, -1.98, 0), (0, 0, 0), th=0.11, ink=0.02)
    for z in (-0.062, 0.062): tube('guard_ring', [(0.41 * math.cos(a), -1.98 + 0.41 * math.sin(a), z) for a in np.linspace(0, 2 * math.pi, 48, endpoint=False)], 0.06, wm, P, ink=0.0, closed=True)
    def hold(v):
        Me, wr = k.wr['R']; P.matrix_parent_inverse.identity(); P.matrix_basis = Matrix.Translation(wr) @ Me.to_3x3().to_4x4() @ Matrix.Translation((0, 0, 0.30))
    k.paddle = P; on_pose(k, hold); return k

def make_clerk():
    br = cloth('#8b5a36', 'clerk_suit', folds=0.3); dk = cloth('#6c4227', 'clerk_lapel'); wh = cloth('#fbf8f0', 'clerk_shirt'); tie = mat('#1f8a8a', 0.4)
    k = Kid('clerk', dict(skin='#f1c9a5', shirt='#8b5a36', pants='#7a4d2e', shirt_m=br, sleeve_m=br, pants_m=cloth('#75492c', 'clerk_trousers'), sleeve=0.86, arm_w=0.33, leg_w=0.34, shoes='#2a1a12', sole='#3b271a', brow='#241610', head=1.05), 1.04); B = k.body
    narrow(k, 0.70, 1.06, 0.36)
    plate('clerk_bib', [(-0.36, 2.01), (0.36, 2.01), (0.0, 0.98)], -0.503, wh, B, th=0.02)
    plate('clerk_tie', [(-0.07, 1.86), (0.07, 1.86), (0.13, 1.18), (0.0, 1.02), (-0.13, 1.18)], -0.53, tie, B)
    plate('clerk_knot', [(-0.10, 1.99), (0.10, 1.99), (0.065, 1.84), (-0.065, 1.84)], -0.545, tie, B)
    for sx in (-1, 1): plate('clerk_lapel', [(sx * 0.36, 2.01), (sx * 0.56, 1.99), (sx * 0.44, 1.62), (sx * 0.50, 1.54), (sx * 0.0, 0.92), (sx * 0.0, 1.00)], -0.525, dk, B, th=0.035)
    for z in (0.66, 0.36): disc('clerk_btn', 0.06, mat('#2e1c12', 0.4), B, (0.0, -0.52, z), th=0.04)
    H = mat('#241610', 0.5); c = cap_hair('clerk_hair', k, H, r=0.64, top=1.24, front=1.03, back=0.34, side=0.58); add_ink(c, 0.012)
    bm = mat('#24242e', 0.35, 0.5); N = k.neck
    loft('clerk_brim', [(1.04, 0.80, 0.80, 0), (1.06, 0.92, 0.92, 0), (1.14, 0.95, 0.95, 0), (1.15, 0.86, 0.86, 0), (1.11, 0.66, 0.66, 0)], bm, N, n=56, e=2.0, ink=0.018)
    loft('clerk_crown', [(1.08, 0.68, 0.68, 0), (1.34, 0.68, 0.68, 0), (1.56, 0.63, 0.63, 0), (1.74, 0.50, 0.50, 0), (1.85, 0.30, 0.30, 0), (1.88, 0.03, 0.03, 0)], bm, N, n=56, e=2.0, ink=0.022)
    loft('clerk_hatband', [(1.13, 0.69, 0.69, 0), (1.14, 0.70, 0.70, 0), (1.29, 0.70, 0.70, 0), (1.30, 0.69, 0.69, 0)], mat('#1f8a8a', 0.4), N, n=56, e=2.0, ink=0.0)
    P = empty('clerk_case', (0, 0, 0), B); le = mat('#4a2a18', 0.4); go = mat('#d9a441', 0.3, metal=0.7)
    rbox('clerk_box', 0.22, 0.66, -1.08, -0.18, 0.09, le, P, e=8, ink=0.022)
    tube('clerk_handle', [(0, -0.22, -0.20), (0, -0.19, 0.02), (0, 0.19, 0.02), (0, 0.22, -0.20)], 0.055, le, P)
    for y in (-0.38, 0.38):
        rbox('clerk_clasp', 0.235, 0.06, -0.42, -0.28, 0.02, go, P, loc=(0, y, 0), ink=0.008)
    def hold(v):
        Me, wr = k.wr['L']; up = clamp((wr.z + 0.3) / 1.2); P.location = wr + Vector((-0.50 * up, 0, 0.12))
    k.case = P; on_pose(k, hold); return k

BUILD = dict(zig=make_zig, pim=make_pim, otto=make_otto, baker=make_baker, granny=make_granny, guard=make_guard, clerk=make_clerk)
def people(which=None):
    """name -> Kid; only the ones asked for are built (which: None = all, a name, or a list)"""
    if which is None: which = list(BUILD)
    elif isinstance(which, str): which = [which]
    out = {}
    for n in which:
        k = out[n] = BUILD[n](); k.fc.last = None; k.fc.draw(dict(mc=0.6))
    return out

# ---------------------------------------------------------------- the cat
def cat():
    fur = mat('#2a2a38', 0.55, 0.45); pink = mat('#e87a92', 0.6); yel = mat('#ffd51f', 0.35, emit=0.25); blk = mat('#08080c', 0.25); wht = mat('#ffffff', 0.3, emit=0.3); org = mat('#ff7a12', 0.4)
    c = {'root': empty('cat')}; R = c['root']; B = c['body'] = empty('cat_body', (0, 0, 0.62), R)
    rbox('cat_trunk', 0.33, 0.60, -0.27, 0.30, 0.22, fur, B, loc=(0, 0.06, 0), e=4.0, ink=0.022)
    H = c['head'] = empty('cat_head', (0, -0.50, 0.42), B)
    rbox('cat_skull', 0.53, 0.40, -0.34, 0.45, 0.24, fur, H, e=3.6, ink=0.022)
    for sx in (-1, 1):
        for nm, r, h, m, y in (('ear', 0.20, 0.40, fur, 0.0), ('inear', 0.11, 0.24, pink, -0.115)):
            e = obj('cat_' + nm, cone_mesh(r, 0.015, h, 24).copy(), (sx * 0.33, y, 0.56 if nm == 'ear' else 0.52), (0, sx * 0.30, 0), H, m)
            if nm == 'ear': add_ink(e, 0.018)
        eye = c['eye' + ('L' if sx < 0 else 'R')] = empty('cat_eye', (sx * 0.21, -0.40, 0.09), H)
        ball('cat_iris', 0.155, (0, 0, 0), yel, eye, (1, 0.28, 1.08), ink=0.012)
        ball('cat_pupil', 0.085, (-sx * 0.012, -0.036, 0), blk, eye, (0.72, 0.3, 1.25), ink=0.0)
        ball('cat_glint', 0.032, (0.035, -0.066, 0.055), wht, eye, (1, 0.4, 1), ink=0.0)
        for dz, tz in ((-0.09, -0.05), (-0.15, -0.19)): tube('cat_whisker', [(sx * 0.22, -0.43, dz), (sx * 0.72, -0.40, tz)], 0.010, mat('#d8d8e4', 0.5), H, ink=0.0)
        tube('cat_mouth', [(0, -0.425, -0.14), (sx * 0.05, -0.425, -0.19), (sx * 0.12, -0.42, -0.16)], 0.014, pink, H, ink=0.0)
    ball('cat_nose', 0.055, (0, -0.415, -0.08), pink, H, (1.2, 0.7, 0.8), ink=0.008)
    col = c['collar'] = loft('cat_collar', [(-0.055, 0.34, 0.31, 0), (-0.04, 0.38, 0.35, 0), (0.05, 0.38, 0.35, 0), (0.065, 0.34, 0.31, 0)], org, B, loc=(0, -0.44, 0.15), e=3.0, ink=0.016, rot=(0.25, 0, 0))
    ball('cat_bell', 0.09, (0, -0.38, -0.02), mat('#ffd35c', 0.25, metal=0.6), col, ink=0.012)
    for nm, x, y in (('legFL', -0.19, -0.36), ('legFR', 0.19, -0.36), ('legBL', -0.22, 0.46), ('legBR', 0.22, 0.46)):
        L = c[nm] = empty('cat_' + nm, (x, y, 0.52), R)
        rbox('cat_' + nm + '_m', 0.135, 0.145, -0.52, 0.06, 0.10, fur, L, ink=0.02)
        for dx in (-0.045, 0.045): tube('cat_toe', [(dx, -0.150, -0.50), (dx, -0.150, -0.43)], 0.008, mat('#6a6a80', 0.5), L, ink=0.0)
    Tl = c['tail'] = empty('cat_tail', (0, 0.62, 0.12), B)
    tube('cat_tail_m', [(0, 0, 0), (0, 0.20, 0.06), (0, 0.34, 0.22), (0, 0.40, 0.45), (0, 0.38, 0.68), (0, 0.30, 0.84), (0, 0.20, 0.90)], 0.11, fur, Tl, ink=0.02, taper=(1.1, 1.05, 1.0, 0.95, 0.9, 0.85, 0.75))
    cat_pose(c, 'sit', 0.0); return c

def cat_pose(c, mode='sit', T=0.0):
    """'sit' (tail sways, head tilts, blinks), 'run' (gallop on the spot; move c['root']), 'stand'"""
    B, H, Tl = c['body'], c['head'], c['tail']
    hips = dict(legFL=(-0.19, -0.36), legFR=(0.19, -0.36), legBL=(-0.22, 0.46), legBR=(0.22, 0.46))
    for n, (x, y) in hips.items(): c[n].location = (x, y, 0.52); c[n].rotation_euler = (0, 0, 0); c[n].scale = (1, 1, 1)
    B.location = (0, 0, 0.66); B.rotation_euler = (0, 0, 0); H.rotation_euler = (0, 0, 0); Tl.rotation_euler = (0, 0, 0); Tl.location = (0, 0.62, 0.12)
    if mode == 'sit':
        B.location = (0, 0.06, 0.62); B.rotation_euler = (-0.72, 0, 0); H.rotation_euler = (0.72, 0.07 * math.sin(T * 1.3), 0.12 * math.sin(T * 0.7))
        for n in ('legFL', 'legFR'): c[n].location = (hips[n][0], -0.40, 0.66); c[n].scale = (1, 1, 1.27)
        for n in ('legBL', 'legBR'): x = hips[n][0] * 1.55; c[n].location = (x, 0.34, 0.15); c[n].rotation_euler = (-1.5708, 0, 0); c[n].scale = (1.05, 1, 0.95)
        Tl.location = (0, 0.58, 0.0); Tl.rotation_euler = (0.55, 0.45 + 0.22 * math.sin(T * 2.2), 0)
    elif mode == 'run':
        p = T * 2 * math.pi * 2.6; B.location.z = 0.70 + 0.11 * abs(math.sin(p)); B.rotation_euler = (0.13 * math.sin(p + 0.8), 0, 0); H.rotation_euler = (-0.10 * math.sin(p + 0.8), 0, 0)
        for n, ph in (('legFL', 0.0), ('legFR', 0.5), ('legBL', math.pi), ('legBR', math.pi + 0.5)):
            a = 0.85 * math.sin(p + ph); c[n].rotation_euler = (-a, 0, 0); c[n].location.z = 0.52 + 0.11 * abs(math.sin(p)) + 0.10 * max(0, math.cos(p + ph))
        Tl.rotation_euler = (-0.55 + 0.22 * math.sin(p), 0.1 * math.sin(p * 0.5), 0)
    else: Tl.rotation_euler = (0, 0.2 * math.sin(T * 2.0), 0)
    blink = 0.12 if (T % 3.1) > 2.98 else 1.0
    for e in ('eyeL', 'eyeR'): c[e].scale = (1, 1, blink)
