# touch33.py [every] [shots]: the collision checker for the Santa video (every n-th picture)
import sys; EVERY = int(sys.argv[1]) if len(sys.argv) > 1 else 4; ONLY = sys.argv[2].split(',') if len(sys.argv) > 2 else None; sys.argv = ['shots.py', 'none']
exec(open('/home/claude/p33/shots.py').read())
import touch as TC
PEOPLE = dict(noob=N, dad=DA, mom=MO, santa=SA, **FO); far = lambda M: M.translation.y < -500
def vis(o): return o is not None and not o.hide_render and o.matrix_world.translation.y > -500
PR = {}
for nm, v in H.get('props', {}).items():
    if nm in ('puddle', 'manhole', 'hopscotch', 'pigeons', 'kite'): continue
    for n_, o in enumerate(v if isinstance(v, (list, tuple)) else [v]): PR[f'{nm}{n_}'] = [q for q in [o] + list(o.children_recursive) if q.type == 'MESH']
def things():
    T_ = []
    for nm, ch in PEOPLE.items():
        if far(ch.root.matrix_world): continue
        T_ += TC.kid(ch, nm)
    for k, w in WA.items():
        if w.e.matrix_world.translation.y > -500: h = HO[k]; Q = Thing_(f'house{k}', 'house'); W_ = h['W'] if isinstance(h, dict) and 'W' in h else 12.4; T_.append(Q.box(w.e.matrix_world, (-W_ / 2, -6.0, .3), (W_ / 2, 6.0, 15.0), .97))
        if not w.legs.f[0].hide_render:
            for q in (0, 1): t = Thing_(f'shoe{k}{"LR"[q]}', 'shoe', f'house{k}'); lo, hi = TC.local_box(w.legs.f[q]); t.box(w.legs.f[q].matrix_world, lo, (hi[0], hi[1], min(hi[2], 1.3)), .92); p, r = TC.tube_balls(w.legs.t[q], 1); t.balls(p[2:-2], r); T_.append(t)
    if XH.e.matrix_world.translation.y > -500:
        t = Thing_('bad_house', 'house'); t.box(XH.e.matrix_world, (-6.0, -6.0, .3), (6.0, 6.0, 8.5), .97); T_.append(t)
        for i, l in enumerate(XH.legs):
            if not l.o.hide_render: p, r = TC.tube_balls(l, 1); t = Thing_(f'bad_leg{i}', 'badleg', 'bad_house'); t.balls(p[3:-1], r); T_.append(t)
    for i, (c, _m) in enumerate(CARS0):
        if vis(c): T_.append(Thing_(f'car{i}', 'car').box(c.matrix_world, (-2.05, -4.3, .25), (2.05, 4.3, 2.5), .96).box(c.matrix_world, (-1.75, -1.9, 2.4), (1.75, 2.6, 4.0), .95))
    for nm, os_ in PR.items():
        os_ = [o for o in os_ if vis(o)]
        if os_:
            t = Thing_(nm, 'prop')
            for o in os_: t.box(o.matrix_world, *TC.local_box(o), .9)
            T_.append(t)
    for i, o in enumerate(H['trees']):
        if vis(o): c = o.matrix_world.translation; T_.append(Thing_(f'tree{i}', 'prop').balls([(c.x, c.y, c.z + z) for z in (.4, 1.2, 2.0, 2.8, 3.6)], .42))
    for i, o in enumerate(H['poles']):
        if vis(o): x, y = (-7.9 if i < 5 else 7.9), (-3, 24.3, 51.0, 78.2, 105, -17.9, 21.6, 48.4, 75.4, 102.6)[i]; T_.append(Thing_(f'lamp{i}', 'prop').balls([(x, y, .6 + z) for z in range(0, 9)], .22))
    if not PIPE.o.hide_render: T_.append(Thing_('nose', 'pipe').balls([tuple(q) for q in PIPE.C[2:]], 1.10))
    if SM.matrix_world.translation.y > -500: c = SM.matrix_world.translation; T_.append(Thing_('snowman', 'prop').balls([(c.x, c.y, c.z + .95)], 1.2).balls([(c.x, c.y, c.z + 2.35)], .9))
    return T_
