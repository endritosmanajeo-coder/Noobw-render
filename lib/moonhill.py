# moonhill.py — "The Moon Has a Face": a hilltop village under a giant living moon (2026-12-20)
# Moon: emissive cratered sphere + camera-facing face decal (eyes open/close/wink/look, creepy grin), drawn with cairo, cached.
import math, random
from mathutils import Vector, Quaternion
import bpy
import cairocffi as cairo
import numpy as np
from studio import *
from mailtown import tri_prism, win_mat, set_windows

MOON_C = (0.96, 0.93, 0.80)

def moon_face_img(oL=1.0, oR=1.0, look=(0.0, 0.0), smile=0.0, glow=0.0, size=1024):
    """CREEPY moon face (original design): sunken dark sockets, bloodshot eyes with tiny pinprick pupils, heavy lids,
    porcelain cracks, slit nostrils, and a too-wide grin full of small teeth. smile 0 = long closed stitched lips."""
    s, c = surf(size, size); S = size / 512.0; c.scale(S, S)
    rnd = random.Random(13)
    def radial(cx, cy, rx, ry, col, a0, a1=0.0):
        c.save(); c.translate(cx, cy); c.scale(rx, ry); g = cairo.RadialGradient(0, 0, 0, 0, 0, 1)
        g.add_color_stop_rgba(0, *col, a0); g.add_color_stop_rgba(1, *col, a1); c.set_source(g); c.arc(0, 0, 1, 0, 6.283); c.fill(); c.restore()
    def crack(x, y, ang, L, w=2.2, depth=0):
        c.move_to(x, y); n = 5
        for k in range(n):
            ang += rnd.uniform(-0.5, 0.5); x += math.cos(ang) * L / n; y += math.sin(ang) * L / n; c.line_to(x, y)
            if depth < 1 and rnd.random() < 0.3: c.save(); crack(x, y, ang + rnd.choice((-1, 1)) * 0.9, L * 0.4, w * 0.7, depth + 1); c.restore(); c.move_to(x, y)
        c.set_source_rgba(0.16, 0.13, 0.12, 0.85); c.set_line_width(w); c.stroke()
    lx, ly = look[0] * 14, look[1] * 10
    # face volume: cheek hollows, temples, under-chin shadow
    radial(256, 300, 230, 230, (0.25, 0.22, 0.2), 0.0, 0.0)
    for x in (150, 362): radial(x, 330, 70, 90, (0.22, 0.19, 0.17), 0.7)
    radial(256, 120, 170, 60, (0.25, 0.22, 0.2), 0.25)
    for k in range(4): c.move_to(170, 105 + k * 14); c.curve_to(220, 96 + k * 14, 292, 96 + k * 14, 342, 105 + k * 14); c.set_source_rgba(0.3, 0.26, 0.22, 0.35); c.set_line_width(2.5); c.stroke()
    for (cx, o, sd) in ((176, oL, -1), (336, oR, 1)):
        cy = 205
        radial(cx, cy + 4, 92, 76, (0.04, 0.03, 0.03), 1.0, 0.0)                       # deep sunken socket
        radial(cx, cy + 4, 92, 76, (0.04, 0.03, 0.03), 1.0, 0.0)
        radial(cx, cy + 4, 66, 50, (0.01, 0.0, 0.01), 1.0, 0.85)
        if o > 0.04:
            c.save(); c.translate(cx, cy); c.scale(50, 33 * o); c.arc(0, 0, 1, 0, 6.283); c.restore(); c.save(); c.clip_preserve()
            c.set_source_rgb(0.86, 0.82, 0.70); c.fill()                                # yellowed sclera
            for k in range(9):                                                         # red veins
                a = rnd.uniform(0, 6.283); r0 = 50; x0, y0 = cx + math.cos(a) * r0, cy + math.sin(a) * 33
                c.move_to(x0, y0); c.curve_to(x0 - math.cos(a) * 14 + rnd.uniform(-6, 6), y0 - math.sin(a) * 10, cx + lx + math.cos(a) * 22, cy + ly + math.sin(a) * 14, cx + lx + math.cos(a) * 16, cy + ly + math.sin(a) * 10)
                c.set_source_rgba(0.62, 0.08, 0.08, 0.75); c.set_line_width(1.6); c.stroke()
            radial(cx, cy, 50, 33, (0.5, 0.12, 0.1), 0.0, 0.35)                         # red rim
            c.set_source_rgb(0.55, 0.6, 0.58); c.arc(cx + lx, cy + ly, 15, 0, 6.283); c.fill()   # small pale iris
            c.set_source_rgb(0.0, 0.0, 0.0); c.arc(cx + lx, cy + ly, 4.5, 0, 6.283); c.fill()    # pinprick pupil
            if glow > 0: radial(cx + lx, cy + ly, 14, 14, (1.0, 0.35, 0.2), 0.8 * glow)
            c.set_source_rgba(1, 1, 1, 0.9); c.arc(cx + lx - 5, cy + ly - 6, 2.6, 0, 6.283); c.fill()
            c.restore()
            c.save(); c.translate(cx, cy); c.scale(50, 33 * o); c.arc(0, 0, 1, math.pi * 1.02, math.pi * 1.98); c.restore()
            c.set_source_rgb(0.12, 0.09, 0.08); c.set_line_width(6); c.stroke()         # heavy upper lid
            c.save(); c.translate(cx, cy + 2); c.scale(54, 36 * o + 6); c.arc(0, 0, 1, math.pi * 0.1, math.pi * 0.9); c.restore()
            c.set_source_rgba(0.12, 0.09, 0.08, 0.7); c.set_line_width(3.5); c.stroke()
        else:
            c.move_to(cx - 52, cy); c.curve_to(cx - 20, cy + 16, cx + 20, cy + 16, cx + 52, cy); c.set_source_rgb(0.1, 0.08, 0.07); c.set_line_width(6); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
        for k in range(3):                                                             # eye bags
            c.move_to(cx - 40 + k * 4, cy + 48 + k * 11); c.curve_to(cx - 12, cy + 60 + k * 11, cx + 12, cy + 60 + k * 11, cx + 40 - k * 4, cy + 48 + k * 11)
            c.set_source_rgba(0.2, 0.16, 0.14, 0.5 - k * 0.12); c.set_line_width(2.5); c.stroke()
        crack(cx + sd * 40, cy + 30, math.pi / 2 + sd * 0.4, 70)                       # tear-like cracks under each eye
    # nose: two slit nostrils + shadow
    radial(256, 300, 40, 26, (0.15, 0.12, 0.1), 0.5)
    for x, a in ((240, 0.5), (272, -0.5)):
        c.save(); c.translate(x, 302); c.rotate(a); c.scale(5, 12); c.arc(0, 0, 1, 0, 6.283); c.restore(); c.set_source_rgb(0.05, 0.03, 0.03); c.fill()
    # mouth
    w = 120 + 95 * smile; y0 = 372 - 12 * smile; dep = 14 + 80 * smile
    if smile > 0.3:
        c.move_to(256 - w, y0 - 14 * smile); c.curve_to(256 - w * 0.55, y0 + dep * 0.2, 256 + w * 0.55, y0 + dep * 0.2, 256 + w, y0 - 14 * smile)
        c.curve_to(256 + w * 0.5, y0 + dep * 1.35, 256 - w * 0.5, y0 + dep * 1.35, 256 - w, y0 - 14 * smile); c.close_path()
        c.set_source_rgb(0.08, 0.01, 0.02); c.fill_preserve(); c.save(); c.clip()
        c.set_source_rgb(0.55, 0.16, 0.2); c.rectangle(0, y0 - 30, 512, dep * 0.32); c.fill()          # gums
        n = 18
        for i in range(n):                                                             # many small yellowed teeth, top + bottom
            u = (i + 0.5) / n; x = 256 - w * 0.95 + u * w * 1.9; tw = w * 1.9 / n - 1.5
            yt = y0 - 14 * smile + dep * 0.18 + abs(u - 0.5) * -16 * smile
            c.rectangle(x - tw / 2, yt, tw, 16 + 10 * smile * (1 - abs(u - 0.5))); c.set_source_rgb(0.9, 0.85, 0.66); c.fill()
            yb = y0 + dep * 1.0 - abs(u - 0.5) * 30
            c.rectangle(x - tw / 2, yb - 14, tw, 18); c.set_source_rgb(0.84, 0.78, 0.6); c.fill()
        c.restore()
        c.move_to(256 - w, y0 - 14 * smile); c.curve_to(256 - w * 0.5, y0 + dep * 1.35, 256 + w * 0.5, y0 + dep * 1.35, 256 + w, y0 - 14 * smile)
        c.set_source_rgb(0.1, 0.06, 0.05); c.set_line_width(4); c.stroke()
        for sd in (-1, 1): crack(256 + sd * w, y0 - 14 * smile, -math.pi / 2 - sd * 0.9 if sd > 0 else -math.pi / 2 + 0.9 - math.pi, 60, 2.4)   # mouth corners split up the cheeks
    else:
        c.move_to(256 - w, y0); c.curve_to(256 - w * 0.5, y0 + dep, 256 + w * 0.5, y0 + dep, 256 + w, y0)
        c.set_source_rgb(0.1, 0.07, 0.06); c.set_line_width(5); c.stroke()
        for i in range(13):                                                            # stitched lips
            u = (i + 0.5) / 13; x = 256 - w + u * 2 * w; yy = y0 + dep * (1 - (2 * u - 1) ** 2) * 0.75
            c.move_to(x - 2, yy - 9); c.line_to(x + 2, yy + 9); c.set_source_rgba(0.12, 0.08, 0.07, 0.85); c.set_line_width(2.6); c.stroke()
    for a, x, y in ((-2.2, 110, 150), (-0.9, 400, 140), (2.4, 120, 420), (0.7, 390, 430)): crack(x, y, a, 80, 2.0)
    return to_rgba(s)

