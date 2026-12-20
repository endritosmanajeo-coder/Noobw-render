# Test GPT wardrobe (blocks 15+16) on our real rig, in motion-capture poses, front + side.
import sys, math; sys.path.insert(0, '/home/claude/bl')
from studio import *; import gptkit as GK, facekit as FK, mocap as MC
from mathutils import Vector
SC = reset_scene((240, 360), 3); SC.view_settings.view_transform = 'AgX'
try: SC.view_settings.look = 'AgX - Punchy'
except Exception: pass
sky_world(0.6, 30, 210); sun(3.0, 35, 215); part('g', (80, 80, 0.1), (0, 0, -0.05), mat('#b9ad96', 0.9), None, bev=0.0)
W1 = '/home/claude/gptdl2/wardrobe1/'; W2 = '/home/claude/gptdl2/wardrobe2/'
import os
def find(name):
    for root in (W1, W2):
        for dp, dn, fn in os.walk(root):
            if name + '.glb' in fn: return os.path.join(dp, name + '.glb')
S = '/home/claude/assets/facekit/seamless/'
def tex(path, scale, name):
    m = D.materials.new(name); m.use_nodes = True; nt = m.node_tree; N_ = nt.nodes; b = N_['Principled BSDF']
    tc = N_.new('ShaderNodeTexCoord'); mp = N_.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale,) * 3
    t = N_.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path); t.projection = 'BOX'; t.projection_blend = 0.3
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], t.inputs['Vector']); nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.85; b.inputs['Sheen Weight'].default_value = 0.4; return m
def wear(ch, name, where, colors, mirror=False):
    me = GK.load_glb(find(name)); par = {'body': ch.body, 'armL': ch.sh['L'], 'armR': ch.sh['R'], 'legL': ch.hip['L'], 'legR': ch.hip['R']}[where]
    o = obj(f'{ch.name}_{name}_{where}', me, (0, 0, 0), (0, 0, 0), par, None, scale=(-1 if mirror else 1, 1, 1))
    for s in o.material_slots:
        n = (s.material.name if s.material else 'fabric').lower().split('.')[0]; s.link = 'OBJECT'
        c = colors.get(n, colors.get('fabric')); s.material = c if not isinstance(c, str) else mat(c, 0.7 if n in ('fabric', 'fabric2') else 0.4, metal=0.6 if n == 'metal' else 0.0)
    return o
def outfit(ch, pieces):
    for name, places, colors in pieces:
        for w in places: wear(ch, name, w, colors, mirror=(w in ('armR', 'legR')))
FLORAL = tex(S + 'fabric_floral.png', 1.1, 'floral'); KNIT = tex(S + 'fabric_knit.png', 1.4, 'knit'); FLAN = tex(S + 'fabric_flannel.png', 0.9, 'flan'); TRACK = tex(S + 'fabric_tracksuit.png', 1.2, 'track')
gran = Char('gran', dict(skin='#f1c27d', shirt='#7b3fa0', pants='#7b3fa0', arms='shirt', face='smile')); GK.hair(gran, 'hair_gran_bun', '#e6e6ea', accent='#ff6fae'); GK.glasses(gran)
outfit(gran, [('cardigan_torso', ['body'], {'fabric': KNIT, 'fabric2': FLORAL, 'trim': '#e8dcc0', 'button': '#8a5a2b'}), ('cardigan_sleeve', ['armL', 'armR'], {'fabric': KNIT, 'trim': '#e8dcc0'}),
              ('dress_skirt', ['body'], {'fabric': FLORAL, 'trim': '#f4f1ea', 'fabric2': FLORAL}), ('shoe_dance', ['legL', 'legR'], {'fabric': '#c0392b', 'sole': '#3b2a1e', 'trim': '#8e1b1b', 'button': '#ffd35c', 'fabric2': '#c0392b'})])
