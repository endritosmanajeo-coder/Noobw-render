# NEVER PULL THE ROPE: shots a1 .. g5. Every function sets the scene for T (t = seconds in the shot, d = its length) and returns the settings of the air.
RAIN = .5; RP = (1.6, 8.0); K0 = Vector((0, -400, 0))
def night(T, k=1.0): NT.tick(H, T); NT.power(H, k); NT.flash(H, 0)
FG0, FG1 = (0.0, 300.0, 180.0, 6.0), (-24.0, 212.0, 116.0, -3.0)          # first flash: behind the clock tower. second flash: he bends down to the town
def far_giant(T): q = eio(seg(T, .62, 2.30)); x, y, z, r = (lerp(m, n, q) for m, n in zip(FG0, FG1)); return CO.world((x, y, z + 1.2 * math.sin(T * 1.7)), rx=r, rz=-5 + 2 * math.sin(T * .8), k=22.0)
def fl(t, a=0.0): u = t - a; return 0.0 if u < -.001 else 1.0 if u < .07 else .25 if u < .115 else .95 if u < .20 else .45 * math.exp(-(u - .20) / .10)
def walkv(T, sp=1.0, ph=0.0): a = T * 8.0 * sp + ph; s_ = math.sin(a); return dict(z=.08 * abs(math.cos(a)), lL=.55 * s_, lR=-.55 * s_, kL=.35 * max(0, -s_), kR=.35 * max(0, s_), aL=-.42 * s_, aR=.42 * s_)
def run(T, sp=1.5): v = walkv(T, sp); v.update(lean=.22, aL=v['aL'] * 1.7, aR=v['aR'] * 1.7, lL=v['lL'] * 1.45, lR=v['lR'] * 1.45, eL=1.2, eR=1.2); return v
def blink(T, per=3.1, ph=0.0): u = (T + ph) % per; return .9 * math.exp(-((u - .12) / .05) ** 2)
def lulu(T, v, hair=0.0, swing=(0, 0)): kid(LU.c, T, v); LU.hair(hair, T, swing)
BR0 = dict(rain=RAIN, fog=.006, cover=.93)
FARROPES = lambda p: (p[:, 1] > 16) & (np.abs(p[:, 0]) < 70)
def a1(T, t, d):
    """In this town, black ropes hang from the clouds."""
    setup('town', 'N', ropes=True, hero=True, face=True, mane=True, tram=True); TRM.e.location = (-3.6, 58 - 3.0 * t, 0); TRM.e.rotation_euler = (0, 0, 0); f2 = d - .80; k = max(fl(t), 1.0 * fl(t, f2)); night(T); NT.flash(H, .50 * k); M_ = far_giant(T); head(M_, dict(wide=1.25, open=.06 + .5 * eio(seg(t, f2 - .3, f2 + .2)), wide_mouth=.3), eyes=(.05, -.22 if t > 1.5 else -.10), pup=.030); mane('a1', T, far_giant); RF.set(T, skip=(0,), hide=FARROPES); HR.set(T, tagyaw=.25, tagz=6.6); u = eio(t / d)
    kid(N, T, dict(x=-.05, y=7.6, ry=yaw_to(.75, .62), up=lerp(-.06, .10, u), yaw=-.10 + .06 * math.sin(T * 1.3), w=.7, by=.5, bt=.4, mc=-.2, aL=.12, aR=.12)); p = (lerp(-.9, .1, u), lerp(-4.2, -.6, u), lerp(1.3, 1.9, u)); look(p, (lerp(1.0, .9, u), 14, lerp(7.6, 9.6, u)), lerp(21, 22, u), roll=lerp(.04, -.02, u), sh=.05 * k, T=T); klight((.4, 7.6, 3.2), p, key=70, rim=280, fill=26, side=-1); q = (M_ @ np.array((0, -2.0, -1.0, 1)))[:3]; glight(tuple(q), p, key=2.2 * k + .012, low=.01, rim=1.6 * k + .03, r=300, side=-1, kc=(.72, .86, 1.0)); return dict(BR0, flash=.75 * k, flashp=(0, 480, 300), flashr=330, flashsil=.15, z0=330, z1=400, cover=.85)
