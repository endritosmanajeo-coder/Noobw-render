# ---- the shots
PAN = {}; PN = [None]; SP_ = {}; A3 = lambda *q: np.array(q, float); B2 = lambda t, a, w: math.exp(-((t - a) / w) ** 2); tk = lambda k, T, mx=.8, mw=1.0: talk(k, T, mx, mw)
def spot(n, p, to, e, ang=30, size=.2, col=(1, 1, 1), only=False):
    if n not in SP_: q = light('SPOT', (0, -900, 0), 0, (1, 1, 1), size, name='sp_' + n); q.visible_camera = False; q.data.spot_blend = .8; SP_[n] = q; (setattr(q.light_linking, 'receiver_collection', LC_ if only is True else only) if only else None); PARK.append(lambda q=q: setattr(q.data, 'energy', 0))
    q = SP_[n]; lamp_to(q, p, to, e * 10); q.data.spot_size = math.radians(ang); q.data.shadow_soft_size = size; q.data.color = col
def pov(p, to, lens, T, sh=.0016, ap=2, on=None, roll=0.0): br = Vector((.02 * math.sin(T * 1.9), 0, .035 * math.sin(T * 2.3))); shoot(Vector(p) + br, to, lens, sh=sh, roll=roll + .004 * math.sin(T * 1.1), T=T, ap=ap, on=on)
def night(k=1.0, moon=1.0): mood(.05, lamp=0, moon=.9 * moon, fill=.10 * k, glow=0)
def knees(T, k=0.0): BL.set([(1.4, .4 + k, 1.1), (2.6, .4 + k, 1.1)], edge=2.6, T=T)
def hall_light(k=1.0, end=1.0): lgt('end', hpos(CL_ - .3, 0, 5.4), hpos(8, 0, 0.5), 620 * end, 2.2, (.42, .60, 1.0)); lgt('rim', hpos(CL_ - 1.2, 1.6, 11.0), hpos(22, 0, 7), 420 * end, 1.2, (.50, .68, 1.0)); lgt('sky', hpos(CL_ - .5, 0, 6.5), hpos(4, 0, 0), 300 * end, 2.0, (.42, .60, 1.0)); lgt('low', hpos(3, 0, 7.2), hpos(24, 0, 9), 240 * k, 1.0, (.66, .78, 1.0))
FEAR = dict(w=1.0, es=1.28, pu=.55, by=1.0, bt=.75, mc=-.45, o=.10, mw=.8, wv=.55, tr=.30)
def boy(T, v=None, yaw=0.0, hands=False, key=170):
    """he sits in his bed, cold light from the door"""
    night(.6, .7); q = nsit(T, {**dict(y=3.3, z=1.50, up=.03, aL=.6, aR=.6, eL=2.0, eR=2.0, yaw=yaw), **FEAR, **(v or {})}); BL.set([(2.0, 1.75, 1.5)], edge=2.75, T=T); bpy.context.view_layer.update(); lgt('key', (-4.2, -2.6, 6.8), (2, 2.6, 5.2), key, 1.6, (.62, .78, 1.0)); lgt('warm', (5.6, 1.4, 3.6), (2, 2.8, 5.0), 26, 1.0, (1.0, .66, .40)); return q
def s0(T, t, d, z=(31, 38)):
    """something stands at the end of the hallway"""
    night(); hall_light(); door(166); knees(T); LEM.default_value = 2.2; thing('hall', T, look=tuple(POV)); k = eio(t / d); pov(POV, hpos(0, .0, lerp(4.4, 4.7, k)), lerp(z[0], z[1], k), T, on=hpos(24, 0, 6))
def s1(T, t, d):
    """his eyes"""
    boy(T, {**dict(gx=-.75, gy=.02, es=1.34, pu=.42, lu=.05 * max(0, math.sin(T * 37)) * (math.sin(T * 5) > 0)), **tk('02', T, .3, .6)}, yaw=-.45); TRS.set(T, wet=.8); h = headp(N); shoot(V3((-.75, .0, 5.2), (-.45, .4, 5.24), t / d), h + Vector((-.22, -.2, .10)), 70, sh=.002, T=T, ap=8, on=h + Vector((-.2, -.4, .1)))
