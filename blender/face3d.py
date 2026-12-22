# face3d.py - Noob W 3.0 faces (23 Dec 2026): real shiny eyeballs, eyelids with thickness, solid brows, and a mouth that is a real hole with teeth and a tongue inside.
#   import face3d as F3
#   F3.upgrade(kid)              # any toon.Kid. Same numbers as before (w es pu gx gy lu ll lt by bt bc o mw mc te ro ...), so every old scene works without a change
# The drawn face keeps what is really drawn: blush, night cream, stubble, tears, sweat, squeezed eyes, closed-eye lines, the ink line round the mouth.
import math
import numpy as np, cairocffi as cairo
import bpy
import toon as TN
from toon import *
D = bpy.data
KX, KZ, KA = 1.17 * 1.7 / 512 * .62, 1.17 * 1.05 / 512, 1.17 * 1.7 / 512              # one drawn point (512 grid) in metres across, metres up, and in radians round the head
def _pbr(name, col, rough, coat=0.0, emit=0.0, spec=.5):
    m = D.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*lin(col), 1); b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = spec
    if coat and 'Coat Weight' in b.inputs: b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .04
    if emit: b.inputs['Emission Color'].default_value = (*lin(col), 1); b.inputs['Emission Strength'].default_value = emit
    return m
_G = {}
def _mats():
    if not _G: _G.update(white=_pbr('f3_white', '#fbfaf5', .28, .55), black=_pbr('f3_black', '#0d0a0c', .22, .8), shine=_pbr('f3_shine', '#ffffff', .4, 0, 2.2), teeth=_pbr('f3_teeth', '#fffdf6', .30, .4, .62), tongue=_pbr('f3_tongue', '#e8626e', .34, .35, .16), throat=_pbr('f3_throat', '#4d0b16', .55, 0, .10))
    return _G
class Patch:
    """a grid of points whose places are given anew for every picture"""
    def __init__(s, name, nu, nv, m, parent, wrap=False, ink=0.0):
        s.nu, s.nv = nu, nv; F = [(i * nv + j, i * nv + j + 1, ((i + 1) % nu) * nv + j + 1, ((i + 1) % nu) * nv + j) for i in range(nu if wrap else nu - 1) for j in range(nv - 1)]
        me = D.meshes.new(name); me.from_pydata([(i * .001, j * .001, 0) for i in range(nu) for j in range(nv)], [], F); me.polygons.foreach_set('use_smooth', [True] * len(F)); me.materials.append(m); s.o = D.objects.new(name, me); bpy.context.scene.collection.objects.link(s.o); s.o.parent = parent; s.on = True
        if ink: add_ink(s.o, ink)
    def show(s, on):
        if on != s.on: s.o.hide_render = s.o.hide_viewport = not on; s.on = on
    def set(s, P): s.o.data.vertices.foreach_set('co', np.asarray(P, np.float32).reshape(-1)); s.o.data.update(); s.show(True)
def _ring(P, r, n=8, flat=1.0, taper=None):
    """points of a tube round a path P (k,3)"""
    P = np.asarray(P, float); T_ = np.gradient(P, axis=0); T_ /= np.linalg.norm(T_, axis=1)[:, None] + 1e-9; up = np.array([0, -1., 0]); A = np.cross(T_, up); A /= np.linalg.norm(A, axis=1)[:, None] + 1e-9; B = np.cross(A, T_); a = np.linspace(0, 2 * math.pi, n); r = np.asarray(r if taper is None else r * np.asarray(taper), float) * np.ones(len(P))
    return P[:, None] + (A[:, None] * np.cos(a)[None, :, None] + B[:, None] * np.sin(a)[None, :, None] * flat) * r[:, None, None]
