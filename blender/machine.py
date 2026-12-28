# machine.py - 28 Dec 2026: THE MACHINE THAT GIVES YOU WHAT YOU WILL NEED TOMORROW, and the things it gives: umbrella, band-aid, flashlights with beams, sunglasses.
#   import machine as MC;  M = MC.Machine(); M.place((0, 30, 0)); M.set(glow=1, eyes=1, flap=0, red=0)     its front looks to -y
#   F = MC.Torch(); F.aim(pos, target, k=1);  G = MC.Shades(); G.on(kid) / G.at(M4);  U = MC.Umbrella(); B = MC.Plaster()
import math, random; import numpy as np, bpy
from mathutils import Vector, Matrix
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import toon as TN, townsfolk as TF; from toon import loft, cloth, add_ink; from studio import mat, lin, light, empty; from cast import obj, cyl_mesh, sphere_mesh, rbox
D = bpy.data; PI = math.pi; FNT = '/root/.fonts/LuckiestGuy-Regular.ttf'; OUT = '/home/claude/p50/build/'
def fnt(z): return ImageFont.truetype(FNT, z)
def glow_mat(name, im, k=2.0, rough=.35):
    """a picture that shines; strength = node 'K'"""
    f = OUT + name + '.png'; im.save(f); m = D.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; t = nt.nodes.new('ShaderNodeTexImage'); t.image = D.images.load(f, check_existing=False); L = nt.links.new; L(t.outputs['Color'], b.inputs['Base Color']); L(t.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = k; b.inputs['Roughness'].default_value = rough; m['k'] = k; return m
def power(m, k): m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = m['k'] * k
def panel(name, w, h, m, parent, loc):
    me = D.meshes.new(name); me.from_pydata([(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(name='UVMap'); [setattr(uv.data[i], 'uv', q) for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; me.materials.append(m); o = D.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.parent = parent; o.location = loc; return o
def t_sign():
    im = Image.new('RGB', (1024, 320), '#ffe9b0'); d = ImageDraw.Draw(im); [d.rectangle((0, y, 1024, y + 1), fill=(255, 238 - y // 9, 184 - y // 5)) for y in range(320)]; d.rounded_rectangle((14, 14, 1010, 306), 40, outline='#d8382e', width=14); d.text((512, 166), 'TOMORROW', font=fnt(172), fill='#b81f1a', anchor='mm'); return im
def t_back():
    im = Image.new('RGB', (640, 800)); d = ImageDraw.Draw(im); [d.rectangle((0, y, 640, y + 1), fill=(255, 214 - y // 14, 132 - y // 10)) for y in range(800)]; return im
def t_box(i):
    c = ('#e4572e', '#2e6fa7', '#3aa59b', '#7b5ea7', '#f2a541', '#d8447f')[i % 6]; im = Image.new('RGB', (256, 256), c); d = ImageDraw.Draw(im); d.rounded_rectangle((10, 10, 246, 246), 26, outline='#fff1d0', width=9); d.text((128, 136), '?', font=fnt(196), fill='#fff6df', anchor='mm', stroke_width=9, stroke_fill='#2a1a24'); return im
def t_note(): im = Image.new('RGB', (900, 200), '#2a1713'); d = ImageDraw.Draw(im); d.text((450, 104), "WHAT YOU'LL NEED", font=fnt(92), fill='#ffd98c', anchor='mm'); return im
class Machine:
    def __init__(s):
        r = s.r = empty('machine', (0, -900, 0)); red = mat('#c92f27', .32, .55); dk = mat('#7d1914', .4); cr = mat('#ffe7bd', .4); st = mat('#8d93a3', .28, .7); bk = mat('#120d14', .7)
        rbox('mc_body', 1.95, 1.25, .35, 7.35, .22, red, r, e=11, ink=.034); rbox('mc_belly', 1.72, .10, .55, 3.25, .08, dk, r, loc=(0, -1.22, 0), e=11, ink=.022); rbox('mc_frame', 1.72, .10, 3.45, 6.95, .10, cr, r, loc=(0, -1.22, 0), e=11, ink=.024)
        for x in (-1.45, 1.45):
            for y in (-.8, .8): rbox('mc_foot', .26, .26, 0, .42, .05, st, r, loc=(x, y, 0), e=6, ink=.018)
        s.sign = glow_mat('mc_sign', t_sign(), 1.9); s.back = glow_mat('mc_back', t_back(), 1.05); s.note = glow_mat('mc_note', t_note(), 1.2); rbox('mc_top', 2.18, 1.05, 7.35, 8.95, .20, dk, r, e=11, ink=.034); panel('mc_sg', 3.9, 1.22, s.sign, r, (0, -1.075, 8.15)); panel('mc_nt', 2.7, .60, s.note, r, (0, -1.335, 2.92)); panel('mc_bk', 3.06, 3.16, s.back, r, (0, -1.335, 5.20))
        for j in range(3):
            rbox('mc_sh', 1.52, .20, -.05, .05, .02, cr, r, loc=(0, -1.46, 3.72 + j * 1.05), e=9, ink=.012)
            for i in range(3): k = j * 3 + i; m = glow_mat(f'mc_b{k}', t_box(k * 5 + j), .22); b = rbox('mc_bx', .33, .16, 0, .66, .04, mat(('#e4572e', '#2e6fa7', '#3aa59b', '#7b5ea7', '#f2a541', '#d8447f')[(k * 5 + j) % 6], .5), r, loc=((i - 1) * .98, -1.50, 3.78 + j * 1.05), e=9, ink=.014); panel('mc_bp', .62, .62, m, r, ((i - 1) * .98, -1.668, 4.11 + j * 1.05))
        s.eye = []
        for x in (-1.62, 1.62): m = D.materials.new('mc_eye'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (1, .55, .2, 1); b.inputs['Emission Color'].default_value = (1, .55, .2, 1); b.inputs['Emission Strength'].default_value = 4; o = obj('mc_ey', sphere_mesh(.56, 30), (x, -.62, 9.32), (0, 0, 0), r, m); add_ink(o, .022); s.eye.append(m); rbox('mc_ec', .66, .60, -.20, .10, .05, st, r, loc=(x, -.55, 9.0), e=2.2, ink=.016)
        # the mouth: a dark hole with a flap that has teeth like a smile
        rbox('mc_hole', 1.34, .05, .82, 2.36, .10, bk, r, loc=(0, -1.31, 0), e=9, ink=.014); f = s.fl = empty('mc_flap', (0, -1.40, 2.30), r); rbox('mc_fl', 1.26, .045, -1.36, 0, .06, st, f, e=9, ink=.018); [TF.plate('mc_tooth', [(x - .16, -1.36), (x + .16, -1.36), (x, -1.04)], -.05, cr, f, ink=.008, th=.03) for x in np.linspace(-1.0, 1.0, 7)]
        rbox('mc_coin', .30, .06, 3.02, 3.02, .02, st, r) if False else None; b = s.btn = obj('mc_btn', cyl_mesh(.20, .14, 26, .05), (1.52, -1.36, 2.92), (PI / 2, 0, 0), r, mat('#ffcf3a', .3)); add_ink(b, .014); s.front = light('AREA', (0, -900, 0), 0, (1.0, .74, .42), 3.4, name='mc_l'); s.front.parent = r; s.front.location = (0, -1.9, 5.2); s.front.rotation_euler = (math.radians(-80), 0, 0); s.front.visible_camera = False
        s.under = light('AREA', (0, 0, 0), 0, (1.0, .66, .34), 1.6, name='mc_u'); s.under.parent = r; s.under.location = (0, -1.55, 1.5); s.under.rotation_euler = (math.radians(70), 0, 0); s.under.visible_camera = False
    def place(s, loc, rz=0.0, tilt=0.0): s.r.location = loc; s.r.rotation_euler = (0, tilt, rz)
    def set(s, glow=1.0, eyes=1.0, flap=0.0, red=0.0, inner=0.0):
        for m in (s.sign, s.back, s.note): power(m, glow)
        for m in s.eye: b = m.node_tree.nodes['Principled BSDF']; c = (1, .55 * (1 - red) + .06 * red, .2 * (1 - red) + .04 * red, 1); b.inputs['Emission Color'].default_value = c; b.inputs['Base Color'].default_value = c; b.inputs['Emission Strength'].default_value = 1.35 * eyes
        s.fl.rotation_euler = (-1.15 * flap, 0, 0); s.front.data.energy = 420 * glow; s.front.data.color = (1.0, .74 - .5 * red, .42 - .34 * red); s.under.data.energy = 95 * inner
def beam_mat():
    m = D.materials.new('beam'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new; o = N('ShaderNodeOutputMaterial'); mx = N('ShaderNodeMixShader'); tr = N('ShaderNodeBsdfTransparent'); em = N('ShaderNodeEmission'); em.inputs['Color'].default_value = (1.0, .93, .74, 1); em.inputs['Strength'].default_value = 1.6; tc = N('ShaderNodeTexCoord'); sp = N('ShaderNodeSeparateXYZ'); L(tc.outputs['Generated'], sp.inputs[0])
    pw = N('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 1.7; iv = N('ShaderNodeMath'); iv.operation = 'SUBTRACT'; iv.inputs[0].default_value = 1.0; L(sp.outputs['Z'], iv.inputs[1]); L(iv.outputs[0], pw.inputs[0]); lw = N('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .5; fc = N('ShaderNodeMath'); fc.operation = 'SUBTRACT'; fc.inputs[0].default_value = 1.0; L(lw.outputs['Facing'], fc.inputs[1]); f2 = N('ShaderNodeMath'); f2.operation = 'POWER'; f2.inputs[1].default_value = 1.6; L(fc.outputs[0], f2.inputs[0])
    mu = N('ShaderNodeMath'); mu.operation = 'MULTIPLY'; L(pw.outputs[0], mu.inputs[0]); L(f2.outputs[0], mu.inputs[1]); at = N('ShaderNodeAttribute'); at.attribute_type = 'OBJECT'; at.attribute_name = 'k'; m2 = N('ShaderNodeMath'); m2.operation = 'MULTIPLY'; L(mu.outputs[0], m2.inputs[0]); L(at.outputs['Fac'], m2.inputs[1]); L(m2.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); L(mx.outputs[0], o.inputs[0]); return m
_B = {}
class Torch:
    """a flashlight; the beam is a soft cone, a real spot light only when wanted"""
    def __init__(s, col='#ffcf3a', L=26., spot=False):
        if 'm' not in _B: _B['m'] = beam_mat()
        r = s.r = empty('torch', (0, -900, 0)); b = mat(col, .35, .4); g = mat('#2b2f3d', .4); a = obj('to_b', cyl_mesh(.13, .72, 22, .03), (0, 0, -.36), (0, 0, 0), r, b); add_ink(a, .014); h = loft('to_h', [(-.06, .13, .13, 0), (.10, .22, .22, 0), (.30, .25, .25, 0)], g, r, n=24, e=2.0, ink=.014); le = D.materials.new('to_le'); le.use_nodes = True; q = le.node_tree.nodes['Principled BSDF']; q.inputs['Emission Color'].default_value = (1, .95, .8, 1); q.inputs['Base Color'].default_value = (1, .95, .8, 1); q.inputs['Emission Strength'].default_value = 0; s.le = q; obj('to_l', cyl_mesh(.215, .03, 24, .005), (0, 0, .30), (0, 0, 0), r, le)
        n = 28; V = [(.20 * math.cos(2 * PI * j / n), .20 * math.sin(2 * PI * j / n), 0) for j in range(n)] + [(L * .085 * math.cos(2 * PI * j / n), L * .085 * math.sin(2 * PI * j / n), L) for j in range(n)]; me = D.meshes.new('beam'); me.from_pydata(V, [], [(j, (j + 1) % n, n + (j + 1) % n, n + j) for j in range(n)]); [setattr(p, 'use_smooth', True) for p in me.polygons]; me.materials.append(_B['m']); s.b = D.objects.new('beam', me); bpy.context.scene.collection.objects.link(s.b); s.b.parent = r; s.b.location = (0, 0, .32); s.b['k'] = 0.0; s.b.visible_shadow = False; s.b.visible_diffuse = False; s.b.visible_glossy = False
        s.sp = light('SPOT', (0, 0, 0), 0, (1.0, .93, .76), .12, name='to_s') if spot else None
        if s.sp: s.sp.parent = r; s.sp.location = (0, 0, .4); s.sp.rotation_euler = (PI, 0, 0); s.sp.data.spot_size = .42; s.sp.data.spot_blend = .35
    def aim(s, p, to, k=1.0, e=9000, scale=1.0):
        d = (Vector(to) - Vector(p)).normalized(); s.r.location = p; s.r.rotation_mode = 'QUATERNION'; s.r.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d); s.r.scale = (scale,) * 3; s.b['k'] = float(k) * .85; s.b.update_tag(); s.b.hide_render = k < .01; s.le.inputs['Emission Strength'].default_value = 9 * k
        if s.sp: s.sp.data.energy = e * k
    def park(s): s.r.location = (0, -900, 0); (setattr(s.sp.data, 'energy', 0) if s.sp else None)
class Shades:
    def __init__(s):
        r = s.r = empty('shades', (0, -900, 0)); b = mat('#0d0b14', .08, .9)
        for x in (-1, 1): rbox('sg_l', .235, .045, -.16, .15, .10, b, r, loc=(x * .27, -.02, 0), e=4.5, ink=.014, rot=(0, x * -.05, 0)); TF.tube('sg_t', [(x * .49, .0, .06), (x * .60, .12, .06), (x * .66, .45, .05)], .028, b, r, ink=.008)
        rbox('sg_b', .09, .035, .02, .09, .02, b, r, loc=(0, -.02, 0), e=5, ink=.008); g = mat('#cfe6ff', .1, .9)
        for x in (-1, 1): TF.plate('sg_g', [(x * .27 - .12, .02), (x * .27 - .06, .09), (x * .27 + .02, .09), (x * .27 - .10, -.04)], -.075, g, r, ink=0, th=.004)
    def on(s, ch, k=1.0, lift=0.0): bpy.context.view_layer.update(); s.r.matrix_world = ch.neck.matrix_world @ Matrix.Translation((0, -.655, .695 + lift)) @ Matrix.Scale(1.12, 4)
    def at(s, M): s.r.matrix_world = M
    def park(s): s.r.matrix_world = Matrix.Translation((0, -900, 0))
class Umbrella:
    def __init__(s):
        r = s.r = empty('umb', (0, -900, 0)); c1, c2 = mat('#e4392f', .5), mat('#fff3df', .5); n = 8; k = 9
        for i in range(n):
            V = []; a0, a1 = 2 * PI * i / n, 2 * PI * (i + 1) / n
            for j in range(k):
                u = j / (k - 1)
                for q in range(5): a = a0 + (a1 - a0) * q / 4; rr = 2.35 * math.sin(u * 1.35) / math.sin(1.35); dr = .16 * math.sin(PI * q / 4) * u ** 2; V.append(((rr - dr) * math.cos(a), (rr - dr) * math.sin(a), 1.15 * (math.cos(u * 1.35) - math.cos(1.35)) / (1 - math.cos(1.35)) + .10 * math.sin(PI * q / 4) * u ** 3))
            F = [(j * 5 + q, j * 5 + q + 1, (j + 1) * 5 + q + 1, (j + 1) * 5 + q) for j in range(k - 1) for q in range(4)]; me = D.meshes.new('um_p'); me.from_pydata(V, [], F); [setattr(p, 'use_smooth', True) for p in me.polygons]; me.materials.append((c1, c2)[i % 2]); o = D.objects.new('um_p', me); bpy.context.scene.collection.objects.link(o); o.parent = r; sd = o.modifiers.new('t', 'SOLIDIFY'); sd.thickness = .03; add_ink(o, .016)
        st = mat('#8d93a3', .3, .6); TF.tube('um_s', [(0, 0, 1.35), (0, 0, -2.2)], .045, st, r, ink=.010); TF.tube('um_h', [(0, 0, -2.1), (0, 0, -2.6), (.06, 0, -2.78), (.20, 0, -2.84), (.34, 0, -2.76), (.38, 0, -2.6)], .075, mat('#7b4a2c', .5), r, ink=.012)
    def at(s, loc, rot=(0, 0, 0), k=1.0): s.r.location = loc; s.r.rotation_euler = rot; s.r.scale = (k,) * 3
    def park(s): s.r.location = (0, -900, 0)
class Plaster:
    def __init__(s): r = s.r = empty('plas', (0, -900, 0)); m = mat('#f2b48a', .6); w = mat('#fbe3cd', .6); rbox('pl_a', .36, .035, -.115, .115, .04, m, r, e=5, ink=.012); rbox('pl_b', .13, .02, -.105, .105, .01, w, r, loc=(0, -.03, 0), e=8, ink=0)
    def at(s, M): s.r.matrix_world = M
    def park(s): s.r.matrix_world = Matrix.Translation((0, -900, 0))