def sb(T, t, d):
    """still there. When you blink"""
    s0(T, t, d, (44, 56)); k = eio(t / d); pov(POV, hpos(0, .0, lerp(4.95, 5.25, k)), lerp(44, 56, k), T, on=hpos(24, 0, 6), sh=.0024)
def s2(T, t, d):
    """it stands in his door"""
    night(.6, .5); hall_light(.5, .8); door(166); knees(T); LEM.default_value = .40; thing('door', T, look=tuple(POV)); spot('face', (-.5, -7.2, 7.6), (-6.7, -1.9, 5.9), 250, 24, .35, (.62, .78, 1.0)); spot('front', (.2, -2.2, 7.8), (-6.7, -1.75, 5.9), 190, 17, .25, (.66, .80, 1.0), only=True); spot('hand', (-2.2, -2.6, 6.6), (-7.5, -4.4, 4.8), 90, 22, .30, (.62, .78, 1.0), only=True); lgt('key', (1.0, 1.0, 9.6), (-6.2, -2.0, 3.0), 120, 1.6, (.50, .66, 1.0)); k = eio(t / d); pov(POV, (-7.2, -2.3, lerp(4.4, 4.8, k)), lerp(33, 42, k), T, on=(-7, -2.4, 5.4), sh=.0026)
def s3(T, t, d):
    """he holds his own eyes open"""
    c = eio(seg(t, d - .13, d - .04)); q = seg(t, .10, d - .1); boy(T, {**dict(gx=-.70, gy=.0, es=1.46, pu=.36, tr=.45, lu=c, aL=.9, aR=.9, tilt=.04 * math.sin(T * 3)), **tk('03', T, .55, .8)}, yaw=-.42); h = headp(N); [N.reach(sd, tuple(h + Vector((sx * 1.02 - .20 + (.10 if sx > 0 else -.12), -.42 + (.22 if sx < 0 else -.10), .30 + .015 * math.sin(T * 27 + sx)))), None, pole=(sx, .2, -.5)) for sd, sx in (('L', -1), ('R', 1))]; TRS.set(T, wet=1.0, L=(q ** 1.3, 1.0), R=(max(0, q * 1.25 - .35), .85) if q > .3 else None); shoot(V3((-1.5, -.9, 5.1), (-1.05, -.35, 5.15), t / d), h + Vector((-.10, -.2, -.05)), 52, sh=.003, T=T, ap=7, on=h + Vector((-.2, -.4, 0)))
def bedlight(k=1.0): spot('face', (4.4, 3.2, 7.4), (2.0, -1.2, 4.7), 230 * k, 32, .30, (.68, .82, 1.0)); lgt('key', (7.0, 2.6, 6.4), (2.2, -2.4, 2.8), 95 * k, 2.6, (.50, .68, 1.0)); lgt('rim', (-4.2, -7.4, 8.4), (1.6, -3.0, 4.6), 520 * k, 1.2, (.42, .60, 1.0)); lgt('end', (7.2, -7.6, 8.0), (3.0, -3.0, 4.2), 520 * k, 1.2, (.45, .62, 1.0)); lgt('low', (-2.6, .8, 1.9), (2.0, -1.8, 4.6), 22, 1.0, (1.0, .62, .36))
BLOOK = Vector((2.0, -2.6, 4.15)); DLOOK = Vector((-8.0, -2.5, 4.5))
def s4(T, t, d):
    """it sits at the end of his bed"""
    night(.5, .35); door(166); knees(T); LEM.default_value = .20; thing('bed', T, look=tuple(POV)); bedlight(); k = eio(t / d); pov(POV, BLOOK + Vector((0, 0, .15 * k)), lerp(30, 40, k), T, on=(2, -1.4, 4.8), sh=.0024)
