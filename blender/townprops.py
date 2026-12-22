# townprops.py: the small lovable things of Noob W's street (for bigtown.py). 2026-12-22
#   H = bigtown.build(); import townprops; townprops.dress(H)
#   H['props']: name -> list of objects (each one object, origin on the ground under it, free to move)
#   H['pigeons']: five pigeons, origin at the feet, head looks to the object's -y
# Every maker is  name(H, x, y, rz=0)  -> object. Front of a thing looks to its local -y. Nothing is attached to a house.
# Rules kept by dress(): road middle x -3.5..3.5 only flat things; in front of the yellow house (right, y -3..7) nothing above 1 unit.
import math, random
import numpy as np
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from PIL import Image, ImageDraw, ImageFont
from bedroom import Kit, on_, T, rbox, lathe, ball, tube, curve, torus, prism, card, grid, place, mk, bim, PI

PAVE = 0.40
_M = {}
def mats(H):
    """own materials, made once per built town"""
    if _M.get('for') is H['m']: return _M['m']
    m = dict(H['m'])
    for n, c, r, s in (('red', '#e0433a', .24, .55), ('dred', '#a92a30', .3, .5), ('yellow', '#f8c533', .26, .55), ('blue', '#3b86d6', .26, .55), ('teal', '#22a0a0', .28, .5),
                       ('green', '#3f9d58', .3, .5), ('dgreen', '#2a6b48', .32, .5), ('mint', '#7ed9bd', .28, .5), ('pink', '#f48fb4', .3, .5), ('orange', '#f5872c', .28, .5),
                       ('purple', '#9465cc', .3, .5), ('white', '#fbf6e9', .3, .45), ('black', '#26242e', .35, .4), ('tyre', '#2b2a31', .7, .2), ('grey', '#9aa0ae', .35, .4),
                       ('terra', '#cf6e44', .55, .3), ('soil', '#5a3b28', .95, .1), ('leaf2', '#4fa84a', .6, .25), ('leaf3', '#77c255', .6, .25), ('card', '#c9955a', .85, .15),
                       ('card2', '#a87743', .85, .15), ('pbody', '#a3adc4', .45, .35), ('pwing', '#737d96', .45, .35), ('pdark', '#454d63', .45, .35), ('pneck', '#4f9a8c', .25, .6),
                       ('pfoot', '#ee8478', .5, .3), ('iron', '#565b66', .4, .5), ('iron2', '#3f434d', .5, .4)):
        m['p_' + n] = mk('tp_' + n, c, r, s)
    m['p_gold'] = mk('tp_gold', '#f3c455', .25, .6, .7)
    m['p_puddle'] = mk('tp_puddle', '#2c3c55', .03, .8, .25)
    for n, c, e in (('lr', '#ff4238', .5), ('la', '#ffb22e', .35), ('lg', '#46f07a', 2.4)): m['p_' + n] = mk('tp_' + n, c, .25, .4, emit=e)
    x = mk('tp_chalk', img=bim('tp_chalk', t_hopscotch()), rough=.95, spec=.05); nt = x.node_tree
    nt.links.new(next(n for n in nt.nodes if n.type == 'TEX_IMAGE').outputs['Alpha'], nt.nodes['Principled BSDF'].inputs['Alpha']); m['p_chalk'] = x
    _M.clear(); _M.update({'for': H['m'], 'm': m, 'mesh': {}}); return m

