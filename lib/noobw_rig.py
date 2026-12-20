# NOOB W — Roblox R6 rig in Blender (2026-12-13). build_noobw() returns a rig dict: root, neck, shoulders, hips + set_face(name).
import bpy, math
import numpy as np
from mathutils import Vector
def srgb(h): h = h.lstrip('#'); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]; return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)
def plastic(name, hexc, rough=0.32, tex=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*srgb(hexc), 1)
    b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = 0.35
    if tex is not None:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = tex; uv = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(uv.outputs['Generated'], t.inputs['Vector']); nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    return m
def img(name, arr):
    H, W = arr.shape[:2]; im = bpy.data.images.new(name, W, H, alpha=True, float_buffer=True)
    try: im.colorspace_settings.name = 'Linear Rec.709'
    except Exception: pass
    im.pixels = arr[::-1].astype(np.float32).flatten(); return im
def cloth(hexc, kind, seed=1):
    """a Roblox-shirt-like print: flat colour + soft folds, seams and a darker collar/hem"""
    rng = np.random.default_rng(seed); H = W = 256; yy, xx = np.mgrid[0:H, 0:W] / 256.0; c = np.array(srgb(hexc))
    shade = 1 - 0.07 * np.sin(xx * 9 + np.sin(yy * 5) * 1.5) ** 8 - 0.05 * np.sin(yy * 14 + xx * 3) ** 12   # folds
    shade -= 0.06 * (np.abs(xx - 0.5) > 0.46)                                                             # side seams
    if kind == 'shirt': shade -= 0.12 * (yy > 0.9) * (np.abs(xx - 0.5) < 0.2)                            # collar
    if kind == 'pants': shade -= 0.1 * (np.abs(xx - 0.5) < 0.015)                                         # middle seam
    shade += rng.normal(0, 0.008, shade.shape)
    a = np.ones((H, W, 4)); a[..., :3] = c[None, None, :] * shade[..., None]; return img(f'{kind}{seed}', a)
FACES = {}
def face_arr(kind, mouth=None):
    H = W = 512; yy, xx = np.mgrid[0:H, 0:W].astype(float); a = np.zeros((H, W, 4)); K = (0.02, 0.02, 0.02, 1)
    def ell(cx, cy, rx, ry, col=K): a[(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2) < 1] = col
    def arc(cx, cy, r, w, y0, y1, xw): rr = np.hypot(xx - cx, yy - cy); a[(rr > r - w) & (rr < r + w) & (yy > y0) & (yy < y1) & (np.abs(xx - cx) < xw)] = K
    def bar(x0, y0, x1, y1, w):
        d = np.abs((y1 - y0) * xx - (x1 - x0) * yy + x1 * y0 - y1 * x0) / math.hypot(x1 - x0, y1 - y0); a[(d < w) & (xx > min(x0, x1) - 2) & (xx < max(x0, x1) + 2)] = K
    eye_ry = {'happy': 44, 'worried': 42, 'scared': 54, 'angry': 36, 'shocked': 58, 'smug': 22}[kind]
    for s, ex in ((-1, 190), (1, 322)):
        ell(ex, 205, 25 if kind != 'shocked' else 30, eye_ry)
        if kind in ('scared', 'shocked'): ell(ex - 7, 188, 8, 10, (1, 1, 1, 1))
    if mouth is not None:
        M = {'X': lambda: bar(206, 352, 306, 352, 7), 'A': lambda: bar(214, 350, 298, 350, 9), 'B': lambda: ell(256, 352, 40, 13),
             'C': lambda: ell(256, 355, 48, 26), 'D': lambda: ell(256, 362, 52, 44), 'E': lambda: ell(256, 360, 30, 36), 'F': lambda: ell(256, 356, 18, 20)}
        M.get(mouth, M['X'])()
        if kind in ('angry', 'worried'): bar(160, 150, 215, 135 if kind == 'worried' else 160, 7); bar(297, 135 if kind == 'worried' else 160, 352, 150, 7)
        return a
    if kind == 'happy': arc(256, 250, 126, 9, 300, 400, 100)
    if kind == 'smug': arc(276, 240, 110, 9, 300, 380, 70); bar(160, 150, 215, 158, 7); bar(297, 158, 352, 150, 7)
    if kind == 'worried': arc(256, 420, 90, 8, 330, 345, 70); bar(160, 150, 215, 135, 7); bar(297, 135, 352, 150, 7)
    if kind == 'angry': arc(256, 430, 90, 8, 335, 350, 70); bar(160, 132, 220, 160, 8); bar(292, 160, 352, 132, 8)
    if kind == 'scared': ell(256, 360, 34, 26)
    if kind == 'shocked': ell(256, 370, 30, 42)
    return a
