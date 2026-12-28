# f1.py - the fight at the start, the tired boy, the clock, the first night
from film import *
class FW:                                                                                   # the fight shots know the world under these names
    def __init__(s, w): s.V = w.V; s.h = w.who('hero'); s.e = [w.who('shade', i) for i in range(6)]; s.g = w.who('giant')
def FXX(w, S, t, hits=(), aur=0., col=(96, 250, 232), h=None, lit=1.):                          # power around him, light and sparks from every hit
    h = h or w.who('hero'); S['w'] = w.roof(lit) + S.pop('extra', []); ov0 = S.get('ov'); eye = w.V.eye; wd = S.get('wind', (0, 0, 0))
    if aur > .02: S['w'] = S['w'] + aura(h, t, aur, eye, col, wind=wd); p = h.p[1]; lamp(S['l'], p + np.array([0, .3, 0]), tuple(q / 255. * .75 * aur for q in col), 3.4)
    for i, (T0, pf, c, s) in enumerate(hits):
        u = t - T0
        if 0 <= u < .45 and S['l'].npl < 8: p = pf(); k = (1 - u / .45) ** 2; lamp(S['l'], p, tuple(q / 255. * 2.6 * k for q in c), 5.5 * s); u < .16 and S.__setitem__('zoom', (p, .10 * (1 - u / .16)))
        if 0 <= u < .55: q = pf(); y0 = max(.0, 0.); q[1] < 3.2 and S['w'].append(ring3((q[0], 0, q[2]), (.5 + 7.5 * outc(u / .55)) * s, .10 * s * (1 - u / .55), mix(c, (255, 255, 255), .5)))
    def ov(V):
        ov0 and ov0(V)
        for i, (T0, pf, c, s) in enumerate(hits): 0 <= t - T0 < .6 and sparks_(V, pf(), t - T0, 46, s, 5 + i, mix(c, (255, 240, 200), .5))
        if aur > .5 and h.seed == 0: [zap(V, h.bone(a_), h.bone(b_), T2.G.t, n=6, amp=.07, w=3.2, a_=.8, seed=j) for j, (a_, b_) in enumerate((('handL', 'foreL'), ('footR', 'shiR'), ('chest', 'armR'))) if int(T2.G.t * 12 + j * 3) % 5 < 2]
    S['ov'] = ov; q = [max(0, 1 - (t - T0) / .22) for T0, *_ in hits if t >= T0]; S['split'] = 10 * max(q) if q else 0; return S
TE, OR, PI_ = (110, 255, 236), (255, 190, 90), (190, 160, 255)
@shot('a01')
def a1(w, t, d): f = FW(w); return FXX(w, FI.s1(f, t, max(d, 2.75)), t)
@shot('a02')
def a2(w, t, d): f = FW(w); return FXX(w, FI.s2(f, t, d), t, aur=.9 * seg(t, .42, .7))
@shot('a02+1.2')
def a3(w, t, d): f = FW(w); return FXX(w, FI.s3(f, t, d), t, [(.92, lambda: f.h.bone('footR', (0, -.03, .10)), TE, 1.)], .9)
@shot('a02+3.35')
def a4(w, t, d): f = FW(w); S = FI.s4(f, t, max(d, 2.6)); return FXX(w, S, t, [(.42, lambda: f.h.bone('footR'), TE, 1.), (.46, lambda: f.h.bone('footL'), OR, .8)], 1.)
@shot('a03')
def a6(w, t, d): f = FW(w); I = np.array([MD[0] * 2.4, 0, MD[2] * 2.4]); S = FI.s6(f, t, max(d, 2.75)); S = red(FXX(w, S, t, [(1.94, lambda: I + np.array([0, .5, 0]), PI_, 2.2)], .6), w); S['split'] = 14 * max(0, 1 - abs(t - 2.0) * 5); S['w'] = S['w'] + cracks(I, 4.2, outc(seg(t, 1.94, 2.2)), 3); return S
@shot('a04')
def a7(w, t, d): f = FW(w); return red(FXX(w, FI.s7(f, t, d), t, (), 1.2), w)
@shot('a04+1.9')
def a8(w, t, d): f = FW(w); return red(FXX(w, FI.s8(f, t, max(d, 1.75)), t, [(1.42, lambda: f.h.bone('footL'), TE, 6.)], 1.4), w)
@shot('a04+3.65')
def title(w, t, d):
    w.V.cam((0, 3 + .3 * t, 6), (sin(MOON) * 60, 24, cos(MOON) * 60), 44); k = back(seg(t, .05, .35), 2.); pz = np.array([sin(MOON), 0, cos(MOON)]) * 9 + np.array([-3.4, 5.2, 0])
    def hud(c):
        with T2.at(c, 960, 500, -.03, (1 + .025 * t) * max(.01, k)):
            for s, y, z, col, fn in (('WHAT IF YOU', -198, 120, (255, 255, 255), 'Archivo Black'), ("DIDN'T SLEEP", 40, 236, (255, 206, 80), 'Anton'), ('FOR 3 YEARS?', 262, 200, (120, 250, 236), 'Anton')): text(c, s, 10, y + 13, z, (18, 8, 32), fn, o=17, track=4); text(c, s, 0, y, z, col, fn, o=13, track=4)
        flash_ = max(0, 1 - t / .3); flash_ > 0 and c.drawRect(skia.Rect.MakeWH(1920, 1080), T2.fil((255, 255, 255), flash_, False))
    return dict(a=[], w=clock3(w.V.eye + (np.array([0, 0, 0]) + w.V.R[2] * 1.0 + w.V.R[0] * .52 - w.V.R[1] * .22), np.stack([w.V.R[0], w.V.R[1], -w.V.R[2]], 1) @ rot(-.35 + .1 * sin(t * 2), .05), 1.35, 9 + t * .3, key=t * 3, stop=0) + w.city(), l=night(lw=1.1), hud=hud, ext=3., center=tuple(w.V.eye))
