# mailtown.py — "The mail comes from tomorrow": a pastel timber-frame village in the snow (dawn and night),
# Noob's house with a REAL front door (brass mail slot with a flap, peephole, a glowing gap under it), the hall
# inside (wallpaper, stairs, clock, writing desk, side window), footprints that stop at the door, a red mitten,
# handwritten letters that write themselves, the void of letters inside the Mailman's head, and THE MAILMAN:
# very tall, long navy coat, satchel of letters, and instead of a face a green iron letterbox whose brass
# flap is his mouth. 2026-12-15
import bpy, math, random
from mathutils import Vector
from studio import *
from funland import bulb_mat
from snowtown import snow_mat, paper_mat, _n, pine
from bellstreet import plank_mat

HAND = '/home/claude/assets/fonts/IndieFlower-Regular.ttf'; HAND2 = '/home/claude/assets/fonts/PatrickHand-Regular.ttf'
_FONTS = {}
def font(path):
    if path not in _FONTS: _FONTS[path] = D.fonts.load(path)
    return _FONTS[path]
def htext(name, s, loc, size, m, parent=None, rot=(math.pi / 2, 0, 0), path=HAND, align='LEFT', extrude=0.0, spacing=1.0):
    cu = D.curves.new(name, 'FONT'); cu.body = s; cu.align_x = align; cu.align_y = 'TOP'; cu.size = size; cu.extrude = extrude
    cu.font = font(path); cu.space_line = spacing
    if m is not None: cu.materials.append(m)
    o = D.objects.new(name, cu); bpy.context.scene.collection.objects.link(o)
    if parent is not None: o.parent = parent
    o.location = loc; o.rotation_euler = rot; return o

def tri_prism(name, w, h, d, loc, m, parent=None, rot=(0, 0, 0)):
    """gable triangle: base w along x, apex h up (z), depth d along y"""
    me = D.meshes.new(name); hw = w / 2; hd = d / 2
    v = [(-hw, -hd, 0), (hw, -hd, 0), (0, -hd, h), (-hw, hd, 0), (hw, hd, 0), (0, hd, h)]
    f = [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)]
    me.from_pydata(v, [], f); me.update(); return obj(name, me, loc, rot, parent, m)

def shared(name, me, loc, rot, m, parent=None, scale=(1, 1, 1)):
    o = D.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if m is not None and not me.materials: me.materials.append(m)
    if parent is not None: o.parent = parent
    o.location = loc; o.rotation_euler = rot; o.scale = scale; return o

def glass_mat(tint=(0.75, 0.85, 1.0)):
    m = D.materials.new('winglass'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); out = nt.nodes.new('ShaderNodeOutputMaterial')
    tr = _n(nt, 'ShaderNodeBsdfTransparent'); tr.inputs['Color'].default_value = (*tint, 1)
    gl = _n(nt, 'ShaderNodeBsdfPrincipled'); gl.inputs['Base Color'].default_value = (0.6, 0.7, 0.8, 1); gl.inputs['Roughness'].default_value = 0.05
    mx = _n(nt, 'ShaderNodeMixShader'); mx.inputs['Fac'].default_value = 0.18
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(gl.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs['Surface']); return m

def win_mat():
    """one shared window-glow material; set W['winmat'] emission per mood"""
    m = D.materials.new('winglow'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.05, 0.07, 0.1, 1); b.inputs['Roughness'].default_value = 0.08
    b.inputs['Emission Color'].default_value = (1.0, 0.72, 0.38, 1); b.inputs['Emission Strength'].default_value = 0.0; return m

