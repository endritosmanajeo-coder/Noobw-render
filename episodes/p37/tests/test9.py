import sys, time, math; sys.path.insert(0, '/home/claude/bl')
exec(open('/home/claude/p37/test1.py').read().split("what = sys.argv[1]")[0])
import cv2
sc.cycles.samples = 8; out = sys.argv[1]; H = CO.Hand2(1, 3); W = CO.world((4, 112, 66), rx=-4); goals = {0: (-15, 24, 23.5), 1: (-1, 13, .6), 2: (16, 22, 24.5), 3: (19, 46, 24)}; t0 = time.time(); c, s_ = H.reach(W, goals); t1 = time.time(); T_ = H.pose(W, c, s_, fore=(-52, 0)); print('ik', round(t1 - t0, 2), 'pose', round(time.time() - t1, 2)); [print(i, np.round(T_[i], 1), g) for i, g in goals.items()]; print([np.round(q) for q in c], np.round(s_))
bpy.ops.mesh.primitive_plane_add(size=600); g = bpy.data.materials.new('g'); g.use_nodes = True; g.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.04, .05, .06, 1); g.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .35; bpy.context.object.data.materials.append(g)
for y in range(-10, 110, 14):
    for q in (-1, 1): bpy.ops.mesh.primitive_cube_add(size=1, location=(q * 17.8, y, 11)); o = bpy.context.object; o.scale = (13, 12.5, 22 + (y * 7 % 5)); o.data.materials.append(g)
bpy.ops.mesh.primitive_cube_add(size=1, location=(1, 6, 2.1)); bpy.context.object.scale = (1.4, .8, 4.2)
light((-120, 260, 200), (0, 40, 30), 9e6, (.62, .76, 1), 40); light((60, -60, 90), (0, 40, 30), 1.2e6, (.6, .75, 1), 60)
for y in range(-10, 110, 24): l = bpy.data.lights.new('p', 'POINT'); l.energy = 2600; l.color = (1, .62, .3); o = bpy.data.objects.new('p', l); o.location = (-7.9, y, 9); sc.collection.objects.link(o)
sc.render.resolution_x, sc.render.resolution_y = 440, 780; ims = []
for i, (p, t, l) in enumerate([((0, -22, 3), (0, 30, 24), 25), ((-3, -4, 1.6), (0, 14, 6), 28), ((90, -60, 90), (0, 50, 30), 34), ((0, 60, 1.6), (0, 10, 12), 24)]):
    view(p, t, l); cam.data.clip_end = 2000; sc.render.filepath = f'/dev/shm/p37/h{i}.png'; t0 = time.time(); bpy.ops.render.render(write_still=True); print('picture', i, round(time.time() - t0, 1), flush=True); ims.append(cv2.imread(f'/dev/shm/p37/h{i}.png'))
cv2.imwrite(out, np.hstack(ims), [cv2.IMWRITE_JPEG_QUALITY, 90])
