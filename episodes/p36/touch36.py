# touch36.py [every] [shots]: nobody inside anybody, for the slipper film (Noob, Mom, Granny, Socko, slippers, table, kitchen)
import sys; EVERY = int(sys.argv[1]) if len(sys.argv) > 1 else 4; ONLY = sys.argv[2].split(',') if len(sys.argv) > 2 else None; sys.argv = ['shots.py', 'none']
exec(open('/home/claude/p36/shots.py').read()); import touch as TC, collections; Th = TC.Thing
FU.Fur.comb = lambda s, *a, **k: None
def here(M_): return M_.translation.y > -880 or M_.translation.y < -920
def things(f_):
    R = []
    for nm, ch in (('noob', N), ('mom', MO), ('granny', GR)):
        if here(ch.root.matrix_world): R += TC.kid(ch, nm)
    if here(M.root.matrix_world):
        b = Th('socko.body', 'person', 'socko').balls(*TC.tube_balls(M.body)) if isinstance(TC.tube_balls(M.body), tuple) else None
        if b: R.append(b)
        h = Th('socko.head', 'person', 'socko'); U, L = M.up.matrix_world, M.dn.matrix_world
        for y0, y1, w, z in ((-3.0, -2.4, .95, .75), (-2.4, -.9, 1.32, 1.05), (-.9, .2, 1.25, 1.0), (.2, .6, .8, .6)): h.box(U, (-w, y0, .05), (w, y1, z), 1.0); h.box(L, (-w * .94, y0 + .15, -z * .62), (w * .94, y1, -.03), 1.0)
        R.append(h)
        for q in 'LR':
            for nm, t in (('arm', M.arm[q]), ('leg', M.leg[q])): R.append(Th(f'socko.{nm}{q}', 'person', 'socko').balls(*TC.tube_balls(t)))
        if not M.prey.o.hide_render: R.append(Th('stolen.sock', 'soft', 'socko').balls(*TC.tube_balls(M.prey)))
    for nm, s_ in (('slipper', SL), ('slipperL', SLF['L']), ('slipperR', SLF['R'])):
        if here(s_.root.matrix_world): R.append(Th(nm, 'thing', 'mom' if nm != 'slipper' else nm).box(s_.root.matrix_world, (-.45, -.9, .02), (.45, .8, .55), 1.0))
    if here(PH.e.matrix_world): pass
    if CUT[f_] >= CUT['s7']:
        T_ = KH['e'].matrix_world; R.append(Th('table', 'hard').box(T_, (-3.2, -1.45, 2.45), (3.2, 1.45, 2.74), 1.0)); R.append(Th('counter', 'hard').box(T_, (-8, 3.75, 0), (3.6, 6, 2.8), 1.0).box(T_, (4.2, 3.4, 0), (7.3, 6, 7.7), 1.0)); R.append(Th('backwall', 'hard').box(T_, (-8, 5.95, 0), (8, 6.6, 10), 1.0))
    return R
LIM = {('person', 'person'): .08, ('person', 'thing'): .10, ('person', 'hard'): .12, ('person', 'soft'): .12, ('thing', 'hard'): .05, ('thing', 'soft'): .08}
RES = collections.OrderedDict()
for i, (c, f_) in enumerate(SHOTS):
    if ONLY and f_.__name__ not in ONLY: continue
    for f in range(FB_[i], FB_[i + 1], EVERY):
        apply(f); bpy.context.view_layer.update()
        for d, a, b, at in TC.check(things(f_.__name__), LIM, ('mom*|slipper*',)): k = (f_.__name__, a, b); s_ = TC.seen(cam, at); r = RES.setdefault(k, [0, 0, 0, 0, None]); r[0] += 1; r[1] += s_; (r.__setitem__(2, d), r.__setitem__(3, f), r.__setitem__(4, tuple(round(float(q), 1) for q in at))) if d > r[2] else None
for (sh, a, b), r in RES.items(): print(f'{sh:4s} {a:14s} {b:14s} seen in {r[1]:2d} of {r[0]:2d} checks, deepest {r[2]:.2f} at picture {r[3]} place {r[4]}')
print('checked')
