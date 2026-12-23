# touch35.py [every] [shots]: nobody inside anybody, for the cinema (Noob, the furry giant, the six monsters who wait, buckets, seats)
import sys; EVERY = int(sys.argv[1]) if len(sys.argv) > 1 else 4; ONLY = sys.argv[2].split(',') if len(sys.argv) > 2 else None; sys.argv = ['shots.py', 'none']
exec(open('/home/claude/p35/shots.py').read()); import touch as TC, collections; Th = TC.Thing
FU.Fur.comb = lambda s, *a, **k: None                                          # the hairs are not measured, the bodies are
def here(M): return M.translation.y > -500
PARTS = ('head', 'jaw', 'chest', 'belly', 'upperarm', 'forearm', 'hand', 'thigh', 'shin', 'foot')
def things():
    R = []; seen_ = set()
    for nm, ch in (('noob', N), ('mom', MO)):
        if here(ch.root.matrix_world): R += TC.kid(ch, nm)
    if here(CL.root.matrix_world):
        M = CL.body.matrix_world; b = Th('giant.body', 'giant', 'giant')
        for z0, z1, x, y in ((.3, 1.2, 1.7, 1.45), (1.2, 2.3, 1.85, 1.55), (2.3, 3.5, 1.82, 1.5), (3.5, 4.6, 1.65, 1.38), (4.6, 5.5, 1.42, 1.2), (5.5, 6.3, 1.05, .9)): b.box(M, (-x, -y, z0), (x, y, z1), 1.0)
        R.append(b); a = Th('giant.arms', 'giant', 'giant')
        for sd, (sh, el, ha, sx) in CL.arm.items(): a.box(sh.matrix_world, (-.48, -.48, -1.8), (.48, .48, .1), 1.0); a.box(el.matrix_world, (-.48, -.48, -1.75), (.48, .48, .05), 1.0); a.box(ha.matrix_world, (-.45, -.3, -.8), (.45, .2, 0), 1.0)
        R.append(a); f = Th('giant.feet', 'giant', 'giant'); [f.box(CL.root.matrix_world, (sx * 1.15 - .6, -2.5, .05), (sx * 1.15 + .6, -.5, .8), 1.0) for sx in (-1, 1)]; R.append(f)
    for i, (M_, B_, x, r, _) in enumerate(AUD):
        if not here(M_.root.matrix_world): continue
        nm = f'wait{i}.{M_.FILE if False else ("tall", "stitch", "hollow", "arms", "tall2", "stitch2")[i]}'; t = Th(nm, 'crowd', nm)
        for n, o in M_.o.items():
            if o.type == 'MESH' and any(n.startswith(p_) for p_ in PARTS): lo, hi = TC.local_box(o); t.box(o.matrix_world, lo, hi, .70)
        R.append(t)
    for nm, e, s_ in (('bucket', BK, 1), ('bigbucket', BK2, 1)):
        if here(e.matrix_world): R.append(Th(nm, 'thing').box(e.matrix_world, (-.42, -.42, .05), (.42, .42, 1.02), 1.0))
    q = Th('seats', 'seat')
    for (r, k), e in H['seats'].items():
        if e.get('on', True) and r <= 3 and abs(k) <= 3: q.box(e.matrix_world, (-1.0, .78, .9), (1.0, 1.10, 3.2), 1.0); [q.box(e.matrix_world, (s1 * 1.27 - .14, -.8, 1.3), (s1 * 1.27 + .14, .7, 1.6), 1.0) for s1 in (-1, 1)]
    if q.C: R.append(q)
    return R
LIM = {('person', 'giant'): .10, ('person', 'crowd'): .04, ('giant', 'crowd'): .15, ('crowd', 'crowd'): .15, ('person', 'thing'): .16, ('giant', 'thing'): .20, ('crowd', 'thing'): .05, ('person', 'seat'): .22, ('giant', 'seat'): .25, ('crowd', 'seat'): .25}
LIM.update({(b, a): v for (a, b), v in list(LIM.items())}); RES = collections.OrderedDict()
print({k: v.kind for k, v in ((t.name, t) for t in things())}, sorted(AUD[0][0].o)[:60])
for i, (c, f_) in enumerate(SHOTS):
    if ONLY and f_.__name__ not in ONLY: continue
    for f in range(FB_[i], FB_[i + 1], EVERY):
        apply(f); bpy.context.view_layer.update()
        for d, a, b, at in TC.check(things(), LIM, ()): k = (f_.__name__, a, b); s_ = TC.seen(cam, at); r = RES.setdefault(k, [0, 0, 0, 0, None]); r[0] += 1; r[1] += s_; (r.__setitem__(2, d), r.__setitem__(3, f), r.__setitem__(4, tuple(round(float(q), 1) for q in at))) if d > r[2] else None
for (sh, a, b), r in RES.items(): print(f'{sh:4s} {a:14s} {b:14s} seen in {r[1]:2d} of {r[0]:2d} checks, deepest {r[2]:.2f} at picture {r[3]} place {r[4]}')
print('checked')