def a2(T, t, d):
    """And you never, EVER pull one."""
    setup('town', 'N', ropes=True, hero=True); night(T); RF.set(T, skip=(0,)); HR.set(T, tagz=4.95, tagyaw=.05); g = eio(seg(t, .35, .65)); sh = math.sin((t - .7) * 9.5) * .30 * eio(seg(t, .7, .95)) * (1 - eio(seg(t, d - .5, d - .2)))
    kid(N, T, dict(x=-.34, y=8.7, ry=yaw_to(.12, -1), yaw=sh, up=-.02, lean=.06 * g, w=lerp(1.0, 1.12, g), by=lerp(.3, -.28, g), bt=lerp(.4, -.8, g), gx=.12, mc=-.45, mw=.8, lu=blink(T), aR=lerp(.2, 1.35, g), sR=.10, eR=lerp(.3, .55, g), aL=.15)); u = eio(t / d); p = (lerp(.52, .60, u), lerp(2.35, 2.95, u), lerp(3.7, 3.8, u)); look(p, (lerp(.56, .60, u), 9.0, lerp(4.02, 3.92, u)), lerp(33, 36, u), roll=lerp(-.03, .03, u), T=T); klight((.9, 8.6, 3.8), p, key=100, rim=480, fill=42, side=1); return dict(BR0, rain=.35)
def b1(T, t, d):
    """Nobody knows what's at the top."""
    setup('town', ropes=True, hero=True); night(T); RF.set(T, skip=(0,)); HR.set(T, tagz=5.6, tagyaw=.4); u = eio(t / d); look((lerp(.6, 1.1, u), lerp(6.2, 6.9, u), lerp(1.2, 3.2, u)), (lerp(1.2, 1.9, u), lerp(9.6, 9.0, u), 60), lerp(19, 24, u), roll=lerp(-.25, .30, u), T=T); return dict(BR0, rain=.6)
BP = (-5.0, 4.6)                                              # the neighbor's rope is number 1 of the field
def baker(T, u):
    """he pulls at u = 0 and is gone"""
    up = ein(seg(u, .30, .62)) * 75; g = eio(seg(u, -1.20, -.70)); z = lerp(4.6, 3.6, eio(seg(u, -.05, .10))); v = {**B0, **dict(x=-5.75, y=4.25, z=up, ry=yaw_to(.95, -.45), yaw=.45 * math.sin(seg(u, -2.2, -1.1) * 6.28) * (1 - g), w=lerp(.45, .1, g) if u < .28 else 1.25, by=.4 if u < .28 else 1.2, bt=-.4 if u < .28 else .9, mc=.7 if u < .28 else -.8, o=0 if u < .30 else .95, gx=.3, gy=.35 * g, lean=-.12 * eio(seg(u, -.05, .1)) * (u < .3), sq=.10 * eio(seg(u, -.05, .1)) * (u < .3) - .22 * (up > .5), tr=.8 * (up > .5), lL=.5 * math.sin(T * 30) * (up > .5), lR=-.5 * math.sin(T * 30) * (up > .5))}
    q = Vector((BP[0] - .24, BP[1] - .18, z + up)); grab(BA, v, T, g, R=q + Vector((0, 0, .36)), L=q + Vector((0, 0, -.30)), pR=(.3, -.8, -1), pL=(.3, .8, -1))
    kid(BA, T, v); return up
def shoes_stay(u):
    if '_sh' not in globals():
        keep = BA.v; BA.free(); baker(0, -2.4); bpy.context.view_layer.update(); globals()['_sh'] = [BA.shoe[q].matrix_world.copy() for q in 'LR']
    gone = u > .30; [setattr(BA.shoe[q], 'hide_render', gone) for q in 'LR']; [setattr(c, 'hide_render', gone) for q in 'LR' for c in BA.shoe[q].children]; w = bump(u - .42, .22) * math.sin((u - .42) * 26) * .30 if u > .42 else 0
    [setattr(o, 'hide_render', not gone) for o in SHOEP]
    for i, o in enumerate(SHOES): o.matrix_world = Matrix.Translation((0, 0, 0)) @ _sh[i] @ Matrix.Rotation(w * (1 if i else -.6), 4, 'Y')
def b2(T, t, d):
    """Our neighbor wanted to find out."""
    u = T - EV['yank']; setup('town', 'BA', ropes=True); night(T); RF.set(T, wave=EV['yank'] + .10, src=BP); baker(T, u) if u < .30 else None; shoes_stay(u); up = baker(T, u); w = eio(seg(u, .34, .60)); k = eio(t / d); p = (lerp(-3.4, -3.7, k), lerp(-1.2, -.6, k), lerp(2.3, 2.0, k)); look(p, (lerp(-5.5, -5.3, w), 5.0, lerp(lerp(3.0, 9.5, w), 2.6, eio(seg(u, .85, 1.25)))), lerp(27, 30, k), roll=lerp(.02, -.03, k) + .05 * bump(u - .30, .2) * (u > .3), sh=.10 * bump(u - .30, .25) * (u > .30), T=T); klight((-5.6, 4.3, 3.4 if up < 1 else 1.6), p, key=95, rim=300, fill=34, side=1); return dict(BR0)