MD = fdir(MOON)
# ---------- three years earlier
@shot('b01')
def b1(w, t, d):
    R_ = w.set('school', school3); a, k2, k3 = w.who('kid'), w.who('k2'), w.who('k3'); f = d * .60; no = seg(t, f - 1.3, f); hit = seg(t, f, f + .09); bob = .16 * sin(t * 4.2) * no * (1 - hit); ln = lerp(.12, .95, inc(no) if t < f else 1) + bob * .3
    q, r = chair(a, 0, 1.10, pi, lean=ln, head=((1, 0, 0), -(.10 + .25 * no) if t < f else -.55)); q = grab(q, r, 'L', (-.24, .80, .72), a.size, (0, -1, .6)); q = grab(q, r, 'R', (.24, .80, .72), a.size, (0, -1, .6)); a.set(q, r); a.look(open=lerp(.5, 0, no), tired=1, brow=-.6, m=-.3, mo=.35 * hit)
    for k_, x in ((k2, -1.9), (k3, 1.9)): q, r = chair(k_, x, 1.10, pi, lean=.05); q = grab(q, r, 'R' if x < 0 else 'L', (x - (.12 if x < 0 else -.12), 1.75 + .03 * sin(t * 7), .95), k_.size, (0, 0, 1)); q = bend(q, head=((0, 1, 0), (.55 if x < 0 else -.55) * ease(seg(t, f + .1, f + .5)))); k_.set(q, r); k_.hr = k_.hl = 'open'; k_.look(open=1. - (T2.G.t % 3.3 < .12), m=.6, mo=.3 * abs(sin(t * 6)) * (t < f), brow=-.5 if t > f else 0)
    cam(w, t, d, (.9, 1.55, -1.9), (.1, .95, 1.1), 52, (.25, 1.12, -.55), (0, .86, .95), 44, off=shake(t, f, .035)); l = lamp(indoor(0, 1., 'day', sun=nrm((-.80, .50, .20)), rimd=nrm((-.8, .4, .3))), (.2, 2.4, -1.2), (.95, .90, .74), 5.5)
    return dict(a=[a, k2, k3], w=R_ + [obj(Mesh().box((0, .725, .45), (.15, .006, .11), 25), {9: (252, 250, 244)})], l=l, sky=w.sky('day'), center=(0, 1, 0), ext=5., hud=lambda c: (cap_(c, 'THREE YEARS EARLIER', 960, 130, back(seg(t, .1, .35)) * (1 - seg(t, 2.6, 2.75)), 62), cap_(c, 'MOST TIRED KID', 960, 950, back(seg(t, f + .1, f + .35)), 64, .02, (255, 92, 96), (255, 255, 255))), ov=lambda V: (t > f + .25 and K2D.zzz(V.c, *V.pt((.12, 1.18, .80))[:2], t, 2., (255, 255, 255)), T2.G.t and t < .4 and flash(V, 1 - t / .4)))
@shot('b02')
def b2(w, t, d):                                                                              # Mom leaves when the night begins
    a, m, mo = w.who('kid'), w.who('mimi'), w.who('mom'); o = 1.35 * ease(seg(t, .0, .5)); q, r = stand(mo, 2.70, .62, -pi / 2 - .1, z_=0) if 0 else stand(mo, 2.62, .62, -pi / 2); q = grab(q, r, 'R', (2.50, 1.62 + .03 * sin(t * 12), .42 + .07 * sin(t * 12)), mo.size, (0, -1, 0)); q = look(q, r, (1.0, 1.0, .5), .7); mo.set(q, r); mo.hr = 'open'; mo.look(open=.7, m=.6, brow=-.5)
    q, r = stand(a, 1.05, .35, pi / 2 - .2); q = look(q, r, (2.6, 1.5, .6), .8); a.set(q, r); a.look(open=.5, tired=1, m=.3, brow=-.5); q, r = stand(m, .95, 1.02, pi / 2 + .1); q = grab(q, r, 'L', (1.10, 1.08 + .04 * sin(t * 11), .86), m.size, (0, -1, 0)); q = look(q, r, (2.6, 1.6, .6), .9); m.set(q, r); m.hl = 'open'; m.look(m=.6, ly=.3)
    cam(w, t, d, (-1.35, 1.35, 1.65), (1.7, 1.05, .45), 46, (-1.0, 1.25, 1.45), (1.9, 1.10, .5), 42); bk = Mesh(); bk.box((3.7, 1.3, .6), (.05, 1.4, 1.4), 25); return dict(a=[a, m, mo], w=bedroom(w, 1., door=None) + [obj(bk, {9: (210, 160, 110)})], l=lamp(indoor(1.), (3.0, 1.9, .6), (1.3, .95, .55), 3.6), center=(1, 1, 0), ext=3.6)
