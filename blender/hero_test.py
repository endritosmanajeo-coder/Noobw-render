import bpy, math, sys, time
sys.path.insert(0, '/home/claude/bl'); from noobw_rig import *
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
kinds = ['happy', 'worried', 'scared', 'angry', 'shocked', 'smug']
rigs = []
for i, k in enumerate(kinds[:3]):
    r = build_noobw((i * 5.2 - 5.2, 0, 0), f'n{i}'); r['set_face'](k); rigs.append(r)
pose(rigs[0], armR=0, armRz=-2.4, head=(0, 0, 0.15), legL=0.12, legR=-0.12)                 # happy wave-ish
pose(rigs[1], armL=-0.5, armR=-0.5, armLz=0.08, armRz=-0.08, head=(0.18, 0, -0.12))             # worried, shrinking
pose(rigs[2], armL=-1.2, armR=-1.2, armLz=-0.2, armRz=0.2, head=(-0.15, 0, 0), legL=0.35, legR=-0.25)   # scared, arms up
bpy.ops.mesh.primitive_plane_add(size=300); g = bpy.context.object; gm = bpy.data.materials.new('base'); gm.use_nodes = True; nt = gm.node_tree; b = nt.nodes['Principled BSDF']
br = nt.nodes.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = 75; br.inputs['Mortar Size'].default_value = 0.012; br.offset = 0; br.squash = 1
for k in ('Color1', 'Color2'): br.inputs[k].default_value = (*srgb('#a3a2a5'), 1)
br.inputs['Mortar'].default_value = (*srgb('#8a898c'), 1); nt.links.new(br.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.6; g.data.materials.append(gm)
Wd = bpy.data.worlds.new('w'); S.world = Wd; Wd.use_nodes = True; sky = Wd.node_tree.nodes.new('ShaderNodeTexSky'); Wd.node_tree.links.new(sky.outputs['Color'], Wd.node_tree.nodes['Background'].inputs['Color'])
Wd.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.12
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sun.data.energy = 3.0; sun.data.angle = 0.08; sun.data.color = (1, 0.95, 0.88); sun.rotation_euler = (math.radians(52), 0, math.radians(-30)); S.collection.objects.link(sun)
rim = bpy.data.objects.new('rim', bpy.data.lights.new('rim', 'AREA')); rim.data.energy = 900; rim.data.size = 6; rim.data.color = (0.75, 0.85, 1); rim.location = (2, 8, 7); S.collection.objects.link(rim)
rim.rotation_euler = (Vector((0, 0, 3)) - rim.location).to_track_quat('-Z', 'Y').to_euler()
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); S.collection.objects.link(cam); cam.location = (1.0, -17.5, 4.2); cam.data.lens = 50
cam.rotation_euler = (Vector((0, 0, 3.0)) - cam.location).to_track_quat('-Z', 'Y').to_euler(); S.camera = cam
cam.data.dof.use_dof = True; cam.data.dof.focus_distance = 17.6; cam.data.dof.aperture_fstop = 4
S.render.engine = 'CYCLES'; S.cycles.samples = 12; S.cycles.use_denoising = True; S.cycles.max_bounces = 4
S.render.resolution_x, S.render.resolution_y = 960, 540; S.view_settings.view_transform = 'Standard'; S.view_settings.exposure = -0.75
S.render.filepath = '/home/claude/bl/hero.png'; t = time.time(); bpy.ops.render.render(write_still=True); print('RENDER', round(time.time() - t, 1))
