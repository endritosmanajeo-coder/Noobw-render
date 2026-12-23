# furry.py - real fur, 23 Dec 2026: ten thousands of single hairs that hang, sway and blow in the wind. On this machine 60,000 hairs cost about 1 to 2 s per picture.
#   import furry as FU
#   f = FU.Fur(mesh_object, 40000, .4, c1='#d3202c', c2='#f6ead2', tint=lambda p, n: ...)     # hairs grow out of any mesh; tint 0..1 mixes the two colours per hair
#   f.comb(T, wind=(0, -2, 0), sway=.1)                                                        # once per picture; wind and gravity in world directions
#   f.show(False)
# Also here: Cleaner = the giant who sweeps the cinema (striped like a popcorn bag), beard() = a real long beard for anybody.
import math
import numpy as np
import bpy
from mathutils import Vector, Matrix, Euler
import toon as TN
from toon import *
import face3d as F3
import townsfolk as TF
D = bpy.data
def fur_mat(name, c1, c2, rough=.5, sheen=.0):
    m = D.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'tint'; mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; nt.links.new(at.outputs['Fac'], mx.inputs['Factor']); mx.inputs[6].default_value = (*lin(c1), 1); mx.inputs[7].default_value = (*lin(c2), 1)
    a2 = nt.nodes.new('ShaderNodeAttribute'); a2.attribute_name = 'shade'; mu = nt.nodes.new('ShaderNodeMix'); mu.data_type = 'RGBA'; mu.blend_type = 'MULTIPLY'; mu.inputs['Factor'].default_value = 1.0; nt.links.new(mx.outputs[2], mu.inputs[6]); nt.links.new(a2.outputs['Fac'], mu.inputs[7]); nt.links.new(mu.outputs[2], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = .35; return m
class Fur:
    def __init__(s, o, n, L, c1='#d3202c', c2='#f6ead2', tint=None, keep=None, rad=.012, seg=5, seed=1, droop=.8, jit=.17, flat=0.0, m=None, name='fur', parent=None, sh=(.72, .36), aim=None):
        """o = object whose mesh carries the hair; keep(points, normals) -> 0..1 length per hair (0 = none)"""
        rng = np.random.default_rng(seed); dg = bpy.context.evaluated_depsgraph_get(); me = D.meshes.new_from_object(o.evaluated_get(dg)) if o.modifiers else o.data; me.calc_loop_triangles(); nt = len(me.loop_triangles); nv = len(me.vertices); co = np.empty(nv * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); vn = np.empty(nv * 3, np.float32); me.vertices.foreach_get('normal', vn); vn = vn.reshape(-1, 3); tr = np.empty(nt * 3, np.int32); me.loop_triangles.foreach_get('vertices', tr); tr = tr.reshape(-1, 3)
        A, B, C = co[tr[:, 0]], co[tr[:, 1]], co[tr[:, 2]]; ar = np.linalg.norm(np.cross(B - A, C - A), axis=1); k = rng.choice(nt, int(n * 1.0), p=ar / ar.sum()); r1, r2 = np.sqrt(rng.random(len(k))), rng.random(len(k)); w = np.stack([1 - r1, r1 * (1 - r2), r1 * r2], 1); P = (co[tr[k]] * w[:, :, None]).sum(1); N_ = (vn[tr[k]] * w[:, :, None]).sum(1); N_ /= np.linalg.norm(N_, axis=1)[:, None] + 1e-9
        ln = np.ones(len(P)) if keep is None else np.asarray(keep(P, N_), float); q = ln > .02; P, N_, ln = P[q], N_[q], ln[q]; n = len(P); s.n, s.seg = n, seg; s.P, s.N = P, N_; s.L = L * ln * (.72 + .56 * rng.random(n)); d = (N_ if aim is None else np.asarray(aim(P, N_), float)) + rng.normal(0, jit, (n, 3)); s.d = d / np.linalg.norm(d, axis=1)[:, None]; s.ph = rng.random(n) * 6.28; s.droop, s.flat, s.lift, s.long = droop, flat, .16, False; s.t = np.linspace(0, 1, seg)
        hc = D.hair_curves.new(name); hc.add_curves([seg] * n); t = s.t; hc.points.foreach_set('radius', np.tile((rad * (1 - .92 * t ** 1.7)), n).astype(np.float32)); ti = np.zeros(n) if tint is None else np.asarray(tint(P, N_), float); hc.attributes.new('tint', 'FLOAT', 'CURVE').data.foreach_set('value', ti.astype(np.float32)); hc.attributes.new('shade', 'FLOAT', 'CURVE').data.foreach_set('value', (sh[0] + sh[1] * rng.random(n)).astype(np.float32)); s.m = m or fur_mat(name, c1, c2); hc.materials.append(s.m)
        s.hc = hc; s.o = D.objects.new(name, hc); bpy.context.scene.collection.objects.link(s.o); s.o.parent = parent or o; s.base = o; s.last = None; s.comb(0.0)
    def show(s, on): s.o.hide_render = s.o.hide_viewport = not on
    def comb(s, T, wind=(0, 0, 0), sway=.06, grav=1.0, grow=1.0):
        """hang down in the world, whatever way the body is turned; wind pushes the tips"""
        key = (round(T * 24), tuple(round(float(x), 2) for x in wind), round(grow, 3), round(sway, 3))
        if key == s.last: return
        s.last = key; bpy.context.view_layer.update(); R = np.array(s.o.matrix_world.to_3x3().inverted()); sc = 1 / max(1e-6, np.linalg.norm(R, axis=0).mean()); g = R @ np.array([0, 0, -1.0]); g = g / (np.linalg.norm(g) + 1e-9); w = np.asarray(wind, float); wl = R @ w * sc; t = s.t[None, :, None]; a = np.sin(T * 2.6 + s.ph + s.P[:, 0] * .8)[:, None] * sway; b = np.cos(T * 2.1 + s.ph * 1.3)[:, None] * sway; dd = s.d + np.stack([a[:, 0], b[:, 0], 0 * a[:, 0]], 1)
        wn = np.linalg.norm(w); fl = 1 + .35 * np.sin(T * 17 + s.ph)[:, None] if wn > .05 else 1.0; bend = g * s.droop * grav + wl * fl; V = dd[:, None] * t + bend[:, None] * t ** 2 if np.ndim(bend) == 2 else dd[:, None] * t + bend[None, None] * t ** 2
        ln = np.linalg.norm(np.diff(V, axis=1), axis=2).sum(1); V *= (1 / np.maximum(ln, .4))[:, None, None]; dn = np.einsum('nsk,nk->ns', V, s.N); V += s.N[:, None] * np.maximum(0, s.lift * s.t[None] ** .7 - dn)[:, :, None]; # a hair may lie down on the skin, it never grows into it
        X = s.P[:, None] + V * (s.L * grow)[:, None, None]; s.hc.points.foreach_set('position', X.astype(np.float32).ravel()); s.hc.update_tag()
        try: s.hc.points[0].position = s.hc.points[0].position                                # tells Blender that the hairs moved
        except Exception: pass
def _loft(name, secs, m, parent, n=56):
    """round body from rows (z, half width, half depth, y)"""
    secs = sorted(secs); a = np.linspace(0, 2 * math.pi, n, endpoint=False); V = [(rx * math.cos(q), y + ry * math.sin(q), z) for z, rx, ry, y in secs for q in a]; k = len(secs); F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(k - 1) for j in range(n)] + [tuple(range(n))[::-1], tuple(range((k - 1) * n, k * n))]; me = D.meshes.new(name); me.from_pydata(V, [], F); me.polygons.foreach_set('use_smooth', [True] * len(F)); me.materials.append(m); me.validate(); me.update(); return obj(name, me, parent=parent)