class Moon:
    def __init__(s, R=70.0):
        s.R = R; s.root = empty('moon'); s.cache = {}; s.key = None
        m = D.materials.new('moon_m'); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; Lk = nt.links.new
        for n in list(N): N.remove(n)
        out = N.new('ShaderNodeOutputMaterial'); em = N.new('ShaderNodeEmission'); s.em = em
        nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.2; nz.inputs['Detail'].default_value = 6
        vr = N.new('ShaderNodeTexVoronoi'); vr.inputs['Scale'].default_value = 5.0
        cr = N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = 0.0; cr.color_ramp.elements[1].position = 0.18
        cr.color_ramp.elements[0].color = (0.42, 0.4, 0.34, 1); cr.color_ramp.elements[1].color = (1, 1, 1, 1)
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
        base = N.new('ShaderNodeValToRGB'); base.color_ramp.elements[0].color = (0.55, 0.52, 0.42, 1); base.color_ramp.elements[1].color = (0.9, 0.86, 0.68, 1)
        Lk(nz.outputs['Fac'], base.inputs['Fac']); Lk(vr.outputs['Distance'], cr.inputs['Fac'])
        Lk(base.outputs['Color'], mx.inputs[6]); Lk(cr.outputs['Color'], mx.inputs[7]); Lk(mx.outputs[2], em.inputs['Color'])
        em.inputs['Strength'].default_value = 2.2; Lk(em.outputs[0], out.inputs['Surface'])
        s.ball = obj('moon_ball', sphere_mesh(R, 48), (0, 0, 0), (0, 0, 0), s.root, m)
        s.fe = empty('moon_face', (0, 0, 0), s.root)
        im = bimg('moonface', moon_face_img(0, 0)); s.fm, s.ft = img_mat(im, 1.0, 2.2, name='moonface_m')
        s.face = obj('moon_face_q', quad_mesh(R * 1.75, R * 1.75), (0, 0, 0), (0, 0, 0), s.fe, s.fm)
        s.halo = obj('moon_halo', sphere_mesh(R * 1.22, 32), (0, 0, 0), (0, 0, 0), s.root, mat('#b8c8e0', 1.0, 0.0, emit=0.25, alpha=0.06))
        s.roll = 0.0; s.cloud_k = 1.0; s.drift = 0.0
        CM = cloud_mat(); s.clouds = []
        for i, (ox, oy, sx, sy) in enumerate(((-1.25, -0.55, 2.4, 0.55), (1.1, -0.2, 2.0, 0.42), (-0.2, 0.95, 2.6, 0.5), (0.9, -1.0, 1.8, 0.35))):
            c_ = obj(f'mcloud{i}', quad_mesh(R * sx, R * sy), (0, 0, 0), (0, 0, 0), None, CM); c_['o'] = (ox, oy); s.clouds.append(c_)
    def place(s, loc): s.root.location = loc
    def strength(s, e):
        s.em.inputs['Strength'].default_value = e; s.fm.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = e
    def aim(s, cam_pos):
        """face decal sits on the sphere surface facing the camera"""
        c = Vector(s.root.location); d = (Vector(cam_pos) - c).normalized()
        s.fe.location = d * (s.R * 1.005) / s.root.scale[0]
        q = d.to_track_quat('-Y', 'Z')
        if s.roll: q = q @ Quaternion((0, 1, 0), s.roll)
        s.fe.rotation_euler = q.to_euler()
        qc = d.to_track_quat('-Y', 'Z'); right = qc @ Vector((1, 0, 0)); up = qc @ Vector((0, 0, 1)); R = s.R * s.root.scale[0]
        for i, c_ in enumerate(s.clouds):                                  # wisps between the camera and the moon, drifting sideways
            ox, oy = c_['o']; xx = ((ox + s.drift * (0.6 + 0.25 * i) + 2.2) % 4.4) - 2.2
            c_.location = c + d * R * 1.35 + right * R * xx + up * R * oy; c_.rotation_euler = qc.to_euler(); c_.hide_render = s.cloud_k <= 0.01
        CLOUD_ALPHA[0].default_value = 0.75 * s.cloud_k
    def set(s, oL=1.0, oR=None, look=(0, 0), smile=0.0, glow=0.0):
        oR = oL if oR is None else oR
        k = (round(oL * 10) / 10, round(oR * 10) / 10, round(look[0] * 5) / 5, round(look[1] * 5) / 5, round(smile * 10) / 10, round(glow * 4) / 4)
        if k == s.key: return
        if k not in s.cache: s.cache[k] = bimg('mf%d' % len(s.cache), moon_face_img(*k[:2], k[2:4], k[4], k[5]))
        s.ft.image = s.cache[k]; s.key = k

