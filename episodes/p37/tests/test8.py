import sys, time, math; sys.path.insert(0, '/home/claude/bl')
exec(open('/home/claude/p37/test1.py').read().split("what = sys.argv[1]")[0])
import cv2
t0 = time.time(); H = CO.Hand2(1, int(sys.argv[2]) if len(sys.argv) > 2 else 4); print('hand', len(H.X0), round(time.time() - t0, 1), 's'); t0 = time.time(); H.pose(np.eye(4)); print('pose', round(time.time() - t0, 2)); print('tips', [q.round(1) for q in H.tips(H.B)]); print('lat', [q.round(2) for q in H.lat])
light((-14, -10, 16), (0, -4, 0), 3000, (.75, .86, 1), 5); light((12, 14, 9), (0, -4, 0), 3600, (.55, .75, 1), 4); light((3, -22, -8), (0, -7, -3), 800, (1, .72, .45), 6); sc.cycles.samples = 8; sc.render.resolution_x, sc.render.resolution_y = 440, 600; ims = []
for i, (p, t, l_) in enumerate([((0, -34, 12), (0, -6, -2), 52), ((-26, -16, 6), (0, -6, -2), 52), ((3, -19, 1.5), (.6, -9.5, -3.0), 52), ((0, -8, 28), (0, -5, 0), 45)]):
    view(p, t, l_); sc.render.filepath = f'/dev/shm/p37/m{i}.png'; t0 = time.time(); bpy.ops.render.render(write_still=True); print('picture', i, round(time.time() - t0, 1)); ims.append(cv2.imread(f'/dev/shm/p37/m{i}.png'))
cv2.imwrite(sys.argv[1], np.hstack(ims), [cv2.IMWRITE_JPEG_QUALITY, 90])
