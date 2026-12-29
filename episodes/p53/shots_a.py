# ---------------------------------------------------------------- shots
MOBILE = [o_ for o_ in D.objects if 'mobile' in o_.name.lower() or 'planet' in o_.name.lower()]; CA = ((.42, -2.55, 4.75), (.36, 5.0, 5.12), 36.0); DY = -2.62; SHOTS_MOM = []
def back(u, s=1.8): u = clamp(u) - 1; return u * u * ((s + 1) * u + s) + 1
def ein(u): u = clamp(u); return u ** 3
def lin3(a, b, u): return tuple(lerp(x_, y_, u) for x_, y_ in zip(a, b))
CP = dict(loc=(.0, -.15, 2.72), s=.68, tilt=-.30)
def capTM(T=0.0, k=1.0, **kw): bpy.context.view_layer.update(); NC_.on(TM.o['head'].matrix_world @ Matrix.Translation(CP['loc']) @ Matrix.Rotation(CP['tilt'], 4, 'X') @ Matrix.Rotation(.06, 4, 'Y') @ Matrix.Scale(CP['s'] * k, 4), T, **kw)
def wrist(ch, s='R'): bpy.context.view_layer.update(); return ch.body.matrix_world @ Vector(ch.wr[s][1])
def mug(T, s='R', off=(0, -.18, -.12), steam=True, sc=.95): w = wrist(MO, s); MUG.location = w + Vector(off); MUG.scale = (sc,) * 3; MUG.rotation_euler = (0, 0, .5); [setattr(o, 'hide_render', not steam) for o in STM]; [setattr(o, 'rotation_euler', (0, 0, T * 1.3 + i)) for i, o in enumerate(STM)]
CARS = [(o, o.location.copy(), o.rotation_euler.copy()) for o in TWN['cars']]; TREES = [(o, o.rotation_euler.copy()) for o in TWN['trees']]
def quake(T, a=1.0, wind=0.0):
    """cars jump, trees bend, the lamps flicker"""
    for i, (o, l, r) in enumerate(CARS): h = abs(math.sin(T * 13 + i * 1.7)) * .75 * a; o.location = l + Vector((0, 0, h)); o.rotation_euler = (r.x + .07 * a * math.sin(T * 17 + i), r.y + .06 * a * math.cos(T * 19 + 2 * i), r.z + .05 * a * math.sin(T * 9 + i))
    for i, (o, r) in enumerate(TREES): o.rotation_euler = (r.x, r.y, r.z); o.rotation_euler.rotate_axis('X', 0); o.rotation_euler = (Matrix.Rotation(wind * (.30 + .06 * math.sin(T * 23 + i)), 3, 'X') @ r.to_matrix()).to_euler()
_fl = [o_ for o_ in TWO if 'flags' in o_.name]
def flags_(on): [setattr(o_, 'hide_render', not on) for o_ in _fl]
def near(bits, c, r=7.0): [setattr(o_, 'location', (0, -9000, 0)) for o_, *_ in bits.o if (o_.location - Vector(c)).length < r]
def front(on): [setattr(o_, 'visible_camera', on) for o_ in H['front']]
def outside(moon=True): town(True); flags_(False); room(False); house(True); STARS.hide_render = False; mood(0.0); BT.lamps(TWN, 1.0); BT.windows(TWN, .9)
FC = lambda M: M.r.location + Vector((0, -8, 16.4)) * M.kk                               # the middle of a giant's face
def s0(T, t, d):
    """ROOOAAAR. The mountain behind the town has a face"""
    outside(); slink(True); e = 1 - eio(seg(t, 1.62, 1.95)); g = eout(seg(t, 0, .10)); q = eio(seg(t, .05, d)); K.show(True); K.place(tw(0, 168, -20), 5.5); j = math.sin(T * 61); K.pose(T, op=(.80 + .20 * g + .05 * j) * e, wd=1.0, ba=1.0, br=.2, lid=.20, lidlow=.26, er=1.0 + .10 * math.sin(T * 47), k=1.9, pu=.17, gy=-.42, sm=-.2, shake=e, wind=.55 * e, breath=-1.5 * e, tilt=.012 * j * e, nod=.05 + .06 * e)
    GLK.set(K, key=1.15, fill=1.3, rim=1.3); quake(T, e, -.8 * e); [BT.windows(TWN, .95 if t > .12 + .09 * i else .0, k_) for i, k_ in enumerate(TWN['win'])]; BIRD.set(.15 + t, K.r.location + Vector((0, -10, 27)) * K.kk, 2.2, 1.0); LEAF.set(T, (tw(-9, 24, 1), tw(9, 52, 16)), (0, -34, -2), life=1.0, k=1.5)
    p = tuple(lin3(tw(-2.2, -9, 1.7), tw(.8, 17, 15.0), q)); f = FC(K); shoot(p, (lerp(f.x, f.x, q), f.y, lerp(f.z - 22, f.z - 6, q)), lerp(23, 27, q), .010 * e, roll=lerp(-.07, .03, q), T=T); near(LEAF, p, 9)
