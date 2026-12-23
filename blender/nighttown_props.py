# nighttown_props.py - 23 Dec 2026: everything between the houses of nighttown.py: gate tower with the clock, street lamps, lamps on wires, bare trees, arches over the alleys, garden wall,
# fences and DO NOT PULL boards round the ropes, bins, crates, bike, posters; the back rows, gardens, forest and hills round the town; smoke.
# Every maker takes the town H and writes into its lists (H['lamps'], H['wires'], H['trees'] ...). Positions are chosen in nighttown.py.
import math, random
import numpy as np
import bpy
import bigtown as BT
from nighttown_kit import *
from nighttown_house import House, _face, L3, lamphead, TILE, tile_field, ROOFS
import nighttown_tex as X, nighttown_street as ST

IRON = (.030, .031, .036)
gz = lambda x, y: float(BT.ground(np.array(float(x)), np.array(float(y))))


def mats(m):
    I = m['_img']; n = Nodes('lampglass'); u = n.new('SeparateXYZ'); n.L(n.uv(1.0), u.inputs[0]); v = n.math('MULTIPLY', n.math('SUBTRACT', u.outputs[1], .48), n.math('SUBTRACT', u.outputs[1], .48)); m['lampglass'] = n.set('#1a1410', .15, None, .5, None, (1, .58, .24), n.math('MULTIPLY', n.attr('lit', 'Fac', 'OBJECT'), n.mr(v, 0, .20, 13.0, 3.6)))
    n = Nodes('bulb'); m['bulb'] = n.set('#1a1410', .2, None, .5, None, (1, .66, .32), n.math('MULTIPLY', n.attr('lit', 'Fac', 'OBJECT'), 22.0))
    n = Nodes('clock'); c = n.tex(image('nt_clock', X.clock_face()), n.uv(1.0)); m['clock'] = n.set('#0c1218', .12, None, .7, None, c, n.math('MULTIPLY', n.attr('lit', 'Fac', 'OBJECT'), 1.45))
    n = Nodes('signs'); c = n.tex(image('nt_signs', X.signs()), n.uv(1.0)); m['signs'] = n.set(n.tint(c), .34, None, .5)
    n = Nodes('bark'); t = n.tex(I['wood'], n.uv(.5, .35)); m['bark'] = n.set(n.scale(n.attr('tint'), n.mr(t, .2, .8, .5, 1.6)), .36, None, .5)
    n = Nodes('hills'); t = n.tex(image('nt_groundmap', X.ground_map()), n.uv(1 / 150, 1 / 150, 0, 0, n.pos())); d = n.tex(I['plaster'], n.uv(1 / 14, 1 / 14, 0, 0, n.pos())); m['hills'] = n.set(n.scale(n.tint(t), n.mr(d, .2, .8, .6, 1.4)), .62, None, .3)
    n = Nodes('fir', .7, .3); m['fir'] = n.set(n.attr('tint'), .6)
    n = Nodes('smoke'); im = image('nt_smoke', X.smoke()); q = n.tex(im, n.uv(1.0), None, 'CLIP'); tr = n.new('BsdfTransparent'); em = n.new('Emission'); em.inputs['Color'].default_value = (.30, .40, .52, 1); em.inputs['Strength'].default_value = .42; mx = n.new('MixShader'); n.L(n.math('MULTIPLY', q.outputs['Alpha'], n.attr('tint', 'Fac')), mx.inputs[0]); n.L(tr.outputs[0], mx.inputs[1]); n.L(em.outputs[0], mx.inputs[2]); n.L(mx.outputs[0], n.nt.nodes['Material Output'].inputs['Surface']); n.nt.nodes.remove(n.b); m['smoke'] = n.m; m['_smoke_em'] = em


def lampobj(H, G, kind, p, power, r, col=(1.0, .60, .26), M=None, light_=True):
    """glass object G (Kit) + light -> entry of H['lamps']"""
    o = G.make(None, M) if isinstance(G, Kit) else G
    if o is not None: o['lit'] = 1.0; o.visible_shadow = False
    L_ = None
    if light_: L_ = light('POINT', p, power, col, r, name='nt_lamp'); L_.visible_camera = False
    e = dict(o=o, light=L_, kind=kind, p=Vector(p), W=power, r=r, col=col, k=1.0); H['lamps'].append(e); return e


# ---------------------------------------------------------------- iron street lamp
LH = 8.9                                                                # height of the post; the lantern stands on it
def lamp_kits():
    """(post, glass) as shapes, foot at 0"""
    K, G = Kit('street_lamp'), Kit('street_lamp_glass'); return K, G
def street_lamp(H, x, y, power=1500):
    m = H['m']
    if 'lampme' not in H:
        K, G = lamp_kits(); A, g = at(K), at(G); c = np.array(IRON) * 1.1; prof = [(0, 0), (.62, 0), (.62, .30), (.54, .36), (.50, .70), (.40, .82), (.34, 1.5), (.42, 1.56), (.42, 1.72), (.25, 1.84), (.21, 2.2)]; A(sh(lathe(prof, 14)), m['iron'], tint=c); zz = np.linspace(2.2, LH, 26); a = np.arange(16) / 16 * 2 * PI
        P = np.array([[((.19 - .075 * (z - 2.2) / (LH - 2.2)) * (1 + (.10 if i % 2 else -.06)) * math.cos(b), (.19 - .075 * (z - 2.2) / (LH - 2.2)) * (1 + (.10 if i % 2 else -.06)) * math.sin(b), z) for z in zz] for i, b in enumerate(a)]); A(net(P, wrap=True), m['iron'], tint=c); [A(torus(r, .05, 14, 6), m['iron'], 0, 0, z, tint=c) for z, r in ((2.25, .20), (5.4, .17), (7.6, .15), (LH, .14))]; A(torus(.13, .10, 12, 6), m['iron'], 0, 0, 7.3, tint=c)
        A.bar((-.75, 0, 7.75), (.75, 0, 7.75), .045, m['iron'], tint=c); [A(ball(8), m['iron'], q * .78, 0, 7.75, s=.08, tint=c) for q in (-1, 1)]
        for i in range(4): b = i * PI / 2 + PI / 4; A.tube([(.10 * math.cos(b), .10 * math.sin(b), LH - .55), (.42 * math.cos(b), .42 * math.sin(b), LH - .35), (.36 * math.cos(b), .36 * math.sin(b), LH + .12), (.24 * math.cos(b), .24 * math.sin(b), LH + .22)], .04, m['iron'], 5, 4, c)
        lamphead(m, A, g, 0, 0, LH + .16, 1.42); H['lampme'] = (K.mesh(), G.mesh())
    r = random.Random(int(x * 13 + y * 7)); M = T(x, y, .40, rz=r.uniform(0, 3), rx=r.gauss(0, .012), ry=r.gauss(0, .014)); o = put('nt_street_lamp', H['lampme'][0], None, M); g = put('nt_street_lamp_glass', H['lampme'][1], None, M); e = lampobj(H, g, 'street', M @ Vector((0, 0, LH + 1.02)), power, .30); e.update(post=o, M=M.copy(), xy=(x, y)); return e


