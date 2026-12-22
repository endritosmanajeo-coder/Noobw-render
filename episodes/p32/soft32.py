# soft32.py [every] [shots]: do carpets, tongues, doors and the plunger go through anybody? (the big checker only knows boxes and limbs)
import sys; EVERY = int(sys.argv[1]) if len(sys.argv) > 1 else 3; ONLY = sys.argv[2].split(',') if len(sys.argv) > 2 else None; sys.argv = ['shots.py', 'none']
exec(open('/home/claude/p32/shots.py').read().split("if MODE == 'events':")[0])
import touch as TC, time
PEOPLE = dict(noob=N, dad=DA, mom=MO, **FO)
SOFT = {'carpet': NH.carpet.o, 'tongue': XH.tongue.o}
def pts_of(o):
    n = len(o.data.vertices); co = np.empty(n * 3, np.float32); o.data.vertices.foreach_get('co', co); co = co.reshape(5, -1, 3); u = np.linspace(0, 4, 17); i = np.minimum(u.astype(int), 3); w = (u - i)[:, None, None]; g = co[i] * (1 - w) + co[i + 1] * w; g = g.reshape(-1, 3); M = np.array(o.matrix_world); return (M[:3, :3] @ g.T).T + M[:3, 3]
def depth(P, th):
    d = np.zeros(len(P))
    for C, A, H_ in zip(th.C, th.A, th.H): q = np.abs((P - C) @ A.T) - H_; d = np.maximum(d, -q.max(1))
    for p, r in zip(th.P, th.R): d = np.maximum(d, r - np.linalg.norm(P - p, axis=1))
    return d
RES = {}; t1 = time.time()
for i, (c, f_) in enumerate(SHOTS):
    if ONLY and f_.__name__ not in ONLY: continue
    for f in range(FB_[i], FB_[i + 1], EVERY):
        apply(f); bpy.context.view_layer.update()
        for sn, o in SOFT.items():
            if o.hide_render or o.matrix_world.translation.y < -500: continue
            P = pts_of(o)
            for nm, ch in PEOPLE.items():
                if ch.root.matrix_world.translation.y < -500: continue
                for th in TC.kid(ch, nm):
                    d = depth(P, th); k = int(d.argmax())
                    if d[k] > .07 and TC.seen(cam, P[k]): RES.setdefault((f_.__name__, sn, th.name), []).append((f, round(float(d[k]), 2)))
for k, v in RES.items(): print(k, v)
print('done', round(time.time() - t1), 's'); os._exit(0)