CLOUD_ALPHA = [None]
def cloud_mat():
    """wispy cloud card: noise * soft elliptical falloff computed from UVs (no hard card edges)"""
    m = D.materials.new('mcloud_m'); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; Lk = nt.links.new
    b = N['Principled BSDF']; tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3.0; nz.inputs['Detail'].default_value = 8; nz.inputs['Roughness'].default_value = 0.62
    Lk(tc.outputs['UV'], nz.inputs['Vector'])
    sub = N.new('ShaderNodeVectorMath'); sub.operation = 'SUBTRACT'; sub.inputs[1].default_value = (0.5, 0.5, 0.0); Lk(tc.outputs['UV'], sub.inputs[0])
    ln = N.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; Lk(sub.outputs['Vector'], ln.inputs[0])
    mr = N.new('ShaderNodeMapRange'); mr.clamp = True; mr.inputs['From Min'].default_value = 0.12; mr.inputs['From Max'].default_value = 0.48; mr.inputs['To Min'].default_value = 1.0; mr.inputs['To Max'].default_value = 0.0
    Lk(ln.outputs['Value'], mr.inputs['Value'])
    cr = N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = 0.45; cr.color_ramp.elements[1].position = 0.72; Lk(nz.outputs['Fac'], cr.inputs['Fac'])
    mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; Lk(cr.outputs['Color'], mu.inputs[0]); Lk(mr.outputs['Result'], mu.inputs[1])
    mu2 = N.new('ShaderNodeMath'); mu2.operation = 'MULTIPLY'; mu2.inputs[1].default_value = 0.75; CLOUD_ALPHA[0] = mu2.inputs[1]; Lk(mu.outputs[0], mu2.inputs[0]); Lk(mu2.outputs[0], b.inputs['Alpha'])
    b.inputs['Base Color'].default_value = (0.05, 0.06, 0.09, 1); b.inputs['Emission Color'].default_value = (0.32, 0.36, 0.46, 1); b.inputs['Emission Strength'].default_value = 0.45; b.inputs['Roughness'].default_value = 1.0
    return m

