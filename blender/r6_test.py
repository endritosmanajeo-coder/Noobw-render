# Noob W, faithful to Roblox R6: torso 2x2x1, arms/legs 1x2x1 flush, rounded-cylinder head, flat decal face, SmoothPlastic, baseplate.
import bpy, math, time, sys
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
def srgb(h): h = h.lstrip('#'); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]; return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)
def plastic(name, hexc, rough=0.32):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*srgb(hexc), 1)
    b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = 0.35; return m
def block(name, size, loc, m, bev=0.035):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.object; o.name = name; o.scale = size; bpy.ops.object.transform_apply(scale=True)
    md = o.modifiers.new('b', 'BEVEL'); md.width = bev; md.segments = 3; o.data.materials.append(m); return o
YEL, BLU, GRN, ORG = plastic('yellow', '#f5cd30'), plastic('blue', '#0d69ac'), plastic('green', '#4b974b'), plastic('orange', '#da8541', 0.25)
block('torso', (2, 1, 2), (0, 0, 3), BLU); block('armL', (1, 1, 2), (-1.5, 0, 3), YEL); block('armR', (1, 1, 2), (1.5, 0, 3), YEL)
block('legL', (1, 1, 2), (-0.5, 0, 1), GRN); block('legR', (1, 1, 2), (0.5, 0, 1), GRN)
# head: the classic rounded cylinder
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.62, depth=1.2, location=(0, 0, 4.62)); h = bpy.context.object; md = h.modifiers.new('b', 'BEVEL'); md.width = 0.22; md.segments = 8; md.limit_method = 'ANGLE'
h.data.materials.append(YEL); bpy.ops.object.shade_smooth()
# classic flat face decal (two oval eyes + smile), drawn into an image texture
import numpy as np
W, H = 512, 512; img = np.zeros((H, W, 4), np.float32)
yy, xx = np.mgrid[0:H, 0:W]
for ex in (190, 322): img[(((xx - ex) / 26) ** 2 + ((yy - 200) / 46) ** 2) < 1] = (0.02, 0.02, 0.02, 1)
r = np.hypot(xx - 256, yy - 250); img[(r > 118) & (r < 134) & (yy > 300) & (np.abs(xx - 256) < 100)] = (0.02, 0.02, 0.02, 1)
im = bpy.data.images.new('face', W, H, alpha=True); im.pixels = img[::-1].flatten()
fm = bpy.data.materials.new('face'); fm.use_nodes = True; nt = fm.node_tree; b = nt.nodes['Principled BSDF']; tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = im
nt.links.new(tx.outputs['Color'], b.inputs['Base Color']); nt.links.new(tx.outputs['Alpha'], b.inputs['Alpha']); b.inputs['Roughness'].default_value = 0.3; fm.blend_method = 'BLEND' if hasattr(fm, 'blend_method') else None
bpy.ops.mesh.primitive_plane_add(size=0.95, location=(0, -0.632, 4.6), rotation=(math.pi / 2, 0, 0)); fp = bpy.context.object; fp.data.materials.append(fm)
# Noob W extras: orange headphones + white W on the shirt
bpy.ops.mesh.primitive_torus_add(major_radius=0.72, minor_radius=0.07, location=(0, 0, 4.75), rotation=(math.pi / 2, 0, 0)); bpy.context.object.data.materials.append(ORG); bpy.ops.object.shade_smooth()
for s in (-1, 1):
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.26, depth=0.2, location=(s * 0.7, 0, 4.6), rotation=(0, math.pi / 2, 0)); c = bpy.context.object; c.data.materials.append(ORG)
    md = c.modifiers.new('b', 'BEVEL'); md.width = 0.05; md.segments = 3; bpy.ops.object.shade_smooth()
bpy.ops.object.text_add(location=(0, -0.51, 3.0), rotation=(math.pi / 2, 0, 0)); w = bpy.context.object; w.data.body = 'W'; w.data.align_x = 'CENTER'; w.data.align_y = 'CENTER'; w.data.size = 1.0
w.data.extrude = 0.005; w.data.materials.append(plastic('white', '#f2f3f3'))
# baseplate: grey with the classic grid
bpy.ops.mesh.primitive_plane_add(size=200); g = bpy.context.object; gm = bpy.data.materials.new('base'); gm.use_nodes = True; nt = gm.node_tree; b = nt.nodes['Principled BSDF']
br = nt.nodes.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = 50; br.inputs['Mortar Size'].default_value = 0.012; br.offset = 0; br.squash = 1
br.inputs['Color1'].default_value = (*srgb('#a3a2a5'), 1); br.inputs['Color2'].default_value = (*srgb('#a3a2a5'), 1); br.inputs['Mortar'].default_value = (*srgb('#8a898c'), 1)
nt.links.new(br.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.6; g.data.materials.append(gm)
# Roblox-like light: crisp sun + bright sky
Wd = bpy.data.worlds.new('w'); S.world = Wd; Wd.use_nodes = True; sky = Wd.node_tree.nodes.new('ShaderNodeTexSky'); sky.sky_type = 'NISHITA' if 'NISHITA' in [i.identifier for i in sky.bl_rna.properties['sky_type'].enum_items] else sky.sky_type
Wd.node_tree.links.new(sky.outputs['Color'], Wd.node_tree.nodes['Background'].inputs['Color']); Wd.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.12
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sun.data.energy = 3.0; sun.data.angle = 0.06; sun.rotation_euler = (math.radians(50), 0, math.radians(-35)); S.collection.objects.link(sun)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); S.collection.objects.link(cam); cam.location = (3.6, -11.5, 4.6); cam.data.lens = 50
cam.rotation_euler = (Vector((0, 0, 3.1)) - cam.location).to_track_quat('-Z', 'Y').to_euler(); S.camera = cam
S.render.engine = 'CYCLES'; S.cycles.samples = 12; S.cycles.use_denoising = True; S.cycles.max_bounces = 4
S.render.resolution_x, S.render.resolution_y = 540, 960; S.view_settings.view_transform = 'Standard'; S.view_settings.exposure = -0.9
S.render.filepath = '/home/claude/bl/r6.png'; t = time.time(); bpy.ops.render.render(write_still=True); print('RENDER', round(time.time() - t, 1))
