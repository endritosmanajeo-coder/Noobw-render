# toon.py - Noob W 2.0 (21 Dec 2026): soft bendy limbs without joints, living faces, springy cartoon acting, character lighting.
#   import toon as TN
#   ch = TN.Kid('noob', TN.NOOB)                      # same design as always: yellow head, orange headphones, blue tee + W, green pants
#   A  = TN.Act([(0.0, 'set', dict(w=0, mc=.6)), (0.6, 'pop', dict(o=1, w=1, sq=-.2))])
#   ch.act(A, t)                                      # wind-up, overshoot, settle; eyes lead, head follows, body last
import bpy, math, random
import numpy as np, cairocffi as cairo
from mathutils import Vector, Matrix, Euler, Quaternion
import studio
from studio import *
D = bpy.data
_ink0 = studio.add_ink
def add_ink(o, thick=0.02):
    r = _ink0(o, thick)
    for md in o.modifiers:
        if md.type == 'SOLIDIFY': md.use_even_offset = False; md.thickness = thick
    return r

# ================================================================ meshes
def _super(n=28, e=4.2):
    """unit rounded-square outline (a soft box), n points"""
    a = np.linspace(0, 2 * math.pi, n, endpoint=False) + math.pi / n
    c, s = np.cos(a), np.sin(a); f = lambda v: np.sign(v) * np.abs(v) ** (2.0 / e)
    x, y = f(c), f(s); r = 1.0 / np.maximum(np.abs(x), np.abs(y)).max(); return x * r, y * r

def _arc(ux, uy, hx=1.0, hy=1.0):
    """how far round the outline each point is, 0..1 by real distance (so stripes are evenly spaced)"""
    x, y = np.append(ux, ux[0]) * hx, np.append(uy, uy[0]) * hy; d = np.concatenate([[0], np.cumsum(np.hypot(np.diff(x), np.diff(y)))]); return d / d[-1]

