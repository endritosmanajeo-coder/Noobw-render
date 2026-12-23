# socks.py - Socko, 23 Dec 2026: the monster who eats your lost socks. He IS lost socks: a striped body, four limbs from four different pairs, a mouth like a sock puppet with clothes pegs for teeth, a sock as a tongue. Our own design.
#   import socks as SO; M = SO.Socko(1.0)
#   M.pose({**M.B0, 'x': 1, 'o': .6, 'lid': .2}, T)      M.reach('L', (x, y, z))      M.park()
# also: knit(name, rows) = real knitted cloth from coloured rows;  Slipper() = Mom's flying slipper with real fur
import math, random
import numpy as np
import bpy
from mathutils import Vector, Matrix, Euler, Quaternion
import toon as TN
from toon import *
import face3d as F3, furry as FU
D = bpy.data; PI = math.pi
_K = {}
def _stitch(n=28):
    """light and height of one knitted V"""
    y, x = np.mgrid[0:n, 0:n] / n; h = np.zeros((n, n))
    for sx in (0, 1): u = np.abs(x - (.25 + .5 * sx)) * 4; yy = (y + (.42 * (x * 2 % 1) if sx else .42 * (1 - x * 2 % 1))) % 1; h = np.maximum(h, np.clip(1 - u ** 2.2, 0, 1) ** .5 * np.clip(1 - (np.abs(yy - .5) * 2) ** 3, 0, 1) ** .5)
    return h
