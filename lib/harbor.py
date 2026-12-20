# harbor.py — "never whistle after dark": a fishing harbor at night in thick fog. Noob's house on stilts with a deck
# and railing over the water (Benny's window upstairs glows, with his silhouette behind the curtain), a long dock,
# bobbing boats, a lighthouse with a sweeping beam, stilt houses on the shore, and THE WHISTLER: a giant pale-faced
# shape in the fog, no eyes, just a round whistling mouth. 2026-12-15
import bpy, math, random
from mathutils import Vector
from studio import *
from funland import bulb_mat
from snowtown import snow_mat, _n, pine
from bellstreet import plank_mat
from mailtown import cottage, win_mat, set_windows

def beam_mat(e=1.6, f=0.22):
    m = D.materials.new('beam'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); out = nt.nodes.new('ShaderNodeOutputMaterial')
    tr = _n(nt, 'ShaderNodeBsdfTransparent'); em = _n(nt, 'ShaderNodeEmission'); em.inputs['Color'].default_value = (1.0, 0.93, 0.75, 1); em.inputs['Strength'].default_value = e
    mx = _n(nt, 'ShaderNodeMixShader'); mx.inputs['Fac'].default_value = f; nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs['Surface']); return m

class Whistler:
    def __init__(s):
        DK = mat('#1b1f22', 0.9); SK = mat('#d6d9cf', 0.7); HO = mat('#020202', 1.0)
        s.root = empty('whistler'); s.body = empty('wh_body', (0, 0, 0), s.root)
        obj('wh_torso', cone_mesh(3.2, 1.6, 26, 12), (0, 0, 13), (0, 0, 0), s.body, DK)
        for x in (-2.4, 2.4):
            a = empty('wh_arm', (x, 0, 25), s.body, (0, 0.08 if x > 0 else -0.08, 0)); obj('wh_armm', cyl_mesh(0.55, 19, 10), (0, 0, -9.5), (0, 0, 0), a, DK)
            for f in range(4): part('wh_f', (0.25, 0.25, 3.2), ((f - 1.5) * 0.35, 0, -20.4), DK, a, bev=0.1)
        s.neck = empty('wh_neck', (0, 0, 26), s.body); obj('wh_neckm', cyl_mesh(0.9, 3.5, 12), (0, 0, 1.7), (0, 0, 0), s.neck, DK)
        s.head = empty('wh_head', (0, 0, 7.2), s.neck)
        obj('wh_face', sphere_mesh(1.0, 32), (0, 0, 0), (0, 0, 0), s.head, SK, scale=(2.9, 2.5, 4.2))
        s.mouth = empty('wh_mouth', (0, -2.35, -1.2), s.head)
        obj('wh_lip', torus_mesh(0.55, 0.22), (0, 0, 0), (math.pi / 2, 0, 0), s.mouth, mat('#b9bdb2', 0.6)); obj('wh_hole', cyl_mesh(0.5, 0.3, 20), (0, 0.1, 0), (math.pi / 2, 0, 0), s.mouth, HO)
        for x in (-1.1, 1.1): obj('wh_dent', sphere_mesh(0.45, 12), (x, -2.2, 1.0), (0, 0, 0), s.head, mat('#9ea196', 0.9), scale=(1.2, 0.35, 0.6))
        r = random.Random(4)
        for k in range(22):
            a = k / 22 * 6.283; part('wh_weed', (0.18, 0.18, r.uniform(3, 7)), (2.6 * math.cos(a), 2.2 * math.sin(a) + 0.4, 1.5 - r.uniform(1.5, 3)), mat('#20302a', 0.9), s.head, rot=(r.uniform(-.2, .2), r.uniform(-.2, .2), 0), bev=0.05)
        s.hide()
    def place(s, x, y, z=-6.0, yaw=0.0, scale=1.0): s.root.location = (x, y, z); s.root.rotation_euler = (0, 0, yaw); s.root.scale = (scale,) * 3
    def pose(s, lean=0.0, tilt=0.0, hyaw=0.0, pucker=0.0):
        s.body.rotation_euler = (lean, 0, 0); s.neck.rotation_euler = (0, tilt, hyaw); k = 1 - 0.35 * pucker; s.mouth.scale = (k, 1, k)
    def hide(s): s.root.location = (0, 0, -900)