def t_hopscotch():
    W, Hh = 256, 640; r = random.Random(8); im = Image.new('RGBA', (W, Hh), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f = ImageFont.truetype('/root/.fonts/LuckiestGuy-Regular.ttf', 56)
    C = ['#ffffff', '#ffd23f', '#ff6fa5', '#54d6ff', '#8cf06a', '#ffffff', '#ffb03a', '#c99bff']
    cells = [(78, 540), (78, 450), (30, 360), (126, 360), (78, 270), (30, 180), (126, 180), (78, 90)]
    for i, (x, y) in enumerate(cells):
        c = C[i]; P = [(x, y), (x + 100, y), (x + 100, y + 90), (x, y + 90), (x, y)]
        d.line([(px + r.randint(-3, 3), py + r.randint(-3, 3)) for px, py in P], fill=c, width=12, joint='curve')
        d.text((x + 50, y + 47), str(i + 1), font=f, fill=c, anchor='mm')
    d.arc([48, 14, 208, 164], 180, 360, fill='#ff6fa5', width=9)
    for x, y in ((28, 560), (224, 500), (30, 80), (226, 300)):
        d.line([(x + 15 * math.cos(-PI / 2 + k * 4 * PI / 5), y + 15 * math.sin(-PI / 2 + k * 4 * PI / 5)) for k in range(6)], fill=r.choice(C), width=5)
    a = np.array(im); g = np.random.default_rng(3).random(a.shape[:2]); a[..., 3] = (a[..., 3] * np.where(g > .16, .98, .6)).astype(np.uint8); return Image.fromarray(a)

# ---------------------------------------------------------------- base
def _put(H, key, x, y, rz, z, build, s=1.0):
    """one mesh per kind, then linked copies"""
    m = mats(H); C = _M['mesh']
    if key not in C:
        K = Kit('tp_' + key); build(on_(K, T(0, 0, 0)), m, K); C[key] = K.mesh()
    return place('tp_' + key, C[key], None, T(x, y, z, rz=rz, s=s))
def _bar(A, pts, r, mat, seg=8, n=0):
    A(tube(curve(pts, n) if n else np.array(pts, float), r, seg), mat)

# ---------------------------------------------------------------- props
def hydrant(H, x, y, rz=0.0, z=PAVE):
    def b(A, m, K):
        r = m['p_red']; A(lathe([(0, 0), (.62, 0), (.62, .2), (.50, .26), (.42, .34), (.42, 1.35), (.55, 1.4), (.55, 1.56), (.45, 1.6), (.40, 1.82), (.24, 2.02), (0, 2.08)], 18), r)
        A(lathe([(0, 0), (.14, 0), (.14, .2), (0, .24)], 8), m['p_yellow'], 0, 0, 2.04)
        for q in (-1, 1): A(lathe([(0, 0), (.24, 0), (.24, .26), (.29, .28), (.29, .42), (0, .44)], 14), m['p_yellow'], q * .34, 0, 1.0, ry=q * PI / 2)
        A(lathe([(0, 0), (.31, 0), (.31, .24), (.36, .26), (.36, .40), (0, .42)], 16), m['p_yellow'], 0, -.34, .85, rx=PI / 2)
        A(torus(.47, .06, 20, 6), m['p_white'], 0, 0, 1.3)
    return _put(H, 'hydrant', x, y, rz, z, b)

def letterbox(H, x, y, rz=0.0, z=PAVE):
    def b(A, m, K):
        r = m['p_red']; A(lathe([(0, 0), (.80, 0), (.80, .42), (.66, .5), (0, .5)], 24), m['p_black'])
        A(lathe([(0, .45), (.66, .45), (.66, 3.05), (.80, 3.1), (.84, 3.3), (.72, 3.42), (.55, 3.72), (.3, 3.9), (0, 3.96)], 24), r)
        A(ball(12), m['p_gold'], 0, 0, 4.06, s=.17)
        A(rbox(.92, .2, .34, .08, 2), m['p_dred'], 0, -.64, 2.58); A(rbox(.66, .08, .09, .03, 1), m['p_black'], 0, -.75, 2.56)
        A(rbox(.72, .12, .62, .06, 1), m['p_white'], 0, -.645, 1.75); A(prism([(-.22, -.14), (.22, -.14), (.22, .16), (0, .02), (-.22, .16)], .05, .01, 1), m['p_yellow'], 0, -.70, 1.75)
        for zz in (.62, 2.9): A(torus(.66, .055, 24, 6), m['p_gold'], 0, 0, zz)
    return _put(H, 'letterbox', x, y, rz, z, b)

def bench(H, x, y, rz=0.0, z=PAVE):
    def b(A, m, K):
        for yy in (-.52, -.08, .36): A(rbox(4.6, .38, .18, .08, 1), m['wood'], 0, yy, 1.25)
        for zz, yy in ((1.85, .70), (2.38, .82)): A(rbox(4.6, .16, .42, .07, 1), m['wood'], 0, yy, zz, rx=-.2)
        for q in (-1, 1):
            X = q * 1.95; c = m['p_dgreen']
            _bar(A, [(X, -.62, 0), (X, -.5, .7), (X, -.62, 1.14)], .13, c, 8, 4)
            _bar(A, [(X, .72, 0), (X, .50, .7), (X, .62, 1.3), (X, .84, 2.0), (X, .98, 2.62)], .13, c, 8, 4)
            _bar(A, [(X, -.6, 1.12), (X, .6, 1.12)], .10, c)
            _bar(A, [(X, -.6, 1.2), (X, -.74, 1.75), (X, -.45, 1.98), (X, .2, 1.9), (X, .7, 1.86)], .11, c, 8, 5)
    return _put(H, 'bench', x, y, rz, z, b)

def bicycle(H, x, y, rz=0.0, z=PAVE, lean=0.17, col='teal'):
    """length along local x; leans toward local +y (rest it on something there)"""
    def b(A0, m, K):
        A = on_(K, T(0, 0, 0, rx=-lean)); c = m['p_' + col]; R = .95
        for wx in (-1.35, 1.35):
            A(torus(R, .115, 28, 8), m['p_tyre'], wx, 0, R + .1, rx=PI / 2); A(torus(R - .13, .04, 28, 6), m['steel'], wx, 0, R + .1, rx=PI / 2)
            A(lathe([(0, -.14), (.13, -.14), (.13, .14), (0, .14)], 10), m['steel'], wx, 0, R + .1, rx=PI / 2)
            for i in range(10): a = i * PI / 5; _bar(A, [(wx, 0, R + .1), (wx + .83 * math.cos(a), 0, R + .1 + .83 * math.sin(a))], .016, m['steel'], 4)
            A(tube([(wx + 1.14 * math.cos(a), 0, R + .1 + 1.14 * math.sin(a)) for a in np.linspace(.35, 2.75, 12)], .07, 6), c)
        hub0, hub1, bb, seat, head = (-1.35, 0, 1.05), (1.35, 0, 1.05), (-.2, 0, .9), (-.55, 0, 2.2), (.9, 0, 2.3)
        for a, d in ((hub0, bb), (hub0, seat), (bb, seat), (bb, (.95, 0, 2.0)), (seat, head), (head, (.98, 0, 1.95)), ((.98, 0, 1.95), hub1)): _bar(A, [a, d], .085, c)
        _bar(A, [seat, (-.63, 0, 2.5)], .06, m['steel']); A(rbox(.75, .34, .2, .09, 2), m['p_black'], -.68, 0, 2.58)
        _bar(A, [head, (.82, 0, 2.75)], .06, m['steel']); _bar(A, [(.55, -.62, 2.82), (.82, -.3, 2.76), (.82, .3, 2.76), (.55, .62, 2.82)], .055, m['steel'], 8, 4)
        for q in (-1, 1): _bar(A, [(.60, q * .58, 2.81), (.38, q * .66, 2.83)], .09, m['p_black'])
        A(ball(12), m['p_yellow'], 1.02, 0, 2.55, s=(.2, .17, .17))
        A(torus(.24, .045, 16, 5), m['steel'], -.2, -.1, .9, rx=PI / 2)
        for q in (-1, 1): _bar(A, [(-.2, q * .14, .9), (-.2 + q * .32, q * .22, .9 - q * .24)], .045, m['steel']); A(rbox(.34, .26, .09, .03, 1), m['p_black'], -.2 + q * .32, q * .34, .9 - q * .24)
        A(rbox(.72, .62, .06, .02, 1), m['wood'], 1.55, 0, 2.12)                                   # front basket with flowers
        for q in (-1, 1): A(rbox(.72, .06, .42, .02, 1), m['wood'], 1.55, q * .30, 2.34); A(rbox(.06, .62, .42, .02, 1), m['wood'], 1.55 + q * .35, 0, 2.34)
        for i, cc in enumerate(('p_pink', 'p_yellow', 'p_white', 'p_red')): A(ball(10), m[cc], 1.36 + .13 * i, .1 * (-1) ** i, 2.6, s=.16)
        _bar(A, [(1.35, 0, 1.95), (1.55, 0, 2.12)], .05, m['steel'])
    return _put(H, f'bicycle_{col}', x, y, rz, z, b)

def dustbin(H, x, y, rz=0.0, z=PAVE, col='dgreen'):
    def b(A, m, K):
        c = m['p_' + col]; A(lathe([(0, 0), (.66, 0), (.70, .12), (.82, 1.95), (.86, 2.0), (0, 2.0)], 22), c)
        for zz, r in ((.45, .73), (1.55, .805)): A(torus(r, .06, 24, 6), c, 0, 0, zz)
        A(lathe([(0, 0), (.95, 0), (.95, .14), (.72, .34), (.3, .46), (0, .48)], 22), m['p_grey'], 0, 0, 2.02, rx=.07)
        A(tube(curve([(-.24, 0, 0), (-.18, 0, .22), (.18, 0, .22), (.24, 0, 0)], 5), .06, 8), m['p_black'], 0, 0, 2.47, rx=.07)
        A(rbox(.62, .1, .5, .05, 1), m['p_white'], 0, -.77, 1.1, rx=-.064)
    return _put(H, f'dustbin_{col}', x, y, rz, z, b)

def ice_cream_cart(H, x, y, rz=0.0, z=PAVE):
    def b(A, m, K):
        A(rbox(3.0, 1.7, 1.5, .25, 3), m['p_mint'], 0, 0, 1.6); A(rbox(3.14, 1.84, .22, .09, 2), m['p_white'], 0, 0, 2.42); A(rbox(3.08, 1.78, .18, .07, 1), m['p_pink'], 0, 0, 1.05)
        for q in (-1, 1):
            for p in (-1, 1):
                A(torus(.62, .14, 24, 8), m['p_tyre'], q * .95, p * .98, .76, rx=PI / 2); A(lathe([(0, 0), (.52, 0), (.4, .08), (0, .14)], 18), m['p_pink'], q * .95, p * .95, .76, rx=-p * PI / 2)
                A(ball(10), m['p_gold'], q * .95, p * 1.11, .76, s=.13)
            _bar(A, [(q * .95, -.9, .76), (q * .95, .9, .76)], .07, m['steel']); _bar(A, [(1.45, q * .6, 2.1), (2.05, q * .6, 2.3)], .07, m['steel'])
        _bar(A, [(2.05, -.72, 2.3), (2.05, .72, 2.3)], .1, m['p_red'])
        A(prism([(-.24, .2), (.24, .2), (0, -.5)], .1, .02, 1), m['p_card'], -.75, -.86, 1.62)                     # a big cone on the front
        for dx, dz, c in ((-.17, .3, 'p_pink'), (.17, .3, 'p_yellow'), (0, .55, 'p_white')): A(ball(12), m[c], -.75 + dx, -.9, 1.62 + dz, s=(.25, .14, .25))
        for i, c in enumerate(('p_pink', 'p_yellow', 'p_card')): A(ball(12), m[c], .25 + i * .48, -.1, 2.62, s=(.27, .27, .24))
        _bar(A, [(-.9, .25, 2.4), (-.9, .25, 5.3)], .08, m['steel'])
        n = 12                                                    # striped umbrella
        for i in range(n):
            a = np.linspace(i, i + 1, 4) * 2 * PI / n; P = [[(-.9 + rr * math.cos(t), .25 + rr * math.sin(t), h) for t in a] for rr, h in ((2.15, 4.62), (1.6, 5.08), (.85, 5.38), (.02, 5.52))]
            mm = m['p_red'] if i % 2 else m['p_white']; A(grid(P[::-1]), mm); A(grid([[(p[0], p[1], p[2] - .03) for p in row] for row in P]), mm)
            t = (i + .5) * 2 * PI / n; A(ball(8), mm, -.9 + 2.1 * math.cos(t), .25 + 2.1 * math.sin(t), 4.58, s=(.2, .2, .17))
        A(ball(10), m['p_gold'], -.9, .25, 5.64, s=.17)
    return _put(H, 'icecream_cart', x, y, rz, z, b)

def _flower(A, m, x, y, z, c, r=.17):
    for i in range(5): a = i * 2 * PI / 5; A(ball(8), m[c], x + math.cos(a) * r * .8, y + math.sin(a) * r * .8, z, s=(r * .7, r * .7, r * .42))
    A(ball(8), m['p_yellow' if c != 'p_yellow' else 'p_orange'], x, y, z + r * .22, s=r * .5)

def flower_tub_barrel(H, x, y, rz=0.0, z=PAVE):
    def b(A, m, K):
        r = random.Random(21); A(lathe([(0, 0), (.74, 0), (.92, .5), (.88, 1.0), (.94, 1.08), (.80, 1.1), (.78, .98), (0, .98)], 22), m['wood'])
        for zz, rr in ((.22, .83), (.82, .91)): A(torus(rr, .055, 24, 5), m['p_iron'], 0, 0, zz)
        A(lathe([(0, .9), (.8, .9), (0, 1.08)], 16), m['p_soil'])
        for i in range(9):
            a = i * 2.4; R = 0 if i == 0 else .28 + .05 * (i % 4); X, Y = R * math.cos(a), R * math.sin(a); h = r.uniform(1.65, 2.15); c = ('p_red', 'p_yellow', 'p_pink')[i % 3]
            _bar(A, [(X * .6, Y * .6, 1.0), (X, Y, h)], .035, m['p_green'], 5)
            A(lathe([(0, 0), (.16, .05), (.2, .2), (.17, .42), (.09, .28), (0, .34)], 10), m[c], X, Y, h - .08)
            A(ball(8), m['p_leaf2'], X * 1.25, Y * 1.25, 1.22, s=(.13, .09, .38), rz=a, ry=.35)
    return _put(H, 'tub_tulips', x, y, rz, z, b)

def flower_tub_pot(H, x, y, rz=0.0, z=PAVE):
    def b(A, m, K):
        A(lathe([(0, 0), (.52, 0), (.78, 1.05), (.90, 1.08), (.90, 1.32), (.74, 1.34), (.72, 1.18), (0, 1.18)], 22), m['p_terra'])
        for X, Y, Z, s in ((0, 0, 1.85, .82), (-.42, .1, 1.55, .5), (.45, -.08, 1.58, .52), (.05, .42, 1.6, .5), (0, -.4, 1.55, .46)): A(ball(16), m['leaf'], X, Y, Z, s=s)
        for i in range(12):
            a = i * 2.4; t = .25 + 1.0 * (i / 12); X, Y, Z = .84 * math.sin(t) * math.cos(a), .84 * math.sin(t) * math.sin(a), 1.85 + .84 * math.cos(t)
            _flower(A, m, X, Y, Z, ('p_white', 'p_pink', 'p_purple')[i % 3], .15)
    return _put(H, 'tub_bush', x, y, rz, z, b)

def flower_tub_box(H, x, y, rz=0.0, z=PAVE):
    def b(A, m, K):
        r = random.Random(9)
        for q in (-1, 1):
            for p in (-1, 1): A(ball(10), m['p_black'], q * 1.05, p * .28, .16, s=.16)
        A(rbox(2.6, .92, .82, .12, 2), m['p_blue'], 0, 0, .65); A(rbox(2.76, 1.06, .18, .07, 1), m['p_white'], 0, 0, 1.08)
        for q in (-.8, 0, .8): A(ball(10), m['p_white'], q, -.47, .63, s=(.2, .05, .2))
        for i in range(9): A(ball(10), m['p_leaf2' if i % 2 else 'p_leaf3'], -1.05 + i * .26, r.uniform(-.1, .1), 1.23, s=(.28, .3, .28))
        for i in range(10): _flower(A, m, -1.12 + i * .25, (-.22 if i % 2 else .16), 1.50 + .16 * ((i * 3) % 4) / 3, ('p_white', 'p_orange', 'p_red', 'p_purple')[i % 4], .16)
    return _put(H, 'tub_box', x, y, rz, z, b)

def newspaper_rack(H, x, y, rz=0.0, z=PAVE):
    def b(A, m, K):
        c = m['p_iron']
        for q in (-1, 1): _bar(A, [(q * 1.0, -.55, .06), (q * 1.0, -.35, .3), (q * 1.0, .28, 2.75)], .075, c); _bar(A, [(q * 1.0, .75, .06), (q * 1.0, .28, 2.75)], .075, c)
        cols = ('p_red', 'p_yellow', 'p_blue', 'p_mint', 'p_pink', 'p_orange', 'p_purple', 'p_white')
        for k, (yy, zz) in enumerate(((-.40, .55), (-.18, 1.35), (.05, 2.15))):
            A(rbox(2.05, .36, .09, .03, 1), c, 0, yy - .06, zz - .1); _bar(A, [(-1.0, yy - .26, zz + .12), (1.0, yy - .26, zz + .12)], .04, m['steel'], 6)
            for i in range(3):
                X = -.64 + i * .64; cn = cols[(k * 3 + i) % 8]; A(rbox(.56, .09, .74, .025, 1), m[cn], X, yy - .06, zz + .32, rx=-.18)
                A(rbox(.42, .02, .13, .008, 1), m['p_white' if cn != 'p_white' else 'p_red'], X, yy - .16, zz + .52, rx=-.18)
                A(ball(10), m['p_white' if (i + k) % 2 else 'p_black'], X, yy - .07, zz + .28, s=(.15, .055, .15))
        A(rbox(2.2, .22, .34, .1, 2), m['p_red'], 0, .28, 2.88)
    return _put(H, 'newsrack', x, y, rz, z, b)

def parking_meter(H, x, y, rz=0.0, z=PAVE):
    def b(A, m, K):
        A(lathe([(0, 0), (.28, 0), (.28, .12), (.11, .22), (.11, 2.2), (0, 2.2)], 12), m['p_iron'])
        A(rbox(.82, .5, .95, .32, 3), m['p_blue'], 0, 0, 2.62); A(lathe([(0, 0), (.27, 0), (.25, .06), (0, .08)], 18), m['p_white'], 0, -.24, 2.76, rx=PI / 2)
        _bar(A, [(0, -.34, 2.76), (.11, -.34, 2.89)], .028, m['p_red'], 5)
        A(rbox(.22, .06, .06, .02, 1), m['p_black'], 0, -.26, 2.38); A(ball(10), m['p_yellow'], 0, 0, 3.13, s=(.16, .16, .1))
    return _put(H, 'meter', x, y, rz, z, b)

def manhole(H, x, y, rz=0.0, z=0.0):
    def b(A, m, K):
        A(lathe([(.0, 0), (.98, 0), (.98, .022), (.84, .024), (0, .018)], 30), m['p_iron2']); A(torus(.90, .035, 30, 5), m['p_iron'], 0, 0, .014, s=(1, 1, .5))
        for i in range(-3, 4):
            w = 2 * math.sqrt(max(0, .76 ** 2 - (i * .2) ** 2)); A(rbox(w, .075, .03, .012, 1), m['p_iron'], 0, i * .2, .022)
    return _put(H, 'manhole', x, y, rz, z, b)

def traffic_light(H, x, y, rz=0.0, z=PAVE, reach=3.3):
    """pole with an arm that reaches to local -x (over the road from the right pavement), lamps look to -y"""
    def b(A, m, K):
        c = m['p_iron']; A(lathe([(0, 0), (.45, 0), (.45, .5), (.26, .7), (.17, 1.0), (.15, 10.4), (.2, 10.5), (.2, 10.7), (0, 10.75)], 16), c)
        _bar(A, [(0, 0, 9.9), (-reach - .3, 0, 9.9)], .13, c, 10); _bar(A, [(0, 0, 8.6), (-.6, 0, 9.4), (-1.6, 0, 9.85)], .08, c, 8, 5)
        for X, Z, yy in ((-reach, 8.4, 0.0), (0.0, 5.6, -.45)):
            A(rbox(1.15, .75, 2.75, .28, 3), m['p_yellow'], X, yy, Z)
            for i, cc in enumerate(('p_lr', 'p_la', 'p_lg')):
                zz = Z + .85 - i * .85; A(ball(16), m[cc], X, yy - .36, zz, s=(.33, .14, .33))
                A(tube([(X + .41 * math.cos(a), yy - .55, zz + .41 * math.sin(a)) for a in np.linspace(.25, PI - .25, 9)], .07, 6), m['p_iron2'])
            if X: _bar(A, [(X, 0, 9.9), (X, 0, 9.7)], .1, c)
    return _put(H, 'traffic_light', x, y, rz, z, b)

def fruit_crate(H, x, y, rz=0.0, z=PAVE, fruit='apple'):
    """two crates: a low one flat and a tilted one on a stand, fronts to -y"""
    def b(A0, m, K):
        r = random.Random(len(fruit)); cols = dict(apple=('p_red', 'p_leaf3'), orange=('p_orange', 'p_yellow'))[fruit]
        def crate(M, cc):
            A = on_(K, M); A(rbox(2.0, 1.2, .1, .03, 1), m['wood'], 0, 0, .05)
            for q in (-1, 1):
                for zz in (.22, .55): A(rbox(2.0, .1, .24, .04, 1), m['wood'], 0, q * .6, zz); A(rbox(.1, 1.1, .24, .04, 1), m['wood'], q * .98, 0, zz)
                for p in (-1, 1): A(rbox(.16, .16, .72, .04, 1), m['wood'], q * .97, p * .59, .36)
            for row in range(2):
                for i in range(5 - row):
                    for j in range(3 - row):
                        X, Y, Z = -.72 + i * .36 + row * .18, -.34 + j * .34 + row * .17, .45 + row * .27
                        A(ball(10), m[cc], X + r.uniform(-.02, .02), Y, Z, s=.21)
                        if fruit == 'apple' and row: _bar(A, [(X, Y, Z + .18), (X + .03, Y, Z + .30)], .025, m['bark'], 4)
        crate(T(0, -.45, 0), cols[0])
        for q in (-1, 1): _bar(A0, [(q * .85, .35, .09), (q * .85, .5, 1.1)], .09, m['beam']); _bar(A0, [(q * .85, 1.05, .09), (q * .85, .9, 1.45)], .09, m['beam'])
        crate(T(0, .7, 1.2, rx=.3), cols[1])
    return _put(H, f'crate_{fruit}', x, y, rz, z, b)

def sign_post(H, x, y, rz=0.0, z=PAVE):
    def b(A, m, K):
        A(lathe([(0, 0), (.36, 0), (.36, .25), (.14, .4), (.12, 5.5), (0, 5.5)], 14), m['p_white'])
        for zz in (.9, 1.7): A(torus(.14, .05, 14, 5), m['p_red'], 0, 0, zz)
        A(ball(14), m['p_red'], 0, 0, 5.68, s=.24)
        arrow = [(-1.0, -.34), (.75, -.34), (1.25, 0), (.75, .34), (-1.0, .34)]
        for zz, a, c in ((4.95, 0.3, 'p_blue'), (4.1, 2.5, 'p_green')):                            # two blank arrow boards
            M = on_(K, T(0, 0, zz, rz=a)); M(prism(arrow, .14, .04, 2, back=True), m[c], .75, .07, 0)
            for yy in (-.075, .095): M(prism([(x_ * .84, z_ * .6) for x_, z_ in arrow], .02, .006, 1, back=True), m['p_white'], .75, yy, 0)
    return _put(H, 'signpost', x, y, rz, z, b)

def scooter(H, x, y, rz=0.0, z=PAVE):
    """a kick scooter lying on its side, length along local x"""
    def b(A0, m, K):
        A = on_(K, T(0, -1.3, .78, rx=-PI / 2))                    # built upright, then laid down on its side
        for wx in (-1.15, 1.15):
            A(torus(.32, .11, 20, 8), m['p_purple'], wx, 0, .43, rx=PI / 2); A(lathe([(0, -.1), (.22, -.1), (.22, .1), (0, .1)], 14), m['p_white'], wx, 0, .43, rx=PI / 2)
        A(rbox(1.9, .62, .16, .08, 2), m['p_pink'], -.1, 0, .48); A(rbox(1.3, .46, .05, .02, 1), m['p_black'], -.25, 0, .575)
        _bar(A, [(.8, 0, .55), (1.08, 0, .95), (1.15, 0, .5)], .08, m['p_pink']); _bar(A, [(1.08, 0, .95), (.88, 0, 2.9)], .08, m['steel'])
        _bar(A, [(.88, -.6, 2.9), (.88, .6, 2.9)], .065, m['steel'])
        for q in (-1, 1): _bar(A, [(.88, q * .42, 2.9), (.88, q * .66, 2.9)], .11, m['p_black'])
        _bar(A, [(-1.15, 0, .76), (-.85, 0, .55)], .07, m['p_pink'])
    return _put(H, 'scooter', x, y, rz, z, b)

def football(H, x, y, rz=0.0, z=PAVE):
    def b(A, m, K):
        R = .49; A(ball(28), m['p_white'], 0, 0, R, s=R); p = (1 + 5 ** .5) / 2
        for v in [(0, a, b_ * p) for a in (-1, 1) for b_ in (-1, 1)] + [(a, b_ * p, 0) for a in (-1, 1) for b_ in (-1, 1)] + [(a * p, 0, b_) for a in (-1, 1) for b_ in (-1, 1)]:
            n = np.array(v, float); n /= np.linalg.norm(n); u = np.cross(n, (0, 0, 1) if abs(n[2]) < .9 else (1, 0, 0)); u /= np.linalg.norm(u); w = np.cross(n, u)
            P = [[tuple(np.array((0, 0, R)) + (R + .006) * (math.cos(t) * n + math.sin(t) * (math.cos(a) * u + math.sin(a) * w))) for t in (.34, .17, .001)] for a in np.arange(5) / 5 * 2 * PI]
            A(grid(P, True), m['p_black'])
    return _put(H, 'football', x, y, rz, z, b)

def hopscotch(H, x, y, rz=0.0, z=PAVE):
    def b(A, m, K): A(card(2.3, 5.75), m['p_chalk'], 0, 0, .02 - .012, rx=-PI / 2)
    return _put(H, 'hopscotch', x, y, rz, z, b)

def cat_box(H, x, y, rz=0.0, z=PAVE):
    def b(A, m, K):
        c, d = m['p_card'], m['p_card2']; w, dp, h = 1.6, 1.25, 1.0
        A(rbox(w, dp, .08, .02, 1), d, 0, 0, .04)
        for q in (-1, 1): A(rbox(w, .08, h, .02, 1), c, 0, q * dp / 2, h / 2); A(rbox(.08, dp, h, .02, 1), c, q * w / 2, 0, h / 2)
        for q in (-1, 1):
            a = .75; A(rbox(w - .04, .56, .06, .02, 1), c, 0, q * (dp / 2 + .26 * math.cos(a)), h + .26 * math.sin(a), rx=q * a)
            a = -.55 if q < 0 else .25; A(rbox(.62, dp - .04, .06, .02, 1), c, q * (w / 2 + .29 * math.cos(a)), 0, h + .29 * math.sin(a), ry=-q * a)
        A(rbox(.34, .02, h * .9, .008, 1), d, 0, -dp / 2 - .045, h * .52)
        for dx, dz, s in ((-.5, .55, .11), (-.62, .70, .05), (-.50, .75, .05), (-.38, .70, .05)): A(ball(10), m['p_black'], dx, -dp / 2 - .045, dz, s=(s, .012, s))
        A(rbox(1.3, .95, .14, .06, 2), m['p_red'], 0, 0, .16)
    return _put(H, 'catbox', x, y, rz, z, b)

def puddle(H, x, y, rz=0.0, z=0.0, seed=1, size=1.0):
    def b(A, m, K):
        r = random.Random(seed); ph = [r.uniform(0, 6) for _ in range(3)]
        def rim(a): return 1 + .22 * math.sin(2 * a + ph[0]) + .16 * math.sin(3 * a + ph[1]) + .08 * math.sin(5 * a + ph[2])
        for cx, cy, R in ((0, 0, 1.0), (1.55, .75, .34)):
            P = [[(cx + R * f * rim(a) * 1.35 * math.cos(a), cy + R * f * rim(a) * math.sin(a), h) for f, h in ((1.0, .010), (.93, .015), (.001, .015))] for a in np.arange(36) / 36 * 2 * PI]
            A(grid(P, True), m['p_puddle'])
    return _put(H, f'puddle{seed}', x, y, rz, z, b, size)

def kite(H, x, y, rz=0.0, z=0.0, h=8.0):
    """diamond kite facing -y at height h over its origin, with a tail of bows"""
    def b(A, m, K):
        M = on_(K, T(0, 0, h, ry=.45)); c = [(0, 1.45), (-1.0, .35), (0, -1.25), (1.0, .35)]; mid = (0, .35)
        for i, cc in enumerate(('p_red', 'p_yellow', 'p_blue', 'p_green')): M(prism([mid, c[i], c[(i + 1) % 4]], .07, .012, 1, back=True), m[cc])
        _bar(M, [(0, -.1, 1.4), (0, -.1, -1.2)], .035, m['wood'], 5); _bar(M, [(-.95, -.1, .35), (.95, -.1, .35)], .035, m['wood'], 5)
        for q in (-1, 1): M(ball(10), m['p_black'], q * .26, -.09, .62, s=(.1, .03, .14))
        _bar(M, [(-.3, -.1, .12), (0, -.1, -.08), (.3, -.1, .12)], .04, m['p_black'], 5, 5)
        tail = curve([(-.5, -.05, h - 1.1), (.1, -.35, h - 2.0), (-.55, -.45, h - 2.6), (-.2, -.5, h - 3.4), (-.6, -.5, h - 4.1)], 8)
        A(tube(tail, .025, 4), m['p_black'])
        for i, cc in zip((8, 16, 24, 32), ('p_pink', 'p_yellow', 'p_mint', 'p_orange')):
            p = tail[min(i, len(tail) - 1)]
            for q in (-1, 1): A(prism([(0, 0), (q * .34, .2), (q * .34, -.2)], .06, .01, 1, back=True), m[cc], *p)
    return _put(H, 'kite', x, y, rz, z, b)

def pigeon(H, x, y, rz=0.0, z=PAVE, peck=False):
    def b(A, m, K):
        for q in (-1, 1):
            _bar(A, [(q * .15, 0, .06), (q * .14, .03, .36)], .038, m['p_pfoot'], 6)
            for a in (-.5, 0, .5): _bar(A, [(q * .15, 0, .035), (q * .15 + .17 * math.sin(a), -.17 * math.cos(a), .032)], .032, m['p_pfoot'], 5)
        A(ball(18), m['p_pbody'], 0, .06, .60, s=(.34, .50, .34), rx=.18)
        A(ball(12), m['p_pwing'], 0, .60, .65, s=(.2, .32, .07), rx=.12); A(rbox(.34, .14, .06, .025, 1), m['p_pdark'], 0, .87, .68, rx=.12)
        for q in (-1, 1):
            A(ball(14), m['p_pwing'], q * .29, .16, .66, s=(.11, .40, .23), rx=.12)
            for k in (0, 1): A(ball(8), m['p_pdark'], q * .375, .28 + .17 * k, .63 + .02 * k, s=(.035, .05, .17), rx=.75)
        hy, hz = (-.62, .52) if peck else (-.36, 1.16)
        A(tube([(0, -.22, .68), (0, (-.22 + hy) / 2 - .06, (.68 + hz) / 2), (0, hy, hz)], [.25, .17, .15], 12), m['p_pneck'])
        A(ball(16), m['p_pbody'], 0, hy, hz + .04, s=(.23, .24, .22))
        A(lathe([(0, 0), (.085, 0), (.0, .24)], 10), m['p_orange'], 0, hy - .19, hz + .01, rx=PI / 2 + (.7 if peck else .1))
        A(ball(8), m['p_white'], 0, hy - .21, hz + .09, s=(.07, .06, .045))
        for q in (-1, 1): A(ball(10), m['p_white'], q * .17, hy - .12, hz + .09, s=.085); A(ball(8), m['p_black'], q * .215, hy - .165, hz + .09, s=.052)
    return _put(H, 'pigeon_peck' if peck else 'pigeon', x, y, rz, z, b, .82)

# ---------------------------------------------------------------- dress the street
def _kite_in_tree(H):
    """on the outside of the leaves of the right-hand tree near y = 35, toward the camera"""
    bpy.context.view_layer.update()                                       # tree matrices are only fresh after this
    o = min(H['trees'], key=lambda t: (t.matrix_local.translation - Vector((8.9, 35, PAVE))).length)
    M = o.matrix_local.copy(); tree = BVHTree.FromPolygons([M @ v.co for v in o.data.vertices], [list(p.vertices) for p in o.data.polygons])
    c = M @ Vector((0, 0, 7.4)); d = Vector((-.62, -.78, 0)).normalized(); side = Vector((-d.y, d.x, 0)); reach = 0.0
    for dx in (-.9, -.45, 0, .45, .9):                                # nearest leaf over the whole kite, so it is not buried
        for dz in (-1.1, -.5, 0, .6, 1.2):
            hit = tree.ray_cast(c + side * dx + Vector((0, 0, dz)) + d * 12, -d)
            if hit[0] is not None: reach = max(reach, 12 - hit[3])
    p = c + d * (reach + .03)
    return kite(H, p.x, p.y, math.atan2(d.x, -d.y), 0.0, p.z)

R_, L_ = -PI / 2, PI / 2          # rz that turns a front toward the street on the right / left pavement
def dress(H):
    mats(H); P = H['props'] = {}
    def add(name, o): P.setdefault(name, []).append(o); return o
    def many(name, fn, spots, **kw):
        for x, y, rz in spots: add(name, fn(H, x, y, rz, **kw))
    many('hydrant', hydrant, [(7.95, -12.6, R_), (-7.95, 30.5, L_), (7.95, 58.6, R_)])
    many('letterbox', letterbox, [(8.25, -7.3, R_), (-8.1, 14.7, L_)])
    many('bench', bench, [(10.15, -5.6, R_), (-10.35, 11.6, L_), (10.15, 50.7, R_), (-10.35, 63.8, L_), (10.15, 101.0, R_)])
    add('bicycle', bicycle(H, 8.56, 22.2, PI / 2))                                # leans on the lamp at y=21.6
    add('bicycle', bicycle(H, -8.56, -2.9, -PI / 2, col='orange'))               # and on the lamp at y=-3
    add('dustbin', dustbin(H, 10.15, 24.8, R_)); add('dustbin', dustbin(H, -10.15, -5.6, L_, col='blue')); add('dustbin', dustbin(H, 10.15, 45.8, R_, col='blue')); add('dustbin', dustbin(H, -10.15, 53.0, L_))
    many('icecream_cart', ice_cream_cart, [(-9.25, 23.0, L_), (9.25, 77.9, R_)])
    many('tub_tulips', flower_tub_barrel, [(10.2, 32.3, 0), (-10.2, 35.4, 0), (10.2, 92.6, 0), (-10.2, 94.4, 0)])
    many('tub_bush', flower_tub_pot, [(-10.2, -13.8, 0), (10.2, 38.2, 0), (-10.2, 40.6, 1.0), (10.2, 59.4, 2.0), (-10.2, 76.6, .5)])
    many('tub_box', flower_tub_box, [(10.35, -15.6, R_), (-10.35, 27.0, L_), (10.35, 34.9, R_), (10.35, 86.0, R_)])
    many('newsrack', newspaper_rack, [(10.25, 8.3, R_), (-10.1, 50.7, L_), (10.1, 72.9, R_)])
    many('meter', parking_meter, [(7.7, -9.0, R_), (-7.7, 2.0, L_), (-7.7, 28.0, L_), (7.7, 39.0, R_), (-7.7, 54.6, L_)])
    many('manhole', manhole, [(-4.6, -7.5, .3), (4.6, 5.8, 1.2), (-4.6, 41.0, 2.0), (4.6, 70.0, .7)])
    add('traffic_light', traffic_light(H, 7.58, 15.25, 0))
    for x, y, rz, f in ((9.45, 11.2, R_, 'apple'), (9.45, 18.7, R_, 'orange'), (-9.45, .6, L_, 'orange'), (-9.45, 7.9, L_, 'apple')): add('fruit_crate', fruit_crate(H, x, y, rz, fruit=f))
    many('signpost', sign_post, [(7.95, 26.2, -.3), (-7.9, 34.2, PI - .2)])
    add('scooter', scooter(H, 8.6, 66.6, 1.4)); add('scooter', scooter(H, -8.15, -11.0, 1.75))
    many('football', football, [(8.2, .2, .4), (-8.8, 68.0, 1.5)])
    many('hopscotch', hopscotch, [(8.3, 43.0, 0)])
    many('catbox', cat_box, [(10.05, 22.3, R_ + .25), (-10.1, 47.9, L_ - .2)])
    for i, (x, y, rz, s) in enumerate(((4.8, -9.0, .5, 1.1), (-5.3, 4.0, 2.2, 1.0), (5.4, 11.5, 1.3, .85), (-5.2, 32.5, .2, 1.0), (5.2, 45.0, 2.8, .9))): add('puddle', puddle(H, x, y, rz, seed=i + 1, size=s))
    add('kite', _kite_in_tree(H))
    H['pigeons'] = [pigeon(H, x, y, rz, peck=p) for x, y, rz, p in ((7.8, 10.9, -.6, False), (7.9, 12.4, .5, True), (8.15, 14.0, -1.9, False), (8.3, 9.55, -1.1, True), (-8.2, 13.0, 1.4, False))]
    P['pigeons'] = H['pigeons']
    return H