def warmhall(k): lgt('warm', hpos(9.0, 1.2, 10.6), hpos(6, 0, 0), 900 * k, 1.0, (1.0, .70, .38)); lgt('low', hpos(1.6, 0, 8.6), hpos(9, 0, 2), 520 * k, 1.2, (1.0, .72, .42)); lgt('key', hpos(-.8, .4, 7.0), (-3, -.5, 0), 160 * k, 1.0, (1.0, .72, .42))
def s5(T, t, d):
    """Mom! Light in the hallway, nobody there"""
    a = eio(seg(t, .04, .42)); night(.6, .5); door(166); knees(T); on = t < .24
    if on: LEM.default_value = .20; thing('bed', T, look=tuple(POV)); bedlight()
    k = eio(seg(t, .20, .30)) * (.75 + .25 * (math.sin(T * 60) > -.2 if t < .5 else 1)); (None if on else warmhall(k)); to = BLOOK.lerp(DLOOK, a); q = POV + (to - POV).normalized() * 9; pov(POV, q, lerp(40, 34, a), T, on=(-8, -2.5, 4))
def s6(T, t, d):
    """he looks back: nothing"""
    a = eio(seg(t, .04, .46)); night(.7, .6); door(166); knees(T); warmhall(.8); lgt('key', (7.0, 2.6, 6.4), (2.2, -2.4, 2.8), 60, 2.6, (.50, .68, 1.0)); to = DLOOK.lerp(BLOOK, a); q = POV + (to - POV).normalized() * 9; pov(POV, q, lerp(34, 32, a), T, on=(2, -2, 3))
def s7(T, t, d):
    """a drop"""
    hit = .80; r = eio(seg(t, 0, .35)); e = eio(seg(t, hit + .02, hit + .10)); u = eio(seg(t, hit + .28, hit + .66)); boy(T, dict(gx=.0, gy=.05 - .75 * u, es=lerp(1.0, 1.42, e), pu=lerp(.95, .38, e), by=lerp(.5, 1.0, e), bt=lerp(.35, .8, e), mc=lerp(.25, -.5, e), o=lerp(.16 * r, .20, e), tr=.05 + .4 * e, lu=.28 * r * (1 - e), up=lerp(-.06, .30, u), w=1.0, wv=.5 * e), yaw=.0, key=130); TRS.set(T, wet=.5, L=(.05 + .30 * seg(t, hit, d), 1.35) if t >= hit else None); shoot(V3((1.55, -1.3, 5.0), (1.7, -.9, 5.0), t / d), (2.0, 2.6, 5.12), 50, sh=.002, T=T, ap=7, on=(2, 2.35, 5.2))
def mideye(n): M = LP[n]['headM']; e = .5 * (LH.eyes0[0] + LH.eyes0[1]) + np.array((0, 0, -.6)); return Vector((M @ np.r_[M[:3, :3] @ np.zeros(3) * 0 + e * HK, 1])[:3])
COFF = Vector((POV.x + .02, 2.30, 7.30)) - mideye('ceil') if 'ceil' in LP else Vector((0, 0, 0)); CLOOK = Vector((POV.x + .02, 2.24, 7.30)); print('ceiling face', CLOOK, 'bed face', mideye('bed') if 'bed' in LP else None, flush=True)
def s8(T, t, d):
    """it was above him all the time"""
    a = eio(seg(t, .10, 1.0)); night(.6, .5); door(166); knees(T); LEM.default_value = .22; thing('ceil', T, look=tuple(POV), off=tuple(COFF), open=1.45); spot('face', Vector((3.5, 2.2, 5.1)), tuple(CLOOK + Vector((0, .25, .35))), 105, 46, .30, (.70, .84, 1.0)); lgt('key', Vector((.2, -.8, 5.4)), tuple(CLOOK + Vector((0, 0, .4))), 14, .8, (.62, .78, 1.0)); lgt('rim', (-4.4, -3.6, 6.4), (1.7, 2.0, 8.4), 170, 1.2, (.42, .60, 1.0)); lgt('end', (7.0, -2.0, 9.6), (2.0, 2.0, 8.6), 130, 1.2, (.45, .62, 1.0)); lgt('low', CLOOK + Vector((-2.6, -.6, -2.2)), tuple(CLOOK), 14, .8, (1.0, .66, .42)); f0 = (BLOOK - POV).normalized(); f1 = (CLOOK - POV).normalized(); f = (f0 * (1 - a) + f1 * a).normalized() if a < 1 else f1; pov(POV, POV + f * 5, lerp(32, 28, a) + 8 * eio(seg(t, 1.0, d)), T, on=CLOOK, sh=.0024)