@shot('b02:cook')
def b3(w, t, d):
    a, m = w.who('kid'), w.who('mimi'); st_ = Mesh().cyl((-1.20, .925, -1.36), .15, .17, 24, 18, 1, .155); q, r = stand(a, -1.10, -.92, pi - .1, y=.0); q = grab(q, r, 'R', (-1.10 + .05 * cos(t * 6), 1.22, -1.30 + .05 * sin(t * 6)), a.size, (0, -1, 0)); q = bend(q, head=((1, 0, 0), .0)); q = look(q, r, (-1.15, .9, -1.35), .6); a.set(q, r); a.look(open=.45, tired=1, brow=-.4)
    q, r = stand(m, -.55, -.80, pi + .5); q = look(q, r, (-1.1, 1.3, -1.), .9); q = grab(q, r, 'R', (-.78, .60, -.95), m.size); m.set(q, r); m.look(m=.7, mo=.3 * abs(sin(t * 7)), ly=.5); cam(w, t, d, (-2.65, 1.75, -.35), (-.95, 1.0, -1.2), 54, (-2.45, 1.60, -.25), (-.95, 1.02, -1.15), 48); sp = Mesh().pipe((-1.10 + .05 * cos(t * 6), 1.24, -1.30 + .05 * sin(t * 6)), (-1.20, .98, -1.38), .010, 22, 6)
    return dict(a=[a, m], w=w.set('kit', kitchen3) + [obj(st_, {8: (214, 80, 80)}), obj(sp)], l=lamp(indoor(0, .7), (-.8, 2.3, .2), (1.25, 1.0, .66), 5.), center=(-1, 1, -.6), ext=3., ov=lambda V: [(lambda p: V.c.drawPath(oval(p[0], p[1], 46 + 60 * u, 40 + 50 * u), T2.fil((255, 255, 255), .34 * (1 - u), False)))(V.pt((-1.2 + .04 * sin(t * 2 + i), 1.12 + .55 * u, -1.36))) for i in range(4) for u in [(t * .7 + i / 4) % 1]])
@shot('b02:homework')
def b4(w, t, d):
    a = w.who('kid'); v = np.array([noise(t * 60), abs(noise(t * 55, 2)), noise(t * 63, 5)]) * .016; q, r = chair(a, -1.98, -1.30, 0, y=.97, lean=.42, head=((1, 0, 0), .15)); r = r + v; P_ = np.array([-1.93, 1.16, -.98]) + v; q = grab(q, r, 'R', P_ + np.array([-.02 + .03 * sin(t * 15), .05, .02]), a.size); q = grab(q, r, 'L', P_ + np.array([.10, .02, .02]), a.size); a.set(q, r); a.look(open=.42, tired=1, brow=-.5, m=-.4, ly=-.6)
    pa = quad(P_ + np.array([-.13, -.03, .08]), (.26, 0, 0), (0, .07, -.16), tex2d('hw', 300, 220, lambda c: ([T2.line(c, [(-120, -70 + i * 34), (110 - i * 24 % 70, -72 + i * 34)], (120, 140, 200), 6) for i in range(5)], text(c, '7x8=?', 0, 92, 50, (214, 60, 60), 'Comic Relief')), (252, 250, 240)), .1); cam(w, t, d, (-.95, 1.55, .75), (-1.95, 1.05, -1.2), 46, (-1.25, 1.50, .15), (-1.95, 1.22, -1.15), 42, off=v * .5); R_ = w.set('kit', kitchen3); return dict(a=[a], w=R_ + [pa], l=lamp(indoor(0, .7), (-1.2, 2.3, .4), (1.25, 1.0, .66), 5.), center=(-1.5, 1, -.8), ext=2.6)
