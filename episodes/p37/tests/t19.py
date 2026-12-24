import sys; sys.argv = ['shots.py', 'none', '0', '0', '720']
exec(open('/home/claude/p37/shots.py').read())
T = CUT['k2'] + 1.6; A = k2(T, 1.6, DUR['k2']); SKY.at(cam.location); bpy.context.view_layer.update(); rgb, dist = AI.grab(SC); C_ = AI.camera(cam, SC); q = []
for kw in (dict(), dict(reach=3000), dict(reach=1500), dict(hazed=1 / 900), dict(reach=3000, hazed=1 / 1200, wisp=.5)): t1 = time.time(); im = AI.grade(AIR.render(rgb, dist, C_, T, rain=0, moon=tuple(SKY.d), moonc=(.85, 1.05, 1.4), **kw)); print('OK', kw, round(time.time() - t1, 2)); q.append(im[440:900, 440:720])
cv2.imwrite(P + '/build/hz.jpg', np.hstack(q), [cv2.IMWRITE_JPEG_QUALITY, 92])