# ---------------------------------------------------------------- lamps on wires, bare wires
def sagline(p, q, sag, n=22): u = np.linspace(0, 1, n)[:, None]; P = np.array(p, float) * (1 - u) + np.array(q, float) * u; P[:, 2] -= (sag * 4 * u * (1 - u))[:, 0]; return P
def hang_lamp(H, p, q, u=.5, sag=1.7, drop=1.0, power=1100):
    """wire from p to q (points on the walls), lamp at the part u of it"""
    m = H['m']; P = sagline(p, q, sag); c = P[0] * 0 + np.array([np.interp(u, np.linspace(0, 1, len(P)), P[:, i]) for i in range(3)]); K = Kit('wirelamp'); A = at(K); A.tube(P, .035, m['iron'], 5, tint=IRON); A.bar(P[0] - (0, 0, 0), P[0] + (0, 0, .0001), .12, m['iron'], tint=IRON)
    for e in (P[0], P[-1]): A(ball(8), m['iron'], *e, s=.12, tint=IRON)
    x, y, z = c; A.tube([(x, y, z), (x + .05, y, z - drop * .5), (x, y, z - drop)], .03, m['iron'], 5, 3, IRON); B = A.to(x, y, z - drop - .75); B(sh(lathe([(.86, 0), (.80, .10), (.44, .34), (.20, .44), (.17, .74), (.08, .80), (0, .82)], 18), 'shade'), m['iron'], tint=(.045, .085, .07)); B(S(*(lambda q: (q.V, -q.N, q.U, [f[:, ::-1] for f in q.F]))(sh(lathe([(.84, .005), (.78, .09), (.42, .31), (.0, .36)], 18), 'shade_in'))), m['paint'], tint=(.30, .20, .11)); G = Kit('wirelamp_glass'); at(G)(ball(12), m['bulb'], x, y, z - drop - .60, s=(.19, .19, .24)); o = K.make(); H['wires'].append(dict(P=P, o=o, r=.05, y=y)); e = lampobj(H, G, 'wire', (x, y, z - drop - .74), power, .22); e['post'] = o; H['wires'][-1]['lamp'] = e; H['wires'][-1]['box'] = (x, y, 1.0, z - drop - .8); return e
def wire(H, p, q, sag=1.2, r=.028): P = sagline(p, q, sag); K = Kit('wire'); A = at(K); A.tube(P, r, H['m']['iron'], 4, tint=IRON); [A(sh(lathe([(0, 0), (.09, 0), (.09, .08), (.05, .11), (.09, .15), (.09, .23), (0, .25)], 8), 'insu'), H['m']['paint'], *e, tint=(.55, .5, .42)) for e in (P[0], P[-1])]; o = K.make(); H['wires'].append(dict(P=P, o=o, r=r, y=float(P[:, 1].mean())))


# ---------------------------------------------------------------- bare trees
def tree_mesh(m, seed, h=15.0, fine=True):
    r = random.Random(seed); R = np.random.default_rng(seed); segs = {8: [], 5: [], 4: [], 3: []}; Q = .86
    def branch(p, d, rad_, L, n, lvl):
        p, d = Vector(p), Vector(d).normalized(); st = L / n; pts = [(p.copy(), rad_)]
        for i in range(n):
            d = (d + Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, .8))) * (.10 + .055 * lvl) + Vector((0, 0, .05 if lvl < 2 else .015))).normalized(); q = p + d * st; segs[(8, 5, 4, 3, 3)[lvl]].append((p.copy(), q.copy(), rad_)); p = q; rad_ *= Q; pts.append((p.copy(), rad_))
        if lvl >= (4 if fine else 3): return
        kids = (5, 5, 4, 3)[lvl] + r.choice((0, 1)); a0 = r.uniform(0, 6)
        for k in range(kids):
            t = (.42 + .58 * (k + .5) / kids) if lvl else (.52 + .48 * (k + .6) / kids); i = min(n - 1, int(t * n)); b, br = pts[i + 1]; ax = (pts[min(n, i + 1)][0] - pts[i][0]).normalized(); s_ = ax.orthogonal().normalized(); s_.rotate(Matrix.Rotation(a0 + k * 2.4, 3, ax)); an = r.uniform(.55, 1.05); nd = ax * math.cos(an) + s_ * math.sin(an); branch(b, nd, br * r.uniform(.52, .74), L * r.uniform(.50, .72) * (.80 if lvl == 0 else 1), max(3, n - 1), lvl + 1)
    branch((0, 0, -.3), (r.uniform(-.1, .1), r.uniform(-.1, .1), 1), .034 * h, h * .50, 6, 0); K = Kit(f'tree{seed}')
    for sd, q in segs.items():
        if not q: continue
        A = np.array([a for a, _, _ in q]); B = np.array([b for _, b, _ in q]); rr = np.array([c for *_, c in q]); d = B - A; L = np.linalg.norm(d, axis=1); d = d / L[:, None]; u = np.cross(d, [0.0, 0.0, 1.0]); bad = np.linalg.norm(u, axis=1) < 1e-3; u[bad] = [1, 0, 0]; u /= np.linalg.norm(u, axis=1)[:, None]; v = np.cross(d, u); M = np.zeros((len(q), 4, 4), np.float32); M[:, :3, 0] = u * rr[:, None]; M[:, :3, 1] = v * rr[:, None]; M[:, :3, 2] = d * (L * 1.04)[:, None]; M[:, :3, 3] = A; M[:, 3, 3] = 1; K.many(cyl(1.0, Q, 1.0, sd, sd > 4), m['bark'], M, R.uniform(.7, 1.3, (len(q), 1)) * np.array([.075, .066, .058]))
    return K.mesh()
def tree(H, x, y, k=0, s=1.0, rz=0.0, z=None):
    m = H['m']
    if 'treeme' not in H: H['treeme'] = [tree_mesh(m, q, 15.0, q < 13) for q in (11, 12, 13, 14)]
    o = put('nt_tree', H['treeme'][k % 4], None, T(x, y, (gz(x, y) if z is None else z), rz=rz, s=s)); H['trees'].append(o); return o