def loft(name, secs, m, parent=None, loc=(0, 0, 0), n=32, e=4.2, ink=0.02, rot=(0, 0, 0), close=(True, True)):
    """soft solid from sections (z, half_x, half_y, y_offset). Rounded because the sections shrink at the ends."""
    ux, uy = _super(n, e); V = []; F = []; UV = []
    z0, z1 = secs[0][0], secs[-1][0]; mid_ = secs[len(secs) // 2]; au = _arc(ux, uy, mid_[1], mid_[2])
    for (z, hx, hy, oy) in secs: V += [(hx * ux[j], hy * uy[j] + oy, z) for j in range(n)]
    k = len(secs)
    for i in range(k - 1):
        for j in range(n): F.append((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))
    if close[0]: F.append(tuple(reversed(range(n))))
    if close[1]: F.append(tuple((k - 1) * n + j for j in range(n)))
    me = D.meshes.new(name); me.from_pydata(V, [], F); uv = me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        p.use_smooth = True
        js = [me.loops[l].vertex_index % n for l in p.loop_indices]; wrap = max(js) - min(js) > n / 2
        for l in p.loop_indices:
            vi = me.loops[l].vertex_index; j = vi % n; i = vi // n; jj = j + (n if wrap and j < n / 2 else 0)
            uv.data[l].uv = (au[jj] if jj <= n else au[jj - n] + 1, (secs[i][0] - z0) / max(1e-6, z1 - z0))
    o = D.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.parent = parent; o.location = loc; o.rotation_euler = rot; me.materials.append(m)
    if ink and INK_ON[0]: add_ink(o, ink)
    return o

def rbox(name, hx, hy, z0, z1, r, m, parent=None, loc=(0, 0, 0), e=4.2, ink=0.02, rot=(0, 0, 0), top=1.0, n=32):
    """rounded box as a loft; top = width factor at the top"""
    S = []
    for k in range(6):
        a = k / 5 * math.pi / 2; S.append((z0 + r * (1 - math.sin(a)), hx - r * (1 - math.cos(a)) if False else hx - r + r * math.sin(a) if False else hx - r * (1 - math.sin(a)), hy - r * (1 - math.sin(a)), 0))
    S = [(z0 + r * (1 - math.cos(k / 5 * math.pi / 2)), hx - r * (1 - math.sin(k / 5 * math.pi / 2)), hy - r * (1 - math.sin(k / 5 * math.pi / 2)), 0) for k in range(6)]
    T_ = [(z1 - r * (1 - math.cos(k / 5 * math.pi / 2)), (hx - r * (1 - math.sin(k / 5 * math.pi / 2))) * top, (hy - r * (1 - math.sin(k / 5 * math.pi / 2))) * top, 0) for k in range(5, -1, -1)]
    return loft(name, S + T_, m, parent, loc, n=n, e=e, ink=ink, rot=rot)

def _curve_pts(P, cut=0.42, cmax=0.55, res=14):
    """polyline with rounded corners (quadratic bezier at each inner joint)"""
    out = [np.array(P[0], float)]
    for i in range(1, len(P) - 1):
        a, b, c = (np.array(P[k], float) for k in (i - 1, i, i + 1)); la, lc = np.linalg.norm(b - a), np.linalg.norm(c - b)
        r = min(cut * la, cut * lc, cmax); p0 = b + (a - b) / max(la, 1e-6) * r; p2 = b + (c - b) / max(lc, 1e-6) * r
        for k in range(res + 1):
            t = k / res; out.append((1 - t) ** 2 * p0 + 2 * t * (1 - t) * b + t * t * p2)
    out.append(np.array(P[-1], float)); return np.array(out)

class Tube:
    """a limb or sleeve that follows points: one smooth mesh, no visible joints. width(u) -> (half_x, half_y); u 0..1 along the path."""
    def __init__(s, name, parent, m, width, n=26, rings=26, e=4.0, end='round', u1=1.0, ink=0.02, cap=0.34, bev=0.09, cut=0.42, cmax=0.55):
        s.width, s.n, s.end, s.u1, s.cut, s.cmax = width, n, end, u1, cut, cmax; s.ux, s.uy = _super(n, e)
        st = [(u1 * k / (rings - 1), 1.0, 0.0) for k in range(rings)]
        if end == 'round': st = st[:-1] + [(u1, max(0.03, math.cos(a)) ** 0.62, cap * math.sin(a)) for a in (0, 0.35, 0.7, 1.0, 1.25, 1.42, 1.52)]
        elif end == 'hem': st = [(u, 1.0 + (0.085 if u > u1 - 0.085 else 0.0), e_) for u, k, e_ in st] + [(u1, 1.06, 0.03), (u1, 0.93, 0.03), (u1, 0.90, 0.0), (u1 - 0.12, 0.88, 0.0)]
        elif end == 'block':
            h0, h1 = width(0)[0], width(1)[0]; A = (1.571, 1.2, 0.8, 0.4)
            st = [(0.0, 1 - bev / h0 * (1 - math.cos(a)), -bev * math.sin(a)) for a in A] + st + [(u1, 1 - bev / h1 * (1 - math.cos(a)), bev * math.sin(a)) for a in reversed(A)]
        s.st = st; R = len(st); F = []
        for i in range(R - 1):
            for j in range(n): F.append((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))
        if end in ('round', 'block'): F.append(tuple((R - 1) * n + j for j in range(n)))
        if end == 'block': F.append(tuple(reversed(range(n))))
        au = _arc(s.ux, s.uy); me = D.meshes.new(name); me.from_pydata([(0, 0, -k * 0.01) for k in range(R * n)], [], F); uv = me.uv_layers.new(name='UVMap')
        for p in me.polygons:
            p.use_smooth = True; js = [me.loops[l].vertex_index % n for l in p.loop_indices]; wrap = max(js) - min(js) > n / 2
            for l in p.loop_indices:
                vi = me.loops[l].vertex_index; j = vi % n; jj = j + (n if wrap and j < n / 2 else 0); uv.data[l].uv = (au[jj] if jj <= n else au[jj - n] + 1, st[vi // n][0])
        s.me = me; s.o = D.objects.new(name, me); bpy.context.scene.collection.objects.link(s.o); s.o.parent = parent; me.materials.append(m)
        if ink and INK_ON[0]: add_ink(s.o, ink)
        s.us = np.array([a for a, _, _ in st]); s.ks = np.array([b for _, b, _ in st]); s.ex = np.array([c for _, _, c in st])
        W = np.array([width(min(1.0, u)) for u in s.us]); s.hx = W[:, 0] * s.ks; s.hy = W[:, 1] * s.ks
    def follow(s, P, X0, X1, puff=1.0):
        """P: path points, X0/X1: side direction at the start and at the end (body space)"""
        C = _curve_pts(P, s.cut, s.cmax); seg_ = np.linalg.norm(np.diff(C, axis=0), axis=1); L = np.concatenate([[0], np.cumsum(seg_)]); tot = L[-1]; q = s.us * tot
        pos = np.stack([np.interp(q, L, C[:, k]) for k in range(3)], 1); h = 0.02 * tot
        t = np.stack([np.interp(np.minimum(q + h, tot), L, C[:, k]) - np.interp(np.maximum(q - h, 0), L, C[:, k]) for k in range(3)], 1); t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
        pos = pos + t * s.ex[:, None]; w = np.clip(s.us, 0, 1)[:, None]; X = np.array(X0)[None] * (1 - w) + np.array(X1)[None] * w
        X = X - (X * t).sum(1, keepdims=True) * t; X /= np.maximum(np.linalg.norm(X, axis=1, keepdims=True), 1e-9); Y = np.cross(t, X)
        co = pos[:, None, :] + X[:, None, :] * (s.hx[:, None] * s.ux[None] * puff)[..., None] + Y[:, None, :] * (s.hy[:, None] * s.uy[None] * puff)[..., None]
        s.me.vertices.foreach_set('co', co.astype(np.float32).ravel()); s.me.update(); return pos[-1]

# ================================================================ materials
def cloth(hexc, name='cloth', hex2=None, pattern=None, rough=0.86, folds=0.35, scale=2.6):
    """soft fabric: slightly uneven colour, big soft folds as bump, sheen. pattern: None | 'stripes' (uses the UVs) | 'dots'"""
    m = D.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; Lk = nt.links.new; b = N['Principled BSDF']
    b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = 0.15
    for k, v in (('Sheen Weight', 0.35), ('Sheen Roughness', 0.45)):
        if k in b.inputs: b.inputs[k].default_value = v
    tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = 1.5; Lk(tc.outputs['Object'], nz.inputs['Vector'])
    if pattern == 'stripes':
        sp = N.new('ShaderNodeSeparateXYZ'); Lk(tc.outputs['UV'], sp.inputs[0]); mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = 12.0; Lk(sp.outputs['X'], mu.inputs[0])
        fr = N.new('ShaderNodeMath'); fr.operation = 'FRACT'; Lk(mu.outputs[0], fr.inputs[0]); gt = N.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 0.62; Lk(fr.outputs[0], gt.inputs[0]); fac = gt.outputs[0]
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs['A'].default_value = (*lin(hexc), 1); mx.inputs['B'].default_value = (*lin(hex2), 1); Lk(fac, mx.inputs['Factor']); col = mx.outputs['Result']
    else:
        rgb = N.new('ShaderNodeRGB'); rgb.outputs[0].default_value = (*lin(hexc), 1); col = rgb.outputs[0]
    hsv = N.new('ShaderNodeHueSaturation'); mr = N.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = 0.86; mr.inputs['To Max'].default_value = 1.10; Lk(nz.outputs['Fac'], mr.inputs['Value'])
    Lk(col, hsv.inputs['Color']); Lk(mr.outputs[0], hsv.inputs['Value']); Lk(hsv.outputs[0], b.inputs['Base Color'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = folds; bp.inputs['Distance'].default_value = 0.12; Lk(nz.outputs['Fac'], bp.inputs['Height']); Lk(bp.outputs[0], b.inputs['Normal']); return m

def skin_mat(hexc, name='skin'):
    """vinyl-toy skin: warm soft light under the surface, gentle highlight"""
    m = D.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*lin(hexc), 1); b.inputs['Roughness'].default_value = 0.46
    b.inputs['Specular IOR Level'].default_value = 0.35
    if 'Coat Weight' in b.inputs: b.inputs['Coat Weight'].default_value = 0.12; b.inputs['Coat Roughness'].default_value = 0.35
    return m

# ================================================================ the living face
FS = 768
class Face:
    """drawn every frame from numbers, so eyes and mouths really move. Channels (all floats):
    w 0 dot eyes .. 1 huge white scared eyes | es eye size | pu pupil size | gx gy gaze -1..1 | lu ll upper / lower lid 0 open .. 1 shut | lt lid tilt (+ sad, - angry)
    by brow height | bt brow tilt (+ worried, - angry) | bc brow curve | o mouth open | mw mouth width | mc smile + / frown - | te teeth | ro round mouth | wv wavy lip
    tear, sweat, blush, bags 0..1"""
    D0 = dict(w=0.0, es=1.0, pu=1.0, gx=0.0, gy=0.0, lu=0.0, ll=0.0, lt=0.0, by=0.0, bt=0.0, bc=0.25, o=0.0, mw=1.0, mc=0.6, te=1.0, ro=0.0, wv=0.0, tear=0.0, sweat=0.0, blush=0.0, bags=0.0, sz=0.0)
    def __init__(s, ftex, skin='#f5cd30', brow='#1a1310', lashes=False, mask=None, stubble=None, lip=None):
        s.t, s.skin, s.brow, s.lashes, s.mask, s.stubble, s.lip = ftex, skin, brow, lashes, mask, stubble, lip
        s.grow = 1.17; s.mdy = 0.0; s.old = []; s.last = None
    def draw(s, v, T=0.0):
        p = dict(s.D0); p.update({k: float(x) for k, x in v.items() if k in p}); key = tuple(round(x, 3) for x in p.values()) + ((round(T * 24),) if p['tear'] + p['sweat'] + p['wv'] > 0.02 else ())
        if key == s.last: return
        s.last = key; S = cairo.ImageSurface(cairo.FORMAT_ARGB32, FS, FS); c = cairo.Context(S); c.scale(FS / 512, FS / 512); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
        K = (0.055, 0.04, 0.05); sk = srgb01(s.skin); dk = tuple(x * 0.80 for x in sk)
        def ell(x, y, rx, ry): c.save(); c.translate(x, y); c.scale(max(rx, .01), max(ry, .01)); c.new_path(); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
        if s.mask:                                                                     # night-cream mask with holes for eyes and mouth
            c.push_group(); ell(256, 262, 236, 236); c.set_source_rgb(*srgb01(s.mask)); c.fill(); c.set_operator(cairo.OPERATOR_CLEAR)
            for x in (176, 336): ell(x, 218, 70, 66); c.fill()
            ell(256, 368, 84, 50); c.fill(); c.set_operator(cairo.OPERATOR_OVER); c.pop_group_to_source(); c.paint()
        if s.stubble:                                                                  # soft beard shadow, no visible edge
            g_ = cairo.RadialGradient(0, 0, 0.30, 0, 0, 1.0); [g_.add_color_stop_rgba(o_, *srgb01(s.stubble), a_) for o_, a_ in ((0.0, 0.24), (0.45, 0.20), (0.75, 0.09), (1.0, 0.0))]
            c.save(); c.translate(256, 384); c.scale(205, 128); c.set_source(g_); c.new_path(); c.arc(0, 0, 1, 0, 2 * math.pi); c.fill(); c.restore()
        if p['blush'] > 0.02:
            for x in (120, 392): ell(x, 300, 40, 24); c.set_source_rgba(0.95, 0.35, 0.40, 0.55 * p['blush']); c.fill()
        c.translate(256, 268); c.scale(s.grow, s.grow); c.translate(-256, -268)
        w, es = max(0.0, min(1.25, p['w'])), p['es']
        for sd, cx0 in ((-1, 182), (1, 330)):
            cx, cy = cx0, 222; rx, ry = lerp(23, 62, w) * es, lerp(35, 70, w) * es; prx, pry = lerp(23, 15, min(1, w)) * es * p['pu'], lerp(35, 17, min(1, w)) * es * p['pu']
            if w < 0.12: ox, oy = p['gx'] * 13, p['gy'] * 10; cx += ox; cy += oy; px, py = cx, cy
            else: px, py = cx + p['gx'] * max(0, rx - prx - 9), cy + p['gy'] * max(0, ry - pry - 9)
            lu = max(0.0, min(1.0, p['lu'])); ll = max(0.0, min(0.8, p['ll'])); slope = p['lt'] * sd * 0.55
            ytop = cy - ry - 8 + (2 * ry + 12) * lu; ybot = cy + ry + 8 - (2 * ry + 12) * ll
            if p['bags'] > 0.02: ell(cx0, cy + ry + 6, rx * 0.95, 17); c.set_source_rgba(0.35, 0.15, 0.35, 0.30 * p['bags']); c.fill()
            if p['sz'] > 0.5:                                                          # squeezed shut: > <
                c.new_path(); c.move_to(cx + sd * 44, cy - 34); c.line_to(cx - sd * 34, cy + 2); c.line_to(cx + sd * 44, cy + 34); c.set_source_rgb(*K); c.set_line_width(17); c.stroke(); continue
            if lu > 0.93:                                                              # shut: a soft curved line with little lashes
                c.new_path(); c.move_to(cx - rx * 0.95 - 6, cy + 8); c.curve_to(cx - rx * 0.4, cy + 26, cx + rx * 0.4, cy + 26, cx + rx * 0.95 + 6, cy + 8); c.set_source_rgb(*K); c.set_line_width(11); c.stroke(); continue
            if w >= 0.12:
                ell(cx, cy, rx, ry); c.set_source_rgb(0.99, 0.985, 0.97); c.fill_preserve()
                c.save(); c.clip(); ell(cx, cy - ry * 0.55, rx * 1.05, ry * 0.62); c.set_source_rgba(0.45, 0.48, 0.65, 0.20); c.fill(); c.restore()
            c.save()
            if w >= 0.12: ell(cx, cy, rx - 2, ry - 2); c.clip()
            c.new_path(); c.move_to(cx - 130, ytop - 130 * slope * -1 * 1); c.line_to(cx + 130, ytop + 130 * slope * -1); c.line_to(cx + 130, ybot); c.line_to(cx - 130, ybot); c.close_path(); c.clip()
            ell(px, py, prx, pry); c.set_source_rgb(*K); c.fill()
            hr = max(3.0, prx * 0.30); ell(px - prx * 0.30, py - pry * 0.42, hr, hr * 1.15); c.set_source_rgb(1, 1, 1); c.fill(); ell(px + prx * 0.32, py + pry * 0.38, hr * 0.5, hr * 0.5); c.set_source_rgba(1, 1, 1, 0.85); c.fill()
            c.restore()
            if w >= 0.12:                                                              # lids: skin over the eyeball, dark lid line, dark outline
                if lu > 0.03 or ll > 0.03:
                    c.save(); ell(cx, cy, rx, ry); c.clip(); c.set_source_rgb(*(srgb01(s.mask) if False else dk))
                    c.new_path(); c.move_to(cx - 130, cy - ry - 60); c.line_to(cx + 130, cy - ry - 60); c.line_to(cx + 130, ytop + 130 * slope * -1); c.line_to(cx - 130, ytop - 130 * slope * -1); c.close_path()
                    if lu > 0.03: c.fill_preserve(); c.set_source_rgb(*K); c.set_line_width(10); c.stroke()
                    else: c.new_path()
                    if ll > 0.03: c.set_source_rgb(*dk); c.rectangle(cx - 130, ybot, 260, 200); c.fill(); c.set_source_rgb(*K); c.set_line_width(7); c.move_to(cx - 130, ybot); c.line_to(cx + 130, ybot); c.stroke()
                    c.restore()
                ell(cx, cy, rx, ry); c.set_source_rgb(*K); c.set_line_width(8.5); c.stroke()
            elif lu > 0.08: c.set_source_rgb(*K); c.set_line_width(9); c.move_to(cx - rx - 8, ytop + (rx + 8) * slope); c.line_to(cx + rx + 8, ytop - (rx + 8) * slope); c.stroke()
            if s.lashes:
                c.set_source_rgb(*K); c.set_line_width(8)
                for k_ in range(3): a = -0.75 - 0.42 * k_; c.move_to(cx + sd * rx * math.cos(a) * 0.98, cy + ry * math.sin(a) * 0.98); c.line_to(cx + sd * (rx * math.cos(a) * 1.22 + 6), cy + ry * math.sin(a) * 1.18); c.stroke()
        for sd, cx in ((-1, 180), (1, 332)):                                           # brows: thick, bendy
            y = 222 - lerp(62, 98, w) * (0.55 + 0.45 * es) - 16 * p['by']; dy = -30 * p['bt'] * sd; hw = 40 + 8 * w
            c.new_path(); c.move_to(cx - hw, y + dy * (1 if True else 1)); c.curve_to(cx - hw * 0.4, y + dy * 0.4 - 34 * p['bc'], cx + hw * 0.4, y - dy * 0.4 - 34 * p['bc'], cx + hw, y - dy)
            c.set_source_rgb(*srgb01(s.brow)); c.set_line_width(17); c.stroke()
        o, mw, mc, ro = max(0.0, p['o']), p['mw'], p['mc'], max(0.0, min(1.0, p['ro'])); W = lerp(60, 26, ro) * mw * (1 + 0.25 * min(o, 1)); x0, y0 = 256, 352 + 10 * min(o, 1) + s.mdy
        if o < 0.06:
            c.new_path(); wv = p['wv']
            for k_ in range(33):
                u = k_ / 32 * 2 - 1; x = x0 + u * W; y = y0 + 26 * mc * (1 - u * u) - 9 * mc + 9 * wv * math.sin(u * 8.5 + T * 26); (c.move_to if k_ == 0 else c.line_to)(x, y)
            c.set_source_rgb(*(srgb01(s.lip) if s.lip else K)); c.set_line_width(12); c.stroke()
        else:
            H = 118 * o; yc = y0 - H * 0.42; up = 16 * mc - 20 * ro * o; dn = H + 10
            def path():
                c.new_path(); c.move_to(x0 - W, yc + H * 0.28 * (1 - mc * 0.6)); c.curve_to(x0 - W * 0.55, yc + up - H * 0.14, x0 + W * 0.55, yc + up - H * 0.14, x0 + W, yc + H * 0.28 * (1 - mc * 0.6))
                c.curve_to(x0 + W * 1.02, yc + dn * 1.08, x0 - W * 1.02, yc + dn * 1.08, x0 - W, yc + H * 0.28 * (1 - mc * 0.6)); c.close_path()
            path(); c.set_source_rgb(0.23, 0.03, 0.06); c.fill(); c.save(); path(); c.clip()
            ell(x0, yc + dn * 0.98, W * 0.72, H * 0.36); c.set_source_rgb(0.88, 0.33, 0.38); c.fill(); ell(x0 - W * 0.2, yc + dn * 0.86, W * 0.22, H * 0.09); c.set_source_rgba(1, 0.75, 0.75, 0.5); c.fill()
            if p['te'] > 0.05 and o > 0.15: c.rectangle(x0 - W * 1.1, yc - H * 0.4, W * 2.2, H * 0.4 + H * 0.17 * p['te'] + 9); c.set_source_rgb(1, 1, 0.97); c.fill()
            c.restore(); path(); c.set_source_rgb(*(srgb01(s.lip) if s.lip else K)); c.set_line_width(10); c.stroke()
        if p['sweat'] > 0.03:
            for k_, (x, yb) in enumerate(((92, 150), (424, 120))):
                ph = (T * 0.8 + k_ * 0.5) % 1.0; y = yb + 130 * ph; a = p['sweat'] * (1 - ph ** 3); c.new_path(); c.move_to(x, y - 26); c.curve_to(x + 20, y + 4, x + 14, y + 20, x, y + 20); c.curve_to(x - 14, y + 20, x - 20, y + 4, x, y - 26)
                c.set_source_rgba(0.55, 0.83, 1.0, a); c.fill_preserve(); c.set_source_rgba(0.1, 0.25, 0.45, a); c.set_line_width(5); c.stroke()
        if p['tear'] > 0.03:
            for sd, x in ((-1, 160), (1, 352)):
                ph = (T * 1.1 + (0.4 if sd > 0 else 0)) % 1.0; y0_ = 222 + 70 * es * max(w, 0.5)
                c.new_path(); c.move_to(x - 9, y0_); c.curve_to(x - 13, y0_ + 60, x - 9, y0_ + 110, x - 12, y0_ + 170); c.line_to(x + 12, y0_ + 170); c.curve_to(x + 9, y0_ + 110, x + 13, y0_ + 60, x + 9, y0_); c.close_path()
                c.set_source_rgba(0.55, 0.83, 1.0, 0.75 * p['tear']); c.fill(); ell(x, y0_ + 170 * ph, 11, 15); c.set_source_rgba(0.85, 0.95, 1, 0.95 * p['tear']); c.fill()
        a = np.ndarray((FS, FS, 4), np.uint8, S.get_data()).astype(np.float32) / 255.0; al = a[..., 3:4]; rgb = np.where(al > 0, a[..., :3] / np.maximum(al, 1e-4), 0)[..., ::-1]
        im = D.images.new('face2', FS, FS, alpha=True); im.alpha_mode = 'STRAIGHT'; im.pixels.foreach_set(np.concatenate([rgb, al], 2)[::-1].astype(np.float32).ravel()); im.update(); s.t.image = im; s.old.append(im)
        while len(s.old) > 3: D.images.remove(s.old.pop(0))

VIS = dict(X=dict(o=0.0), A=dict(o=0.0, mw=0.9), B=dict(o=0.28, mw=1.05, te=1.0), C=dict(o=0.5, mw=1.0), D=dict(o=0.85, mw=1.1), E=dict(o=0.5, mw=0.9, ro=0.45), F=dict(o=0.32, mw=0.8, ro=0.95), G=dict(o=0.2, mw=1.0, te=1.5), H=dict(o=0.45, mw=1.0))

# ================================================================ acting
W2 = 2 * math.pi
def _spring(x, f, z):
    if x <= 0: return 0.0
    wd = W2 * f * math.sqrt(max(1e-4, 1 - z * z)); return 1 - math.exp(-z * W2 * f * x) * (math.cos(wd * x) + z / math.sqrt(max(1e-4, 1 - z * z)) * math.sin(wd * x))
def _f(mode, x, dur):
    """how a change arrives, x = seconds after its key"""
    if mode == 'set': return 1.0 if x >= 0 else 0.0
    if mode == 'ease': d = dur or 0.4; k = clamp(x / d); return k * k * (3 - 2 * k)
    if mode == 'soft': return 0.0 if x <= 0 else 1 - math.exp(-x / (dur or 0.25)) * (1 + x / (dur or 0.25))
    if mode == 'snap': return _spring(x, 4.2, 0.62)
    if mode == 'heavy': return _spring(x, 1.7, 0.5)
    a = 0.125; k = _spring(x, dur or 2.9, 0.46)                                         # 'pop': 3 frames of wind-up the other way, then a jump that overshoots and settles
    return k - (0.16 * math.sin(math.pi * (x + a) / a) if -a < x < 0 else 0.0)
LAG = dict(gx=-3, gy=-3, w=-1, lu=-1, es=-1, by=-1, bt=-1, o=0, mw=0, mc=0, yaw=0, up=0, tilt=1, sq=0, x=0, y=0, z=0, twist=2, lean=1, side=1, bob=0, ry=1, aL=1.5, aR=1.5, sL=1.5, sR=1.5, eL=3, eR=3, lL=1, lR=1, kL=2, kR=2, hs=0.5)
FACE_K = set(Face.D0); BODY0 = dict(x=0.0, y=0.0, z=0.0, ry=0.0, s=1.0, sq=0.0, hs=0.0, up=0.0, yaw=0.0, tilt=0.0, lean=0.0, side=0.0, twist=0.0, bob=0.0, aL=0.12, aR=0.12, sL=0.1, sR=0.1, eL=0.25, eR=0.25, lL=0.0, lR=0.0, kL=0.0, kR=0.0, tr=0.0)
class Act:
    """keys = [(time, mode, {channel: value}) or (time, mode, {...}, dur)]. Every change is added on top of the last one, so fast changes blend like real motion."""
    def __init__(s, keys, base=None, lag=1.0):
        s.ch = {}; b = dict(BODY0); b.update(Face.D0); b.update(base or {}); s.base = b; s.lag = lag
        for k in sorted(keys, key=lambda k: k[0]):
            for c_, v in k[2].items(): s.ch.setdefault(c_, []).append((k[0], k[1], v, k[3] if len(k) > 3 else None))
    def at(s, t):
        out = dict(s.base)
        for c_, ks in s.ch.items():
            v0 = v = s.base.get(c_, 0.0); lg = LAG.get(c_, 0) / 24.0 * s.lag
            for (tk, mode, val, dur) in ks: v += (val - v0) * _f(mode, t - tk - (lg if mode != 'set' else 0), dur); v0 = val
            out[c_] = v
        return out

# ================================================================ characters
NOOB = dict(skin='#ffd21f', shirt='#1f7fe0', pants='#3fae4a', logo='W', phones=True, shoes='#2a2d3a', face='smile')
def _M(e, l=(0, 0, 0)): return Matrix.Translation(l) @ (e.to_matrix().to_4x4() if hasattr(e, 'to_matrix') else e)

class Kid:
    """the 2.0 body around a studio.Char: head, headphones, hair and pivots stay, limbs and clothes are new.
    spec extras: sleeve 0..1 (length), sleeve_m / shirt_m / pants_m materials, belly, robe (hex), arm_w, bare (no legs), slippers"""
    def __init__(s, name, spec, scale=0.8):
        sp = dict(spec); s.name, s.spec, s.s = name, sp, scale; ink0 = INK_ON[0]
        c = s.c = Char(name, dict(skin=sp.get('skin'), shirt=sp['shirt'], pants=sp['pants'], phones=sp.get('phones'), face='smile', hair=sp.get('hair'), hairc=sp.get('hairc', '#3a2418')))
        for o in list(D.objects):                                                       # drop the old boxes
            if o.type == 'MESH' and any(o.name == f'{name}_{k}' for k in ('torso', 'armL', 'armR', 'legL', 'legR')): D.objects.remove(o, do_unlink=True)
        s.head = c.head; s.neck = c.neck; s.root = c.root; s.body = c.body; SK = s.sk = skin_mat(sp['skin'], name + '_skin')
        for md in c.head.modifiers:
            if md.name == 'ink': md.thickness = 0.02
        hb = next(n for n in c.hmat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); hb.inputs['Base Color'].default_value = (*lin(sp['skin']), 1); hb.inputs['Roughness'].default_value = 0.46; hb.inputs['Specular IOR Level'].default_value = 0.35
        if 'Coat Weight' in hb.inputs: hb.inputs['Coat Weight'].default_value = 0.12; hb.inputs['Coat Roughness'].default_value = 0.35
        s.shirt_m = sp.get('shirt_m') or cloth(sp['shirt'], name + '_shirt'); s.pants_m = sp.get('pants_m') or cloth(sp['pants'], name + '_pants'); s.sleeve_m = sp.get('sleeve_m') or s.shirt_m
        bl = sp.get('belly', 0.0); hem = sp.get('hem', -0.10)
        T = [(hem, 0.93, 0.44, 0), (hem + 0.02, 1.02, 0.53 + bl * .5, -bl * .3), (hem + 0.13, 1.03, 0.54 + bl * .6, -bl * .4), (hem + 0.15, 0.99, 0.50 + bl * .7, -bl * .45), (0.45, 1.0, 0.505 + bl, -bl * .7), (0.9, 1.0, 0.50 + bl * .8, -bl * .55), (1.35, 1.0, 0.50 + bl * .25, -bl * .15), (1.62, 0.985, 0.495, 0), (1.80, 0.93, 0.47, 0), (1.93, 0.80, 0.42, 0), (2.0, 0.62, 0.36, 0), (2.03, 0.45, 0.30, 0)]
        s.block = sp.get('style', 'block') == 'block'
        if s.block:
            tb = sp.get('belly', 0.0); B = 0.09; Q = [(1.571, ), (1.1, ), (0.6, ), (0.2, )]
            secs = [(0.0 + B * (1 - math.sin(q[0])) * 0 + B * (1 - math.cos(1.571 - q[0])) , 1.0 - B * (1 - math.sin(1.571 - q[0] + 0) ), 0.5 - B * (1 - math.sin(1.571 - q[0])), 0) for q in Q]
            secs = [(B * (1 - math.cos(x)), 1.0 - B * (1 - math.sin(x)), 0.5 - B * (1 - math.sin(x)), 0) for x in (0.0, 0.5, 1.0, 1.571)]
            mid = [(z, 1.0, 0.5 + tb * f, -tb * f * 0.8) for z, f in ((0.35, 0.7), (0.7, 1.0), (1.05, 0.8), (1.4, 0.3), (1.7, 0.0))] if tb else [(1.0, 1.0, 0.5, 0)]
            top = [(2.0 - B * (1 - math.cos(x)), 1.0 - B * (1 - math.sin(x)), 0.5 - B * (1 - math.sin(x)), 0) for x in (1.571, 1.0, 0.5, 0.0)]
            s.torso = loft(name + '_torso', secs + mid + top, s.shirt_m, c.body, n=48, e=11, ink=0.022)
            if sp.get('logo'): text(name + '_logo', sp['logo'], (0, -0.512, 0.98), 1.12, mat('#ffffff', 0.6), c.body, extrude=0.016)
            s.arm, s.slv, s.leg, s.shoe = {}, {}, {}, {}; am = s.sleeve_m if sp.get('arms') == 'shirt' else SK; slen = sp.get('sleeve', 0.0)
            for side, sx in (('L', -1), ('R', 1)):
                c.sh[side].location = (sx * 1.49, 0, 1.55); aw = sp.get('arm_w', 0.475)
                s.arm[side] = Tube(f'{name}_arm{side}', c.body, am, lambda u: (aw, aw), n=36, rings=24, e=11, end='block', bev=0.085, cut=0.45, cmax=0.36, ink=0.022)
                if slen: s.slv[side] = Tube(f'{name}_slv{side}', c.body, s.sleeve_m, lambda u: (aw + 0.035, aw + 0.035), n=36, rings=14, e=11, end='block', u1=slen, bev=0.085, cut=0.45, cmax=0.36, ink=0.02); s.arm[side].ex[:5] += 0.06      # the arm starts a little inside the sleeve: two caps in one plane flicker
                s.leg[side] = Tube(f'{name}_leg{side}', c.body, s.pants_m, lambda u: (sp.get('leg_w', 0.485),) * 2, n=36, rings=24, e=11, end='block', bev=0.06, cut=0.45, cmax=0.36, ink=0.022)
                c.hip[side].location = (sx * 0.495, 0, 0.0); an = empty(f'{name}_an{side}', (0, 0, 0), c.body); s.shoe[side] = an
                if sp.get('shoes'):
                    sm = mat(sp['shoes'], 0.55); wm = mat(sp.get('sole', '#f3efe6'), 0.6)
                    rbox(f'{name}_sole{side}', 0.505, 0.60, -0.25, -0.15, 0.03, wm, an, loc=(0, -0.09, 0), e=9, ink=0.018); rbox(f'{name}_shoe{side}', 0.497, 0.585, -0.17, 0.06, 0.09, sm, an, loc=(0, -0.085, 0), e=9, ink=0.018)
        else:
            s.torso = loft(name + '_torso', T, s.shirt_m, c.body, n=40, e=4.6, ink=0.022)
            rim_m = cloth(sp.get('collar', sp['shirt']), name + '_collar'); cl = obj(name + '_collar', torus_mesh(0.52, 0.085), (0, 0, 2.02), (0, 0, 0), c.body, rim_m, scale=(1.0, 0.80, 0.85))
            if INK_ON[0]: add_ink(cl, 0.014)
            if sp.get('logo'): text(name + '_logo', sp['logo'], (0, -0.508, 0.98), 1.08, mat('#ffffff', 0.6), c.body, extrude=0.018)
            aw = sp.get('arm_w', 0.40); lw = sp.get('leg_w', 0.455); sl = sp.get('sleeve', 0.46)
            s.arm, s.slv, s.leg, s.shoe = {}, {}, {}, {}
            for side, sx in (('L', -1), ('R', 1)):
                c.sh[side].location = (sx * 1.36, 0, 1.66)
                s.arm[side] = Tube(f'{name}_arm{side}', c.body, SK, lambda u: (aw * lerp(1.0, 0.90, u), aw * lerp(1.0, 0.90, u)), end='round', cap=0.26)
                s.slv[side] = Tube(f'{name}_slv{side}', c.body, s.sleeve_m, lambda u: (aw * 1.17, aw * 1.17), end='hem', u1=sl, rings=18)
                s.leg[side] = Tube(f'{name}_leg{side}', c.body, s.pants_m, lambda u: (lw * (0.90 + 0.13 * min(1, u * 4)) * lerp(1.0, 0.95, u), lw * (0.88 + 0.16 * min(1, u * 4)) * lerp(1.0, 0.95, u)), end='hem', u1=1.0, rings=22)
                c.hip[side].location = (sx * 0.49, 0, 0.0)
                an = empty(f'{name}_an{side}', (0, 0, 0), c.body); s.shoe[side] = an
                if sp.get('shoes'):
                    sm = mat(sp['shoes'], 0.55); wm = mat(sp.get('sole', '#f3efe6'), 0.6)
                    loft(f'{name}_sole{side}', [(-0.25, 0.44, 0.60, -0.13), (-0.235, 0.475, 0.64, -0.13), (-0.14, 0.48, 0.645, -0.13), (-0.12, 0.45, 0.61, -0.13)], wm, an, n=28, e=3.2)
                    loft(f'{name}_shoe{side}', [(-0.13, 0.44, 0.60, -0.13), (-0.02, 0.45, 0.60, -0.12), (0.08, 0.43, 0.54, -0.08), (0.17, 0.39, 0.45, -0.02), (0.22, 0.33, 0.37, 0.0)], sm, an, n=28, e=3.2)
        s.fc = Face(c.ftex, sp['skin'], sp.get('brow', '#1a1310'), sp.get('lashes', False), sp.get('mask'), sp.get('stubble'), sp.get('lip'))
        s.hp = None
        if sp.get('phones'):                                                            # headphones hang on their own pivot, so they can bounce
            s.hp = empty(name + '_hp', (0, 0, 0.6), c.neck)
            for o in list(D.objects):
                if o.name.split('.')[0] in (name + '_band', name + '_bandpad', name + '_cup', name + '_cap', name + '_pad'): o.parent = s.hp; o.location.z -= 0.6
        s.v = None; s.children = {}; s.fix = {}; KIDS.append(s); s.pose(dict(BODY0)); s.fc.draw(Face.D0)
    def hide(s, on=True):
        for o in s.root.children_recursive: o.hide_render = on or bool(o.get('keep_hidden'))
    def pose(s, v, T=0.0):
        c = s.c; g = lambda k: v.get(k, BODY0.get(k, 0.0)); tr = g('tr')
        j = [tr * 0.045 * math.sin(T * 24 * a + b) for a, b in ((2.3, 0.0), (2.9, 1.7), (3.4, 4.1))] if tr else (0, 0, 0)
        sq = max(-0.6, min(0.6, g('sq'))); k = s.s * g('s'); c.root.location = (g('x') + j[0], g('y') + j[1] * 0.5, g('z')); c.root.rotation_euler = (0, 0, g('ry')); c.root.scale = (k * (1 + 0.42 * sq), k * (1 + 0.42 * sq), k * (1 - sq))
        br = 0.012 * math.sin(T * 2.4 + hash(s.name) % 7); c.body.location = (0, 0, 2 + g('bob') + br); c.body.rotation_euler = (g('lean'), g('side'), g('twist'))
        oL, oR = (clamp(2.5 * math.cos(g('a' + q)), -1, 1) * g('s' + q) for q in 'LR'); c.sh['L'].rotation_euler = (-g('aL'), oL, 0); c.sh['R'].rotation_euler = (-g('aR'), -oR, 0); c.hip['L'].rotation_euler = (-g('lL'), 0, 0); c.hip['R'].rotation_euler = (-g('lR'), 0, 0)
        hs = g('hs'); c.neck.rotation_euler = (-(g('up') + 0.012 * math.sin(T * 1.7)), g('tilt') + j[2] * 0.8, g('yaw') + 0.015 * math.sin(T * 1.1 + 2)); hz = s.spec.get('head', 1.14); c.neck.scale = (hz * (1 - 0.35 * hs), hz * (1 - 0.35 * hs), hz * (1 + hs)); c.neck.location = (0, 0, 2.0)
        for side, sx in (('L', -1), ('R', 1)):
            fx = s.fix.get(side); Ms = c.sh[side].matrix_basis.copy() if False else Matrix.Translation(c.sh[side].location) @ c.sh[side].rotation_euler.to_matrix().to_4x4()
            if fx is not None: Ms, Me, wr = fx
            else: Me = Ms @ Matrix.Translation((0, 0, -0.88)) @ Matrix.Rotation(-g('e' + side), 4, 'X'); wr = Me @ Vector((0, 0, -0.98))
            if s.block:
                up_ = Ms.to_3x3() @ Vector((0, 0, 0.34)); P = [Ms.translation + up_, Me.translation, wr]; X0, X1 = Ms.col[0].xyz, Me.col[0].xyz; s.arm[side].follow(P, X0, X1)
                if side in s.slv: s.slv[side].follow(P, X0, X1)
                s.wr = getattr(s, 'wr', {}); s.wr[side] = (Me, wr)
                Mh = Matrix.Translation(c.hip[side].location) @ c.hip[side].rotation_euler.to_matrix().to_4x4(); Mk = Mh @ Matrix.Translation((0, 0, -0.95)) @ Matrix.Rotation(g('k' + side), 4, 'X'); an = Mk @ Vector((0, 0, -0.80))
                s.leg[side].follow([Mh @ Vector((0, 0, -0.03)), Mk.translation, Mk @ Vector((0, 0, -0.86))], Mh.col[0].xyz, Mk.col[0].xyz); s.shoe[side].location = an; s.shoe[side].rotation_euler = (g('f' + side) if ('f' + side) in v else -g('lean'), 0, 0); continue
            P = [(sx * 0.80, 0, 1.60), Ms.translation, Me.translation, wr]; X0, X1 = Ms.col[0].xyz, Me.col[0].xyz; s.arm[side].follow([Ms.translation.lerp(Me.translation, 0.16), Me.translation, wr], X0, X1); s.slv[side].follow(P, X0, X1); s.wr = getattr(s, 'wr', {}); s.wr[side] = (Me, wr)
            Mh = Matrix.Translation(c.hip[side].location) @ c.hip[side].rotation_euler.to_matrix().to_4x4(); Mk = Mh @ Matrix.Translation((0, 0, -0.95)) @ Matrix.Rotation(g('k' + side), 4, 'X'); an = Mk @ Vector((0, 0, -0.80))
            s.leg[side].follow([(sx * 0.47, 0, 0.12), Mh.translation, Mk.translation, an], Mh.col[0].xyz, Mk.col[0].xyz)
            s.shoe[side].location = an; s.shoe[side].rotation_euler = (g('l' + side) * -1 + g('k' + side) + g('l' + side) - g('k' + side) - g('lean') + g('f' + side) if ('f' + side) in v else -g('lean'), 0, 0)
        s.v = v
    def act(s, A, t, T=None):
        T = t if T is None else T; v = A.at(t); s.pose(v, T); s.fc.draw(v, T)
        if s.hp:                                                                        # headphones lag behind the head: spring from its speed
            a, b = A.at(t - 0.06), A.at(t - 0.16); d = lambda k: (v[k] - a[k]) * 0.55 - (a[k] - b[k]) * 0.30
            s.hp.rotation_euler = (clamp(d('up') + d('lean') * -1, -0.12, 0.12), clamp(-d('tilt'), -0.1, 0.1), 0); s.hp.location = (0, 0, 0.6 + clamp(-(v['z'] + v['bob'] - a['z'] - a['bob']) * 0.35 + d('sq') * 0.25, -0.05, 0.13))
        return v
    def reach(s, side, target, v, pole=(0, 0.6, -1)):
        """put the end of an arm on a world point (two-bone solve). Call after pose()/act(); redraws that arm."""
        bpy.context.view_layer.update(); c = s.c; Mi = c.body.matrix_world.inverted(); sx = -1 if side == 'L' else 1; S0 = Vector((sx * 1.49, 0, 1.55)) if s.block else Vector((sx * 1.36, 0, 1.66)); G = Mi @ Vector(target); a, b = 0.88, 0.98 + 0.12
        d = G - S0; L_ = max(0.25, min(a + b - 0.01, d.length)); dn = d.normalized(); p = Vector(pole); p = (p - p.dot(dn) * dn).normalized(); ca = (a * a + L_ * L_ - b * b) / (2 * a * L_); E_ = S0 + dn * (a * ca) + p * (a * math.sqrt(max(0.0, 1 - ca * ca))); W_ = S0 + dn * L_
        X = p.cross(dn).normalized() * (1 if True else -1); X = X if X.x > 0 else -X
        def fr(o, z): z = z.normalized(); x = (X - X.dot(z) * z).normalized(); y = z.cross(x); return Matrix(((x.x, y.x, z.x, o.x), (x.y, y.y, z.y, o.y), (x.z, y.z, z.z, o.z), (0, 0, 0, 1)))
        s.fix[side] = (fr(S0, S0 - E_), fr(E_, E_ - W_), E_ + (W_ - E_).normalized() * 0.98); s.pose(s.v if v is None else v, getattr(s, 'T', 0.0)); return W_
    def free(s): s.fix = {}
KIDS = []

# ================================================================ light on the characters
class Rig:
    """key + rim + fill that follow whoever matters in the shot. The rim can be limited to the characters, so they pop from the background."""
    def __init__(s):
        s.key = light('AREA', (0, 0, -90), 0, size=2.2, name='rig_key'); s.rim = light('AREA', (0, 0, -90), 0, size=2.6, name='rig_rim'); s.fill = light('AREA', (0, 0, -90), 0, size=5.0, name='rig_fill')
        for L_ in (s.key, s.rim, s.fill):
            for a in ('visible_camera', 'visible_glossy', 'visible_transmission'):
                try: setattr(L_, a, False)
                except Exception: pass
        s.col = D.collections.new('lit_chars')
    def only(s, objs):
        for o in objs:
            if o.name not in s.col.objects: s.col.objects.link(o)
        s.rim.light_linking.receiver_collection = s.col
    def _put(s, L_, p, tgt, e, c, size=None):
        L_.location = p; L_.rotation_euler = (Vector(tgt) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); L_.data.energy = e; L_.data.color = c
        if size: L_.data.size = size
    def set(s, tgt, cam_pos, key=220, rim=420, fill=40, kc=(1.0, 0.84, 0.66), rc=(0.55, 0.74, 1.0), fc=(0.5, 0.62, 1.0), side=1, up=1.0):
        """side: +1 key from the right of the camera, -1 from the left"""
        t = Vector(tgt); f = Vector(cam_pos) - t; f.z = 0; d = max(3.0, min(8.0, f.length)); f.normalize(); r = Vector((-f.y, f.x, 0)) * side
        s._put(s.key, t + (f * 0.75 + r * 0.85 + Vector((0, 0, 0.75 * up))) * 3.4, t, key, kc); s._put(s.rim, t + (-f * 0.95 - r * 0.75 + Vector((0, 0, 0.95))) * 3.6, t, rim, rc); s._put(s.fill, t + (f * 1.0 - r * 0.6 + Vector((0, 0, 0.2))) * 5.0, t, fill, fc)
    def off(s):
        for L_ in (s.key, s.rim, s.fill): L_.data.energy = 0

def plush(o, amp=0.035, seed=1, freq=9.0):
    """turn a dense mesh into something fluffy: bumpy tufts pushed out along the normals"""
    r = np.random.default_rng(seed); me = o.data; n = len(me.vertices); co = np.empty(n * 3, np.float32); no = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', co); me.vertices.foreach_get('normal', no); co = co.reshape(-1, 3); no = no.reshape(-1, 3)
    P = r.uniform(0, 6.28, (6, 3)); K = r.normal(0, 1, (6, 3)); K = K / np.linalg.norm(K, axis=1, keepdims=True) * freq * r.uniform(0.7, 1.6, (6, 1)); h = sum(np.sin(co @ K[i] + P[i, 0]) for i in range(6)) / 2.4; h = np.abs(h) ** 0.7 + r.uniform(0, 0.35, n)
    co = co + no * (h * amp)[:, None]; me.vertices.foreach_set('co', co.astype(np.float32).ravel()); me.update(); return o