@shot('b03')
def b5(w, t, d): k = seg(t, .95, 1.1); c_ = clock3((.72, .665, -1.95), rot(.12), 1., 20.985 + .015 * k, words=0, stop=0); cam(w, t, d, (.90, .82, -1.25), (.70, .67, -1.95), 34, (.84, .76, -1.42), (.71, .67, -1.95), 32); return dict(a=[], w=bedroom(w, 1., ck=0) + c_, l=indoor(1.), center=(.5, .8, -1.6), ext=1.6, hud=lambda c: cap_(c, '9:00', 1480, 850, seg(t, 1.0, 1.25), 92))
@shot('b03:read')
def b6(w, t, d): A_ = reading(w, t); cam(w, t, d, (1.0, 1.75, 1.7), (-.25, .95, -1.6), 48, (.15, 1.45, .55), (-.50, .98, -1.65), 44); return dict(a=A_, w=bedroom(w, 1., book_=(B0, RB, 1)), l=indoor(1.), center=(-.3, 1, -1), ext=3.)
@shot('b04')
def b7(w, t, d):
    A_ = reading(w, t, mk=dict(mo=.35 * abs(sin(t * 7)) * (t < 1.6), m=.8, lx=.0, ly=.05), kk=dict(open=.6)); m = A_[1]; q = grab(m.q, m.root, 'L', (.03, 1.16 + .015 * sin(t * 9), -1.50), m.size, (0, -1, 0)); q = look(q, m.root, (.15, 1.1, -.3), .8); m.hl = 'open'; m.set(q, m.root); cam(w, t, d, (.10, 1.14, -.72), (-.20, 1.03, -1.75), 36, (.04, 1.12, -.86), (-.20, 1.03, -1.75), 34); return dict(a=A_, w=bedroom(w, 1., book_=(B0, RB, 1)), l=indoor(1.), center=(-.3, 1, -1), ext=2.4, hud=lambda c: cap_(c, 'MIMI, 3', 1500, 900, seg(t, .3, .55), 70))
@shot('b04:one')
def b8(w, t, d): A_ = reading(w, t, mk=dict(ly=-.5)); cam(w, t, d, (-.50, .98, -.62), (-.52, .92, -1.34), 34, (-.46, .97, -.86), (-.52, .92, -1.34), 32); return dict(a=A_, w=bedroom(w, 1., book_=(B0, RB, 1)), l=lamp(indoor(1.), (-.2, 1.5, -.5), (.5, .42, .3), 2.), center=(-.5, 1, -1.3), ext=1.6)
def openbook(w, t, d, n, turn=None, e=0., z=(.46, .40), n2=None, fing=None, big_='kid', live=None, T='night', bc=(96, 142, 204), l=None, **k):   # we look over their shoulders into the book
    A_ = reading(w, t, big_, **k); up = RB @ np.array([0, 1., 0]); nn = RB @ np.array([0, 0, 1.]); u = ease(t / d); eye = B0 + nn * lerp(z[0], z[1], u) + up * .05 + hh(t, .006); w.V.cam(eye, B0 + up * .004, 40); w.V.R[0] *= 1; return dict(a=[], w=bedroom(w, 1., T=T, bc=bc, book_=(B0, RB, n, e, .225, .25, .10, turn, live)), l=l or lamp(indoor(1. if T == 'night' else .4, T='night' if T == 'night' else 'dawn'), eye + np.array([.1, .3, 0]), (.62, .52, .36), 1.6), center=(-.5, 1, -1.3), ext=1.6)
@shot('b04:sleeps')
def b9(w, t, d): return openbook(w, t, d, 4, z=(.46, .38), live=int(t * 12))
@shot('b05')
def b11(w, t, d): u = t / (d / 3); n = min(3, int(u) + 1); f = u - int(u); return openbook(w, t, d, n, turn=(1 - f / .28) if f < .28 and n > 1 else None, z=(.46, .43), live=int(t * 12) if n == 3 else None)
@shot('b05:And')
def b12(w, t, d): k = ease(seg(t, d * .30, d * .92)) ; k = k + .10 * sin(t * 5) * (1 - k) * seg(t, d * .2, d * .4); A_ = reading(w, t, asleep=cl(k)); cam(w, t, d, (-.35, 1.22, .15), (-.55, 1.0, -1.7), 42, (-.55, 1.20, -.25), (-.70, 1.0, -1.7), 38); return dict(a=A_, w=bedroom(w, 1., book_=(B0 + np.array([0, -.05 * k, .02 * k]), rot(pi, .38 + .5 * k), 4)), l=indoor(1.), center=(-.3, 1, -1), ext=2.4)
@shot('b06')
def b13(w, t, d):
    k = back(seg(t, d * .30, d * .62)); A_ = reading(w, t, asleep=1., mk=dict(open=1.12, m=0, lx=-.7 * k, ly=.0, brow=-.7, by=.6), mh=.0); m = A_[1]; q = bend(m.q, neck=((0, 1, 0), -.5 * k), head=((0, 1, 0), -.45 * k + .25 * (1 - k))); m.set(q, m.root); cam(w, t, d, (.05, 1.18, -.62), (-.40, 1.02, -1.75), 42, (-.02, 1.16, -.72), (-.48, 1.02, -1.75), 40); return dict(a=A_, w=bedroom(w, 1., book_=(B0 + np.array([0, -.05, .02]), rot(pi, .88), 4)), l=indoor(1.), center=(-.3, 1, -1), ext=2.4, ov=lambda V: K2D.zzz(V.c, *V.pt(A_[0].bone('head', (.02, .30, 0)))[:2], t, 2., (255, 255, 255)))