Thing_ = TC.Thing
LIM = {('person', 'person'): .10, ('person', 'shoe'): .06, ('person', 'badleg'): .06, ('person', 'car'): .06, ('person', 'house'): .15, ('person', 'prop'): .10, ('shoe', 'car'): .30, ('badleg', 'car'): .30, ('shoe', 'shoe'): .30, ('shoe', 'house'): .35, ('house', 'house'): .30, ('house', 'car'): .3, ('shoe', 'prop'): .5, ('badleg', 'prop'): .6, ('badleg', 'house'): .4, ('badleg', 'shoe'): .3, ('house', 'prop'): .8, ('car', 'prop'): .3, ('person', 'pipe'): .12, ('pipe', 'prop'): .3, ('pipe', 'house'): 9}
IGN = ('santa*|bad_house', f'mom*|house{KN}', f'dad*|house{KN}', 'mom*|shoe*')
if os.environ.get('KICK'):                                                 # which things does a shoe hit, and when? (every picture of every shot, things standing still)
    KICK.clear(); OUTK = {}; SOLID = ('shoe', 'badleg', 'house'); t1 = time.time()
    for i, (c, f_) in enumerate(SHOTS):
        sh = f_.__name__; got = {}; last = {}
        if sh in ('s2', 's3', 's10', 's11', 's12', 's13', 's18', 's23', 's24', 's25', 's26'): continue
        for f in range(FB_[i], FB_[i + 1]):
            apply(f); bpy.context.view_layer.update(); TT = things(); S_ = [q for q in TT if q.kind in SOLID]; K_ = [q for q in TT if q.name in KOBJ and q.name not in got]; pos = {q.name: (q.C[0] if q.C else np.array(q.P[0])) for q in S_}
            for d, a, b, at in TC.check(S_ + K_, {(k, 'car'): .12 for k in SOLID} | {(k, 'prop'): .12 for k in SOLID}):
                nm, wh = (a, b) if a in KOBJ else (b, a)
                if nm in got: continue
                o, M0 = KOBJ[nm]; vv = (pos[wh] - last[wh]) * 24 if wh in last else np.zeros(3); got[nm] = [round(f / 24 - .04, 3), round(float(vv[0]), 1), round(float(vv[1]), 1)]
            last = pos
        if got: OUTK[sh] = got; print(sh, {k: v[0] for k, v in got.items()}, flush=True)
    json.dump(OUTK, open(P + '/build/kick.json', 'w'), indent=0); print('kick list in', round(time.time() - t1), 's'); os._exit(0)
import collections; RES = collections.OrderedDict(); t1 = time.time()
for i, (c, f_) in enumerate(SHOTS):
    if ONLY and f_.__name__ not in ONLY: continue
    for f in range(FB_[i], FB_[i + 1], EVERY):
        apply(f); bpy.context.view_layer.update()
        for d, a, b, at in TC.check(things(), LIM, IGN):
            k = (f_.__name__, a, b); s_ = TC.seen(cam, at); r = RES.setdefault(k, [0, 0, 0, 0, None]); r[0] += 1; r[1] += s_
            if d > r[2] or r[3] == 0: r[2] = max(r[2], d); r[3] = f; r[4] = tuple(round(float(q), 1) for q in at)
print('checked in', round(time.time() - t1), 's')
for (sh, a, b), r in RES.items():
    if r[1]: print(f'{sh:4s} {a:14s} {b:14s} seen in {r[1]:2d} of {r[0]:2d} checks, deepest {r[2]:.2f} at picture {r[3]} place {r[4]}')
print('hidden from the camera:', sum(1 for r in RES.values() if not r[1]))