def s1(T, t, d):
    """What was THAT?!  -  That wasn't me!"""
    a, b_ = say('01', T), say('02', T); wk = eio(seg(t, .16, .26)); up = back(seg(t, 1.12, 1.34), 1.7); sh = math.exp(-t / .55); lo = eio(seg(t, 2.30, 2.50)); ltm = eio(seg(t, 1.22, 1.40)); mood(.78, lamp=.7, moon=1.0); bed(T, shake=.5 + 1.6 * sh); door(0)
    v = dict(w=lerp(-.6, .85, wk), lu=lerp(1.0, 0, wk), es=lerp(1, 1.12, wk), by=.6 * wk, bt=-.2 * wk, pu=.8, mc=-.2, yaw=lerp(0, .62, ltm) * (1 - lo), tilt=-.05, up=.10 * wk, gx=lerp(-.35 * math.sin(T * 7) * wk, .5, ltm) * (1 - lo), gy=.95 * lo, tr=.4 * sh); v.update(tk('01', T, .85, 1.05)) if t < 1.4 else None; nk(T, {**v, 'yaw': -v['yaw'], 'gx': -v['gx']}, off=.74 + .10 * wk + .06 * sh * math.sin(T * 41))
    tmh(T, up=lerp(-2.7, .86, up), tilt=6 + 3 * math.sin(T * 5) * (1 - lo), jaw=8 + 26 * b_, lid=-.35, eye=1.30, gx=lerp(.7, 0, lo), gy=.9 * lo, hy=lerp(-14, 0, lo) + 16 * math.sin((t - 1.4) * 15) * (1.40 < t < 2.2) * .5, hp=-10 * lo, grip=up > .5); capTM(T) if up > .1 else None
    k = eio(t / d); p = (lerp(.38, .24, k), lerp(-3.0, -2.5, k), 4.75); shoot(p, (lerp(.55, .12, eio(seg(t, 1.0, 1.4))), 5.0, lerp(5.0, 5.35, k)), lerp(35, 33, k), .016 * sh, roll=.03 * sh, T=T); RG.set((.2, 4.9, 5.0), p, key=235, rim=520, fill=80, side=1); LEAF.park()
def fingers(T, z, push, op=0.0):
    """his fingers come over the back wall and take the ceiling"""
    for h, x, s in ((HL, 6.35, 1), (HRt, -6.35, -1)): h.show(True); h.pose(HMx((x, 12.0 - 1.7 * push, z - .55), (0, -1, -.02), (0, .10, 1), 1.10), curl=((lerp(.05, .20, push), .10, .10),) * 3, spread=.12 + .03 * math.sin(T * 5 + s), thumb=.2)