def poke(w, t, line, T='night', big_='kid', lamp_=1., mk={}, hz=1):
    a, m = w.who(big_, 0, 1), w.who('mimi', 0, 1); k = max(sin(pi * seg(t, .15, .50)), sin(pi * seg(t, .75, 1.1))); q, r = lie(a, -.92, turn_=-.42 + .10 * k, y=.70, z=-1.30); a.set(q, r); a.look(open=0, tired=1 if big_ == 'kid' else 0, m=.1, mo=.14 + .05 * sin(t * 2.5)); ck = a.bone('head', (.10, .10, .09)); q, r = sit(m, -.24, turn_=-.55, lean=.30, y=.66, z=-1.66); q = grab(q, r, 'R', ck + np.array([.13 - .10 * k, .06 - .03 * k, .05]), m.size, (0, -.6, 1)); q = look(q, r, ck, .9, 1.4); m.set(q, r); m.look(**{**dict(open=1., m=.1, mo=.9 * T2.talk(line), brow=-.5, lx=-.2, ly=-.4), **mk}); cam(w, t, 2., (-1.66, 1.16, -.92), (-.58, .98, -1.66), 42, (-1.56, 1.12, -1.02), (-.58, .99, -1.68), 39); return dict(a=[a, m], w=bedroom(w, lamp_, T=T, lumps=((-.92, .24, -1.62, -.2), (-.24, .10, -1.5, -.8)), rise=.03, top=-1.52), l=indoor(lamp_, T='night' if T == 'night' else 'dawn'), sky=w.sky('night' if T == 'night' else 'dawn'), center=(-.4, 1, -1.2), ext=2.4, ov=lambda V: hz and K2D.zzz(V.c, *V.pt(a.bone('head', (-.02, .32, .05)))[:2], t, 1.6, (255, 255, 255)))
@shot('m01')
def b14(w, t, d): return poke(w, t, 'm01')
@shot('b08')
def b15(w, t, d): k = ease(seg(t, .2, 1.3)); a, m = w.who('kid', 0, 1), w.who('mimi', 0, 1); q, r = lie(a, -.92, turn_=-.35); a.set(q, r); a.look(open=0, tired=1, m=.4); q, r = sit(m, -.24, turn_=-.6, lean=.42 - .1 * k, y=.66, z=-1.60); q = grab(q, r, 'R', (-.62, .98, lerp(-1.05, -1.44, k)), m.size, (0, 0, 1)); q = grab(q, r, 'L', (-.42, .92, lerp(-1.0, -1.40, k)), m.size, (0, 0, 1)); q = look(q, r, (-.9, .9, -1.8), .8); m.set(q, r); m.look(m=.7, ly=-.5); cam(w, t, d, (.75, 1.85, .35), (-.55, .75, -1.45), 44, (.35, 1.70, .05), (-.55, .78, -1.50), 42); return dict(a=[a, m], w=bedroom(w, 1., lumps=((-.92, .24, -1.62, -.2), (-.24, .10, -1.5, -.8)), rise=.03, top=lerp(-1.10, -1.54, k)), l=indoor(1.), center=(-.4, 1, -1.), ext=2.6)
@shot('b08:never')
def b16(w, t, d): S = openbook(w, t, d, 4, z=(.44, .36), live=int(t * 12), asleep=1.); k = seg(t, d * .72, d * .8); S['hud'] = lambda c: big(c, '?', 1330, 560, seg(t, d * .35, d * .5), 330, (255, 214, 90)); S['post'] = dict(tint=(1 - .8 * k, 1 - .8 * k, 1 - .7 * k)); return S
def cityfly(w, t, d, off): k = ease(t / d); w.V.cam((lerp(-16, 6, k), lerp(9, 13, k), lerp(30, 22, k)), (sin(MOON) * 30, lerp(-2, 2, k), cos(MOON) * 30), 58, .03); c = []; [c.append((g, k_, sc * (1.5 if hash((i * 7) % 11) % 1 == 0 else 1) * (1 - ease(seg(t, d * .25 + (i * 37 % 100) / 100 * d * .4, d * .3 + (i * 37 % 100) / 100 * d * .4)) * off), n)) for i, (g, k_, sc, n) in enumerate(w.city(1.7))]; return dict(a=[], w=c + [(w.set('roof0', roof), ROOF, .3 * (1 - off * seg(t, d * .4, d * .5)), 0)], l=night(lw=1., fogd=.010), ext=3.)
@shot('b10')
def b17(w, t, d): S = cityfly(w, t, d, 1.); S['hud'] = lambda c: (big(c, '26 YEARS', 960, 620, seg(t, d * .525, d * .525 + .22), 300, (255, 236, 150)), cap_(c, 'ASLEEP', 960, 780, seg(t, d * .62, d * .62 + .25), 64)); return S
@shot('b11')
def b18(w, t, d):
    a = w.who('kid'); q, r = chair(a, .6, 7.9, MOON, y=.86, lean=.02, shin=1.2, thigh=-1.35); q = look(q, r, (sin(MOON) * 50, 26, cos(MOON) * 50), .8); a.set(q, r); a.look(open=.8, tired=.6); f = fdir(MOON); cam(w, t, d, np.array([.6, 2.1, 7.9]) - f * 2.9 + np.array([.9, 0, 0]), np.array([.2, 2.0, 7.0]) + f * 5, 48, np.array([.6, 1.5, 7.9]) - f * 2.3 + np.array([.4, 0, 0]), np.array([.3, 2.4, 7.0]) + f * 5, 46); bx_ = Mesh().box((.6, .40, 7.95), (.6, .42, .35), 23, p=2); return dict(a=[a], w=w.roof() + [obj(bx_, {7: (92, 88, 120)})], l=night(lw=1.15), ext=3., center=(.6, 1, 7.9))