class Eye:
    def __init__(s, kid, sd):
        g = _mats(); s.sd = sd; s.a = (182 if sd < 0 else 330) - 256; s.ang = s.a * KA; z = .62 + ((1 - (268 - 46 * 1.17) / 512) - .53) * 1.05; s.z = z
        s.e = empty(f'{kid.name}_eye{sd}', (.60 * math.sin(s.ang), -.60 * math.cos(s.ang), z), kid.neck); s.e.rotation_euler = (0, 0, s.ang); n = f'{kid.name}_f3'
        th = np.linspace(0, math.pi, 17); ph = np.linspace(0, 2 * math.pi, 32, endpoint=False); s.U = np.stack([np.sin(th)[None] * np.cos(ph)[:, None], np.sin(th)[None] * np.sin(ph)[:, None], np.cos(th)[None] * np.ones((32, 1))], -1)
        s.ball = Patch(n + 'white', 32, 17, g['white'], s.e, True, .013); s.dot = Patch(n + 'dot', 32, 17, g['black'], s.e, True); s.pup = Patch(n + 'pupil', 32, 6, g['black'], s.e, True); s.h1 = Patch(n + 'shine1', 20, 4, g['shine'], s.e, True); s.h2 = Patch(n + 'shine2', 16, 3, g['shine'], s.e, True)
        s.lid = Patch(n + 'lid', 21, 9, kid.f3_skin, s.e); s.rim = Patch(n + 'lidrim', 21, 7, g['black'], s.e); s.lid2 = Patch(n + 'lid2', 21, 7, kid.f3_skin, s.e); s.rim2 = Patch(n + 'lidrim2', 21, 7, g['black'], s.e); s.parts = (s.ball, s.dot, s.pup, s.h1, s.h2, s.lid, s.rim, s.lid2, s.rim2)
        s.lash = [Patch(n + f'lash{i}', 6, 6, g['black'], s.e) for i in range(3)] if kid.fc.lashes else []; ph2 = np.linspace(0, 2 * math.pi, 32, endpoint=False); s.dk = lambda nu, nv: (np.linspace(0, 1, nv)[None] * np.cos(np.linspace(0, 2 * math.pi, nu, endpoint=False))[:, None], np.linspace(0, 1, nv)[None] * np.sin(np.linspace(0, 2 * math.pi, nu, endpoint=False))[:, None])
    def off(s): [q.show(False) for q in (*s.parts, *s.lash)]
    def cap(s, patch, x, z, rx, rz, lift):
        X, Z = s.dk(patch.nu, patch.nv); X = x + X * rx; Z = z + Z * rz; q = np.clip(1 - (X / s.A) ** 2 - (Z / s.C) ** 2, 0, 1); patch.set(np.stack([X, -s.B * np.sqrt(q) - lift, Z], -1))
    def draw(s, p):
        w, es = max(0.0, min(1.25, p['w'])), p['es']; lu = clamp(p['lu']); ll = max(0.0, min(.8, p['ll'])); s.B = 0
        if p['sz'] > .5 or lu > .93: s.off(); return
        rx, ry = lerp(23, 62, w) * es, lerp(35, 70, w) * es; k1 = min(1, w); prx, pry = lerp(23, 15, k1) * es * p['pu'], lerp(35, 17, k1) * es * p['pu']; slope = p['lt'] * s.sd * .55; ytop = -ry - 8 + (2 * ry + 12) * lu; ybot = ry + 8 - (2 * ry + 12) * ll
        if w < .12:                                                        # calm: two shiny black buttons
            s.A, s.B, s.C = rx * KX, .050, ry * KZ; ox, oz = p['gx'] * 13 * KX, -p['gy'] * 10 * KZ; o = np.array([ox, 0, oz]); s.dot.set(s.U * [s.A, s.B, s.C] + o); s.ball.show(False); s.pup.show(False); px, pz = 0.0, 0.0
        else:
            pp = max(0.0, p['pp']); s.A, s.B, s.C = rx * KX * (1 + .16 * pp), (.045 + .062 * min(1.2, w) * (.6 + .4 * es)) * (1 + 2.6 * pp), ry * KZ * (1 + .16 * pp); o = np.zeros(3); s.ball.set(s.U * [s.A, s.B, s.C]); s.dot.show(False); lim = max(0, rx - prx - 4) * KX; px, pz = max(-lim, min(lim, p['gx'] * max(0, rx - prx - 9) * KX - math.tan(s.ang) * s.B / (1 + 2.6 * pp) * (1.15 - .45 * min(1, pp)))), -p['gy'] * max(0, ry - pry - 9) * KZ; s.cap(s.pup, px, pz, prx * KX, pry * KZ, .0045)
        hr = max(3.0, prx * .30); s.cap(s.h1, px - prx * .30 * KX, pz + pry * .42 * KZ, hr * KX, hr * 1.15 * KZ, .0085); s.cap(s.h2, px + prx * .32 * KX, pz - pry * .38 * KZ, hr * .5 * KX, hr * .5 * KZ, .0085)
        if o.any(): [setattr(q.o, 'location', tuple(o)) for q in (s.h1, s.h2)]
        else: [setattr(q.o, 'location', (0, 0, 0)) for q in (s.h1, s.h2)]
        A, B, C = s.A * 1.06 + .006, s.B * 1.10 + .012, s.C * 1.06 + .006; x = np.linspace(-.995, .995, 21) * A; zm = C * np.sqrt(np.maximum(0, 1 - (x / A) ** 2)); f = lambda X, Z: -B * np.sqrt(np.clip(1 - (X / A) ** 2 - (Z / C) ** 2, 0, 1))
        def lid(pt, rm, z0, up, thick):
            zc = np.clip(z0, -zm, zm); v = np.linspace(0, 1, pt.nv)[None]; Z = zc[:, None] * (1 - v) + (zm if up else -zm)[:, None] * v; X = np.repeat(x[:, None], pt.nv, 1); pt.set(np.stack([X, f(X, Z), Z], -1)[:, ::(-1 if up else 1)]); ok = np.where(np.abs(z0) < zm * .97)[0]
            if len(ok) < 3: rm.show(False); return
            xx = np.linspace(x[ok[0]], x[ok[-1]], 21); zz = np.interp(xx, x, z0); rm.set(_ring(np.stack([xx, f(xx, zz) - .001, zz], -1), thick, 7, 1.0, np.interp(np.linspace(-1, 1, 21), (-1, -.75, .75, 1), (.25, 1, 1, .25))))
        if lu > .03: lid(s.lid, s.rim, -ytop * KZ + slope * x, True, .0125)
        else: s.lid.show(False); s.rim.show(False)
        if ll > .03: lid(s.lid2, s.rim2, -ybot * KZ + .10 * (x / A) ** 2 * C, False, .0075)
        else: s.lid2.show(False); s.rim2.show(False)
        for i, q in enumerate(s.lash):                                     # curled lashes, they leave the eye on the outside and bend towards us
            a = -.75 - .42 * i; c_, s_ = math.cos(a), -math.sin(a); t = np.linspace(0, 1, 6); R = 1.0 + .30 * t; q.set(_ring(np.stack([s.sd * s.A * c_ * R + s.sd * .012 * t, -.030 - .055 * t, s.C * s_ * (R - .05 + .10 * t)], -1), .0095, 6, 1.0, 1 - .75 * t ** 1.5))
    def front(s, X, Z):
        """how far the eyeball sticks out at a place (0 outside of it)"""
        if not s.B: return 0 * X
        return s.B * np.sqrt(np.clip(1 - (X / (s.A * 1.06 + .006)) ** 2 - (Z / (s.C * 1.06 + .006)) ** 2, 0, 1))
