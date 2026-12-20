# Upgrade demo v3 (20 Dec): everything new together — fixed motion capture + the GPT face kit (expressions, running tears,
# old-age face) + GPT textures (stone ground, plaster houses, terracotta roofs, floral dress, knit cardigan) + the GPT golden sky.
import sys, math, random; sys.path.insert(0, '/home/claude/bl')
from studio import *; import studio, mocap as MC, facekit as FK
SC = reset_scene((360, 640), 3); SC.view_settings.view_transform = 'AgX'
try: SC.view_settings.look = 'AgX - Punchy'
except Exception: pass
A = '/home/claude/assets/facekit/'
W_, BG = sky_world(0.55, 14, 250); SUN = sun(3.4, 16, 245, (1.0, 0.78, 0.55))
def tex_mat(path, scale, rough=0.7, emit=0.0, name='tx'):
    m = D.materials.new(name); m.use_nodes = True; nt = m.node_tree; N_ = nt.nodes; b = N_['Principled BSDF']
    tc = N_.new('ShaderNodeTexCoord'); mp = N_.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale, scale, scale)
    t = N_.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path); t.projection = 'BOX'; t.projection_blend = 0.25
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], t.inputs['Vector']); nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough
    if emit: nt.links.new(t.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = emit
    return m
part('ground', (120, 120, 0.2), (0, 20, -0.1), tex_mat(A + 'stone.png', 0.16, 0.85, name='stone'), None, bev=0.0)
PL = tex_mat(A + 'plaster.png', 0.12, 0.8, name='plaster'); RF = tex_mat(A + 'roof_tiles.png', 0.25, 0.6, name='roof')
for i, (x, y, w, h) in enumerate(((-14, 18, 9, 8), (-3, 24, 8, 10), (8, 20, 9, 7), (19, 26, 8, 9), (-25, 28, 9, 9))):
    part('house', (w, 7, h), (x, y, h / 2), PL, None, bev=0.1)
    part('roof', (w + 1, 8, 1.6), (x, y, h + 0.6), RF, None, rot=(0.0, 0, 0), bev=0.1)
    for k in range(2): part('win', (1.4, 0.15, 1.8), (x - w / 4 + k * w / 2, y - 3.55, h * 0.62), mat('#3b2a1e', 0.5), None, bev=0.05)
# the GPT golden-hour sky on a giant backdrop that always sits behind the subject
skyim = bpy.data.images.load(A + 'src/sky_golden.png'); SKY, SKT = img_plane('sky', skyim, 540, 180, (0, 160, 60), emit=1.0)
_b = SKY.material_slots[0].material.node_tree.nodes['Principled BSDF']; _b.inputs['Base Color'].default_value = (0, 0, 0, 1); _b.inputs['Roughness'].default_value = 1.0
SKY.visible_shadow = False
N = Char('noobw', dict(shirt='#0d69ac', pants='#4b974b', logo='W', phones=True, face='smile'))
G = Char('gran', dict(skin='#f1c27d', shirt='#7b3fa0', pants='#7b3fa0', arms='shirt', hair='glb:bob', hairc='#e8e8e8', face='grandpa'))
for o in D.objects:
    if o.name.startswith('gran_torso') or o.name.startswith('gran_leg'): o.material_slots[0].material = tex_mat(A + 'fabric_floral.png', 0.9, 0.8, name='floral')
    if o.name.startswith('gran_arm') or o.name.startswith('gran_slv'): o.material_slots[0].material = tex_mat(A + 'fabric_knit.png', 1.2, 0.9, name='knit')
G.place(0, -900, 0)
cam = make_cam()
SEG = [('79_71', 1.0, dict(eyes='teary', mouth='cry', brows='brow_worried', extras=('tear',)), 'SAD', None),
       ('142_16', 31.0, dict(eyes='terrified', mouth='D', brows='brow_worried', extras=('shake_lines', 'sweat'), tremble=1.0), 'SCARED', None),
       ('142_07', 3.0, dict(eyes='eyes_old', mouth='mouth_old_smile', brows='brow_old', extras=('wrinkles', 'moustache', 'crows_feet')), 'OLD NOOB', None),
       ('142_09', 2.2, dict(eyes='sparkle', mouth='grin', brows='brow_raised', extras=('sparkles', 'blush')), 'JOY', None),
       ('22_04', 1.5, dict(eyes='crying', mouth='cry', brows='brow_sad', extras=('tear_stream',)), 'COMFORT', '23_04')]
L = 2.8; FPS_ = 24; rb = random.Random(4); BL = sorted(rb.uniform(0, 14) for _ in range(6))
def apply(f):
    T = f / FPS_; k = min(len(SEG) - 1, int(T / L)); c, off, face, lab, partner = SEG[k]; t = T - k * L
    clip = MC.Clip(f'/home/claude/assets/mocap/{c}.bvh'); blink = any(0 <= T - b < 0.1 for b in BL)
    if partner:
        MC.apply(N, clip, off + t, 0, 0, 0, 0, 1.0, absolute=True); c2 = MC.Clip(f'/home/claude/assets/mocap/{partner}.bvh'); MC.apply(G, c2, off + t, 0, 0, 0, 0, 1.0, absolute=True)
        bpy.context.view_layer.update(); dv = G.root.location - N.root.location; dv.z = 0
        if dv.length > 1e-3: G.root.location += dv.normalized() * 0.7                    # blocky bodies are wider than people: keep them from merging
        FK.set_face(G, eyes='eyes_old_smile', mouth='mouth_old_smile', brows=None, extras=('cheeks',), t=T)
    else:
        MC.apply(N, clip, off + t, 0, 0, 0, 0, 1.0, travel=False); G.place(0, -900, 0)
    FK.set_face(N, t=T, blink=blink and face['eyes'] not in ('crying',), **face)
    bpy.context.view_layer.update(); hp = N.head.matrix_world.translation.copy()
    if partner:
        gp = G.head.matrix_world.translation.copy(); ctr = (hp + gp) / 2; yw = N.root.rotation_euler.z; fwd = Vector((math.sin(yw), -math.cos(yw), 0))
        side = Vector((fwd.y, -fwd.x, 0)); cp = ctr + side * 10.5 + fwd * (4.0 - 1.5 * (t / L)) + Vector((0, 0, 0.8)); look = ctr + Vector((0, 0, -0.8))
        cam_set(cam, cp, look, 34); d = (look - cp); d.z = 0; d.normalize(); SKY.location = cp + d * 170 + Vector((0, 0, 48)); SKY.rotation_euler = (0, 0, math.atan2(-d.x, d.y)); return
    else:
        ctr = hp; ang = -0.45 + 0.3 * (t / L) + 0.25 * (k % 2); r = 8.0 + 1.2 * (t / L); look = hp + Vector((0, 0, -1.0))
    cp = Vector((ctr.x + r * math.sin(ang), ctr.y - r * math.cos(ang), 3.4)); cam_set(cam, cp, look, 34)
    d = (look - cp); d.z = 0; d.normalize(); SKY.location = cp + d * 170 + Vector((0, 0, 48)); SKY.rotation_euler = (0, 0, math.atan2(-d.x, d.y))
studio.APPLY[0] = apply
if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'render'
    if mode == 'stills':
        for f in [int(x) for x in sys.argv[2].split(',')]: render_frames(apply, [f], f'/home/claude/p22/out/d3s_{f:04d}')
    else:
        SC.frame_start = 0; SC.frame_end = int(len(SEG) * L * FPS_) - 1
        SC.render.filepath = '/home/claude/p22/out/demo3/d_'; SC.render.image_settings.file_format = 'JPEG'; SC.render.use_overwrite = False
        bpy.ops.render.render(animation=True)
    print('DONE')
