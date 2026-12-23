import sys, time, math; sys.path.insert(0, '/home/claude/bl')
exec(open('/home/claude/p37/test1.py').read().split("what = sys.argv[1]")[0])
import cv2, human as HU
M = HU.Human(**CO.FACE); R = HU.Rig(M); s = 'L'; nm = R.names; hb = [i for i, n in enumerate(nm) if n.endswith('.L') and (n.startswith('finger') or n.startswith('metacarpal') or n.startswith('wrist') or n.startswith('lowerarm'))]; w = R.W[:, hb].sum(1); f = M.faces('body'); f = f[(w[f] > .5).all(1)]; print('hand faces', len(f)); J = {n: (R.h[i], R.t[i]) for i, n in enumerate(nm)}
for n in ('wrist.L', 'metacarpal2.L', 'finger3-1.L', 'finger3-2.L', 'finger3-3.L', 'finger1-1.L', 'finger1-3.L', 'finger5-3.L', 'lowerarm01.L'): print(n, J[n][0].round(3), J[n][1].round(3))
u, fc = HU.compact(M.v, f); v, F = HU.subdivide(M.v[u], fc, 3); W0 = J['wrist.L'][0]; d = CO.nrm(J['finger3-1.L'][0] - W0); l = CO.nrm(np.cross(np.cross(d, J['finger2-1.L'][0] - J['finger5-1.L'][0]), d)); up = np.cross(l, d); print('d', d.round(2), 'l', l.round(2), 'up', up.round(2))
X = ((v - W0) @ np.stack([l, -d, np.cross(l, -d)], 1)) * CO.HS; print(X.min(0).round(2), X.max(0).round(2)); me = bpy.data.meshes.new('h'); me.from_pydata(X.tolist(), [], F.tolist()); me.polygons.foreach_set('use_smooth', [True] * len(F)); o = bpy.data.objects.new('h', me); sc.collection.objects.link(o); m = bpy.data.materials.new('m'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.35, .36, .33, 1); me.materials.append(m)
light((-14, -10, 16), (0, -3, 0), 3000, (.75, .86, 1), 5); light((12, 14, 9), (0, -3, 0), 3600, (.55, .75, 1), 4); light((3, -18, -8), (0, -5, -3), 800, (1, .72, .45), 6); sc.cycles.samples = 8; sc.render.resolution_x, sc.render.resolution_y = 480, 560; ims = []
for i, (p, t, l_) in enumerate([((0, -5, 26), (0, -3.5, 0), 62), ((-20, -14, 6), (0, -3.5, 0), 60), ((0, -22, 5), (0, -4, 0), 62)]):
    view(p, t, l_); sc.render.filepath = f'/dev/shm/p37/m{i}.png'; bpy.ops.render.render(write_still=True); ims.append(cv2.imread(f'/dev/shm/p37/m{i}.png'))
cv2.imwrite('/home/claude/p37/build/hand3.jpg', np.hstack(ims), [cv2.IMWRITE_JPEG_QUALITY, 90])