# ---------- the clock at the bus stop
def rainlight(b=1., **k): l = night(**{**dict(wet=1., sun=nrm((.3, .9, .5)), suncol=(.52, .55, .86), amb=(.55, .55, .92), rimk=.7, lw=1.15), **k}); return lamp(l, (0, 2.25, .1), (1.35 * b, 1.18 * b, .80 * b), 5.4)
CK = np.array([-.35, .592, -.10])
@shot('c01')
def c1(w, t, d):
    a = w.who('kid'); D_ = 2.4; fl = .75 + .25 * (sin(t * 31) > -.7); q, r = walk_(a, '91_13', t, (-5.2, 0, .5), (-1.35, 0, .35), D_, 1.25) if t < D_ else stand(a, -1.35, .35, pi / 2 - .3); q = look(q, r, CK, .8 * seg(t, 1.2, 2.)); a.set(q, r); a.look(open=.5, tired=1, brow=-.5, ly=-.4); cam(w, t, d, (1.9, 1.05, 4.6), (-.6, 1.25, 0), 50, (.9, 1.05, 3.0), (-.55, .95, 0), 46)
    return dict(a=[a], w=w.set('street', street3) + clock3(CK, rot(.15), 1., 9.5, words=1.), l=lamp(rainlight(fl), CK + np.array([0, .2, .3]), (.25, .8, .75), 1.3), ext=4., center=(-1, 1, 0), ov=lambda V: (rain3(V), T2.glow(V.c, *V.pt(CK)[:2], 150, (90, 255, 235), .38 + .1 * sin(t * 3))))
@shot('c01:Old')
def c2(w, t, d): cam(w, t, d, CK + np.array([.36, .10, .50]), CK + np.array([.02, .01, 0]), 34, CK + np.array([.12, .05, .36]), CK + np.array([.015, .01, 0]), 34, sh=.004); return dict(a=[], w=w.set('street', street3) + clock3(CK, rot(.15), 1., 9.5, words=0.), l=lamp(rainlight(1.), CK + np.array([.2, .2, .4]), (.5, .85, .8), 1.4), ext=1.2, center=tuple(CK), ov=lambda V: (rain3(V, .35, 90), [V.c.drawPath(oval(*V.pt(CK + np.array([-.3 + (i * .173) % .6, -.105, -.05 + (i * .117) % .3]))[:2], 40 * u, 9 * u), T2.stk((210, 226, 255), 3, .7 * (1 - u), False)) for i in range(16) for u in [(t * 2.3 + i * .137) % 1]]), hud=lambda c: cap_(c, 'NOT TICKING', 960, 960, seg(t, d * .58, d * .58 + .25), 64))
@shot('c02')
def c3(w, t, d): cam(w, t, d, CK + np.array([.07, .02, .23]), CK + np.array([.0, -.004, .03]), 32, CK + np.array([.0, -.02, .185]), CK + np.array([.0, -.016, .03]), 32, sh=.002, roll=-.05); return dict(a=[], w=w.set('street', street3) + clock3(CK, rot(.04), 1., 9.5, words=seg(t, d * .5, d * .92)), l=lamp(rainlight(1.), CK + np.array([.1, .2, .4]), (.75, .85, .8), 1.4), ext=1., center=tuple(CK), ov=lambda V: rain3(V, .22, 60))
@shot('c03')
def c4(w, t, d):
    a = w.who('kid'); k = ease(seg(t, d * .55, d * .9)); q, r = stand(a, -.9, .55, 0); P_ = np.array([-.9, lerp(1.10, .92, k), .92]); q = grab(q, r, 'L', P_ + np.array([.10, -.02, 0]), a.size); q = grab(q, r, 'R', P_ + np.array([-.10, -.02, 0]), a.size); q = look(q, r, P_ if t < d * .55 else (-.7, 1.4, 4.), .85); a.set(q, r); a.look(open=.6, tired=1, brow=-.3, ly=-.6 if t < d * .55 else 0); f = seg(t, 1.6, 1.62) * (1 - seg(t, 1.75, 1.9))
    cam(w, t, d, (-.62, 1.12, 1.85), (-.9, 1.16, .6), 42, (-.75, 1.15, 1.55), (-.9, 1.20, .6), 40); return dict(a=[a], w=w.set('street', street3) + clock3(P_, rot(pi, -.25), 1., 9.5, words=1., back=.55), l=lamp(lamp(night(wet=1., sun=nrm((.2, .8, -.5)), suncol=(.45, .48, .8), amb=(.50, .50, .84), rimk=.9, lw=1.15), (-.35, 1.75, 1.75), (.66, .58, .52), 2.4), (-1.9, 1.9, .9), (.30, .34, .70), 2.2), ext=2.6, center=(-.9, 1, .5), ov=lambda V: rain3(V, .6, 190))
