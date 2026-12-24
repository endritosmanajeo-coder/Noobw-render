import sys; sys.argv = ['shots.py', 'none', '0', '0', '540']
exec(open('/home/claude/p37/shots.py').read()); SC.cycles.samples = 2; T = CUT['c2'] + 2.5; n, A = pose_(T); rgb, dist = AI.grab(SC); C_ = AI.camera(cam, SC); q = []
v = np.array([FTO.o.matrix_world @ p.co for p in FTO.o.data.vertices]); top = v[(v[:, 2] > 110) & (v[:, 2] < 200)]; lo, hi = v[(v[:, 2] > 108) & (v[:, 2] < 114)].mean(0), v[(v[:, 2] > 184) & (v[:, 2] < 192)].mean(0); print('LEG', lo.round(1), hi.round(1), flush=True)
for kw in (dict(), dict(soft=2.2), dict(movers=[AI.mover(tuple(lo), tuple(hi), r=13, rb=16, push=.5, gap=1.0, skin=1.0)]), dict(z0=122, z1=176, soft=2.2, wisp=1.6), dict(z0=138, z1=192, soft=3.0, density=.35)):
    A2 = {k: w for k, w in A.items() if k != 'mode'}; A2.update(kw); mv = A2.pop('movers', ()); q.append(AI.grade(AIR.render(rgb, dist, C_, T, lamps=NT.lampdata(H), movers=mv, **{k: w for k, w in A2.items() if k not in ('lamps', 'post', 'gain')})))
cv2.imwrite(P + '/build/c2var.jpg', np.hstack([cv2.resize(x[:560], (400, 415), interpolation=cv2.INTER_AREA) for x in q]), [cv2.IMWRITE_JPEG_QUALITY, 92]); print('VARIANTS READY')
