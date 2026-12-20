# Test GPT hillside village kit (block 17) + creatures (block 18) in our renderer with our seamless textures.
import sys, math, os; sys.path.insert(0, '/home/claude/bl')
from studio import *; import gptkit as GK, facekit as FK, mocap as MC
from mathutils import Vector
SC = reset_scene((360, 640), 4); SC.view_settings.view_transform = 'AgX'
try: SC.view_settings.look = 'AgX - Punchy'
except Exception: pass
W_, BG = sky_world(0.5, 18, 240); SUN = sun(3.2, 22, 235, (1.0, 0.82, 0.62))
V = '/home/claude/gptdl2/village/'; C = '/home/claude/gptdl2/creatures/'; S = '/home/claude/assets/facekit/seamless/'
def path(root, name):
    for dp, dn, fn in os.walk(root):
        if name + '.glb' in fn: return os.path.join(dp, name + '.glb')
def tex(p, scale, name, rough=0.8):
    m = D.materials.new(name); m.use_nodes = True; nt = m.node_tree; N_ = nt.nodes; b = N_['Principled BSDF']
    tc = N_.new('ShaderNodeTexCoord'); mp = N_.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale,) * 3
    t = N_.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(p); t.projection = 'BOX'; t.projection_blend = 0.3
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], t.inputs['Vector']); nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough; return m
M = {'plaster': tex(S + 'plaster.png', 0.12, 'plaster'), 'roof': tex(S + 'roof_tiles.png', 0.22, 'roof', 0.6), 'stone': tex(S + 'stone.png', 0.16, 'stone'),
     'wood': tex(S + 'planks.png', 0.2, 'wood', 0.7), 'metal': mat('#2b2b30', 0.4, metal=0.7), 'glass': mat('#8fc7e8', 0.05, spec=0.9), 'shutter': mat('#2a9d8f', 0.6),
     'leaf': mat('#5f9a3e', 0.8), 'flower': mat('#ff5fa2', 0.6), 'bark': mat('#6b4a2b', 0.9), 'lamp': mat('#ffe2a8', 0.3, emit=6.0), 'fabric': mat('#e63946', 0.5),
     'ribbon': mat('#ffd35c', 0.4), 'candle': mat('#f4f1ea', 0.5), 'flame': mat('#ff9a1a', 0.3, emit=4.0), 'frosting': mat('#ffc8dd', 0.35), 'cake': mat('#e9c46a', 0.7),
     'photo': mat('#d9cbb0', 0.8), 'fabric2': mat('#457b9d', 0.6), 'trim': mat('#f1faee', 0.5), 'mouth': mat('#2b0f1e', 0.6), 'white': mat('#f7f7f2', 0.35),
     'jelly': mat('#8e44ad', 0.15, spec=0.9), 'tongue': mat('#e5677a', 0.5), 'velvet': mat('#2b2d6e', 0.9), 'frame': mat('#ffd60a', 0.35)}
def recolor(o, over=None):
    for s in o.material_slots:
        n = (s.material.name if s.material else 'stone').lower().split('.')[0]; s.link = 'OBJECT'; s.material = (over or {}).get(n) or M.get(n) or mat('#cccccc', 0.6)
def place(name, loc, yaw=0.0, scale=1.0, over=None):
    me = GK.load_glb(path(V, name)); o = obj(name, me, loc, (0, 0, yaw), None, None, scale=(scale,) * 3); recolor(o, over); return o
def load_rig(p):
    """keep the GPT creature hierarchy (named parts with pivots)"""
    before = set(D.objects); bpy.ops.import_scene.gltf(filepath=p); new = [o for o in D.objects if o not in before]
    for o in new:
        if o.type == 'MESH': recolor(o)
    return {o.name.split('.')[0]: o for o in new}