def s9(T, t, d):
    """one eye"""
    c = eio(seg(t, d - .14, d - .04)); fl_ = .16 * max(0, math.sin(T * 43)) * seg(t, .5, 1.4); boy(T, {**dict(gx=.0, gy=-.55, es=1.46, pu=.34, tr=.35, up=.30, lu=max(c, fl_)), **tk('07', T, .3, .6)}, yaw=.0, key=150); TRS.set(T, wet=1.0, R=(.02 + .5 * seg(t, .9, d), 1.2) if t > .8 else None); bpy.context.view_layer.update(); e = N.fc.eyes[1].e.matrix_world.translation; trk('eye', e); trk('eyeR', e + Vector((.30, 0, 0))); shoot(e + Vector((-.10, lerp(-2.1, -1.7, t / d), .50)), e + Vector((0, 0, .03)), 88, sh=.0016, T=T, ap=9, on=e + Vector((0, -.3, 0)))
def face(T, k=0.0, **kw): to = POV + Vector((.0, -2.05 + .22 * k, -.02)); off = to - mideye('bed'); LEM.default_value = .16; thing('bed', T, look=tuple(POV + Vector((0, -.05, 0))), off=tuple(off), **kw)
def facelight(k=1.0): spot('face', POV + Vector((2.2, .4, 1.5)), POV + Vector((0, -1.7, 0)), 34 * k, 46, .16, (.70, .84, 1.0)); lgt('rim', POV + Vector((-3.4, -4.2, 2.6)), POV + Vector((0, -1.8, 0)), 170 * k, 1.0, (.42, .60, 1.0)); lgt('end', POV + Vector((3.8, -4.0, 2.0)), POV + Vector((0, -1.8, 0)), 170 * k, 1.0, (.45, .62, 1.0)); lgt('low', POV + Vector((-1.8, .2, -1.6)), POV + Vector((0, -1.7, -.2)), 5 * k, .6, (1.0, .62, .36))
def s10(T, t, d):
    """face to face"""
    night(.4, .3); door(166); knees(T); a = say('08', T); face(T, t / d, smile=.45 + .1 * a, joker=.34 - .1 * a, open=.30 * a, part=.25 * a); facelight(); pov(POV, POV + Vector((.0, -3, -.05)), lerp(25, 27, t / d), T, on=POV + Vector((0, -2.0, 0)), sh=.0022)
def s11(T, t, d):
    """it closes his eyes for him"""
    night(.4, .3); door(166); knees(T); a = say('09', T); face(T, 1.0, smile=.55, joker=.42 - .1 * a, open=.22 * a, part=.2 * a); d_, z_, u = hpath(t); w = eio(seg(t, 1.42, 2.50)); hand(True, T, t); facelight(1 - .4 * w); spot('fing', POV + Vector((.95, .55, .55)), POV + Vector((0, -d_, z_ + .12)), lerp(9, 4.2, u), 60, .10, (.72, .84, 1.0), only=FC_); pov(POV, POV + Vector((.0, -3, -.05)), 27, T, on=POV + Vector((0, lerp(-1.6, -d_ - .05, eio(seg(t, .45, .95))), 0)), sh=.0022)