def b3(T, t, d):
    """We still have his shoes."""
    setup('town', 'N LU DA', ropes=True); night(T); RF.set(T); shoes_stay(4.0); g = eio(seg(t, .55, .95)); u = eio(t / d); kid(N, T, dict(x=-6.95, y=8.0, ry=yaw_to(.25, -1), up=lerp(-.42, .55, g), w=.9, by=.6, bt=.6, mc=-.4)); kid(DA, T, dict(x=-3.55, y=9.45, ry=yaw_to(-.2, -1), up=lerp(-.40, .55, eio(seg(t, .75, 1.15))), w=.8, by=.6, bt=.5, mc=-.4)); lulu(T, dict(x=-5.30, y=6.75, ry=yaw_to(.05, -1), up=-.2 + .5 * g))
    p = (lerp(-4.5, -4.9, u), lerp(.2, .9, u), lerp(.95, .80, u)); look(p, (-5.45, 5.6, lerp(1.35, 1.7, u)), lerp(26, 29, u), roll=lerp(.03, .0, u), T=T); klight((-5.4, 6.4, 2.0), p, key=110, rim=330, fill=40, side=1); return dict(BR0)
def c1(T, t, d):
    """So we walk around them. And we never look up."""
    setup('town', 'N LU DA', ropes=True, tram=True); TRM.e.location = (-3.7, 76 - 8.5 * t, 0); night(T); RF.set(T); y = 24.6 - 2.35 * t
    for ch, off, ph, dx in ((N, 0, 0, 0), (LU.c, 2.6, 1.2, 2.15), (DA, 6.2, 2.0, -1.0)):
        Y = y + off; x = 1.3 * math.sin(Y * .42) + dx - .6; dxdy = 1.3 * .42 * math.cos(Y * .42); v = {**walkv(T, 1.05 if ch is not LU.c else 1.6, ph), **dict(x=x, y=Y, ry=yaw_to(-dxdy, -1), up=-.52, yaw=.08 * math.sin(T * 2 + ph), w=.55, by=-.1, bt=.6, mc=-.35, gy=-.4)}; lulu(T, v, swing=(.05 * math.sin(T * 9), .04)) if ch is LU.c else kid(ch, T, v)
    u = t / d; p = (lerp(2.9, 2.3, u), y - lerp(8.2, 6.8, u), lerp(5.0, 4.4, u)); look(p, (-.5, y + 4.6, lerp(3.0, 2.7, u)), 25, roll=lerp(-.03, .02, u), T=T); klight((-.4, y + .5, 3), p, key=85, rim=320, fill=34, side=1); return dict(BR0)
def step_m(side, x, y, z, a=0.0): return CO.world((x, y, z), rx=a, k=8.0) @ np.diag((float(side), 1.0, 1.0, 1.0))
LEGP = [np.asarray(FTO.V)[np.abs(np.asarray(FTO.V)[:, 2] - z_) < .5].mean(0) for z_ in (13.4, 23.0)]       # the axis of the lower leg: the clouds open a little around it
def c2(T, t, d):
    """Because every night, something walks up there."""
    setup('town', ropes=True, foot=True); s0, s1 = EV['steps'][:2]; u = T - s0; w = T - s1; night(T, 1.0 - .45 * max([bump(T - s_, .14) if T > s_ else 0 for s_ in (s0, s1)])); RF.set(T, wave=s0, src=(0, 160)); one = w < -.62
    if one: z = 112 * ein(seg(-u, 0, .60)) + 5; FTO.pose(step_m(1, -30, 212, z, 14 * seg(-u, 0, .5)))
    else: z = 112 * ein(seg(-w, 0, .55)) + 3; FTO.pose(step_m(-1, 27, 176, z, 14 * seg(-w, 0, .5)))
    k = max(fl(u, -.14), fl(w, -.14)); NT.flash(H, .40 * k); sh = .55 * (bump(u, .22) * (u > 0) + 1.4 * bump(w, .25) * (w > 0)); q = eio(t / d); p = (lerp(14, 6, q), lerp(-52, -44, q), lerp(50, 46, q)); look(p, (lerp(-3, 1, q), 170, lerp(58, 64, q)), lerp(27, 30, q), roll=lerp(.03, -.03, q), sh=sh, T=T); glight((-24 if one else 24, 160, 60), p, key=.35, low=.22, rim=1.2, r=170, side=-1); Q = np.array(FTO.o.matrix_world); lo, hi = ((Q @ np.append(LEGP[n_], 1))[:3] for n_ in (0, 1)); return dict(BR0, movers=[AI.mover(tuple(lo), tuple(hi), r=13, rb=16, push=.5, gap=1.0, skin=1.0)], z0=132, z1=186, rain=.55, flash=k, flashp=(0, 420, 250), flashr=300, flashsil=.6)