# ---------------------------------------------------------------- gate tower at the end of the street
def tower(H, y=118.3):
    m = H['m']; s = House(H, 99, dict(side=1, y=(0, 15.1), fl=[17.0, 13.0, 12.0, 12.0], jet=[0, 0, 0], lean=(-.9, .0), roof='slate', lit=1.0)); s.M0 = T(0, y, 0); s.D = 13.0; s.top = 84.0; s.sag = 0; A, g, r = s.A, s.g, s.py; W = 15.0; w2 = W / 2; base = s.warp
    def warp(V): o = base(V); z = np.clip(V[:, 2] - 54, 0, None); o[:, 0] += .0026 * z ** 2; return o
    s.K.warp = s.G.warp = s.Q.warp = warp; D_ = s.D; st = L3('#8d887c'); arch = (-4.2, 4.2, 0.0, 11.8, 1.0)
    def side(f): return A.to(*{0: (0, 0, 0), 1: (w2, D_ / 2, 0), 2: (0, D_, 0), 3: (-w2, D_ / 2, 0)}[f], rz=(0, PI / 2, PI, -PI / 2)[f]), g.to(*{0: (0, 0, 0), 1: (w2, D_ / 2, 0), 2: (0, D_, 0), 3: (-w2, D_ / 2, 0)}[f], rz=(0, PI / 2, PI, -PI / 2)[f])
    for f in range(4):
        B, bg = side(f); hw = w2 if f % 2 == 0 else D_ / 2; zc = (0, 17, 31, 42.5, 54); front = f % 2 == 0
        s.wall(B, -hw, hw, 0, 17, [arch] if f == 0 else [(-4.2, 4.2, 0, 11.8, 1.0)] if f == 2 else [], m['ashlar'], D_ if f == 0 else .01); h1 = [(-4.6, -3.2, 20.5, 24.5, 1.0), (3.2, 4.6, 20.5, 24.5, 1.0), (-1.0, 1.0, 21.5, 27.0, 1.0)] if front else [(-.8, .8, 21, 25, 1.0)]; s.wall(B, -hw, hw, 17, 31, h1, m['ashlar'], .8); s.wall(B, -hw, hw, 31, 42.5, [], m['ashlar']); h3 = [(q * 2.6 - 1.5, q * 2.6 + 1.5, 44.6, 51.6, 1.0) for q in (-1, 1)]; s.wall(B, -hw, hw, 42.5, 54, h3, m['ashlar'], .9, step=5)
        for a, b, c, d, _ in h1: s.window(B, bg, (a + b) / 2, c, b - a, d - c, 'stone', rd=1.0, dep=.8, bars=3, tint=np.array((1, .80, .52)) * r.choice((1.0, .8)))
        for a, b, c, d, _ in h3: s.ring(B, (a + b) / 2, d - 1.5, 1.5, 1.5, .5, 9, .16, st); [B(bx(3.0, .10, .75, .02), m['beam'], (a + b) / 2, .55, zz, rx=-.6, tint=(.05, .045, .04)) for zz in np.arange(c + .3, d - .6, .85)]
        for zz, o, h in ((17, .42, .55), (31, .34, .45), (42.5, .40, .50), (54, .75, .70)): B(bx(round(2 * hw + 2 * o, 2), round(o * 2, 2), h, .10), m['stone'], 0, 0, zz, tint=st * r.uniform(.9, 1.05)); [B(bx(.42, .60, .55, .08), m['stone'], x, -.15, zz - .52, tint=st * r.uniform(.75, 1.05)) for x in np.arange(-hw + .5, hw, 1.05)] if zz > 40 else None
        for q in (-1, 1): [B(bx(1.25 if i % 2 else .85, .24, .84, .07), m['stone'], q * (hw - (.55 if i % 2 else .36)), -.06, .6 + i * .9, tint=st * r.uniform(.72, 1.1)) for i in range(60) if .6 + i * .9 < 53.4]
        for i in range(9): B(bx(.95, .5, 1.15, .06), m['stone'], (i - 4) * (2 * hw + 1.0) / 9.2, -.55, 55.0, tint=st * r.uniform(.75, 1.05))                                                                      # battlements
        if front:                                                                                      # the clock
            R = 3.9; B(sh(lathe([(R + .62, 0), (R + .62, .32), (R + .28, .48), (R, .30), (R, .0)], 44)), m['stone'], 0, 0, 36.8, rx=PI / 2, tint=st * 1.08); a = np.linspace(0, 2 * PI, 45)[:-1]; P = np.stack([R * np.cos(a), 0 * a - .12, 36.8 + R * np.sin(a)], 1); bg(quad(P, np.stack([.5 + .492 * np.cos(a), .5 + .492 * np.sin(a)], 1), (0, -1, 0)), m['clock'])
            [B(bx(.9, .7, 1.5, .10), m['stone'], q * 5.6, -.1, zz, tint=st) for q in (-1, 1) for zz in (33.6, 40.2)]
    B, bg = side(0); s.ring(B, 0, 11.8 - 4.2, 4.2, 4.2, .95, 19, .30, st); s.ring(side(2)[0], 0, 7.6, 4.2, 4.2, .95, 19, .30, st)
    for q in (-1, 1):
        for zz, dd, ww in ((0, 1.9, 1.9), (6.5, 1.35, 1.6)): A(bx(ww, dd, 7.0 if zz == 0 else 6.0, .12), m['ashlar'], q * (w2 - .6), -dd / 2 + .1, zz + (3.5 if zz == 0 else 3.0)); A(bx(ww + .2, dd + .25, .28, .08), m['stone'], q * (w2 - .6), -dd / 2 + .05, zz + (7.0 if zz == 0 else 6.0), rx=.25, tint=st)
    # iron gate, half open; lantern in the passage
    for q in (-1, 1): B = A.to(q * 4.1, 1.2, 0, rz=q * -1.25); [B.bar((-q * i * .42, 0, .3), (-q * i * .42, 0, 8.4 + 1.6 * math.sin(i / 9 * PI / 2)), .055, m['iron'], tint=IRON) for i in range(10)]; [B(bx(4.0, .10, .16, .02), m['iron'], -q * 1.95, 0, zz, tint=IRON) for zz in (.7, 4.2, 8.0)]
    A.bar((0, 5, 11.6), (0, 5, 9.4), .04, m['iron'], tint=IRON); lamphead(m, A, at(s.Q), 0, 5, 7.4, 1.5); s.lamps.append(('gate', (0, 5, 8.3)))
    # bell
    A(sh(lathe([(0, 0), (1.5, 0), (1.42, .25), (1.05, 1.2), (.85, 2.1), (.45, 2.6), (0, 2.7)], 20)), m['zinc'], 0, D_ / 2, 46.4, tint=(.30, .22, .10)); A(bx(9.0, .6, .6, .08), m['beam'], 0, D_ / 2, 49.6, tint=(.05, .04, .03)); s.g(quads([[(-w2 + 1.2, D_ / 2 + 2.6, 43), (w2 - 1.2, D_ / 2 + 2.6, 43), (w2 - 1.2, D_ / 2 + 2.6, 53), (-w2 + 1.2, D_ / 2 + 2.6, 53)]], [[(.70, .02), (.80, .02), (.80, .20), (.70, .20)]], (0, -1, 0)), m['glass'], tint=(.55, .42, .28))
    # steep roof out of big tiles, with a flared foot, four corner turrets, little dormers
    zb, H1, hb = 54.3, 27.5, 1.35; hx_, hy = w2 + 1.0, D_ / 2 + 1.0; R_ = np.random.default_rng(9); sc = 1.55
    for f in range(4):
        w_, dd = (hx_, hy) if f % 2 == 0 else (hy, hx_); B = A.to(*(((0, 0), (w2, D_ / 2), (0, D_), (-w2, D_ / 2))[f]), 0, rz=(0, PI / 2, PI, -PI / 2)[f]); off = 1.0
        for lo, hi, a0, a1 in ((0.0, .13, 1.0, .74), (.13, 1.0, .74, 0.0)):                                          # two slopes: flat foot, steep top
            z0, z1 = zb + lo * H1, zb + hi * H1; y0, y1 = -off + (1 - a0) * dd, -off + (1 - a1) * dd; Sl = math.hypot(y1 - y0, z1 - z0); an = math.atan2(z1 - z0, y1 - y0); W0, W1 = w_ * a0, w_ * a1; Mt, C = tile_field(2 * W0 / sc, Sl / sc, R_, ROOFS['slate'], lambda u, v: np.abs(u * sc - W0) > W0 + (W1 - W0) * np.clip(v * sc / Sl, 0, 1) + .05, .25); F = np.array(Matrix(((1, 0, 0, -W0), (0, math.cos(an), -math.sin(an), y0), (0, math.sin(an), math.cos(an), z0), (0, 0, 0, 1))) @ Matrix.Scale(sc, 4), np.float32); s.K.many(TILE, m['roof'], np.array(B.M0, np.float32)[None] @ (F[None] @ Mt), C); B(quad([(-W0, y0, z0), (W0, y0, z0), (W1, y1, z1), (-W1, y1, z1)], [(0, 0), (4, 0), (4, 4), (0, 4)], (0, -1, .5)), m['beam'], tint=(.02, .018, .016))
        x_ = lambda a: (a * w_, -off + (1 - a) * dd, 0)
        for (a0, z0), (a1, z1) in (((1.0, zb), (.74, zb + .13 * H1)), ((.74, zb + .13 * H1), (.0, zb + H1))): B.bar((x_(a0)[0], x_(a0)[1], z0 + .1), (x_(a1)[0], x_(a1)[1], z1 + .1), .17, m['roof'], 6, tint=L3('#3b4650'))
        a = .55; zz = zb + .13 * H1 + (.74 - a) / .74 * .87 * H1; yy = -off + (1 - a) * dd                                          # lit dormer
        for lo in ((0, 0),): E = B.to(0, yy - .55, zz); E(bx(1.7, 2.6, 2.0, .05), m['beam'], 0, 1.3, .7, tint=(.07, .06, .05)); bg2 = at(s.G, E.M0); bg2(quads([[(-.5, -.02, .1), (.5, -.02, .1), (.5, -.02, 1.4), (-.5, -.02, 1.4)]], [[(.85, .8), (.95, .8), (.95, .95), (.85, .95)]], (0, -1, 0)), m['glass'], tint=(1, .8, .5)); E(sh(prism([(-1.25, 0), (1.25, 0), (0, 1.9)], 2.8, .04, 1)), m['roof'], 0, 2.5, 1.65, tint=L3('#3b4650')); [E(bx(.10, .10, 1.4, .02), m['iron'], 0, -.05, .75, tint=IRON)]
    for qx in (-1, 1):
        for qy in (0, 1): X_, Y_ = qx * (w2 + .2), D_ * qy + (-.2 if qy == 0 else .2); A(sh(lathe([(0, 0), (.4, .4), (1.15, 1.7), (1.25, 1.9), (1.25, 5.6), (1.45, 5.8), (1.45, 6.1), (0, 6.1)], 12), 'turret'), m['ashlar'], X_, Y_, 51.2); A(sh(lathe([(1.62, 0), (1.25, 1.0), (.55, 4.0), (.06, 7.2), (0, 7.3)], 12), 'cone'), m['roof'], X_, Y_, 57.2, tint=L3('#3f4c5a')); A(ball(8), m['zinc'], X_, Y_, 64.6, s=.22, tint=(.5, .4, .2)); s.g(quads([[(X_ - .28, Y_ - 1.27, 54.2), (X_ + .28, Y_ - 1.27, 54.2), (X_ + .28, Y_ - 1.27, 55.9), (X_ - .28, Y_ - 1.27, 55.9)]], [[(.85, .8), (.95, .8), (.95, .95), (.85, .95)]], (0, -1, 0)), m['glass'], tint=(1, .78, .45)) if qy == 0 else None
    zt = zb + H1; A.bar((0, D_ / 2, zt - .5), (0, D_ / 2, zt + 4.0), .09, m['iron'], tint=IRON); A(ball(12), m['zinc'], 0, D_ / 2, zt + .5, s=.42, tint=(.55, .42, .18)); A.bar((-1.1, D_ / 2, zt + 1.9), (1.1, D_ / 2, zt + 1.9), .05, m['iron'], tint=IRON); a = np.linspace(-1.25, 1.25, 12); moon = [(1.05 * math.cos(t) - .1, 1.05 * math.sin(t)) for t in a] + [(.72 * math.cos(t) + .10, .84 * math.sin(t)) for t in a[::-1]]; A(sh(prism(moon, .08, .01, 1, back=True)), m['zinc'], 0, D_ / 2, zt + 3.4, tint=(.60, .46, .20))
    s.finish(); H['tower'] = H['house'].pop(99); return s
