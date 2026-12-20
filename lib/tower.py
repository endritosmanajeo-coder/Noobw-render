# tower.py — "Never press 13": an old apartment tower at night. A brass elevator (sliding doors, button panel whose
# 13th button lights up, floor indicator), the floor hallway (doors with name plates, sconces, carpet, a stairwell that
# only goes up), the tower exterior among the city, and THE ATTENDANT: a tall bellhop whose head is a brass floor dial.
# 2026-12-15
import bpy, math, random
from mathutils import Vector
from studio import *
from funland import bulb, bulb_mat
from snowtown import snow_mat, paper_mat, _n
from bellstreet import plank_mat

def brass(): return mat('#c9a14a', 0.28, metal=1.0)
def carpet_mat():
    return paper_mat('#7b1f2a', '#c9a14a', 'dots', 0.9, 'carpet')

class Elevator:
    def __init__(s, loc=(0, 0, 0)):
        s.root = empty('elev', loc); B = brass(); WD = plank_mat('elwd', '#5a3420', '#3e2414', 3.0); DK = mat('#141012', 0.6)
        part('el_floor', (6.4, 6.4, 0.3), (0, 0, -0.15), mat('#2b2b2b', 0.5), s.root, bev=0.02)
        part('el_ceil', (6.4, 6.4, 0.3), (0, 0, 7.15), mat('#e8dcc0', 0.6), s.root, bev=0.02)
        obj('el_lamp', cyl_mesh(1.2, 0.1, 24), (0, 0, 6.98), (0, 0, 0), s.root, bulb_mat('#fff1d0', 6.0))
        for x in (-3.2, 3.2): part('el_wall', (0.3, 6.4, 7.0), (x, 0, 3.5), WD, s.root, bev=0.02)
        part('el_back', (6.4, 0.3, 7.0), (0, 3.2, 3.5), WD, s.root, bev=0.02)
        part('el_mirror', (4.0, 0.05, 3.2), (0, 3.02, 4.0), mat('#cfd6dc', 0.04, metal=1.0), s.root, bev=0.02)
        for z in (1.2, 1.25): part('el_rail', (5.8, 0.12, 0.12), (0, 2.85, z + 1.8), B, s.root, bev=0.04)
        # front wall with door opening (x -1.6..1.6)
        for x in (-2.45, 2.45): part('el_front', (1.7, 0.3, 7.0), (x, -3.2, 3.5), B, s.root, bev=0.03)
        part('el_lintel', (3.2, 0.3, 1.6), (0, -3.2, 6.2), B, s.root, bev=0.03)
        s.doors = [part('el_door', (1.62, 0.12, 5.4), (x, -3.38, 2.7), mat('#b8913f', 0.22, metal=1.0), s.root, bev=0.02) for x in (-0.8, 0.8)]
        # indicator above the doors (inside and outside): a little lit number
        s.ind_in = text('el_ind', '1', (0, -3.0, 6.25), 0.6, bulb_mat('#ff7a3a', 4.0), s.root, rot=(math.pi / 2, 0, math.pi), extrude=0.01)
        s.ind_out = text('el_indo', '1', (0, -3.4, 6.25), 0.6, bulb_mat('#ff7a3a', 4.0), s.root, extrude=0.01)
        # button panel on the right wall (inside, x=+3.0), 13 buttons; #13 is hidden until it lights up
        s.panel = empty('el_panel', (3.03, -1.6, 3.2), s.root, (0, 0, math.pi / 2))
        part('el_pnl', (1.2, 0.06, 3.0), (0, 0, 0), B, s.panel, bev=0.03); s.btn = {}
        OFF = mat('#efe6cf', 0.4); NUM = mat('#2b2016', 0.6)
        for i in range(1, 14):
            r, c = (i - 1) // 2, (i - 1) % 2; bx = -0.25 + 0.5 * c; bz = -1.15 + 0.36 * r
            b = obj(f'el_b{i}', cyl_mesh(0.13, 0.08, 16), (bx, -0.06, bz), (math.pi / 2, 0, 0), s.panel, OFF)
            t = text(f'el_n{i}', str(i), (bx + 0.21 * (1 if c == 0 else -1) * 0 + (0.0), -0.11, bz - 0.0), 0.11, NUM, s.panel, extrude=0.002)
            t.location.x = bx; t.location.z = bz - 0.03; t.scale = (1, 1, 1); b['t'] = t.name; s.btn[i] = b
        s.on = mat('#ff9a3a', 0.3, emit=6.0); s.on13 = mat('#ff2a2a', 0.3, emit=8.0); s.off = OFF
        s.set13(False)
    def set13(s, vis, lit=False):
        b = s.btn[13]; t = D.objects[b['t']]; sc = (1, 1, 1) if vis else (0, 0, 0); b.scale = sc; t.scale = sc
        b.material_slots[0].material = s.on13 if lit else s.off
    def press(s, i, on=True): s.btn[i].material_slots[0].material = (s.on13 if i == 13 else s.on) if on else s.off
    def open(s, k):
        for d, sg in zip(s.doors, (-1, 1)): d.location.x = sg * (0.8 + 1.55 * k)
    def floor(s, n): s.ind_in.data.body = str(n); s.ind_out.data.body = str(n)