FS = dict(near=90, far=1100, k=.60, shade=.58, sat=1.28, col=(.72, .52, .35)); at_ = lambda n, x, y, z=None: (FD.AT[n][0] + x, FD.AT[n][1] + y, FD.gz(n, FD.AT[n][0] + x, FD.AT[n][1] + y) if z is None else z)
def morning(d_): FD.sun(FI, d_); return dict(FS, mode='field', sun=[-q for q in d_])
def c3(T, t, d):
    """And every morning, another town is gone."""
    setup('field'); u = eio(seg(t, .25, d)); look(at_('gone', lerp(-1.2, 1.5, u), lerp(-80, -62, u), lerp(4.4, 88, u)), at_('gone', lerp(-2.4, -3.0, u), lerp(-40, 92, u), lerp(5.0, -6, u)), lerp(27, 25, u), roll=lerp(-.03, .03, u), T=T); FI['sign'].rotation_euler = (.03, -.07 + .05 * math.sin(T * 3.0), .10); return morning((.86, -.20, -.36))
def kitch(k=1.0): KI.lights(KT, k); D.materials.get
def d1(T, t, d):
    """This is my little sister, Lulu."""
    setup('kitchen', 'LU'); on = eio(seg(T, EV['lulu'] - .05, EV['lulu'] + .06)); kitch(lerp(.05, 1.0, on)); KT['table'].location = (-20, 0, 0); s_ = min(t, EV['lulu'] - CUT['d1']); y = lerp(3.0, 1.0, eio(s_ / 1.3)); lulu(T, dict(x=-.4, y=-400 + y, ry=yaw_to(.02, -1), tilt=lerp(.0, .42, eio(seg(t, .45, 1.0))) * (1 - on) + .10 * on * math.sin(T * 5), **{k: v for k, v in walkv(T, .6).items() if k in ('lL', 'lR')} if on < .5 else {}, aL=.1, aR=.1 + 0 * on), swing=(.05 * math.sin(T * 3), 0))
    u = eio(t / d); p = K0 + Vector((lerp(-.2, -.35, u), lerp(-6.8, -4.6, u), lerp(1.5, 1.75, u))); look(p, K0 + Vector((-.4, 1.0, lerp(1.7, 1.55, u))), lerp(28, 34, u), roll=lerp(.06, .0, on), T=T); klight(K0 + Vector((-.4, y, 1.8)), p, key=150 * on, rim=lerp(620, 260, on), fill=lerp(3, 60, on), side=1, kc=(1, .82, .60)); return dict(mode='kitchen', gain=1.0)
def bonk(T, tb, x0, x1, y0, y1, ry, v=None, arms=1.5):
    """she walks from 0 to 1 and hits something at tb"""
    u = T - tb; w = clamp(1 + u / .75) if u < 0 else 1 - .10 * eout(seg(u, 0, .16)); q = bump(u, .10) if u > 0 else 0; V_ = {**(walkv(T, 1.7) if u < 0 else {}), **dict(x=lerp(x0, x1, w), y=lerp(y0, y1, w), ry=ry, sq=.32 * q, lean=.05 - .30 * eout(seg(u, 0, .16)) * (u > 0) + (.0), aL=.3 + arms * (u > 0) * (1 - eio(seg(u, .3, .6))), aR=.3 + arms * (u > 0) * (1 - eio(seg(u, .3, .6))), tilt=.18 * math.sin(max(0, u) * 22) * bump(max(0, u), .25))}; V_.update(v or {}); lulu(T, V_, swing=(0, -.42 * eout(seg(u, 0, .10)) * bump(max(0, u - .05), .20) if u > 0 else .10)); return u