TN.Face.D0.setdefault('pp', 0.0); TN.FACE_K.add('pp')
class Face3D(TN.Face):
    def __init__(s, kid):
        f = kid.fc; s.k = kid; s.t = f.t; [setattr(s, q, getattr(f, q)) for q in ('skin', 'brow', 'lashes', 'mask', 'stubble', 'lip', 'grow', 'mdy', 'old')]; s.last = None; g = _mats(); kid.fc = s; N = kid.neck; n = kid.name + '_f3'
        kid.f3_skin = _pbr(n + '_lid', s.skin, .46, .12, 0, .35); s.eyes = [Eye(kid, -1), Eye(kid, 1)]; bm = _pbr(n + '_brow', s.brow, .6, 0, 0, .3); s.br = [Patch(n + f'brow{i}', 13, 9, bm, N) for i in (0, 1)]
        s.bowl = Patch(n + 'throat', 40, 9, g['throat'], N, True); s.tee = Patch(n + 'teeth', 15, 9, g['teeth'], N); s.ton = Patch(n + 'tongue', 28, 13, g['tongue'], N, True); s.hole_on = None; s._hole(kid.c.hmat)
    def _hole(s, m):
        nt = m.node_tree; Nn = nt.nodes; L = nt.links.new; out = Nn['Material Output'].inputs['Surface']; src = out.links[0].from_socket; tx = next(q for q in Nn if q.type == 'TEX_IMAGE'); uv = tx.inputs['Vector'].links[0].from_socket
        s.ht = Nn.new('ShaderNodeTexImage'); s.ht.extension = 'CLIP'; L(uv, s.ht.inputs['Vector']); tr = Nn.new('ShaderNodeBsdfTransparent'); mx = Nn.new('ShaderNodeMixShader'); L(s.ht.outputs['Color'], mx.inputs[0]); L(src, mx.inputs[1]); L(tr.outputs[0], mx.inputs[2]); L(mx.outputs[0], out); s.none = D.images.new('f3_nohole', 4, 4); s.none.colorspace_settings.name = 'Non-Color'; s.none.pixels.foreach_set(np.tile(np.float32([0, 0, 0, 1]), 16)); s.none.update(); s.ht.image = s.none; s.hold = []
    def _head(s, x, y, r):
        """drawn point (512 grid, before the 1.17) + distance from the middle of the head -> place on the head"""
        a = (np.asarray(x, float) - 256) * KA; z = .62 + ((1 - (268 + (np.asarray(y, float) - 268) * 1.17) / 512) - .53) * 1.05; z = np.clip(z, .045, 1.195); b = np.clip(np.abs(z - .62) - .38, 0, .22); r = r - .62 + .40 + np.sqrt(np.maximum(0, .22 ** 2 - b * b)); return np.stack([r * np.sin(a), -r * np.cos(a), z], -1)
    def draw(s, v, T=0.0):
        p = dict(s.D0); p.update({k: float(x) for k, x in v.items() if k in p}); key = tuple(round(x, 3) for x in p.values()) + (s.mdy,) + ((round(T * 24),) if p['tear'] + p['sweat'] + p['wv'] > .02 else ())
        if key == s.last: return
        s.last = key; o = max(0.0, p['o']); [e.draw(p) for e in s.eyes]; s._flat(p, T); w, es = max(0.0, min(1.25, p['w'])), p['es']
        for i, (sd, cx) in enumerate(((-1, 180), (1, 332))):               # brows: solid, bendy, they slide over the eyeball
            y = 222 - lerp(62, 98, w) * (.55 + .45 * es) - 16 * p['by']; dy = -30 * p['bt'] * sd; hw = 40 + 8 * w; t = np.linspace(0, 1, 13); b = lambda a0, a1, a2, a3: a0 * (1 - t) ** 3 + 3 * a1 * t * (1 - t) ** 2 + 3 * a2 * t * t * (1 - t) + a3 * t ** 3
            X = b(cx - hw, cx - hw * .4, cx + hw * .4, cx + hw); Y = b(y + dy, y + dy * .4 - 34 * p['bc'], y - dy * .4 - 34 * p['bc'], y - dy); P = s._head(X, Y, .642); e = s.eyes[i]; ex = (X - 256) * KX - e.a * KX; out = e.front(ex, P[:, 2] - e.z); nrm = np.stack([np.sin((X - 256) * KA), -np.cos((X - 256) * KA), 0 * X], -1); s.br[i].set(_ring(P + nrm * np.maximum(0, out - .018)[:, None], .0235, 9, .85, np.interp(t, (0, .12, .5, .88, 1), (.45, .9, 1.08, .9, .45))))
        if o < .06:
            [q.show(False) for q in (s.bowl, s.tee, s.ton)]
            if s.hole_on: s.ht.image = s.none; s.hole_on = False
            return
        x0, W, yc, H, up, dn, C_ = s.shape(p); c0 = C_.mean(0); Q = c0 + (C_ - c0) * 1.08; d = C_ - c0; Q += d / (np.linalg.norm(d, axis=1)[:, None] + 1e-6) * 7; rows = []
        for j in range(9): u = j / 8 * math.pi / 2; k = max(0.0, math.cos(u)) ** .55 if j < 8 else 0.0; pt = c0 + (Q - c0) * k; rows.append(s._head(pt[:, 0], pt[:, 1], .600 - .34 * math.sin(u)))
        s.bowl.set(np.stack(rows, 1))
        if p['te'] > .05 and o > .15:                                      # upper teeth: one rounded bar that follows the round of the head, a little behind the lip
            yb = yc + H * .17 * p['te'] + 9; yt = yc - H * .55; t = np.linspace(-1, 1, 15); X = x0 + t * W * .93; q = np.linspace(0, 2 * math.pi, 9); cy_, cz_ = (yt + yb) / 2, (yb - yt) / 2; se = lambda a: np.sign(a) * np.abs(a) ** .35; ed = np.clip((1 - np.abs(t)) / .10, 0, 1) ** .5; s.tee.set(np.stack([s._head(X, cy_ + cz_ * (.75 + .25 * ed) * se(math.sin(a)), .545 + .040 * se(math.cos(a)) * (.5 + .5 * ed)) for a in q], 1))
        else: s.tee.show(False)
        th = np.linspace(0, math.pi, 13); ph = np.linspace(0, 2 * math.pi, 28, endpoint=False); bot = float(C_[:, 1].max()); X = x0 + W * .66 * np.sin(th)[None] * np.cos(ph)[:, None]; hh = H * .21 + 3; Y = bot - hh * .55 - hh * np.cos(th)[None] * np.ones((28, 1)) - H * .05 * (1 - (np.cos(ph)[:, None] * np.sin(th)[None]) ** 2); R = .455 + .115 * np.sin(th)[None] * np.sin(ph)[:, None]; s.ton.set(s._head(X, Y, R))
        S = cairo.ImageSurface(cairo.FORMAT_A8, 384, 384); c = cairo.Context(S); k = 384 / 512; c.scale(k, k); c.translate(256, 268); c.scale(1.17, 1.17); c.translate(-256, -268); c.move_to(*C_[0]); [c.line_to(*q) for q in C_[1:]]; c.close_path(); c.fill(); a = np.ndarray((384, S.get_stride()), np.uint8, S.get_data())[::-1, :384].astype(np.float32) / 255; px = np.ones((384, 384, 4), np.float32); px[..., :3] = a[..., None]
        im = D.images.new('f3_hole', 384, 384); im.colorspace_settings.name = 'Non-Color'; im.pixels.foreach_set(px.ravel()); im.update(); s.ht.image = im; s.hole_on = True; s.hold.append(im)
        while len(s.hold) > 3: D.images.remove(s.hold.pop(0))
    def shape(s, p):
        """outline of the open mouth, same curves as the drawn one"""
        o, mw, mc, ro = max(0.0, p['o']), p['mw'], p['mc'], clamp(p['ro']); W = lerp(60, 26, ro) * mw * (1 + .25 * min(o, 1)); x0, y0 = 256, 352 + 10 * min(o, 1) + s.mdy; H = 118 * o; yc = y0 - H * .42; up = 16 * mc - 20 * ro * o; dn = H + 10; e = yc + H * .28 * (1 - mc * .6); t = np.linspace(0, 1, 21)[:-1]
        bz = lambda A, B, C, E: np.outer((1 - t) ** 3, A) + np.outer(3 * t * (1 - t) ** 2, B) + np.outer(3 * t * t * (1 - t), C) + np.outer(t ** 3, E); q = np.concatenate([bz((x0 - W, e), (x0 - W * .55, yc + up - H * .14), (x0 + W * .55, yc + up - H * .14), (x0 + W, e)), bz((x0 + W, e), (x0 + W * 1.02, yc + dn * 1.08), (x0 - W * 1.02, yc + dn * 1.08), (x0 - W, e))]); return x0, W, yc, H, up, dn, q
    def _flat(s, p, T):
        """the drawn rest: no eyeballs, no brows, no inside of the mouth"""
        S = cairo.ImageSurface(cairo.FORMAT_ARGB32, FS, FS); c = cairo.Context(S); c.scale(FS / 512, FS / 512); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); K = (.055, .04, .05)
        def ell(x, y, rx, ry): c.save(); c.translate(x, y); c.scale(max(rx, .01), max(ry, .01)); c.new_path(); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
        if s.mask:
            c.push_group(); ell(256, 262, 236, 236); c.set_source_rgb(*srgb01(s.mask)); c.fill(); c.set_operator(cairo.OPERATOR_CLEAR)
            for x in (176, 336): ell(x, 218, 70, 66); c.fill()
            ell(256, 368, 84, 50); c.fill(); c.set_operator(cairo.OPERATOR_OVER); c.pop_group_to_source(); c.paint()
        if s.stubble:
            g_ = cairo.RadialGradient(0, 0, .30, 0, 0, 1.0); [g_.add_color_stop_rgba(o_, *srgb01(s.stubble), a_) for o_, a_ in ((0.0, .24), (.45, .20), (.75, .09), (1.0, 0.0))]; c.save(); c.translate(256, 384); c.scale(205, 128); c.set_source(g_); c.new_path(); c.arc(0, 0, 1, 0, 2 * math.pi); c.fill(); c.restore()
        if p['blush'] > .02:
            for x in (120, 392): ell(x, 300, 40, 24); c.set_source_rgba(.95, .35, .40, .55 * p['blush']); c.fill()
        c.translate(256, 268); c.scale(s.grow, s.grow); c.translate(-256, -268); w, es = max(0.0, min(1.25, p['w'])), p['es']; lu = clamp(p['lu'])
        for sd, cx in ((-1, 182), (1, 330)):
            cy = 222; rx, ry = lerp(23, 62, w) * es, lerp(35, 70, w) * es
            if p['bags'] > .02: ell(cx, cy + ry + 6, rx * .95, 17); c.set_source_rgba(.35, .15, .35, .30 * p['bags']); c.fill()
            if p['sz'] > .5: c.new_path(); c.move_to(cx + sd * 44, cy - 34); c.line_to(cx - sd * 34, cy + 2); c.line_to(cx + sd * 44, cy + 34); c.set_source_rgb(*K); c.set_line_width(17); c.stroke(); continue
            if lu > .93: c.new_path(); c.move_to(cx - rx * .95 - 6, cy + 8); c.curve_to(cx - rx * .4, cy + 26, cx + rx * .4, cy + 26, cx + rx * .95 + 6, cy + 8); c.set_source_rgb(*K); c.set_line_width(11); c.stroke(); continue
            if w >= .12:                                                    # soft shadow round the eyeball, so that it sits in the head
                g_ = cairo.RadialGradient(0, 0, .86, 0, 0, 1.26); g_.add_color_stop_rgba(0, .10, .03, .05, .42); g_.add_color_stop_rgba(1, .10, .03, .05, 0); c.save(); c.translate(cx, cy + 3); c.scale(rx, ry); c.set_source(g_); c.new_path(); c.arc(0, 0, 1.3, 0, 2 * math.pi); c.fill(); c.restore(); ell(cx, cy, rx + 1.5, ry + 1.5); c.set_source_rgb(*K); c.set_line_width(9.5); c.stroke()
        o, mc = max(0.0, p['o']), p['mc']
        if o < .06:
            W = lerp(60, 26, clamp(p['ro'])) * p['mw'] * (1 + .25 * min(o, 1)); x0, y0 = 256, 352 + 10 * min(o, 1) + s.mdy; c.new_path(); wv = p['wv']
            for k_ in range(33):
                u = k_ / 32 * 2 - 1; x = x0 + u * W; y = y0 + 26 * mc * (1 - u * u) - 9 * mc + 9 * wv * math.sin(u * 8.5 + T * 26); (c.move_to if k_ == 0 else c.line_to)(x, y)
            c.set_source_rgb(*(srgb01(s.lip) if s.lip else K)); c.set_line_width(12); c.stroke()
        else:
            q = s.shape(p)[-1]; c.new_path(); c.move_to(*q[0]); [c.line_to(*a) for a in q[1:]]; c.close_path(); c.set_source_rgb(*(srgb01(s.lip) if s.lip else K)); c.set_line_width(12); c.stroke()
        if p['sweat'] > .03:
            for k_, (x, yb) in enumerate(((92, 150), (424, 120))):
                ph = (T * .8 + k_ * .5) % 1.0; y = yb + 130 * ph; a = p['sweat'] * (1 - ph ** 3); c.new_path(); c.move_to(x, y - 26); c.curve_to(x + 20, y + 4, x + 14, y + 20, x, y + 20); c.curve_to(x - 14, y + 20, x - 20, y + 4, x, y - 26); c.set_source_rgba(.55, .83, 1.0, a); c.fill_preserve(); c.set_source_rgba(.1, .25, .45, a); c.set_line_width(5); c.stroke()
        if p['tear'] > .03:
            for sd, x in ((-1, 160), (1, 352)):
                ph = (T * 1.1 + (.4 if sd > 0 else 0)) % 1.0; y0_ = 222 + 70 * es * max(w, .5); c.new_path(); c.move_to(x - 9, y0_); c.curve_to(x - 13, y0_ + 60, x - 9, y0_ + 110, x - 12, y0_ + 170); c.line_to(x + 12, y0_ + 170); c.curve_to(x + 9, y0_ + 110, x + 13, y0_ + 60, x + 9, y0_); c.close_path(); c.set_source_rgba(.55, .83, 1.0, .75 * p['tear']); c.fill(); ell(x, y0_ + 170 * ph, 11, 15); c.set_source_rgba(.85, .95, 1, .95 * p['tear']); c.fill()
        a = np.ndarray((FS, FS, 4), np.uint8, S.get_data()).astype(np.float32) / 255.0; al = a[..., 3:4]; rgb = np.where(al > 0, a[..., :3] / np.maximum(al, 1e-4), 0)[..., ::-1]
        im = D.images.new('face2', FS, FS, alpha=True); im.alpha_mode = 'STRAIGHT'; im.pixels.foreach_set(np.concatenate([rgb, al], 2)[::-1].astype(np.float32).ravel()); im.update(); s.t.image = im; s.old.append(im)
        while len(s.old) > 3: D.images.remove(s.old.pop(0))
def upgrade(kid):
    """swap the drawn face of a toon.Kid for the solid one"""
    if isinstance(kid.fc, Face3D): return kid
    Face3D(kid); kid.fc.draw(TN.Face.D0); return kid