@shot('c04')
def c5(w, t, d): f = max(0, 1 - abs(t - .45) * 7) + .7 * max(0, 1 - abs(t - .72) * 9); cam(w, t, d, (1.2, 1.2, 4.2), (-.4, 1.25, 0), 48, (2.0, 1.3, 5.4), (-.2, 1.3, 0), 48); l = night(wet=1., sun=nrm((-.4, .8, .6)), suncol=tuple(.5 + 2.2 * f for _ in range(3)), amb=tuple(.5 + 1.0 * f + q for q in (0, 0, .35)), lw=1.15); t < d * .72 and lamp(l, (0, 2.25, .1), (1.2, 1.05, .7), 5.); return dict(a=[], w=w.set('street', street3), l=l, ext=4., ov=lambda V: (rain3(V), flash(V, .28 * cl(f), (220, 230, 255))))
@shot('c05')
def c6(w, t, d):
    k = ease(seg(t, d * .42, d * .86)); P_ = np.array([.60, .68, -1.86]); a = w.who('kid'); q, r = stand(a, 1.12, -1.25, -pi / 2 - .75); q = grab(q, r, 'R', P_ + np.array([.115, .03 * cos(k * pi), .035]), a.size, (.3, -.6, .8)); q = look(q, r, P_, .9); a.set(q, r); a.look(open=.5, tired=1); cam(w, t, d, P_ + np.array([-.16, .10, .56]), P_ + np.array([.02, .0, 0]), 34, P_ + np.array([-.06, .06, .44]), P_ + np.array([.03, .0, 0]), 33, sh=.003); return dict(a=[a], w=bedroom(w, 0., ck=0) + clock3(P_, rot(-.05), 1., 9.5, key=k * pi, glow_=.7 * k), l=lamp(indoor(.0, 1.2), P_ + np.array([0, .15, .3]), (.35 + .4 * k, .75 + .8 * k, .75 + .75 * k), 1.6), ext=1.6, center=(.6, .8, -1.6), ov=lambda V: 0 < k < 1 and zap(V, P_ + np.array([.09, .0, 0]), P_ + np.array([.0, .06, .03]), t, n=6, amp=.012, w=3.))
@shot('c06')
def c7(w, t, d):
    k = outc(seg(t, d * .28, d * .5)); a = w.who('kid'); q, r = stand(a, .95, -.9, -.2); q = bend(q, head=((1, 0, 0), .35 * (1 - k)), neck=((1, 0, 0), .2 * (1 - k))); eye = np.array([.70, 1.52, .22]); q = look(q, r, eye, k); a.set(q, r); a.look(open=lerp(.42, 1.15, k), tired=1 - k, brow=lerp(-.5, .1, k), by=.7 * k, m=lerp(-.3, .7, k), glow_=.95 * sin(pi * min(1, seg(t, d * .28, d))) , ); u = t - d * .28; cam(w, t, d, eye + np.array([0, 0, .15]), a.bone('head', (0, .10, 0)), 40, eye - np.array([0, 0, .12]), a.bone('head', (0, .11, 0)), 36); l = indoor(0., 1.); u > 0 and lamp(l, a.p[2] + np.array([0, .2, .5]), tuple(q * 1.5 * math.exp(-u * 1.6) for q in (.4, 1.2, 1.1)), 4.)
    return dict(a=[a], w=bedroom(w, 0.) + aura(a, t, 1.1 * k * math.exp(-max(0, u) * .9), eye), l=l, ext=2.6, center=(.9, 1, -.8), ov=lambda V: (0 < u < .5 and (V.c.drawPath(oval(960, 560, 1600 * outc(u / .5), 1300 * outc(u / .5)), T2.stk((160, 255, 244), 60 * (1 - u / .5), .6 * (1 - u / .5), False, mode=PLUS)), flash(V, .6 * max(0, 1 - u / .16), (200, 255, 250)))))