def terrain(n=110, size=(1000, 1000), c=(0, 160)):
    """rolling dark hills around a flat village zone (|x|<30, -50<y<235)"""
    xs = np.linspace(c[0] - size[0] / 2, c[0] + size[0] / 2, n); ys = np.linspace(c[1] - size[1] / 2, c[1] + size[1] / 2, n); vs = []; fs = []
    for j, y in enumerate(ys):
        for i, x in enumerate(xs):
            dx = max(0.0, abs(x) - 30); dy = max(0.0, -50 - y, y - 235); d = math.hypot(dx, dy)
            k = min(1.0, d / 70.0); k = k * k * (3 - 2 * k)
            h = k * (9 + 7 * math.sin(x * 0.019 + 1.3) * math.cos(y * 0.015) + 4 * math.sin(x * 0.047 + y * 0.039)) + max(0.0, d - 120) * 0.16
            vs.append((x, y, h - 0.12))
    for j in range(n - 1):
        for i in range(n - 1): a = j * n + i; fs.append((a, a + 1, a + n + 1, a + n))
    me = D.meshes.new('terrain'); me.from_pydata(vs, [], fs); me.update()
    for p_ in me.polygons: p_.use_smooth = True
    return obj('terrain', me, (0, 0, 0), (0, 0, 0), None, noise_mat('#1c3530', '#2a4538', 0.05, 0.95, 'grass'))

