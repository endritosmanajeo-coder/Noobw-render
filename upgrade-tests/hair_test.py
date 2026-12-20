# Check GPT's hair/props GLBs (20 Dec): independent geometry check + render each on a side character's head with the face kit.
import sys, math; sys.path.insert(0, '/home/claude/bl')
from studio import *; import facekit as FK
from mathutils import Vector
SC = reset_scene((300, 340), 4); SC.view_settings.view_transform = 'AgX'
try: SC.view_settings.look = 'AgX - Punchy'
except Exception: pass
sky_world(0.7, 30, 200); sun(3.0, 35, 210)
H = '/home/claude/gptdl/hair/models/'; P = '/home/claude/gptdl/props/'
def load_glb(path):
    before = set(D.objects); bpy.ops.import_scene.gltf(filepath=path); new = [o for o in D.objects if o not in before]
    meshes = [o for o in new if o.type == 'MESH']
    for o in meshes:
        mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
    bpy.ops.object.select_all(action='DESELECT')
    for o in meshes: o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    if len(meshes) > 1: bpy.ops.object.join()
    h = bpy.context.view_layer.objects.active; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for o in new:
        if o != h and o.name in D.objects: D.objects.remove(o)
    return h
def check(h):
    vs = [v.co for v in h.data.vertices]; inside = 0; window = 0
    for v in vs:
        r = math.hypot(v.x, v.y)
        if abs(v.z) < 0.30 and r < 0.3125 - 0.002: inside += 1
        if abs(v.x) < 0.24 and -0.30 < v.z < 0.10 and v.y < -0.2: window += 1
    mn = [min(v[i] for v in vs) for i in range(3)]; mx = [max(v[i] for v in vs) for i in range(3)]
    return dict(tris=sum(len(p.vertices) - 2 for p in h.data.polygons), inside=inside, window=window, mn=[round(a, 2) for a in mn], mx=[round(a, 2) for a in mx], mats=[m.name if m else None for m in h.data.materials])
def hair_mat(col):
    m = D.materials.new('h_' + col); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*lin(col), 1)
    b.inputs['Roughness'].default_value = 0.35; b.inputs['Specular IOR Level'].default_value = 0.55
    try: b.inputs['Coat Weight'].default_value = 0.3; b.inputs['Sheen Weight'].default_value = 0.3
    except Exception: pass
    return m
STY = [('hair_gran_bun', '#e6e6ea', '#f1c27d', '#ff6fae', dict(eyes='eyes_old_smile', mouth='mouth_old_smile', brows=None, extras=('cheeks',))),
       ('hair_space_buns', '#3b2416', '#8d5524', '#ffd35c', dict(eyes='sparkle', mouth='grin', extras=('blush',))),
       ('hair_curly_kid', '#d9772b', '#ffdbac', '#ffd35c', dict(eyes='happy', mouth='grin', extras=('freckles',))),
       ('hair_long_wavy', '#f0c35a', '#f1c27d', '#ffd35c', dict(eyes='loving', mouth='smile', extras=('blush',))),
       ('hair_braid', '#5a2e17', '#c68642', '#e53935', dict(eyes='determined', mouth='A')),
       ('hair_old_man_sides', '#d9d9d9', '#e0ac69', '#ffd35c', dict(eyes='eyes_old', mouth='mouth_old_surprised', brows='brow_old', extras=('wrinkles', 'moustache'))),
       ('hair_quiff', '#1c1c22', '#ffcc99', '#ffd35c', dict(eyes='suspicious', mouth='shy')),
       ('hat_beanie', '#6b4226', '#f5cd30', '#e53935', dict(eyes='neutral', mouth='smile'))]
cam = make_cam(); rep = {}
ch = Char('side', dict(skin='#f1c27d', shirt='#7b3fa0', pants='#2c3e50', arms='shirt', face='smile'))
for name, hc, skin, acc, face in STY:
    h = load_glb(H + name + '.glb'); rep[name] = check(h)
    ch.hmat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*lin(skin), 1)
    for o in D.objects:
        if o.name.startswith('side_arm'): o.material_slots[0].material = mat(skin, 0.42)
    for i, s in enumerate(h.material_slots):
        n = (s.material.name if s.material else 'hair').lower()
        s.link = 'OBJECT'; s.material = hair_mat(hc) if 'hair' in n else (mat('#c0392b', 0.8) if 'hat' in n else mat(acc, 0.35))
    k = 0.62 / 0.3125; h.parent = ch.neck; h.location = (0, 0, 0.62); h.scale = (k, k, k)
    FK.set_face(ch, t=0.2, **face); ch.pose(yaw=0.0, up=0.05)
    bpy.context.view_layer.update(); hp = ch.head.matrix_world.translation.copy()
    for view, off in (('q', (2.6, -4.2, 0.6)), ('b', (-3.4, 3.6, 0.9))):
        cam_set(cam, hp + Vector(off), hp + Vector((0, 0, 0.15)), 42)
        SC.render.filepath = f'/home/claude/p22/out/hair_{name}_{view}.png'; bpy.ops.render.render(write_still=True)
    D.objects.remove(h)
for k_, v in rep.items(): print(k_, v)
# props: glasses on a grandma head, the cane on its own
g = load_glb(P + 'glasses_round.glb'); print('glasses', check(g)); g.parent = ch.neck; g.location = (0, 0, 0.62); g.scale = (0.62 / 0.3125,) * 3
for s in g.material_slots:
    n = (s.material.name if s.material else '').lower(); s.link = 'OBJECT'; s.material = mat('#7a4a2a', 0.3, metal=0.2) if 'frame' in n else mat('#dff3ff', 0.05, alpha=0.25)
gb = load_glb(H + 'hair_gran_bun.glb'); gb.parent = ch.neck; gb.location = (0, 0, 0.62); gb.scale = (0.62 / 0.3125,) * 3
for s in gb.material_slots: s.link = 'OBJECT'; s.material = hair_mat('#e6e6ea') if 'hair' in (s.material.name if s.material else 'hair').lower() else mat('#ff6fae', 0.35)
FK.set_face(ch, eyes='eyes_old_smile', mouth='mouth_old_smile', brows=None, extras=('cheeks',), t=0.2)
c = load_glb(P + 'cane_w.glb'); print('cane', check(c))
bb = [c.matrix_world @ Vector(b) for b in c.bound_box]; ht = max(b.z for b in bb) - min(b.z for b in bb); sc = 3.2 / max(ht, 1e-3); c.scale = (sc,) * 3
for s in c.material_slots: n = (s.material.name if s.material else '').lower(); s.link = 'OBJECT'; s.material = mat('#ffd35c', 0.3, metal=0.4) if 'accent' in n else mat('#7a4a22', 0.6)
c.location = (2.2, -0.5, 0.0)
bpy.context.view_layer.update(); hp = ch.head.matrix_world.translation.copy()
cam_set(cam, hp + Vector((2.2, -5.0, 0.2)), hp + Vector((0.9, 0, -0.6)), 30); SC.render.filepath = '/home/claude/p22/out/hair_props.png'; bpy.ops.render.render(write_still=True)
print('OK')
