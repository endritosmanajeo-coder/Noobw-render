import sys, time, math; sys.path.insert(0, '/home/claude/bl')
exec(open('/home/claude/p37/test1.py').read().split("what = sys.argv[1]")[0])
import cv2
sc.cycles.samples = 12; out = sys.argv[1]; F = CO.Face(3, CO.skin_mat()); print('face built', flush=True)
light((-14, -12, 12), (0, 0, -2), 3000, (.75, .86, 1), 5); light((13, 9, 9), (0, 0, -2), 4600, (.55, .75, 1), 4); light((3, -16, -14), (0, 0, -4), 700, (1, .72, .45), 6); T = (0, -1, -4.2)
sc.render.resolution_x, sc.render.resolution_y = 440, 640; ims = []
V = [(dict(wide=1.6, wide_mouth=1.0, smile=.5), (0, -34, -3), T, 62), (dict(open=1.5, wide=1.4), (0, -34, -3), T, 62), (dict(open=.35, wide=1.6, wide_mouth=1.25, smile=.6), (-13, -26, -16), (0, -1, -4), 62), (dict(wide=1.5), (-3.2, -9.5, 0), (-1.0, -2, -.8), 62)]
if len(sys.argv) > 2: V = [V[int(i)] for i in sys.argv[2].split(',')]
for i, (k, p, t, l) in enumerate(V):
    F.set(**k); view(p, t, l); sc.render.filepath = f'/dev/shm/p37/f{i}.png'; t0 = time.time(); bpy.ops.render.render(write_still=True); print('picture', i, round(time.time() - t0, 1), flush=True); ims.append(cv2.imread(f'/dev/shm/p37/f{i}.png'))
cv2.imwrite(out, np.hstack(ims), [cv2.IMWRITE_JPEG_QUALITY, 90])
