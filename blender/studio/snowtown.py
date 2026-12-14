# snowtown.py — Christmas town square for "THE WRAPPER" (Noob W): giant tree with lights + ornaments, presents with
# wrapping paper, chalets whose windows can go dark one by one, frozen lake, pines, lamps, camera-following 3D snowfall,
# and The Wrapper — a ribbon-and-paper monster with moving ribbon tendrils. 2026-12-14
import bpy, math, random, numpy as np
from mathutils import Vector, Matrix
from studio import *
from funland import bulb, bulb_mat, set_bulbs, BULB_MATS

TC = Vector((0, 30, 0))                                     # tree / square centre
def _n(nt, kind, **kw):
    n = nt.nodes.new(kind)
    for k, v in kw.items(): setattr(n, k, v)
    return n
def snow_mat(name='snow', col=(0.86, 0.9, 0.98), bump=0.25, scale=0.18):
    m = D.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = 0.62; b.inputs['Specular IOR Level'].default_value = 0.45
    tc = _n(nt, 'ShaderNodeTexCoord'); nz = _n(nt, 'ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = 3
    bp = _n(nt, 'ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; nt.links.new(tc.outputs['Object'], nz.inputs['Vector']); nt.links.new(nz.outputs['Fac'], bp.inputs['Height'])
    sp = _n(nt, 'ShaderNodeTexNoise'); sp.inputs['Scale'].default_value = 90; cr = _n(nt, 'ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = 0.72; cr.color_ramp.elements[1].position = 0.78
    nt.links.new(tc.outputs['Object'], sp.inputs['Vector']); nt.links.new(sp.outputs['Fac'], cr.inputs['Fac'])
    mp = _n(nt, 'ShaderNodeMapRange'); mp.inputs['To Min'].default_value = 0.62; mp.inputs['To Max'].default_value = 0.12; nt.links.new(cr.outputs['Color'], mp.inputs['Value'])
    nt.links.new(mp.outputs['Result'], b.inputs['Roughness']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal']); return m
def ice_mat():
    m = D.materials.new('ice'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = 0.06; b.inputs['Specular IOR Level'].default_value = 0.7
    tc = _n(nt, 'ShaderNodeTexCoord'); vo = _n(nt, 'ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = 0.18
    cr = _n(nt, 'ShaderNodeValToRGB'); E = cr.color_ramp.elements; E[0].position = 0.0; E[0].color = (0.85, 0.93, 1.0, 1); E[1].position = 0.03; E[1].color = (0.28, 0.5, 0.68, 1)
    nt.links.new(tc.outputs['Object'], vo.inputs['Vector']); nt.links.new(vo.outputs['Distance'], cr.inputs['Fac']); nt.links.new(cr.outputs['Color'], b.inputs['Base Color']); return m
_PM = {}
def paper_mat(base, dot, kind='dots', scale=3.0, name=None):
    key = (base, dot, kind, scale)
    if key in _PM: return _PM[key]
    m = D.materials.new(name or f'paper_{kind}_{len(_PM)}'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = 0.42; b.inputs['Specular IOR Level'].default_value = 0.55
    tc = _n(nt, 'ShaderNodeTexCoord'); cr = _n(nt, 'ShaderNodeValToRGB'); cr.color_ramp.interpolation = 'CONSTANT'; E = cr.color_ramp.elements
    if kind == 'dots':
        tx = _n(nt, 'ShaderNodeTexVoronoi'); tx.inputs['Scale'].default_value = scale; out = tx.outputs['Distance']; E[0].position = 0.0; E[0].color = (*lin(dot), 1); E[1].position = 0.22; E[1].color = (*lin(base), 1)
    else:
        tx = _n(nt, 'ShaderNodeTexWave'); tx.wave_type = 'BANDS'; tx.bands_direction = 'DIAGONAL'; tx.wave_profile = 'SAW'; tx.inputs['Scale'].default_value = scale * 0.6; out = tx.outputs['Fac']
        E[0].position = 0.0; E[0].color = (*lin(base), 1); E[1].position = 0.62; E[1].color = (*lin(dot), 1)
    nt.links.new(tc.outputs['Object'], tx.inputs['Vector']); nt.links.new(out, cr.inputs['Fac']); nt.links.new(cr.outputs['Color'], b.inputs['Base Color'])
    nz = _n(nt, 'ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.2; nz.inputs['Detail'].default_value = 6; bp = _n(nt, 'ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.22
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector']); nt.links.new(nz.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    _PM[key] = m; return m
PAPERS = [('#c0392b', '#f4d03f', 'dots'), ('#1e8449', '#f4f1e8', 'stripes'), ('#2e4053', '#d4ac0d', 'dots'), ('#f4f1e8', '#c0392b', 'stripes'),
          ('#7d3c98', '#f5b7b1', 'dots'), ('#d4ac0d', '#922b21', 'stripes'), ('#17a589', '#fdfefe', 'dots'), ('#e74c3c', '#fdfefe', 'stripes')]
RIB = ['#f4d03f', '#fdfefe', '#c0392b', '#d4ac0d', '#f5b7b1', '#1e8449']
def bow(parent, loc, col, k=1.0):
    m = mat(col, 0.3, 0.6)
    for sd in (-1, 1): obj('bowl', torus_mesh(0.32 * k, 0.09 * k), (loc[0] + sd * 0.3 * k, loc[1], loc[2] + 0.18 * k), (0, sd * 0.9, 0), parent, m, scale=(1, 0.55, 1))
    obj('bowk', sphere_mesh(0.14 * k, 10), (loc[0], loc[1], loc[2] + 0.1 * k), (0, 0, 0), parent, m)
def present(name, size, loc, yaw=0.0, paper=0, rib=0, lid=False, parent=None):
    """box sitting on the ground; returns dict(root, box, lid)"""
    sx, sy, sz = size if isinstance(size, (tuple, list)) else (size, size, size)
    r = empty(name, loc, parent, (0, 0, yaw)); P = paper_mat(*PAPERS[paper % len(PAPERS)]); R = mat(RIB[rib % len(RIB)], 0.3, 0.6)
    hb = sz * (0.82 if lid else 1.0); box = part(name + '_box', (sx, sy, hb), (0, 0, hb / 2), P, r, bev=0.04)
    part(name + '_r1', (sx * 0.16, sy + 0.04, hb + 0.02), (0, 0, hb / 2), R, r, bev=0.01); part(name + '_r2', (sx + 0.04, sy * 0.16, hb + 0.02), (0, 0, hb / 2), R, r, bev=0.01)
    d = dict(root=r, box=box, size=(sx, sy, sz), lid=None)
    if lid:
        lp = empty(name + '_hinge', (0, sy / 2, hb), r); lz = sz - hb + 0.06; d['lid'] = lp
        part(name + '_lid', (sx * 1.06, sy * 1.06, lz), (0, -sy / 2, lz / 2), P, lp, bev=0.04); part(name + '_lr1', (sx * 0.17, sy * 1.08, lz + 0.03), (0, -sy / 2, lz / 2), R, lp, bev=0.01)
        part(name + '_lr2', (sx * 1.08, sy * 0.17, lz + 0.03), (0, -sy / 2, lz / 2), R, lp, bev=0.01); bow(lp, (0, -sy / 2, lz), RIB[rib % len(RIB)], max(sx, sy) * 0.55)
    else: bow(r, (0, 0, hb), RIB[rib % len(RIB)], max(sx, sy) * 0.55)
    return d
def tag(parent, lines, loc, size=0.5, rot=(0, 0, 0)):
    t = empty('tag', loc, parent, rot); w = size * 2.4; h = size * (0.9 + 0.75 * len(lines))
    part('tagcard', (w, 0.04, h), (0, 0, 0), mat('#f7f2e4', 0.6), t, bev=0.02); obj('taghole', torus_mesh(size * 0.12, size * 0.03), (-w * 0.38, -0.03, h * 0.32), (math.pi / 2, 0, 0), t, mat('#c0392b', 0.4))
    for i, ln in enumerate(lines): text('tagtxt', ln, (0.05 * size, -0.035, h * 0.18 - i * size * 0.78), size * 0.62, mat('#1b1b1b', 0.6), t, extrude=0.005)
    return t
def pine(loc, h=12, rng=None, parent=None):
    r = empty('pine', loc, parent); G = mat('#1b4d2e', 0.75); S = snow_mat() if 'snow' not in D.materials else D.materials['snow']
    obj('ptrunk', cyl_mesh(0.45 * h / 12, h * 0.2, 8), (0, 0, h * 0.1), (0, 0, 0), r, mat('#4a3020', 0.8))
    for k, (rr, z) in enumerate(((0.36, 0.15), (0.29, 0.38), (0.21, 0.58), (0.13, 0.76))):
        obj('ptier', cone_mesh(rr * h, 0.02, h * 0.34, 10), (0, 0, z * h + h * 0.17), (0, 0, k * 0.3), r, G)
        obj('psnow', cone_mesh(rr * h * 0.72, 0.02, h * 0.14, 10), (0, 0, z * h + h * 0.27), (0, 0, k * 0.3), r, S)
    return r
def star_mesh(R=1.6, r=0.7, d=0.45):
    import bmesh
    bm = bmesh.new(); top = []; bot = []
    for i in range(10):
        a = math.pi / 2 + i * math.pi / 5; rr = R if i % 2 == 0 else r; x, z = math.cos(a) * rr, math.sin(a) * rr
        top.append(bm.verts.new((x, -d / 2, z))); bot.append(bm.verts.new((x, d / 2, z)))
    cf = bm.verts.new((0, -d * 1.1, 0)); cb = bm.verts.new((0, d * 1.1, 0))
    for i in range(10):
        j = (i + 1) % 10; bm.faces.new((cf, top[i], top[j])); bm.faces.new((cb, bot[j], bot[i])); bm.faces.new((top[i], bot[i], bot[j], top[j]))
    me = D.meshes.new('star'); bm.to_mesh(me); bm.free(); return me
class House:
    def __init__(s, i, ang, rad, rng, wall, name=None):
        a = math.radians(ang); x, y = TC.x + math.cos(a) * rad, TC.y + math.sin(a) * rad; yaw = a - math.pi / 2   # front (-y local) faces the tree
        s.root = empty(f'house{i}', (x, y, 0), None, (0, 0, yaw)); W_, D_, H_ = rng.uniform(9, 12), 8, rng.uniform(6.5, 8.5)
        S = D.materials.get('snow') or snow_mat(); WL = mat(wall, 0.8); TR = mat('#f4f1e8', 0.6)
        part('hbody', (W_, D_, H_), (0, 0, H_ / 2), WL, s.root, bev=0.08)
        for sd in (-1, 1): part('hroof', (W_ + 1.2, D_ / 2 / math.cos(0.6) + 0.9, 0.6), (0, sd * D_ / 4, H_ + D_ / 4 * math.tan(0.6) + 0.1), S, s.root, rot=(sd * 0.6, 0, 0), bev=0.15)
        part('hchim', (1.2, 1.2, 3.0), (W_ * 0.28, D_ * 0.2, H_ + 2.4), mat('#7b3f2a', 0.85), s.root, bev=0.06); part('hchims', (1.4, 1.4, 0.35), (W_ * 0.28, D_ * 0.2, H_ + 3.95), S, s.root, bev=0.12)
        s.wm = D.materials.new(f'win{i}'); s.wm.use_nodes = True; b = s.wm.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (1.0, 0.72, 0.35, 1)
        b.inputs['Emission Color'].default_value = (1.0, 0.62, 0.25, 1); b.inputs['Emission Strength'].default_value = 3.0; s.wb = b
        for wx in (-W_ * 0.3, W_ * 0.3):
            for wz in ((H_ * 0.35, H_ * 0.72) if H_ > 7.4 else (H_ * 0.45,)):
                part('hwin', (1.6, 0.12, 1.5), (wx, -D_ / 2 - 0.02, wz), s.wm, s.root, bev=0.02); part('hwinf', (1.9, 0.08, 0.16), (wx, -D_ / 2 - 0.08, wz - 0.82), S, s.root, bev=0.05)
                part('hwinx', (0.1, 0.14, 1.5), (wx, -D_ / 2 - 0.05, wz), TR, s.root, bev=0.01); part('hwiny', (1.6, 0.14, 0.1), (wx, -D_ / 2 - 0.05, wz), TR, s.root, bev=0.01)
        part('hdoor', (1.8, 0.14, 3.0), (0, -D_ / 2 - 0.03, 1.5), mat('#5d2e1a', 0.6), s.root, bev=0.05)
        obj('wreath', torus_mesh(0.55, 0.18), (0, -D_ / 2 - 0.15, 2.4), (math.pi / 2, 0, 0), s.root, mat('#1e5a32', 0.7)); bow(s.root, (0, -D_ / 2 - 0.3, 1.95), '#c0392b', 0.5)
        s.lights = bulb_mat(['#ffd27a', '#ff6b6b', '#7fd6ff', '#9dff8a'][i % 4], 4.0 + i * 0.001)
        for k in range(14): obj('hbulb', sphere_mesh(0.16, 8), (-W_ / 2 + 0.4 + k * (W_ - 0.8) / 13, -D_ / 2 - 0.5, H_ + 0.05), (0, 0, 0), s.root, s.lights)
        if name: part('msign', (2.6, 0.1, 0.8), (-W_ * 0.3 - 1.2, -D_ / 2 - 1.8, 1.4), mat('#f4f1e8', 0.6), s.root, bev=0.03); text('mtxt', name, (-W_ * 0.3 - 1.2, -D_ / 2 - 1.86, 1.2), 0.55, mat('#1b1b1b', 0.6), s.root, extrude=0.01); part('mpost', (0.15, 0.15, 1.2), (-W_ * 0.3 - 1.2, -D_ / 2 - 1.75, 0.6), mat('#3a2a1a', 0.8), s.root)
        obj('hbank', sphere_mesh(1.0, 16), (0, -D_ / 2 - 1.2, 0), (0, 0, 0), s.root, S, scale=(W_ * 0.42, 1.6, 0.55))
        s.light = light('POINT', (x - math.cos(a) * 6, y - math.sin(a) * 6, 4.5), 0, (1.0, 0.62, 0.3), 3, name=f'hl{i}'); s.dark = 0.0
    def set_dark(s, k, night=1.0):
        """k: 0 lit .. 1 dark"""
        s.wb.inputs['Emission Strength'].default_value = 3.0 * (1 - k); s.wb.inputs['Base Color'].default_value = (*[a * (1 - k) + b * k for a, b in zip((1.0, 0.72, 0.35), (0.05, 0.06, 0.09))], 1)
        s.lights.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 4.0 * (1 - k); s.light.data.energy = 1500 * (1 - k) * night; s.dark = k
class Snow:
    """camera-following snowfall: n billboard flakes wrapped inside a box in front of the camera"""
    def __init__(s, n=2600, size=0.034, box=(30, 34, 22)):
        rng = np.random.default_rng(11); s.n = n; s.box = np.array(box, float); s.p0 = rng.uniform(0, 1, (n, 3)) * s.box
        s.sz = size * rng.uniform(0.55, 1.5, n); s.ph = rng.uniform(0, 6.28, n); s.sp = rng.uniform(0.8, 1.5, n)
        s.ang = np.linspace(0, 2 * np.pi, 7)[:6]; faces = []
        for i in range(n): b = 7 * i; faces += [(b, b + 1 + k, b + 1 + (k + 1) % 6) for k in range(6)]
        me = D.meshes.new('snowfl'); me.from_pydata(np.zeros((n * 7, 3)).tolist(), [], faces); s.me = me
        s.ob = D.objects.new('snowfall', me); bpy.context.scene.collection.objects.link(s.ob)
        m = D.materials.new('flake'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (1, 1, 1, 1)
        b.inputs['Emission Color'].default_value = (0.9, 0.95, 1.0, 1); b.inputs['Emission Strength'].default_value = 0.8; b.inputs['Roughness'].default_value = 0.9; me.materials.append(m); s.m = b
    def update(s, cam, T, wind=(0.9, 0.2), fall=1.5, dens=1.0, glow=0.8):
        if dens <= 0: s.ob.hide_render = True; return
        s.ob.hide_render = False; bpy.context.view_layer.update(); M = cam.matrix_world; c = np.array(M.translation); R = np.array(M.to_3x3())
        fwd = -R[:, 2]; ctr = c + fwd * s.box[1] * 0.45; lo = ctr - s.box / 2
        drift = np.stack([wind[0] * T + 0.4 * np.sin(T * 0.9 + s.ph), wind[1] * T + 0.35 * np.cos(T * 0.7 + s.ph * 1.3), -fall * T * s.sp], 1)
        P = lo + np.mod(s.p0 + drift - lo, s.box); k = int(s.n * min(1.0, dens)); P[k:] = ctr + np.array([0, 0, -500])
        rt = R[:, 0][None, :] * s.sz[:, None]; up = R[:, 1][None, :] * s.sz[:, None]
        ring = [P + rt * math.cos(a) + up * math.sin(a) for a in s.ang]; V = np.stack([P] + ring, 1).reshape(-1, 3)
        s.me.vertices.foreach_set('co', V.astype(np.float32).ravel()); s.me.update(); s.m.inputs['Emission Strength'].default_value = glow
class Ribbon:
    """a flat ribbon tendril (poly curve, extruded) whose points are set in world space each frame"""
    def __init__(s, name, n=18, width=0.2, col='#d11a2a'):
        cu = D.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.extrude = width; cu.twist_mode = 'MINIMUM'; sp = cu.splines.new('POLY'); sp.points.add(n - 1)
        s.ob = D.objects.new(name, cu); bpy.context.scene.collection.objects.link(s.ob); cu.materials.append(mat(col, 0.32, 0.6)); s.sp = sp; s.n = n
    def set(s, pts):
        for i, p in enumerate(pts): s.sp.points[i].co = (p[0], p[1], p[2], 1)
    def hide(s, h=True): s.ob.hide_render = h
def ribbon_path(A, d, L, n, T, amp=0.6, w=2.2, ph=0.0, target=None, reach=0.0, grow=1.0):
    """points from anchor A along direction d (length L*grow), waving; optionally bending toward target"""
    A = np.array(A, float); d = np.array(d, float); d /= np.linalg.norm(d) + 1e-9; up = np.array([0, 0, 1.0]); p1 = np.cross(d, up)
    if np.linalg.norm(p1) < 1e-3: p1 = np.array([1.0, 0, 0])
    p1 /= np.linalg.norm(p1); p2 = np.cross(p1, d); out = []
    for j in range(n):
        u = j / (n - 1); dist = u * L * grow; q = A + d * dist + (p1 * math.sin(T * w + u * 5.5 + ph) + p2 * 0.6 * math.cos(T * w * 0.8 + u * 4 + ph)) * amp * u
        if target is not None and reach > 0: q = q + (A + (np.array(target, float) - A) * u * grow - q) * reach * u ** 0.7
        out.append(q)
    return out
class Wrapper:
    """tall thin monster of wrapping paper and ribbon; gift-box head with a torn hole for a face"""
    def __init__(s):
        PA = paper_mat('#9b1424', '#e8c547', 'dots', 2.6, 'wr_paperA'); PB = paper_mat('#16502d', '#efe8d6', 'stripes', 2.2, 'wr_paperB'); RB = mat('#c8102e', 0.32, 0.6)
        BK = D.materials.new('void'); BK.use_nodes = True; bb = BK.node_tree.nodes['Principled BSDF']; bb.inputs['Base Color'].default_value = (0, 0, 0, 1); bb.inputs['Roughness'].default_value = 1; bb.inputs['Specular IOR Level'].default_value = 0
        EY = mat('#fff6d8', 0.3, emit=9.0)
        s.root = empty('wrapper'); s.hip = empty('wr_hip', (0, 0, 7.6), s.root); s.chest = empty('wr_chest', (0, 0, 0), s.hip)
        obj('wr_torso', cyl_mesh(1.05, 6.2, 10, 0.25), (0, 0, 3.1), (0, 0, 0), s.chest, PA, scale=(1, 0.72, 1))
        for k, z in enumerate((1.2, 3.0, 4.8)): part('wr_band', (0.32, 1.65, 2.4), (0, 0, z), RB, s.chest, rot=(0, 0.75 * (1 if k % 2 else -1), 0), bev=0.03)
        s.neck = empty('wr_neck', (0, 0, 6.3), s.chest); obj('wr_neckm', cyl_mesh(0.26, 1.7, 8), (0, 0, 0.85), (0, 0, 0), s.neck, PB)
        s.head = empty('wr_head', (0, 0, 1.75), s.neck); part('wr_box', (2.5, 2.5, 2.5), (0, 0, 1.15), PB, s.head, bev=0.08)
        part('wr_hr1', (0.42, 2.56, 2.56), (0, 0, 1.15), RB, s.head, bev=0.02); part('wr_hr2', (2.56, 2.56, 0.42), (0, 0, 1.3), RB, s.head, bev=0.02)
        for sd in (-1, 1): obj('wr_bowl', torus_mesh(0.75, 0.2), (sd * 0.72, 0, 2.75), (0, sd * 0.95, 0), s.head, RB, scale=(1, 0.5, 1))
        obj('wr_bowk', sphere_mesh(0.3, 12), (0, 0, 2.55), (0, 0, 0), s.head, RB)
        obj('wr_hole', cyl_mesh(0.95, 0.12, 14), (0.05, -1.22, 1.05), (math.pi / 2, 0, 0), s.head, BK, scale=(1, 1.2, 1))
        for k in range(11):
            a = k / 11 * 6.283; obj('wr_tear', cone_mesh(0.2, 0.02, 0.55, 3), (0.05 + math.cos(a) * 1.0, -1.27, 1.05 + math.sin(a) * 1.18), (math.pi / 2 + 0.0, 0, 0), s.head, mat('#efe8d6', 0.5)).rotation_euler = (0, -a - math.pi / 2, 0)
        s.eyes = [obj('wr_eye', sphere_mesh(0.14, 10), (x, -1.31, 1.3), (0, 0, 0), s.head, EY) for x in (-0.3, 0.38)]
        s.rags = []
        for k in range(7):
            a = -1.2 + k * 0.4; rp = empty('wr_ragp', (math.sin(a) * 0.95, math.cos(a) * 0.62 * 0.9 + 0.1, 6.0), s.chest, (0, 0, -a))
            part('wr_rag', (0.9, 0.05, 3.6 + 0.5 * (k % 3)), (0, 0, -1.9 - 0.25 * (k % 3)), [PA, PB][k % 2], rp, bev=0.02); s.rags.append(rp)
        s.sh = {}; s.el = {}; s.hp = {}; s.kn = {}
        for side, x in (('L', -1.25), ('R', 1.25)):
            sh = empty('wr_sh' + side, (x, 0, 5.7), s.chest); part('wr_ua', (0.42, 0.42, 4.4), (0, 0, -2.2), PA, sh, bev=0.12); el = empty('wr_el' + side, (0, 0, -4.4), sh)
            part('wr_fa', (0.36, 0.36, 4.2), (0, 0, -2.1), PB, el, bev=0.1)
            for f in range(4): part('wr_fg', (0.11, 0.11, 1.5), ((f - 1.5) * 0.15, 0, -4.8), mat('#efe8d6', 0.5), el, rot=(0, (f - 1.5) * 0.18, 0), bev=0.04)
            s.sh[side] = sh; s.el[side] = el
            hp = empty('wr_hp' + side, (x * 0.55, 0, 0), s.hip); part('wr_th', (0.5, 0.5, 4.0), (0, 0, -2.0), PA, hp, bev=0.12); kn = empty('wr_kn' + side, (0, 0, -4.0), hp)
            part('wr_sn', (0.44, 0.44, 3.7), (0, 0, -1.85), PB, kn, bev=0.1); s.hp[side] = hp; s.kn[side] = kn
        s.ribs = [Ribbon(f'wr_rib{i}', 18, 0.22 + 0.06 * (i % 3), ['#c8102e', '#e8c547', '#c8102e', '#efe8d6'][i % 4]) for i in range(8)]
        s.anch = [(sd * 0.7, 0.5, z) for z in (2.0, 3.6, 5.2) for sd in (-1, 1)] + [(0, 0.6, 6.0), (0, 0.6, 1.0)]
        s.dirs = [(sd * 1.0, 0.9, 0.5 - 0.25 * k) for k in range(3) for sd in (-1, 1)] + [(0.1, 1.0, 1.2), (0.2, 1.0, -0.4)]
        for o in D.objects:
            if o.name.startswith('wr_') and o.type == 'MESH': o['wr'] = 1
    def place(s, x, y, z=0.0, yaw=0.0, scale=1.0): s.root.location = (x, y, z); s.root.rotation_euler = (0, 0, yaw); s.root.scale = (scale,) * 3
    def pose(s, hz=7.6, lean=0.0, tilt=0.0, hyaw=0.0, hup=0.0, arms=((0.2, 0.15, 0.3), (0.2, 0.15, 0.3)), legs=((0.0, 0.0), (0.0, 0.0)), twist=0.0):
        """arms: (forward, out, elbow) per side; legs: (thigh fwd, knee bend)"""
        s.hip.location = (0, 0, hz); s.chest.rotation_euler = (lean, 0, twist); s.neck.rotation_euler = (-hup - lean * 0.7, tilt, hyaw)
        for side, (a, o, e) in zip(('L', 'R'), arms): sg = -1 if side == 'L' else 1; s.sh[side].rotation_euler = (-a, sg * o, 0); s.el[side].rotation_euler = (-e, 0, 0)
        for side, (t, k) in zip(('L', 'R'), legs): s.hp[side].rotation_euler = (-t, 0, 0); s.kn[side].rotation_euler = (k, 0, 0)
    def crawl(s, ph, k=1.0):
        """spider-crawl on all fours (k blends from upright)"""
        c = math.sin(ph); c2 = math.sin(ph + math.pi)
        s.pose(hz=lerp(7.6, 4.6, k) + 0.25 * abs(math.cos(ph)) * k, lean=1.25 * k, tilt=0.15 * math.sin(ph * 0.5),
               hup=-1.0 * k, arms=((2.0 * k + 0.45 * c * k, 0.35 * k, 0.6 * k - 0.3 * c * k), (2.0 * k + 0.45 * c2 * k, 0.35 * k, 0.6 * k - 0.3 * c2 * k)),
               legs=((0.9 * k + 0.45 * c2 * k, 1.5 * k - 0.4 * c2 * k), (0.9 * k + 0.45 * c * k, 1.5 * k - 0.4 * c * k)))
    def ribbons(s, T, amp=0.7, L=7.0, target=None, reach=0.0, grow=1.0, on=True):
        for k, rp in enumerate(s.rags): rp.rotation_euler = (0.25 + 0.12 * math.sin(T * 2.3 + k), 0.1 * math.sin(T * 1.7 + k * 2), rp.rotation_euler[2])
        bpy.context.view_layer.update(); M = s.chest.matrix_world; R3 = M.to_3x3()
        for i, rb in enumerate(s.ribs):
            rb.hide(not on)
            if not on: continue
            A = M @ Vector(s.anch[i]); d = R3 @ Vector(s.dirs[i]); rr = reach if i % 2 == 0 else reach * 0.6
            rb.set(ribbon_path(A, d, L * (0.8 + 0.1 * (i % 4)) * s.root.scale[0], rb.n, T, amp * s.root.scale[0], 2.0 + 0.3 * i, i * 1.3, target, rr, grow))
    def hide(s, h=True):
        if h: s.root.location = (0, 0, -900)
        for rb in s.ribs: rb.hide(h)
class Scraps:
    """paper scraps that burst out of an opened present"""
    def __init__(s, n=28):
        rng = np.random.default_rng(5); s.n = n; s.v = rng.normal(0, 1, (n, 3)) * np.array([3.0, 3.0, 2.0]) + np.array([0, 0, 6.0]); s.sp = rng.normal(0, 8, (n, 3))
        s.obs = [obj('scrap', quad_mesh(0.5, 0.35), (0, 0, -900), (0, 0, 0), None, paper_mat(*PAPERS[i % len(PAPERS)])) for i in range(n)]
    def burst(s, P, t, k=1.0):
        for i, o in enumerate(s.obs):
            if t < 0 or t > 2.2: o.location = (0, 0, -900); continue
            p = np.array(P) + s.v[i] * t * k + np.array([0, 0, -9.0]) * t * t * 0.5
            if p[2] < 0.05: p[2] = 0.05
            o.location = tuple(p); o.rotation_euler = tuple(s.sp[i] * t)
def build_snowtown(rng):
    W = {}; S = snow_mat(); W['snow'] = S
    obj('ground', cyl_mesh(420, 0.2, 64), (0, 30, -0.1), (0, 0, 0), None, S)
    path = snow_mat('trod', (0.7, 0.74, 0.84), 0.4, 0.5); part('street', (9, 120, 0.06), (0, -40, 0.02), path, None, bev=0.02)
    obj('plaza', cyl_mesh(19, 0.06, 48), (TC.x, TC.y, 0.02), (0, 0, 0), None, path)
    # --- the tree
    T_ = empty('tree', tuple(TC)); W['tree'] = T_; G = mat('#17462a', 0.78); OR = [mat(c, 0.15, 0.6, metal=0.55) for c in ('#c0392b', '#d4ac0d', '#2e86c1', '#d5d8dc', '#8e44ad')]
    obj('trunk', cyl_mesh(1.3, 4, 12), (0, 0, 2), (0, 0, 0), T_, mat('#4a2f1d', 0.85))
    tiers = ((10.5, 3.0, 9.5), (8.8, 8.2, 8.5), (7.0, 13.0, 7.5), (5.2, 17.4, 6.5), (3.4, 21.2, 5.5))
    for k, (r, z, h) in enumerate(tiers):
        obj('ttier', cone_mesh(r, 0.3, h, 14), (0, 0, z + h / 2), (0, 0, k * 0.4), T_, G); obj('tsnow', cone_mesh(r * 0.55, 0.2, h * 0.35, 14), (0, 0, z + h * 0.8), (0, 0, k * 0.4), T_, S)
    W['tlights'] = []
    for i in range(150):
        u = i / 150; z = 3.6 + u * 22.5; rr = max(0.8, 10.6 * (1 - u) ** 0.95 * 0.98); a = u * 6.283 * 7.5
        W['tlights'].append(bulb((math.cos(a) * rr, math.sin(a) * rr, z), T_, ['#ffd27a', '#ff6b6b', '#7fd6ff', '#9dff8a', '#ffd27a'][i % 5], 0.22))
    for i in range(48):
        u = rng.uniform(0.02, 0.9); z = 3.8 + u * 21; rr = 10.2 * (1 - u) ** 0.95 * 0.93; a = rng.uniform(0, 6.283)
        obj('orn', sphere_mesh(rng.uniform(0.38, 0.62), 14), (math.cos(a) * rr, math.sin(a) * rr, z), (0, 0, 0), T_, OR[i % len(OR)])
    W['star'] = obj('star', star_mesh(1.7, 0.75, 0.5), (0, 0, 28.2), (0, 0, 0), T_, mat('#ffd54a', 0.25, emit=6.0))
    W['starL'] = light('POINT', (TC.x, TC.y - 2, 27), 0, (1.0, 0.8, 0.45), 2, name='starL'); W['treeL'] = light('POINT', (TC.x, TC.y - 14, 9), 0, (1.0, 0.7, 0.4), 6, name='treeL')
    # --- presents around the tree
    W['presents'] = []; k = 0
    for ring, cnt in ((11.5, 16), (14.0, 12)):
        for j in range(cnt):
            a = -math.pi / 2 + (j / cnt - 0.5) * 3.4 + rng.uniform(-0.08, 0.08); sz = rng.uniform(0.9, 2.3) if ring < 12 else rng.uniform(0.8, 1.6)
            W['presents'].append(present(f'pr{k}', (sz * rng.uniform(0.9, 1.3), sz * rng.uniform(0.9, 1.2), sz * rng.uniform(0.7, 1.1)), (TC.x + math.cos(a) * ring, TC.y + math.sin(a) * ring, 0), rng.uniform(-0.5, 0.5), k, k)); k += 1
    # special presents
    W['rexbox'] = present('rexbox', 3.4, (TC.x + 6.0, TC.y - 18.0, 0), 0.25, 0, 0, lid=True)
    W['pipbox'] = present('pipbox', (1.6, 1.3, 1.3), (0, 0, -900), 0.0, 4, 1, lid=False); tag(W['pipbox']['root'], ['TO: PIP', 'FROM: REX'], (0.3, -0.71, 0.42), 0.27)
    pb = W['pipbox']['root']; W['pslit'] = part('pslit', (0.9, 0.1, 0.12), (-0.25, -0.67, 1.04), D.materials.get('void') or mat('#000000', 1.0), pb, bev=0.02)
    W['peyes'] = [obj('peye', sphere_mesh(0.06, 8), (x - 0.25, -0.71, 1.04), (0, 0, 0), pb, mat('#fff6d8', 0.3, emit=9.0)) for x in (-0.15, 0.17)]
    W['noobbox'] = present('noobbox', 7.0, (TC.x - 4.5, TC.y - 19.5, 0), -0.12, 2, 3, lid=True); tag(W['noobbox']['root'], ['TO: NOOB W'], (2.0, -3.58, 3.6), 0.7)
    nb = W['noobbox']['root']; part('nvoid', (6.3, 6.3, 0.1), (0, 0, 7.0 * 0.82 - 0.02), D.materials.get('void') or mat('#000000', 1.0), nb, bev=0.01)
    W['neyes'] = [obj('neye', sphere_mesh(0.28, 10), (x, -0.6, 7.0 * 0.82 + 0.05), (0, 0, 0), nb, mat('#fff6d8', 0.3, emit=9.0)) for x in (-0.8, 0.9)]
    W['youbox'] = present('youbox', (1.5, 1.4, 1.2), (TC.x + 1.0, TC.y - 13.2, 0), 0.15, 7, 2); tag(W['youbox']['root'], ['TO: YOU'], (0.25, -0.75, 0.55), 0.36)
    W['youbox']['root'].location = (0, 0, -900)
    # --- houses (the Millers' is the first one, east of the square)
    WC = ['#b03a2e', '#f0e6d2', '#2e5e8c', '#3e7a4f', '#c58b3a', '#8e4b6e', '#6b8fa3', '#e8d5b0', '#9c3d3d', '#5d6d7e']
    W['houses'] = [House(i, ang, 50 if i < 8 else 46, rng, WC[i], 'MILLER' if i == 0 else None) for i, ang in enumerate((-35, -12, 12, 35, 145, 168, 192, 215, 252, 288))]
    # --- frozen lake + pines + lamps + snowbanks
    obj('lake', cyl_mesh(30, 0.3, 64), (0, 128, 0.02), (0, 0, 0), None, ice_mat()); obj('lakerim', torus_mesh(30.5, 1.6), (0, 128, 0.0), (0, 0, 0), None, S, scale=(1, 1, 0.45))
    for i in range(46):
        a = rng.uniform(0, 6.283); rr = rng.uniform(36, 60) if i < 30 else rng.uniform(72, 120); p = (math.cos(a) * rr, 128 + math.sin(a) * rr * 0.8, 0) if i < 30 else (math.cos(a) * rr, 30 + math.sin(a) * rr, 0)
        if math.hypot(p[0], p[1] - 30) < 62 and i >= 30: continue
        pine(p, rng.uniform(10, 18), rng)
    W['lamps'] = []
    for x, y in [(sd * 7.5, yy) for yy in (-75, -55, -35, -15) for sd in (-1, 1)] + [(TC.x + math.cos(a) * 21, TC.y + math.sin(a) * 21) for a in (0.5, 2.6, 3.7, 5.7)]:
        r = empty('lamp', (x, y, 0)); part('lpole', (0.3, 0.3, 7.5), (0, 0, 3.75), mat('#1c1f24', 0.5, metal=0.6), r, bev=0.05)
        obj('lglass', sphere_mesh(0.55, 12), (0, 0, 7.9), (0, 0, 0), r, mat('#ffd9a0', 0.3, emit=5.0)); obj('lcap', cone_mesh(0.8, 0.1, 0.6, 8), (0, 0, 8.6), (0, 0, 0), r, S)
        W['lamps'].append(light('POINT', (x, y, 7.4), 0, (1.0, 0.75, 0.45), 1.2, name='lampL'))
    for i in range(26):
        sd = 1 if i % 2 else -1; obj('bank', sphere_mesh(1.0, 14), (sd * rng.uniform(11, 16), rng.uniform(-80, 12), 0), (0, 0, rng.uniform(0, 3)), None, S, scale=(rng.uniform(2, 4), rng.uniform(1.5, 3), rng.uniform(0.6, 1.1)))
    # snowman by the street
    sm = empty('snowman', (-11, -8, 0))
    for r, z in ((1.6, 1.4), (1.15, 3.5), (0.8, 5.1)): obj('smb', sphere_mesh(r, 18), (0, 0, z), (0, 0, 0), sm, S)
    obj('smnose', cone_mesh(0.16, 0.01, 0.8, 8), (0, -0.95, 5.1), (math.pi / 2, 0, 0), sm, mat('#e67e22', 0.5))
    for x in (-0.28, 0.28): obj('smeye', sphere_mesh(0.1, 8), (x, -0.72, 5.35), (0, 0, 0), sm, mat('#111111', 0.4))
    W['scraps'] = Scraps(); W['snowfall'] = Snow()
    return W