def heads2(T, t, look, fear=1.0, scream=0.0, hair=0.0):
    """both in bed: Noob W and the monster beside him, very small under the sky"""
    j = math.sin(T * 43) * .03 * fear; nk(T, dict(w=lerp(1.0, .15, scream), lu=.75 * scream, es=1.14, pu=.62, by=.75, bt=-.35, mc=-.5 - .3 * scream, o=.85 * scream, mw=1 + .25 * scream, yaw=-.10 + j, gx=lerp(.0, -.55, look), gy=lerp(0, .9, look), tilt=.05 * math.sin(T * 31) * scream, up=.08), off=.80); tmh(T, up=.80, tilt=4 + 2 * math.sin(T * 37) * fear, jaw=7 + 34 * scream, lid=lerp(-.55, .7, scream * .6), eye=1.42, gx=lerp(0, .5, look), gy=lerp(0, .8, look), hy=-4); spikes(hair * math.sin(T * 39) * .5, hair * .5 * math.sin(T * 33), T)
def s2(T, t, d):
    """something takes the roof off, like the lid of a box"""
    room(True); STARS.hide_render = False; pu = eout(seg(t, .02, .22)); gap = eio(seg(t, .30, .52)); rip = ein(seg(t, 1.02, 1.46)); face = eio(seg(t, 1.10, 1.62)); inh = eio(seg(t, 1.62, d)); z = 10.5 + 4.3 * gap + 60 * rip; [setattr(o_, 'hide_render', rip > .9) for o_ in H['ceiling']]; CEIL.location = (0, 7.4 + 14 * rip, z); CEIL.rotation_euler = (-.10 * gap - .75 * rip, 0, .10 * rip); fingers(T, z, pu); mood(lerp(.70, .45, rip), lamp=lerp(.55, .2, rip), moon=1.0); bed(T, shake=.6)
    if rip > .98: [h.park() for h in (HL, HRt)]
    K.show(True); K.place((0, lerp(104, 66, face), lerp(-6.5, 9.0, face) + 1.2 * math.sin(T * 3) * (1 - face)), 3.0); K.pose(T, op=.10 * face + .30 * inh, ba=lerp(1., .7, face), br=.1, lid=lerp(.30, .10, face), lidlow=.2, er=.6, k=lerp(2.2, 1.3, face), pu=lerp(.15, .24, face), gy=-.35 - .2 * face, gx=.55 * math.sin((t - .45) * 7.5) * (1 - face), nod=-.03 * inh, breath=1.6 * inh, sm=-.1); GLK.set(K, key=lerp(.35, 1.05, face), fill=1.1, rim=1.2)
    lo = eio(seg(t, .75, 1.0)); heads2(T, t, lo); capTM(T, sw=.07 * math.sin(T * 29)); k = eio(t / d); p = (lerp(.30, .16, k), lerp(-7.3, -6.7, k), lerp(4.3, 3.7, k)); shoot(p, (lerp(.10, .05, k), 6.5, lerp(7.6, 11.0, eio(seg(t, .85, 1.5)))), lerp(25, 23.5, k), .010 * bump(t - .30, .25) + .014 * bump(t - 1.05, .3), roll=lerp(.02, -.01, k), T=T); RG.set((-.3, 4.9, 5.0), p, key=150, rim=520, fill=60, side=1, kc=(.72, .82, 1.0)); PAPR.set(T, ((-7, 0, 6), (7, 7, 9)), (0, 0, 6), life=1.6, k=.8) if rip > .3 else None; near(PAPR, p, 6)