def town_wall(H, y=119.6):
    """old wall on both sides of the tower"""
    m = H['m']; K = Kit('townwall'); A = at(K); r = random.Random(2); st = L3('#8a857a')
    for q in (-1, 1):
        x = 7.4
        while x < 60: L = 9.0; h = 12.5 + .25 * math.sin(x); z = gz(q * (x + L / 2), y); A(bx(L, 2.6, h + 3, .10), m['ashlar'], q * (x + L / 2), y + 1.3, z + h / 2 - 1.5, rz=r.gauss(0, .006)); A(bx(L, 3.1, .34, .08), m['stone'], q * (x + L / 2), y + 1.2, z + h - .1, tint=st); [A(bx(1.3, .62, 1.5, .08), m['ashlar'], q * (x + .9 + i * 2.25), y + .05, z + h + .8) for i in range(4)]; x += L
    K.make()


# ---------------------------------------------------------------- alleys with an arch, garden wall
def alley(H, side, y0, y1, bridge=True, k=0):
    m = H['m']; s = House(H, 200 + k, dict(side=side, y=(y0 - .05, y1 + .05), fl=[9.2, 4.6], jet=[0], lean=(0, 0), lit=1.0, roof='slate' if k % 2 else 'rust', frame='#8f8a78')); A, g = s.A, s.g; W = y1 - y0 + .1; w = min(1.9, W - .5); st = L3('#858075'); s.wall(A, -W / 2, W / 2, 0, 9.2, [(-w / 2, w / 2, .3, 7.1, 1.0)], m['ashlar'], 1.3); s.ring(A, 0, 7.1 - w / 2, w / 2, w / 2, .40, 9, .10, st)
    for i in range(16): A(bx(round(W, 2), .95, .60, .05), m['slab'], 0, 1.8 + i * .86, .30 + i * .32, tint=L3('#76736b') * s.py.uniform(.8, 1.05))
    A(quads([[(-W / 2, 0, .35), (W / 2, 0, .35), (W / 2, 1.6, .35), (-W / 2, 1.6, .35)]], [[(0, 0), (W, 0), (W, 2), (0, 2)]], (0, 0, 1)), m['slab'], tint=L3('#76736b')); lamphead(m, A, at(s.Q), 0, 6.4, 6.6, .9); A.bar((0, 6.4, 8.6), (0, 6.4, 11), .03, m['iron'], tint=IRON); s.lamps.append(('alley', (0, 6.3, 7.1)))
    if bridge:
        B, bg = A.to(0, .25, 0), g.to(0, .25, 0); c = np.array((1, 1, 1)); hl = [(-.62, .62, 10.7, 13.0, 0)]; s.wall(B, -W / 2, W / 2, 9.2, 14.0, hl, m['beam'], .3, L3('#5a4431')); s.window(B, bg, 0, 10.7, 1.24, 2.3, 'board', dep=.3, tint=np.array((1, .8, .52)), bars=2); A(bx(round(W, 2), 4.2, .3, .04), m['beam'], 0, 2.2, 9.1, tint=s.beamc); t = math.tan(rad(42)); Sl = 3.4 / math.cos(rad(42)); F = Matrix(((1, 0, 0, -W / 2), (0, math.cos(rad(42)), -math.sin(rad(42)), -.55), (0, math.sin(rad(42)), math.cos(rad(42)), 13.75), (0, 0, 0, 1))); s.slope(F, W, Sl); s.deck(F, W, Sl)
        A(quad([(-W / 2, 4.4, 9), (W / 2, 4.4, 9), (W / 2, 4.4, 17), (-W / 2, 4.4, 17)], [(0, 0), (1, 0), (1, 1), (0, 1)], (0, 1, 0)), m['beam'], tint=s.beamc)
    s.finish(); H['alley'].append(H['house'].pop(200 + k)); H['win'][200 + k] = s.glass_o; return s
