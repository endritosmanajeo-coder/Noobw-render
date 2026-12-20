# advent.py — "The 25th Door": a cosy Christmas living room at night with a giant advent calendar that has one door too many,
# a cardboard world inside door 25 (a calendar with 26 doors), and a giant calendar whose door 21 holds Noob's whole house.
# 2026-12-20. Original designs only.
import math, random
import numpy as np
from mathutils import Vector, Quaternion
import bpy
import cairocffi as cairo
from studio import *
from mailtown import tri_prism, win_mat, set_windows, htext, HAND
from bellstreet import plank_mat
import wardrobe as WD

CARD = '#c9b08a'

# ---------------------------------------------------------------- the creature's eye (texture with lids)
def eye_img(o=1.0, look=(0.0, 0.0), size=384):
    s, c = surf(size, size); S = size / 256.0; c.scale(S, S); lx, ly = look[0] * 22, look[1] * 16
    def rad(cx, cy, r, col, a0, a1=0.0):
        g = cairo.RadialGradient(cx, cy, 0, cx, cy, r); g.add_color_stop_rgba(0, *col, a0); g.add_color_stop_rgba(1, *col, a1); c.set_source(g); c.arc(cx, cy, r, 0, 6.283); c.fill()
    rad(128, 128, 128, (0.02, 0.01, 0.01), 1.0, 0.85)                                    # the dark inside of the calendar
    if o > 0.03:
        c.save(); c.translate(128, 128); c.scale(104, 70 * o); c.arc(0, 0, 1, 0, 6.283); c.restore(); c.save(); c.clip_preserve()
        c.set_source_rgb(0.88, 0.84, 0.7); c.fill()
        r_ = random.Random(3)
        for k in range(10):
            a = r_.uniform(0, 6.283); c.move_to(128 + math.cos(a) * 104, 128 + math.sin(a) * 70)
            c.curve_to(128 + math.cos(a) * 70, 128 + math.sin(a) * 40, 128 + lx + math.cos(a) * 46, 128 + ly + math.sin(a) * 34, 128 + lx + math.cos(a) * 36, 128 + ly + math.sin(a) * 28)
            c.set_source_rgba(0.6, 0.06, 0.06, 0.8); c.set_line_width(2.2); c.stroke()
        c.set_source_rgb(0.35, 0.22, 0.08); c.arc(128 + lx, 128 + ly, 40, 0, 6.283); c.fill()        # amber iris
        c.set_source_rgb(0.0, 0.0, 0.0); c.arc(128 + lx, 128 + ly, 10, 0, 6.283); c.fill()           # pinprick pupil
        c.set_source_rgba(1, 1, 1, 0.9); c.arc(128 + lx - 12, 128 + ly - 13, 6, 0, 6.283); c.fill()
        c.restore()
        c.save(); c.translate(128, 128); c.scale(104, 70 * o); c.arc(0, 0, 1, math.pi, 2 * math.pi); c.restore(); c.set_source_rgb(0.1, 0.07, 0.05); c.set_line_width(8); c.stroke()
    return to_rgba(s)

class CalEye:
    def __init__(s, name, size=1.0):
        s.cache = {}; s.key = None; im = bimg(name + '_e0', eye_img(0)); s.m, s.t = img_mat(im, 0.6, 2.6, name='im_' + name)
        s.obj = obj(name, quad_mesh(size, size), (0, -900, 0), (0, 0, 0), None, s.m)
    def set(s, o, look=(0, 0)):
        k = (round(o * 10) / 10, round(look[0] * 5) / 5, round(look[1] * 5) / 5)
        if k == s.key: return
        if k not in s.cache: s.cache[k] = bimg(f'eye{len(s.cache)}', eye_img(k[0], (k[1], k[2])))
        s.t.image = s.cache[k]; s.key = k

