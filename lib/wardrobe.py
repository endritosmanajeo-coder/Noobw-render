# wardrobe.py — real outfits for the blocky cast (2026-12-20): patterned pyjamas (stars/stripes/checks/dots), knit cardigans,
# robes, nightgowns, collars, buttons, cuffs, slippers (bunny!), nightcaps, curlers, sleep masks. No UVs needed: patterns are
# procedural / box-projected on Object coordinates, with a fine fabric bump. Noob W is never dressed here (his design is fixed).
import math
import numpy as np
from studio import *

_PM = {}

def _fabric_bump(nt, b, strength=0.12, scale=55.0):
    N = nt.nodes; Lk = nt.links.new
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = 2
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = strength; Lk(nz.outputs['Fac'], bp.inputs['Height']); Lk(bp.outputs['Normal'], b.inputs['Normal'])

def _star_tile(base, ink, n=3, size=256):
    s, c = surf(size, size); c.set_source_rgb(*srgb01(base)); c.paint()
    pts = [(0.25, 0.3, 0.13), (0.72, 0.62, 0.11), (0.35, 0.82, 0.07), (0.8, 0.15, 0.06)][:n + 1]
    for fx, fy, r in pts:
        cx, cy, R = fx * size, fy * size, r * size
        for k in range(10):
            a = -math.pi / 2 + k * math.pi / 5; rr = R if k % 2 == 0 else R * 0.45
            (c.move_to if k == 0 else c.line_to)(cx + rr * math.cos(a), cy + rr * math.sin(a))
        c.close_path(); c.set_source_rgb(*srgb01(ink)); c.fill()
    for fx, fy in ((0.1, 0.6), (0.55, 0.12), (0.9, 0.88), (0.58, 0.42)):
        c.arc(fx * size, fy * size, size * 0.018, 0, 6.283); c.set_source_rgb(*srgb01(ink)); c.fill()
    return to_rgba(s)

def pattern_mat(kind, base, ink='#ffffff', scale=1.6):
    """kind: plain | stripes | checks | dots | stars | knit"""
    key = (kind, base, ink, scale)
    if key in _PM: return _PM[key]
    m = D.materials.new(f'pat_{kind}_{len(_PM)}'); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; Lk = nt.links.new
    b = N['Principled BSDF']; b.inputs['Roughness'].default_value = 0.78; b.inputs['Specular IOR Level'].default_value = 0.15
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale, scale, scale); Lk(tc.outputs['Object'], mp.inputs['Vector'])
    mix = N.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.inputs[6].default_value = (*lin(base), 1); mix.inputs[7].default_value = (*lin(ink), 1)
    fac = None
    if kind == 'stripes':
        w = N.new('ShaderNodeTexWave'); w.wave_type = 'BANDS'; w.bands_direction = 'Z'; w.inputs['Scale'].default_value = 1.2; w.inputs['Distortion'].default_value = 0.0
        Lk(mp.outputs['Vector'], w.inputs['Vector']); g = N.new('ShaderNodeMath'); g.operation = 'GREATER_THAN'; g.inputs[1].default_value = 0.55; Lk(w.outputs['Fac'], g.inputs[0]); fac = g.outputs[0]
    elif kind == 'checks':
        ck = N.new('ShaderNodeTexChecker'); ck.inputs['Scale'].default_value = 1.4; Lk(mp.outputs['Vector'], ck.inputs['Vector']); fac = ck.outputs['Fac']
    elif kind == 'dots':
        vo = N.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 2.4; vo.inputs['Randomness'].default_value = 0.0; Lk(mp.outputs['Vector'], vo.inputs['Vector'])
        lt = N.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = 0.2; Lk(vo.outputs['Distance'], lt.inputs[0]); fac = lt.outputs[0]
    elif kind == 'stars':
        im = bimg(f'startile_{len(_PM)}', _star_tile(base, ink)); t = N.new('ShaderNodeTexImage'); t.image = im; t.projection = 'BOX'; t.projection_blend = 0.3; t.extension = 'REPEAT'
        Lk(mp.outputs['Vector'], t.inputs['Vector']); Lk(t.outputs['Color'], b.inputs['Base Color'])
    elif kind == 'knit':                                                   # knitted ribs: vertical bands as bump + soft colour variation
        w = N.new('ShaderNodeTexWave'); w.wave_type = 'BANDS'; w.bands_direction = 'X'; w.inputs['Scale'].default_value = 9.0; w.inputs['Distortion'].default_value = 1.5
        Lk(mp.outputs['Vector'], w.inputs['Vector']); bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.35; Lk(w.outputs['Fac'], bp.inputs['Height']); Lk(bp.outputs['Normal'], b.inputs['Normal'])
        mix.inputs[7].default_value = (*[v * 0.8 for v in lin(base)], 1); fac = w.outputs['Fac']
    if fac is not None:
        Lk(fac, mix.inputs[0]); Lk(mix.outputs[2], b.inputs['Base Color'])
    elif kind == 'plain':
        b.inputs['Base Color'].default_value = (*lin(base), 1)
    if kind != 'knit': _fabric_bump(nt, b)
    _PM[key] = m; return m

