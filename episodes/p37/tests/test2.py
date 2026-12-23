import sys, time, math; sys.path.insert(0, '/home/claude/bl')
exec(open('/home/claude/p37/test1.py').read().split("what = sys.argv[1]")[0])
sc.cycles.samples = 12; out = sys.argv[1]; F = CO.Face(3, CO.skin_mat()); print('face built', flush=True)
light((-14, -12, 12), (0, 0, -2), 2600, (.75, .86, 1), 5); light((13, 9, 9), (0, 0, -2), 4200, (.55, .75, 1), 4); light((3, -16, -14), (0, 0, -4), 500, (1, .72, .45), 6); T = (0, -1, -3.2)
sc.render.resolution_x, sc.render.resolution_y = 400, 560; ims = []
import cv2
for i, (k, p, l) in enumerate([(dict(), (0, -34, -2), 62), (dict(wide=1.6, smile=1.6), (0, -34, -2), 62), (dict(open=1.4, wide=1.3), (0, -34, -2), 62), (dict(open=.25, grin=1.5, smile=1.0, wide=1.5), (-20, -26, 1), 62)]):
    F.set(**k); view(p, T, l); sc.render.filepath = f'/dev/shm/p37/f{i}.png'; t0 = time.time(); bpy.ops.render.render(write_still=True); print('picture', i, round(time.time() - t0, 1), flush=True); ims.append(cv2.imread(f'/dev/shm/p37/f{i}.png'))
cv2.imwrite(out, np.hstack(ims), [cv2.IMWRITE_JPEG_QUALITY, 88])
