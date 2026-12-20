# sleepover.py — "On Christmas Eve, keep your eyes closed": a kids' bedroom on Christmas Eve (two beds, a blindfolded dog,
# fairy lights, moonlit window, the door to a dark hallway) and THE PEEKER: a tall pale thing in a dark robe and a drooping
# elf hat that leans over every bed with a lantern. 2026-12-14
import bpy, math, random
from mathutils import Vector
from studio import *
from funland import bulb, bulb_mat, set_bulbs
from snowtown import snow_mat, paper_mat, _n
from bellstreet import plank_mat
def bed(name, loc, blanket, yaw=0.0):
    r = empty(name, loc, None, (0, 0, yaw)); WD = plank_mat(name + 'wd', '#7a4e2c', '#5a3820', 2.5)
    part(name + '_frame', (3.4, 6.4, 1.0), (0, 0, 0.5), WD, r, bev=0.08); part(name + '_head', (3.6, 0.35, 3.0), (0, 3.2, 1.5), WD, r, bev=0.1)
    part(name + '_foot', (3.6, 0.35, 1.7), (0, -3.2, 0.85), WD, r, bev=0.1); part(name + '_matt', (3.1, 6.0, 0.5), (0, 0, 1.25), mat('#f4f1ea', 0.8), r, bev=0.15)
    pil = part(name + '_pillow', (2.2, 1.0, 0.45), (0, 2.3, 1.7), mat('#ffffff', 0.85), r, bev=0.2)
    bl = part(name + '_blanket', (3.3, 4.0, 0.3), (0, -0.9, 1.6), paper_mat(blanket, '#f4f1ea', 'stripes', 1.4, name + '_blk'), r, bev=0.12)
    return dict(root=r, pillow=pil, blanket=bl)
def elf_hat(parent, loc, k=1.0, rot=(0, 0, 0), name='elfhat'):
    h = empty(name, loc, parent, rot); G = mat('#1e8449', 0.6); Wt = mat('#f4f1ea', 0.8)
    obj(name + '_band', torus_mesh(0.95 * k, 0.2 * k), (0, 0, 0), (0, 0, 0), h, Wt); t1 = empty(name + '_t1', (0, 0, 0.1 * k), h)
    obj(name + '_c1', cone_mesh(0.95 * k, 0.45 * k, 1.4 * k, 16), (0, 0, 0.7 * k), (0, 0, 0), t1, G); t2 = empty(name + '_t2', (0, 0, 1.4 * k), t1, (0.6, 0, 0))
    obj(name + '_c2', cone_mesh(0.45 * k, 0.05 * k, 1.5 * k, 12), (0, 0, 0.75 * k), (0, 0, 0), t2, G); obj(name + '_pom', sphere_mesh(0.22 * k, 10), (0, 0, 1.5 * k), (0, 0, 0), t2, Wt)
    return h
def dog(loc, yaw=0.0):
    r = empty('dog', loc, None, (0, 0, yaw)); B = mat('#c58b4a', 0.8); Dk = mat('#2b1d14', 0.7)
    part('dbody', (1.4, 2.4, 1.1), (0, 0, 0.75), B, r, bev=0.3); part('dhead', (1.0, 1.0, 0.9), (0, -1.5, 1.2), B, r, bev=0.25); part('dsnout', (0.6, 0.5, 0.45), (0, -2.05, 1.05), B, r, bev=0.15)
    part('dnose', (0.2, 0.12, 0.15), (0, -2.32, 1.18), Dk, r, bev=0.04)
    for x in (-0.42, 0.42): part('dear', (0.25, 0.4, 0.6), (x, -1.4, 1.55), Dk, r, rot=(0, x * 0.6, 0), bev=0.1)
    part('dblind', (1.08, 0.9, 0.28), (0, -1.55, 1.35), mat('#2c3e50', 0.7), r, bev=0.08)
    for x, y in ((-0.45, -0.8), (0.45, -0.8), (-0.45, 0.8), (0.45, 0.8)): part('dleg', (0.3, 0.3, 0.5), (x, y, 0.25), B, r, bev=0.08)
    part('dbed', (2.6, 3.4, 0.35), (0, -0.3, 0.17), mat('#7d3c98', 0.9), r, bev=0.15); return r