def wire(name, p0, p1, sag=0.9, m=None, r=0.035, n=14):
    cu = D.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 1
    sp = cu.splines.new('POLY'); sp.points.add(n - 1); p0 = Vector(p0); p1 = Vector(p1)
    for k in range(n):
        u = k / (n - 1); q = p0.lerp(p1, u); q.z -= sag * 4 * u * (1 - u); sp.points[k].co = (q.x, q.y, q.z, 1)
    o = D.objects.new(name, cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(m); return o

def lolli_tree(name, x, y, sc, col, TK):
    obj(name + 't', cyl_mesh(0.35 * sc, 3.2 * sc, 8), (x, y, 1.6 * sc), (0, 0, 0), None, TK)
    obj(name + 'c', sphere_mesh(2.3, 18), (x, y, 3.2 * sc + 1.6 * sc), (0, 0, 0), None, mat(col, 0.85), scale=(sc, sc, sc * 1.05))

def clock_tower(x, y, W):
    ST = noise_mat('#6f6a7a', '#5d5868', 0.5, 0.9, 'towerstone'); RF = mat('#2b2340', 0.8)
    part('tw_b', (8, 8, 30), (x, y, 15), ST, None, bev=0.1); part('tw_t', (9.2, 9.2, 1.4), (x, y, 30.6), mat('#3b3550', 0.8), None, bev=0.1)
    obj('tw_r', cone_mesh(6.8, 0.2, 12, 4), (x, y, 37.3), (0, 0, math.pi / 4), None, RF)
    obj('tw_cf', cyl_mesh(2.6, 0.3, 32), (x, y - 4.05, 24), (math.pi / 2, 0, 0), None, mat('#ffe7a8', 0.5, emit=3.0))
    for L_, a_ in ((1.9, 0.6), (1.3, 2.2)): part('tw_h', (0.18, 0.12, L_), (x + math.sin(a_) * L_ / 2, y - 4.25, 24 + math.cos(a_) * L_ / 2), mat('#1a1410', 0.6), None, rot=(0, a_, 0), bev=0.02)
    for xx in (-2.2, 2.2): part('tw_w', (1.2, 0.2, 2.6), (x + xx, y - 4.05, 12), W['winmat'], None, bev=0.02)

def stars(n=1400, R=900, seed=7):
    r = np.random.default_rng(seed); vs, fs = [], []
    for i in range(n):
        u = r.uniform(0.05, 1.0); th = r.uniform(0, 6.283); z = u; rr = math.sqrt(1 - z * z)
        p = Vector((rr * math.cos(th), rr * math.sin(th), z)) * R; sz = r.uniform(0.6, 2.2)
        a = p.orthogonal().normalized() * sz; b = p.cross(a).normalized() * sz; k = len(vs)
        vs += [p - a - b, p + a - b, p + a + b, p - a + b]; fs.append((k, k + 1, k + 2, k + 3))
    me = D.meshes.new('stars'); me.from_pydata([tuple(v) for v in vs], [], fs); me.update()
    return obj('stars', me, (0, 0, 0), (0, 0, 0), None, mat('#ffffff', 1.0, 0.0, emit=6.0))

_SM = {}
def siding_mat(col):
    """painted wood siding: thin dark horizontal grooves + a little grain (Object coords, no UVs)"""
    if ('sid', col) in _SM: return _SM[('sid', col)]
    m = D.materials.new('siding'); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; Lk = nt.links.new; b = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); w = N.new('ShaderNodeTexWave'); w.wave_type = 'BANDS'; w.bands_direction = 'Z'; w.inputs['Scale'].default_value = 0.9; w.inputs['Distortion'].default_value = 0.0
    Lk(tc.outputs['Object'], w.inputs['Vector']); g = N.new('ShaderNodeMath'); g.operation = 'GREATER_THAN'; g.inputs[1].default_value = 0.93; Lk(w.outputs['Fac'], g.inputs[0])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (*lin(col), 1); mx.inputs[7].default_value = (*[v * 0.45 for v in lin(col)], 1)
    Lk(g.outputs[0], mx.inputs[0]); Lk(mx.outputs[2], b.inputs['Base Color']); bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.4; Lk(g.outputs[0], bp.inputs['Height']); Lk(bp.outputs['Normal'], b.inputs['Normal'])
    b.inputs['Roughness'].default_value = 0.8; _SM[('sid', col)] = m; return m