def boat(name, loc, yaw, col):
    r = empty(name, loc, None, (0, 0, yaw)); H = mat(col, 0.7); WD = plank_mat(name + 'w', '#7a5a3a', '#5a4028', 2.0)
    part(name + '_h', (2.6, 6.0, 1.4), (0, 0, 0.4), H, r, bev=0.5); part(name + '_d', (2.2, 5.0, 0.2), (0, 0, 1.15), WD, r, bev=0.05)
    part(name + '_c', (1.8, 1.8, 1.6), (0, 0.8, 2.0), mat('#e8e2d4', 0.7), r, bev=0.12); obj(name + '_m', cyl_mesh(0.09, 7, 8), (0, -1.0, 4.6), (0, 0, 0), r, WD)
    obj(name + '_l', sphere_mesh(0.18, 8), (0, -1.0, 8.0), (0, 0, 0), r, bulb_mat('#ff6b4a', 6.0)); return r

def build_harbor(rng):
    W = {}; W['winmat'] = win_mat(); WD = plank_mat('dock', '#6b5038', '#4d3826', 2.4); PO = mat('#3b2c20', 0.9)
    W['water'] = obj('water', cyl_mesh(400, 0.2, 64), (0, 0, -0.1), (0, 0, 0), None, mat('#0a1b24', 0.06))
    obj('shore', cyl_mesh(160, 3.0, 48), (0, 150, -1.0), (0, 0, 0), None, snow_mat(), scale=(1.4, 0.5, 1))
    # Noob's house on stilts (facade faces the sea at -y), deck + railing, dock out to sea
    h = cottage('nh', 0, 14, 0.0, '#8fb3c9', '#2f3a44', roof='#4a3b3f', h=9.5, W=W); h.location.z = 4.0
    for x in (-7, -2.3, 2.3, 7):
        for y in (14.5, 20, 25.5): obj('stilt', cyl_mesh(0.4, 8, 10), (x, y, 0.0), (0, 0, 0), None, PO)
    part('deck', (18, 10, 0.4), (0, 9, 3.8), WD, None, bev=0.03)
    for x in (-8.6, -2.6, 2.6, 8.6): obj('dpost', cyl_mesh(0.35, 6, 10), (x, 4.3, 1.0), (0, 0, 0), None, PO)
    for x in [i * 1.2 - 8.4 for i in range(15)]:
        if abs(x) < 1.6: continue
        part('rail_b', (0.18, 0.18, 2.4), (x, 4.2, 5.2), WD, None, bev=0.04)
    for xs in ((-5.0, 6.8), (5.0, 6.8)): part('rail_t', (xs[1], 0.3, 0.25), (xs[0], 4.2, 6.4), WD, None, bev=0.05)
    part('dock', (3.2, 34, 0.35), (0, -12.5, 3.8), WD, None, bev=0.03)
    for y in range(-28, 4, 4):
        for x in (-1.5, 1.5): obj('dpile', cyl_mesh(0.3, 6, 8), (x, y, 1.6), (0, 0, 0), None, PO)
    lan = empty('lan', (2.4, 4.4, 7.6)); obj('lan_p', cyl_mesh(0.1, 3.6, 8), (0, 0, -1.8), (0, 0, 0), lan, PO); part('lan_b', (0.6, 0.6, 0.8), (0, 0, 0.3), mat('#1d1d22', 0.5, metal=0.6), lan, bev=0.05)
    W['lanb'] = obj('lan_g', sphere_mesh(0.22, 10), (0, 0, 0.3), (0, 0, 0), lan, bulb_mat('#ffc870', 9.0)); W['lanL'] = light('POINT', (2.4, 4.0, 7.8), 0, (1.0, 0.72, 0.42), 0.4, name='lanL')
    # Benny's window (upstairs, center of the facade): its own glow + a curtain silhouette with a round mouth
    W['bglow_m'] = bulb_mat('#ffcc88', 2.2); W['bglow'] = part('bwin_glow', (2.3, 0.05, 2.5), (0, 13.82, 4.0 + 9.5 * 0.68 + 1.3), W['bglow_m'], None)
    sil = empty('bsil', (0, 13.77, 4.0 + 9.5 * 0.68 + 0.6)); W['bsil'] = sil; SB = mat('#140c06', 1.0)
    obj('bsil_h', cyl_mesh(0.45, 0.02, 24), (0, 0, 1.25), (math.pi / 2, 0, 0), sil, SB); part('bsil_b', (1.1, 0.02, 1.0), (0, 0, 0.35), SB, sil, bev=0.2)
    W['bmouth'] = obj('bsil_m', cyl_mesh(0.09, 0.03, 16), (0, -0.012, 1.12), (math.pi / 2, 0, 0), sil, bulb_mat('#ffcc88', 2.2))
    W['bennyL'] = light('POINT', (0, 12.6, 11.6), 0, (1.0, 0.75, 0.45), 0.6, name='bennyL')
    # shore houses on stilts, lit windows
    pal = [('#d9b5a0', '#3a2a24'), ('#b5c9a8', '#2f3a2a'), ('#c9b5d9', '#3a2f44'), ('#e0d39a', '#3a3424')]
    for k, x in enumerate((-30, -52, 28, 50)):
        c_ = pal[k]; hh = cottage(f'sh{k}', x, 22 + rng.uniform(-3, 4), rng.uniform(-0.1, 0.1), c_[0], c_[1], roof='#3f3436', h=rng.uniform(8, 10), W=W); hh.location.z = 3.0
        for xx in (-6, 6): obj('st', cyl_mesh(0.35, 6, 8), (x + xx, 22, 0.0), (0, 0, 0), None, PO)
    for i in range(40):
        x = rng.uniform(-120, 120); y = rng.uniform(55, 120); pine((x, y, 0.5), rng.uniform(10, 20), rng)
    W['boats'] = [boat(f'bt{i}', (x, y, 0.0), rng.uniform(-0.5, 0.5), c) for i, (x, y, c) in enumerate(((-10, -6, '#8c2f39'), (11, -14, '#2f5d8c'), (-14, -26, '#e0d6c2'), (16, -34, '#3a7a4a')))]
    # lighthouse
    lh = empty('lighthouse', (-70, -40, 0)); obj('lh_rock', sphere_mesh(1, 16), (0, 0, -2), (0, 0, 0), lh, mat('#3a3a3c', 0.95), scale=(12, 10, 6))
    for k in range(6): obj('lh_t', cone_mesh(3.4 - k * 0.25, 3.15 - k * 0.25, 5, 24), (0, 0, 3 + k * 5 + 2.5), (0, 0, 0), lh, mat('#c0392b' if k % 2 else '#f2efe8', 0.7))
    obj('lh_room', cyl_mesh(2.2, 3.2, 20), (0, 0, 35), (0, 0, 0), lh, bulb_mat('#fff1c8', 6.0)); obj('lh_cap', cone_mesh(2.8, 0.3, 3, 20), (0, 0, 38), (0, 0, 0), lh, mat('#2a2a2a', 0.6))
    W['beam'] = empty('beam', (-70, -40, 35)); obj('beam_c', cone_mesh(0.6, 9, 140, 24), (0, -70, 0), (math.pi / 2, 0, 0), W['beam'], beam_mat())
    W['lhL'] = light('POINT', (-70, -40, 35), 0, (1.0, 0.92, 0.75), 1.0, name='lhL')
    return W