class Peeker:
    """tall pale thing in a dark robe and a drooping elf hat; eyes stitched shut in a calm smile; holds a lantern"""
    def __init__(s):
        ROBE = mat('#1a1622', 0.9); SK = mat('#aeb4b0', 0.6); DK = mat('#141012', 0.7); LG = mat('#ffcf7a', 0.3, emit=9.0)
        s.root = empty('peeker'); s.hip = empty('pk_hip', (0, 0, 5.4), s.root); s.chest = empty('pk_chest', (0, 0, 0), s.hip)
        obj('pk_robe', cone_mesh(1.7, 0.6, 8.6, 14), (0, 0, 1.0), (0, 0, 0), s.chest, ROBE, scale=(1, 0.8, 1))
        s.neck = empty('pk_neck', (0, 0, 5.3), s.chest); obj('pk_neckm', cyl_mesh(0.26, 1.6, 8), (0, 0, 0.8), (0, 0, 0), s.neck, SK)
        s.head = empty('pk_head', (0, 0, 1.9), s.neck); obj('pk_skull', sphere_mesh(1.0, 20), (0, 0, 0.3), (0, 0, 0), s.head, SK, scale=(0.78, 0.74, 1.55))
        def arc(cx, cz, r, a0, a1, n, w, nm):
            for k in range(n):
                a = a0 + (a1 - a0) * k / (n - 1); a2 = a0 + (a1 - a0) * (k + 0.5) / (n - 1)
                part(nm, (w, 0.08, 0.06), (cx + math.cos(a) * r, -0.74 + 0.08 * abs(math.cos(a)) * 0, cz + math.sin(a) * r), DK, s.head, rot=(0, -a - math.pi / 2, 0), bev=0.02)
        for x in (-0.3, 0.3): arc(x, 0.72, 0.2, math.pi * 1.1, math.pi * 1.9, 5, 0.1, 'pk_lid')        # eyes stitched shut, smiling
        arc(0, 0.55, 0.62, math.pi * 1.08, math.pi * 1.92, 11, 0.16, 'pk_smile')                    # a smile from ear to ear
        obj('pk_nose', cone_mesh(0.12, 0.02, 0.9, 8), (0, -0.95, 0.35), (math.pi / 2 + 0.25, 0, 0), s.head, SK)
        for x in (-1, 1): obj('pk_ear', cone_mesh(0.28, 0.02, 1.4, 8), (x * 0.95, 0, 0.5), (0, x * 1.25, 0), s.head, SK)
        s.hat = elf_hat(s.head, (0, 0, 1.45), 1.15, (0.25, 0, 0), 'pk_hat'); obj('pk_hbell', sphere_mesh(0.26, 10), (0, 0, 0), (0, 0, 0), D.objects['pk_hat_pom'], mat('#c99a2e', 0.25, metal=0.9))
        s.sh = {}; s.el = {}
        for side, x in (('L', -1.05), ('R', 1.05)):
            sh = empty('pk_sh' + side, (x, 0, 4.9), s.chest); part('pk_ua', (0.4, 0.4, 3.6), (0, 0, -1.8), ROBE, sh, bev=0.12); el = empty('pk_el' + side, (0, 0, -3.6), sh)
            part('pk_fa', (0.32, 0.32, 3.3), (0, 0, -1.65), ROBE, el, bev=0.1)
            for f in range(4): part('pk_fg', (0.09, 0.09, 1.4), ((f - 1.5) * 0.12, 0, -3.9), SK, el, rot=(0, (f - 1.5) * 0.15, 0), bev=0.03)
            s.sh[side] = sh; s.el[side] = el
        lp = empty('pk_lant', (0, 0, -4.6), s.el['R']); s.lant = lp; part('pk_lh', (0.06, 0.06, 0.7), (0, 0, -0.35), DK, lp)
        part('pk_lbox', (0.7, 0.7, 0.9), (0, 0, -1.15), DK, lp, bev=0.05); obj('pk_lglow', sphere_mesh(0.28, 12), (0, 0, -1.15), (0, 0, 0), lp, LG)
        s.light = light('POINT', (0, 0, -900), 0, (1.0, 0.72, 0.38), 0.4, name='lanternL')
    def place(s, x, y, z=0.0, yaw=0.0, scale=1.0): s.root.location = (x, y, z); s.root.rotation_euler = (0, 0, yaw); s.root.scale = (scale,) * 3
    def pose(s, hz=5.4, lean=0.0, tilt=0.0, hyaw=0.0, hup=0.0, armL=(0.1, 0.1, 0.2), armR=(0.9, 0.15, 0.4), twist=0.0, lamp=1.0):
        s.hip.location = (0, 0, hz); s.chest.rotation_euler = (lean, 0, twist); s.neck.rotation_euler = (-hup - lean * 0.6, tilt, hyaw)
        for side, (a, o, e) in (('L', armL), ('R', armR)): sg = -1 if side == 'L' else 1; s.sh[side].rotation_euler = (-a, sg * o, 0); s.el[side].rotation_euler = (-e, 0, 0)
        s.lant.rotation_euler = (-(armR[0] - armR[2]) * 0.9 + lean * 0.5, 0, 0)
        bpy.context.view_layer.update(); s.light.location = D.objects['pk_lglow'].matrix_world.translation; s.light.data.energy = 900 * lamp
    def hide(s): s.root.location = (0, 0, -900); s.light.data.energy = 0