def garden(H, y0=26.0, y1=36.0):
    """a gap in the left row: old garden wall with an iron gate, behind it the big bare tree; the moon shines through here on the round place"""
    m = H['m']; K = Kit('garden'); A = at(K, T(-11.3, 0, 0)); r = random.Random(3); st = L3('#8a857a'); ym = (y0 + y1) / 2; h = 5.0
    for a, b in ((y0 + .05, ym - 1.5), (ym + 1.5, y1 - .05)): A(bx(.9, round(b - a, 2), h + .4, .08), m['ashlar'], -.45, (a + b) / 2, h / 2 - .2); n = int((b - a) / 1.1); [A(bx(1.15, round((b - a) / n - .04, 2), .26, .07), m['stone'], -.45, a + (i + .5) * (b - a) / n, h + .1, rz=r.gauss(0, .01), tint=st * r.uniform(.75, 1.05)) for i in range(n)]
    for q in (-1, 1): A(bx(1.25, .95, 6.4, .08), m['ashlar'], -.45, ym + q * 1.65, 3.2); A(bx(1.5, 1.2, .3, .08), m['stone'], -.45, ym + q * 1.65, 6.5, tint=st); A(ball(12), m['stone'], -.45, ym + q * 1.65, 7.0, s=.42, tint=st)
    for i in range(9): yy = ym - 1.1 + i * .275; zt = 4.6 + 1.2 * math.sin((i + .5) / 9 * PI); A.bar((-.4, yy, .5), (-.4, yy, zt), .035, m['iron'], tint=IRON); A(sh(lathe([(0, 0), (.07, .05), (0, .26)], 5), 'spear'), m['iron'], -.4, yy, zt, tint=IRON)
    [A(bx(.07, 2.4, .09, .02), m['iron'], -.4, ym, z, tint=IRON) for z in (.8, 2.4, 4.3)]
    A(quads([[(-13.4, y0, .02), (-1, y0, .02), (-1, y1, .02), (-13.4, y1, .02)]], [[(0, 0), (12, 0), (12, 10), (0, 10)]], (0, 0, 1)), m['mortar'], tint=L3('#4d4a35')); K.make(); H['bigtree'] = tree(H, -17.6, ym - .6, 0, 1.55, 2.2, .0)


# ---------------------------------------------------------------- fences, boards
def board(H, A, x, y, z, rz, i, w=2.3, post=2.4, tilt=0.0):
    """painted board i (0..5) on a post; z = ground, rz = 0 looks to -y"""
    m = H['m']; r = random.Random(int(x * 31 + y * 17)); B = A.to(x, y, z, rz=rz, ry=tilt); h = w * 2 / 3; zc = post + h / 2 - .25; c = L3('#6b5139') * r.uniform(.7, 1.05); u0, v0, u1, v1 = X.sign_cell(i); wood_ = m['beam']
    [B(bx(.17, .13, round(post + h * .8, 2), .02), wood_, q, .12, (post + h * .8) / 2 - .15, tint=c) for q in ((-w * .30, w * .30) if w > 2.5 else (0.0,))]; B(bx(round(w, 2), .09, round(h, 2), .02), wood_, 0, 0, zc, ry=r.gauss(0, .03), tint=c * 1.1); a = r.gauss(0, .0); B(quad([(-w / 2 + .02, -.052, zc - h / 2 + .02), (w / 2 - .02, -.052, zc - h / 2 + .02), (w / 2 - .02, -.052, zc + h / 2 - .02), (-w / 2 + .02, -.052, zc + h / 2 - .02)], [(u0 + .004, v0 + .006), (u1 - .004, v0 + .006), (u1 - .004, v1 - .006), (u0 + .004, v1 - .006)], (0, -1, 0)), m['signs'], tint=(.92, .92, .92))
def fence(H, A, x, y, z, R, kind, seed=0):
    """0 = pickets, 1 = iron posts with chains, 2 = rough planks on posts, 3 = stakes with a rope"""
    m = H['m']; r = random.Random(seed * 7 + 1); n = {0: 11, 1: 6, 2: 5, 3: 6}[kind]; a0 = r.uniform(0, 6); P = [(x + R * math.cos(a0 + i / n * 2 * PI), y + R * math.sin(a0 + i / n * 2 * PI)) for i in range(n)]; c = L3('#6d543d') * r.uniform(.7, 1.0)
    if kind == 0:
        for i, (px, py) in enumerate(P): b = a0 + i / n * 2 * PI; hh = r.uniform(1.25, 1.5); A(sh(prism([(-.15, 0), (.15, 0), (.15, 1.2), (0, 1.42), (-.15, 1.2)], .07, .015, 1, back=True), 'picket'), m['paint'], px, py, z, rz=b + PI / 2, rx=r.gauss(0, .05), ry=r.gauss(0, .05), s=(1, 1, hh / 1.4), tint=L3('#b9b2a0') * r.uniform(.55, .95))
        [A.tube([(x + (R - .05) * math.cos(t), y + (R - .05) * math.sin(t), z + zz) for t in np.linspace(a0, a0 + 2 * PI, 23)], .05, m['paint'], 5, tint=L3('#a59e8d')) for zz in (.42, .98)]
    elif kind == 1:
        for px, py in P: A(cyl(.17, .15, .10, 8), m['iron'], px, py, z, tint=IRON); A(cyl(.055, .05, 1.35, 6), m['iron'], px, py, z, rx=r.gauss(0, .04), ry=r.gauss(0, .04), tint=IRON); A(ball(8), m['iron'], px, py, z + 1.38, s=.10, tint=IRON)
        for i in range(n):
            if i == n - 1 and seed % 3 == 0: continue
            p, q = P[i], P[(i + 1) % n]; L = sagline((*p, z + 1.18), (*q, z + 1.18), .32, 13); A.tube(L, .035, m['iron'], 5, tint=IRON)
    elif kind == 2:
        for px, py in P: A(bx(.20, .20, 1.55, .03), m['beam'], px, py, z + .70, rx=r.gauss(0, .04), ry=r.gauss(0, .04), tint=c)
        for i in range(n):
            p, q = P[i], P[(i + 1) % n]; L = math.hypot(q[0] - p[0], q[1] - p[1]); a = math.atan2(q[1] - p[1], q[0] - p[0])
            for zz in (.55, 1.12):
                if r.random() < .88: A(bx(round(L + .25, 1), .07, .24, .02), m['paint'], (p[0] + q[0]) / 2, (p[1] + q[1]) / 2, z + zz, rz=a, ry=r.gauss(0, .06), tint=(L3('#c9c2ae') if (i + int(zz * 2)) % 2 else L3('#a83a2c')) * r.uniform(.6, .95))
    else:
        for px, py in P: A(cyl(.06, .035, 1.35, 6), m['beam'], px, py, z - .05, rx=r.gauss(0, .10), ry=r.gauss(0, .10), tint=c * 1.2)
        for zz in (.62, 1.10): L = np.concatenate([sagline((*P[i], z + zz), (*P[(i + 1) % n], z + zz), .14, 7)[:-1] for i in range(n)] + [np.array([[*P[0], z + zz]])]); A.tube(L, .035, m['paint'], 5, tint=L3('#b0392c') if zz > 1 else L3('#c9bfa2'))


