# studio.py — Noob W "Roblox animation" studio for Blender 5.3 (bpy), Cycles CPU, code-driven animation. 2026-12-13
import bpy, bmesh, math, random
import numpy as np, cairocffi as cairo
from mathutils import Vector, Euler, Quaternion
D = bpy.data
FPS = 24
APPLY = [None]

# ---------------- scene ----------------
def reset_scene(res=(432, 768), samples=8):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S = bpy.context.scene; S.render.engine = 'CYCLES'; c = S.cycles; c.device = 'CPU'
    for k, v in dict(samples=samples, use_adaptive_sampling=True, adaptive_threshold=0.06, use_denoising=True, denoiser='OPENIMAGEDENOISE',
                     max_bounces=4, diffuse_bounces=2, glossy_bounces=1, transmission_bounces=2, transparent_max_bounces=8, volume_bounces=0,
                     caustics_reflective=False, caustics_refractive=False, sample_clamp_indirect=4.0, blur_glossy=1.0, use_light_tree=True).items():
        try: setattr(c, k, v)
        except Exception: pass
    S.render.use_persistent_data = True; S.render.resolution_x, S.render.resolution_y = res; S.render.resolution_percentage = 100
    S.render.fps = FPS; S.view_settings.view_transform = 'Standard'
    try: S.view_settings.look = 'None'
    except Exception: pass
    S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 92
    bpy.app.handlers.frame_change_pre.clear(); bpy.app.handlers.frame_change_pre.append(lambda sc, *a: APPLY[0] and APPLY[0](sc.frame_current))
    return S

def sky_world(strength=0.55, elev=48, rot=215, ground='#9a9a90'):
    W = D.worlds.new('sky'); bpy.context.scene.world = W; W.use_nodes = True; nt = W.node_tree
    sk = nt.nodes.new('ShaderNodeTexSky')
    for k, v in dict(sun_disc=False, sun_elevation=math.radians(elev), sun_rotation=math.radians(rot), altitude=200.0, air_density=1.0, dust_density=1.5).items():
        try: setattr(sk, k, v)
        except Exception: pass
    bg = nt.nodes['Background']; nt.links.new(sk.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = strength
    # what the camera sees: a clean Roblox-blue gradient (lighting still comes from the physical sky)
    tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], sp.inputs[0])
    cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = 0.0; cr.color_ramp.elements[0].color = (*lin('#d6ecff'), 1)
    cr.color_ramp.elements[1].position = 0.45; cr.color_ramp.elements[1].color = (*lin('#3f8ee0'), 1); nt.links.new(sp.outputs['Z'], cr.inputs['Fac'])
    b2 = nt.nodes.new('ShaderNodeBackground'); nt.links.new(cr.outputs['Color'], b2.inputs['Color']); b2.inputs['Strength'].default_value = 1.0
    lp = nt.nodes.new('ShaderNodeLightPath'); mx = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0])
    nt.links.new(bg.outputs[0], mx.inputs[1]); nt.links.new(b2.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], nt.nodes['World Output'].inputs['Surface'])
    return W, bg

def sun(energy=3.4, elev=48, rot=215, color=(1.0, 0.95, 0.86), angle=2.5):
    L = D.lights.new('sun', 'SUN'); L.energy = energy; L.color = color; L.angle = math.radians(angle)
    o = D.objects.new('sun', L); bpy.context.scene.collection.objects.link(o)
    o.rotation_euler = (math.radians(90 - elev), 0, math.radians(rot)); return o

def light(kind, loc, energy, color=(1, 1, 1), size=1.0, rot=(0, 0, 0), name='L'):
    L = D.lights.new(name, kind); L.energy = energy; L.color = color
    if kind == 'AREA': L.size = size
    elif kind in ('POINT', 'SPOT'): L.shadow_soft_size = size
    o = D.objects.new(name, L); bpy.context.scene.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; return o