def face_mat(kind, mouth=None):
    key = kind + ('_' + mouth if mouth else '')
    if key in FACES: return FACES[key]
    m = bpy.data.materials.new('face_' + key); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; t = nt.nodes.new('ShaderNodeTexImage'); t.image = img('face_' + key, face_arr(kind, mouth))
    nt.links.new(t.outputs['Color'], b.inputs['Base Color']); nt.links.new(t.outputs['Alpha'], b.inputs['Alpha']); b.inputs['Roughness'].default_value = 0.3
    FACES[key] = m; return m
def build_noobw(loc=(0, 0, 0), name='noobw'):
    col = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(col)
    def link(o):
        for c in o.users_collection: c.objects.unlink(o)
        col.objects.link(o); return o
    def empty(n, p, parent):
        e = bpy.data.objects.new(n, None); e.location = p; e.parent = parent; col.objects.link(e); return e
    def block(n, size, loc, m, parent, bev=0.04):
        bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.name = n; o.scale = size; bpy.ops.object.transform_apply(scale=True)
        md = o.modifiers.new('b', 'BEVEL'); md.width = bev; md.segments = 3; o.data.materials.append(m); o.parent = parent; o.location = loc; return link(o)
    YEL = plastic('yel', '#f5cd30'); SH = plastic('shirt', '#0d69ac', 0.55); PA = plastic('pants', '#4b974b', 0.58)
    ORG = plastic('org', '#e8862e', 0.18); PAD = plastic('pad', '#2a2a2e', 0.7)
    root = empty(name, Vector(loc), None)
    torso = block('torso', (2, 1, 2), (0, 0, 3), SH, root)
    bpy.ops.object.text_add(); w = bpy.context.object; w.data.body = 'W'; w.data.align_x = 'CENTER'; w.data.align_y = 'CENTER'; w.data.size = 1.0; w.data.extrude = 0.008
    w.data.materials.append(plastic('white', '#f2f3f3', 0.35)); w.parent = torso; w.location = (0, -0.51, 0); w.rotation_euler = (math.pi / 2, 0, 0); link(w)
    rig = {'root': root}
    for side, x in (('L', -1.5), ('R', 1.5)):
        sh = empty('sh' + side, (x, 0, 3.75), root); block('arm' + side, (1, 1, 2), (0, 0, -0.75), YEL, sh); rig['sh' + side] = sh
        hp = empty('hip' + side, (x / 3, 0, 2.0), root); block('leg' + side, (1, 1, 2), (0, 0, -1.0), PA, hp); rig['hip' + side] = hp
    neck = empty('neck', (0, 0, 4.0), root); rig['neck'] = neck
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.62, depth=1.2); h = bpy.context.object; h.name = 'head'; md = h.modifiers.new('b', 'BEVEL'); md.width = 0.22; md.segments = 8; md.limit_method = 'ANGLE'
    h.data.materials.append(YEL); bpy.ops.object.shade_smooth(); h.parent = neck; h.location = (0, 0, 0.62); link(h)
    bpy.ops.mesh.primitive_plane_add(size=0.95); fp = bpy.context.object; fp.name = 'face'; fp.data.materials.append(face_mat('happy')); fp.parent = neck; fp.location = (0, -0.632, 0.6); fp.rotation_euler = (math.pi / 2, 0, 0); link(fp)
    rig['face'] = fp
    bpy.ops.mesh.primitive_torus_add(major_radius=0.74, minor_radius=0.085, major_segments=64); band = bpy.context.object; band.data.materials.append(ORG); bpy.ops.object.shade_smooth()
    band.parent = neck; band.location = (0, 0, 0.75); band.rotation_euler = (math.pi / 2, 0, 0); band.scale = (1, 1.15, 1); link(band)
    for s in (-1, 1):
        bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=0.3, depth=0.22); c = bpy.context.object; c.data.materials.append(ORG); md = c.modifiers.new('b', 'BEVEL'); md.width = 0.06; md.segments = 4
        bpy.ops.object.shade_smooth(); c.parent = neck; c.location = (s * 0.72, 0, 0.6); c.rotation_euler = (0, math.pi / 2, 0); link(c)
        bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=0.24, depth=0.08); p = bpy.context.object; p.data.materials.append(PAD); bpy.ops.object.shade_smooth()
        p.parent = neck; p.location = (s * 0.6, 0, 0.6); p.rotation_euler = (0, math.pi / 2, 0); link(p)
    def set_face(kind, mouth=None): fp.data.materials[0] = face_mat(kind, mouth)
    rig['set_face'] = set_face; return rig
def pose(rig, armL=0.0, armR=0.0, legL=0.0, legR=0.0, head=(0, 0, 0), armLz=0.0, armRz=0.0):
    rig['shL'].rotation_euler = (armL, -armLz, 0); rig['shR'].rotation_euler = (armR, -armRz, 0)
    rig['hipL'].rotation_euler = (legL, 0, 0); rig['hipR'].rotation_euler = (legR, 0, 0); rig['neck'].rotation_euler = head