# ---------------------------------------------------------------- small things near the camera
def bin_(H, A, x, y, z=.42, rz=0.0, lid=0.0):
    m = H['m']; c = np.array((.16, .17, .18)); B = A.to(x, y, z, rz=rz); prof = [(0, 0), (.62, 0), (.66, .06)]
    for i in range(6): prof += [(.66 + .024 * i, .10 + .30 * i), (.70 + .024 * i, .20 + .30 * i)]
    prof += [(.82, 1.92), (.86, 1.98), (.80, 2.0), (.78, 1.7)]; B(sh(lathe(prof, 20), 'bin'), m['zinc'], tint=c); q = B.to(0, 0, 2.0, rx=.05) if not lid else B.to(.9, -.35, .62, rx=1.15, rz=.6); q(sh(lathe([(0, .30), (.30, .28), (.70, .12), (.92, .02), (.94, -.06), (.88, -.04), (0, .2)][::-1], 20), 'lid') if False else sh(lathe([(0, 0), (.92, 0), (.94, .06), (.70, .18), (.30, .32), (0, .34)], 20), 'lid'), m['zinc'], tint=c * 1.15); q.tube([(-.22, 0, .30), (-.18, 0, .50), (.18, 0, .50), (.22, 0, .30)], .04, m['zinc'], 5, 3, c); [B.tube([(q_ * .84, -.18, 1.45), (q_ * .98, -.12, 1.25), (q_ * .98, .12, 1.25), (q_ * .84, .18, 1.45)], .035, m['zinc'], 5, 3, c) for q_ in (-1, 1)]
def crate(H, A, x, y, z=.42, rz=0.0, s=1.0, col='#7a5d40'):
    m = H['m']; r = random.Random(int(x * 91 + y * 37 + z * 5)); B = A.to(x, y, z, rz=rz); w = 1.5 * s; c = L3(col)
    for q in (-1, 1):
        for i in range(3): zz = (i + .5) * w / 3; B(bx(round(w, 2), .07, round(w / 3 - .05, 2), .015), m['beam'], 0, q * (w / 2 - .035), zz, tint=c * r.uniform(.7, 1.15)); B(bx(.07, round(w - .14, 2), round(w / 3 - .05, 2), .015), m['beam'], q * (w / 2 - .035), 0, zz, tint=c * r.uniform(.7, 1.15))
        for p in (-1, 1): B(bx(.14, .09, round(w, 2), .015), m['beam'], p * (w / 2 - .08), q * (w / 2 + .02), w / 2, tint=c * .8)
    [B(bx(round(w, 2), round(w / 4 - .04, 2), .06, .015), m['beam'], 0, (i - 1.5) * w / 4, w - .04, tint=c * r.uniform(.7, 1.1)) for i in range(4)]
def barrel(H, A, x, y, z=.42, rz=0.0, s=1.0, water=True):
    m = H['m']; r = random.Random(int(x * 7 + y * 5)); B = A.to(x, y, z, rz=rz, s=s); n = 14; c = L3('#6e4f34')
    for i in range(n): a = i / n * 2 * PI; w = 2 * math.pi / n; P = [[((.72 + .16 * math.sin(math.pi * t)) * math.cos(a + e * w * .48), (.72 + .16 * math.sin(math.pi * t)) * math.sin(a + e * w * .48), 2.1 * t) for t in np.linspace(0, 1, 7)] for e in (-1, 1)]; B(net(np.array(P), [[(2.1 * t, e * .16) for t in np.linspace(0, 1, 7)] for e in (-1, 1)]), m['beam'], tint=c * r.uniform(.7, 1.2))
    for zz, rr in ((.22, .77), (.62, .855), (1.48, .855), (1.88, .77)): B(sh(lathe([(rr, -.07), (rr + .025, -.06), (rr + .025, .06), (rr, .07)], 20), f'hoop{rr}'), m['iron'], 0, 0, zz, tint=(.07, .06, .055))
    B(cyl(.70, .70, .02, 20), m['water'] if water else m['beam'], 0, 0, 1.88, tint=c)
def pot(H, A, x, y, z=.42, s=1.0, kind=0):
    m = H['m']; r = random.Random(int(x * 11 + y * 3)); B = A.to(x, y, z, s=s, rz=r.uniform(0, 6)); B(sh(lathe([(0, 0), (.40, 0), (.58, .82), (.66, .84), (.66, 1.02), (.56, 1.02), (.52, .84), (0, .82)], 16), 'cpot'), m['roof'], tint=L3('#8a4c34') * r.uniform(.6, 1))
    for i in range(16): a, t = r.uniform(0, 6.3), r.uniform(.05, .55); L = r.uniform(.8, 1.7); B(cyl(.028, .010, 1.0, 4), m['leaf'], .2 * math.cos(a), .2 * math.sin(a), .8, rx=t * math.sin(a), ry=t * math.cos(a), s=(1, 1, L), tint=L3('#4a4a2c') * r.uniform(.5, 1.1)); d = Vector((math.sin(t * math.cos(a)), -math.sin(t * math.sin(a)), 1)).normalized() * L; [B(bx(.22, .13, .02, .006), m['leaf'], .2 * math.cos(a) + d.x * e, .2 * math.sin(a) + d.y * e, .8 + d.z * e, rz=r.uniform(0, 6), ry=r.uniform(-.8, .8), tint=L3(r.choice(('#4c5a2e', '#6d5a2a', '#59692f'))) * r.uniform(.5, 1.1)) for e in (.55, .78, .97)]
def firewood(H, A, x, y, z=.42, rz=0.0, n=6, rows=6):
    m = H['m']; r = random.Random(4); B = A.to(x, y, z, rz=rz)
    for j in range(rows):
        for i in range(n - (j % 2)): q = r.uniform(.17, .225); px, pz = (i - (n - 1) / 2 + .5 * (j % 2)) * .43, .22 + j * .37; B(cyl(q, q, 1.5, 9), m['bark'], px, .75, pz, rx=PI / 2, tint=L3('#4b3a2b') * r.uniform(.6, 1.1)); B(cyl(q * .92, q * .92, .02, 9), m['beam'], px, -.752, pz, rx=PI / 2, tint=L3('#a98458') * r.uniform(.6, 1.0))
def broom(H, A, x, y, z=.42, rz=0.0, lean=.22):
    m = H['m']; B = A.to(x, y, z, rz=rz, rx=-lean); B.bar((0, 0, .7), (0, 0, 4.2), .05, m['beam'], tint=L3('#8a6a44')); r = random.Random(1); [B.bar((0, 0, .95), (r.uniform(-.28, .28), r.uniform(-.12, .12), 0), .02, m['leaf'], 4, tint=L3('#7a5c2e') * r.uniform(.6, 1.2)) for _ in range(46)]; B(torus(.12, .03, 10, 5), m['iron'], 0, 0, .8, tint=(.2, .05, .04))