# ---------------- colour + materials ----------------
def lin(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)
def srgb01(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
_M = {}
def mat(hexc, rough=0.5, spec=0.3, emit=0.0, metal=0.0, alpha=1.0):
    key = (hexc, rough, spec, emit, metal, alpha)
    if key in _M: return _M[key]
    m = D.materials.new(f'm_{hexc}_{len(_M)}'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*lin(hexc), 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Specular IOR Level'].default_value = spec; b.inputs['Metallic'].default_value = metal; b.inputs['Alpha'].default_value = alpha
    if emit: b.inputs['Emission Color'].default_value = (*lin(hexc), 1); b.inputs['Emission Strength'].default_value = emit
    _M[key] = m; return m

def noise_mat(h1, h2, scale=0.35, rough=0.8, name='nm'):
    """two-tone noisy material (terrain grass, asphalt, wood)"""
    m = D.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; b = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    cr = N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (*lin(h1), 1); cr.color_ramp.elements[1].color = (*lin(h2), 1)
    cr.color_ramp.elements[0].position = 0.35; cr.color_ramp.elements[1].position = 0.65
    nt.links.new(nz.outputs['Fac'], cr.inputs['Fac']); nt.links.new(cr.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough
    b.inputs['Specular IOR Level'].default_value = 0.2; return m

# ---------------- meshes / objects ----------------
_MESH = {}
def box_mesh(sx, sy, sz, bev=0.06, seg=2):
    key = ('box', round(sx, 3), round(sy, 3), round(sz, 3), round(bev, 3), seg)
    if key in _MESH: return _MESH[key]
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co.x *= sx; v.co.y *= sy; v.co.z *= sz
    b = min(bev, 0.45 * min(sx, sy, sz))
    if b > 0.002 and seg > 0: bmesh.ops.bevel(bm, geom=list(bm.verts) + list(bm.edges), offset=b, segments=seg, profile=0.5, affect='EDGES')
    me = D.meshes.new('box'); bm.to_mesh(me); bm.free(); me.materials.append(None); _MESH[key] = me; return me

def quad_mesh(w, h):
    key = ('quad', round(w, 3), round(h, 3))
    if key in _MESH: return _MESH[key]
    me = D.meshes.new('quad'); me.from_pydata([(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]): uv.data[i].uv = c
    me.materials.append(None); _MESH[key] = me; return me

def ops_mesh(key, fn):
    """build a mesh once with bpy.ops (cylinders, tori, spheres), cache the mesh datablock"""
    if key in _MESH: return _MESH[key]
    fn(); o = bpy.context.object
    for md in list(o.modifiers):
        try: bpy.ops.object.modifier_apply(modifier=md.name)
        except Exception: pass
    me = o.data; D.objects.remove(o)
    if not me.materials: me.materials.append(None)
    _MESH[key] = me; return me

def cyl_mesh(r, h, seg=32, bev=0.0, smooth=True):
    def f():
        bpy.ops.mesh.primitive_cylinder_add(vertices=seg, radius=r, depth=h); o = bpy.context.object
        if bev: md = o.modifiers.new('b', 'BEVEL'); md.width = bev; md.segments = 5; md.limit_method = 'ANGLE'
        if smooth: bpy.ops.object.shade_smooth()
    return ops_mesh(('cyl', r, h, seg, bev, smooth), f)
def sphere_mesh(r, seg=24):
    def f(): bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=r); bpy.ops.object.shade_smooth()
    return ops_mesh(('sph', r, seg), f)
def torus_mesh(R, r):
    def f(): bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=64, minor_segments=12); bpy.ops.object.shade_smooth()
    return ops_mesh(('tor', R, r), f)
def cone_mesh(r1, r2, h, seg=4):
    def f(): bpy.ops.mesh.primitive_cone_add(vertices=seg, radius1=r1, radius2=r2, depth=h)
    return ops_mesh(('cone', r1, r2, h, seg), f)

def obj(name, me, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, m=None, scale=None):
    o = D.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if parent is not None: o.parent = parent
    o.location = loc; o.rotation_euler = rot
    if scale is not None: o.scale = scale
    if m is not None and len(o.material_slots):
        o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = m
    return o
def part(name, size, loc, m, parent=None, rot=(0, 0, 0), bev=0.06, seg=2): return obj(name, box_mesh(*size, bev, seg), loc, rot, parent, m)
def empty(name, loc=(0, 0, 0), parent=None, rot=(0, 0, 0)):
    e = D.objects.new(name, None); bpy.context.scene.collection.objects.link(e)
    if parent is not None: e.parent = parent
    e.location = loc; e.rotation_euler = rot; e.empty_display_size = 0.3; return e
FONT = []
def text(name, s, loc, size=1.0, m=None, parent=None, rot=(math.pi / 2, 0, 0), extrude=0.03, align='CENTER'):
    cu = D.curves.new(name, 'FONT'); cu.body = s; cu.align_x = align; cu.align_y = 'CENTER'; cu.size = size; cu.extrude = extrude
    if not FONT:
        try: FONT.append(D.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'))
        except Exception: FONT.append(None)
    if FONT[0]: cu.font = FONT[0]
    if m is not None: cu.materials.append(m)
    o = D.objects.new(name, cu); bpy.context.scene.collection.objects.link(o)
    if parent is not None: o.parent = parent
    o.location = loc; o.rotation_euler = rot; return o

# ---------------- images (cairo -> blender) ----------------
def surf(w, h): s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); return s, cairo.Context(s)
def to_rgba(s):
    w, h = s.get_width(), s.get_height(); s.flush()
    a = np.frombuffer(s.get_data(), np.uint8).reshape(h, s.get_stride() // 4, 4)[:, :w].astype(np.float32) / 255
    al = a[..., 3:4]; rgb = a[..., [2, 1, 0]] / np.maximum(al, 1e-6); rgb[al[..., 0] == 0] = 0
    return np.concatenate([np.clip(rgb, 0, 1), al], -1)[::-1]
def bimg(name, arr):
    h, w = arr.shape[:2]; im = D.images.new(name, w, h, alpha=True); im.pixels.foreach_set(np.ascontiguousarray(arr, np.float32).ravel()); im.update(); return im
def img_mat(im, rough=0.5, emit=0.0, alpha=True, name='img'):
    m = D.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    if alpha: nt.links.new(t.outputs['Alpha'], b.inputs['Alpha'])
    b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = 0.25
    if emit: nt.links.new(t.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = emit
    return m, t
def img_plane(name, im, w, h, loc, rot=(0, 0, 0), parent=None, rough=0.5, emit=0.0):
    m, t = img_mat(im, rough, emit, name='im_' + name); o = obj(name, quad_mesh(w, h), loc, rot, parent, m); o['tex'] = t.name; return o, t

# ---------------- faces ----------------
K = (0.07, 0.07, 0.08)
FACE = {  # eyes, brows, mouth, extras
 'smile': ('normal', None, 'smile', ()), 'grin': ('normal', None, 'grin', ()), 'happy': ('closed_happy', None, 'grin', ('blush',)),
 'worried': ('normal', 'worried', 'wavy', ()), 'scared': ('big', 'worried', 'o_small', ()), 'shocked': ('big', 'up', 'o_big', ()),
 'angry': ('normal', 'angry', 'frown', ()), 'sad': ('normal', 'worried', 'frown', ()), 'smug': ('half', 'raised', 'smirk', ()),
 'cool': ('shades', None, 'smirk', ()), 'sparkle': ('star', None, 'grin', ('blush',)), 'lily': ('lashes', None, 'smile', ('blush',)),
 'lily_scared': ('lashes_big', 'worried', 'o_small', ('blush',)), 'freckles': ('normal', None, 'toothy', ('freckles',)),
 'grandpa': ('small', 'bushy', 'smile_small', ('moustache_w', 'wrinkles')), 'grandpa_worried': ('small', 'bushy_worried', 'frown_small', ('moustache_w', 'wrinkles')),
 'mayor': ('normal', 'raised2', 'grin', ('moustache',)), 'blank': (None, None, None, ()), 'sleep': ('closed', None, 'line', ()),
 'stare': ('whites', None, 'line', ()), 'widegrin': ('whites', None, 'wide', ()), 'determined': ('normal', 'angry', 'line', ()),
 'kid1': ('normal', None, 'smile', ('freckles',)), 'kid2': ('lashes', None, 'grin', ()), 'kid3': ('normal', 'raised2', 'smile', ()),
}
def _ell(c, x, y, rx, ry, col=K, a=1.0):
    c.save(); c.translate(x, y); c.scale(rx, ry); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.set_source_rgba(*col, a); c.fill()
def _stroke(c, w, col=K): c.set_line_width(w); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_source_rgb(*col); c.stroke()
def _arc(c, x, y, r, a0, a1, w=15, col=K): c.new_sub_path(); c.arc(x, y, r, math.radians(a0), math.radians(a1)); _stroke(c, w, col)
def _ln(c, pts, w=14, col=K):
    c.move_to(*pts[0])
    for p in pts[1:]: c.line_to(*p)
    _stroke(c, w, col)
def _mouth_shape(c, m, cx=256, cy=350):
    R = (0.55, 0.12, 0.14); T = (1, 1, 1)
    if m in ('X', 'A'): _ln(c, [(cx - 38, cy), (cx + 38, cy)], 13); return
    dims = {'B': (36, 13), 'C': (46, 26), 'D': (54, 44), 'E': (30, 36), 'F': (17, 19)}[m]
    _ell(c, cx, cy + 4, *dims)
    if m in ('C', 'D', 'E'): _ell(c, cx, cy + 4 + dims[1] * 0.45, dims[0] * 0.55, dims[1] * 0.38, R)
    if m in ('C', 'D'):
        c.save(); c.translate(cx, cy + 4); c.scale(dims[0], dims[1]); c.arc(0, 0, 0.92, math.pi * 1.12, math.pi * 1.88); c.restore(); c.set_source_rgb(*T)
        c.rectangle(cx - dims[0] * 0.7, cy + 4 - dims[1] * 0.98, dims[0] * 1.4, dims[1] * 0.34); c.save(); c.clip(); c.restore()
        _ell(c, cx, cy + 4 - dims[1] * 0.72, dims[0] * 0.62, dims[1] * 0.22, T)
def draw_face(c, kind, mouth=None):
    eyes, brows, mo, ex = FACE.get(kind, FACE['smile'])
    if 'blush' in ex:
        for x in (150, 362): _ell(c, x, 300, 42, 22, (1.0, 0.45, 0.55), 0.55)
    if 'freckles' in ex:
        for x0 in (150, 362):
            for dx, dy in ((-18, -6), (4, 6), (22, -8), (-4, 16), (14, 22)): _ell(c, x0 + dx, 298 + dy, 6, 6, (0.62, 0.33, 0.12))
    if 'wrinkles' in ex:
        for s, x in ((-1, 140), (1, 372)): _ln(c, [(x, 200), (x + s * 26, 192)], 6); _ln(c, [(x, 222), (x + s * 26, 228)], 6)
    for s, x in ((-1, 190), (1, 322)):
        if eyes == 'normal': _ell(c, x, 212, 24, 42)
        elif eyes == 'small': _ell(c, x, 220, 17, 26)
        elif eyes in ('big', 'lashes_big'): _ell(c, x, 212, 31, 52); _ell(c, x - 9, 192, 11, 13, (1, 1, 1))
        elif eyes == 'star':
            _ell(c, x, 212, 33, 52); _ell(c, x - 10, 190, 14, 16, (1, 1, 1)); _ell(c, x + 12, 236, 7, 8, (1, 1, 1))
            c.move_to(x + 23, 172); c.line_to(x + 14, 160); c.line_to(x + 5, 172); c.line_to(x + 14, 184); c.close_path(); c.set_source_rgb(1, 1, 1); c.fill()
        elif eyes == 'half':
            _ell(c, x, 222, 26, 30); c.set_operator(cairo.OPERATOR_CLEAR); c.rectangle(x - 40, 170, 80, 48); c.fill(); c.set_operator(cairo.OPERATOR_OVER); _ln(c, [(x - 30, 218), (x + 30, 218)], 9)
        elif eyes == 'closed_happy': _arc(c, x, 232, 28, 200, 340, 15)
        elif eyes == 'closed': _arc(c, x, 205, 26, 25, 155, 13)
        elif eyes == 'whites': _ell(c, x, 212, 38, 34, (1, 1, 1)); c.save(); c.translate(x, 212); c.scale(38, 34); c.arc(0, 0, 1, 0, 6.3); c.restore(); _stroke(c, 7); _ell(c, x, 214, 8, 8)
        elif eyes == 'shades': pass
        if eyes in ('lashes', 'lashes_big'):
            if eyes == 'lashes': _ell(c, x, 212, 24, 42)
            ox = x + s * 18
            for k in range(3): _ln(c, [(ox + s * k * 6, 182 + k * 6), (ox + s * (20 + k * 6), 168 + k * 8)], 7)
    if eyes == 'shades':
        for x in (190, 322):
            c.move_to(x - 62, 178); c.line_to(x + 58, 178); c.line_to(x + 48, 238); c.curve_to(x + 30, 262, x - 40, 262, x - 56, 236); c.close_path(); c.set_source_rgb(*K); c.fill()
            _ln(c, [(x - 40, 196), (x - 20, 196)], 7, (1, 1, 1))
        _ln(c, [(250, 186), (262, 186)], 12)
    if brows == 'worried': _ln(c, [(160, 152), (214, 134)], 10); _ln(c, [(298, 134), (352, 152)], 10)
    elif brows == 'angry': _ln(c, [(160, 130), (218, 160)], 12); _ln(c, [(294, 160), (352, 130)], 12)
    elif brows == 'raised': _ln(c, [(296, 140), (352, 128)], 10)
    elif brows == 'raised2': _ln(c, [(165, 140), (215, 132)], 9); _ln(c, [(297, 132), (347, 140)], 9)
    elif brows == 'up': _ln(c, [(165, 128), (215, 118)], 9); _ln(c, [(297, 118), (347, 128)], 9)
    elif brows in ('bushy', 'bushy_worried'):
        w = (0.92, 0.92, 0.9); d = 14 if brows == 'bushy_worried' else 0
        _ln(c, [(158, 172 - 0), (220, 166 - d)], 20, w); _ln(c, [(292, 166 - d), (354, 172)], 20, w)
    if 'moustache' in ex or 'moustache_w' in ex:
        col = (0.95, 0.95, 0.93) if 'moustache_w' in ex else K
        for s in (-1, 1):
            c.move_to(256, 300); c.curve_to(256 + s * 30, 282, 256 + s * 78, 290, 256 + s * 86, 318); c.curve_to(256 + s * 60, 312, 256 + s * 30, 318, 256, 314); c.close_path()
            c.set_source_rgb(*col); c.fill_preserve(); c.set_source_rgb(*K); c.set_line_width(4); c.stroke()
    if mouth is not None: _mouth_shape(c, mouth, cy=352 if not ('moustache' in ex or 'moustache_w' in ex) else 356); return
    if mo == 'smile': _arc(c, 256, 236, 122, 38, 142, 15)
    elif mo == 'smile_small': _arc(c, 256, 280, 74, 45, 135, 12)
    elif mo == 'grin':
        c.move_to(166, 318); c.curve_to(196, 420, 316, 420, 346, 318); c.close_path(); c.set_source_rgb(*K); c.fill()
        c.move_to(180, 324); c.line_to(332, 324); c.line_to(322, 346); c.line_to(190, 346); c.close_path(); c.set_source_rgb(1, 1, 1); c.fill()
    elif mo == 'toothy':
        c.move_to(170, 320); c.curve_to(200, 410, 312, 410, 342, 320); c.close_path(); c.set_source_rgb(*K); c.fill()
        c.rectangle(232, 322, 22, 26); c.rectangle(258, 322, 22, 26); c.set_source_rgb(1, 1, 1); c.fill()
    elif mo == 'wavy': _ln(c, [(214, 360), (234, 350), (256, 360), (278, 350), (298, 360)], 10)
    elif mo == 'o_small': _ell(c, 256, 360, 26, 22)
    elif mo == 'o_big': _ell(c, 256, 368, 32, 46); _ell(c, 256, 388, 18, 14, (0.55, 0.12, 0.14))
    elif mo == 'frown': _arc(c, 256, 440, 96, 235, 305, 12)
    elif mo == 'frown_small': _arc(c, 256, 410, 60, 240, 300, 11)
    elif mo == 'smirk': _arc(c, 230, 260, 96, 30, 95, 13)
    elif mo == 'line': _ln(c, [(222, 352), (290, 352)], 10)
    elif mo == 'wide':
        c.move_to(120, 310); c.curve_to(170, 420, 342, 420, 392, 310); c.curve_to(330, 360, 182, 360, 120, 310); c.close_path(); c.set_source_rgb(*K); c.fill()
        for i in range(9): x = 150 + i * 26; c.move_to(x, 330 + (abs(i - 4) * -3)); c.line_to(x + 12, 352); c.line_to(x + 24, 330 + (abs(i - 4) * -3)); c.set_source_rgb(1, 1, 1); c.fill()

_FIMG = {}
def face_img(kind, mouth=None):
    key = (kind, mouth)
    if key not in _FIMG:
        s, c = surf(512, 512)
        if kind != 'blank': draw_face(c, kind, mouth)
        _FIMG[key] = bimg(f'f_{kind}_{mouth}', to_rgba(s))
    return _FIMG[key]

def patch_rgba(kind, size=256, bg='#f5cd30', mouth=None):
    """a peeled-off face sticker: rounded skin patch + features"""
    s, c = surf(size, size); k = size / 512; c.scale(k, k)
    r = 110; x0, y0, x1, y1 = 40, 60, 472, 452
    c.new_sub_path(); c.arc(x1 - r, y0 + r, r, -math.pi / 2, 0); c.arc(x1 - r, y1 - r, r, 0, math.pi / 2); c.arc(x0 + r, y1 - r, r, math.pi / 2, math.pi); c.arc(x0 + r, y0 + r, r, math.pi, 1.5 * math.pi); c.close_path()
    c.set_source_rgb(*srgb01(bg)); c.fill_preserve(); c.set_source_rgba(0, 0, 0, 0.25); c.set_line_width(10); c.stroke()
    c.translate(0, 0); draw_face(c, kind, mouth); return to_rgba(s)
_PIMG = {}
def patch_img(kind, bg='#f5cd30', mouth=None):
    key = (kind, bg, mouth)
    if key not in _PIMG: _PIMG[key] = bimg(f'p_{kind}_{mouth}', patch_rgba(kind, 512, bg, mouth))
    return _PIMG[key]

def atlas_pair(kinds, bgs, n=4, cell=256):
    """open-eyes atlas + same faces with closed eyes, n x n cells"""
    out = []
    for closed in (False, True):
        A = np.zeros((n * cell, n * cell, 4), np.float32)
        for i in range(n * n):
            kd = kinds[i % len(kinds)]; bg = bgs[i % len(bgs)]
            if closed: FACE['_tmp'] = ('closed',) + FACE[kd][1:]; kd2 = '_tmp'
            else: kd2 = kd
            p = patch_rgba(kd2, cell, bg); col, row = i % n, i // n
            A[row * cell:(row + 1) * cell, col * cell:(col + 1) * cell] = p
        out.append(bimg('atlas_' + ('c' if closed else 'o'), A))
    return out

# ---------------- characters ----------------
HEAD_R = 0.62
class Char:
    def __init__(s, name, spec):
        s.name = name; s.spec = spec; sk = spec.get('skin', '#f5cd30')
        SK = mat(sk, 0.42); SH = mat(spec.get('shirt', '#0d69ac'), 0.6, 0.2); PA = mat(spec.get('pants', '#4b974b'), 0.62, 0.2)
        AR = SH if spec.get('arms') == 'shirt' else SK
        s.root = empty(name); s.body = empty(name + '_body', (0, 0, 2), s.root)
        s.torso = part(name + '_torso', (2, 1, 2), (0, 0, 1), SH, s.body, bev=0.05)
        if spec.get('stripe'): part(name + '_stripe', (2.02, 1.02, 0.36), (0, 0, 1.25), mat(spec['stripe'], 0.6, 0.2), s.body, bev=0.03)
        if spec.get('tie'): part(name + '_tie', (0.28, 0.06, 1.2), (0, -0.52, 1.25), mat(spec['tie'], 0.5), s.body, bev=0.02)
        if spec.get('logo'): text(name + '_logo', spec['logo'], (0, -0.515, 1.0), 1.0, mat('#f2f3f3', 0.4), s.body, extrude=0.01)
        s.sh = {}; s.hip = {}
        for side, x in (('L', -1.5), ('R', 1.5)):
            j = empty(f'{name}_sh{side}', (x, 0, 1.75), s.body); part(f'{name}_arm{side}', (1, 1, 2), (0, 0, -0.75), AR, j, bev=0.05)
            if spec.get('sleeves'): part(f'{name}_slv{side}', (1.03, 1.03, 0.7), (0, 0, 0.05), SH, j, bev=0.04)
            s.sh[side] = j
            h = empty(f'{name}_hip{side}', (x / 3, 0, 0), s.body); part(f'{name}_leg{side}', (1, 1, 2), (0, 0, -1.0), PA, h, bev=0.05); s.hip[side] = h
        s.neck = empty(name + '_neck', (0, 0, 2.0), s.body)
        s.hmat, s.ftex = head_mat(sk, name)
        s.head = obj(name + '_head', cyl_mesh(HEAD_R, 1.2, 48, 0.22), (0, 0, 0.62), (0, 0, 0), s.neck, s.hmat)
        hair(s, spec)
        if INK_ON[0]:
            for o in list(D.objects):
                if o.type == 'MESH' and o.name.startswith(name + '_') and '_gl' not in o.name: add_ink(o)
        s.cur = None; s.face(spec.get('face', 'smile')); CHARS.append(s)
    def face(s, kind, mouth=None):
        if (kind, mouth) != s.cur: s.ftex.image = face_img(kind, mouth); s.cur = (kind, mouth)
    def place(s, x, y, z=0.0, yaw=0.0, scale=1.0): s.root.location = (x, y, z); s.root.rotation_euler = (0, 0, yaw); s.root.scale = (scale,) * 3
    def pose(s, aL=0.0, aR=0.0, lL=0.0, lR=0.0, sL=0.0, sR=0.0, yaw=0.0, up=0.0, tilt=0.0, lean=0.0, bob=0.0, twist=0.0, side=0.0):
        """aL/aR arm forward swing (rad), sL/sR arm raise sideways, lL/lR legs forward, head yaw/up/tilt, body lean forward, bob up"""
        s.sh['L'].rotation_euler = (-aL, sL, 0); s.sh['R'].rotation_euler = (-aR, -sR, 0)
        s.hip['L'].rotation_euler = (-lL, 0, 0); s.hip['R'].rotation_euler = (-lR, 0, 0)
        s.neck.rotation_euler = (-up, tilt, yaw); s.body.rotation_euler = (lean, side, twist); s.body.location = (0, 0, 2 + bob)
    def walk(s, phase, amp=0.55, arms=0.85, lean=0.03, bob=0.1, **kw):
        w = math.sin(phase); s.pose(aL=-w * amp * arms, aR=w * amp * arms, lL=w * amp, lR=-w * amp, lean=lean, bob=abs(math.cos(phase)) * bob, **kw)
    def run(s, phase, amp=0.95, **kw):
        kw.setdefault('lean', 0.22); kw.setdefault('bob', 0.25); s.walk(phase, amp, 1.15, **kw)
    def look_at(s, tgt):
        d = Vector(tgt) - s.root.matrix_world.translation; return math.atan2(d.x, -d.y)
CHARS = []
INK_ON = [True]; _INK = []
def ink_mat():
    if _INK: return _INK[0]
    m = D.materials.new('ink'); m.use_nodes = True; nt = m.node_tree; N = nt.nodes
    for n in list(N):
        if n.type != 'OUTPUT_MATERIAL': N.remove(n)
    g = N.new('ShaderNodeNewGeometry'); lp = N.new('ShaderNodeLightPath'); tr = N.new('ShaderNodeBsdfTransparent'); em = N.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = (0.015, 0.015, 0.02, 1); em.inputs['Strength'].default_value = 1.0
    inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; nt.links.new(g.outputs['Backfacing'], inv.inputs[1])
    mul = N.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; nt.links.new(lp.outputs['Is Camera Ray'], mul.inputs[0]); nt.links.new(inv.outputs[0], mul.inputs[1])
    mx = N.new('ShaderNodeMixShader'); nt.links.new(mul.outputs[0], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], N['Material Output'].inputs['Surface']); _INK.append(m); return m
def add_ink(o, thick=0.03):
    me = o.data
    while len(me.materials) < 2: me.materials.append(None)
    o.material_slots[1].link = 'OBJECT'; o.material_slots[1].material = ink_mat()
    md = o.modifiers.new('ink', 'SOLIDIFY'); md.thickness = thick; md.offset = 1.0; md.use_flip_normals = True; md.material_offset = 1; md.use_even_offset = True
def park_all():
    for c in CHARS: c.place(0, 0, -900); c.pose()

def head_mat(skin, name):
    m = D.materials.new('head_' + name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; Lk = nt.links.new
    b1 = N['Principled BSDF']; b1.inputs['Base Color'].default_value = (*lin(skin), 1); b1.inputs['Roughness'].default_value = 0.42; b1.inputs['Specular IOR Level'].default_value = 0.3
    b2 = N.new('ShaderNodeBsdfPrincipled'); b2.inputs['Roughness'].default_value = 0.4; b2.inputs['Specular IOR Level'].default_value = 0.3
    tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); Lk(tc.outputs['Object'], sp.inputs[0])
    ny = N.new('ShaderNodeMath'); ny.operation = 'MULTIPLY'; ny.inputs[1].default_value = -1.0; Lk(sp.outputs['Y'], ny.inputs[0])
    at = N.new('ShaderNodeMath'); at.operation = 'ARCTAN2'; Lk(sp.outputs['X'], at.inputs[0]); Lk(ny.outputs[0], at.inputs[1])
    u = N.new('ShaderNodeMath'); u.operation = 'MULTIPLY_ADD'; u.inputs[1].default_value = 1 / 1.7; u.inputs[2].default_value = 0.5; Lk(at.outputs[0], u.inputs[0])
    v = N.new('ShaderNodeMath'); v.operation = 'MULTIPLY_ADD'; v.inputs[1].default_value = 1 / 1.05; v.inputs[2].default_value = 0.53; Lk(sp.outputs['Z'], v.inputs[0])
    cb = N.new('ShaderNodeCombineXYZ'); Lk(u.outputs[0], cb.inputs['X']); Lk(v.outputs[0], cb.inputs['Y'])
    t = N.new('ShaderNodeTexImage'); t.extension = 'CLIP'; Lk(cb.outputs[0], t.inputs['Vector']); Lk(t.outputs['Color'], b2.inputs['Base Color'])
    mx = N.new('ShaderNodeMixShader'); Lk(t.outputs['Alpha'], mx.inputs[0]); Lk(b1.outputs[0], mx.inputs[1]); Lk(b2.outputs[0], mx.inputs[2])
    Lk(mx.outputs[0], N['Material Output'].inputs['Surface']); return m, t

def hair(s, spec):
    h = spec.get('hair'); hc = mat(spec.get('hairc', '#5a3a22'), 0.55, 0.25); N = s.neck; n = s.name
    if h in ('short', 'pigtails', 'long', 'bun', 'spiky'):
        part(n + '_hcap', (1.36, 1.36, 0.42), (0, 0.04, 1.2), hc, N, bev=0.18, seg=3)
        part(n + '_hback', (1.36, 0.42, 1.0), (0, 0.5, 0.75), hc, N, bev=0.15, seg=3)
        part(n + '_hfr', (1.2, 0.3, 0.24), (0, -0.52, 1.08), hc, N, bev=0.1)
    if h == 'pigtails':
        for x in (-0.78, 0.78):
            part(n + '_pt', (0.34, 0.34, 0.8), (x, 0.25, 0.75), hc, N, rot=(0, 0.35 if x > 0 else -0.35, 0), bev=0.14)
        part(n + '_bow', (0.5, 0.18, 0.28), (0.45, -0.25, 1.38), mat(spec.get('bow', '#ff4f9a'), 0.45), N, bev=0.06)
    if h == 'long': part(n + '_hl', (1.4, 0.4, 1.6), (0, 0.48, 0.25), hc, N, bev=0.15)
    if h == 'bun': obj(n + '_bun', sphere_mesh(0.36), (0, 0.25, 1.48), (0, 0, 0), N, hc)
    if h == 'spiky':
        for i in range(5): obj(n + '_sp', cone_mesh(0.3, 0, 0.6, 4), (-0.5 + i * 0.25, 0.1, 1.5), (0.3 * (i % 2), 0, 0), N, hc)
    if h == 'cap':
        cc = mat(spec.get('capc', '#d62828'), 0.5)
        part(n + '_cap', (1.36, 1.36, 0.5), (0, 0.02, 1.22), cc, N, bev=0.2, seg=3); part(n + '_brim', (1.1, 0.75, 0.08), (0, -0.85, 1.05), cc, N, bev=0.03)
    if h == 'tophat':
        hm = mat('#1c1c22', 0.4); part(n + '_brim', (1.8, 1.8, 0.1), (0, 0, 1.26), hm, N, bev=0.04); part(n + '_crown', (1.15, 1.15, 1.3), (0, 0, 1.95), hm, N, bev=0.06)
        part(n + '_band', (1.18, 1.18, 0.22), (0, 0, 1.42), mat(spec.get('band', '#c0392b'), 0.5), N, bev=0.03)
    if h == 'bald_tufts':
        for x in (-0.66, 0.66): part(n + '_tuft', (0.22, 0.55, 0.42), (x, 0.08, 0.95), hc, N, bev=0.1)
    if spec.get('glasses'):
        gm = mat('#2b2b2b', 0.3)
        for x in (-0.3, 0.3):
            for (sx, sz, dx, dz) in ((0.44, 0.06, 0, 0.18), (0.44, 0.06, 0, -0.18), (0.06, 0.42, 0.22, 0), (0.06, 0.42, -0.22, 0)):
                part(n + '_gl', (sx, 0.05, sz), (x + dx, -0.69, 0.72 + dz), gm, N, bev=0.01)
        part(n + '_glb', (0.16, 0.05, 0.05), (0, -0.69, 0.8), gm, N, bev=0.01)
    if spec.get('phones'):
        OR = mat('#e8862e', 0.2); PD = mat('#2a2a2e', 0.7)
        obj(n + '_band', torus_mesh(0.74, 0.085), (0, 0, 0.75), (math.pi / 2, 0, 0), N, OR).scale = (1, 1.15, 1)
        for x in (-1, 1):
            obj(n + '_cup', cyl_mesh(0.3, 0.22, 40, 0.06), (x * 0.72, 0, 0.6), (0, math.pi / 2, 0), N, OR)
            obj(n + '_pad', cyl_mesh(0.24, 0.08, 40), (x * 0.6, 0, 0.6), (0, math.pi / 2, 0), N, PD)

# ---------------- easing / timing ----------------
def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def seg(t, a, b): return clamp((t - a) / (b - a)) if b > a else float(t >= a)
def ease(x): x = clamp(x); return x * x * (3 - 2 * x)
def eio(x): x = clamp(x); return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2
def eout(x): x = clamp(x); return 1 - (1 - x) ** 3
def ein(x): x = clamp(x); return x ** 3
def back(x, s=1.9): x = clamp(x) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2
def elastic(x):
    x = clamp(x)
    return 0 if x == 0 else 1 if x == 1 else 2 ** (-10 * x) * math.sin((x * 10 - 0.75) * 2 * math.pi / 3) + 1
def lerp(a, b, k):
    if isinstance(a, (int, float)): return a + (b - a) * k
    return tuple(a[i] + (b[i] - a[i]) * k for i in range(len(a)))
def keys(t, kf, e=None):
    if t <= kf[0][0]: return kf[0][1]
    for i in range(1, len(kf)):
        if t <= kf[i][0]:
            t0, v0 = kf[i - 1][0], kf[i - 1][1]; t1, v1 = kf[i][0], kf[i][1]; f = kf[i][2] if len(kf[i]) > 2 else (e or eio)
            return lerp(v0, v1, f((t - t0) / (t1 - t0)) if t1 > t0 else 1)
    return kf[-1][1]
def wob(t, f=1.0, seed=0.0): return math.sin(t * 2.1 * f + seed) * 0.5 + math.sin(t * 3.7 * f + 1.3 + seed) * 0.3 + math.sin(t * 7.9 * f + 2.1 + seed) * 0.2

# ---------------- camera ----------------
def make_cam():
    c = D.objects.new('cam', D.cameras.new('cam')); bpy.context.scene.collection.objects.link(c); bpy.context.scene.camera = c
    c.data.clip_start = 0.05; c.data.clip_end = 2000; c.data.sensor_width = 36; return c
def cam_set(cam, pos, look, lens=35, roll=0.0, shake=0.0, t=0.0, fstop=None, focus=None):
    p = Vector(pos); d = Vector(look) - p; q = d.to_track_quat('-Z', 'Y')
    if roll: q = q @ Quaternion((0, 0, 1), roll)
    if shake: q = q @ Quaternion((1, 0, 0), shake * wob(t, 3.0, 0.3)) @ Quaternion((0, 1, 0), shake * wob(t, 3.3, 2.0)) @ Quaternion((0, 0, 1), shake * 0.5 * wob(t, 2.7, 4.0))
    cam.location = p; cam.rotation_euler = q.to_euler(); cam.data.lens = lens
    dof = cam.data.dof
    if fstop:
        dof.use_dof = True; dof.aperture_fstop = fstop; dof.focus_distance = (Vector(focus) - p).length if focus is not None else max(0.3, d.length - 0.55)
    else: dof.use_dof = False

def render_frames(apply, frames, path):
    S = bpy.context.scene; APPLY[0] = apply
    for f in frames:
        S.frame_set(f); S.render.filepath = f'{path}_{f:04d}.jpg'; bpy.ops.render.render(write_still=True)
def render_anim(apply, n, path):
    S = bpy.context.scene; APPLY[0] = apply; S.frame_start = 0; S.frame_end = n - 1; S.render.filepath = path + '_'
    bpy.ops.render.render(animation=True)
