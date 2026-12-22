# touch34.py [every] [shots]: nobody inside anybody, for the living room with the giant head
import sys; EVERY = int(sys.argv[1]) if len(sys.argv) > 1 else 3; ONLY = sys.argv[2].split(',') if len(sys.argv) > 2 else None; sys.argv = ['shots.py', 'none']
exec(open('/home/claude/p34/shots.py').read()); import touch as TC, collections; Th = TC.Thing
def here(M): return M.translation.y > -500
def things():
    R = []
    for nm, ch in (('noob', N), ('dad', DA), ('mom', MO)):
        if here(ch.root.matrix_world): R += TC.kid(ch, nm)
    if here(TM.root.matrix_world):
        h = TM.o['head']; t = Th('tall.head', 'person', 'tall').box(h.matrix_world, (-.33, -.44, 1.55), (.33, .40, 3.0), .9).box(h.matrix_world, (-.13, -.13, .1), (.13, .13, 1.6), 1.); R.append(t); b = Th('tall.body', 'person', 'tall')
        for k in ('upperarm.L', 'upperarm.R', 'forearm.L', 'forearm.R', 'chest', 'belly'): o = TM.o[k]; lo, hi = TC.local_box(o); b.box(o.matrix_world, lo, hi, .72)
        R.append(b)
    if here(GH.h.matrix_world) and not GH.h.hide_render: M = GH.h.matrix_world; R.append(Th('giant.head', 'giant', 'giant').box(M, (-.35, -.46, 1.58), (.35, .52, 3.05), .93).box(M, (-.58, -.10, 2.66), (.58, .26, 2.90), .95)); R.append(Th('giant.neck', 'giant', 'giant').balls([tuple(c) for c in GH.C[6:]], float(np.median(GH.r_)) * .95))
    R.append(Th('sofa', 'thing').box(Matrix.Translation((1.6, 5.45, 0)), (-3.8, -1.45, .3), (3.8, 1.4, 1.66)).box(Matrix.Translation((1.6, 6.4, 0)), (-3.8, -.45, .3), (3.8, .45, 3.6))); R.append(Th('door', 'thing').box(H['door'].matrix_world, (-.10, -3.25, .1), (.10, -.02, 7.5), .95)); R.append(Th('stand', 'thing').balls([(-3.75, 3.1, z) for z in (.4, 1.2, 2.0, 2.8, 3.6, 4.4)], .55)); R.append(Th('wall', 'wall').box(Matrix.Translation((-8.35, 0, 0)), (-.3, -9, 0), (.3, -4.25, 9.7)).box(Matrix.Translation((-8.35, 0, 0)), (-.3, -.85, 0), (.3, 7, 9.7)).box(Matrix.Translation((-8.35, 0, 0)), (-.3, -4.3, 7.65), (.3, -.8, 9.7)))
    for n, e in PH.items():
        if here(e.matrix_world): R.append(Th('photo_' + n, 'photo').box(e.matrix_world, (-.75, -.03, -.9), (.75, .03, .9)))
    return R
LIM = {('person', 'person'): .10, ('person', 'giant'): .12, ('person', 'thing'): .35, ('giant', 'thing'): .30, ('giant', 'wall'): .20, ('person', 'wall'): .15, ('person', 'photo'): .25, ('giant', 'photo'): .05}; RES = collections.OrderedDict()
for i, (c, f_) in enumerate(SHOTS):
    if ONLY and f_.__name__ not in ONLY: continue
    for f in range(FB_[i], FB_[i + 1], EVERY):
        apply(f); bpy.context.view_layer.update()
        for d, a, b, at in TC.check(things(), LIM, ('mom*|sofa', 'mom*|photo*')): k = (f_.__name__, a, b); s_ = TC.seen(cam, at); r = RES.setdefault(k, [0, 0, 0, 0, None]); r[0] += 1; r[1] += s_; (r.__setitem__(2, d), r.__setitem__(3, f), r.__setitem__(4, tuple(round(float(q), 1) for q in at))) if d > r[2] else None
for (sh, a, b), r in RES.items(): print(f'{sh:4s} {a:14s} {b:14s} seen in {r[1]:2d} of {r[0]:2d} checks, deepest {r[2]:.2f} at picture {r[3]} place {r[4]}')
print('checked')