def door(name, loc, rot, plate, parent=None):
    r = empty(name, loc, parent, (0, 0, rot)); WD = plank_mat('dr' + name, '#6b2f1f', '#4a1e12', 2.5)
    part(name + '_fr', (2.8, 0.3, 5.4), (0, 0.05, 2.7), mat('#e8dcc0', 0.6), r, bev=0.03); part(name + '_lf', (2.3, 0.3, 4.9), (0, -0.05, 2.45), WD, r, bev=0.04)
    obj(name + '_kn', sphere_mesh(0.13, 10), (0.85, -0.3, 2.4), (0, 0, 0), r, brass())
    part(name + '_pl', (1.4, 0.06, 0.45), (0, -0.23, 4.0), brass(), r, bev=0.02)
    t = text(name + '_pt', plate, (0, -0.27, 3.95), 0.3, mat('#1a120a', 0.5), r, extrude=0.004); return r, t

def build_hall(rng, y0=-3.4, L=50.0, W=7.0, H=7.0):
    """corridor along x in front of the elevator (doors on the far wall), sconces, carpet, a stairwell up at +x end"""
    D_ = {}; hc = y0 - W / 2; WP = paper_mat('#3f5a4a', '#c9b98a', 'stripes', 1.2, 'wallpaper')
    part('h_floor', (L, W, 0.3), (0, hc, -0.15), carpet_mat(), None, bev=0.01); part('h_ceil', (L, W, 0.3), (0, hc, H + 0.15), mat('#e8dcc0', 0.7), None, bev=0.01)
    part('h_far', (L, 0.3, H), (0, y0 - W, H / 2), WP, None, bev=0.01)
    for x0, x1 in ((-L / 2, -3.2), (3.2, L / 2)): part('h_near', (x1 - x0, 0.3, H), ((x0 + x1) / 2, y0 + 0.15, H / 2), WP, None, bev=0.01)
    part('h_near_top', (6.4, 0.3, 1.0), (0, y0 + 0.15, 6.6), WP, None, bev=0.01)
    part('h_endW', (0.3, W, H), (-L / 2, hc, H / 2), WP, None, bev=0.01)
    for x in range(-int(L / 2) + 2, int(L / 2), 2): part('h_trim', (2.0, 0.08, 0.4), (x, y0 - W + 0.18, 0.2), mat('#e8dcc0', 0.6), None, bev=0.02)
    names = ['KIM', 'ZEKE', 'NOOB', 'PATEL', 'ROSSI', 'OKAFOR', 'LEE']; D_['plates'] = []
    for i, x in enumerate((-19, -13, -7, 7, 13, 19)):
        r, t = door(f'hd{i}', (x, y0 - W + 0.2, 0), math.pi, names[i]); D_['plates'].append((t, names[i]))
    D_['sconces'] = []
    for x in (-22, -16, -10, -4, 4, 10, 16, 22):
        obj('h_sc', sphere_mesh(0.28, 10), (x, y0 - W + 0.5, 5.0), (0, 0, 0), None, bulb_mat('#ffd9a0', 7.0), scale=(1, 0.6, 1.3))
        D_['sconces'].append(light('POINT', (x, y0 - W + 1.0, 5.0), 140, (1.0, 0.78, 0.5), 0.3, name='scL'))
    # stairwell at the +x end: steps that only go UP
    st = empty('stairs', (L / 2 - 4.5, hc, 0)); D_['stairs'] = st
    for k in range(10): part('h_step', (1.0, W - 0.6, 0.6), (k * 0.9 - 3.6, 0, 0.3 + k * 0.6), mat('#5a3a2a', 0.8), st, bev=0.03)
    part('h_stair_sign', (2.6, 0.1, 0.9), (L / 2 - 6.5, y0 - 0.1, 5.9), mat('#1f7a3a', 0.5, emit=2.5), None, bev=0.02)
    text('h_stair_t', 'STAIRS ^', (L / 2 - 6.5, y0 - 0.17, 5.85), 0.45, mat('#ffffff', 0.4, emit=2.0), None, extrude=0.004)
    D_['ceilL'] = [light('AREA', (x, hc, H - 0.2), 220, (1.0, 0.85, 0.65), 2.0, rot=(0, 0, 0), name='hcL') for x in (-15, 0, 15)]
    return D_