def d2(T, t, d):
    """She walks into everything."""
    b1_, b2_, b3_ = EV['bonk']; m1, m2 = (b1_ + b2_) / 2 + .12, (b2_ + b3_) / 2 + .12
    if T < m1:
        setup('kitchen', 'LU'); kitch(); KT['table'].location = (-20, 0, 0); u = bonk(T, b1_, 2.2, 4.26, -399.2, -396.74, yaw_to(.62, .80)); p = K0 + Vector((1.2, -3.0, 2.2)); look(p, K0 + Vector((4.4, 3.2, 1.9)), 27, sh=.10 * bump(u, .12) * (u > 0), T=T); klight(K0 + Vector((3.6, 2.4, 1.6)), p, key=150, rim=300, fill=60, side=-1, kc=(1, .82, .6))
    elif T < m2:
        setup('kitchen', 'LU'); kitch(); KT['table'].location = (0, 0, 0); u = bonk(T, b2_, -5.8, -4.10, -400.18, -400.18, yaw_to(1, 0)); j = .10 * bump(u, .16) * math.sin(u * 40) * (u > 0); KT['table'].location = (j, 0, abs(j) * .6); p = K0 + Vector((-3.9, -6.6, 2.3)); look(p, K0 + Vector((-3.4, 0, 1.9)), 30, sh=.08 * bump(u, .12) * (u > 0), T=T); klight(K0 + Vector((-4.2, 0, 1.6)), p, key=150, rim=300, fill=60, side=1, kc=(1, .82, .6))
    else:
        setup('kitchen', 'LU DA'); kitch(); KT['table'].location = (-20, 0, 0); u = bonk(T, b3_, -4.1, -2.28, -399.35, -399.35, yaw_to(1, -.1)); j = bump(u, .22) * (u > 0); kid(DA, T, dict(x=.10, y=-399.0, ry=yaw_to(.35, -1), side=-.10 * j, sq=.05 * j, w=lerp(.35, 1.2, j), by=lerp(0, 1, j), o=.7 * j, mc=lerp(.6, -.4, eio(seg(u, 0, .1))), up=-.05 - .35 * eio(seg(u, .25, .5)), yaw=-.5 * eio(seg(u, .25, .5)), aR=1.3, eR=1.4, sR=.2)); p = K0 + Vector((-2.4, -7.2, 2.6)); look(p, K0 + Vector((-.95, 1.0, 2.35)), 30, sh=.07 * j, T=T); klight(K0 + Vector((-.6, 1.0, 2.4)), p, key=160, rim=320, fill=60, side=1, kc=(1, .82, .6))
    return dict(mode='kitchen')
def d3(T, t, d):
    """There's only one way to stop her. (tug) Ow."""
    setup('kitchen', 'LU N'); kitch(); KT['table'].location = (-20, 0, 0); u = T - EV['tug']; x = lerp(-3.4, 1.0, clamp(1 + u / 1.9)) if u < 0 else 1.0 - .22 * eout(seg(u, 0, .16)); pull = eout(seg(u, -.04, .10)); y = -399.0; hx = x - .62; o = loud('luow', T)
    lulu(T, {**(walkv(T, 1.7) if u < 0 else {}), **dict(x=x, y=y, ry=yaw_to(1, -.12), up=.55 * pull * bump(max(0, u), .8), lean=-.16 * pull * bump(max(0, u), .5), aL=.3 + .9 * pull * bump(max(0, u), .4), aR=.3 + .9 * pull * bump(max(0, u), .4), o=.5 * o)}, swing=(0, .55 * pull * bump(max(0, u), 1.2)))
    nx = min(x - 2.35, -1.55); g = Vector((lerp(nx + .9, nx + .62, pull), y - .12, lerp(2.55, 2.75, pull))); v = {**B0, **(walkv(T, 1.4) if u < -.1 else {}), **dict(x=nx, y=y + .05, ry=yaw_to(1, -.30), lean=.05 - .10 * pull, w=.45, by=-.1, bt=-.2, mc=.35 if u < .3 else .75, gy=-.25, gx=.2, lu=.25)}; N.reach('R', tuple(g), v, (0, -.6, -1)); kid(N, T, v); h0 = Vector((x - .28, y - .02, 2.05)); r_ = np.random.default_rng(2); uu = np.linspace(0, 1, 12)[None, :, None]; a, b = np.array(h0), np.array(g); off = r_.normal(0, .055, (110, 1, 3)); sag = .32 * (1 - pull); Q = a * (1 - uu) + b * uu + off * (1 - .75 * uu) + np.array([0, 0, -1.0]) * sag * 4 * uu * (1 - uu); LOCK.set(Q.astype(np.float32), np.full((110, 12), .011, np.float32)); LOCK.show(True)
    k = eio(t / d); cx = lerp(-1.6, .0, eio(seg(t, 0, EV['tug'] - CUT['d3']))); p = K0 + Vector((cx + lerp(-.2, .2, k), -lerp(6.6, 5.2, k), 2.4)); look(p, K0 + Vector((cx - .1, 1.0, lerp(2.2, 2.15, k))), lerp(28, 31, k), roll=.02, T=T); klight(K0 + Vector((cx, 1.0, 2.2)), p, key=160, rim=320, fill=60, side=1, kc=(1, .82, .6)); return dict(mode='kitchen')
