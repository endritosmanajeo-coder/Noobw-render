# citynight.py — "The Last 3 Words": a snowy city street at night (2026-12-20). Brick apartment blocks with balconies, fire
# escapes, lit/dark windows you can switch one by one, a bakery with a glowing sign, street lamps, a parked car, snow banks,
# Grandpa's 2nd-floor window with a cosy room behind it, a fire in the building across the street, and floating word-counters.
import math, random
import numpy as np
from mathutils import Vector
import bpy
from studio import *
import wardrobe as WD

def brick_mat(c1, c2, scale=1.0):
    m = D.materials.new('brick'); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; Lk = nt.links.new; b = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); br = N.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = scale; br.inputs['Mortar Size'].default_value = 0.012
    br.inputs['Color1'].default_value = (*lin(c1), 1); br.inputs['Color2'].default_value = (*lin(c2), 1); br.inputs['Mortar'].default_value = (*lin('#7d766e'), 1)
    sp = N.new('ShaderNodeSeparateXYZ'); cb = N.new('ShaderNodeCombineXYZ'); Lk(tc.outputs['Object'], sp.inputs[0])
    Lk(sp.outputs['X'], cb.inputs['X']); Lk(sp.outputs['Z'], cb.inputs['Y']); Lk(sp.outputs['Y'], cb.inputs['Z'])
    vs = N.new('ShaderNodeVectorMath'); vs.operation = 'SCALE'; vs.inputs['Scale'].default_value = 1.2; Lk(cb.outputs[0], vs.inputs[0]); Lk(vs.outputs[0], br.inputs['Vector']); Lk(br.outputs['Color'], b.inputs['Base Color'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.35; Lk(br.outputs['Fac'], bp.inputs['Height']); Lk(bp.outputs['Normal'], b.inputs['Normal']); b.inputs['Roughness'].default_value = 0.85
    return m

LIT = None; DARK = None
def window_mats():
    global LIT, DARK
    LIT = mat('#ffcf8a', 0.4, emit=3.2); DARK = mat('#1a2030', 0.15, spec=0.8)
    return LIT, DARK

def apartment(name, x, y, yaw, floors, cols, col1, col2, W, lit_p=0.5, rng=None):
    """brick block, facade at local -y. Each window is its own object so it can be switched on/off: W['wins'][name] = [(obj, floor, col)]"""
    rng = rng or random.Random(1); R = empty(name, (x, y, 0), None, (0, 0, yaw)); w = cols * 3.2 + 1.2; h = floors * 3.6 + 1.0; d = 10
    part(name + '_b', (w, d, h), (0, d / 2, h / 2), brick_mat(col1, col2), R, bev=0.05)
    part(name + '_cor', (w + 0.4, d + 0.4, 0.5), (0, d / 2, h + 0.25), mat('#5b5550', 0.8), R, bev=0.05)
    TR = mat('#e8e2d4', 0.6); wins = []
    for f in range(1, floors):
        for c in range(cols):
            wx = -w / 2 + 1.6 + 0.6 + c * 3.2; wz = 1.0 + f * 3.6 + 1.2
            o = part(f'{name}_w{f}_{c}', (1.5, 0.12, 2.0), (wx, -0.04, wz), LIT if rng.random() < lit_p else DARK, R, bev=0.02)
            part(f'{name}_wf', (1.8, 0.1, 2.3), (wx, 0.0, wz), TR, R, bev=0.02); part(f'{name}_ws', (1.9, 0.5, 0.16), (wx, -0.2, wz - 1.15), TR, R, bev=0.03)
            wins.append((o, f, c))
    for f in range(1, floors):                                                                  # balconies on the middle column
        bz = 1.0 + f * 3.6; bx = -w / 2 + 2.2 + (cols // 2) * 3.2
        part(name + '_bal', (2.6, 1.6, 0.18), (bx, -0.8, bz), mat('#6b6560', 0.7), R, bev=0.03)
        for k in range(7): obj(name + '_br', cyl_mesh(0.04, 1.0, 6), (bx - 1.2 + k * 0.4, -1.55, bz + 0.5), (0, 0, 0), R, mat('#2b2b30', 0.5, metal=0.6))
        part(name + '_brt', (2.6, 0.08, 0.08), (bx, -1.55, bz + 1.0), mat('#2b2b30', 0.5, metal=0.6), R)
    FE = mat('#202226', 0.5, metal=0.7)                                                          # fire escape, zig-zag
    ex = w / 2 - 1.8
    for f in range(1, floors):
        z = 1.0 + f * 3.6
        part(name + '_fe', (2.6, 1.4, 0.1), (ex, -0.75, z), FE, R, bev=0.01)
        for k in range(9): obj(name + '_fer', cyl_mesh(0.025, 1.0, 5), (ex - 1.25 + k * 0.31, -1.42, z + 0.5), (0, 0, 0), R, FE)
        part(name + '_stair', (0.7, 0.1, 4.2), (ex + 0.3 * (1 if f % 2 else -1), -0.75, z - 1.8), FE, R, rot=(0, 0.95 * (1 if f % 2 else -1), 0), bev=0.01)
    W.setdefault('wins', {})[name] = wins; W.setdefault('blocks', {})[name] = dict(root=R, w=w, h=h); return R

def bakery_front(name, x, y, yaw, W):
    R = empty(name, (x, y, 0), None, (0, 0, yaw))
    part(name + '_win', (5.5, 0.12, 2.6), (0, -0.06, 1.8), mat('#ffd9a0', 0.3, emit=2.2), R, bev=0.02)
    part(name + '_awn', (6.4, 1.6, 0.25), (0, -0.8, 3.5), WD.pattern_mat('stripes', '#b8322c', '#f4f1ea', 2.5), R, rot=(0.35, 0, 0), bev=0.03)
    sg = text(name + '_sign', 'BAKERY', (0, -0.2, 4.4), 0.9, mat('#ff6fae', 0.3, emit=7.0), R, extrude=0.05)
    W['signL'] = light('POINT', (x, y - 2.0, 4.3), 120, (1.0, 0.4, 0.7), 1.0, name='signL')
    return R

def street_lamp(name, x, y, W):
    PO = mat('#1f2226', 0.5, metal=0.6)
    obj(name + '_p', cyl_mesh(0.16, 7.0, 10), (x, y, 3.5), (0, 0, 0), None, PO); part(name + '_arm', (1.4, 0.14, 0.14), (x - 0.6 * (1 if x > 0 else -1), y, 7.0), PO, None, bev=0.03)
    obj(name + '_hd', sphere_mesh(0.35, 14), (x - 1.2 * (1 if x > 0 else -1), y, 6.8), (0, 0, 0), None, mat('#ffe2a8', 0.3, emit=6.0))
    W.setdefault('lamps', []).append(light('POINT', (x - 1.2 * (1 if x > 0 else -1), y, 6.4), 300, (1.0, 0.78, 0.5), 0.6, name=name + 'L'))

def car(name, x, y, yaw, col):
    R = empty(name, (x, y, 0), None, (0, 0, yaw)); B = mat(col, 0.3, spec=0.6)
    part(name + '_b', (2.2, 4.6, 1.1), (0, 0, 0.9), B, R, bev=0.25, seg=3); part(name + '_t', (2.0, 2.6, 0.9), (0, 0.3, 1.85), B, R, bev=0.25, seg=3)
    part(name + '_g', (2.02, 2.3, 0.6), (0, 0.3, 1.9), mat('#1a2030', 0.05, spec=1.0), R, bev=0.1)
    for sx in (-1.05, 1.05):
        for sy in (-1.5, 1.5): obj(name + '_wh', cyl_mesh(0.45, 0.4, 16), (sx, sy, 0.45), (0, math.pi / 2, 0), R, mat('#111111', 0.8))
    part(name + '_snow', (2.1, 2.5, 0.25), (0, 0.3, 2.35), mat('#f2f6ff', 0.8), R, bev=0.12)
    return R

def counter(name, parent=None, size=0.55, col='#9ff7ff'):
    """floating word-counter (glowing number), billboarded each frame toward the camera by the shot code"""
    o = text(name, '0', (0, 0, 0), size, mat(col, 0.3, emit=6.0), None, rot=(math.pi / 2, 0, 0), extrude=0.02)
    o.data.align_x = 'CENTER'; o.data.align_y = 'CENTER'; return o

def build_city(rng):
    W = {}; window_mats()
    part('ground', (260, 260, 0.1), (0, 40, -0.1), mat('#1c1d22', 0.9), None, bev=0.0)
    part('road', (14, 160, 0.1), (0, 40, 0.0), mat('#2b2c31', 0.35, spec=0.6), None, bev=0.0)
    for sd in (-1, 1):
        part('walk', (10, 160, 0.3), (sd * 12.0, 40, 0.15), noise_mat('#8d8a86', '#7a7773', 0.8, 0.85, 'walk'), None, bev=0.02)
        part('curb', (0.4, 160, 0.35), (sd * 7.1, 40, 0.18), mat('#a7a39d', 0.8), None, bev=0.05)
        part('snowbank', (1.2, 160, 0.45), (sd * 7.6, 40, 0.3), mat('#eef3ff', 0.85), None, bev=0.3)
    part('snowroad', (14, 160, 0.03), (0, 40, 0.06), mat('#d9e1f0', 0.9, alpha=1.0), None, bev=0.0)
    BR = [('#7a3b2e', '#6b3326'), ('#8a5a44', '#7a4e3a'), ('#5d4a6b', '#4e3d5a'), ('#3f5b6b', '#344c59'), ('#9a6b3f', '#86592f')]
    # left side (Grandpa's building = gL1), right side (the fire = gR1)
    for i, y in enumerate((-14, 6, 26, 46, 66)):
        for sd, nm in ((-1, 'L'), (1, 'R')):
            c1, c2 = BR[(i * 2 + (sd > 0)) % len(BR)]
            apartment(f'g{nm}{i}', sd * 17.0, y, -sd * math.pi / 2, 5, 5, c1, c2, W, 0.45, random.Random(i * 7 + sd))
    bakery_front('bake', -16.9, 30.5, math.pi / 2, W)
    for i, y in enumerate((-4, 16, 36, 56)): street_lamp(f'sl{i}', 8.0 * (1 if i % 2 else -1), y, W)
    car('car1', 5.2, 12, 0.0, '#c0392b'); car('car2', -5.2, 40, math.pi, '#2c6fd6')
    # front doors (ground floor, middle) on every block
    for nm_, b_ in W['blocks'].items():
        R_ = b_['root']; part(nm_ + '_door', (1.6, 0.2, 2.8), (0, -0.05, 1.4), mat('#3a2418', 0.5), R_, bev=0.04)
        part(nm_ + '_dfr', (2.0, 0.15, 3.1), (0, 0.02, 1.5), mat('#e8e2d4', 0.6), R_, bev=0.03)
        part(nm_ + '_step', (2.6, 1.2, 0.3), (0, -0.6, 0.15), mat('#9a958e', 0.8), R_, bev=0.04)
        obj(nm_ + '_dl', sphere_mesh(0.18, 10), (0.0, -0.4, 3.35), (0, 0, 0), R_, mat('#ffe2a8', 0.3, emit=5.0))
    # NOOB'S ROOM behind his 2nd-floor window (block gL1, floor 1, column 2): the window is cut open with a boolean
    W['nwin'] = [o for o, f, c in W['wins']['gL1'] if f == 1 and c == 1][0]
    bpy.context.view_layer.update(); gp = W['nwin'].matrix_world.translation.copy(); W['nwin_pos'] = gp; W['nwin'].hide_render = True
    for o in list(D.objects):
        if o.name.startswith(('gL1_wf', 'gL1_ws')) and o.parent is not None and abs(o.location.x - W['nwin'].location.x) < 0.1 and abs(o.location.z - W['nwin'].location.z) < 1.3 and o.name.startswith('gL1_wf'): o.hide_render = True
    B_ = D.objects['gL1_b']; R1 = W['blocks']['gL1']['root']; lw = W['nwin'].location.copy()
    for k_, (sz, ly) in enumerate((((1.5, 1.2, 2.0), 0.3), ((4.4, 4.2, 3.6), 2.6))):
        cu = part(f'gL1_cut{k_}', sz, (lw.x, ly, lw.z + (0.3 if k_ else 0)), mat('#000000'), R1, bev=0.0); cu.hide_render = True; cu.hide_viewport = True
        md = B_.modifiers.new(f'cut{k_}', 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.object = cu; md.solver = 'EXACT'
    RM = WD.pattern_mat('stripes', '#3d6fb0', '#36639e', 1.2)
    part('nr_back', (0.2, 4.2, 3.6), (gp.x - 4.55, gp.y, gp.z + 0.3), RM, None, bev=0.0)
    for sd in (-1, 1): part('nr_side', (4.3, 0.2, 3.6), (gp.x - 2.5, gp.y + sd * 2.05, gp.z + 0.3), RM, None, bev=0.0)
    part('nr_floor', (4.4, 4.2, 0.2), (gp.x - 2.5, gp.y, gp.z - 1.5), mat('#6b4428', 0.7), None, bev=0.0)
    part('nr_ceil', (4.4, 4.2, 0.2), (gp.x - 2.5, gp.y, gp.z + 2.1), mat('#e8e2d4', 0.8), None, bev=0.0)
    part('nr_poster', (0.05, 1.0, 1.3), (gp.x - 4.4, gp.y + 0.9, gp.z + 0.5), mat('#f2c14e', 0.5), None, bev=0.0)
    part('nr_bed', (2.2, 1.5, 0.6), (gp.x - 3.2, gp.y - 1.1, gp.z - 1.1), WD.pattern_mat('checks', '#c0392b', '#a93226', 2.0), None, bev=0.1)
    W['groomL'] = light('POINT', (gp.x - 2.5, gp.y, gp.z + 1.4), 60, (1.0, 0.8, 0.55), 0.6, name='nroomL')
    # the FIRE: building gR1, windows on floors 1-2, columns 1-3
    W['fire_wins'] = [o for o, f, c in W['wins']['gR1'] if f in (1, 2) and c in (1, 2, 3)]
    W['flames'] = []; FM = [mat(c, 0.5, emit=2.6) for c in ('#ff4a00', '#ff8000', '#d82000')]
    for k, o in enumerate(W['fire_wins']):
        p = o.matrix_world.translation
        for j in range(3): W['flames'].append(obj(f'flame{k}_{j}', cone_mesh(0.45, 0.0, 1.4 + 0.4 * j, 10), (p.x - 0.1, p.y + (j - 1) * 0.45, p.z - 0.6), (0, 0, 0), None, FM[j]))
    W['fireL'] = [light('POINT', (o.matrix_world.translation.x - 1.2, o.matrix_world.translation.y, o.matrix_world.translation.z), 0, (1.0, 0.45, 0.12), 1.2, name='fireL') for o in W['fire_wins'][::2]]
    SMK = D.materials.new('smoke_m'); SMK.use_nodes = True; nt = SMK.node_tree; bb = nt.nodes['Principled BSDF']; tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping'); W['smoke_map'] = mp; nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.2; nz.inputs['Detail'].default_value = 6
    nt.links.new(tc.outputs['UV'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], nz.inputs['Vector'])
    sub = nt.nodes.new('ShaderNodeVectorMath'); sub.operation = 'SUBTRACT'; sub.inputs[1].default_value = (0.5, 0.5, 0); nt.links.new(tc.outputs['UV'], sub.inputs[0])
    ln = nt.nodes.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; nt.links.new(sub.outputs['Vector'], ln.inputs[0])
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.clamp = True; mr.inputs['From Min'].default_value = 0.1; mr.inputs['From Max'].default_value = 0.5; mr.inputs['To Min'].default_value = 1; mr.inputs['To Max'].default_value = 0; nt.links.new(ln.outputs['Value'], mr.inputs['Value'])
    cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = 0.4; cr.color_ramp.elements[1].position = 0.75; nt.links.new(nz.outputs['Fac'], cr.inputs['Fac'])
    m1 = nt.nodes.new('ShaderNodeMath'); m1.operation = 'MULTIPLY'; nt.links.new(cr.outputs['Color'], m1.inputs[0]); nt.links.new(mr.outputs['Result'], m1.inputs[1])
    m2 = nt.nodes.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; m2.inputs[1].default_value = 0.0; W['smoke_a'] = m2.inputs[1]; nt.links.new(m1.outputs[0], m2.inputs[0]); nt.links.new(m2.outputs[0], bb.inputs['Alpha'])
    bb.inputs['Base Color'].default_value = (0.12, 0.11, 0.12, 1); bb.inputs['Roughness'].default_value = 1
    W['smoke'] = []
    for k, o in enumerate(W['fire_wins'][::2]):
        p = o.matrix_world.translation
        W['smoke'].append(obj('smoke', quad_mesh(9, 16), (p.x - 2.0, p.y, p.z + 8), (0, 0, math.pi / 2), None, SMK))
    W['sparks'] = [part('spark', (0.08, 0.08, 0.08), (0, -900, 0), mat('#ffb347', 0.3, emit=14.0), None, bev=0.0) for _ in range(40)]
    W['moonL'] = sun(0.6, 35, 150, (0.6, 0.72, 1.0), 1.0)
    return W