def _set(o, m):
    if o is not None and len(o.material_slots): o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = m

def dress(ch, top=None, bottom=None, arms=None, collar=None, buttons=0, cuffs=None, slippers=None, robe=None, gown=None,
          cardigan=None, cap=None, curlers=None, mask=None, belt=None, spikes=None):
    n = ch.name; O = lambda k: D.objects.get(f'{n}_{k}')
    if top is not None: _set(O('torso'), top)
    if arms is not None:
        for s_ in 'LR': _set(O('arm' + s_), arms); _set(O('slv' + s_), arms)
    if bottom is not None:
        for s_ in 'LR': _set(O('leg' + s_), bottom)
    B = ch.body
    if collar:
        CM = pattern_mat('plain', collar)
        for sd in (-1, 1): part(n + '_col', (0.78, 0.1, 0.42), (sd * 0.4, -0.54, 1.78), CM, B, rot=(0.15, sd * -0.45, 0), bev=0.04)
    if buttons:
        BM = mat('#f4f1ea', 0.35)
        for z in np.linspace(0.45, 1.55, buttons): obj(n + '_btn', cyl_mesh(0.075, 0.06, 12), (0, -0.53, z), (math.pi / 2, 0, 0), B, BM)
    if cuffs:
        CF = pattern_mat('plain', cuffs)
        for s_ in 'LR':
            part(n + '_cufA', (1.08, 1.08, 0.22), (0, 0, -1.6), CF, ch.sh[s_], bev=0.04); part(n + '_cufL', (1.08, 1.08, 0.22), (0, 0, -1.84), CF, ch.hip[s_], bev=0.04)
    if slippers:
        kind, col = slippers; SM = pattern_mat('plain', col)
        for s_ in 'LR':
            h = ch.hip[s_]; part(n + '_slp', (1.14, 1.5, 0.44), (0, -0.2, -2.02), SM, h, bev=0.18, seg=3)
            if kind == 'bunny':
                for sd in (-1, 1):
                    obj(n + '_ear', sphere_mesh(0.2, 12), (sd * 0.22, -0.55, -1.55), (0.25, sd * 0.2, 0), h, SM, scale=(0.55, 0.35, 1.5))
                    obj(n + '_bey', sphere_mesh(0.06, 8), (sd * 0.2, -0.96, -1.9), (0, 0, 0), h, mat('#1a1a1a', 0.3))
                obj(n + '_bno', sphere_mesh(0.07, 8), (0, -0.98, -1.98), (0, 0, 0), h, mat('#ff8fb8', 0.4))
    if robe:
        RM = pattern_mat('knit' if robe[1] == 'knit' else 'plain', robe[0])
        part(n + '_rbS', (2.14, 1.14, 2.06), (0, 0.0, 1.0), RM, B, bev=0.08)                      # the robe body
        for sd in (-1, 1): part(n + '_rbL', (0.5, 0.12, 1.3), (sd * 0.3, -0.6, 1.4), RM, B, rot=(0, sd * 0.32, 0), bev=0.04)   # lapels (V-neck)
        part(n + '_rbK', (2.16, 1.16, 1.25), (0, 0, -0.5), RM, B, bev=0.08)                       # skirt to the knees
        part(n + '_rbB', (2.2, 1.2, 0.2), (0, 0, 0.75), pattern_mat('plain', belt or '#3e2723'), B, bev=0.05)
    if gown:
        GM = gown if not isinstance(gown, str) else pattern_mat('plain', gown)
        obj(n + '_gwn', cone_mesh(1.5, 1.18, 1.8, 28), (0, 0, -0.68), (0, 0, 0), B, GM)
    if cardigan:
        KM_ = pattern_mat('knit', cardigan)
        for sd in (-1, 1):
            part(n + '_cdF', (0.62, 0.1, 2.04), (sd * 0.72, -0.56, 1.0), KM_, B, bev=0.04); part(n + '_cdS', (0.1, 1.1, 2.04), (sd * 1.06, 0, 1.0), KM_, B, bev=0.04)
        part(n + '_cdB', (2.1, 0.1, 2.04), (0, 0.56, 1.0), KM_, B, bev=0.04)
        for s_ in 'LR': _set(O('arm' + s_), KM_)
        BM = mat('#5d4037', 0.4)
        for z in (0.55, 1.0, 1.45): obj(n + '_cbt', cyl_mesh(0.08, 0.06, 12), (-0.45, -0.62, z), (math.pi / 2, 0, 0), B, BM)
    if cap:
        CPM = pattern_mat('plain', cap); e = empty(n + '_capE', (0.0, 0.0, 1.12), ch.neck, (0.05, -0.55, 0))
        obj(n + '_cap', cone_mesh(0.8, 0.07, 1.7, 24), (0, 0, 0.85), (0, 0, 0), e, CPM); obj(n + '_capB', cyl_mesh(0.84, 0.24, 24), (0, 0, 0.05), (0, 0, 0), e, pattern_mat('plain', '#f4f1ea'))
        obj(n + '_pom', sphere_mesh(0.24, 14), (0, 0, 1.72), (0, 0, 0), e, pattern_mat('plain', '#f4f1ea'))
    if curlers:
        CU = mat(curlers, 0.5)
        for k, (x, y) in enumerate(((-0.42, -0.1), (0.0, -0.18), (0.42, -0.1), (-0.25, 0.3), (0.25, 0.3))):
            obj(n + '_crl', cyl_mesh(0.14, 0.55, 12), (x, y, 1.38), (0, math.pi / 2, 0.3 * k), ch.neck, CU)
    if spikes:                                                               # dinosaur-onesie spikes down the back and over the head
        SP = pattern_mat('plain', spikes)
        for k, z in enumerate((1.75, 1.3, 0.85, 0.4)): obj(n + '_spk', cone_mesh(0.28 - 0.03 * k, 0.0, 0.5, 4), (0, 0.62, z), (-math.pi / 2, 0, math.pi / 4), B, SP)
        for k, (y, z) in enumerate(((0.45, 1.25), (0.1, 1.36), (-0.25, 1.3))): obj(n + '_spkh', cone_mesh(0.22, 0.0, 0.42, 4), (0, y, z), (0, 0, math.pi / 4), ch.neck, SP)
    if mask:
        MM = pattern_mat('plain', mask); part(n + '_msk', (1.34, 0.14, 0.34), (0, -0.64, 1.1), MM, ch.neck, bev=0.06)
        for sd in (-1, 1): obj(n + '_mke', sphere_mesh(0.09, 8), (sd * 0.3, -0.72, 1.1), (0, 0, 0), ch.neck, mat('#f4f1ea', 0.4), scale=(1.4, 0.4, 0.5))