HEART = ('0110110', '1111111', '1111111', '0111110', '0011100', '0001000')[::-1]
def knit(name, rows, cols=36, dots=None, bump=.55, rough=.95, px=28, argyle=None, hearts=None):
    """knitted cloth. rows = list of (colour, number of stitch rows) along v; dots = (colour, every) ; argyle = (colour, colour)"""
    L = []; [L.extend([c] * k) for c, k in rows]; R = len(L); A = np.zeros((R, cols, 3), np.float32)
    for i, c in enumerate(L): A[i] = [int(c[k:k + 2], 16) / 255 for k in (1, 3, 5)]
    if dots:
        c = [int(dots[0][k:k + 2], 16) / 255 for k in (1, 3, 5)]; e = dots[1]
        for i in range(R):
            for j in range(cols):
                a, b = i % e, (j + (i // e % 2) * e // 2) % e
                if (a - e / 2 + .5) ** 2 + (b - e / 2 + .5) ** 2 < (e * .30) ** 2: A[i, j] = c
    if argyle:
        c1, c2 = [[int(q[k:k + 2], 16) / 255 for k in (1, 3, 5)] for q in argyle]; e = cols // 3
        for i in range(R):
            for j in range(cols):
                d = abs((j % e) - e / 2 + .5) / (e / 2) + abs((i % (e * 2)) / 2 - e / 2 + .5) / (e / 2)
                if d < .92: A[i, j] = c1
                if abs(((j + i / 2) % e) - 0) < .7 or abs(((j - i / 2) % e) - 0) < .7: A[i, j] = c2
    if hearts:
        c, ex, ey = [int(hearts[0][k:k + 2], 16) / 255 for k in (1, 3, 5)], hearts[1], hearts[2]
        for k, i0 in enumerate(range(2, R - 7, ey)):
            for j0 in range((k % 2) * (ex // 2), cols + ex, ex):
                for a, row in enumerate(HEART):
                    for b, q in enumerate(row):
                        if q == '1': A[i0 + a, (j0 + b) % cols] = c
    h = np.tile(_stitch(px), (R, cols)); r = np.random.default_rng(3); n_ = r.normal(0, .035, (R, cols)).repeat(px, 0).repeat(px, 1); C = A.repeat(px, 0).repeat(px, 1) * (.50 + .58 * h + n_)[:, :, None]
    def im_(nm, a, cs):
        q = np.ones((*a.shape[:2], 4), np.float32); q[..., :3] = np.clip(a if a.ndim == 3 else a[..., None], 0, 1); im = D.images.new(nm, a.shape[1], a.shape[0], is_data=(cs != 'sRGB')); im.colorspace_settings.name = cs; im.pixels.foreach_set(q.ravel()); im.update(); im.pack(); return im
    m = D.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; t = nt.nodes.new('ShaderNodeTexImage'); t.image = im_(name + '_c', C, 'sRGB'); t2 = nt.nodes.new('ShaderNodeTexImage'); t2.image = im_(name + '_h', h, 'Non-Color'); bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .06
    nt.links.new(t.outputs[0], b.inputs['Base Color']); nt.links.new(t2.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal']); b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = .1
    for k, v in (('Sheen Weight', .45), ('Sheen Roughness', .5)):
        if k in b.inputs: b.inputs[k].default_value = v
    return m
def rings(name, R, m, parent, ink=.022, closed=True, uvs=(1, 1), flip=False, cap=False, arc=False):
    """skin over rows of points (k, n, 3); u goes round, v goes along"""
    R = np.asarray(R, float); k, n, _ = R.shape; J = n if closed else n - 1; F = []; U = []; vv = np.linspace(0, 1, k)
    if arc: q = np.linalg.norm(np.diff(R, axis=0), axis=2).max(1); vv = np.concatenate([[0], np.cumsum(q)]) / q.sum()
    for i in range(k - 1):
        for j in range(J): q = (i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j); u = [(j / J * uvs[0], vv[i] * uvs[1]), ((j + 1) / J * uvs[0], vv[i] * uvs[1]), ((j + 1) / J * uvs[0], vv[i + 1] * uvs[1]), (j / J * uvs[0], vv[i + 1] * uvs[1])]; F.append(q[::-1] if flip else q); U += (u[::-1] if flip else u)
    if cap: F.append(tuple((k - 1) * n + j for j in range(n))[::-1 if flip else 1]); U += [(.5, 1)] * n
    me = D.meshes.new(name); me.from_pydata([tuple(p) for p in R.reshape(-1, 3)], [], F); uv = me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv', np.array(U, np.float32).ravel()); me.polygons.foreach_set('use_smooth', [True] * len(F)); me.materials.append(m); me.update(); o = obj(name, me, parent=parent)
    if ink and TN.INK_ON[0]: add_ink(o, ink)
    return o
def _rx(a): c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def _ry(a): c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def _rz(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
TEAL, CREAM, ORA, NAVY, RED, PINK, GRN, YEL, WHT = '#23a59c', '#f5eedd', '#ff7a38', '#26345e', '#d63a3f', '#ff8fb8', '#3f9b4f', '#ffd049', '#fbf8f0'
class Socko:
    B0 = dict(x=0.0, y=0.0, z=0.0, ry=0.0, lean=0.0, side=0.0, sq=0.0, hy=0.0, hp=0.0, hr=0.0, o=.10, lid=.15, low=0.0, gx=0.0, gy=0.0, pu=1.0, pp=0.0, aL=.2, aR=.2, sL=.30, sR=.30, eL=.5, eR=.5, lL=0.0, lR=0.0, kL=0.0, kR=0.0, tg=1.0, pr=0.0, tw=0.0, tb=0.0, hop=0.0, tr=0.0)
    LA, LB, TH, SH = 1.45, 1.55, 1.25, 1.25                                  # upper arm, lower arm, thigh, shin
    def __init__(s, scale=1.0):
        s.s = scale; s.root = empty('so_root', (0, -900, 0)); s.root.scale = (scale,) * 3; s.lastv = None; felt = mat('#7c1430', .95); dark = mat('#2a0712', .95); wood = mat('#dba868', .55); steel = mat('#c9d2dc', .25, .7, 0, .9)
        body = knit('so_body', [(ORA, 5), (TEAL, 9), (CREAM, 3), (TEAL, 3), (CREAM, 3), (TEAL, 14), (CREAM, 3), (TEAL, 3), (CREAM, 3), (TEAL, 12)], 40); head = knit('so_head', [(ORA, 11), (TEAL, 26), (ORA, 17)], 44); lidm = knit('so_lid', [(TEAL, 12)], 16)
        s.body = TN.Tube('so_torso', s.root, body, lambda u: (1.18 - .22 * u + .10 * math.sin(u * PI), 1.02 - .16 * u + .10 * math.sin(u * PI)), n=36, rings=30, e=2.3, end='round', ink=.028, cap=.4, cut=.5, cmax=2.0)
        s.cuff = rings('so_cuff', [[(r * 1.24 * math.cos(a) * (1 + .03 * math.cos(24 * a)), r * 1.08 * math.sin(a) * (1 + .03 * math.cos(24 * a)), z) for a in np.linspace(0, 2 * PI, 96, endpoint=False)] for z, r in ((-.30, .70), (-.34, .98), (-.20, 1.03), (.12, 1.04), (.42, 1.03), (.50, .99), (.46, .90))], knit('so_rib', [(ORA, 8)], 48), s.root, ink=.024)
        pal = {'aL': knit('so_aL', [(NAVY, 5), (WHT, 5)] * 4 + [(NAVY, 6)], 18), 'aR': knit('so_aR', [(RED, 40), (YEL, 8)], 18, dots=(YEL, 6)), 'lL': knit('so_lL', [(PINK, 48)], 24, argyle=('#b04a86', WHT)), 'lR': knit('so_lR', [(WHT, 26), (GRN, 4), (WHT, 3), (GRN, 4), (WHT, 11)][::-1], 24)}; cap_ = {'aL': NAVY, 'aR': YEL, 'lL': '#b04a86', 'lR': '#c9c4b8'}
        s.arm = {q: TN.Tube('so_arm' + q, s.root, pal['a' + q], lambda u: (.30 + .13 * u ** 3, .30 + .11 * u ** 3), n=20, rings=26, e=2.2, end='round', ink=.022, cap=.36) for q in 'LR'}; s.leg = {q: TN.Tube('so_leg' + q, s.root, pal['l' + q], lambda u: (.44 - .08 * u, .44 - .08 * u), n=22, rings=24, e=2.2, end='round', ink=.022, cap=.30) for q in 'LR'}
        s.foot = {}
        for q in 'LR':
            e = empty('so_foot' + q, (0, 0, 0), s.root); Z = []
            for y, w, h in ((.46, .10, .10), (.43, .28, .24), (.30, .40, .34), (.0, .43, .36), (-.5, .44, .31), (-.95, .46, .28), (-1.22, .38, .23), (-1.36, .22, .14), (-1.40, .05, .04)): Z.append([(w * math.cos(a), y, .34 + h * math.sin(a) * (1.0 if math.sin(a) > 0 else .95) - .0) for a in np.linspace(0, 2 * PI, 26, endpoint=False)])
            s.foot[q] = (e, rings('so_ft' + q, Z, knit('so_f' + q, [(cap_['l' + q], 9), ((PINK if q == 'L' else WHT), 14), (cap_['l' + q], 10)], 24), e, ink=.022, flip=False))
        # the head: a sock puppet. Hinge at the back, the upper jaw carries the eyes
        s.head = empty('so_headp', (0, 0, 0), s.root); s.up = empty('so_up', (0, .75, 0), s.head); s.dn = empty('so_dn', (0, .75, 0), s.head); q_ = np.linspace(-1, 1, 26); W = lambda q: 1.42 * max(.0, 1 - abs(q) ** 3.0) ** .45
        def shell(par, H, Y0, Y1, wk, m, nm, sg):
            Rr = []; 
            for q in q_: y = lerp(Y0, Y1, (q + 1) / 2); w, h = W(q) * wk + .02, H * max(0, 1 - abs(q) ** 3.0) ** .45 + .02; Rr.append([(-w * math.cos(a), y - .75, sg * h * math.sin(a) ** .85) for a in np.linspace(0, PI, 27)])
            o = rings(nm, Rr, m, par, ink=.028, closed=False, flip=sg > 0, arc=True); return o, Rr
        s.uo, Ru = shell(s.up, 1.22, 1.35, -2.25, 1.0, head, 'so_ujaw', 1); s.do, Rd = shell(s.dn, .78, 1.25, -2.05, .96, head, 'so_ljaw', -1)
        for par, Rr, z in ((s.up, Ru, .02), (s.dn, Rd, -.02)): rings('so_felt', [[tuple(np.array(r[0]) * (1 - f) * [.985, 1, 1] + np.array(r[-1]) * f * [.985, 1, 1] + [0, 0, z + (.30 if par is s.up else -.16) * math.sin(PI * f) * (1 - abs(q) ** 3) ** .5]) for f in np.linspace(0, 1, 13)] for q, r in zip(q_, Rr)], felt, par, ink=0, closed=False, flip=par is s.dn)
        def peg(par, x, y, rz, tip, k):                                     # a clothes peg = a tooth
            e = empty('so_peg', (x, y, 0), par); e.rotation_euler = (0 if tip < 0 else PI, 0, rz); e.scale = (k,) * 3
            for sx in (-1, 1): rbox('so_slat', .085, .10, -.62, .20, .03, wood, e, loc=(sx * .10, 0, 0), rot=(0, sx * .10, 0), e=6, ink=.012, n=16)
            obj('so_spring', cyl_mesh(.075, .30, 14, .01), (0, -.02, -.12), (PI / 2, 0, 0), e, steel); return e
        s.pegs = []
        for i, a in enumerate(np.linspace(-1.12, 1.12, 8)): q = 1 - .02 - .92 * (a / 1.45) ** 2; x = 1.30 * math.sin(a * 1.02); y = -2.02 + 1.55 * (1 - math.cos(a * 1.02)); s.pegs.append(peg(s.up, x, y - .75, -a * .85, -1, (.95, 1.12, .9, 1.05, 1.15, .92, 1.08, .9)[i]))
        for i, a in enumerate(np.linspace(-1.0, 1.0, 6)): x = 1.12 * math.sin(a * 1.05); y = -1.82 + 1.45 * (1 - math.cos(a * 1.05)); s.pegs.append(peg(s.dn, x, y - .75, -a * .85, 1, (.8, .95, .74, .9, .82, .86)[i]))
        s.eye = []
        for sx, r in ((-1, .56), (1, .46)):
            e = empty('so_eye', (sx * .56, -1.90, 1.27 if sx < 0 else 1.18), s.up); e.rotation_euler = (0, 0, sx * .12); b = obj('so_ball', sphere_mesh(1, 40).copy(), (0, 0, 0), (0, 0, 0), e, F3._pbr('so_white', '#fffdf6', .18, .9, .10), scale=(r,) * 3); add_ink(b, .026 / r); p = empty('so_pp', (0, 0, 0), e); obj('so_pupil', sphere_mesh(1, 26).copy(), (0, -r * .945, 0), (0, 0, 0), p, F3._pbr('so_black', '#0d0a10', .15, .9), scale=(r * .36, r * .10, r * .40)); obj('so_glint', sphere_mesh(1, 14).copy(), (-r * .12, -r * 1.05, r * .15), (0, 0, 0), p, F3._pbr('so_shine', '#ffffff', .4, 0, 2.6), scale=(r * .10, r * .03, r * .12))
            L = []
            for sg in (1, -1): Z = [[(r * 1.10 * math.cos(b_) * math.cos(a), r * 1.10 * math.cos(b_) * math.sin(a), sg * r * 1.10 * math.sin(b_)) for a in np.linspace(0, 2 * PI, 30, endpoint=False)] for b_ in np.linspace(-.02, 1.52, 9)]; L.append(rings('so_lids', Z, lidm, e, ink=.018, flip=sg < 0, uvs=(1, .8)))
            s.eye.append((e, p, L[0], L[1], b, sx, r))
        s.ton = TN.Tube('so_tongue', s.head, knit('so_tong', [(RED, 6), (WHT, 4)] * 4 + [(RED, 8)], 16), lambda u: (.34 + .06 * u, .13 + .05 * u), n=18, rings=26, e=2.2, end='round', ink=.02, cap=.30, cut=.48, cmax=1.2)
        s.preym = knit('so_heart', [('#ffb7d2', 8), ('#ff5d9e', 40), ('#ffb7d2', 6)], 24, hearts=(WHT, 12, 11)); s.prey = TN.Tube('so_prey', s.head, s.preym, lambda u: (.36 + .05 * u, .17 + .05 * u), n=20, rings=34, e=2.2, end='round', ink=.02, cap=.30, cut=.48, cmax=.9)
        cs = [knit('so_m%d' % i, r, 12) for i, r in enumerate(([(YEL, 10), (NAVY, 5)], [(PINK, 4), (WHT, 3), (PINK, 4), (RED, 4)], [(GRN, 11), (YEL, 4)], [(NAVY, 3), (RED, 3), (NAVY, 3), (WHT, 3), (NAVY, 3)], [(ORA, 10), (WHT, 5)]))]
        s.moh = [(TN.Tube('so_moh%d' % i, s.up, cs[i], lambda u: (.17 + .05 * u, .13 + .04 * u), n=14, rings=16, e=2.2, end='round', ink=.016, cap=.2, cut=.48, cmax=.8), np.array(p_, float), i) for i, p_ in enumerate(((0, -1.62, 1.12), (.03, -1.12, 1.22), (-.03, -.58, 1.22), (.02, -.05, 1.16), (0, .42, .92)))]
        s.all = [s.root] + list(s.root.children_recursive); s.v = None; s.fix = {}; s.mouth = Vector((0, 0, 0))
    def show(s, on):
        for o in s.root.children_recursive: o.hide_render = not on
    def park(s): s.root.location = (0, -900, 0); s.fix = {}
    def reach(s, side, p, bend=None): s.fix[side] = (p, bend); s._limbs()
    def free(s): s.fix = {}
    def pose(s, v, T=0.0):
        g = lambda k: v.get(k, s.B0[k]); s.v, s.T = v, T; tr = g('tr'); j = tr * .05 * math.sin(T * 47); q = g('sq'); s.root.location = (g('x') + j, g('y'), g('z') + g('hop')); s.root.rotation_euler = (0, 0, g('ry')); s.root.scale = (s.s * (1 + .35 * q), s.s * (1 + .35 * q), s.s * (1 - q)); br = .03 * math.sin(T * 2.1)
        hip = np.array([0, 0, 2.55]); M = _ry(g('side')) @ _rx(g('lean')); s.M = M; mid = hip + M @ np.array([0, .0, 1.3 + br]); s.top = hip + M @ (np.array([0, 0, 1.3]) + _ry(g('side') * .5) @ _rx(g('lean') * .5) @ np.array([0, 0, 1.45 + br])); s.body.follow([hip - M @ np.array([0, 0, .42]), hip + M @ np.array([0, 0, .3]), mid, s.top], (1, 0, 0), tuple(M @ np.array([1, 0, 0]))); s.cuff.location = hip - np.array([0, 0, .35]); s.cuff.rotation_euler = (g('lean') * .5, g('side') * .5, 0); s.hip = hip
        s.head.location = s.top + M @ np.array([0, -.10, .62]); s.head.rotation_euler = (g('lean') * .35 + g('hp'), g('side') * .5 + g('hr'), g('hy')); o = max(0, g('o')); s.up.rotation_euler = (-.42 * o, 0, 0); s.dn.rotation_euler = (.62 * o + .03, 0, 0); s.up.location = (0, .75, .10 * o)
        pp = g('pp')
        for e, p, up, lo, b, sx, r in s.eye: p.rotation_euler = (g('gy') * .55, 0, g('gx') * .6 - sx * .10); p.scale = (g('pu'), 1 + .02, g('pu')); up.rotation_euler = (lerp(-1.20, .22, clamp(g('lid') - pp)), 0, 0); lo.rotation_euler = (lerp(1.10, -.20, clamp(g('low'))), 0, 0); e.location = (sx * (.56 + .10 * pp), -1.90 - .50 * pp, (1.27 if sx < 0 else 1.18) + .22 * pp); e.scale = (1 + .42 * pp, 1 + .75 * pp, 1 + .42 * pp); up.hide_render = lo.hide_render = pp > .5
        Rh = np.array(Euler(s.dn.rotation_euler).to_matrix()); lip = np.array([0, .75, 0]) + Rh @ np.array([.12, -1.95 - .75 + .75 - .75, .06]); tg, tw, tb = g('tg'), g('tw'), g('tb'); back = np.array([0, .75, 0]) + Rh @ np.array([.05, -1.0, .10]); sw = .10 * math.sin(T * 5.1); s.ton.follow([back, lip + [0, .55, .06], lip + [tw * .2, -.18 * tg, .02], lip + np.array([tw * .8 + sw, -.40 * tg + .9 * tb, -.55 - 1.0 * tg * (1 - .5 * abs(tb))]), lip + np.array([tw * 1.5 + 2 * sw, -.30 * tg + 2.0 * tb, -.8 - 1.9 * tg * (1 - .7 * abs(tb))])], (1, 0, 0), (1, 0, 0)); s.ton.o.hide_render = tg < .05; pr = g('pr'); s.prey.o.hide_render = pr < .05
        if pr >= .05: a_ = tw * .8 + sw; s.prey.follow([back + [-.35, 0, .02], lip + [-.35, .55, .08], lip + [-.35 + tw * .2, -.20, .04], lip + np.array([-.35 + a_, -.42 + 1.1 * tb, -.5 - .9 * pr * (1 - .5 * abs(tb))]), lip + np.array([-.35 + a_ * 1.6, -.36 + 2.0 * tb, -.7 - 1.7 * pr * (1 - .75 * abs(tb))]), lip + np.array([-.35 + a_ * 1.8, -1.05 + 2.3 * tb, -.85 - 2.0 * pr * (1 - .75 * abs(tb))])], (1, 0, 0), (1, 0, 0))
        for t, b, i in s.moh: w = .22 * math.sin(T * 3.3 + i * 1.3) + tw * .5; h = b + [0, .10, .42]; t.follow([b - [0, 0, .12], h, h + np.array([.30 * w + (.36 if i % 2 else -.36), .30 + .5 * abs(tb), .26 + .3 * tb * 0]), h + np.array([.75 * w + (.80 if i % 2 else -.80), .52 + .9 * tb, -.16 + .55 * abs(tb)])], (1, 0, 0), (1, 0, 0))
        s._limbs()
    def _limbs(s):
        g = lambda k: s.v.get(k, s.B0[k]); M = s.M
        for q, sx in (('L', -1), ('R', 1)):
            sh = s.hip + M @ np.array([sx * .86, -.02, 2.15])
            if q in s.fix:
                bpy.context.view_layer.update(); p, bend = s.fix[q]; h = np.array(s.root.matrix_world.inverted() @ Vector(p)); d = h - sh; L = np.linalg.norm(d); a, b = s.LA, s.LB; Lm = min(L, (a + b) * .985); h = sh + d / max(L, 1e-6) * Lm; c = (a * a + Lm * Lm - b * b) / (2 * Lm); hh = math.sqrt(max(1e-4, a * a - c * c)); n_ = d / max(L, 1e-6); f = np.array(bend if bend is not None else (sx * .9, .35, -.6), float); f = f - n_ * (f @ n_); f /= np.linalg.norm(f) + 1e-9; el = sh + n_ * c + f * hh
            else:                                                         # s = away from the body, whatever way the arm points
                dr = lambda a_, s_: M @ np.array([sx * math.sin(s_), -math.sin(a_) * math.cos(s_), -math.cos(a_) * math.cos(s_)]); el = sh + dr(g('a' + q), g('s' + q)) * s.LA; h = el + dr(g('a' + q) + g('e' + q), g('s' + q) * .75) * s.LB
            s.arm[q].follow([sh - M @ np.array([sx * .35, 0, -.06]), sh, el, h], (0, 1, 0), (0, 1, 0)); hp = s.hip + np.array([sx * .56, 0, -.30]); Q = _rx(-g('l' + q)); kn = hp + Q @ np.array([sx * .04, 0, -s.TH]); Q2 = Q @ _rx(g('k' + q)); an = kn + Q2 @ np.array([0, 0, -s.SH + .28]); s.leg[q].follow([hp + [0, 0, .35], hp, kn, an], (1, 0, 0), (1, 0, 0)); e, f_ = s.foot[q]; fl = -(-g('l' + q) + g('k' + q)) * .55; e.location = an + _rx(-g('l' + q) + g('k' + q) + fl) @ np.array([0, -.02, -.34]); e.rotation_euler = (-g('l' + q) + g('k' + q) + fl, 0, sx * .10); s.h = getattr(s, 'h', {}); s.h[q] = h
# ---------------------------------------------------------------- the slipper
class Slipper:
    """Mom's slipper: pink, soft, with a white pompom - and it never misses. Heel at +y, toe at -y, sole at z = 0"""
    def __init__(s, scale=1.0, fur=11000):
        s.root = empty('sl_root', (0, -900, 0)); s.root.scale = (scale,) * 3; s.sc = scale; pk = mat('#ff7db4', .85); lin_ = mat('#ffe3ee', .9); so = mat('#fff1e4', .6); so2 = mat('#d9a7a0', .8)
        a = np.linspace(0, 2 * PI, 40, endpoint=False); foot = lambda k, y0=0: [(k * (.50 + .06 * math.cos(q) ** 2) * math.cos(q) * (1 - .14 * math.sin(q)), k * 1.0 * math.sin(q), y0) for q in a]
        R = [[(x, y, z) for x, y, _ in foot(k)] for k, z in ((.90, 0), (1.0, .03), (1.03, .10), (1.0, .17), (.93, .19))]; rings('sl_sole', R, so, s.root, ink=.018, cap=True); from PIL import Image, ImageDraw; import kitchen as KI, breaker as BR                    # the last thing you see: MOM on the sole
        im = Image.new('RGB', (600, 1040), '#ff9fc6'); d = ImageDraw.Draw(im); [d.line((0, y, 600, y + 26), fill='#ff8dbb', width=9) for y in range(-20, 1040, 44)]; d.ellipse((90, 300, 510, 690), fill='#fff1f7'); d.text((300, 505), 'MOM', font=KI.font(190), fill='#e2347f', anchor='mm'); um = BR.picture_mat('sl_mom', im, .8, emit=.28); k = [(x * .93, y * .93) for x, y, _ in foot(1)]; me = D.meshes.new('sl_under'); me.from_pydata([(x, y, -.014) for x, y in k], [], [tuple(range(len(k)))[::-1]]); uv = me.uv_layers.new(name='UVMap'); [setattr(uv.data[l.index], 'uv', (k[l.vertex_index][0] / 1.16 + .5, .5 - k[l.vertex_index][1] / 2.0)) for l in me.loops]; me.materials.append(um); obj('sl_under', me, parent=s.root)
        R = [[(x * k, y * k, .20) for x, y, _ in foot(1)] for k in (.94, .5, .02)]; rings('sl_in', R, lin_, s.root, ink=0)
        U = []
        for y in np.linspace(-1.0, .18, 14): w = float(np.interp(y, [-1.0, -.9, -.6, -.2, .18], [.12, .30, .50, .57, .58])); h = float(np.interp(y, [-1.0, -.9, -.6, -.2, .18], [.12, .28, .46, .58, .60])); U.append([(-w * math.cos(b), y, .12 + h * math.sin(b) ** .8) for b in np.linspace(0, PI, 21)])
        s.top = rings('sl_top', U, pk, s.root, ink=0, closed=False, flip=False); bpy.context.view_layer.update(); s.fur = [FU.Fur(s.top, fur, .17, c1='#ff6fae', c2='#ffb3d3', tint=FU._rnd(2), keep=lambda P, N: (N[:, 2] > -.2) * 1.0, rad=.011, seg=4, seed=4, droop=.55, jit=.35, name='sl_hair', sh=(.80, .24))]
        s.pom = FU._ell('sl_pom', .15, .15, .15, mat('#ffffff', .9), s.root, (0, -.52, .70)); bpy.context.view_layer.update(); s.fur.append(FU.Fur(s.pom, 2600, .20, c1='#ffffff', c2='#f6ecf2', tint=FU._rnd(5), rad=.010, seg=4, seed=6, droop=.4, jit=.3, name='sl_pomhair', sh=(.88, .16)))
    def pose(s, loc, rot=(0, 0, 0), T=0.0, wind=(0, 0, 0), scale=None): s.root.location = loc; s.root.rotation_euler = rot; s.root.scale = ((scale or s.sc),) * 3; [f.comb(T, wind, .08) for f in s.fur]
    def park(s): s.root.location = (0, -900, 0)
