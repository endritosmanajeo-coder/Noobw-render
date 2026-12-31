# sim55.py : 923 bones fall down once (Bullet), the result is kept in build/fall.npz
import os; os.environ.update(PCT='30', SPP='2', PRE='FAST')
import sys, time; sys.argv = ['x', 'none']; s = open('/home/claude/p55/shots.py').read(); exec(s[:s.index("\ntk = lambda")]); T0 = CUT['s13']; park(); fallpose(T0); G.draw(); bpy.context.view_layer.update(); M0 = G.M.copy(); B0_ = np.linalg.inv(M0[G.bs]) @ G.B; p0, q0, s0_ = quat(M0); t0 = time.time()
sc = bpy.data.scenes.new('sim'); bpy.context.window.scene = sc if bpy.context.window else sc; vl = sc.view_layers[0]
with bpy.context.temp_override(scene=sc, view_layer=vl): bpy.ops.rigidbody.world_add()
rw = sc.rigidbody_world; act = bpy.data.collections.new('act'); rw.collection = act; sc.gravity = (0, 0, -34.0); rw.substeps_per_frame = 14; rw.solver_iterations = 14; sc.render.fps = 24
dirs = np.random.default_rng(1).normal(0, 1, (26, 3)); dirs /= np.linalg.norm(dirs, axis=1)[:, None]; HU = {}
def hull(k):
    if k not in HU: V = np.array([v.co[:] for v in NINE.pt.me[k].vertices]); c = .5 * (V.max(0) + V.min(0)); ix = np.unique(((V - c) @ dirs.T).argmax(0)); me = D.meshes.new('h_' + k); me.from_pydata((c + (V[ix] - c) * .74).tolist(), [], [(0, 1, 2)]); HU[k] = me
    return HU[k]
rn = np.random.default_rng(4); P_ = []; eyes = {i for q in G.ey for i in q}
for i in range(G.n):
    if i in eyes: P_.append(None); continue
    o = D.objects.new('sim', hull(G.nm[i])); sc.collection.objects.link(o); o.matrix_world = Matrix(M0[i].tolist()); act.objects.link(o); b = o.rigid_body; b.collision_shape = 'CONVEX_HULL'; b.mass = 60 if i == G.sk else 12 if i == G.jw else .6; b.friction = .75; b.restitution = .12; b.use_margin = True; b.collision_margin = .012; b.collision_collections = [j == (1 if i == G.sk else 2) for j in range(20)]; b.linear_damping = .10; b.angular_damping = .12; P_.append(o)
def box(a, b, fr=.8):
    a, b = np.array(a, float), np.array(b, float); c = .5 * (a + b); h = .5 * (b - a); me = D.meshes.new('c'); me.from_pydata([tuple(h * (x, y, z)) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); o = D.objects.new('col', me); sc.collection.objects.link(o); o.location = c; act.objects.link(o); q = o.rigid_body; q.type = 'PASSIVE'; q.collision_shape = 'BOX'; q.collision_collections = [j in (1, 2) for j in range(20)]; q.friction = fr; q.restitution = .1; q.use_margin = True; q.collision_margin = .01
box((-14, -10, -2), (9, 11, 0)); box((-1.55, -1.75, 0), (5.55, 6.6, 2.72)); box((-1.9, -2.0, 0), (5.9, -1.5, 2.55)); box((-1.9, 6.3, 0), (5.9, 6.9, 5.2)); box((5.7, 4.9, 0), (7.6, 6.7, 3.75)); box((-9, 7.0, 0), (9, 8.5, 11)); box((8.1, -10, 0), (9.5, 8, 11)); box((-9.6, -.6, 0), (-8.0, 8, 11)); box((-9.6, -10, 0), (-8.0, -4.4, 11)); box((4.2, -6.2, 0), (6.0, -4.4, 1.9)); box((-10, -10.5, 0), (9, -9.2, 11)); box((.95, 2.45, 1.5), (3.05, 4.4, 4.05)); box((1.2, 2.45, 4.0), (2.8, 4.1, 5.75))
me = D.meshes.new('hump'); u = np.linspace(0, 2 * PI, 14, endpoint=False); vv = [(1.55 * math.cos(a) * math.cos(b), 2.7 * math.sin(a) * math.cos(b), 1.55 * math.sin(b)) for b in (-.6, 0, .5, 1.0, 1.5) for a in u]; me.from_pydata(vv, [], [(0, 1, 2)]); o = D.objects.new('hump', me); sc.collection.objects.link(o); o.location = (2.0, 1.45, 2.65); act.objects.link(o); o.rigid_body.type = 'PASSIVE'; o.rigid_body.collision_shape = 'CONVEX_HULL'; o.rigid_body.collision_collections = [j in (1, 2) for j in range(20)]; o.rigid_body.friction = .8
me = D.meshes.new('wedge'); me.from_pydata([(.7, 2.2, 5.0), (.7, 5.4, 5.0), (.7, 2.2, 6.5), (.7, 5.4, 6.5), (3.1, 2.2, 5.0), (3.1, 5.4, 5.0), (3.1, 2.2, 5.3), (3.1, 5.4, 5.3)], [], [(0, 1, 2)]); o = D.objects.new('wedge', me); sc.collection.objects.link(o); act.objects.link(o); o.rigid_body.type = 'PASSIVE'; o.rigid_body.collision_shape = 'CONVEX_HULL'; o.rigid_body.collision_collections = [j in (1, 2) for j in range(20)]; o.rigid_body.friction = .15
NF = 96; rw.point_cache.frame_start = 1; rw.point_cache.frame_end = NF + 1; sc.frame_start = 1; sc.frame_end = NF + 1; OP, OQ = [], []; print('SEC ready', round(time.time() - t0, 1), flush=True)
for f in range(1, NF + 1):
    sc.frame_set(f); dg = vl.depsgraph; dg.update(); p = np.zeros((G.n, 3)); q = np.zeros((G.n, 4)); q[:, 0] = 1
    for i, o in enumerate(P_):
        if o is None: continue
        m = o.evaluated_get(dg).matrix_world; a, b, _ = m.decompose(); p[i] = a; q[i] = b
    OP.append(p); OQ.append(q)
    if f % 24 == 0: print('SEC', f, round(time.time() - t0, 1), 'mean z', round(float(p[:, 2].mean()), 2), flush=True)
OP, OQ = np.array(OP), np.array(OQ)
rel = {i: np.linalg.inv(M0[G.sk]) @ M0[i] for i in eyes}
for f in range(NF):
    W = unquat(OP[f][G.sk:G.sk + 1], OQ[f][G.sk:G.sk + 1], s0_[G.sk:G.sk + 1])[0]
    for i in eyes: a, b, _ = quat((W @ rel[i])[None]); OP[f][i] = a[0]; OQ[f][i] = b[0]
np.savez_compressed(P + '/build/fall.npz', p=OP.astype(np.float32), q=OQ.astype(np.float32), s=s0_.astype(np.float32), b=B0_); print('SEC saved', round(time.time() - t0, 1), 'skull ends', OP[-1][G.sk].round(2), 'on the bed', int(((OP[-1][:, 2] > 2.6)).sum()), 'lost', int((OP[-1][:, 2] < -.5).sum()))