def d4(T, t, d):
    """Mom says it's the hair. (click) Oh! Hi!"""
    setup('kitchen', 'LU MO'); kitch(); KT['table'].location = (-20, 0, 0); u = T - EV['click']; k = eio(seg(u, -.30, .06)); o = loud('luhi', T); hop = abs(math.sin(max(0, u - .2) * 9)) * bump(max(0, u - .2), .8); wv = eio(seg(u, .55, .75))
    lulu(T, dict(x=-.35, y=-399.4, ry=yaw_to(.08, -1), z=.10 * hop, up=.12 * k, yaw=-.12 * k + .1 * math.sin(T * 6) * wv, tilt=.10 * math.sin(T * 5) * wv, w=1.05, es=1.10, pu=1.15, by=.7 * k, mc=.95, mw=1.05, o=max(.75 * o, .12 * k), te=1, blush=.6, aR=lerp(.2, 2.6, wv), sR=.5, eR=.4 + .5 * math.sin(T * 14) * wv, aL=.2), hair=k)
    hd = Vector((-.35 - .30, -399.4 - .36, 2.05)); back = eio(seg(u, .10, .5)); g = hd.lerp(Vector((-2.4, -398.6, 2.4)), max(back, 1 - eio(seg(u, -.85, -.32)))); v = {**B0, **dict(x=-2.75, y=-398.4, ry=yaw_to(.95, -.55), lean=.12, up=-.35, yaw=.1, w=.55, by=.3, mc=.8, gx=.2, gy=-.3, lu=blink(T, 2.7, 1))}; MO.reach('L', tuple(g), v, (-.2, -.8, -1)); kid(MO, T, v)
    e = eio(t / d); p = K0 + Vector((lerp(.2, -.25, e), lerp(-5.4, -3.7, e), lerp(2.1, 1.95, e))); look(p, K0 + Vector((lerp(-.75, -.40, eio(seg(u, -.4, .3))), 1.0, lerp(1.95, 1.85, e))), lerp(32, 38, e), roll=lerp(-.02, .03, e), T=T); klight(K0 + Vector((-.4, .6, 2.0)), p, key=190, rim=360, fill=75, side=1, kc=(1, .84, .64)); return dict(mode='kitchen', gain=1.0 + .25 * bump(u, .25) * (u > 0))
def e1(T, t, d):
    """But the footprints came closer."""
    setup('field'); u = eio(t / d); look(at_('row', lerp(40, -6, u), lerp(-20, -178, u), lerp(170, 64, u)), at_('row', lerp(0, 0, u), lerp(330, 90, u), -6), lerp(30, 25, u), roll=lerp(-.08, .04, u), T=T); return morning((.86, -.18, -.34))
def e2(T, t, d):
    """Dad measured one."""
    setup('field', 'DA'); cx, cy = -17, 4; a, b = at_('row', cx - 1, cy + 34, -4.6), at_('row', cx + 4, cy - 33, -4.6); g = eio(seg(t, .1, .9)); tape(a, Vector(a).lerp(Vector(b), max(.06, g)), w=1.6); q = Vector(a).lerp(Vector(b), max(.06, g)); kid(DA, T, {**walkv(T, 1.6), **dict(x=q.x, y=q.y - .6, ry=yaw_to(.05, -1), s=1.0, lean=.35, aL=.9, aR=.9, w=.6)}); DA.c.root.location.z = FD.gz('row', q.x, q.y) + .1 if hasattr(DA, 'c') else 0
    u = eio(t / d); look(at_('row', cx + lerp(14, 4, u), cy - lerp(34, 18, u), lerp(74, 88, u)), at_('row', cx, cy + 1, -5), 30, roll=lerp(-.12, .12, u), T=T); klight(q + Vector((0, 0, 3)), Vector(cam.location), key=0, rim=0, fill=0); return morning((.80, .30, -.52))