def candle(name):
    r = empty(name)
    obj(name + '_dish', cyl_mesh(0.42, 0.08, 20), (0, 0, 0.04), (0, 0, 0), r, mat('#b08d57', 0.35, metal=0.8))
    obj(name + '_wax', cyl_mesh(0.16, 0.8, 16), (0, 0, 0.48), (0, 0, 0), r, mat('#f4ecd8', 0.6))
    obj(name + '_fl', sphere_mesh(0.09, 10), (0, 0, 1.0), (0, 0, 0), r, mat('#ffb347', 0.5, emit=12.0), scale=(1, 1, 2.0))
    L = light('POINT', (0, 0, 1.1), 18, (1.0, 0.62, 0.3), 0.15, name=name + '_L'); L.parent = r
    return r, L

def telescope(name, loc, aim_dir):
    r = empty(name, loc); M = mat('#d9d4c7', 0.35, metal=0.3); D_ = mat('#2b2b30', 0.5)
    for k in range(3):
        a = k * 2.094; obj(name + '_leg', cyl_mesh(0.05, 1.7, 8), (0.35 * math.cos(a), 0.35 * math.sin(a), 0.8), (0.22 * math.sin(a), -0.22 * math.cos(a), 0), r, D_)
    head = empty(name + '_h', (0, 0, 1.6), r); q = Vector(aim_dir).normalized().to_track_quat('Z', 'Y'); head.rotation_euler = q.to_euler()
    obj(name + '_tube', cyl_mesh(0.2, 2.0, 18), (0, 0, 0.4), (0, 0, 0), head, M); obj(name + '_lens', cyl_mesh(0.25, 0.25, 18), (0, 0, 1.4), (0, 0, 0), head, D_)
    return r

def black_cat(name, loc, yaw=0.0, s=1.0):
    r = empty(name, loc, None, (0, 0, yaw)); K_ = mat('#101014', 0.6)
    part(name + '_b', (1.3 * s, 0.6 * s, 0.6 * s), (0, 0, 0.45 * s), K_, r, bev=0.18 * s)
    part(name + '_h', (0.62 * s, 0.58 * s, 0.52 * s), (0.75 * s, 0, 0.9 * s), K_, r, bev=0.16 * s)
    for sd in (-1, 1):
        obj(name + '_ear', cone_mesh(0.16 * s, 0.0, 0.32 * s, 4), (0.8 * s, sd * 0.17 * s, 1.27 * s), (0, 0, 0.78), r, K_)
        obj(name + '_eye', sphere_mesh(0.065 * s, 10), (1.07 * s, sd * 0.13 * s, 0.95 * s), (0, 0, 0), r, mat('#d6ff4a', 0.3, emit=9.0), scale=(0.6, 1, 1.25))
        for dx in (-0.4, 0.4): part(name + '_leg', (0.16 * s, 0.16 * s, 0.35 * s), (dx * s, sd * 0.2 * s, 0.15 * s), K_, r, bev=0.05 * s)
    tail = empty(name + '_tl', (-0.62 * s, 0, 0.55 * s), r)
    for k in range(5): part(name + '_t', (0.14 * s, 0.14 * s, 0.32 * s), (-0.06 * k * s, 0, 0.28 * k * s), K_, tail, rot=(0, -0.25 * k, 0), bev=0.05 * s)
    return r
