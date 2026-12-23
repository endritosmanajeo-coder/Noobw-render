# touch37.py: is anybody inside somebody or something? No pictures, only geometry. python3 touch37.py [shots]
import sys; WANT = sys.argv[1:]; sys.argv = ['shots.py', 'none', '0', '0', '120']
exec(open('/home/claude/p37/shots.py').read()); from mathutils.bvhtree import BVHTree
def tree(obs):
    V, F = [], []
    for o in obs:
        if o.type != 'MESH' or o.hide_render or not len(o.data.polygons): continue
        n = len(V); M = o.matrix_world; V += [M @ v.co for v in o.data.vertices]; F += [tuple(n + i for i in p.vertices) for p in o.data.polygons]
    return (BVHTree.FromPolygons(V, F), V) if F else None
def deep(a, b):
    """how far points of a are inside b"""
    m = 0.0; bt = b[0]
    for v in a[1][::3]:
        h = bt.find_nearest(v, 1.0)
        if h[0] is not None and (v - h[0]).dot(h[1]) < 0 and h[3] > m:
            # really inside: a ray upwards hits an odd number of times
            c, p = 0, v.copy()
            for _ in range(12):
                q = bt.ray_cast(p, Vector((.013, .021, 1)).normalized())
                if q[0] is None: break
                c += 1; p = q[0] + Vector((.00013, .00021, .01))
            if c % 2: m = h[3]
    return m
KITO = [o for o in KIT if o.type == 'MESH' and max(o.dimensions) < 9]
for n, f in SHOTS:
    if WANT and n not in WANT: continue
    t = .04; W = {}
    while t < DUR[n]:
        T = CUT[n] + t; f(T, t, DUR[n]); bpy.context.view_layer.update(); G = {k: tree(obs) for k, obs in KOB.items()}; X = dict(hand=tree(HN.all), foot=tree([FTO.o]), tram=tree(TRO), rope=tree([HR.S.o]) if not HR.S.o.hide_render else None); E = {**{k: v for k, v in G.items() if v}, **{k: v for k, v in X.items() if v}}; ks = list(E)
        for i, a in enumerate(ks):
            if a not in G: continue
            for b in ks[i + 1:]:
                if E[a][0].overlap(E[b][0]): d = max(deep(E[a], E[b]), deep(E[b], E[a])); W[(a, b)] = max(W.get((a, b), (0, 0)), (round(d, 2), round(t, 2)))
        if not KITO[0].hide_render:
            for a in G:
                if not G[a]: continue
                for o in KITO:
                    if o.hide_render: continue
                    tr = tree([o])
                    if tr and G[a][0].overlap(tr[0]): d = deep(tr, G[a]); d = max(d, deep(G[a], tr)); W[(a, o.name)] = max(W.get((a, o.name), (0, 0)), (round(d, 2), round(t, 2)))
        t += .30
    print('TOUCH', n, {f'{a}-{b}': v for (a, b), v in W.items() if v[0] > .06} or 'ok', flush=True)