def set_windows(W, e):
    W['winmat'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = e

INK = None
def ink():
    global INK
    if INK is None: INK = mat('#1b2552', 0.55)
    return INK

def letter(name, body, loc, rot, parent=None, size=(3.0, 2.1), ts=0.27, date='Dec 27', lined=False):
    """a sheet of paper with handwriting; returns (root, text_obj)"""
    r = empty(name, loc, parent, rot); PM = paper_mat('#f4ecd6', '#bcc9da', 'stripes', 7.0, name + '_pm') if lined else mat('#f4ecd6', 0.8)
    part(name + '_p', (size[0], 0.015, size[1]), (0, 0, 0), PM, r, bev=0.004)
    t = htext(name + '_t', body, (-size[0] / 2 + 0.25, -0.02, size[1] / 2 - 0.42), ts, ink(), r)
    if date: htext(name + '_d', date, (size[0] / 2 - 0.25, -0.02, size[1] / 2 - 0.12), ts * 0.8, ink(), r, align='RIGHT')
    return r, t

def envelope(name, loc, rot, parent=None, to='To: Noob', date='DEC 27'):
    r = empty(name, loc, parent, rot); EM = mat('#efe2c4', 0.85); RD = mat('#b3261e', 0.6)
    part(name + '_e', (2.6, 0.03, 1.6), (0, 0, 0), EM, r, bev=0.01)
    for sg in (-1, 1): part(name + '_fl', (1.55, 0.01, 0.03), (sg * 0.62, -0.02, 0.38), mat('#d9c9a4', 0.8), r, rot=(0, sg * 0.55, 0))
    htext(name + '_to', to, (-0.2, -0.03, -0.05), 0.3, ink(), r)
    part(name + '_st', (0.42, 0.012, 0.5), (1.0, -0.025, 0.45), mat('#2e7d5b', 0.6), r, bev=0.01)
    obj(name + '_pm', torus_mesh(0.36, 0.025), (0.55, -0.03, 0.42), (math.pi / 2, 0, 0), r, RD)
    text(name + '_pd', date, (0.55, -0.032, 0.42), 0.13, RD, r, extrude=0.0)
    text(name + '_pt', 'TOMORROW', (0.55, -0.032, 0.6), 0.075, RD, r, extrude=0.0)
    return r

class Mailman:
    def __init__(s):
        NV = mat('#24324f', 0.7); NV2 = mat('#1a2440', 0.75); BR = mat('#c79b45', 0.3, metal=1.0); GL = mat('#d9d6cc', 0.7); BK = mat('#141414', 0.55)
        GR = mat('#2f4a3a', 0.45, metal=0.5); LE = mat('#6b3f22', 0.65); PAP = mat('#f1e7cf', 0.8)
        s.root = empty('mailman'); s.hip = empty('mm_hip', (0, 0, 6.2), s.root); s.chest = empty('mm_chest', (0, 0, 0), s.hip)
        part('mm_torso', (2.0, 1.15, 3.8), (0, 0, 1.9), NV, s.chest, bev=0.25)
        part('mm_skirt', (2.3, 1.3, 3.6), (0, 0, -1.6), NV, s.chest, bev=0.25)                      # long coat to the knees
        for x in (-0.38, 0.38):
            for z in (0.7, 1.5, 2.3, 3.1): obj('mm_btn', sphere_mesh(0.1, 10), (x, -0.6, z), (0, 0, 0), s.chest, BR)
        part('mm_belt', (2.06, 1.2, 0.3), (0, 0, 0.3), BK, s.chest, bev=0.05); part('mm_buckle', (0.4, 0.06, 0.32), (0, -0.62, 0.3), BR, s.chest, bev=0.02)
        part('mm_strap', (0.25, 1.22, 4.8), (0, 0, 1.6), LE, s.chest, rot=(0, 0.62, 0), bev=0.04)
        bag = empty('mm_bag', (1.3, -0.2, -0.4), s.chest, (0, 0, 0.1)); part('mm_bagb', (1.0, 1.7, 1.4), (0, 0, 0), LE, bag, bev=0.12)
        for k in range(6): part('mm_bl', (0.06, 1.1, 0.75), (-0.32 + k * 0.12, 0, 0.75 + 0.12 * math.sin(k * 2.1)), PAP, bag, rot=(0, 0.1 * math.sin(k), 0.15 * math.cos(k)), bev=0.01)
        s.leg = {}
        for side, x in (('L', -0.5), ('R', 0.5)):
            l = empty('mm_leg' + side, (x, 0, 0), s.hip); part('mm_legm', (0.6, 0.65, 6.0), (0, 0, -3.0), NV2, l, bev=0.1)
            part('mm_boot', (0.75, 1.3, 0.55), (0, -0.25, -5.95), BK, l, bev=0.12); s.leg[side] = l
        s.sh = {}; s.el = {}; s.hand = {}
        for side, x in (('L', -1.2), ('R', 1.2)):
            sh = empty('mm_sh' + side, (x, 0, 3.5), s.chest); part('mm_ua', (0.5, 0.55, 3.0), (0, 0, -1.5), NV, sh, bev=0.12)
            el = empty('mm_el' + side, (0, 0, -3.0), sh); part('mm_fa', (0.45, 0.5, 2.8), (0, 0, -1.4), NV, el, bev=0.12)
            part('mm_cuff', (0.52, 0.56, 0.3), (0, 0, -2.7), BR, el, bev=0.05)
            hd = empty('mm_hand' + side, (0, 0, -3.0), el); part('mm_palm', (0.5, 0.32, 0.65), (0, 0, -0.25), GL, hd, bev=0.12)
            for f in range(4): part('mm_fg', (0.11, 0.11, 1.05), ((f - 1.5) * 0.13, 0, -1.0), GL, hd, rot=(0, (f - 1.5) * 0.05, 0), bev=0.04)
            s.sh[side] = sh; s.el[side] = el; s.hand[side] = hd
        part('mm_collar', (1.5, 1.2, 0.5), (0, 0, 3.9), NV2, s.chest, bev=0.15)
        s.neck = empty('mm_neck', (0, 0, 3.9), s.chest); obj('mm_neckm', cyl_mesh(0.28, 1.6, 12), (0, 0, 0.8), (0, 0, 0), s.neck, GL)
        s.head = empty('mm_head', (0, 0, 1.6), s.neck)
        part('mm_box', (2.3, 1.7, 2.4), (0, 0, 1.2), GR, s.head, bev=0.12)                             # the iron letterbox head
        obj('mm_dome', cyl_mesh(1.15, 1.7, 32), (0, 0, 2.4), (math.pi / 2, 0, 0), s.head, GR)
        part('mm_plate', (1.9, 0.08, 0.95), (0, -0.86, 1.35), BR, s.head, bev=0.03)
        part('mm_slot', (1.36, 0.3, 0.3), (0, -0.82, 1.3), mat('#030303', 0.9), s.head, bev=0.01)
        text('mm_word', 'LETTERS', (0, -0.91, 1.68), 0.2, mat('#3a2a12', 0.5), s.head, extrude=0.004)
        for x in (-0.82, 0.82): obj('mm_rivet', sphere_mesh(0.06, 8), (x, -0.9, 1.0), (0, 0, 0), s.head, BR)
        s.flapj = empty('mm_flapj', (0, -0.93, 1.47), s.head); part('mm_flap', (1.44, 0.06, 0.36), (0, -0.02, -0.18), BR, s.flapj, bev=0.02)
        obj('mm_knob', sphere_mesh(0.06, 8), (0, -0.08, -0.3), (0, 0, 0), s.flapj, BR)
        EY = mat('#e9f6ff', 0.2, emit=8.0); s.eyes = [obj('mm_eye', sphere_mesh(0.055, 8), (x, -0.62, 1.3), (0, 0, 0), s.head, EY) for x in (-0.25, 0.25)]
        for k in range(5): part('mm_in', (1.1, 0.02, 0.2), (0.05 * math.sin(k), -0.55 + 0.06 * k, 1.27), PAP, s.head, rot=(0.25, 0, 0.05 * k), bev=0.003)
        cap = empty('mm_cap', (0, 0, 3.4), s.head, (0.08, 0, 0)); obj('mm_capc', cyl_mesh(1.3, 0.8, 32, 0.08), (0, 0, 0.35), (0, 0, 0), cap, NV)
        part('mm_peak', (1.9, 1.0, 0.1), (0, -1.2, -0.02), BK, cap, rot=(-0.15, 0, 0), bev=0.04); obj('mm_capb', cyl_mesh(1.32, 0.2, 32), (0, 0, 0.05), (0, 0, 0), cap, BK)
        bd = empty('mm_badge', (0, -1.28, 0.42), cap); part('mm_bdg', (0.55, 0.06, 0.38), (0, 0, 0), BR, bd, bev=0.02)
        for sg in (-1, 1): part('mm_bv', (0.33, 0.03, 0.05), (sg * 0.13, -0.035, 0.06), mat('#5a4220', 0.5), bd, rot=(0, sg * 0.55, 0))
        s.eyes_on(False); s.hide()
    def place(s, x, y, z=0.0, yaw=0.0, scale=0.72): s.root.location = (x, y, z); s.root.rotation_euler = (0, 0, yaw); s.root.scale = (scale,) * 3
    def pose(s, lean=0.0, hup=0.0, tilt=0.0, hyaw=0.0, armL=(0.05, 0.08, 0.15), armR=(0.05, 0.08, 0.15), legL=0.0, legR=0.0, flap=0.0, side=0.0):
        s.chest.rotation_euler = (lean, side, 0); s.neck.rotation_euler = (-hup, tilt, hyaw)
        for k, (a, o, e) in (('L', armL), ('R', armR)): sg = -1 if k == 'L' else 1; s.sh[k].rotation_euler = (a, sg * o, 0); s.el[k].rotation_euler = (e, 0, 0)
        s.leg['L'].rotation_euler = (legL, 0, 0); s.leg['R'].rotation_euler = (legR, 0, 0); s.flapj.rotation_euler = (-1.25 * clamp(flap), 0, 0)
    def walk(s, ph, amp=1.0, **kw):
        w = math.sin(ph); s.pose(legL=0.38 * w * amp, legR=-0.38 * w * amp, armL=(-0.25 * w * amp, 0.08, 0.2), armR=(0.25 * w * amp, 0.08, 0.2), **kw)
        s.hip.location.z = 6.2 + 0.12 * abs(math.cos(ph)) * amp
    def eyes_on(s, on):
        for e in s.eyes: e.scale = (1, 1, 1) if on else (0, 0, 0)
    def hide(s): s.root.location = (0, 0, -900)

def cottage(name, x, y, yaw, wall, trim, roof='#5b2f2a', h=9.5, w=16.0, d=12.0, door_col='#7b1e1e', rng=None, W=None):
    """a pastel timber-frame cottage seen from outside (solid), facade facing -y in local space"""
    r = empty(name, (x, y, 0), None, (0, 0, yaw)); WL = mat(wall, 0.85); TR = mat(trim, 0.7); RF = mat(roof, 0.8); SN = snow_mat()
    part(name + '_b', (w, d, h), (0, d / 2, h / 2), WL, r, bev=0.05)
    for xx in (-w / 2 + 0.25, w / 2 - 0.25): part(name + '_cb', (0.5, 0.2, h), (xx, -0.08, h / 2), TR, r, bev=0.03)
    part(name + '_hb', (w, 0.2, 0.45), (0, -0.08, h * 0.52), TR, r, bev=0.03)
    for xx in (-w / 4, w / 4): part(name + '_xb', (0.35, 0.18, h * 0.62), (xx, -0.09, h * 0.27), TR, r, rot=(0, 0.5 if xx < 0 else -0.5, 0), bev=0.02)
    tri_prism(name + '_g', w + 0.4, 6.0, d, (0, d / 2, h), WL, r)
    for sg in (-1, 1):
        part(name + '_rf', (math.hypot(w / 2 + 1.2, 6.4), d + 2.2, 0.5), (sg * (w / 4 + 0.3), d / 2, h + 3.05), RF, r, rot=(0, sg * -math.atan2(6.4, w / 2 + 1.2), 0), bev=0.05)
        part(name + '_rs', (math.hypot(w / 2 + 1.2, 6.4), d + 2.3, 0.35), (sg * (w / 4 + 0.3), d / 2, h + 3.45), SN, r, rot=(0, sg * -math.atan2(6.4, w / 2 + 1.2), 0), bev=0.15)
    part(name + '_ch', (1.4, 1.4, 4.5), (w / 4, d * 0.65, h + 5.0), mat('#6d5c55', 0.9), r, bev=0.05); part(name + '_chs', (1.6, 1.6, 0.35), (w / 4, d * 0.65, h + 7.3), SN, r, bev=0.12)
    WM = W['winmat'] if W else win_mat()
    for xx, zz in ((-w / 4 - 1.2, 2.2), (w / 4 + 1.2, 2.2), (0, h * 0.68), (-w / 4 - 1.2, h * 0.68), (w / 4 + 1.2, h * 0.68)):
        part(name + '_w', (2.4, 0.15, 2.6), (xx, -0.05, zz + 1.3), WM, r, bev=0.02); part(name + '_wf', (2.8, 0.12, 3.0), (xx, 0.02, zz + 1.3), TR, r, bev=0.03)
        part(name + '_wx', (0.12, 0.18, 2.6), (xx, -0.12, zz + 1.3), TR, r); part(name + '_wy', (2.4, 0.18, 0.12), (xx, -0.12, zz + 1.3), TR, r)
        part(name + '_ws', (2.9, 0.6, 0.2), (xx, -0.3, zz - 0.05), SN, r, bev=0.08)
    part(name + '_dr', (3.0, 0.2, 6.2), (0, -0.06, 3.1), mat(door_col, 0.6), r, bev=0.04); part(name + '_dsl', (1.1, 0.1, 0.22), (0, -0.17, 3.6), mat('#c79b45', 0.3, metal=1.0), r, bev=0.02)
    part(name + '_step', (4.0, 1.6, 0.35), (0, -0.8, 0.17), mat('#8e8a86', 0.9), r, bev=0.05)
    return r

def build_mailtown(rng):
    W = {}; SN = snow_mat(); W['winmat'] = win_mat()
    obj('ground', cyl_mesh(260, 0.4, 64), (0, -20, -0.2), (0, 0, 0), None, SN)
    # ---------- Noob's house: real walls with openings (x -8..8, y 0..12) ----------
    FAC = mat('#9cc7e4', 0.85); TR = mat('#3b2a24', 0.7); WP = paper_mat('#3f5a5a', '#d8c79a', 'stripes', 1.6, 'hallpaper'); FL = plank_mat('hallfl', '#6e4a2e', '#4d321e', 2.2)
    H = 9.5
    def wall(n, sx, sy, sz, cx, cy, cz): part(n, (sx, sy, sz), (cx, cy, cz), FAC, None, bev=0.02)
    # south wall (y 0..0.6) with door x -1.7..1.7 (z 0..7) and windows x -6.2..-3.6 & 3.6..6.2 (z 3..6.4)
    wall('nh_s1', 1.8, 0.6, H, -7.1, 0.3, H / 2); wall('nh_s2', 1.9, 0.6, H, -2.65, 0.3, H / 2); wall('nh_s3', 1.9, 0.6, H, 2.65, 0.3, H / 2); wall('nh_s4', 1.8, 0.6, H, 7.1, 0.3, H / 2)
    wall('nh_s5', 3.4, 0.6, H - 7.0, 0, 0.3, 7.0 + (H - 7.0) / 2)
    for xc in (-4.9, 4.9): wall('nh_wl', 2.6, 0.6, 3.0, xc, 0.3, 1.5); wall('nh_wh', 2.6, 0.6, H - 6.4, xc, 0.3, 6.4 + (H - 6.4) / 2)
    wall('nh_n', 16, 0.6, H, 0, 11.7, H / 2); wall('nh_w', 0.6, 12, H, -7.7, 6, H / 2); wall('nh_e', 0.6, 12, H, 7.7, 6, H / 2)
    part('nh_ceil', (16, 12, 0.5), (0, 6, H + 0.25), mat('#e8dfcc', 0.8), None, bev=0.02)
    part('nh_floor', (15, 11.2, 0.3), (0, 6.2, -0.13), FL, None, bev=0.01)
    # facade timber trim, gable and roof (outside)
    for xx in (-7.85, 7.85): part('nh_cb', (0.5, 0.2, H), (xx, -0.08, H / 2), TR, None, bev=0.03)
    part('nh_hb', (16, 0.2, 0.45), (0, -0.08, 7.6), TR, None, bev=0.03)
    tri_prism('nh_g', 16.4, 6.0, 12, (0, 6, H + 0.5), FAC)
    for sg in (-1, 1):
        part('nh_rf', (math.hypot(9.2, 6.4), 14.2, 0.5), (sg * 4.3, 6, H + 3.55), mat('#5b2f2a', 0.8), None, rot=(0, sg * -math.atan2(6.4, 9.2), 0), bev=0.05)
        part('nh_rs', (math.hypot(9.2, 6.4), 14.3, 0.35), (sg * 4.3, 6, H + 3.95), SN, None, rot=(0, sg * -math.atan2(6.4, 9.2), 0), bev=0.15)
    part('nh_ch', (1.4, 1.4, 4.5), (4.0, 8.0, H + 5.5), mat('#6d5c55', 0.9), None, bev=0.05)
    text('nh_num', '7', (5.6, -0.16, 7.95), 0.6, mat('#c79b45', 0.3, metal=1.0), None, extrude=0.02)
    # windows (outside frames + glass + inside curtains)
    GLS = glass_mat()
    for xc in (-4.9, 4.9):
        part('nh_gl', (2.6, 0.05, 3.4), (xc, 0.3, 4.7), GLS, None); part('nh_wx', (0.12, 0.7, 3.4), (xc, 0.3, 4.7), TR, None); part('nh_wy', (2.6, 0.7, 0.12), (xc, 0.3, 4.7), TR, None)
        part('nh_wf', (3.0, 0.75, 0.2), (xc, 0.3, 3.0), TR, None, bev=0.03); part('nh_wsn', (3.1, 0.8, 0.22), (xc, -0.1, 2.95), SN, None, bev=0.08)
        for sg in (-1, 1): part('nh_cur', (0.9, 0.12, 4.0), (xc + sg * 1.25, 0.95, 4.6), mat('#8c2f39', 0.95), None, bev=0.05)
    # the front door (hinge at x=-1.7), opens inward (+angle)
    dj = empty('nh_doorj', (-1.7, 0.3, 0)); W['door'] = dj; DM = mat('#7b1e1e', 0.55); BRS = mat('#c79b45', 0.28, metal=1.0)
    part('nh_door', (3.36, 0.28, 6.83), (1.68, 0, 3.585), DM, dj, bev=0.03)
    for sgy in (-1, 1):
        for zc in (1.7, 5.3): part('nh_dp', (1.0, 0.06, 2.2), (1.68 + (-0.65 if zc else 0), sgy * 0.16, zc), DM, dj, bev=0.05); part('nh_dp2', (1.0, 0.06, 2.2), (1.68 + 0.65, sgy * 0.16, zc), DM, dj, bev=0.05)
        obj('nh_knob', sphere_mesh(0.17, 12), (3.0, sgy * 0.26, 3.4), (0, 0, 0), dj, BRS)
        part('nh_slotf', (1.25, 0.06, 0.42), (1.68, sgy * 0.17, 3.95), BRS, dj, bev=0.02)
        obj('nh_peep', torus_mesh(0.07, 0.025), (1.68, sgy * 0.16, 4.35 + 0.0), (math.pi / 2, 0, 0), dj, BRS)
    part('nh_slot', (1.0, 0.32, 0.16), (1.68, 0, 3.95), mat('#050505', 0.9), dj)
    W['flap'] = empty('nh_flapj', (1.68, -0.21, 4.04), dj); part('nh_flap', (1.05, 0.04, 0.2), (0, 0, -0.1), BRS, W['flap'], bev=0.01)
    part('nh_dtrim', (4.2, 0.4, 0.35), (0, -0.05, 7.15), TR, None, bev=0.03)
    for xx in (-1.95, 1.95): part('nh_dtrv', (0.35, 0.4, 7.2), (xx, -0.05, 3.6), TR, None, bev=0.03)
    # glowing gap under the door (inside) + shadows of feet that can move across it
    W['gapm'] = bulb_mat('#ffcf8a', 3.0); W['gap'] = part('nh_gap', (3.3, 0.3, 0.1), (0, 0.3, 0.07), W['gapm'], None)
    W['gapL'] = light('AREA', (0, -2.6, 0.4), 0, (1.0, 0.74, 0.45), 2.6, rot=(math.pi / 2, 0, 0), name='gapL')
    # porch
    part('nh_pf', (9.6, 4.6, 0.2), (0, -2.3, -0.05), plank_mat('porchwd', '#8a6a4a', '#6b4f36', 2.0), None, bev=0.03)
    part('nh_pr', (10.4, 5.4, 0.4), (0, -2.2, 8.4), mat('#5b2f2a', 0.8), None, rot=(-0.12, 0, 0), bev=0.04); part('nh_prs', (10.5, 5.5, 0.3), (0, -2.25, 8.72), SN, None, rot=(-0.12, 0, 0), bev=0.12)
    for xx in (-4.3, 4.3): part('nh_post', (0.45, 0.45, 8.2), (xx, -4.4, 4.1), mat('#efe9df', 0.7), None, bev=0.06)
    part('nh_mat', (3.2, 1.8, 0.06), (0, -1.4, 0.08), mat('#6b4a2a', 0.95), None, bev=0.02)
    text('nh_matt', 'WELCOME', (0, -1.4, 0.115), 0.4, mat('#3a2614', 0.9), None, rot=(0, 0, 0), extrude=0.003)
    lan = empty('nh_lan', (2.7, -0.35, 6.0)); part('nh_lanb', (0.55, 0.55, 0.85), (0, 0, 0), mat('#1d1d22', 0.5, metal=0.6), lan, bev=0.05)
    W['lanb'] = obj('nh_lang', sphere_mesh(0.2, 10), (0, 0, 0), (0, 0, 0), lan, bulb_mat('#ffc870', 9.0))
    W['porchL'] = light('POINT', (2.7, -1.0, 5.8), 0, (1.0, 0.72, 0.42), 0.4, name='porchL')
    # the red mitten (clue) and footprints that stop at the door
    W['mitten'] = empty('mitten', (0.6, -1.2, 0.2), None, (0, 0, 0.6)); RM = mat('#c0262d', 0.9)
    part('mit_b', (0.7, 0.9, 0.25), (0, 0, 0), RM, W['mitten'], bev=0.1); part('mit_t', (0.25, 0.45, 0.22), (0.42, -0.15, 0), RM, W['mitten'], rot=(0, 0, 0.5), bev=0.08)
    part('mit_c', (0.75, 0.3, 0.27), (0, 0.5, 0), mat('#f2f2f2', 0.95), W['mitten'], bev=0.08)
    FP = mat('#9fb0c8', 0.9); W['prints'] = []
    for k in range(26):
        yy = -15.5 + k * 0.56; xx = (0.38 if k % 2 else -0.38) + 0.25 * math.sin(k * 0.4)
        zz = 0.07 if yy > -4.6 else 0.03
        W['prints'].append(obj('fp', sphere_mesh(0.3, 10), (xx, yy, zz), (0, 0, 0.05 * math.sin(k)), None, FP, scale=(0.7, 1.15, 0.08)))
    # front path, fence and gate
    part('path', (3.2, 10.6, 0.05), (0, -10.6, 0.03), mat('#cfdbe8', 0.9), None)
    FW = mat('#efe9df', 0.7)
    for xx in [i * 1.1 for i in range(-10, 11)]:
        if abs(xx) < 1.8: continue
        part('fn_p', (0.3, 0.3, 2.6), (xx, -16, 1.3), FW, None, bev=0.08)
    for zz in (0.9, 2.0):
        part('fn_r', (9.4, 0.2, 0.22), (-6.4, -16, zz), FW, None, bev=0.03); part('fn_r', (9.4, 0.2, 0.22), (6.4, -16, zz), FW, None, bev=0.03)
    for xx in (-1.9, 1.9): part('fn_gp', (0.5, 0.5, 3.2), (xx, -16, 1.6), FW, None, bev=0.1)
    # ---------- the hall inside ----------
    for n_, sx, sy, sz, cx, cy, cz in (('ip_s1', 5.4, 0.06, H, -4.95, 0.64, H / 2), ('ip_s2', 5.4, 0.06, H, 4.95, 0.64, H / 2), ('ip_n', 14.8, 0.06, H, 0, 11.37, H / 2),
                                         ('ip_w', 0.06, 10.8, H, -7.37, 6, H / 2), ('ip_e', 0.06, 10.8, H, 7.37, 6, H / 2)):
        part(n_, (sx, sy, sz), (cx, cy, cz), WP, None)
    # keep window openings clear of the inner paper
    for xc in (-4.9, 4.9): part('ip_hole', (2.62, 0.1, 3.42), (xc, 0.64, 4.7), GLS, None)
    WS = plank_mat('wains', '#5a3d2a', '#40291c', 2.0)
    for n_, sx, sy, cx, cy in (('ws_w', 0.12, 10.8, -7.3, 6), ('ws_e', 0.12, 10.8, 7.3, 6), ('ws_n', 14.6, 0.12, 0, 11.3)): part(n_, (sx, sy, 3.0), (cx, cy, 1.5), WS, None, bev=0.02)
    part('rug', (3.4, 8.0, 0.04), (0, 5.8, 0.04), paper_mat('#7b2730', '#d9b36a', 'stripes', 1.2, 'rugm'), None, bev=0.01)
    # stairs up along the east wall
    STW = plank_mat('stairs', '#6e4a2e', '#4d321e', 2.0)
    for k in range(12): part('st', (3.2, 0.85, 0.75), (5.6, 3.0 + k * 0.72, 0.37 + k * 0.75), STW, None, bev=0.03)
    for k in range(7): part('bal', (0.16, 0.16, 3.2), (3.95, 3.3 + k * 1.2, 1.6 + k * 1.24), mat('#efe9df', 0.6), None, bev=0.04)
    part('rail', (0.25, 9.4, 0.25), (3.95, 7.0, 6.0), STW, None, rot=(0.79, 0, 0), bev=0.06)
    # side table + lamp + letter tray, wall clock, coat rack
    part('tbl', (2.4, 1.4, 0.18), (-5.6, 1.6, 3.1), STW, None, bev=0.04)
    for xx in (-6.6, -4.6): part('tbl_l', (0.18, 0.18, 3.0), (xx, 1.6, 1.5), STW, None, bev=0.03)
    obj('lmp_b', cyl_mesh(0.25, 1.3, 16), (-6.1, 1.6, 3.85), (0, 0, 0), None, mat('#c79b45', 0.3, metal=1.0))
    W['shade'] = obj('lmp_s', cone_mesh(0.7, 0.4, 0.8, 24), (-6.1, 1.6, 4.85), (0, 0, 0), None, bulb_mat('#ffd9a0', 1.5))
    W['lampL'] = light('POINT', (-6.1, 1.9, 4.6), 0, (1.0, 0.75, 0.45), 0.3, name='lampL')
    clk = empty('clock', (-5.6, 0.72, 7.2), None, (math.pi / 2, 0, 0)); W['clock'] = clk
    obj('clk_f', cyl_mesh(0.8, 0.12, 32), (0, 0, 0), (0, 0, 0), clk, mat('#f3ecd8', 0.6)); obj('clk_r', torus_mesh(0.82, 0.07), (0, 0, 0.0), (0, 0, 0), clk, mat('#c79b45', 0.3, metal=1.0))
    W['hrh'] = empty('clk_h', (0, 0.08, 0), clk); part('clk_hm', (0.07, 0.03, 0.45), (0, 0, 0.2), mat('#111111', 0.5), W['hrh'])
    W['mnh'] = empty('clk_m', (0, 0.1, 0), clk); part('clk_mm', (0.05, 0.03, 0.65), (0, 0, 0.3), mat('#111111', 0.5), W['mnh'])
    for k in range(12): a = k / 12 * 6.283; part('clk_t', (0.05, 0.02, 0.12), (0.65 * math.sin(a), 0.07, 0.65 * math.cos(a)), mat('#111111', 0.5), clk, rot=(0, a, 0))
    for xx in (6.4,): pass
    part('rack', (0.2, 0.2, 6.5), (2.9, 1.4, 3.25), STW, None, bev=0.05)
    part('coat', (1.2, 0.7, 2.6), (2.9, 1.05, 4.6), mat('#3e5c3a', 0.9), None, bev=0.25); obj('hat_r', cyl_mesh(0.6, 0.5, 20), (2.9, 1.3, 6.6), (0, 0, 0), None, mat('#8c2f39', 0.9))
    # the writing desk on the west wall (with a chair)
    part('dsk', (2.6, 3.4, 0.2), (-6.0, 7.5, 3.0), STW, None, bev=0.04)
    for yy in (6.0, 9.0):
        for xx in (-7.0, -5.0): part('dsk_l', (0.18, 0.18, 2.9), (xx, yy, 1.45), STW, None, bev=0.03)
    obj('dlmp_b', cyl_mesh(0.22, 0.9, 12), (-6.8, 8.8, 3.55), (0, 0, 0), None, mat('#2a3a2a', 0.5, metal=0.5))
    W['dshade'] = obj('dlmp_s', cone_mesh(0.55, 0.25, 0.55, 20), (-6.6, 8.6, 4.15), (0.3, 0.35, 0), None, bulb_mat('#ffd9a0', 2.0))
    W['deskL'] = light('POINT', (-6.4, 8.4, 4.0), 0, (1.0, 0.75, 0.45), 0.3, name='deskL')
    obj('inkw', cyl_mesh(0.22, 0.3, 14), (-6.7, 6.4, 3.25), (0, 0, 0), None, mat('#0c1430', 0.2))
    part('chr_s', (1.8, 1.8, 0.25), (-4.1, 7.5, 1.9), STW, None, bev=0.05); part('chr_b', (0.25, 1.8, 2.4), (-3.2, 7.5, 3.1), STW, None, bev=0.05)
    for xx in (-4.8, -3.4):
        for yy in (6.8, 8.2): part('chr_l', (0.16, 0.16, 1.8), (xx, yy, 0.9), STW, None, bev=0.03)
    # a framed photo (blocky little Noob + Kai, drawn with parts) over the desk
    fr = empty('photo', (-7.3, 7.5, 6.3), None, (0, 0, -math.pi / 2)); part('ph_f', (1.8, 0.1, 1.4), (0, 0, 0), mat('#c79b45', 0.3, metal=1.0), fr, bev=0.03)
    part('ph_bg', (1.55, 0.05, 1.15), (0, -0.05, 0), mat('#a9d0e8', 0.8), fr); part('ph_n', (0.28, 0.04, 0.28), (-0.3, -0.08, 0.15), mat('#f5cd30', 0.5), fr)
    part('ph_nb', (0.34, 0.04, 0.38), (-0.3, -0.08, -0.2), mat('#0d69ac', 0.5), fr); part('ph_k', (0.28, 0.04, 0.28), (0.3, -0.08, 0.15), mat('#8d5524', 0.5), fr)
    part('ph_kh', (0.32, 0.04, 0.14), (0.3, -0.085, 0.33), mat('#c0262d', 0.5), fr); part('ph_kb', (0.34, 0.04, 0.38), (0.3, -0.08, -0.2), mat('#2e8b57', 0.5), fr)
    W['moonIn'] = light('AREA', (-4.9, -3.0, 6.0), 0, (0.55, 0.7, 1.0), 3.0, rot=(-1.15, 0, 0), name='moonIn')
    W['hallL'] = light('AREA', (0, 6, H - 0.3), 0, (1.0, 0.9, 0.8), 6.0, rot=(0, 0, 0), name='hallL')
    # ---------- the village ----------
    pal = [('#f2c1c8', '#5a3a34'), ('#f6e3a1', '#4a3a2a'), ('#bfe3cf', '#3d4a3a'), ('#d9c7ef', '#3f3550'), ('#f5d2b0', '#5a3a2a'), ('#c9e2f2', '#2f3a4a')]
    k = 0
    for xx in (-44, -24, 24, 44):
        c_ = pal[k % len(pal)]; cottage(f'ck{k}', xx, 0.0 + rng.uniform(-1.5, 2.5), rng.uniform(-0.06, 0.06), c_[0], c_[1], h=rng.uniform(8.5, 11), rng=rng, W=W); k += 1
    for xx in (-34, -12, 12, 34):
        c_ = pal[k % len(pal)]; cottage(f'ck{k}', xx, -40.0 + rng.uniform(-2, 1), math.pi + rng.uniform(-0.06, 0.06), c_[0], c_[1], h=rng.uniform(8.5, 11), rng=rng, W=W); k += 1
    LP = mat('#1d1d22', 0.5, metal=0.6); W['lamps'] = []
    for (xx, yy) in ((-6, -17.4), (16, -17.4), (-28, -17.4), (38, -17.4), (4, -32.6), (-18, -32.6), (26, -32.6)):
        obj('lp', cyl_mesh(0.18, 8.5, 10), (xx, yy, 4.25), (0, 0, 0), None, LP); part('lp_box', (0.9, 0.9, 1.1), (xx, yy, 8.9), LP, None, bev=0.06)
        obj('lp_g', sphere_mesh(0.32, 10), (xx, yy, 8.85), (0, 0, 0), None, bulb_mat('#ffc870', 9.0))
        W['lamps'].append(light('POINT', (xx, yy, 8.4), 0, (1.0, 0.72, 0.42), 0.5, name='lpL'))
    part('road', (200, 16, 0.04), (0, -25, 0.02), mat('#c3cfde', 0.9), None)
    for i in range(46):
        a = rng.uniform(0, 6.283); r = rng.uniform(70, 140); px, py = r * math.cos(a), -20 + r * math.sin(a); pine((px, py, 0), rng.uniform(12, 24), rng)
    for i in range(10):
        xx = -160 + i * 36 + rng.uniform(-8, 8); obj('hill', sphere_mesh(1.0, 20), (xx, 170 + rng.uniform(-20, 20), -10), (0, 0, 0), None, SN, scale=(rng.uniform(40, 60), 30, rng.uniform(28, 48)))
    for i in range(12):
        xx = -150 + i * 28 + rng.uniform(-8, 8); part('bk', (rng.uniform(12, 20), 12, rng.uniform(12, 18)), (xx, -110 + rng.uniform(-10, 10), 6), mat('#e8eef5', 0.9), None, bev=0.5)
    W['moon'] = obj('moon', sphere_mesh(9, 24), (-120, -260, 120), (0, 0, 0), None, bulb_mat('#e8f0ff', 4.0))
    return W

def build_void(rng, at=(0, 900, -300)):
    """inside the slot: a dark endless room of floating letters (shared meshes), a few readable ones"""
    V = {}; r = empty('void', at); V['root'] = r
    obj('void_shell', sphere_mesh(90, 32), (0, 0, 0), (0, 0, 0), r, mat('#020306', 1.0))
    card = D.meshes.new('vcard'); bm_s = 0.5
    import bmesh
    b = bmesh.new(); bmesh.ops.create_cube(b, size=1.0); b.to_mesh(card); b.free()
    PM = mat('#e9dfc6', 0.85); card.materials.append(PM)
    V['cards'] = []
    for i in range(420):
        p = Vector((rng.uniform(-30, 30), rng.uniform(-10, 80), rng.uniform(-18, 18)))
        if abs(p.x) < 2.5 and abs(p.z) < 2.5: p.x += 4 * (1 if p.x >= 0 else -1)
        o = shared('vc', card, p, (rng.uniform(-0.6, 0.6), rng.uniform(-0.4, 0.4), rng.uniform(-3.14, 3.14)), None, r, scale=(3.0, 0.02, 2.1))
        V['cards'].append((o, p.copy(), rng.uniform(0, 6.28)))
    V['read'] = []
    for i in range(14):
        p = Vector(((-1) ** i * rng.uniform(3.0, 6.0), 6 + i * 4.6, rng.uniform(-2.2, 2.2)))
        lr, lt = letter(f'vr{i}', "Don't open\nthe door.\n    - Noob", (0, 0, 0), (0, 0, 0), r, ts=0.36)
        lr.location = p; lr.rotation_euler = (rng.uniform(-0.15, 0.15), 0, (-1) ** i * rng.uniform(0.25, 0.5)); V['read'].append((lr, p.copy(), rng.uniform(0, 6.28)))
    V['keyL'] = light('AREA', at, 0, (0.6, 0.75, 1.0), 8.0, name='voidL')
    V['warm'] = light('POINT', (at[0], at[1] + 30, at[2] + 6), 0, (1.0, 0.7, 0.4), 2.0, name='voidW')
    return V