def set_plates(D_, all_noob=False):
    for t, n in D_['plates']: t.data.body = 'NOOB' if all_noob else n

class Attendant:
    """a very tall, thin bellhop in a red uniform and pillbox cap; his head is a brass floor dial with a needle"""
    def __init__(s):
        RED = mat('#8e1b1b', 0.55); GLD = brass(); WHT = mat('#f2efe6', 0.6); DK = mat('#120d0b', 0.6)
        s.root = empty('attendant'); s.hip = empty('at_hip', (0, 0, 6.0), s.root); s.chest = empty('at_chest', (0, 0, 0), s.hip)
        part('at_torso', (1.6, 0.9, 3.6), (0, 0, 1.8), RED, s.chest, bev=0.2)
        for z in (0.9, 1.6, 2.3, 3.0): obj('at_btn', sphere_mesh(0.09, 8), (0, -0.47, z), (0, 0, 0), s.chest, GLD)
        for x in (-0.45, 0.45):
            l = empty('at_leg', (x, 0, 0), s.hip); part('at_legm', (0.5, 0.55, 6.0), (0, 0, -3.0), DK, l, bev=0.1)
        s.sh = {}; s.el = {}
        for side, x in (('L', -1.0), ('R', 1.0)):
            sh = empty('at_sh' + side, (x, 0, 3.3), s.chest); part('at_ua', (0.4, 0.45, 2.8), (0, 0, -1.4), RED, sh, bev=0.1); el = empty('at_el' + side, (0, 0, -2.8), sh)
            part('at_fa', (0.36, 0.4, 2.6), (0, 0, -1.3), RED, el, bev=0.1); part('at_glove', (0.5, 0.35, 0.7), (0, 0, -2.85), WHT, el, bev=0.15)
            for f in range(4): part('at_fg', (0.1, 0.1, 0.9), ((f - 1.5) * 0.12, 0, -3.5), WHT, el, bev=0.04)
            s.sh[side] = sh; s.el[side] = el
        s.neck = empty('at_neck', (0, 0, 3.6), s.chest); obj('at_neckm', cyl_mesh(0.18, 1.8, 10), (0, 0, 0.9), (0, 0, 0), s.neck, WHT)
        s.head = empty('at_head', (0, 0, 2.6), s.neck)
        obj('at_dial', cyl_mesh(1.25, 0.35, 40, 0.06), (0, 0, 0), (math.pi / 2, 0, 0), s.head, GLD)
        obj('at_face', cyl_mesh(1.05, 0.05, 40), (0, -0.2, 0), (math.pi / 2, 0, 0), s.head, mat('#efe3c2', 0.5))
        for k in range(13):
            a = math.pi * (0.92 - 0.84 * k / 12); x, z = 0.82 * math.cos(a), 0.82 * math.sin(a) - 0.15
            text('at_num', str(k + 1), (x, -0.25, z), 0.16 if k < 12 else 0.2, mat('#2b2016', 0.5) if k < 12 else mat('#c0392b', 0.4, emit=2.0), s.head, extrude=0.003)
        s.needle = empty('at_needle', (0, -0.27, -0.15), s.head); part('at_ndl', (0.06, 0.03, 0.8), (0, 0, 0.4), DK, s.needle, bev=0.01)
        obj('at_hub', sphere_mesh(0.1, 10), (0, -0.27, -0.15), (0, 0, 0), s.head, GLD)
        cap = empty('at_cap', (0, 0, 1.2), s.head, (0.15, 0, 0)); obj('at_capm', cyl_mesh(0.8, 0.7, 24, 0.05), (0, 0, 0.35), (0, 0, 0), cap, RED)
        obj('at_capb', cyl_mesh(0.82, 0.12, 24), (0, 0, 0.05), (0, 0, 0), cap, GLD); obj('at_strap', torus_mesh(0.9, 0.03), (0, 0, -0.5), (math.pi / 2, 0, 0), cap, DK)
    def place(s, x, y, z=0.0, yaw=0.0, scale=1.0): s.root.location = (x, y, z); s.root.rotation_euler = (0, 0, yaw); s.root.scale = (scale,) * 3
    def pose(s, lean=0.0, tilt=0.0, hyaw=0.0, hup=0.0, armL=(0.1, 0.1, 0.2), armR=(0.1, 0.1, 0.2), floor=1.0, bow=0.0):
        s.chest.rotation_euler = (lean + bow, 0, 0); s.neck.rotation_euler = (-hup, tilt, hyaw)
        for side, (a, o, e) in (('L', armL), ('R', armR)): sg = -1 if side == 'L' else 1; s.sh[side].rotation_euler = (-a, sg * o, 0); s.el[side].rotation_euler = (-e, 0, 0)
        s.needle.rotation_euler = (0, -(math.pi * (0.92 - 0.84 * (floor - 1) / 12) - math.pi / 2), 0)
    def hide(s): s.root.location = (0, 0, -900)