DP = Vector((20.0, -46.0, 66.0))
def e3(T, t, d):
    """Then he measured our town. - It fits."""
    c = EV['fits'] - .35 - CUT['e3']; setup('town', 'DA', ropes=True); night(T); RF.set(T); f = loud('fits', T)
    if t < c:
        u = t / c; v = {**B0, **dict(x=DP.x, y=DP.y, z=DP.z - 3.0, ry=yaw_to(-.28, 1), lean=.05, up=-.25, w=.4)}; w = lerp(.6, 1.9, eio(seg(t, .15, .8))); m = Vector((DP.x - .35, DP.y + 1.0, DP.z + 2.55)); [setattr(o, 'hide_render', False) for o in LADDER]; a, b = m + Vector((-w * .95, -.25 * w * .3, 0)), m + Vector((w * .95, .25 * w * .3, 0)); DA.reach('L', tuple(a if False else b), v, (0, 0, -1)); DA.reach('R', tuple(a), v, (0, 0, -1)); kid(DA, T, v); tape(a, b, w=.26, up=(0, 1, .6)); p = DP + Vector((lerp(1.9, 1.5, u), lerp(-9.0, -7.8, u), lerp(4.6, 4.2, u))); look(p, (lerp(4, 5, u), 40, lerp(16, 20, u)), lerp(25, 27, u), T=T); klight(DP + Vector((0, 0, .6)), p, key=60, rim=300, fill=22, side=1)
    else:
        DA.free(); [setattr(o, 'hide_render', False) for o in LADDER]; u = t - c; w = eio(seg(u, .05, .30)); kid(DA, T, dict(x=DP.x, y=DP.y, z=DP.z - 3.0, ry=yaw_to(-.12, -1), w=lerp(.5, 1.2, w), es=lerp(1, 1.12, w), pu=lerp(1, .5, w), by=lerp(-.3, 1.1, w), bt=.9 * w, mc=-.6, sweat=w, o=.5 * f, mw=.8, up=.02, tr=.25 * w)); p = DP + Vector((lerp(-.4, -.25, u), -lerp(5.0, 4.0, eio(u / 1.6)), 1.3)); look(p, DP + Vector((0, 0, 1.15)), lerp(34, 44, eio(u / 1.6)), roll=.03, T=T); klight(DP + Vector((0, 0, 1.2)), p, key=120, rim=420, fill=40, side=-1)
    return dict(BR0, rain=.3, fog=.004)
TORCH = light('SPOT', (0, 0, 0), 0, (1, .92, .75), .3, name='torch'); TORCH.data.spot_size = .9
def f1(T, t, d):
    """So I followed them."""
    setup('field', 'N'); y = 92 - 3.2 * t; q = at_('row', 34, y); kid(N, T, {**walkv(T, 1.35), **dict(x=q[0], y=q[1], ry=yaw_to(.05, -1), up=-.15, yaw=-.55, w=.75, by=.4, bt=.3, gy=-.2)}); N.c.root.location.z += q[2]; u = t / d; p = at_('row', lerp(40.5, 39.5, u), y - 9.5, q[2] + 3.6); look(p, at_('row', 28, y + 3, q[2] + 2.4), 25, roll=.02, T=T); klight(Vector(q) + Vector((0, 0, 3)), p, key=60, rim=0, fill=60, side=-1, kc=(1, .75, .5), fc=(.7, .75, .9)); return morning((-.80, .45, -.36))
def f2(T, t, d):
    """And they were strange. They went in circles."""
    setup('field', 'N'); u = eio(t / d); q = at_('ring', 14, -14); kid(N, T, dict(x=q[0], y=q[1], ry=lerp(-1.2, 1.4, u), w=1.0, by=.6, up=-.1, aR=2.2, eR=1.6, sR=.3)); N.c.root.location.z += q[2]; a = lerp(-1.9, -1.15, u); r_ = lerp(120, 250, u); look(at_('ring', r_ * math.cos(a), r_ * math.sin(a), lerp(60, 330, u)), at_('ring', 0, 0, 0), lerp(30, 34, u), roll=lerp(-.1, .1, u), T=T); return morning((.80, .10, -.52))
def f3(T, t, d):
    """They went into the lake."""
    setup('field'); u = eio(t / d); look(at_('lake', lerp(40, 10, u), lerp(420, 300, u), lerp(70, 60, u)), at_('lake', 0, lerp(150, 20, u), -4), 27, roll=lerp(.06, -.03, u), T=T); return morning((.72, -.50, -.36))
def f4(T, t, d):
    """And then, straight into the mountain."""
    setup('field', 'N'); q = at_('wall', 8, -148); u = eio(t / d); r_ = eio(seg(t, .7, 1.5)); kid(N, T, dict(x=q[0], y=q[1], ry=yaw_to(-.06, 1), up=.55 * r_, aL=.2, aR=.2)); N.c.root.location.z += q[2]; look(at_('wall', lerp(11, 15, u), lerp(-160, -182, u), q[2] + lerp(3.0, 5.0, u)), at_('wall', lerp(6, 0, r_), lerp(-120, 120, r_), lerp(q[2] + 3, 118, r_)), lerp(26, 21, r_), roll=lerp(.03, -.02, u), T=T); klight(Vector(q) + Vector((0, 0, 3)), Vector(cam.location), key=0, rim=60, fill=40); return morning((.86, .34, -.40))
