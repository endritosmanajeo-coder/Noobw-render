# icelake.py — "On Christmas Day, never stop skating": a frozen lake at sunset (see-through ice with a fake
# reflection world underneath), snowbanks and pines, an island gazebo, lantern posts, the ice keeper's hut with a
# chalkboard counter, a KEEP MOVING sign, skates for every character, and THE BELOW: a huge pale face under the ice
# with long fingers that press up against it. 2026-12-15
import bpy, math, random
from mathutils import Vector
from studio import *
from funland import bulb, bulb_mat, set_bulbs
from snowtown import snow_mat, paper_mat, _n, pine
from bellstreet import plank_mat

def ice_top_mat():
    m = D.materials.new('icetop'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); tc = _n(nt, 'ShaderNodeTexCoord')
    vor = _n(nt, 'ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE'); vor.inputs['Scale'].default_value = 0.05
    nt.links.new(tc.outputs['Object'], vor.inputs['Vector'])
    cr = _n(nt, 'ShaderNodeMapRange'); cr.inputs['From Min'].default_value = 0.0; cr.inputs['From Max'].default_value = 0.006; cr.inputs['To Min'].default_value = 1.0; cr.inputs['To Max'].default_value = 0.0
    nt.links.new(vor.outputs['Distance'], cr.inputs['Value'])
    no = _n(nt, 'ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 0.6; nt.links.new(tc.outputs['Object'], no.inputs['Vector'])
    gl = _n(nt, 'ShaderNodeBsdfPrincipled'); gl.inputs['Base Color'].default_value = (0.55, 0.72, 0.85, 1); gl.inputs['Roughness'].default_value = 0.12
    tr = _n(nt, 'ShaderNodeBsdfTransparent'); tr.inputs['Color'].default_value = (0.8, 0.93, 1.0, 1)
    wh = _n(nt, 'ShaderNodeBsdfDiffuse'); wh.inputs['Color'].default_value = (0.92, 0.96, 1.0, 1)
    fr = _n(nt, 'ShaderNodeMath', operation='MULTIPLY_ADD'); nt.links.new(no.outputs['Fac'], fr.inputs[0]); fr.inputs[1].default_value = 0.14; fr.inputs[2].default_value = 0.06
    m1 = _n(nt, 'ShaderNodeMixShader'); nt.links.new(fr.outputs[0], m1.inputs['Fac']); nt.links.new(tr.outputs[0], m1.inputs[1]); nt.links.new(gl.outputs[0], m1.inputs[2])
    m2 = _n(nt, 'ShaderNodeMixShader'); nt.links.new(cr.outputs[0], m2.inputs['Fac']); nt.links.new(m1.outputs[0], m2.inputs[1]); nt.links.new(wh.outputs[0], m2.inputs[2])
    nt.links.new(m2.outputs[0], out.inputs['Surface']); m.surface_render_method = 'BLENDED' if hasattr(m, 'surface_render_method') else None
    m['ICE'] = 1; return m

def deep_mat():
    m = D.materials.new('deep'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.01, 0.04, 0.08, 1); b.inputs['Roughness'].default_value = 0.9
    try: b.inputs['Emission Color'].default_value = (0.02, 0.09, 0.16, 1); b.inputs['Emission Strength'].default_value = 0.6
    except Exception: pass
    return m

def lantern_post(loc, parent=None):
    r = empty('lpost', loc, parent); DK = mat('#1d1d22', 0.5, metal=0.6)
    obj('lp_pole', cyl_mesh(0.14, 5.0, 10), (0, 0, 2.5), (0, 0, 0), r, DK); part('lp_box', (0.8, 0.8, 1.0), (0, 0, 5.5), DK, r, bev=0.05)
    obj('lp_glow', sphere_mesh(0.3, 10), (0, 0, 5.5), (0, 0, 0), r, bulb_mat('#ffc870', 9.0)); obj('lp_cap', cone_mesh(0.7, 0.05, 0.6, 4), (0, 0, 6.3), (0, 0, math.pi / 4), r, DK)
    return r

def add_skates(ch):
    BL = mat('#d9dde3', 0.18, metal=1.0); BT = mat(ch.spec.get('boots', '#f2f2f2'), 0.5)
    for side in ('L', 'R'):
        h = ch.hip[side]; part(f'{ch.name}_boot{side}', (1.06, 1.25, 0.55), (0, -0.1, -1.85), BT, h, bev=0.12)
        part(f'{ch.name}_blade{side}', (0.12, 1.6, 0.22), (0, -0.1, -2.2), BL, h, bev=0.04)

def scarf(ch, col='#c0392b', col2='#f4f1ea', tail=True):
    m = paper_mat(col, col2, 'stripes', 2.2, ch.name + '_scarfm'); obj(ch.name + '_scarf', torus_mesh(0.95, 0.28), (0, 0, 0.05), (0, 0, 0), ch.neck, m, scale=(1, 0.8, 1))
    if tail:
        t = empty(ch.name + '_stail', (0.55, 0.5, -0.05), ch.neck); part(ch.name + '_stailm', (0.45, 0.12, 1.6), (0, 0, -0.8), m, t, bev=0.05); return t

def earmuffs(ch, col='#8e44ad'):
    M = mat(col, 0.9); obj(ch.name + '_mband', torus_mesh(1.0, 0.07), (0, 0, 0.75), (0, math.pi / 2, 0), ch.neck, mat('#2c2c2c', 0.4), scale=(1, 1, 1))
    for x in (-1, 1): obj(ch.name + '_muff', sphere_mesh(0.42, 14), (x * 1.0, 0, 0.6), (0, 0, 0), ch.neck, M, scale=(0.6, 1, 1))

def beard(ch, col='#dfe3e6'):
    B = mat(col, 0.95); part(ch.name + '_beard', (1.3, 0.5, 1.1), (0, -0.82, 0.05), B, ch.neck, bev=0.25)
    part(ch.name + '_mst', (0.9, 0.3, 0.22), (0, -1.02, 0.55), B, ch.neck, bev=0.1)

class Below:
    """a huge pale face under the ice: dark hollow eyes that slowly open, a too-wide closed grin, long fingers"""
    def __init__(s):
        SK = mat('#c9d6dc', 0.55); DK = mat('#05080b', 0.9); EYE = mat('#e8fbff', 0.2, emit=3.0)
        s.root = empty('below'); s.head = empty('bl_head', (0, 0, 0), s.root)
        obj('bl_face', sphere_mesh(1.0, 32), (0, 0, 0), (0, 0, 0), s.head, SK, scale=(9.0, 11.0, 2.6))
        s.eyes = []
        for x in (-3.3, 3.3):
            obj('bl_sock', sphere_mesh(1.0, 20), (x, 2.4, 2.0), (0, 0, 0), s.head, DK, scale=(2.2, 1.5, 0.9))
            e = obj('bl_eye', sphere_mesh(0.55, 14), (x, 2.4, 2.55), (0, 0, 0), s.head, EYE); s.eyes.append(e)
        for k in range(15):
            a = math.pi * (0.12 + 0.76 * k / 14); part('bl_grin', (1.0, 0.35, 0.3), (math.cos(a) * 6.0, -1.2 - math.sin(a) * 3.2, 2.35), DK, s.head, rot=(0, 0, a - math.pi / 2), bev=0.08)
        s.hands = []
        for side in (-1, 1):
            hd = empty('bl_hand', (side * 13, 4, 0), s.root, (0, 0, side * 0.4))
            part('bl_palm', (4.0, 4.5, 1.0), (0, 0, 0), SK, hd, bev=0.4)
            for f in range(4): part('bl_fing', (0.7, 6.5, 0.7), ((f - 1.5) * 1.0, 5.2, 0.1), SK, hd, rot=(0, 0, (f - 1.5) * 0.08), bev=0.3)
            s.hands.append(hd)
    def place(s, x, y, z, yaw=0.0, scale=1.0): s.root.location = (x, y, z); s.root.rotation_euler = (0, 0, yaw); s.root.scale = (scale,) * 3
    def eyes_open(s, k):
        for e in s.eyes: e.scale = (1, 1, max(0.02, k))
    def hide(s): s.root.location = (0, 0, -900)

def build_icelake(rng):
    W = {}; SN = snow_mat(); Wd = plank_mat('hutwd', '#6b4226', '#4a2c18', 2.0)
    ice = obj('ice', cyl_mesh(40, 0.3, 96), (0, 0, -0.15), (0, 0, 0), None, ice_top_mat()); W['ice'] = ice
    obj('deep', cyl_mesh(46, 0.5, 64), (0, 0, -14), (0, 0, 0), None, deep_mat())
    BUB = mat('#ffffff', 0.1, emit=0.6)
    for i in range(140):
        a = rng.uniform(0, 6.283); r = 39 * math.sqrt(rng.random()); obj('bub', sphere_mesh(rng.uniform(0.05, 0.18), 8), (r * math.cos(a), r * math.sin(a), -rng.uniform(0.4, 3.0)), (0, 0, 0), None, BUB)
    # shore: a ring of snowbanks, then pines
    obj('bank', torus_mesh(44, 3.0), (0, 0, -0.8), (0, 0, 0), None, SN, scale=(1, 1, 0.55))
    obj('field', torus_mesh(100, 58), (0, 0, -0.3), (0, 0, 0), None, SN, scale=(1, 1, 0.01))
    for i in range(70):
        a = i / 70 * 6.283 + rng.uniform(-0.03, 0.03); r = rng.uniform(51, 70); px, py = r * math.cos(a), r * math.sin(a)
        if (px + 20) ** 2 + (py + 53) ** 2 < 100: continue
        pine((px, py, 0), rng.uniform(10, 19), rng)
    # island with a gazebo strung with lights
    obj('island', sphere_mesh(1.0, 24), (0, 24, -0.6), (0, 0, 0), None, SN, scale=(7.5, 7.5, 2.4))
    gz = empty('gazebo', (0, 24, 1.4)); WH = mat('#f4f1ea', 0.6); RF = mat('#a93226', 0.6)
    for k in range(6): a = k / 6 * 6.283; obj('gz_post', cyl_mesh(0.2, 5.0, 8), (3 * math.cos(a), 3 * math.sin(a), 2.5), (0, 0, 0), gz, WH)
    obj('gz_floor', cyl_mesh(3.6, 0.4, 6), (0, 0, 0.2), (0, 0, 0), gz, Wd); obj('gz_roof', cone_mesh(4.4, 0.2, 2.6, 6), (0, 0, 6.3), (0, 0, 0), gz, RF)
    for k in range(18): a = k / 18 * 6.283; bulb((4.3 * math.cos(a), 4.3 * math.sin(a), 5.0), gz, ('#ff6b6b', '#ffd27a', '#7bed9f', '#70a1ff')[k % 4], 0.22)
    # lantern posts ring the ice
    for k in range(16): a = k / 16 * 6.283 + 0.1; lantern_post((41 * math.cos(a), 41 * math.sin(a), 0))
    # the keeper's hut on the south shore, with a chalkboard counter
    hut = empty('hut', (-20, -53, 0), None, (0, 0, 2.79)); W['hut'] = hut
    part('hut_body', (9, 7, 6), (0, 0, 3), Wd, hut, bev=0.1); obj('hut_roof', cone_mesh(7.2, 0.3, 3.4, 4), (0, 0, 7.6), (0, 0, math.pi / 4), hut, SN, scale=(1.05, 0.85, 1))
    part('hut_win', (2.4, 0.1, 1.8), (2.2, -3.52, 3.6), bulb_mat('#ffc870', 3.0), hut, bev=0.02); part('hut_door', (2.0, 0.1, 4.2), (-2.4, -3.52, 2.1), mat('#3b2414', 0.7), hut, bev=0.03)
    board = empty('board', (-1.5, -5.6, 0), hut); W['board'] = board
    for x in (-1.6, 1.6): part('bd_leg', (0.25, 0.25, 4.6), (x, 0, 2.3), Wd, board, bev=0.04)
    part('bd_face', (4.2, 0.2, 2.6), (0, -0.05, 4.4), mat('#1f2a24', 0.9), board, bev=0.06); part('bd_frame', (4.5, 0.15, 2.9), (0, 0.05, 4.4), Wd, board, bev=0.05)
    CH = mat('#f4f1ea', 0.9, emit=0.3)
    text('bd_t1', 'SKATERS', (0, -0.17, 5.1), 0.6, CH, board, extrude=0.005); W['count'] = text('bd_t2', '41', (0, -0.17, 3.9), 1.25, CH, board, extrude=0.005)
    # KEEP MOVING sign on the north-west shore
    sg = empty('sign', (-25, -29, 0), None, (0, 0, -0.6)); W['sign'] = sg
    part('sg_post', (0.35, 0.35, 5.0), (0, 0, 2.5), Wd, sg, bev=0.05); part('sg_board', (5.4, 0.3, 2.4), (0, 0, 5.2), mat('#c0392b', 0.6), sg, bev=0.1)
    text('sg_t1', 'KEEP', (0, -0.18, 5.75), 0.8, mat('#ffffff', 0.5), sg, extrude=0.01); text('sg_t2', 'MOVING', (0, -0.18, 4.65), 0.8, mat('#ffffff', 0.5), sg, extrude=0.01)
    W['lights'] = [light('POINT', (41 * math.cos(k / 16 * 6.283 + 0.1), 41 * math.sin(k / 16 * 6.283 + 0.1), 5.5), 300, (1.0, 0.75, 0.45), 0.5, name='lpL') for k in range(0, 16, 2)]
    W['hutL'] = light('POINT', (-18.2, -48.3, 3.6), 600, (1.0, 0.75, 0.45), 1.0, name='hutL')
    return W
