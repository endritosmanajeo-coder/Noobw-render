import sys, time, math; sys.path.insert(0, '/home/claude/bl')
exec(open('/home/claude/p37/test1.py').read().split("what = sys.argv[1]")[0])
import cv2
sc.cycles.samples = 8; out = sys.argv[1]; t0 = time.time(); B = CO.Body(2); B.make(); print('body', round(time.time() - t0, 1), 's', len(B.o.data.vertices)); lo = np.array([v.co for v in B.o.data.vertices]); print(lo.min(0).round(1), lo.max(0).round(1)); [print(k, B.J[k][0].round(1)) for k in ('wrist.L', 'upperarm01.L', 'spine03', 'root', 'foot.L')]
light((-60, -50, 50), (0, 10, -20), 60000, (.75, .86, 1), 20); light((50, 70, 50), (0, 10, 0), 160000, (.55, .75, 1), 20); light((10, -80, -60), (0, 0, -20), 12000, (1, .72, .45), 25)
sc.render.resolution_x, sc.render.resolution_y = 440, 640; ims = []
for i, (p, t, l) in enumerate([((0, -150, -10), (0, 0, -14), 50), ((-140, -40, 10), (0, 5, -14), 50), ((-70, 110, 40), (0, 5, -10), 50), ((0, -60, -70), (0, 0, -8), 34)]):
    view(p, t, l); cam.data.clip_end = 2000; sc.render.filepath = f'/dev/shm/p37/f{i}.png'; t0 = time.time(); bpy.ops.render.render(write_still=True); print('picture', i, round(time.time() - t0, 1), flush=True); ims.append(cv2.imread(f'/dev/shm/p37/f{i}.png'))
cv2.imwrite(out, np.hstack(ims), [cv2.IMWRITE_JPEG_QUALITY, 90])