def f5(T, t, d):
    """Just like Lulu... and the fridge."""
    setup('kitchen', 'LU'); kitch(); KT['table'].location = (-20, 0, 0); u = T - EV['fridge']; w = clamp(1 + u / .8); sl = eio(seg(u, .55, 1.5)); lulu(T, {**(walkv(T, 1.7) if u < 0 else {}), **dict(x=lerp(5.4, 5.65, w), y=lerp(-399.6, -397.12, w), ry=yaw_to(.02, 1), sq=.30 * bump(u, .10) * (u > 0), z=0, aL=.3 + 2.5 * eout(seg(u, -.03, .06)), aR=.3 + 2.5 * eout(seg(u, -.03, .06)), sL=.6, sR=.6, lL=-.2 * sl, tilt=.2 * sl)}, swing=(0, -.35 * bump(max(0, u), .25) * (u > 0))); LU.c.root.location.z = 0
    p = K0 + Vector((lerp(4.6, 5.0, t / d), -6.2, 2.5)); look(p, K0 + Vector((5.55, 3.0, 2.35)), lerp(26, 29, t / d), sh=.12 * bump(u, .14) * (u > 0), T=T); klight(K0 + Vector((5.6, 2.4, 1.8)), p, key=170, rim=200, fill=70, side=-1, kc=(1, .82, .6)); return dict(mode='kitchen')
def f6(T, t, d):
    """It wasn't hunting us. It couldn't SEE us."""
    setup('field', 'N'); q = at_('wall', 8, -148); g = eio(seg(T, EV['see'] - .1, EV['see'] + .25)); k = eio(t / d); kid(N, T, dict(x=q[0], y=q[1], ry=yaw_to(-.05, -1), w=lerp(.8, 1.2, g), es=lerp(1, 1.12, g), pu=lerp(1, .62, g), by=lerp(.1, 1.1, g), bt=lerp(.1, .8, g), mc=-.1, o=.18 * g, mw=.7, gx=lerp(.5, 0, eio(seg(t, .5, .9))), gy=.15, up=.02 + .04 * g, lu=blink(T, 2.2, .4) * (1 - g))); N.c.root.location.z += q[2]; dd = lerp(13.5, 4.0, k); look((q[0] + .35, q[1] - dd, q[2] + 3.75), (q[0], q[1], q[2] + lerp(4.4, 3.72, k)), lerp(74, 23, k), T=T); klight(Vector(q) + Vector((0, 0, 3.7)), Vector(cam.location), key=95, rim=300, fill=45, side=1, kc=(1, .72, .45), rc=(1, .8, .6)); return morning((.86, .34, -.40))
FT0 = lambda z, a=0.0, x=0.0, y=48.0: CO.world((x, y, z), rx=a, k=8.0)
def g1(T, t, d):
    """That night, something covered the moon. It wasn't a cloud."""
    setup('town', 'N', ropes=True, foot=True); night(T); RF.set(T); SKY.show(True); SC.world = SKY.world; w = eio(seg(t, .5, d - .1)); FTO.pose(FT0(lerp(62, 46, w), lerp(-7, -2, w), lerp(62, 6.6, w), lerp(98, 90, w))); H['sun'].data.energy = SUN0[1] * (1 - .8 * seg(w, .55, .95)); glight((4, 60, 50), (0, 0, 0), key=.03, low=.12, rim=.5, r=70); kid(N, T, dict(x=.6, y=9.4, ry=yaw_to(.1, 1), up=.62, aL=.15, aR=.15)); u = eio(t / d); p = (lerp(-1.2, -.6, u), lerp(1.8, 3.2, u), lerp(1.7, 1.9, u)); look(p, (lerp(1.0, 1.4, u), 16, lerp(11.5, 13.5, u)), lerp(22, 24, u), roll=lerp(-.03, .02, u), T=T); klight((.6, 9.4, 3.2), p, key=40, rim=330 * (1 - .7 * w), fill=26, side=1); return dict(BR0, mode='sky', moond=(.06, .80, .72), rain=0, cover=.18, density=.35, fog=.004, lamps=NT.lampdata(H))
def g2(T, t, d):
    """It was a foot."""
    setup('town', '', ropes=False, foot=True); night(T); z = lerp(78, 52, eio(t / d)); FTO.pose(FT0(z, -5, 1.5, 62)); u = eio(t / d); p = (lerp(-2.6, -1.4, u), lerp(-9, -7, u), 2.0); look(p, (0, 22, lerp(20, 24, u)), lerp(19, 21, u), roll=lerp(.07, -.03, u), sh=.03, T=T); glight((0, 26, z), (0, 20, 0), key=.10, low=.55, rim=.9, r=90); return dict(BR0, rain=.45)