def handcart(H, A, x, y, z=.42, rz=0.0):
    m = H['m']; c = L3('#5d6b4f'); B = A.to(x, y, z, rz=rz); C = B.to(0, 0, 1.25, rx=.12); [C(bx(.32, 3.4, .10, .02), m['beam'], -.72 + i * .36, 0, 0, tint=L3('#7a5d40') * random.Random(i).uniform(.7, 1.1)) for i in range(5)]; [C(bx(.10, 3.5, .62, .03), m['paint'], q * .95, 0, .30, tint=c) for q in (-1, 1)]; [C(bx(1.9, .10, .62, .03), m['paint'], 0, q * 1.7, .30, tint=c) for q in (-1, 1)]; [C(bx(.12, 3.0, .14, .02), m['beam'], q * .75, 2.6, -.05, tint=L3('#6b4f35')) for q in (-1, 1)]
    for q in (-1, 1):
        W_ = B.to(q * 1.15, 0, 1.0, ry=PI / 2); W_(torus(.92, .075, 26, 6), m['beam'], tint=L3('#4a3626')); W_(torus(1.0, .03, 26, 4), m['iron'], tint=(.08, .075, .07)); [W_.bar((0, 0, 0), (.9 * math.cos(a), .9 * math.sin(a), 0), .045, m['beam'], tint=L3('#6b4f35')) for a in np.arange(10) / 10 * 2 * PI]; W_(cyl(.16, .16, .3, 8), m['beam'], 0, 0, -.15, tint=L3('#4a3626'))
    B.bar((-1.2, 0, 1.0), (1.2, 0, 1.0), .06, m['iron'], tint=IRON); B.bar((0, 1.5, .98), (0, 1.6, .0), .06, m['beam'], tint=L3('#6b4f35'))
def bicycle(H, A, x, y, z=.42, rz=0.0, lean=.17, col='#2c5a55'):
    """length along local x, leans to local +y"""
    m = H['m']; B = A.to(x, y, z, rz=rz, rx=-lean); c = L3(col); st = np.array((.32, .33, .34)); R = .98
    for wx in (-1.38, 1.38):
        B(torus(R, .075, 34, 7), m['mortar'], wx, 0, R + .07, rx=PI / 2, tint=(.03, .03, .033)); B(torus(R - .10, .035, 34, 6), m['zinc'], wx, 0, R + .07, rx=PI / 2, tint=st); B(cyl(.09, .09, .24, 8), m['zinc'], wx, .12, R + .07, rx=PI / 2, tint=st)
        for i in range(18): a = i * PI / 9; B.bar((wx, .05 * (-1) ** i, R + .07), (wx + .88 * math.cos(a), 0, R + .07 + .88 * math.sin(a)), .010, m['zinc'], 3, tint=st)
        B.tube([(wx + 1.12 * math.cos(a), 0, R + .07 + 1.12 * math.sin(a)) for a in np.linspace(.30, 2.6, 14)], .055, m['paint'], 5, tint=c)
    h0, h1, bb, se, hd = (-1.38, 0, 1.05), (1.38, 0, 1.05), (-.18, 0, .92), (-.62, 0, 2.25), (.92, 0, 2.30)
    for a, b in ((h0, bb), (h0, se), (bb, se), (bb, (.98, 0, 1.95)), (se, hd), (hd, (1.0, 0, 1.9))): B.bar(a, b, .062, m['paint'], 8, tint=c)
    B.tube([(1.0, 0, 1.95), (1.12, 0, 1.6), h1], .05, m['paint'], 6, 4, c); B.bar(se, (-.72, 0, 2.62), .045, m['zinc'], tint=st); B(bx(.86, .34, .16, .07), m['mortar'], -.74, 0, 2.70, ry=-.06, tint=(.05, .032, .022)); B.bar(hd, (.84, 0, 2.86), .045, m['zinc'], tint=st); B.tube([(.38, -.62, 2.80), (.70, -.52, 2.95), (.84, 0, 2.88), (.70, .52, 2.95), (.38, .62, 2.80)], .042, m['zinc'], 6, 4, st); [B.bar((.52, q * .60, 2.86), (.26, q * .64, 2.74), .07, m['mortar'], tint=(.04, .03, .02)) for q in (-1, 1)]
    B(torus(.25, .035, 18, 5), m['zinc'], -.18, -.12, .92, rx=PI / 2, tint=st); B.tube([(-.18, -.12, 1.17), (-1.38, -.12, 1.17), (-1.42, -.12, .95), (-.18, -.12, .67)], .02, m['iron'], 4, tint=IRON); [(B.bar((-.18, q * .16, .92), (-.18 + q * .34, q * .22, .92 - q * .28), .04, m['zinc'], tint=st), B(bx(.36, .24, .08, .02), m['mortar'], -.18 + q * .34, q * .36, .92 - q * .28, tint=(.03, .03, .03))) for q in (-1, 1)]
    B(sh(lathe([(0, 0), (.13, .02), (.17, .16), (.12, .28), (0, .30)], 10), 'blamp'), m['zinc'], 1.02, 0, 2.42, ry=PI / 2, tint=(.4, .38, .33)); W_ = L3('#8a6a44'); C = B.to(1.62, 0, 2.05); C(bx(.80, .80, .05, .02), m['beam'], tint=W_)
    for i in range(7): t = i / 6 * 2 - 1; [C.bar((q * .40, t * .40, 0), (q * .46, t * .46, .55), .02, m['beam'], 4, tint=W_) for q in (-1, 1)]; [C.bar((t * .40, q * .40, 0), (t * .46, q * .46, .55), .02, m['beam'], 4, tint=W_) for q in (-1, 1)]
    for zz, e in ((.2, .42), (.38, .44), (.55, .46)): C.tube([(-e, -e, zz), (e, -e, zz), (e, e, zz), (-e, e, zz), (-e, -e, zz)], .028, m['beam'], 4, tint=W_)
def bench(H, A, x, y, z=.42, rz=0.0):
    m = H['m']; B = A.to(x, y, z, rz=rz); w = L3('#6d4c33'); [B(bx(4.4, .34, .13, .04), m['paint'], 0, yy, 1.25, tint=w * k) for yy, k in ((-.5, 1), (-.1, .85), (.3, 1.1))]; [B(bx(4.4, .12, .38, .04), m['paint'], 0, yy, zz, rx=-.2, tint=w) for zz, yy in ((1.85, .66), (2.36, .78))]
    for q in (-1, 1): X_ = q * 1.85; B.tube([(X_, -.62, 0), (X_, -.48, .7), (X_, -.6, 1.15)], .10, m['iron'], 6, 4, IRON); B.tube([(X_, .75, 0), (X_, .5, .7), (X_, .6, 1.3), (X_, .8, 2.0), (X_, .95, 2.62)], .10, m['iron'], 6, 4, IRON); B.bar((X_, -.6, 1.13), (X_, .6, 1.13), .08, m['iron'], tint=IRON); B.tube([(X_, -.6, 1.2), (X_, -.72, 1.75), (X_, -.42, 1.95), (X_, .2, 1.88), (X_, .68, 1.84)], .08, m['iron'], 6, 4, IRON)