# ---------- the first night
@shot('d01')
def d1(w, t, d): n = min(3, int(seg(t, 0, d * .34) * 4)); a, m = w.who('kid', 0, 1), w.who('mimi', 0, 1); q, r = lie(a, -.92, turn_=-.05); a.set(q, r); a.look(open=1.12, m=0, brow=-.2, by=.4, lx=.5 * sin(t * 2.2) * (n == 3)); q, r = lie(m, -.22, turn_=.35, z=-1.62); m.set(q, r); m.look(open=0, m=.5); z = 1 - n * .16; e = np.array([-.62, .8 + 1.75 * z, -1.35 + .75 * z]); w.V.cam(e + hh(t, .01), (-.68, .72, -1.72), 40, .06 * (n % 2 * 2 - 1)); return dict(a=[a, m], w=bedroom(w, 0., on=.0, lumps=((-.92, .24, -1.62, -.2), (-.22, .16, -1.6, -.8)), rise=.03, top=-1.50, clock_=(n, 0)), l=indoor(0., 1.25), ext=2.4, center=(-.5, 1, -1.2), cut=n, hud=lambda c: cap_(c, f'{(12, 1, 2, 3)[n]}:00', 1500, 900, 1 if t > d * .36 else seg((t / (d * .085)) % 1, 0, .4), 100))
@shot('d03')
def d3(w, t, d):
    a = w.who('kid'); q, r = walk_(a, '07_01', t, (-4.5, .75, 8.75), (3.5, .75, 8.75), 9., .8); q = grab(q, r, 'L', r + np.array([.05, .42, .62]), a.size, (0, 0, 1)); q = grab(q, r, 'R', r + np.array([.05, .42, -.62]), a.size, (0, 0, -1)); a.set(q, r); a.hl = a.hr = 'open'; a.look(open=1., m=.4); x = r[0]; cam(w, t, d, (x + 1.6, 1.0, 12.2), (x + .2, 1.7, 8.7), 50, (x + .6, 2.2, 13.6), (x + .3, 1.6, 8.7), 50, .04); s = seg(t, d * .60, d * .64); return dict(a=[a], w=w.roof(), l=night(lw=1.15), ext=3., center=(x, 1, 8.7), hud=lambda c: (cap_(c, 'WORLD RECORD', 960, 92, seg(t, .2, .45), 60), big(c, f'{int(outc(seg(t, .5, d * .37)) * 18.9):d} DAYS' if t < d * .37 else '18.9 DAYS', 960, 330, seg(t, .35, .6), 190), s > 0 and big(c, 'NO LONGER COUNTED', 960, 880, s, 130, (255, 90, 96), .05)))
@shot('d04')
def d4(w, t, d):
    a, m = w.who('kid'), w.who('mimi'); j = seg(t, .3, 1.25); up = 4 * j * (1 - j); q, r = stand(a, -.62, -.62, .25); H_ = np.array([-1.0, 1.06 - .10 * (1 - cl(abs(t - .25) / .16)), -.32]); q = grab(q, r, 'R', H_, a.size); q = look(q, r, H_ + np.array([-.25, .3 + 1.0 * up, .1]), .8); a.set(q, r); a.look(open=1.05, m=.8, mo=.5, ly=.4 * up); q, r = chair(m, 1.10, -.62, 0, y=.62, lean=.05); q = grab(q, r, 'L', (1.40, 1.32 + .05 * sin(t * 14), -.3), m.size, (0, 0, -1)); q = grab(q, r, 'R', (.80, 1.32 + .05 * sin(t * 14 + 1), -.3), m.size, (0, 0, -1)); q = look(q, r, (-.8, 1.8, .1), .8); m.set(q, r); m.hl = m.hr = 'open'; m.look(m=1., mo=.7, by=.5, ly=.4)
    p = Mesh().cyl(H_ + np.array([-.30, .0, .10]), .13, .022, 24, 18, 1, .15).pipe(H_, H_ + np.array([-.18, .01, .06]), .014, 25, 6, 3); c0 = H_ + np.array([-.30, .04 + 1.15 * up, .10]); pc = blob_mesh(lambda p: ell(p, (0, 0, 0), (.115, .018, .115)), (-.13, -.03, -.13), (.13, .03, .13), .010, 25).done() if 'pc' not in w.c else w.c['pc']; w.c['pc'] = pc; st_ = [(moved(pc, np.eye(3), (1.10, .64 + i * .032, .02)), C255({9: (240, 184, 98)}), .3, 1) for i in range(4)]; cam(w, t, d, (.35, 1.55, 2.2), (.05, 1.05, -.6), 50, (.25, 1.45, 1.75), (.08, 1.12, -.6), 48)
    return dict(a=[a, m], w=w.set('kit', kitchen3) + [obj(p, {8: (70, 62, 92), 9: (80, 54, 60)}), (moved(pc, rot(0, j * 2 * pi), c0), C255({9: (240, 184, 98)}), .3, 1)] + st_ + w.city(.1), l=lamp(lamp(indoor(0, 1.2, 'dawn'), (0, 2.2, 1.2), (.95, .74, .5), 5.), (0, 1.8, -1.6), (.8, .5, .3), 3.), sky=w.sky('dawn'), ext=3.4, hud=lambda c: big(c, 'DAY 20', 960, 230, seg(t, .1, .35), 200))