def build_sleepover(rng):
    W = {}; R = empty('room'); WALL = mat('#2a3550', 0.85); FL = plank_mat('floor2', '#6e4a2e', '#4e3220', 1.0); TRIM = mat('#efe6d6', 0.6)
    part('floor', (12, 10, 0.2), (0, 0, -0.1), FL, R, bev=0.01); part('ceil', (12, 10, 0.2), (0, 0, 6.6), mat('#2e3b52', 0.9), R)
    part('wN', (12.4, 0.3, 6.6), (0, 5.15, 3.3), WALL, R, bev=0.01); part('wW', (0.3, 10, 6.6), (-6.15, 0, 3.3), WALL, R, bev=0.01)
    for (y0, y1, z0, z1) in ((-5.3, -1.2, 0, 6.6), (1.2, 5.3, 0, 6.6), (-1.2, 1.2, 0, 1.8), (-1.2, 1.2, 4.8, 6.6)): part('wE', (0.3, y1 - y0, z1 - z0), (6.15, (y0 + y1) / 2, (z0 + z1) / 2), WALL, R, bev=0.01)
    for (x0, x1, z0, z1) in ((-6.3, -1.1, 0, 6.6), (1.1, 6.3, 0, 6.6), (-1.1, 1.1, 4.2, 6.6)): part('wS', (x1 - x0, 0.3, z1 - z0), ((x0 + x1) / 2, -5.15, (z0 + z1) / 2), WALL, R, bev=0.01)
    W['door'] = empty('doorh', (-1.05, -5.15, 0), R); part('door', (2.1, 0.15, 4.15), (1.05, 0, 2.08), mat('#8a7a66', 0.6), W['door'], bev=0.04); part('dknob', (0.18, 0.25, 0.18), (1.85, -0.12, 2.0), mat('#c99a2e', 0.3, metal=0.9), W['door'])
    part('hall', (8, 8, 0.2), (0, -9.4, -0.1), FL, R); part('hallw', (8, 0.3, 6.6), (0, -13.3, 3.3), mat('#20283a', 0.9), R); part('hallc', (8, 8, 0.2), (0, -9.4, 6.6), mat('#20283a', 0.9), R)
    part('hallwW', (0.3, 8, 6.6), (-4.1, -9.4, 3.3), mat('#20283a', 0.9), R); part('hallwE', (0.3, 8, 6.6), (4.1, -9.4, 3.3), mat('#20283a', 0.9), R)
    part('wglass', (0.08, 2.4, 3.0), (6.1, 0, 3.3), mat('#9fb8d8', 0.1, 0.6, alpha=1.0), R) if False else None
    part('sill', (0.6, 2.8, 0.2), (5.9, 0, 1.8), TRIM, R, bev=0.03); part('wbar', (0.12, 0.12, 3.0), (6.1, 0, 3.3), TRIM, R)
    W['bedN'] = bed('bedN', (-3.3, 1.4, 0), '#2980b9'); W['bedO'] = bed('bedO', (3.0, 1.4, 0), '#27ae60')
    W['hat'] = elf_hat(None, (3.0, 3.75, 2.2), 0.45, (0.5, 0, 0.3), 'pillowhat'); W['hat'].location = (0, 0, -900)
    W['dog'] = dog((-0.2, 3.2, 0), 0.4)
    part('rug', (5, 3.2, 0.05), (-0.2, -1.8, 0.03), mat('#8e44ad', 0.9), R, bev=0.02)
    W['lights'] = []
    for i in range(44): t = i / 43; x = -5.9 + 11.8 * t; W['lights'].append(bulb((x, 4.95, 6.0 - 0.3 * math.sin(t * math.pi * 6) ** 2), R, ['#ffd27a', '#ff6b6b', '#7fd6ff', '#9dff8a'][i % 4], 0.09))
    obj('nightl', sphere_mesh(0.3, 12), (-0.2, 4.7, 2.4), (0, 0, 0), R, mat('#ffe9a8', 0.3, emit=4.0)); W['nightL'] = light('POINT', (-0.2, 4.3, 2.4), 0, (1.0, 0.85, 0.55), 0.5, name='nightL')
    W['moonL'] = light('AREA', (12, 0, 6), 0, (0.55, 0.68, 1.0), 3, name='moonL'); W['moonL'].rotation_euler = (0, math.radians(-75), 0)
    W['hallL'] = light('POINT', (0, -10, 5.5), 0, (1.0, 0.7, 0.4), 1, name='hallL')
    for y in (-3.6, 3.6): part('poster', (0.05, 1.6, 2.2), (-5.98, y, 4.0), paper_mat(['#f1c40f', '#e74c3c'][y > 0], '#2c3e50', 'dots', 4.0, f'post{y}'), R)
    S = snow_mat(); obj('outside', quad_mesh(40, 20), (14, 0, 0.5), (0, 0, math.pi / 2), None, S)
    return W