def poster(H, k, x, z, i, w=1.15, rot=0.0):
    """sheet of paper on the front of house k"""
    s = H['house'][k]['h']; p = s.out(x, -s.J[0] - .10, z); K = Kit('poster'); h = w * 1.4; A = at(K, T(*p, rz=(PI / 2 if s.side < 0 else -PI / 2)) @ T(ry=rot)); q = net(np.array([[(-w / 2 + w * u, -.02 - .05 * abs(2 * u - 1) ** 6 * abs(2 * v - 1) ** 6, -h / 2 + h * v) for v in np.linspace(0, 1, 9)] for u in np.linspace(0, 1, 9)]), [[((i + .01 + .98 * u) / 4, .01 + .98 * v) for v in np.linspace(0, 1, 9)] for u in np.linspace(0, 1, 9)]); A(S(q.V, q.N, q.U, q.F), H['m']['posters']); K.make()


# ---------------------------------------------------------------- behind the main street
def copy_house(H, k, x, y, rz, lit=1.0, z=None):
    """second use of the house mesh k somewhere else (costs almost no memory)"""
    e = H['house'][k]; z = min(gz(x + a, y + b) for a in (-6, 6) for b in (-6, 6)) - .1 if z is None else z; M = T(x, y, z, rz=rz) @ T(0, -e['D'] / 2, 0); o = put('nt_back', e['o'].data, None, M); g = put('nt_back_glass', e['glass'].data, None, M); g['lit'] = lit; H['back'].append(dict(o=o, glass=g, xy=(x, y), W=e['W'], rz=rz, lit=lit)); return o
def yards(H, spots):
    """low walls, sheds and paths between the rows"""
    m = H['m']; K = Kit('yards'); A = at(K); r = random.Random(8); st = L3('#7d796e')
    for x0, y0, x1, y1, h in spots:
        L = math.hypot(x1 - x0, y1 - y0); a = math.atan2(y1 - y0, x1 - x0); n = max(1, int(L / 5))
        for i in range(n): u = (i + .5) / n; x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u; z = gz(x, y); A(bx(round(L / n + .1, 1), .7, round(h + 1.2, 1), .06), m['ashlar'], x, y, z + h / 2 - .6, rz=a); A(bx(round(L / n + .1, 1), .95, .22, .05), m['stone'], x, y, z + h + .08, rz=a, tint=st * r.uniform(.8, 1.1))
    K.make()
def fir_mesh(m, seed):
    r = random.Random(seed); K = Kit(f'fir{seed}'); A = at(K); A(cyl(.35, .2, 3.0, 5), m['bark'], 0, 0, -1, tint=(.05, .04, .03)); n = 7
    for i in range(n):
        t = i / n; z = 1.2 + 11.0 * t; R = 3.4 * (1 - t) ** .85 + .35; p = 9; a = np.arange(2 * p) / (2 * p) * 2 * PI + r.uniform(0, 1); rr = np.where(np.arange(2 * p) % 2 == 0, R, R * .58) * np.array([r.uniform(.82, 1.12) for _ in range(2 * p)]); rim = np.stack([rr * np.cos(a), rr * np.sin(a), z - .35 * rr * .5 + 0 * a], 1); top = np.array([[r.uniform(-.1, .1), r.uniform(-.1, .1), z + 2.9 * (1 - t * .45)]]); V = np.concatenate([rim, top]); j = np.arange(2 * p); N = np.concatenate([np.stack([np.cos(a), np.sin(a), .55 + 0 * a], 1), [[0, 0, 1]]]); C = np.concatenate([np.tile((.030, .050, .038), (2 * p, 1)) * 1.5, [[.012, .022, .018]]]); K.raw(V.astype(np.float32), (N / np.linalg.norm(N, axis=1)[:, None]).astype(np.float32), V[:, :2].astype(np.float32), [np.stack([j, (j + 1) % (2 * p), np.full(2 * p, 2 * p)], 1)], m['fir'], C.astype(np.float32))
    return K.mesh()
def hills(H, n=430):
    m = H['m']; K = Kit('hills'); x = np.concatenate([np.linspace(-470, -60, 60), np.linspace(-50, 50, 21), np.linspace(60, 470, 60)]); y = np.concatenate([np.linspace(-260, 160, 84), np.linspace(168, 760, 80)]); X_, Y_ = np.meshgrid(x, y, indexing='ij'); Z = BT.ground(X_, Y_); far = np.clip((np.hypot(X_ * 1.0, Y_ - 60) - 300) / 260, 0, 1); Z = Z + far ** 1.5 * (62 + 34 * np.sin(X_ * .011 + 1) * np.cos(Y_ * .009) + 16 * np.sin(X_ * .031 + Y_ * .017)); Z = np.where(np.abs(X_) < 46, Z, Z); q = net(np.stack([X_, Y_, Z], -1), np.stack([X_, Y_], -1)); K.add(q, m['hills'], tint=(1, 1, 1)); H['hills'] = K.make(); H['farz'] = lambda a, b: gz(a, b) + max(0, min(1, (math.hypot(a, b - 60) - 300) / 260)) ** 1.5 * (62 + 34 * math.sin(a * .011 + 1) * math.cos(b * .009) + 16 * math.sin(a * .031 + b * .017))
    K = Kit('path'); P = [(3.5 * math.sin(q * .03), 131 + q) for q in range(0, 250, 5)]; K.add(_face(net(np.array([[(x_ + w, y_, gz(x_ + w, y_) + .10) for x_, y_ in P] for w in (4.5, 0, -4.5)]), np.array([[(w, y_) for x_, y_ in P] for w in (4.5, 0, -4.5)])), up=True), m['mortar'], tint=L3('#6b6353')); K.make()
    fm = [fir_mesh(m, q) for q in (1, 2, 3)]; r = random.Random(12); c = 0; F = H['firs'] = []; busy = [(b['xy'][0], b['xy'][1]) for b in H['back']]
    while len(F) < n and c < 9000:
        c += 1; x_, y_ = r.uniform(-330, 330), r.uniform(-120, 470); f = math.sin(x_ * .024 + 1.1) * math.cos(y_ * .021 + .3) + .5 * math.sin(x_ * .05 + y_ * .043)
        if abs(x_) < 62 and y_ < 165 or abs(x_ - 3.5 * math.sin((y_ - 131) * .03)) < 14 or f < .18 or any(math.hypot(x_ - a, y_ - b) < 15 for a, b in busy): continue
        F.append(put('nt_fir', fm[c % 3], None, T(x_, y_, H['farz'](x_, y_) - .4, rz=r.uniform(0, 6), s=r.uniform(.75, 1.7))))


def smoke(H, pts, n=7):
    """soft puffs that rise from chimneys and drift; NT.tick moves them"""
    m = H['m']; r = random.Random(5); H['smoke'] = []
    K = Kit('puff'); K.add(quad([(-1, 0, -1), (1, 0, -1), (1, 0, 1), (-1, 0, 1)], [(0, 0), (1, 0), (1, 1), (0, 1)], (0, -1, 0)), m['smoke'], tint=(1, 1, 1)); K.make  # (one mesh per strength so the tint can fade it)
    me = []
    for i in range(6): K = Kit(f'puff{i}'); K.add(quad([(-1, 0, -1), (1, 0, -1), (1, 0, 1), (-1, 0, 1)], [(0, 0), (1, 0), (1, 1), (0, 1)], (0, -1, 0)), m['smoke'], tint=(.62 * (1 - i / 6) ** 1.3,) * 3); me.append(K.mesh())
    for j, p in enumerate(pts):
        for i in range(n): o = put('nt_puff', me[0]); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; H['smoke'].append((o, p, i / n + r.uniform(-.03, .03), r.uniform(0, 6), j))
    H['puffme'] = me