def shingle_mat(col):
    if ('shg', col) in _SM: return _SM[('shg', col)]
    m = D.materials.new('shingles'); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; Lk = nt.links.new; b = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); br = N.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = 1.6; br.inputs['Mortar Size'].default_value = 0.03; br.offset = 0.5
    br.inputs['Color1'].default_value = (*lin(col), 1); br.inputs['Color2'].default_value = (*[v * 0.75 for v in lin(col)], 1); br.inputs['Mortar'].default_value = (*[v * 0.35 for v in lin(col)], 1)
    Lk(tc.outputs['Object'], br.inputs['Vector']); Lk(br.outputs['Color'], b.inputs['Base Color'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.5; Lk(br.outputs['Fac'], bp.inputs['Height']); Lk(bp.outputs['Normal'], b.inputs['Normal'])
    b.inputs['Roughness'].default_value = 0.85; _SM[('shg', col)] = m; return m
def cobble_mat():
    m = D.materials.new('cobble'); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; Lk = nt.links.new; b = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); br = N.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = 0.9; br.inputs['Mortar Size'].default_value = 0.06; br.inputs['Mortar Smooth'].default_value = 0.6
    br.inputs['Color1'].default_value = (*lin('#55545c'), 1); br.inputs['Color2'].default_value = (*lin('#46454d'), 1); br.inputs['Mortar'].default_value = (*lin('#232227'), 1)
    Lk(tc.outputs['Object'], br.inputs['Vector']); Lk(br.outputs['Color'], b.inputs['Base Color'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.6; Lk(br.outputs['Fac'], bp.inputs['Height']); Lk(bp.outputs['Normal'], b.inputs['Normal'])
    b.inputs['Roughness'].default_value = 0.55; b.inputs['Specular IOR Level'].default_value = 0.4; return m

def house(name, x, y, yaw, wall, roof, trim='#3b2f2f', h=8.0, w=11.0, d=9.0, W=None):
    """small storybook house, facade at -y (local). Returns root; W[name+'_sh'] = list of shutter hinges (0 open .. 1 shut)."""
    r = empty(name, (x, y, 0), None, (0, 0, yaw)); WL = siding_mat(wall); RF = shingle_mat(roof); TR = mat(trim, 0.7)
    part(name + '_b', (w, d, h), (0, d / 2, h / 2), WL, r, bev=0.06)
    tri_prism(name + '_g', w + 0.3, 5.0, d, (0, d / 2, h), WL, r)
    for sg in (-1, 1):
        part(name + '_rf', (math.hypot(w / 2 + 1.0, 5.4), d + 1.8, 0.45), (sg * (w / 4 + 0.25), d / 2, h + 2.55), RF, r, rot=(0, sg * -math.atan2(5.4, w / 2 + 1.0), 0), bev=0.08)
    part(name + '_ch', (1.2, 1.2, 4.0), (w / 4, d * 0.6, h + 4.2), mat('#5b4a46', 0.9), r, bev=0.05)
    WM = W['winmat']; hinges = []
    for xx in (-w / 4, w / 4):
        zz = h * 0.62
        part(name + '_w', (2.2, 0.15, 2.4), (xx, -0.05, zz), WM, r, bev=0.02); part(name + '_wf', (2.6, 0.12, 2.8), (xx, 0.01, zz), TR, r, bev=0.03)
        for sd in (-1, 1):                                    # shutters hinge on the outer edges of the window
            hg = empty(name + '_hg', (xx + sd * 1.3, -0.2, zz), r); sh = mat(roof, 0.8)
            part(name + '_sh', (1.3, 0.15, 2.6), (-sd * 0.65, 0, 0), sh, hg, bev=0.03); hg['sd'] = sd; hinges.append(hg)
    obj(name + '_att', cyl_mesh(0.9, 0.2, 20), (0, -0.05, h + 1.8), (math.pi / 2, 0, 0), r, WM)
    part(name + '_dr', (2.4, 0.2, 4.6), (0, -0.06, 2.3), mat(trim, 0.6), r, bev=0.04)
    part(name + '_step', (3.4, 1.4, 0.3), (0, -0.7, 0.15), mat('#77736d', 0.9), r, bev=0.05)
    W[name + '_sh'] = hinges; return r

def shutters(W, name, k):
    for hg in W[name + '_sh']: hg.rotation_euler = (0, 0, -hg['sd'] * (1 - k) * 1.75)

def lamp_post(name, x, y, W):
    PO = mat('#22262b', 0.5, metal=0.6)
    obj(name + '_p', cyl_mesh(0.18, 6.5, 10), (x, y, 3.25), (0, 0, 0), None, PO)
    part(name + '_hd', (0.9, 0.9, 1.1), (x, y, 6.9), mat('#ffcf7a', 0.4, emit=5.0), None, bev=0.1)
    part(name + '_cap', (1.2, 1.2, 0.25), (x, y, 7.55), PO, None, bev=0.06)
    W.setdefault('lamps', []).append(light('POINT', (x, y, 6.4), 260, (1.0, 0.72, 0.42), 0.6, name=name + '_L'))

def build_moonhill(rng):
    W = {'winmat': win_mat()}
    W['ground'] = terrain()
    W['road'] = part('road', (10, 260, 0.12), (0, 100, 0.02), cobble_mat(), None, bev=0.02)
    part('curbL', (0.5, 260, 0.35), (-5.2, 100, 0.1), mat('#77736d', 0.9), None, bev=0.05); part('curbR', (0.5, 260, 0.35), (5.2, 100, 0.1), mat('#77736d', 0.9), None, bev=0.05)
    WALLS = ['#e8a0a8', '#a8d0e8', '#f2d48a', '#b8e0b0', '#d0b8e8', '#f0b890', '#9fd6cf', '#f4e3c1']
    ROOFS = ['#5a3d6b', '#2f4f6f', '#7a3b2e', '#3d5a3a', '#6b3a4a', '#4a3a2a']
    W['houses'] = []
    for i in range(9):
        y = 14 + i * 17
        for sd, nm in ((-1, 'L'), (1, 'R')):
            n = f'h{nm}{i}'; yy = y + rng.uniform(-2, 2); house(n, sd * 15.5, yy, -sd * math.pi / 2, rng.choice(WALLS), rng.choice(ROOFS), W=W); W['houses'].append(n)
            if i < 6:                                                    # white picket fence along the front garden, gap for the path
                for k in range(-6, 7):
                    if abs(k) < 2: continue
                    part('pk', (0.22, 0.12, 1.3 + 0.12 * (k % 2)), (sd * 11.2, yy + k * 0.72, 0.65), mat('#e9e4da', 0.8), None, bev=0.04)
                part('pkr', (0.12, 9.6, 0.14), (sd * 11.2, yy, 0.95), mat('#e9e4da', 0.8), None, bev=0.02)
                part('path', (6.0, 1.8, 0.06), (sd * 8.2, yy, 0.03), mat('#8c8780', 0.9), None, bev=0.02)
                part('mbx', (0.6, 0.9, 0.6), (sd * 10.4, yy + 2.6, 1.4), mat(rng.choice(('#c0392b', '#2c3e50', '#16a085')), 0.5), None, bev=0.12)
                obj('mbp', cyl_mesh(0.07, 1.2, 6), (sd * 10.4, yy + 2.6, 0.6), (0, 0, 0), None, mat('#3a3a3a', 0.6))
    # Noob's house at the top of the hill, facing the street (+y), with the little garden wall where he and Mia stand
    house('nh', 0, -16, math.pi, '#8fc3e8', '#2f3a5a', W=W); W['houses'].append('nh')
    for x in range(-9, 10, 2):
        if abs(x) < 2: continue
        part('gw', (2.0, 0.9, 1.3), (x, -2.0, 0.65), noise_mat('#8a8580', '#6f6a66', 0.9, 0.9, 'stone'), None, bev=0.12)
    for i, (x, y) in enumerate(((-6, 6), (6, 30), (-6, 56), (6, 82), (-6, 110))): lamp_post(f'lp{i}', x, y, W)
    # pines on the hills behind the houses
    PN = mat('#173326', 0.9); TK = mat('#3a2a1e', 0.9)
    for i in range(46):
        x = rng.choice((-1, 1)) * rng.uniform(26, 70); y = rng.uniform(-30, 190); sc = rng.uniform(0.8, 1.6)
        obj('pt', cyl_mesh(0.4 * sc, 3 * sc, 8), (x, y, 1.5 * sc), (0, 0, 0), None, TK)
        for k in range(3): obj('pc', cone_mesh(3.2 * sc * (1 - k * 0.25), 0.1, 4.2 * sc, 10), (x, y, 3 * sc + k * 2.6 * sc), (0, 0, rng.uniform(0, 3)), None, PN)
    TK = mat('#3a2a1e', 0.9)
    for i in range(34):                                                  # round 'lollipop' trees in moody colours
        sd = rng.choice((-1, 1)); x = sd * rng.uniform(27, 46); y = rng.uniform(-35, 200); sc = rng.uniform(0.9, 1.5)
        lolli_tree(f'lt{i}', x, y, sc, rng.choice(('#2e5e4e', '#3d4f7a', '#4e3d6b', '#2f4a3a', '#5a3d5e')), TK)
    for i, (x, y) in enumerate(((-9, -10), (9, -12), (-12, -24), (12, -26))): lolli_tree(f'ltn{i}', x, y, 1.2, '#3d4f7a', TK)
    PO = mat('#2a2420', 0.8); WR = mat('#0c0b0d', 0.6)                   # power poles + sagging wires: black lines across the moon
    for sd in (-1, 1):
        prev = None
        for k in range(10):
            x, y = sd * 8.6, 2 + k * 24
            obj('pole', cyl_mesh(0.22, 10, 8), (x, y, 5), (0, 0, 0), None, PO); part('xarm', (2.6, 0.22, 0.22), (x, y, 9.4), PO, None, bev=0.03)
            if prev is not None:
                for dx, dz in ((-1.1, 9.55), (1.1, 9.55), (0.0, 8.7)): wire('wire', (prev[0] + dx, prev[1], dz), (x + dx, y, dz), 0.9, WR)
            prev = (x, y)
    clock_tower(0, 244, W)
    MM = D.materials.new('mist_m'); MM.use_nodes = True; nt = MM.node_tree; bb = nt.nodes['Principled BSDF']; nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.06; nz.inputs['Detail'].default_value = 4
    tc = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'], nz.inputs['Vector']); cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = 0.42; cr.color_ramp.elements[1].position = 0.8
    mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = 0.32; W['mist_a'] = mu.inputs[1]
    nt.links.new(nz.outputs['Fac'], cr.inputs['Fac']); nt.links.new(cr.outputs['Color'], mu.inputs[0]); nt.links.new(mu.outputs[0], bb.inputs['Alpha'])
    bb.inputs['Base Color'].default_value = (0.5, 0.56, 0.7, 1); bb.inputs['Emission Color'].default_value = (0.42, 0.48, 0.62, 1); bb.inputs['Emission Strength'].default_value = 0.35; bb.inputs['Roughness'].default_value = 1
    W['mist'] = [obj('mist', quad_mesh(70, 300), (0, 110, z), (math.pi / 2, 0, 0), None, MM) for z in (0.9, 2.4)]
    BM = D.materials.new('beam_m'); BM.use_nodes = True; bb = BM.node_tree.nodes['Principled BSDF']; bb.inputs['Alpha'].default_value = 0.10
    bb.inputs['Base Color'].default_value = (0.7, 0.8, 1.0, 1); bb.inputs['Emission Color'].default_value = (0.7, 0.8, 1.0, 1); bb.inputs['Emission Strength'].default_value = 1.4
    W['beam'] = obj('moonbeam', cone_mesh(5.0, 13.0, 120, 32), (0, -900, 0), (0, 0, 0), None, BM)
    W['dust'] = [part('dust', (0.12, 0.12, 0.12), (0, -900, 0), mat('#d8e6ff', 0.5, emit=6.0), None, bev=0.0) for _ in range(50)]
    import wardrobe
    W['telescope'] = wardrobe.telescope('tscope', (-2.6, -2.6, 1.3), (-0.05, 1, 0.42))
    W['cats'] = [wardrobe.black_cat('cat1', (-15.5 - 4.0, 31.0, 13.0), -math.pi / 2 + 0.3, 1.1), wardrobe.black_cat('cat2', (0.0, -20.5, 13.1), math.pi / 2 + 0.4, 1.1)]
    W['puddle'] = obj('puddle', cyl_mesh(1.3, 0.02, 32), (3.4, 27, 0.1), (0, 0, 0.5), None, mat('#1a2030', 0.08, spec=0.8), scale=(1, 1.6, 1))
    SMK = D.materials.new('smoke_m'); SMK.use_nodes = True; nt = SMK.node_tree; bb = nt.nodes['Principled BSDF']; tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping'); W['smoke_map'] = mp; nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.5; nz.inputs['Detail'].default_value = 6
    nt.links.new(tc.outputs['UV'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], nz.inputs['Vector'])
    sub = nt.nodes.new('ShaderNodeVectorMath'); sub.operation = 'SUBTRACT'; sub.inputs[1].default_value = (0.5, 0.5, 0); nt.links.new(tc.outputs['UV'], sub.inputs[0])
    sx = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(sub.outputs['Vector'], sx.inputs[0]); ab = nt.nodes.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; nt.links.new(sx.outputs['X'], ab.inputs[0])
    edge = nt.nodes.new('ShaderNodeMapRange'); edge.clamp = True; edge.inputs['From Min'].default_value = 0.1; edge.inputs['From Max'].default_value = 0.45; edge.inputs['To Min'].default_value = 1; edge.inputs['To Max'].default_value = 0; nt.links.new(ab.outputs[0], edge.inputs['Value'])
    top = nt.nodes.new('ShaderNodeMapRange'); top.clamp = True; top.inputs['From Min'].default_value = 0.05; top.inputs['From Max'].default_value = 1.0; top.inputs['To Min'].default_value = 1; top.inputs['To Max'].default_value = 0; nt.links.new(sx.outputs['Y'], top.inputs['Value'])
    cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = 0.45; cr.color_ramp.elements[1].position = 0.75; nt.links.new(nz.outputs['Fac'], cr.inputs['Fac'])
    m1 = nt.nodes.new('ShaderNodeMath'); m1.operation = 'MULTIPLY'; nt.links.new(cr.outputs['Color'], m1.inputs[0]); nt.links.new(edge.outputs['Result'], m1.inputs[1])
    m2 = nt.nodes.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; nt.links.new(m1.outputs[0], m2.inputs[0]); nt.links.new(top.outputs['Result'], m2.inputs[1])
    m3 = nt.nodes.new('ShaderNodeMath'); m3.operation = 'MULTIPLY'; m3.inputs[1].default_value = 0.55; nt.links.new(m2.outputs[0], m3.inputs[0]); nt.links.new(m3.outputs[0], bb.inputs['Alpha'])
    bb.inputs['Base Color'].default_value = (0.4, 0.42, 0.5, 1); bb.inputs['Emission Color'].default_value = (0.3, 0.33, 0.42, 1); bb.inputs['Emission Strength'].default_value = 0.25; bb.inputs['Roughness'].default_value = 1
    W['smoke'] = []
    for hn in ('nh', 'hL0', 'hR0', 'hL1', 'hR1', 'hL2'):
        ch_ = [o for o in D.objects if o.name.startswith(hn + '_ch')]
        if not ch_: continue
        bpy.context.view_layer.update(); p_ = ch_[0].matrix_world.translation
        W['smoke'].append(obj('smoke', quad_mesh(4.0, 10.0), (p_.x, p_.y, p_.z + 6.8), (0, 0, 0), None, SMK))
    W['stars'] = stars()
    return W