# --- a little hillside plaza
part('ground', (220, 220, 0.2), (0, 30, -0.1), M['stone'], None, bev=0.0)
place('dance_floor', (0, 6, 0)); place('cafe_table', (11, 0, 0), 0.3); place('chair', (13.5, 1.5, 0), 2.2); place('birthday_cake', (11, 0, 3.34), 0.0, 0.7)
place('presents', (8.5, -3.5, 0), 0.6); place('balloons', (14.5, -2.5, 0)); place('photo_frame', (9.4, 1.6, 3.34), 0.4, 0.6)
place('house_a', (-12, 30, 0), 0.0); place('house_b', (8, 34, 0), 0.05); place('house_a', (28, 32, 0), -0.08, 1.0, {'plaster': tex(S + 'plaster.png', 0.12, 'plaster2')})
place('stairs_straight', (-26, 18, 0), math.pi / 2); place('terrace_wall', (-14, 16, 0)); place('terrace_wall', (22, 17, 0))
place('olive_tree', (-20, 8, 0)); place('cypress_tree', (20, 12, 0)); place('cypress_tree', (24, 14, 0), 0.4, 0.85)
place('lamp_post', (-9, -2, 0)); place('lamp_post', (9, 13, 0), math.pi); place('bench', (-12, 4, 0), 1.2); place('flower_basket', (-5, 22, 0))
place('string_lights', (0, 6, 7.5)); place('bunting', (0, 14, 8.5))
N = Char('noobw', dict(shirt='#0d69ac', pants='#4b974b', logo='W', phones=True, face='smile')); FK.set_face(N, eyes='happy', mouth='grin', extras=('blush',))
G = Char('gran', dict(skin='#f1c27d', shirt='#7b3fa0', pants='#7b3fa0', arms='shirt', face='smile')); GK.hair(G, 'hair_gran_bun', '#e6e6ea', accent='#ff6fae'); GK.glasses(G)
FK.set_face(G, eyes='eyes_old_smile', mouth='mouth_old_smile', brows=None, extras=('cheeks',))
N.place(-1.5, 4, 0.74, 0.3); G.place(2.5, 5, 0.74, -0.3); c = MC.Clip('/home/claude/assets/mocap/142_09.bvh'); MC.apply(N, c, 3.0, -1.5, 4, 0.74, 0.3, 1.0, travel=False)
cam = make_cam(); cam_set(cam, (6, -26, 9), (2, 10, 6), 22); SC.render.filepath = '/home/claude/p22/out/village_wide.png'; bpy.ops.render.render(write_still=True)
cam_set(cam, (15, -9, 5.5), (10.5, 0.5, 3.8), 30); SC.render.filepath = '/home/claude/p22/out/village_cake.png'; bpy.ops.render.render(write_still=True)
# --- creatures, each on its own patch far away
for i, (n, loc) in enumerate((('the_cushion', (0, -200, 0)), ('gripper', (60, -200, 0)), ('the_gulp', (120, -200, 0)), ('pocket_parent', (180, -200, 0)))):
    R = load_rig(path(C, n)); root = [o for o in R.values() if o.parent is None][0]; root.location = Vector(loc)
    if n == 'the_cushion':
        for k, o in R.items():
            if k.startswith('eyelid') and int(k[-2:]) % 3 == 0: o.rotation_euler.x += math.radians(80)
    if n == 'gripper' and 'top_jaw' in R: R['top_jaw'].rotation_euler.x += math.radians(42); R['bottom_jaw'].rotation_euler.x -= math.radians(66)
    if n == 'pocket_parent':
        for k, o in R.items():
            if k == 'zipper_top': o.rotation_euler.x += math.radians(17)
            if k == 'zipper_bottom': o.rotation_euler.x -= math.radians(16)
    bpy.context.view_layer.update(); bb = [o.matrix_world @ Vector(v) for o in R.values() if o.type == 'MESH' for v in o.bound_box]
    ctr = sum(bb, Vector()) / len(bb); sz = max((max(v[j] for v in bb) - min(v[j] for v in bb)) for j in range(3))
    cam_set(cam, ctr + Vector((sz * 0.55, -sz * 1.35, sz * 0.55 + (sz * 0.6 if n == 'the_cushion' else 0))), ctr, 30)
    SC.render.filepath = f'/home/claude/p22/out/creature_{n}.png'; bpy.ops.render.render(write_still=True)
print('OK')