def _ell(name, rx, ry, rz, m, parent, loc=(0, 0, 0), rot=(0, 0, 0), n=26):
    """an ellipsoid whose mesh has its real size (hair on a stretched object would be stretched too)"""
    me = sphere_mesh(1, n).copy(); k = len(me.vertices); co = np.empty(k * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3) * np.float32([rx, ry, rz]); me.vertices.foreach_set('co', co.ravel()); me.update(); return obj(name, me, loc, rot, parent, m)
WOOL = ('#fbf9f3', '#e4e0d6')
def _rnd(seed): return lambda P, N: np.random.default_rng(seed).random(len(P))
def beard(parent, loc, w, L, n=2600, col=WOOL, seed=5, depth=.16, rad=.016, m=None):
    """a real beard for any monster: hairs on a small egg under the mouth, they hang straight down and move"""
    e = empty('beard', loc, parent); s_ = _ell('beardskin', w, depth, w * .42, mat('#e9e6dd', .9), e); bpy.context.view_layer.update(); mid = lambda P: 1 - .5 * np.abs(P[:, 0] / w) ** 1.6
    f = Fur(s_, n, L, col[0], col[1], tint=_rnd(seed), keep=lambda P, N: (N[:, 2] < .55) * (N[:, 1] < .45) * mid(P), rad=rad, seg=7, seed=seed, droop=3.2, jit=.22, m=m, name='beardhair', sh=(.90, .14)); f.lift = -9.0; return Hairs([f], [s_], e)