def s3(T, t, d):
    """he roars into the room"""
    room(True); STARS.hide_render = False; CEIL.location = (0, 0, 900); g = eout(seg(t, 0, .12)); e = 1 - eio(seg(t, 1.36, 1.56)); j = math.sin(T * 59); mood(.5, lamp=.2 + .1 * j, moon=1.0); bed(T, shake=2.2 * e); K.show(True); K.place((0, lerp(43, 37, g), lerp(8.5, 5.5, g)), 1.95); K.pose(T, op=(.55 + .50 * g + .05 * j) * e, ba=1., br=.1, lid=.30, lidlow=.42, er=.9, k=1.6, pu=.16, shake=1.4 * e, wind=.7, nod=-.16, breath=-1.6, tilt=.012 * j); GLK.set(K, key=.95, fill=1.5, rim=1.2)
    heads2(T, t, .0, 1.6, scream=eio(seg(t, .02, .14)) * (.55 + .45 * e), hair=1.0 * e); u_ = t - .15
    if u_ < 0: capTM(T, up=.55 * seg(t, 0, .15), sw=.25 * math.sin(T * 41))
    elif u_ < .75: bpy.context.view_layer.update(); M_c = TM.o['head'].matrix_world @ Matrix.Translation(CP['loc']) @ Matrix.Rotation(CP['tilt'], 4, 'X') @ Matrix.Scale(CP['s'], 4); M_c.translation += Vector((2.6 * u_, -9 * u_ - 9 * u_ * u_, 5.2 * u_ - 3.0 * u_ * u_)); NC_.on(M_c @ Matrix.Rotation(7.5 * u_, 4, 'X') @ Matrix.Rotation(3.0 * u_, 4, 'Z'), T, up=.9)                                                   # the wind takes his cap
    PAPR.set(T, ((-7, 6, 3), (7, 9, 10)), (0, -22, 1.5), life=.75, k=.9); LEAF.set(T, ((-6, 7, 5), (6, 10, 12)), (0, -26, -2), life=.7)
    k = eio(t / d); p = (lerp(.05, .0, k), lerp(-5.2, -4.5, k), 3.7); shoot(p, (.0, 6.0, lerp(8.6, 8.9, k)), lerp(23, 24.5, k), .015 * e, roll=.02 * j * e, T=T); near(PAPR, p, 6.5); near(LEAF, p, 6.5); RG.set((-.3, 4.9, 5.0), p, key=170, rim=560, fill=70, side=1, kc=(.80, .86, 1.0))
def s4(T, t, d):
    """EXCUSE me?! everything flies, she does not move"""
    room(True); STARS.hide_render = False; CEIL.location = (0, 0, 900); a = say('04', T); o_ = ein(seg(t, .02, .14)); hit = bump(t - .14, .16) * (t > .14); door(112 * o_ + 5 * hit * math.cos(t * 40)); mood(.55, lamp=.3, moon=1.0); st = eio(seg(t, .12, .36)); w = 1 - eio(seg(t, .30, .75)); v = dict(x=lerp(-11.4, -6.2, st), y=DY - .1, ry=yaw_to(1, -.55), yaw=-.06, tilt=.03, w=-.05, lt=.10, by=-.50, bt=-.60, bc=.1, mc=-.7, aL=.12, eL=.3, sR=.12, aR=.55, eR=1.5); v.update(tk('04', T, .85, 1.05)); v['z'] = 0; mk(T, v); MO.reach('R', (v['x'] + 1.15, v['y'] - .85, 2.75), MO.v); mug(T, off=(.05, -.30, -.10), steam=False, sc=.80)
    PAPR.set(T, ((-3, 6, 2), (3, 9, 9)), (-16 * w, -9 * w, .6), life=.8, k=.9) if w > .05 else None; LEAF.set(T, ((-2, 6, 3), (4, 9, 9)), (-18 * w, -9 * w, 0), life=.8) if w > .05 else None; k = eio(t / d); p = (lerp(-1.6, -2.4, k), lerp(-6.6, -5.9, k), lerp(3.4, 3.9, k)); shoot(p, (-6.4, DY, lerp(4.1, 4.4, k)), lerp(31, 38, k), .020 * hit, roll=lerp(-.06, .0, k), T=T); RG.set((-6.2, DY, 4.4), p, key=330, rim=900, fill=120, side=1); FACING.append(('mom', MO, p))