def build_exterior(rng, loc=(0, 160, 0)):
    """the tower among dark city blocks: lit windows, a lit 13th row that shouldn't exist"""
    r = empty('ext', loc); BR = mat('#3a2a2a', 0.85); WIN = bulb_mat('#ffcc7a', 3.5); DKW = mat('#10141c', 0.3)
    part('tw_body', (18, 14, 54), (0, 0, 27), BR, r, bev=0.2); part('tw_top', (19, 15, 1.2), (0, 0, 54.6), mat('#2a1e1e', 0.8), r, bev=0.1)
    wins = {}
    for fl in range(1, 14):
        for c in range(5):
            m = WIN if (fl == 13 or rng.random() < 0.55) else DKW
            wins[(fl, c)] = part('tw_win', (1.6, 0.2, 2.0), (-6.4 + c * 3.2, -7.05, fl * 4.0 + 0.4), m, r, bev=0.05)
    for i in range(14):
        x = rng.uniform(-90, 90); y = rng.uniform(25, 110) * rng.choice([-1, 1]); h = rng.uniform(15, 45)
        if abs(x) < 20 and abs(y) < 30: continue
        part('city', (rng.uniform(12, 22), rng.uniform(12, 22), h), (x, y, h / 2), mat('#1c1f2a', 0.9), r, bev=0.1)
        for k in range(int(h // 6)): part('cwin', (1.4, 0.2, 1.6), (x + rng.uniform(-4, 4), y - 6.2, 3 + k * 5.5), WIN if rng.random() < 0.4 else DKW, r, bev=0.03)
    part('ground', (400, 400, 0.4), (0, 0, -0.2), snow_mat(), r, bev=0.0)
    return r, wins
