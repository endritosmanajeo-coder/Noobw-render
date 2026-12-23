import sys, time, math; sys.path.insert(0, '/home/claude/bl')
exec(open('/home/claude/p37/test1.py').read().split("what = sys.argv[1]")[0])
import cv2
sc.cycles.samples = 6; out = sys.argv[1]; H = CO.Hand2(1, 3)
bpy.ops.mesh.primitive_plane_add(size=900); g = bpy.data.materials.new('g'); g.use_nodes = True; g.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.05, .06, .07, 1); g.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .3; bpy.context.object.data.materials.append(g)
for y in range(-10, 110, 14):
    for q in (-1, 1): bpy.ops.mesh.primitive_cube_add(size=1, location=(q * 17.8, y, 11)); o = bpy.context.object; o.scale = (13, 12.5, 22 + (y * 7 % 5)); o.data.materials.append(g)
bpy.ops.mesh.primitive_cube_add(size=1, location=(1, 6, 2.1)); bpy.context.object.scale = (1.4, .8, 4.2)
light((-140, 320, 260), (0, 40, 30), 9e6, (.62, .76, 1), 40); light((60, -60, 90), (0, 40, 30), 6e5, (.6, .75, 1), 60)
for y in range(-10, 110, 24): l = bpy.data.lights.new('p', 'POINT'); l.energy = 2600; l.color = (1, .62, .3); o = bpy.data.objects.new('p', l); o.location = (-7.9, y, 9); sc.collection.objects.link(o)
sc.render.resolution_x, sc.render.resolution_y = 440, 780; ims = []
# 1 fingers on the roofs  2 one finger in the street in front of him  3 the hand closes round the camera, we look down  4 the same, later
W1 = CO.world((3, 104, 58), rx=4); G1 = {0: (-16, 24, 23.5), 1: (-14, 6, 23), 2: (15.5, 12, 24), 3: (17, 36, 24)}
W2 = CO.world((6, 92, 44), rx=6); G2 = {0: (-1.5, 9.4, 3.2), 1: (15.8, 4, 24), 2: (17, 22, 24.5), 3: (19, 40, 24)}
def shot(i, W, G, fore, cp, ct, ln, curl=None):
    if G: c, s_ = H.reach(W, G); t = H.pose(W, c, s_, fore=fore); print(i, [(k, np.round(t[k], 1).tolist(), G[k]) for k in G])
    else: H.pose(W, *curl, fore=fore)
    view(cp, ct, ln); cam.data.clip_end = 2000; sc.render.filepath = f'/dev/shm/p37/h{i}.png'; bpy.ops.render.render(write_still=True); ims.append(cv2.imread(f'/dev/shm/p37/h{i}.png'))
shot(0, W1, G1, (58, 0), (0, -26, 2.6), (0, 30, 27), 25); shot(1, W2, G2, (60, 0), (-7.5, 3.2, 2.9), (0, 7.8, 3.3), 30)
W3 = CO.world((0, 34, 60), rx=0); C3 = ([(8, 62, 40), (4, 66, 42), (6, 64, 40), (12, 58, 40)], [6, 0, -4, -8], (40, 40, 40)); shot(2, W3, None, (60, 0), (1.5, 0, 57), (1.5, 1.5, 0), 17, C3); C4 = ([(-10, 55, 40), (-14, 56, 42), (-8, 60, 40), (0, 50, 40)], [14, 4, -8, -18], (10, 30, 30)); shot(3, W3, None, (60, 0), (1.5, 0, 57), (1.5, 1.5, 0), 17, C4)
cv2.imwrite(out, np.hstack(ims), [cv2.IMWRITE_JPEG_QUALITY, 88])