class Hairs:
    """a few pieces of hair that belong together and can grow"""
    def __init__(s, furs, skins, e): s.f, s.k, s.e = furs, skins, e; s.on = True
    def set(s, T, grow=1.0, wind=(0, 0, 0), sway=.05):
        on = grow > .02
        for o in [q.o for q in s.f] + s.k: o.hide_render = not on
        if on: [q.comb(T, wind, sway, grow=(.25 + .75 * grow) if q.long else min(1, .5 + grow)) for q in s.f]
def old_man(kid, L=1.9, n=5200):
    """white beard round the mouth, moustache and bushy brows for a toon.Kid with a round head"""
    N, r = kid.neck, .628; na, nz = 41, 9; A = np.linspace(-1.22, 1.22, na); V = []
    for a in A: q = min(1, abs(a) / 1.22); top = .125 + .50 * max(0, (q - .32) / .68) ** 1.25; V += [(r * math.sin(a), -r * math.cos(a), z) for z in np.linspace(.03, top, nz)]
    F_ = [(i * nz + j, (i + 1) * nz + j, (i + 1) * nz + j + 1, i * nz + j + 1) for i in range(na - 1) for j in range(nz - 1)]; me = D.meshes.new('jawskin'); me.from_pydata(V, [], F_); me.update(); wm = mat('#ece8de', .9); me.materials.append(wm); sk = obj('jawskin', me, parent=N); bpy.context.view_layer.update(); m = fur_mat('oldhair', *WOOL, rough=.6)
    ang = lambda P: np.abs(np.arctan2(P[:, 0], -P[:, 1])); f1 = Fur(sk, n, L, tint=_rnd(3), keep=lambda P, N_: .16 + .84 * np.clip(1 - ang(P) / 1.0, 0, 1) ** 1.1, rad=.017, seg=7, seed=3, droop=2.6, jit=.20, m=m, name='oldbeard', sh=(.90, .14)); f1.lift = -9.0; f1.long = True; fs, ks = [f1], [sk]
    for sx in (-1, 1):
        a = sx * .20; k = _ell('mus', .15, .05, .055, wm, N, (.655 * math.sin(a), -.655 * math.cos(a), .492), (0, 0, a)); bpy.context.view_layer.update(); f = Fur(k, 620, .40, tint=_rnd(8 + sx), rad=.015, seg=6, seed=9 + sx, droop=.55, jit=.12, m=m, name='oldmus', sh=(.92, .12), aim=lambda P, N_, sx=sx: N_ * .22 + np.array([sx * 1.0, -.10, -.10])); f.lift = -9; fs.append(f); ks.append(k)
        a = sx * .29; k = _ell('obr', .16, .045, .045, wm, N, (.655 * math.sin(a), -.655 * math.cos(a), .975), (0, sx * .16, a)); bpy.context.view_layer.update(); f = Fur(k, 420, .26, tint=_rnd(18 + sx), rad=.014, seg=5, seed=19 + sx, droop=.35, jit=.25, m=m, name='obrow', sh=(.92, .12), aim=lambda P, N_, sx=sx: N_ * .5 + np.array([sx * .7, -.35, .25])); f.lift = -9; fs.append(f); ks.append(k)
    h = Hairs(fs, ks, N); h.set(0, 0); return h