# ---------------------------------------------------------------- the advent calendar
def calendar(name, loc, S=1.0, n_small=24, top_num='25', extra=None, yaw=0.0, rng=None):
    """house-shaped calendar, front at -y. Returns dict: root, doors{num: hinge}, holes{num: hole obj}, top (hinge of the big door), size info."""
    rng = rng or random.Random(4); R = empty(name, loc, None, (0, 0, yaw)); R.scale = (S, S, S)
    BODY = WD.pattern_mat('stars', '#9e1b1b', '#e8c04a', 2.2); ROOF = WD.pattern_mat('plain', '#2e5e3e'); DOOR = [WD.pattern_mat('plain', '#b8322c'), WD.pattern_mat('plain', '#2f6b47'), WD.pattern_mat('plain', '#c99a2e')]
    NUM = mat('#f6ecd2', 0.4); HOLE = mat('#120a07', 0.9); TAB = mat('#e8c04a', 0.4)
    W_, H_, D_ = 6.0, 4.6, 1.2
    part(name + '_body', (W_, D_, H_), (0, 0, H_ / 2), BODY, R, bev=0.08)
    tri_prism(name + '_gab', W_, 2.3, D_, (0, 0, H_), BODY, R)
    for sd in (-1, 1): part(name + '_rf', (math.hypot(W_ / 2 + 0.3, 2.5), D_ + 0.3, 0.16), (sd * (W_ / 4 + 0.05), 0, H_ + 1.2), ROOF, R, rot=(0, sd * -math.atan2(2.5, W_ / 2 + 0.3), 0), bev=0.04)
    nums = list(range(1, n_small + 1)); rng.shuffle(nums)
    for want, slot in ((5, 2), (12, 4), (18, 7), (21, 15)):                  # story doors where a small kid can reach them
        if want in nums and slot < len(nums): i_ = nums.index(want); nums[i_], nums[slot] = nums[slot], nums[i_]
    doors = {}; holes = {}
    cols, rows = 6, 4; dw, dh = 0.74, 0.84
    for k, num in enumerate(nums):
        cx = -W_ / 2 + 0.55 + (k % cols) * ((W_ - 1.1) / (cols - 1)); cz = 0.6 + (k // cols) * 1.05
        holes[num] = part(f'{name}_hole{num}', (dw - 0.06, 0.02, dh - 0.06), (cx, -D_ / 2 - 0.005, cz), HOLE, R, bev=0.0)
        hg = empty(f'{name}_hg{num}', (cx - dw / 2, -D_ / 2 - 0.035, cz), R)
        dp = part(f'{name}_dr{num}', (dw, 0.05, dh), (dw / 2, 0, 0), DOOR[num % 3], hg, bev=0.02)
        text(f'{name}_n{num}', str(num), (dw / 2, -0.04, 0.0), 0.42, NUM, hg, extrude=0.01)
        part(f'{name}_tab{num}', (0.1, 0.06, 0.18), (dw - 0.06, -0.05, 0), TAB, hg, bev=0.02)
        doors[num] = hg
    # the BIG door at the top (in the gable)
    tz = H_ + 0.85
    holes[top_num] = part(f'{name}_holeT', (1.15, 0.02, 1.15), (0, -D_ / 2 - 0.005, tz), HOLE, R, bev=0.0)
    th = empty(f'{name}_hgT', (-0.62, -D_ / 2 - 0.04, tz), R)
    tp = part(f'{name}_drT', (1.24, 0.07, 1.24), (0.62, 0, 0), WD.pattern_mat('plain', '#6b1020'), th, bev=0.03)
    text(f'{name}_nT', top_num, (0.62, -0.05, 0.0), 0.62, mat('#ffe9a8', 0.3, emit=0.6), th, extrude=0.015)
    return dict(root=R, doors=doors, holes=holes, top=th, top_panel=tp, topz=tz, W=W_, H=H_, D=D_)

def tape_x(name, parent, loc, s=1.0):
    T = mat('#d9cba0', 0.6, alpha=0.92)
    for a in (0.78, -0.78): part(name, (1.5 * s, 0.02, 0.22 * s), loc, T, parent, rot=(0, a, 0), bev=0.0)

class Fingers:
    """long, thin, jointed cardboard-coloured fingers that curl out of a gap"""
    def __init__(s, name, n=4, seg=3, L=0.55, r=0.07):
        s.root = empty(name); s.f = []; SK = mat('#d8c7a8', 0.7); NL = mat('#3a2a22', 0.4)
        for i in range(n):
            base = empty(f'{name}{i}', (0, 0, 0), s.root); j = base; js = []
            for k in range(seg):
                part(f'{name}{i}s{k}', (r * 2, r * 2, L), (0, 0, L / 2), SK, j, bev=r * 0.6)
                if k == seg - 1: part(f'{name}{i}nl', (r * 1.7, r * 0.9, r * 1.4), (0, -r * 0.7, L - r * 0.4), NL, j, bev=0.02)
                nj = empty(f'{name}{i}j{k}', (0, 0, L), j); js.append(j); j = nj
            s.f.append((base, js))
    def pose(s, loc, spread=0.35, out=1.0, curl=0.6, wig=0.0, T=0.0, aim=(0, -1, 0.3)):
        s.root.location = loc; q = Vector(aim).normalized().to_track_quat('Z', 'Y'); s.root.rotation_euler = q.to_euler()
        n = len(s.f)
        for i, (base, js) in enumerate(s.f):
            base.location = ((i - (n - 1) / 2) * spread * 0.6, 0, 0); base.rotation_euler = (0, (i - (n - 1) / 2) * spread * 0.4, 0)
            base.scale = (1, 1, max(0.001, out))
            for k, j in enumerate(js):
                if k == 0: continue
                j.rotation_euler = (curl * (0.6 + 0.4 * k) + 0.15 * math.sin(T * 6 + i + k) * wig, 0, 0)
    def hide(s): s.root.location = (0, -900, 0)

# ---------------------------------------------------------------- the living room
def christmas_tree(name, loc, W):
    R = empty(name, loc); G = mat('#1d4a2f', 0.85); TK = mat('#4a2f1e', 0.9)
    obj(name + '_tk', cyl_mesh(0.3, 1.0, 10), (0, 0, 0.5), (0, 0, 0), R, TK)
    for k, (r1, z) in enumerate(((2.3, 1.6), (1.9, 2.9), (1.45, 4.1), (1.0, 5.2))): obj(name + f'_c{k}', cone_mesh(r1, 0.2, 1.9, 24), (0, 0, z), (0, 0, 0), R, G)
    obj(name + '_star', cone_mesh(0.45, 0.0, 0.25, 5), (0, 0, 6.3), (math.pi / 2, 0, 0), R, mat('#ffd34a', 0.3, emit=8.0), scale=(1, 1, 1))
    rng = random.Random(8); W['baubles'] = []; W['bulbs'] = []
    COLS = ['#d1242f', '#e8c04a', '#2c6fd6', '#c0c0c8']
    for i in range(26):
        h = rng.uniform(1.2, 5.4); rr = 2.25 * (1 - (h - 0.8) / 5.6) + 0.15; a = rng.uniform(0, 6.283)
        b = obj(name + f'_b{i}', sphere_mesh(0.2, 18), (rr * math.cos(a), rr * math.sin(a), h), (0, 0, 0), R, mat(COLS[i % 4], 0.08, spec=0.9, metal=0.85)); W['baubles'].append(b)
    BC = ['#ff4d4d', '#ffd34a', '#4dd2ff', '#7dff6a', '#ff8af2']
    for i in range(60):
        u = i / 60; h = 0.9 + u * 4.9; rr = 2.3 * (1 - (h - 0.8) / 5.6) + 0.1; a = u * 6.283 * 5
        W['bulbs'].append(obj(name + f'_l{i}', sphere_mesh(0.06, 8), (rr * math.cos(a), rr * math.sin(a), h), (0, 0, 0), R, mat(BC[i % 5], 0.3, emit=9.0)))
    W['treeL'] = [light('POINT', (loc[0] + 0.6 * math.cos(k * 2.1), loc[1] + 0.6 * math.sin(k * 2.1), loc[2] + 1.5 + k * 1.3), 60, c_, 0.8, name=name + 'L') for k, c_ in enumerate(((1, 0.55, 0.3), (0.5, 0.7, 1), (1, 0.4, 0.5)))]
    for i, (dx, dy, sz, c1, c2) in enumerate(((1.4, -1.6, 0.9, '#2c6fd6', '#ffffff'), (-1.2, -1.8, 0.7, '#d1242f', '#ffd34a'), (0.2, -2.3, 0.6, '#2f6b47', '#d1242f'))):
        g = part(name + f'_gift{i}', (sz, sz, sz * 0.8), (loc[0] + dx, loc[1] + dy, sz * 0.4), WD.pattern_mat('stripes', c1, c2, 3.0), None, bev=0.04)
        part(name + f'_rb{i}', (sz + 0.02, 0.12, sz * 0.82), (loc[0] + dx, loc[1] + dy, sz * 0.4), mat(c2, 0.4), None, bev=0.01)
    return R

def sofa(name, loc, yaw, col='#5b4a8a'):
    R = empty(name, loc, None, (0, 0, yaw)); F = WD.pattern_mat('knit', col)
    part(name + '_seat', (5.4, 2.2, 0.9), (0, 0, 0.75), F, R, bev=0.25, seg=3); part(name + '_back', (5.4, 0.8, 1.8), (0, 1.2, 1.5), F, R, bev=0.3, seg=3)
    for sd in (-1, 1): part(name + '_arm', (0.7, 2.4, 1.3), (sd * 2.9, 0.1, 1.05), F, R, bev=0.28, seg=3)
    for sd in (-1, 1): part(name + '_cush', (2.5, 2.0, 0.35), (sd * 1.3, -0.05, 1.35), WD.pattern_mat('plain', col), R, bev=0.15, seg=3)
    return R

def fireplace(name, loc, yaw, W):
    R = empty(name, loc, None, (0, 0, yaw)); ST = noise_mat('#8a7d74', '#6e635c', 0.7, 0.9, 'fpstone')
    part(name + '_l', (1.0, 1.2, 3.4), (-1.9, 0, 1.7), ST, R, bev=0.06); part(name + '_r', (1.0, 1.2, 3.4), (1.9, 0, 1.7), ST, R, bev=0.06)
    part(name + '_t', (4.8, 1.2, 1.0), (0, 0, 3.4), ST, R, bev=0.06); part(name + '_mantel', (5.6, 1.6, 0.3), (0, -0.1, 4.0), mat('#5a3a24', 0.6), R, bev=0.05)
    part(name + '_back', (2.8, 0.2, 2.9), (0, 0.5, 1.45), mat('#1a1210', 0.9), R)
    W['fire'] = []
    for k, (x, h, c) in enumerate(((-0.5, 1.3, '#ff8a1f'), (0.25, 1.7, '#ffb347'), (0.7, 1.1, '#ff6a00'))):
        W['fire'].append(obj(name + f'_fl{k}', cone_mesh(0.42, 0.0, h, 10), (x, 0.1, 0.45 + h / 2), (0, 0, 0), R, mat(c, 0.5, emit=10.0)))
    for k in range(3): part(name + f'_log{k}', (1.8, 0.35, 0.35), (0, 0.1, 0.25), mat('#3b2716', 0.9), R, rot=(0, 0, 0.5 * (k - 1)), bev=0.1)
    for k, c in enumerate(('#c0392b', '#2f6b47', '#c0392b')):                 # stockings
        st = part(name + f'_sk{k}', (0.6, 0.25, 1.0), (-1.6 + k * 1.6, -0.75, 3.35), WD.pattern_mat('plain', c), R, bev=0.1)
        part(name + f'_skc{k}', (0.68, 0.3, 0.25), (-1.6 + k * 1.6, -0.75, 3.85), WD.pattern_mat('knit', '#f4f1ea'), R, bev=0.08)
    W['fireL'] = light('POINT', (loc[0], loc[1], 1.4), 350, (1.0, 0.5, 0.18), 0.8, name='fireL')
    return R

def window(name, loc, yaw, W):
    R = empty(name, loc, None, (0, 0, yaw)); FR = mat('#e8e2d4', 0.5)
    obj(name + '_sky', quad_mesh(3.6, 3.0), (0, 0.15, 0), (0, 0, 0), R, mat('#1c2a52', 0.9, emit=0.9))
    for x in (-1.85, 0, 1.85): part(name + '_v', (0.16, 0.2, 3.2), (x, 0, 0), FR, R, bev=0.02)
    for z in (-1.55, 0, 1.55): part(name + '_h', (3.86, 0.2, 0.16), (0, 0, z), FR, R, bev=0.02)
    part(name + '_sill', (4.3, 0.7, 0.18), (0, -0.3, -1.65), FR, R, bev=0.03)
    for k in range(4): part(name + '_snow', (0.9, 0.3, 0.12), (-1.35 + k * 0.9, 0.0, -1.48), mat('#f4f8ff', 0.8), R, bev=0.06)
    return R

def build_livingroom(rng):
    W = {}
    part('floor', (22, 18, 0.2), (0, 6, -0.1), plank_mat('lr_planks', '#7a4e2c', '#5a3820', 1.2), None, bev=0.0)
    WP = WD.pattern_mat('stripes', '#7b3d3d', '#6c3434', 1.1)
    part('wall_back', (22, 0.3, 9.5), (0, 15, 4.75), WP, None, bev=0.0)
    part('wall_left', (0.3, 18, 9.5), (-11, 6, 4.75), WP, None, bev=0.0); part('wall_right', (0.3, 18, 9.5), (11, 6, 4.75), WP, None, bev=0.0)
    part('ceil', (22, 18, 0.2), (0, 6, 9.6), mat('#3a2a26', 0.9), None, bev=0.0)
    for x in (-11, 11): part('base', (0.4, 18, 0.5), (x * 0.98, 6, 0.25), mat('#e8e2d4', 0.6), None, bev=0.02)
    part('base_b', (22, 0.4, 0.5), (0, 14.8, 0.25), mat('#e8e2d4', 0.6), None, bev=0.02)
    obj('rug', cyl_mesh(4.2, 0.06, 48), (0, 6.5, 0.03), (0, 0, 0), None, WD.pattern_mat('stripes', '#7a1f2b', '#caa45a', 0.9), scale=(1.5, 1, 1))
    part('cabinet', (7.6, 2.2, 1.6), (0, 13.4, 0.8), plank_mat('cab', '#5a3a24', '#47301d', 2.0), None, bev=0.06)
    W['cal'] = calendar('cal', (0, 13.6, 1.6), 1.0, rng=random.Random(4))
    tape_x('tape', W['cal']['root'], (0, -0.68, W['cal']['topz']), 0.9)
    W['note'] = part('note', (1.6, 0.02, 1.1), (2.0, 12.75, 1.62), mat('#f4ecd8', 0.8), None, rot=(math.pi / 2, 0, 0.12), bev=0.0)
    W['tree'] = christmas_tree('tree', (-7.6, 11.2, 0), W)
    W['fp'] = fireplace('fp', (10.3, 7.0, 0), -math.pi / 2, W)
    W['win'] = window('win', (-10.8, 6.0, 4.6), math.pi / 2, W)
    W['sofa'] = sofa('sofa', (0.5, 2.2, 0), math.pi, '#5b4a8a')
    W['blanket'] = part('blanket', (2.6, 2.1, 0.22), (-1.0, 2.2, 1.6), WD.pattern_mat('checks', '#2f6b47', '#1d4a2f', 1.2), None, bev=0.1, seg=3)
    W['moonL'] = light('AREA', (-10.2, 6, 6.2), 320, (0.55, 0.68, 1.0), 3.0, rot=(0, -math.pi / 2, 0), name='moonL')
    W['lamp'] = light('POINT', (5.5, 3.5, 5.5), 120, (1.0, 0.78, 0.5), 1.0, name='lampL')
    # props that appear in the calendar doors
    W['tooth'] = obj('tooth', sphere_mesh(0.1, 12), (0, -900, 0), (0, 0, 0), None, mat('#f6f1e4', 0.25), scale=(1, 0.8, 1.4))
    W['key'] = empty('key', (0, -900, 0))
    KM = mat('#d4a73a', 0.25, metal=1.0)
    obj('key_ring', torus_mesh(0.12, 0.035), (0, 0, 0.18), (math.pi / 2, 0, 0), W['key'], KM); part('key_bit', (0.05, 0.05, 0.36), (0, 0, -0.05), KM, W['key'], bev=0.01)
    part('key_t1', (0.12, 0.05, 0.04), (0.06, 0, -0.16), KM, W['key'], bev=0.005); part('key_t2', (0.09, 0.05, 0.04), (0.05, 0, -0.08), KM, W['key'], bev=0.005)
    return W

def polaroid_img(size=512):
    """a top-down 'photo' of Noob and Pip asleep on the sofa (drawn, so it matches the real shot after the zoom-through)"""
    s, c = surf(size, int(size * 1.2)); c.set_source_rgb(0.96, 0.94, 0.88); c.paint()
    c.set_source_rgb(0.12, 0.1, 0.14); c.rectangle(30, 30, size - 60, size - 60); c.fill()
    c.set_source_rgb(0.33, 0.27, 0.5); c.rectangle(80, 120, size - 160, size - 260); c.fill()                 # sofa
    c.set_source_rgb(0.18, 0.42, 0.28); c.rectangle(110, 200, 170, 150); c.fill()                          # blanket
    for cx, col in ((200, (0.96, 0.8, 0.19)), (330, (1.0, 0.8, 0.6))):
        c.set_source_rgb(*col); c.arc(cx, 190, 38, 0, 6.283); c.fill()
        c.set_source_rgb(0.05, 0.05, 0.05); c.set_line_width(4)
        for ex in (-12, 12): c.move_to(cx + ex - 7, 186); c.line_to(cx + ex + 7, 186); c.stroke()
    c.set_source_rgba(0.85, 0.78, 0.66, 0.9); c.set_line_width(9)
    for k in range(3): c.move_to(60 + k * 18, 40); c.curve_to(90 + k * 20, 90, 120 + k * 14, 120, 150 + k * 12, 140); c.stroke()  # fingers reaching in
    c.select_font_face('DejaVu Sans', 0, 1); c.set_font_size(34); c.set_source_rgb(0.2, 0.2, 0.25); c.move_to(70, size + 40); c.show_text('Dec 18  3:12 AM')
    return to_rgba(s)

# ---------------------------------------------------------------- inside door 25: the cardboard world
def cardboard_mat():
    m = D.materials.new('cardboard'); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; Lk = nt.links.new; b = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); w = N.new('ShaderNodeTexWave'); w.wave_type = 'BANDS'; w.bands_direction = 'X'; w.inputs['Scale'].default_value = 3.5; w.inputs['Distortion'].default_value = 0.3
    Lk(tc.outputs['Object'], w.inputs['Vector']); bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.25; Lk(w.outputs['Fac'], bp.inputs['Height']); Lk(bp.outputs['Normal'], b.inputs['Normal'])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.8; cr = N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (*lin('#a88a62'), 1); cr.color_ramp.elements[1].color = (*lin('#c9b08a'), 1)
    Lk(tc.outputs['Object'], nz.inputs['Vector']); Lk(nz.outputs['Fac'], cr.inputs['Fac']); Lk(cr.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.9
    return m

def build_cardboard(W, at=(200, 0, 0)):
    C = cardboard_mat(); x0, y0, z0 = at
    part('cb_floor', (60, 60, 0.4), (x0, y0 + 20, z0 - 0.2), C, None, bev=0.0)
    for sd in (-1, 1): part('cb_wall', (0.6, 60, 40), (x0 + sd * 24, y0 + 20, z0 + 20), C, None, bev=0.0)
    part('cb_back', (60, 0.6, 40), (x0, y0 + 42, z0 + 20), C, None, bev=0.0)
    W['cal2'] = calendar('cal2', (x0, y0 + 36, z0), 4.2, n_small=24, top_num='26', rng=random.Random(9))
    W['cbL'] = light('SPOT', (x0, y0 + 10, z0 + 34), 9000, (0.8, 0.85, 1.0), 2.0, name='cbL'); W['cbL'].data.spot_size = 1.4
    W['cbL'].rotation_euler = (Vector((x0, y0 + 36, z0 + 12)) - Vector((x0, y0 + 10, z0 + 34))).to_track_quat('-Z', 'Y').to_euler()
    W['cbFill'] = light('AREA', (x0, y0 - 6, z0 + 8), 1500, (1.0, 0.75, 0.5), 10, name='cbFill')

# ---------------------------------------------------------------- the giant calendar (door 21 = Noob's house)
def build_giant(W, at=(0, 600, 0)):
    x0, y0, z0 = at; S = 40.0
    W['gcal'] = calendar('gcal', (x0, y0, z0), S, n_small=24, top_num='25', rng=random.Random(21))
    import moonhill
    HW = {'winmat': win_mat()}
    hg = W['gcal']['doors'][21]; bpy.context.view_layer.update(); hp = hg.matrix_world.translation.copy()
    ctr = hp + Vector((0.37 * S, -0.6, 0)); W['g21'] = ctr
    bz = ctr.z - 0.42 * S + 1.2
    moonhill.house('ghouse', ctr.x, ctr.y - 11.0, 0.0, '#8fc3e8', '#2f3a5a', W=HW); bpy.data.objects['ghouse'].scale = (0.9, 0.9, 0.9); bpy.data.objects['ghouse'].location.z = bz
    part('gsnow', (0.7 * S, 16, 0.8), (ctr.x, ctr.y - 9, bz - 0.4), mat('#eef3ff', 0.8), None, bev=0.25)
    W['ghouse_win'] = HW['winmat']
    W['ghand'] = Fingers('gh', n=4, seg=3, L=9.0, r=1.4); W['gthumb'] = Fingers('gt', n=1, seg=2, L=8.0, r=1.6)
    W['geye'] = CalEye('geye', size=0.95 * S)
    W['gL'] = light('AREA', (x0 - 80, y0 - 120, z0 + 160), 2.5e5, (1.0, 0.82, 0.6), 60, name='gL')