kid = Char('kid', dict(skin='#8d5524', shirt='#2c3e50', pants='#2c3e50', arms='shirt', face='smile')); GK.hair(kid, 'hat_beanie', '#2b1a10', hat='#2a9d8f')
outfit(kid, [('hoodie_torso', ['body'], {'fabric': '#f4a261', 'fabric2': '#e76f51', 'metal': '#cccccc', 'trim': '#264653'}), ('hoodie_sleeve', ['armL', 'armR'], {'fabric': '#f4a261', 'trim': '#264653', 'fabric2': '#e76f51'}),
             ('track_pants_leg', ['legL', 'legR'], {'fabric': TRACK, 'fabric2': '#1d3557', 'trim': '#ffffff'}), ('backpack', ['body'], {'fabric': '#e63946', 'fabric2': '#1d3557', 'metal': '#cccccc', 'trim': '#ffd35c', 'button': '#ffd35c'})])
man = Char('man', dict(skin='#e0ac69', shirt='#2c3e50', pants='#2c3e50', arms='shirt', face='smile')); GK.hair(man, 'hair_quiff', '#1c1c22')
outfit(man, [('puffer_torso', ['body'], {'fabric': '#3a86ff', 'trim': '#f1faee', 'fabric2': '#1d3557', 'metal': '#cccccc'}), ('puffer_sleeve', ['armL', 'armR'], {'fabric': '#3a86ff', 'fabric2': '#1d3557'}),
             ('scarf', ['body'], {'fabric': FLAN, 'fabric2': '#e63946', 'trim': '#f1faee'}), ('overalls_leg', ['legL', 'legR'], {'fabric': '#4361ee', 'fabric2': '#4361ee', 'trim': '#f1faee'}),
             ('rain_boot', ['legL', 'legR'], {'fabric': '#ffd60a', 'sole': '#3b2a1e', 'trim': '#ffc300', 'fabric2': '#ffd60a', 'button': '#3b2a1e'})])
girl = Char('girl', dict(skin='#ffdbac', shirt='#2c3e50', pants='#2c3e50', arms='shirt', face='smile')); GK.hair(girl, 'hair_space_buns', '#3b2416')
outfit(girl, [('overalls_torso', ['body'], {'fabric': '#9b5de5', 'fabric2': '#f15bb5', 'button': '#fee440', 'trim': '#ffffff', 'metal': '#cccccc'}), ('track_jacket_torso', ['body'], {'fabric': '#00000000'}) if False else ('track_sleeve', ['armL', 'armR'], {'fabric': '#f15bb5', 'fabric2': '#9b5de5', 'trim': '#ffffff'}),
              ('overalls_leg', ['legL', 'legR'], {'fabric': '#9b5de5', 'fabric2': '#9b5de5', 'trim': '#ffffff'}), ('shoe_sneaker', ['legL', 'legR'], {'fabric': '#ffffff', 'sole': '#f15bb5', 'trim': '#00bbf9', 'fabric2': '#fee440', 'metal': '#cccccc'})])
CH = [(gran, dict(eyes='eyes_old_smile', mouth='mouth_old_smile', brows=None, extras=('cheeks',))), (kid, dict(eyes='happy', mouth='grin')), (man, dict(eyes='determined', mouth='A')), (girl, dict(eyes='sparkle', mouth='smile', extras=('blush',)))]
cam = make_cam(); POSES = [('rest', None, 0), ('walk', '07_01', 0.6), ('joy', '142_09', 0.35), ('cry', '79_72', 0.4)]
for ci, (ch, face) in enumerate(CH):
    for other, _ in CH: other.place(0, -900, 0)
    FK.set_face(ch, t=0.2, **face)
    for pn, clip, tt in POSES:
        if clip: c = MC.Clip(f'/home/claude/assets/mocap/{clip}.bvh'); MC.apply(ch, c, tt * c.dur, 0, 0, 0, 0, 1.0, travel=False)
        else: ch.place(0, 0, 0, 0, 1.0); ch.pose()
        for view, pos in (('f', (5, -13, 4.2)), ('s', (14, -2, 4.2))):
            cam_set(cam, pos, (0, 0, 2.7), 30); SC.render.filepath = f'/home/claude/p22/out/wd_{ci}_{pn}_{view}.png'; bpy.ops.render.render(write_still=True)
print('OK')