class Cleaner:
    """the giant who sweeps the cinema: striped fur like a popcorn bag, tired yellow eyes, a cap, a bow tie, a broom"""
    B0 = dict(x=0.0, y=0.0, z=0.0, ry=0.0, lean=0.0, side=0.0, sq=0.0, lid=.45, low=.12, gx=0.0, gy=0.0, pu=1.0, brow=0.0, bt=0.0, o=0.0, aL=.25, aR=.25, sL=.25, sR=.25, eL=.5, eR=.5, cap=0.0)
    def __init__(s, scale=1.0, n=52000):
        s.s = scale; s.root = empty('cl_root', (0, -900, 0)); s.body = empty('cl_body', (0, 0, 0), s.root); sk = mat('#7c1a22', .75); dk = mat('#16080b', .7); nv = mat('#22305e', .55); gold = mat('#e9b23a', .3, .6, 0, .7); s.sk = sk; th = mat('#fff6df', .35, .4)
        secs = [(.02, .9, .8, 0), (.12, 1.7, 1.45, 0), (.7, 2.35, 2.0, 0), (1.7, 2.62, 2.2, 0), (2.9, 2.55, 2.12, 0), (4.0, 2.32, 1.92, 0), (5.0, 2.05, 1.72, 0), (5.8, 1.72, 1.46, 0), (6.4, 1.25, 1.08, 0), (6.75, .75, .66, 0), (6.9, .25, .22, 0)]; s.tor = _loft('cl_torso', secs, sk, s.body); s.ryz = lambda z: float(np.interp(z, [q[0] for q in secs], [q[2] for q in secs]))
        bpy.context.view_layer.update(); st = lambda P, N: (np.floor((np.arctan2(P[:, 0], -P[:, 1]) / (2 * math.pi) + .5) * 18 + .5) % 2)
        def keep(P, N):                                                    # no hair where the eyes and the mouth are
            f = P[:, 1] < 0; e = np.minimum(np.hypot((P[:, 0] - .74) / .70, (P[:, 2] - 5.25) / .72), np.hypot((P[:, 0] + .74) / .70, (P[:, 2] - 5.25) / .72)); m_ = np.hypot(P[:, 0] / 1.50, (P[:, 2] - 3.92) / .60); k = np.ones(len(P)); k[f & (e < 1)] = 0; k[f & (m_ < 1)] = 0; k[f & (m_ >= 1) & (m_ < 1.35)] *= .45; k[f & (e >= 1) & (e < 1.25)] *= .5; return k * np.clip(P[:, 2] / .5, .3, 1)
        s.fm = fur_mat('cl_fur', '#c9202b', '#f7ecd6'); s.fur = [Fur(s.tor, n, .50, tint=st, keep=keep, rad=.021, seed=2, droop=.95, m=s.fm, name='cl_hair')]
        s.eye = []
        for sx in (-1, 1):
            y = -s.ryz(5.25) * .86; e = empty('cl_eye', (sx * .74, y, 5.25), s.body); e.rotation_euler = (0, 0, sx * .22); b = obj('cl_ball', sphere_mesh(.62, 40).copy(), (0, 0, 0), (0, 0, 0), e, F3._pbr('cl_white', '#fff2c4', .25, .6, .30)); add_ink(b, .03); p = empty('cl_pp', (0, 0, 0), e); obj('cl_pupil', sphere_mesh(1, 28).copy(), (0, -.585, 0), (0, 0, 0), p, F3._pbr('cl_black', '#120a08', .2, .8), scale=(.24, .06, .27)); obj('cl_glint', sphere_mesh(1, 14).copy(), (-.07, -.645, .10), (0, 0, 0), p, F3._pbr('cl_shine', '#ffffff', .4, 0, 2.5), scale=(.07, .02, .08))
            sh = _loft('cl_lid', [(-.02, .69, .69, 0), (.10, .682, .682, 0), (.30, .62, .62, 0), (.48, .495, .495, 0), (.62, .30, .30, 0), (.69, .06, .06, 0)], sk, e, 32); add_ink(sh, .022); lo = _loft('cl_lid2', [(-.69, .06, .06, 0), (-.62, .30, .30, 0), (-.48, .495, .495, 0), (-.30, .62, .62, 0), (-.10, .682, .682, 0), (.02, .69, .69, 0)], sk, e, 32)
            br = _ell('cl_brow', .62, .22, .15, sk, e, (0, -.40, .98)); bpy.context.view_layer.update(); bf = Fur(br, 1500, .40, tint=lambda P, N: np.ones(len(P)), rad=.024, seed=7 + sx, droop=.5, jit=.35, m=s.fm, name='cl_browhair', sh=(.92, .14)); s.fur.append(bf); s.eye.append((e, p, sh, lo, br, sx))
        y = -s.ryz(3.95); s.mouth = empty('cl_mouth', (0, y + .28, 3.95), s.body); s.cav = obj('cl_cav', sphere_mesh(1, 36).copy(), (0, 0, 0), (0, 0, 0), s.mouth, dk, scale=(1.42, .46, .22)); add_ink(s.cav, .02); s.up = empty('cl_up', (0, 0, 0), s.mouth); s.dn = empty('cl_dn', (0, 0, 0), s.mouth); W_ = (.30, .34, .40, .40, .34, .30); x = -sum(W_) / 2 - .10
        for i, w in enumerate(W_): xx = x + w / 2; x += w + .04; h = (.30, .42, .36, .44, .38, .28)[i]; t_ = rbox(f'cl_tu{i}', w / 2, .10, -h, .06, .07, th, s.up, loc=(xx, -.40 + .30 * (xx / 1.3) ** 2, .10), rot=(0, 0, -xx * .28), e=5, ink=.016)
        x = -.92
        for i in range(5): w = .34; xx = x + w / 2; x += w + .035; t_ = rbox(f'cl_td{i}', w / 2, .10, -.06, (.26, .34, .28, .36, .24)[i], .07, th, s.dn, loc=(xx, -.28 + .30 * (xx / 1.3) ** 2, -.12), rot=(0, 0, -xx * .28), e=5, ink=.016)
        s.nose = obj('cl_nose', sphere_mesh(1, 28).copy(), (0, -s.ryz(4.66) - .16, 4.66), (0, 0, 0), s.body, F3._pbr('cl_nose', '#8c2430', .35, .3), scale=(.40, .36, .32)); add_ink(s.nose, .03)
        # cap and bow tie
        s.cap = empty('cl_cap', (0, -.05, 6.72), s.body); c_ = _loft('cl_capb', [(0, 1.02, .98, 0), (.02, 1.08, 1.04, 0), (.62, 1.16, 1.12, 0), (.70, 1.10, 1.06, 0), (.72, .2, .2, 0)], nv, s.cap, 40); add_ink(c_, .03); g_ = _loft('cl_capg', [(.10, 1.10, 1.06, 0), (.12, 1.14, 1.10, 0), (.27, 1.16, 1.12, 0), (.29, 1.11, 1.07, 0)], gold, s.cap, 40); obj('cl_capk', sphere_mesh(.15, 18).copy(), (0, 0, .74), (0, 0, 0), s.cap, gold); obj('cl_badge', cyl_mesh(.24, .06, 30, .02).copy(), (0, -1.15, .42), (math.pi / 2, 0, 0), s.cap, gold)
        s.bow = empty('cl_bow', (0, -s.ryz(3.0) - .22, 3.02), s.body)
        for sx in (-1, 1): b_ = obj('cl_bowl', sphere_mesh(1, 24).copy(), (sx * .46, 0, 0), (0, sx * .25, 0), s.bow, nv, scale=(.46, .17, .30)); add_ink(b_, .022)
        b_ = obj('cl_bowk', sphere_mesh(1, 20).copy(), (0, -.08, 0), (0, 0, 0), s.bow, nv, scale=(.17, .16, .19)); add_ink(b_, .022)
        # arms: two hairy pieces and a mitten with three fingers
        s.arm = {}
        for sd, sx in (('L', -1), ('R', 1)):
            sh = empty('cl_sh' + sd, (sx * 2.02, -.15, 4.15), s.body); u = _loft('cl_ua' + sd, [(.35, .28, .28, 0), (.15, .60, .58, 0), (-.5, .68, .66, 0), (-1.3, .62, .60, 0), (-1.85, .50, .50, 0), (-2.0, .2, .2, 0)], sk, sh, 28); el = empty('cl_el' + sd, (0, 0, -1.75), sh); f_ = _loft('cl_fa' + sd, [(.25, .25, .25, 0), (.10, .52, .50, 0), (-.6, .64, .62, 0), (-1.4, .70, .68, 0), (-1.75, .55, .52, 0), (-1.85, .2, .2, 0)], sk, el, 28); ha = empty('cl_ha' + sd, (0, 0, -1.75), el)
            for i in range(3): o_ = obj('cl_fi', sphere_mesh(1, 20).copy(), ((i - 1) * .34, -.10, -.42), (0, (i - 1) * -.22, 0), ha, sk, scale=(.185, .20, .42)); add_ink(o_, .024)
            o_ = obj('cl_fi', sphere_mesh(1, 20).copy(), (-sx * .52, -.22, -.12), (0, -sx * .9, 0), ha, sk, scale=(.17, .18, .34)); add_ink(o_, .024); bpy.context.view_layer.update(); st2 = lambda P, N: np.floor((P[:, 2] + 4) * 1.7) % 2; s.fur += [Fur(u, int(n * .16), .46, tint=st2, rad=.021, seed=20 + sx, droop=.9, m=s.fm, name='cl_uh' + sd), Fur(f_, int(n * .16), .46, tint=st2, rad=.021, seed=30 + sx, droop=.9, m=s.fm, name='cl_fh' + sd)]; s.arm[sd] = (sh, el, ha, sx)
        for sx in (-1, 1): f_ = obj('cl_foot', sphere_mesh(1, 28).copy(), (sx * 1.15, -1.55, .42), (0, 0, sx * .18), s.root, sk, scale=(.82, 1.25, .46)); add_ink(f_, .03); [add_ink(obj('cl_toe', sphere_mesh(1, 16).copy(), (sx * 1.15 + (i - 1) * .48 + sx * .18, -2.62 + abs(i - 1) * .12, .34), (0, 0, 0), s.root, sk, scale=(.25, .28, .28)), .022) for i in range(3)]
        s.all = [s.root] + list(s.root.children_recursive); s.v = None
    def show(s, on):
        for o in s.root.children_recursive: o.hide_render = not on
    def pose(s, v, T=0.0, wind=(0, 0, 0)):
        g = lambda k: v.get(k, s.B0[k]); s.root.location = (g('x'), g('y'), g('z')); s.root.rotation_euler = (0, 0, g('ry')); q = g('sq'); s.root.scale = (s.s * (1 + .4 * q), s.s * (1 + .4 * q), s.s * (1 - q)); br = .012 * math.sin(T * 1.9); s.body.scale = (1 + br, 1 + br, 1 + .5 * br); s.body.rotation_euler = (g('lean'), g('side'), 0)
        for e, p, up, lo, bw, sx in s.eye: p.rotation_euler = (g('gy') * .5, 0, g('gx') * .55 - sx * .20); p.scale = (g('pu'), 1, g('pu')); up.rotation_euler = (lerp(-1.15, .28, clamp(g('lid'))), 0, 0); lo.rotation_euler = (lerp(1.05, -.25, clamp(g('low'))), 0, 0); bw.location.z = .98 + .22 * g('brow') - .30 * clamp(g('lid') - .3); bw.rotation_euler = (0, sx * (.35 * g('bt')), 0)
        o = max(0.0, g('o')); s.cav.scale = (1.42 - .10 * o, .46, .20 + .62 * o); s.cav.location = (0, 0, -.55 * o); s.dn.location = (0, 0, -1.12 * o)
        for sd, (sh, el, ha, sx) in s.arm.items(): sh.rotation_euler = (-g('a' + sd), sx * -g('s' + sd), 0); el.rotation_euler = (-g('e' + sd), 0, 0)
        s.cap.rotation_euler = (.04 * math.sin(T * 2.2), g('cap') + .03 * math.sin(T * 1.7), 0); s.v = v; [f.comb(T, wind, .05) for f in s.fur]
    def park(s): s.root.location = (0, -900, 0)
