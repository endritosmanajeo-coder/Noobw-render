# bellstreet.py — "If you hear sleigh bells... don't look": Noob W's family house (living room with fireplace, small tree,
# curtains sewn shut over a frosted window), the snowy street outside with houses and snowmen that all face the wall,
# and THE BELLMAN: a tall thin figure in a rotten red coat whose face is a cluster of brass sleigh bells. 2026-12-14
import bpy, math, random, numpy as np
from mathutils import Vector
from studio import *
from funland import bulb, bulb_mat, set_bulbs, BULB_MATS
from snowtown import snow_mat, pine, Snow, _n, paper_mat
def plank_mat(name='planks', c1='#6e4426', c2='#4e2f19', scale=1.6):
    m = D.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = 0.62
    tc = _n(nt, 'ShaderNodeTexCoord'); wv = _n(nt, 'ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'Y'; wv.inputs['Scale'].default_value = scale; wv.inputs['Distortion'].default_value = 3.0
    cr = _n(nt, 'ShaderNodeValToRGB'); E = cr.color_ramp.elements; E[0].color = (*lin(c2), 1); E[1].color = (*lin(c1), 1)
    nt.links.new(tc.outputs['Object'], wv.inputs['Vector']); nt.links.new(wv.outputs['Fac'], cr.inputs['Fac']); nt.links.new(cr.outputs['Color'], b.inputs['Base Color']); return m
def frost_mat():
    m = D.materials.new('frostglass'); m.use_nodes = True; nt = m.node_tree; N_ = nt.nodes; out = N_['Material Output']; b = N_['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.9, 0.95, 1.0, 1); b.inputs['Roughness'].default_value = 0.35; tr = _n(nt, 'ShaderNodeBsdfTransparent'); mx = _n(nt, 'ShaderNodeMixShader')
    tc = _n(nt, 'ShaderNodeTexCoord'); nz = _n(nt, 'ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 7; nz.inputs['Detail'].default_value = 8
    gr = _n(nt, 'ShaderNodeTexGradient'); gr.gradient_type = 'SPHERICAL'; mp = _n(nt, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = (0.62, 0.55, 1)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], gr.inputs['Vector']); nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    ma = _n(nt, 'ShaderNodeMath'); ma.operation = 'SUBTRACT'; nt.links.new(nz.outputs['Fac'], ma.inputs[0]); nt.links.new(gr.outputs['Fac'], ma.inputs[1])
    cr = _n(nt, 'ShaderNodeValToRGB'); E = cr.color_ramp.elements; E[0].position = 0.05; E[0].color = (0, 0, 0, 1); E[1].position = 0.35; E[1].color = (0.85, 0.85, 0.85, 1)
    nt.links.new(ma.outputs[0], cr.inputs['Fac']); nt.links.new(cr.outputs['Color'], mx.inputs['Fac']); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(b.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs['Surface']); return m
def flame_mat():
    m = D.materials.new('flame'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (1, 0.5, 0.1, 1)
    b.inputs['Emission Color'].default_value = (1.0, 0.45, 0.08, 1); b.inputs['Emission Strength'].default_value = 12; return m
def snowman(loc, yaw=0.0, k=1.0, name='snowman', scarf=None, phones=False):
    S = D.materials.get('snow') or snow_mat(); r = empty(name, loc, None, (0, 0, yaw)); r['k'] = k
    for rr, z in ((1.55, 1.3), (1.12, 3.4), (0.82, 5.05)): obj(name + '_b', sphere_mesh(rr * k, 20), (0, 0, z * k), (0, 0, 0), r, S)
    hd = empty(name + '_head', (0, 0, 5.05 * k), r)
    obj(name + '_nose', cone_mesh(0.15 * k, 0.01, 0.75 * k, 8), (0, -0.9 * k, 0), (math.pi / 2, 0, 0), hd, mat('#e67e22', 0.5))
    for x in (-0.28, 0.28): obj(name + '_eye', sphere_mesh(0.09 * k, 8), (x * k, -0.72 * k, 0.25 * k), (0, 0, 0), hd, mat('#111111', 0.4))
    for i in range(5): a = -0.9 + i * 0.45; obj(name + '_mo', sphere_mesh(0.06 * k, 6), (math.sin(a) * 0.45 * k, -0.73 * k, -0.28 * k - 0.08 * k * math.cos(a)), (0, 0, 0), hd, mat('#111111', 0.4))
    if scarf: obj(name + '_scarf', torus_mesh(0.86 * k, 0.17 * k), (0, 0, 4.3 * k), (0, 0, 0), r, mat(scarf, 0.7))
    if phones:
        OR = mat('#f39c12', 0.35, 0.5); obj(name + '_band', torus_mesh(0.86 * k, 0.09 * k), (0, 0, 0.1 * k), (0, math.pi / 2, 0), hd, OR, scale=(1, 1, 1.05))
        for sd in (-1, 1): obj(name + '_cup', cyl_mesh(0.34 * k, 0.28 * k, 18, 0.06), (sd * 0.84 * k, 0, 0), (0, math.pi / 2, 0), hd, OR)
    return r, hd
class Bellman:
    """tall thin figure in a rotten red coat; its face is a cluster of brass sleigh bells with two pale eyes between them"""
    def __init__(s):
        COAT = mat('#4a1414', 0.85); FUR = mat('#cfc8b8', 0.9); DK = mat('#141012', 0.7); BR = mat('#8f6b22', 0.33, 0.7, metal=0.9); SL = mat('#20140a', 0.6)
        EY = mat('#fff1c4', 0.3, emit=10.0); WD = mat('#2b1f17', 0.8)
        s.root = empty('bellman'); s.hip = empty('bm_hip', (0, 0, 6.2), s.root); s.chest = empty('bm_chest', (0, 0, 0), s.hip)
        obj('bm_coat', cone_mesh(1.55, 0.7, 7.2, 12), (0, 0, 1.6), (0, 0, 0), s.chest, COAT, scale=(1, 0.8, 1))
        obj('bm_fur', torus_mesh(1.35, 0.28), (0, 0, -1.9), (0, 0, 0), s.chest, FUR, scale=(1, 0.8, 1))
        for k in range(9): a = k / 9; part('bm_tear', (0.5, 0.06, 1.2 + 0.6 * (k % 3)), (math.cos(a * 6.28) * 1.4, math.sin(a * 6.28) * 1.12, -2.3), COAT, s.chest, rot=(0, 0, a * 6.28), bev=0.02)
        s.belt = []
        for k in range(9):
            u = k / 8; p = (-0.95 + 1.9 * u, -0.78 + 0.1 * math.sin(u * 3.14), 4.6 - 2.6 * u); obj('bm_strap', cyl_mesh(0.09, 0.42, 6), p, (math.pi / 2, 0.6, 0), s.chest, SL)
            s.belt.append(obj('bm_bbell', sphere_mesh(0.22, 10), (p[0], p[1] - 0.18, p[2]), (0, 0, 0), s.chest, BR))
        s.neck = empty('bm_neck', (0, 0, 5.3), s.chest); obj('bm_neckm', cyl_mesh(0.22, 1.2, 8), (0, 0, 0.6), (0, 0, 0), s.neck, DK)
        s.head = empty('bm_head', (0, 0, 1.6), s.neck); obj('bm_core', sphere_mesh(0.95, 16), (0, 0, 0), (0, 0, 0), s.head, DK)
        s.bells = []; rng = random.Random(9)
        for k in range(30):
            ph = math.acos(1 - 2 * (k + 0.5) / 30); th = math.pi * (1 + 5 ** 0.5) * k; d = Vector((math.sin(ph) * math.cos(th), math.sin(ph) * math.sin(th) * 0.85, math.cos(ph)))
            if d.y > 0.55: continue
            if d.y < -0.55 and -0.75 < d.z < -0.05 and abs(d.x) < 0.55: continue          # a dark jagged mouth
            if d.y < -0.6 and 0.05 < d.z < 0.5 and 0.12 < abs(d.x) < 0.5: continue        # eye gaps
            r_ = rng.uniform(0.3, 0.45); b = empty('bm_bellp', tuple(d * 1.05), s.head); obj('bm_bell', sphere_mesh(r_, 14), (0, 0, 0), (0, 0, 0), b, BR)
            obj('bm_slit', torus_mesh(r_ * 0.62, r_ * 0.1), (0, 0, -r_ * 0.25), (0, 0, 0), b, SL); s.bells.append(b)
        s.eyes = [obj('bm_eye', sphere_mesh(0.13, 10), (x, -0.98, 0.28), (0, 0, 0), s.head, EY) for x in (-0.24, 0.27)]
        for sd in (-1, 1):
            a0 = empty('bm_ant', (sd * 0.45, 0, 0.85), s.head, (0, sd * 0.35, 0)); part('bm_antm', (0.14, 0.14, 2.6), (0, 0, 1.3), WD, a0, bev=0.05)
            for j, (z, r) in enumerate(((0.9, 0.9), (1.6, -0.8), (2.2, 0.8))): part('bm_antb', (0.1, 0.1, 1.0), (0, 0, z), WD, a0, rot=(0, sd * r, 0), bev=0.04)
        s.sh = {}; s.el = {}; s.hp = {}; s.kn = {}
        for side, x in (('L', -1.0), ('R', 1.0)):
            sh = empty('bm_sh' + side, (x, 0, 4.9), s.chest); part('bm_ua', (0.42, 0.42, 3.6), (0, 0, -1.8), COAT, sh, bev=0.12); el = empty('bm_el' + side, (0, 0, -3.6), sh)
            part('bm_fa', (0.34, 0.34, 3.4), (0, 0, -1.7), COAT, el, bev=0.1); obj('bm_cuff', torus_mesh(0.3, 0.12), (0, 0, -3.2), (0, 0, 0), el, FUR)
            for f in range(4): part('bm_fg', (0.09, 0.09, 1.3), ((f - 1.5) * 0.12, 0, -4.0), DK, el, rot=(0, (f - 1.5) * 0.15, 0), bev=0.03)
            s.sh[side] = sh; s.el[side] = el
            hp = empty('bm_hp' + side, (x * 0.45, 0, 0), s.hip); part('bm_th', (0.38, 0.38, 3.2), (0, 0, -1.6), DK, hp, bev=0.1); kn = empty('bm_kn' + side, (0, 0, -3.2), hp)
            part('bm_sn', (0.34, 0.34, 3.0), (0, 0, -1.5), DK, kn, bev=0.1); part('bm_boot', (0.5, 0.9, 0.35), (0, -0.2, -3.05), DK, kn, bev=0.08); s.hp[side] = hp; s.kn[side] = kn
    def place(s, x, y, z=0.0, yaw=0.0, scale=1.0): s.root.location = (x, y, z); s.root.rotation_euler = (0, 0, yaw); s.root.scale = (scale,) * 3
    def pose(s, hz=6.2, lean=0.0, tilt=0.0, hyaw=0.0, hup=0.0, arms=((0.15, 0.12, 0.25), (0.15, 0.12, 0.25)), legs=((0.0, 0.0), (0.0, 0.0)), twist=0.0):
        s.hip.location = (0, 0, hz); s.chest.rotation_euler = (lean, 0, twist); s.neck.rotation_euler = (-hup - lean * 0.6, tilt, hyaw)
        for side, (a, o, e) in zip(('L', 'R'), arms): sg = -1 if side == 'L' else 1; s.sh[side].rotation_euler = (-a, sg * o, 0); s.el[side].rotation_euler = (-e, 0, 0)
        for side, (t, k) in zip(('L', 'R'), legs): s.hp[side].rotation_euler = (-t, 0, 0); s.kn[side].rotation_euler = (k, 0, 0)
    def walk(s, ph, amp=0.35, **kw):
        c = math.sin(ph); kw.setdefault('legs', ((amp * c, max(0, -c) * 0.6), (-amp * c, max(0, c) * 0.6))); kw.setdefault('hz', 6.2 - 0.12 * abs(c)); s.pose(**kw)
    def ring(s, T, k=1.0):
        for i, b in enumerate(s.bells): b.rotation_euler = (0.35 * k * math.sin(T * 47 + i * 1.7), 0.35 * k * math.cos(T * 39 + i * 2.3), 0)
        for i, b in enumerate(s.belt): b.location.x += 0.0
    def hide(s): s.root.location = (0, 0, -900)
def build_bellstreet(rng):
    W = {}; S = snow_mat(); W['snow'] = S
    obj('ground', cyl_mesh(300, 0.2, 48), (0, 20, -0.12), (0, 0, 0), None, S)
    # ---------------- the family house (interior x -7..7, y -6..6, z 0..7; window + door on the north wall y=6)
    H = empty('house'); WALL = plank_mat('walls', '#8a5a36', '#6d4428', 2.2); FL = plank_mat('floor', '#5c3a22', '#3f2716', 1.0); EXT = mat('#2e4a6b', 0.8); TRIM = mat('#efe6d6', 0.6)
    part('floor', (14, 12, 0.2), (0, 0, -0.1), FL, H, bev=0.01); part('ceil', (14, 12, 0.2), (0, 0, 7.1), WALL, H, bev=0.01)
    part('wS', (14.4, 0.3, 7.2), (0, -6.15, 3.6), WALL, H, bev=0.01); part('wE', (0.3, 12, 7.2), (7.15, 0, 3.6), WALL, H, bev=0.01); part('wW', (0.3, 12, 7.2), (-7.15, 0, 3.6), WALL, H, bev=0.01)
    for (x0, x1, z0, z1) in ((-7.3, -1.7, 0, 7.2), (1.7, 3.5, 0, 7.2), (5.5, 7.3, 0, 7.2), (-1.7, 1.7, 0, 1.6), (-1.7, 1.7, 5.3, 7.2), (3.5, 5.5, 3.6, 7.2)):
        part('wN', (x1 - x0, 0.3, z1 - z0), ((x0 + x1) / 2, 6.15, (z0 + z1) / 2), WALL, H, bev=0.01); part('wNx', (x1 - x0, 0.06, z1 - z0), ((x0 + x1) / 2, 6.33, (z0 + z1) / 2), EXT, H, bev=0.01)
    for sd in (-1, 1): part('roof', (15.6, 7.6, 0.6), (0, sd * 3.3, 8.5), S, H, rot=(sd * 0.45, 0, 0), bev=0.15)
    part('wingS', (0.06, 0.3, 3.2), (0, 6.2, 3.45), TRIM, H); part('wingL', (3.4, 0.3, 0.06), (0, 6.2, 3.45), TRIM, H)
    for x0, z0, w, h in ((-1.75, 3.45, 0.18, 3.9), (1.75, 3.45, 0.18, 3.9), (0, 5.35, 3.6, 0.2), (0, 1.55, 3.8, 0.3)): part('wfr', (w, 0.42, h), (x0, 6.15, z0), TRIM, H, bev=0.03)
    W['glass'] = obj('glass', quad_mesh(3.4, 3.7), (0, 6.08, 3.45), (math.pi / 2, 0, 0), H, frost_mat())
    W['door'] = part('door', (2.0, 0.2, 3.6), (4.5, 6.15, 1.8), mat('#5d2e1a', 0.6), H, bev=0.05); part('knob', (0.2, 0.2, 0.2), (5.2, 5.95, 1.8), mat('#c99a2e', 0.3, metal=0.9), H)
    # curtains sewn shut (two panels + stitched seam)
    CU = paper_mat('#6b1f2a', '#8a2a36', 'stripes', 1.2, 'curtain'); W['curL'] = empty('curL', (-0.85, 5.75, 3.45), H); W['curR'] = empty('curR', (0.85, 5.75, 3.45), H)
    for c, sd in ((W['curL'], -1), (W['curR'], 1)):
        for k in range(5): part('cur', (0.36, 0.14, 4.3), ((k - 2) * 0.34, -0.04 * (k % 2), 0.1), CU, c, bev=0.08)
    W['stitches'] = []
    for k in range(9): z = 1.75 + k * 0.42; st = empty('stitch', (0, 5.62, z), H); W['stitches'].append(st); [part('stx', (0.36, 0.05, 0.06), (0, 0, 0), mat('#efe6d6', 0.6), st, rot=(0, r, 0), bev=0.01) for r in (0.7, -0.7)]
    part('rod', (4.6, 0.12, 0.12), (0, 5.7, 5.75), mat('#3a2a1a', 0.5, metal=0.5), H)
    # fireplace + fire, tree, stockings, rug, armchair, Leo's bed
    ST = mat('#6f6a66', 0.85); part('fpl', (1.6, 3.6, 4.0), (-6.25, 0, 2.0), ST, H, bev=0.1); part('fplh', (0.9, 2.2, 2.0), (-5.85, 0, 1.0), mat('#141010', 0.9), H, bev=0.05)
    part('mantel', (2.2, 4.2, 0.3), (-5.95, 0, 4.15), plank_mat('mantel', '#4e2f19', '#3a2212', 3.0), H, bev=0.05)
    for k in range(3): part('stock', (0.2, 0.7, 1.0), (-5.0, -1.1 + k * 1.1, 3.5), mat(['#c0392b', '#ecf0f1', '#27ae60'][k], 0.7), H, bev=0.12)
    W['flames'] = [obj('flame', cone_mesh(0.32 - 0.07 * (k % 2), 0.02, 1.1, 8), (-5.85, -0.5 + k * 0.5, 0.65), (0, 0, 0), H, flame_mat()) for k in range(3)]
    W['fireL'] = light('POINT', (-5.0, 0, 1.4), 0, (1.0, 0.55, 0.22), 1.2, name='fireL')
    T_ = empty('xtree', (-5.0, 4.4, 0), H); G = mat('#17462a', 0.78)
    for k, (r, z, h) in enumerate(((1.8, 0.4, 2.0), (1.4, 1.6, 1.8), (1.0, 2.7, 1.6), (0.6, 3.6, 1.2))): obj('ttier', cone_mesh(r, 0.1, h, 12), (0, 0, z + h / 2), (0, 0, k * 0.4), T_, G)
    for i in range(36): u = i / 36; a = u * 6.283 * 4; rr = max(0.3, 1.8 * (1 - u) * 0.95); bulb((math.cos(a) * rr, math.sin(a) * rr, 0.6 + u * 3.6), T_, ['#ffd27a', '#ff6b6b', '#7fd6ff', '#9dff8a'][i % 4], 0.08)
    obj('rug', cyl_mesh(2.6, 0.04, 40), (-1.5, 0.5, 0.03), (0, 0, 0), H, mat('#7d2a3c', 0.9))
    part('chair', (2.0, 2.0, 1.2), (3.5, -2.5, 0.6), mat('#3e5a7a', 0.8), H, bev=0.25); part('chairb', (2.0, 0.5, 2.4), (3.5, -3.4, 1.2), mat('#3e5a7a', 0.8), H, bev=0.25)
    W['roomL'] = light('AREA', (1.5, -3.5, 6.6), 0, (1.0, 0.8, 0.6), 5, name='roomL'); W['roomL'].rotation_euler = (0, 0, 0)
    W['moonin'] = light('SPOT', (0, 13, 9), 0, (0.55, 0.68, 1.0), 1.5, name='moonin'); W['moonin'].data.spot_size = 0.5; W['moonin'].rotation_euler = (math.radians(55), 0, math.radians(180))
    # ---------------- yard, street, houses across, snowmen facing the walls
    part('path', (2.6, 14, 0.06), (4.5, 13, 0.02), snow_mat('trod', (0.7, 0.74, 0.84), 0.4, 0.5), None, bev=0.02); part('street', (200, 10, 0.06), (0, 25, 0.02), D.materials['trod'], None, bev=0.02)
    W['porchL'] = light('POINT', (4.5, 8.0, 4.2), 0, (1.0, 0.75, 0.45), 0.6, name='porchL'); obj('porchlamp', sphere_mesh(0.3, 10), (5.8, 6.5, 4.0), (0, 0, 0), None, mat('#ffd9a0', 0.3, emit=5.0))
    COLS = ['#6b3a3a', '#3a5a6b', '#5a6b3a', '#6b5a3a', '#4a3a6b', '#3a6b5a', '#6b3a5a']; W['houses'] = []
    for i, x in enumerate(range(-48, 49, 16)):
        h = empty(f'hx{i}', (x, 40, 0)); Hh = rng.uniform(9, 12); part('hb', (11, 9, Hh), (0, 0, Hh / 2), mat(COLS[i % 7], 0.85), h, bev=0.08)
        for sd in (-1, 1): part('hr', (12.2, 5.6, 0.5), (0, sd * 2.35, Hh + 1.8), S, h, rot=(sd * 0.6, 0, 0), bev=0.12)
        for wx in (-2.8, 2.8):
            for wz in (Hh * 0.33, Hh * 0.7): part('hw', (1.8, 0.12, 2.0), (wx, -4.52, wz), mat('#6b1f2a', 0.7, emit=0.25), h, bev=0.03); part('hwf', (2.1, 0.1, 0.16), (wx, -4.58, wz - 1.05), S, h)
        part('hd', (1.8, 0.14, 3.0), (0, -4.55, 1.5), mat('#3a2418', 0.7), h, bev=0.04)
        snowman((x + rng.choice((-3.5, 3.5)), 33.2, 0), math.pi, rng.uniform(0.85, 1.0), f'sm{i}', scarf=rng.choice(['#c0392b', '#2980b9', '#27ae60', None]))
        W['houses'].append(h)
    for i in range(4): snowman((-12 + i * 8, 12.6, 0) if i != 2 else (-30, 14, 0), math.pi, 0.9, f'smy{i}')
    W['final'], W['finalhead'] = snowman((-3.5, 9.4, 0), math.pi, 0.95, 'smnoob', scarf=None, phones=True); W['final'].location = (0, 0, -900)
    W['lamps'] = []
    for x in range(-40, 41, 20):
        r = empty('lamp', (x, 20.6, 0)); part('lp', (0.3, 0.3, 7.5), (0, 0, 3.75), mat('#1c1f24', 0.5, metal=0.6), r, bev=0.05); obj('lg', sphere_mesh(0.5, 12), (0, 0, 7.9), (0, 0, 0), r, mat('#cfe0ff', 0.3, emit=4.0))
        W['lamps'].append(light('POINT', (x, 20.6, 7.3), 0, (0.7, 0.8, 1.0), 1.0, name='lampL'))
    for i in range(40):
        a = rng.uniform(-1, 1); p = (rng.uniform(-90, 90), rng.uniform(52, 120), 0); pine(p, rng.uniform(10, 18), rng)
    for i in range(16): pine((rng.uniform(-60, -12) if i % 2 else rng.uniform(12, 60), rng.uniform(-40, -8), 0), rng.uniform(9, 15), rng)
    W['snowfall'] = Snow(); return W
