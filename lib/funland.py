# funland.py — FUNLAND theme park world: gate, Ferris wheel (that becomes a mouth), carousel, rollercoaster,
# candy + prize stands, string lights, speakers, Mr. Grins the mascot, teddy bear. 2026-12-14
import bpy, math, random
from mathutils import Vector
from studio import *
from studio import _MESH

def stripe_mat(h1, h2, scale=6.0, rough=0.45, name='stripes'):
    m = D.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; b = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); wv = N.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'Z' if False else 'X'
    wv.wave_profile = 'SAW'; wv.inputs['Scale'].default_value = scale; nt.links.new(tc.outputs['Object'], wv.inputs['Vector'])
    cr = N.new('ShaderNodeValToRGB'); E = cr.color_ramp.elements; cr.color_ramp.interpolation = 'CONSTANT'; E[0].position = 0.0; E[0].color = (*lin(h1), 1); E[1].position = 0.5; E[1].color = (*lin(h2), 1)
    nt.links.new(wv.outputs['Fac'], cr.inputs['Fac']); nt.links.new(cr.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough; return m
BULB_MATS = {}
def bulb_mat(hexc, e=4.0):
    k = (hexc, e)
    if k not in BULB_MATS: BULB_MATS[k] = mat(hexc, 0.3, emit=e)
    return BULB_MATS[k]
BULBS = []   # (object, base_emission_material) for flicker
def bulb(loc, parent=None, hexc='#ffd27a', r=0.28):
    o = obj('bulb', sphere_mesh(r, 10), loc, (0, 0, 0), parent, bulb_mat(hexc)); BULBS.append(o); return o
def set_bulbs(k):
    for (h, e), m in BULB_MATS.items(): m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = e * k

def grins_face():
    s, c = surf(512, 512)
    for x in (178, 334):        # button eyes with cross stitches
        c.set_source_rgb(0.06, 0.05, 0.07); c.arc(x, 205, 42, 0, 6.29); c.fill(); c.set_source_rgb(0.9, 0.9, 0.95); c.arc(x - 13, 190, 11, 0, 6.29); c.fill()
        c.set_source_rgb(0.75, 0.7, 0.65); c.set_line_width(6)
        for dx, dy in ((-14, -14), (14, -14)): c.move_to(x + dx, 205 + dy); c.line_to(x - dx, 205 - dy); c.stroke()
    c.set_source_rgba(1, 0.4, 0.5, 0.5); c.arc(120, 300, 40, 0, 6.29); c.fill(); c.arc(392, 300, 40, 0, 6.29); c.fill()
    c.move_to(96, 290); c.curve_to(150, 440, 362, 440, 416, 290); c.curve_to(330, 360, 182, 360, 96, 290); c.close_path(); c.set_source_rgb(0.08, 0.04, 0.06); c.fill()
    for i in range(10):         # teeth
        x = 130 + i * 25.5; y0 = 318 + (abs(i - 4.5) ** 1.6); c.move_to(x, y0); c.line_to(x + 12, y0 + 26); c.line_to(x + 24, y0); c.close_path(); c.set_source_rgb(0.98, 0.97, 0.92); c.fill()
    c.set_source_rgb(0.35, 0.25, 0.25); c.set_line_width(4)
    for i in range(14): x = 100 + i * 23; c.move_to(x, 285 + abs(i - 6.5) * 3.2 - 18); c.line_to(x + 6, 285 + abs(i - 6.5) * 3.2 - 6); c.stroke()   # stitches over the grin
    return bimg('grins_face', to_rgba(s))

class Grins:
    """the park mascot: big plush costume, stitched grin, top hat, white gloves"""
    def __init__(s):
        s.root = empty('grins'); s.body = empty('g_body', (0, 0, 3.0), s.root)
        PL = mat('#6c3483', 0.85, 0.1); YL = mat('#f4d03f', 0.85, 0.1); WH = mat('#f8f4ec', 0.8, 0.1); CR = mat('#efe3cf', 0.8, 0.1)
        obj('g_torso', sphere_mesh(1, 24), (0, 0, 2.2), (0, 0, 0), s.body, stripe_mat('#6c3483', '#f4d03f', 3.0, 0.85, 'grins_str'), scale=(2.3, 1.7, 2.4))
        part('g_bow', (1.4, 0.35, 0.6), (0, -1.65, 4.1), mat('#c0392b', 0.5), s.body, bev=0.2)
        s.hip = {}; s.sh = {}
        for sd, nm in ((-1, 'L'), (1, 'R')):
            h = empty('g_hip' + nm, (sd * 1.0, 0, 0.4), s.body); obj('g_leg', sphere_mesh(1, 16), (0, 0, -1.6), (0, 0, 0), h, PL, scale=(0.8, 0.8, 1.9)); obj('g_shoe', sphere_mesh(1, 16), (0, -0.4, -3.3), (0, 0, 0), h, mat('#1c1c22', 0.4), scale=(0.9, 1.4, 0.55)); s.hip[nm] = h
            a = empty('g_sh' + nm, (sd * 2.1, 0, 3.6), s.body); obj('g_arm', sphere_mesh(1, 16), (0, 0, -1.4), (0, 0, 0), a, PL, scale=(0.6, 0.6, 1.7)); obj('g_glove', sphere_mesh(1, 16), (0, 0, -3.1), (0, 0, 0), a, WH, scale=(0.85, 0.75, 0.85)); s.sh[nm] = a
        s.neck = empty('g_neck', (0, 0, 4.4), s.body)
        s.hmat, s.ftex = head_mat('#efe3cf', 'grins'); s.ftex.image = grins_face()
        obj('g_head', cyl_mesh(HEAD_R, 1.2, 48, 0.22), (0, 0, 1.6), (0, 0, 0), s.neck, s.hmat, scale=(2.7, 2.7, 2.6))
        HT = mat('#141418', 0.4); part('g_brim', (3.4, 3.4, 0.2), (0, 0, 3.2), HT, s.neck, bev=0.08); part('g_crown', (2.1, 2.1, 2.2), (0, 0, 4.3), HT, s.neck, bev=0.12)
        part('g_band', (2.14, 2.14, 0.4), (0, 0, 3.55), mat('#c0392b', 0.5), s.neck, bev=0.05)
    def place(s, x, y, yaw=0.0, scale=1.0, z=0.0): s.root.location = (x, y, z); s.root.rotation_euler = (0, 0, yaw); s.root.scale = (scale,) * 3
    def pose(s, wave=0.0, tilt=0.0, yaw=0.0, up=0.0, walk=None, lean=0.0, armL=0.0):
        w = 0.0 if walk is None else math.sin(walk)
        s.sh['R'].rotation_euler = (-wave * 2.6 - w * 0.4, -0.35 * wave - 0.25 * math.sin(wave * 9) * (wave > 0.5), 0); s.sh['L'].rotation_euler = (w * 0.4 - armL, 0.15, 0)
        s.hip['L'].rotation_euler = (-w * 0.45, 0, 0); s.hip['R'].rotation_euler = (w * 0.45, 0, 0)
        s.neck.rotation_euler = (-up, tilt, yaw); s.body.rotation_euler = (lean, 0, 0); s.body.location = (0, 0, 3.0 + abs(math.cos(walk or 0)) * 0.2 * (walk is not None))

class Teddy:
    def __init__(s):
        s.root = empty('teddy'); F = mat('#a0663a', 0.95, 0.05); FL = mat('#d9a873', 0.95, 0.05); BK = mat('#141414', 0.3)
        obj('t_body', sphere_mesh(1, 20), (0, 0, 2.0), (0, 0, 0), s.root, F, scale=(1.8, 1.5, 2.0)); obj('t_belly', sphere_mesh(1, 16), (0, -0.9, 1.9), (0, 0, 0), s.root, FL, scale=(1.1, 0.8, 1.3))
        s.head = empty('t_headp', (0, 0, 4.4), s.root); obj('t_head', sphere_mesh(1, 20), (0, 0, 0), (0, 0, 0), s.head, F, scale=(1.5, 1.35, 1.35))
        for sd in (-1, 1):
            obj('t_ear', sphere_mesh(1, 12), (sd * 1.15, 0.1, 1.05), (0, 0, 0), s.head, F, scale=(0.55, 0.3, 0.55)); obj('t_eye', sphere_mesh(1, 12), (sd * 0.5, -1.22, 0.25), (0, 0, 0), s.head, BK, scale=(0.2, 0.1, 0.2))
            obj('t_arm', sphere_mesh(1, 12), (sd * 1.7, -0.2, 2.4), (0, sd * 0.4, 0), s.root, F, scale=(0.55, 0.55, 1.2)); obj('t_leg', sphere_mesh(1, 12), (sd * 0.9, -0.6, 0.55), (0, 0, 0), s.root, F, scale=(0.65, 0.9, 0.55))
        obj('t_snout', sphere_mesh(1, 12), (0, -1.25, -0.25), (0, 0, 0), s.head, FL, scale=(0.55, 0.35, 0.4)); obj('t_nose', sphere_mesh(1, 10), (0, -1.55, -0.12), (0, 0, 0), s.head, BK, scale=(0.18, 0.1, 0.13))
        s.shades = empty('t_shades', (0, -1.4, 0.3), s.head); G = mat('#d4ac0d', 0.25, 0.6, metal=0.9)
        for sd in (-1, 1): part('t_lens', (0.75, 0.12, 0.42), (sd * 0.5, 0, 0), mat('#0b0b0f', 0.1, 0.8), s.shades, bev=0.12)
        part('t_bridge', (0.3, 0.1, 0.08), (0, 0, 0.1), G, s.shades, bev=0.02); s.chain = obj('t_chain', torus_mesh(0.9, 0.08), (0, -1.2, 3.3), (1.2, 0, 0), s.root, G)
    def place(s, x, y, z=0.0, yaw=0.0, scale=1.0): s.root.location = (x, y, z); s.root.rotation_euler = (0, 0, yaw); s.root.scale = (scale,) * 3
    def gear(s, on): s.shades.scale = (1, 1, 1) if on else (0, 0, 0); s.chain.scale = (1, 1, 1) if on else (0, 0, 0)

def throat_mat():
    m = D.materials.new('throat'); m.use_nodes = True; nt = m.node_tree; N_ = nt.nodes; b = N_['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.02, 0, 0.005, 1); b.inputs['Roughness'].default_value = 0.6
    tc = N_.new('ShaderNodeTexCoord'); mp = N_.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / 19.4, 1 / 19.4, 1 / 19.4)
    gr = N_.new('ShaderNodeTexGradient'); gr.gradient_type = 'SPHERICAL'; cr = N_.new('ShaderNodeValToRGB'); E = cr.color_ramp.elements
    E[0].position = 0.0; E[0].color = (0.05, 0.0, 0.01, 1); E[1].position = 1.0; E[1].color = (0, 0, 0, 1)
    e = E.new(0.22); e.color = (0.9, 0.06, 0.05, 1); e = E.new(0.55); e.color = (0.3, 0.0, 0.02, 1); e = E.new(0.8); e.color = (0.04, 0, 0.005, 1)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], gr.inputs['Vector']); nt.links.new(gr.outputs['Fac'], cr.inputs['Fac'])
    nt.links.new(cr.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 0.0
    return m
def build_funland(rng):
    W = {}
    G = noise_mat('#4f9a3c', '#62ae49', 0.05, 0.85, 'f_grass'); obj('ground', box_mesh(900, 900, 1, 0, 0), (0, 100, -0.5), (0, 0, 0), None, G)
    PV = D.materials.new('paving'); PV.use_nodes = True; nt = PV.node_tree; N = nt.nodes; b = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); br = N.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = 0.35; nt.links.new(tc.outputs['Object'], br.inputs['Vector'])
    br.inputs['Color1'].default_value = (*lin('#d98c6c'), 1); br.inputs['Color2'].default_value = (*lin('#c7795a'), 1); br.inputs['Mortar'].default_value = (*lin('#9b5d46'), 1)
    nt.links.new(br.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.8
    obj('path', box_mesh(16, 200, 0.2, 0, 0), (0, 70, 0.1), (0, 0, 0), None, PV); obj('plaza', box_mesh(80, 50, 0.21, 0, 0), (0, 60, 0.1), (0, 0, 0), None, PV)
    # --- entrance gate
    gate = empty('gate', (0, 0, 0)); W['gate'] = gate; RW = stripe_mat('#e74c3c', '#f8f8f8', 2.2, 0.5, 'gate_str'); GO = mat('#f4d03f', 0.35, 0.5, metal=0.4)
    for sd in (-1, 1):
        obj('gpillar', cyl_mesh(1.3, 15, 24, 0.1), (sd * 9, 0, 7.5), (0, 0, 0), gate, RW); obj('gtop', sphere_mesh(1.6, 18), (sd * 9, 0, 15.8), (0, 0, 0), gate, GO)
    obj('garch', torus_mesh(9, 0.9), (0, 0, 14), (math.pi / 2, 0, 0), gate, mat('#8e44ad', 0.45)).scale = (1, 0.45, 1)
    part('gsign', (16, 1.2, 3.4), (0, -0.4, 17.6), mat('#2c3e50', 0.5), gate, bev=0.4)
    for i, ch in enumerate('FUNLAND'): text('gl', ch, (-6.3 + i * 2.1, -1.1, 17.4), 2.6, mat(['#f1c40f', '#e74c3c', '#2ecc71', '#3498db', '#e67e22', '#9b59b6', '#f1c40f'][i], 0.3, emit=1.2), gate, extrude=0.25)
    for i in range(22): a = math.pi * i / 21; bulb((math.cos(a) * 9, -0.7, 14 + math.sin(a) * 4.2), gate, ['#ffd27a', '#ff6b6b', '#7fd8ff'][i % 3])
    wall = empty('gatewall', (0, 0, -900)); W['wall'] = wall
    for i in range(9): part('tent', (2.4, 1, 18), (-9.6 + i * 2.4, 0.2, 9), stripe_mat('#5b2c6f', '#1c1c22', 1.0, 0.6, 'wall_str') if i == 0 else D.materials['wall_str'], wall, bev=0.3)
    fence = stripe_mat('#e74c3c', '#f8f8f8', 1.0, 0.5, 'fence_str')
    for sd in (-1, 1): obj('fence', box_mesh(60, 0.8, 4.5, 0.1, 1), (sd * 40, 0.5, 2.25), (0, 0, 0), None, fence)
    # --- Ferris wheel (hub faces -y), with a hidden "mouth" layer
    FW = empty('ferris', (0, 125, 0)); W['ferris'] = FW; ST = mat('#ecf0f1', 0.35, 0.5, metal=0.6)
    for sd in (-1, 1):
        for dy in (-3, 3): obj('fleg', cyl_mesh(0.6, 30, 12), (sd * 7, dy, 13), (math.atan2(dy * 0, 1) * 0, sd * 0.24, 0), FW, ST)
    wheel = empty('wheel', (0, 0, 27), FW); W['wheel'] = wheel; R = 20
    obj('rim', torus_mesh(R, 0.45), (0, 0, 0), (math.pi / 2, 0, 0), wheel, ST); obj('rim2', torus_mesh(R * 0.55, 0.3), (0, 0, 0), (math.pi / 2, 0, 0), wheel, ST)
    hub = obj('hub', cyl_mesh(2.2, 2.0, 32, 0.3), (0, 0, 0), (math.pi / 2, 0, 0), wheel, mat('#e74c3c', 0.4)); W['hub'] = hub
    W['cabins'] = []; CC = ['#e74c3c', '#f1c40f', '#3498db', '#2ecc71', '#9b59b6', '#e67e22']
    for i in range(12):
        a = i / 12 * 6.283; part('spoke', (0.35, 0.35, R), (math.sin(a) * R / 2, 0, math.cos(a) * R / 2), ST, wheel, rot=(0, a, 0), bev=0.05)
        cp = empty('cabp', (math.sin(a) * R, 0, math.cos(a) * R), wheel); cab = empty('cab', (0, 0, 0), cp)
        part('cabin', (3.6, 3.0, 2.6), (0, 0, -2.6), mat(CC[i % 6], 0.4), cab, bev=0.35); part('cabroof', (4.0, 3.4, 0.4), (0, 0, -1.0), mat('#f8f8f8', 0.4), cab, bev=0.15)
        W['cabins'].append(cp)
        for j in range(3): bulb((math.sin(a + j * 0.17) * R, -0.5, math.cos(a + j * 0.17) * R), wheel, CC[(i + j) % 6], 0.35)
    mouth = empty('mouth', (0, 0, 0), wheel); W['mouth'] = mouth; TH = mat('#efe6c8', 0.3, 0.4)
    W['teeth'] = []
    for i in range(26):
        a = i / 26 * 6.283; W['teeth'].append(obj('tooth', cone_mesh(1.4, 0.05, 6.0, 8), (math.sin(a) * (R - 2.8), -0.6, math.cos(a) * (R - 2.8)), (0, a + math.pi, 0), mouth, TH))
    for i in range(18):
        a = (i + 0.5) / 18 * 6.283; W['teeth'].append(obj('tooth2', cone_mesh(0.9, 0.04, 3.8, 8), (math.sin(a) * (R * 0.55 - 1.6), -0.4, math.cos(a) * (R * 0.55 - 1.6)), (0, a + math.pi, 0), mouth, TH))
    W['gums'] = obj('gums', torus_mesh(R - 0.6, 1.4), (0, 0.3, 0), (math.pi / 2, 0, 0), mouth, mat('#6e0f1e', 0.45, 0.4))
    W['throat'] = obj('throat', cyl_mesh(R * 0.97, 0.3, 64), (0, 1.5, 0), (math.pi / 2, 0, 0), wheel, throat_mat()); W['throatm'] = W['throat'].material_slots[0].material
    W['eyes'] = []; BT = mat('#ece4d4', 0.45, 0.3, emit=0.3); HL = mat('#141414', 0.6); TRD = mat('#b0182a', 0.5, emit=0.8)
    for sd in (-1, 1):
        ep = empty('skyeye', (sd * 12.5, 128, 59)); obj('btn', cyl_mesh(6.0, 1.4, 48, 0.5), (0, 0, 0), (math.pi / 2, 0, 0), ep, BT); obj('btnrim', torus_mesh(5.5, 0.45), (0, -0.75, 0), (math.pi / 2, 0, 0), ep, mat('#cfc4ae', 0.4, emit=0.2))
        for hx, hz2 in ((-1.6, 1.6), (1.6, 1.6), (-1.6, -1.6), (1.6, -1.6)): obj('bhole', cyl_mesh(0.75, 0.3, 16), (hx, -0.75, hz2), (math.pi / 2, 0, 0), ep, HL)
        for r in (0.785, -0.785): part('bthread', (0.6, 0.3, 5.8), (0, -0.95, 0), TRD, ep, rot=(0, r, 0), bev=0.12)
        ep.scale = (0, 0, 0); W['eyes'].append(ep)
    # --- carousel
    CA = empty('carousel', (18, 40, 0)); W['carousel'] = CA
    obj('cbase', cyl_mesh(9, 1.0, 48, 0.2), (0, 0, 0.5), (0, 0, 0), CA, mat('#7d2a3c', 0.45)); obj('ctrim', torus_mesh(9.05, 0.28), (0, 0, 1.0), (0, 0, 0), CA, GO); spin = empty('cspin', (0, 0, 0), CA); W['cspin'] = spin
    obj('cpole', cyl_mesh(0.7, 11, 16), (0, 0, 6), (0, 0, 0), spin, GO); obj('croof', cone_mesh(10.5, 0.5, 4.5, 24), (0, 0, 13.2), (0, 0, 0), spin, stripe_mat('#e74c3c', '#f8f8f8', 1.4, 0.5, 'roof_str'))
    W['horses'] = []; HEYE = D.materials.new('horse_eye'); HEYE.use_nodes = True; W['heye'] = HEYE.node_tree.nodes['Principled BSDF']; W['heye'].inputs['Base Color'].default_value = (0.01, 0.01, 0.01, 1); W['heye'].inputs['Emission Color'].default_value = (1, 0.04, 0.02, 1); W['heye'].inputs['Emission Strength'].default_value = 0
    for i in range(8):
        a = i / 8 * 6.283; hp = empty('hpole', (math.sin(a) * 6.5, math.cos(a) * 6.5, 0), spin, (0, 0, -a)); obj('hp', cyl_mesh(0.12, 10, 8), (0, 0, 6), (0, 0, 0), hp, GO)
        hz = empty('horse', (0, 0, 3.6), hp); HM = mat(['#f8f8f8', '#e8c27a', '#a0522d', '#f5b7b1'][i % 4], 0.45); MN = mat(['#f1c40f', '#8e44ad', '#2c3e50', '#e84393'][i % 4], 0.4)
        part('hb', (1.1, 2.7, 1.15), (0, 0, 0), HM, hz, bev=0.45); part('hn', (0.8, 0.9, 1.7), (0, -1.15, 0.95), HM, hz, rot=(0.45, 0, 0), bev=0.3)
        part('hh', (0.78, 1.45, 0.72), (0, -1.75, 1.75), HM, hz, rot=(0.25, 0, 0), bev=0.28); part('hmane', (0.3, 0.5, 1.9), (0, -0.85, 1.25), MN, hz, rot=(0.45, 0, 0), bev=0.12)
        part('htail', (0.35, 0.4, 1.5), (0, 1.5, 0.1), MN, hz, rot=(-0.7, 0, 0), bev=0.12); part('hsad', (1.18, 1.0, 0.3), (0, 0.15, 0.6), mat('#c0392b', 0.4), hz, bev=0.1)
        for ex in (-0.4, 0.4): obj('heye', sphere_mesh(0.12, 10), (ex, -2.0, 1.95), (0, 0, 0), hz, HEYE)
        for ex in (-0.22, 0.22): obj('hear', cone_mesh(0.15, 0.02, 0.45, 6), (ex, -1.3, 2.25), (0, 0, 0), hz, HM)
        for lx, ly, rx in ((-0.35, -0.95, -0.55), (0.35, -0.95, -0.2), (-0.35, 0.95, 0.5), (0.35, 0.95, 0.2)): part('hl', (0.3, 0.3, 1.35), (lx, ly, -0.85), HM, hz, rot=(rx, 0, 0), bev=0.1)
        W['horses'].append((hz, hp))
    for i in range(24): a = i / 24 * 6.283; bulb((math.sin(a) * 10.3, math.cos(a) * 10.3, 11.1), spin, ['#ffd27a', '#ff6b6b'][i % 2])
    # --- rollercoaster along the left side
    W['coaster_pts'] = []; RL = mat('#e74c3c', 0.35, 0.5, metal=0.5); SP = mat('#ecf0f1', 0.4, 0.3, metal=0.4)
    def track_z(y): return 2.2 + 9 * max(0, math.sin((y - 10) / 95 * math.pi)) ** 0.6 + 6 * math.sin((y - 10) / 14) ** 2 * (y > 70)
    prev = None
    for k in range(0, 61):
        y = 10 + k * 1.6; z = track_z(y); p = Vector((-32, y, z)); W['coaster_pts'].append(p)
        if prev is not None:
            d = p - prev; c = (p + prev) / 2
            for sx in (-0.9, 0.9): obj('rail', box_mesh(0.3, d.length + 0.05, 0.3, 0.05, 1), (c.x + sx, c.y, c.z), (math.atan2(d.z, d.y), 0, 0), None, RL)
        if k % 3 == 0: obj('sup', box_mesh(0.4, 0.4, z, 0.05, 1), (-32, y, z / 2), (0, 0, 0), None, SP)
        prev = p
    car = empty('car', (0, 0, -900)); W['car'] = car
    part('carbody', (2.6, 4.2, 1.6), (0, 0, 0.8), mat('#f1c40f', 0.35), car, bev=0.4); part('carseat', (2.2, 1.4, 1.2), (0, 0.6, 1.7), mat('#c0392b', 0.5), car, bev=0.2)
    # --- candy stand + prize stand
    for nm, (x, y), c1, c2 in (('candy', (-15, 22), '#ff79c6', '#f8f8f8'), ('prize', (15, 68), '#3498db', '#f8f8f8')):
        st = empty(nm, (x, y, 0)); W[nm] = st; part('booth', (8, 5, 4), (0, 0, 2), mat('#8e5b34', 0.6), st, bev=0.2)
        for sd in (-1, 1): part('bpost', (0.4, 0.4, 8), (sd * 3.8, -2.3, 4), mat('#f8f8f8', 0.4), st, bev=0.05)
        part('awning', (9, 5.5, 0.4), (0, -0.5, 8.2), stripe_mat(c1, c2, 1.8, 0.5, nm + '_aw'), st, rot=(-0.25, 0, 0), bev=0.1)
    for i in range(6): obj('cotton', sphere_mesh(0.7, 14), (-17.5 + i, 19.8, 4.6), (0, 0, 0), None, mat(['#ff9ff3', '#a29bfe', '#74b9ff'][i % 3], 0.95))
    # --- lamp posts + string lights + speakers along the path
    LP = mat('#2c3e50', 0.4, 0.4)
    posts = []
    for y in range(8, 118, 18):
        for sd in (-1, 1): p = (sd * 8.5, y, 0); obj('lpost', cyl_mesh(0.3, 9, 10), (p[0], p[1], 4.5), (0, 0, 0), None, LP); bulb((p[0], p[1], 9.3), None, '#fff0c0', 0.45); posts.append(p)
    for i in range(len(posts) - 2):
        a, b_ = Vector(posts[i]) + Vector((0, 0, 9)), Vector(posts[i + 2]) + Vector((0, 0, 9))
        for j in range(1, 7): t = j / 7; q = a.lerp(b_, t); q.z -= math.sin(t * math.pi) * 1.4; bulb(tuple(q), None, ['#ff6b6b', '#ffd27a', '#7fd8ff', '#9bff8a'][j % 4], 0.2)
    W['speakers'] = []
    for (x, y) in ((-8.5, 26), (8.5, 98)):
        spk = empty('speaker', (x, y, 0)); obj('spole', cyl_mesh(0.25, 12, 8), (0, 0, 6), (0, 0, 0), spk, LP)
        obj('horn', cone_mesh(1.3, 0.35, 2.0, 16), (0.0, -0.6, 11.6), (1.25, 0, 0), spk, mat('#bdc3c7', 0.3, 0.5, metal=0.7)); W['speakers'].append(spk)
    for k in range(14): obj('balloon', sphere_mesh(0.9, 16), (rng.uniform(-30, 30), rng.uniform(5, 110), rng.uniform(12, 26)), (0, 0, 0), None, mat(['#e74c3c', '#f1c40f', '#3498db', '#2ecc71', '#e84393'][k % 5], 0.22, 0.5), scale=(1, 1, 1.2))
    for k in range(8): obj('tree', sphere_mesh(1, 14), (rng.choice((-1, 1)) * rng.uniform(45, 70), rng.uniform(-10, 150), 6), (0, 0, 0), None, mat('#2f8a3b', 0.85), scale=(6, 6, 7))
    return W
