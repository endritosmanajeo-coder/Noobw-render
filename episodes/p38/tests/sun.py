import sys; sys.argv_ = list(sys.argv); sys.argv = ['shots.py', 'none']; exec(open('/home/claude/p38/shots.py').read())
C = SC.cycles
def nosh():
    q = Vector((-.655, -.756)); o_ = []; bpy.context.view_layer.update()
    for k in 'LU':
        for o in W[k]['o']:
            p = o.matrix_world.translation
            if 'ground' in o.name or Vector((p.x, p.y)).dot(q) > 45: o_.append(o)
    return W['clouds'] + o_
NOSH = []
def sunmode(fast):
    global NOSH
    [setattr(o, 'visible_shadow', True) for o in NOSH]; NOSH = nosh() if fast else []; [setattr(o, 'visible_shadow', False) for o in NOSH]
    g, h = ('U', 'L') if W['up'] else ('L', 'U'); W['sunD'].light_linking.blocker_collection = None if fast else W[f'c{g}p']; W['sunU'].light_linking.blocker_collection = None if fast else W[f'c{h}']
def sv(T, fast):
    SC.render.resolution_x, SC.render.resolution_y = 360, 640; m, A = pose_(T); sunmode(fast); t = time.time(); rgb, dist = AI.grab(SC); t = time.time() - t; im = finish_(T, A, rgb, dist, AI.camera(cam, SC)); return im, t
R = []
for q in sys.argv_[1:]:
    s, u = q.split(':'); T = CUT[s] + float(u); a, ta = sv(T, False); b, tb = sv(T, True); d = cv2.absdiff(a, b).astype(float).mean(2); print(f'DIFF {q} old {ta:.1f} s new {tb:.1f} s mean {d.mean():.2f} big {(d > 24).mean() * 100:.2f} %', flush=True); cv2.putText(b, q, (6, 24), 0, .7, (0, 0, 0), 3); cv2.putText(b, q, (6, 24), 0, .7, (255, 255, 255), 1); R.append(np.vstack([a, b]))
cv2.imwrite('/home/claude/p38/t/sun.jpg', np.hstack([cv2.resize(r, (240, 854), interpolation=cv2.INTER_AREA) for r in R[:8]]), [1, 88]); cv2.imwrite('/home/claude/p38/t/sun2.jpg', np.hstack([cv2.resize(r, (240, 854), interpolation=cv2.INTER_AREA) for r in R[8:16]] or [R[0]]), [1, 88])
