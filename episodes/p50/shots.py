# THE MACHINE (p50, In this town). 41.7 s, 18 shots. It gives you what you will need tomorrow.   python3 shots.py stills [i,j] | render a b | list      env: PCT, SPP, FR=.15,.5,.85
import sys, time, os, json, math; sys.path[:0] = ['/home/claude/bl', '/home/claude/p29', '/home/claude/p50']
from family import *; import soundfile as sf, numpy as np
PI = math.pi; P = '/home/claude/p50'; MODE = sys.argv[1] if len(sys.argv) > 1 else 'stills'; TL = json.load(open(P + '/build/timeline.json')); LN, END = TL['lines'], TL['end']; W = lambda k, i=0: LN[k]['words'][i][1]
CUT = [0, W('a1', 5) - .06, LN['a2']['t'] - .02, LN['a3']['t'] - .04, LN['a4']['t'] - .05, LN['a5']['t'] - .06, LN['b1']['t'] - .06, LN['b2']['t'] - .04, LN['b3']['t'] - .06, LN['b4']['t'] - .12, LN['c1']['t'] - .14, LN['c2']['t'] - .04, LN['c3']['t'] - .08, LN['c4']['t'] - .06, LN['c5']['t'] - .10, LN['c6']['t'] - .06, LN['d1']['t'] - .14, LN['e1']['t'] - .12, END]; CUT = [round(c * 24) / 24 for c in CUT]
if MODE == 'list': [print(f's{i}', round(CUT[i], 2), round(CUT[i + 1] - CUT[i], 2)) for i in range(18)]; sys.exit()
_s = open('/home/claude/p29/shots.py').read(); W_, H_ = 720, 1280; t0 = time.time(); SC = reset_scene((W_, H_), int(os.environ.get('SPP', 4))); exec(_s[_s.index("SC.render.resolution_percentage"):_s.index("import bedroom; H = ")]); SC.cycles.max_bounces = 3
import bigtown as BT, machine as MC, moonhare as MH, townsfolk as TF, newkid as NK, face3d as F3
H = BT.build(cars=False); G = MH.Hare(); BS = MH.BellySky(); M = MC.Machine(); N = NK.make_kid(1, 'w'); MO = make_mom(); F3.upgrade(MO); DA = make_dad(); F3.upgrade(DA); FO = TF.people(); ALL = {'w': N, 'mom': MO, 'dad': DA, **FO}; TO = [MC.Torch(c, spot=i < 4) for i, c in enumerate(('#ffcf3a', '#e4572e', '#3aa59b', '#2e6fa7', '#d8447f', '#7b5ea7', '#f2a541', '#5fae4a', '#c92f27'))]; SG = MC.Shades(); UM = MC.Umbrella(); PLA = MC.Plaster()
exec(open(P + '/props.py').read()); RG = TN.Rig(); RG.only([q for ch in ALL.values() for q in ch.root.children_recursive]); cam = make_cam(); cam.data.clip_end = 1200; print('built', round(time.time() - t0, 1), 'objects', len(D.objects), flush=True)
for m_ in D.materials:
    try: m_.cycles.emission_sampling = 'NONE'
    except Exception: pass
FL = light('SUN', (0, 0, 60), 0, (1.0, .90, .66), 1, name='eye_sun'); FL.data.angle = .12
B0 = dict(TN.BODY0); B0.update(TN.Face.D0); yaw_to = lambda dx, dy: math.atan2(dx, -dy); bump = lambda t, d=.3: math.exp(-t / d) if t >= 0 else 0.0
def seg(t, a, b): return clamp((t - a) / max(1e-6, b - a))
def eio(u): u = clamp(u); return u * u * (3 - 2 * u)
def eout(u): u = clamp(u); return 1 - (1 - u) ** 3
def ein(u): u = clamp(u); return u ** 3
def back(u, s=1.8): u = clamp(u) - 1; return u * u * ((s + 1) * u + s) + 1
def shoot(p, look, lens, sh=0.0, roll=0.0, T=0.0): cam_set(cam, Vector(p), Vector(look), lens, roll=roll, shake=sh * .018, t=T, fstop=None, focus=None)
_v, _sr = sf.read(P + '/build/v_line.wav'); _e = np.array([np.sqrt((_v[max(0, int((n / 24 - .02) * _sr)):int((n / 24 + .04) * _sr) + 1] ** 2).mean() + 1e-12) for n in range(int(END * 24) + 2)]); _e = np.nan_to_num(_e); _e = _e / np.percentile(_e, 96)
def say(T, mx=.75): e = float(np.interp(T * 24, np.arange(len(_e)), _e)); return dict(o=mx * clamp(e * 1.15 - .10), mw=1.0 + .12 * math.sin(T * 13), mc=.35)
gz = lambda x, y: BT.ground(x, y) if abs(x) > 6 else .02
def put(ch, T, **v): q = {**B0, **v}; q['z'] = v.get('z', gz(q['x'], q['y'])); ch.T = T; ch.pose(q, T); ch.fc.draw(q, T); return q
def hand(ch, s='R'): bpy.context.view_layer.update(); return ch.body.matrix_world @ Vector(ch.wr[s][1])
def blink(T, k=0): return 1.0 if ((T * .37 + k * .29) % 1) < .035 else 0.0
MY = 30.0
def park():
    for ch in ALL.values(): ch.free(); ch.root.location = (0, -900, 0)
    for x in TO + [SG, UM, PLA, G, BS]: x.park()
    M.place((0, MY, 0)); M.set(1, 1, 0, 0, 0); RG.off(); FL.data.energy = 0; props_park(); BT.lamps(H, 1.0); BT.windows(H, .8); FLAGS(True); SUNP.hide_render = True; STARS.hide_render = False; UPL.data.energy = 0
_fl = [o_ for o_ in D.objects if 'flags' in o_.name]
def FLAGS(on): [setattr(o_, 'hide_render', not on) for o_ in _fl]
def night(k=1.0): BT.mood(H, 'night'); BT.lamps(H, k)
SCARED = dict(w=.8, es=1.10, pu=.72, by=.35, bt=-.35, mc=-.35); FLAT = dict(w=-.12, by=-.10, mc=0.0); WOW = dict(w=1.0, es=1.12, pu=.75, by=.55, o=.42, mc=.1)
QUEUE = [('mom', -.15, 24.6), ('dad', .25, 22.0), ('granny', -.25, 19.5), ('baker', .2, 17.0), ('pim', -.2, 14.6), ('guard', .2, 12.2), ('zig', -.25, 9.8), ('clerk', .2, 7.3), ('otto', -.15, 4.9)]
def queue(T, look=0.0, only=None, dy=0.0, face=0.0):
    for i, (n, x, y) in enumerate(QUEUE):
        if only and n not in only: continue
        s = math.sin(T * 1.1 + i * 1.7); put(ALL[n], T, x=x, y=y + dy, ry=PI + .06 * s - face, tilt=.03 * s, side=.02 * s, aL=.10, aR=.10, yaw=look, lt=.35 * blink(T, i))
# ---------------------------------------------------------------- the shots
def s0(T, u, dt):                                                                     # he tells us; the machine behind him, the whole town in line, two moons
    night(); M.place((-1.45, 29.6, 0), .06); ch_ = .9 * bump(T, .10) + .5 * max(0, math.sin((T - .55) * 9)) * (1 if .55 < T < 1.25 else 0); M.set(1.0 + .5 * bump(T, .12) + .06 * math.sin(T * 40), 1.5, ch_, 0, .8 * ch_); G.moons((-2, 95, 57), 4.4, gap=14.5, op=.17)
    k = eout(seg(T, 0, 1.4)); pt = eio(seg(T, .10, .46)); put(N, T, x=1.25, y=22.2, ry=-.12, yaw=.0, tilt=.05 * math.sin(T * 3), w=.35, es=1.08, by=.25, aL=.15, aR=.35, eR=.7, sR=.1, **say(T, .7)); v = N.v; N.reach('L', (lerp(.35, -.35, pt), lerp(22.0, 22.5, pt), lerp(1.9, 3.35, pt)), v)
    for i, (n, x, y) in enumerate((('mom', -3.8, 26.4), ('dad', -4.7, 24.6), ('granny', -5.4, 22.8), ('zig', -6.1, 21.1))): put(ALL[n], T, x=x, y=y, ry=yaw_to(2.0, 6), yaw=yaw_to(.4 - x, 12 - y) * .5 - .15, **FLAT, lt=.3 * blink(T, i))
    p = Vector((lerp(.70, .05, k), lerp(15.0, 16.1, k), lerp(1.5, 1.9, k))); shoot(p, (lerp(.30, -.05, k), 28, lerp(5.9, 5.7, k)), 25, .25, 0, T); RG.set((1.25, 22.2, 3.4), p, key=150, rim=170, fill=22, side=-1)
def s1(T, u, dt):                                                                     # the mouth opens, a box comes out, up to the sign
    BX.scale = (1, 1, 1); night(); op = eout(seg(T, CUT[1] + .02, CUT[1] + .22)); tm = W('a1', 10); up = eio(seg(T, tm - .30, tm + .12)); M.set(1 + .9 * bump(T - tm, .25), 1 + bump(T - tm, .3), op, 0, 1.6 * op); q = back(seg(T, CUT[1] + .14, CUT[1] + .50)); BX.location = (0, lerp(MY - .4, MY - 2.15, q), 1.02 + .10 * math.sin(q * PI)); BX.rotation_euler = (0, 0, .25 * (1 - q) + .06 * math.sin(T * 9)); G.moons((0, 95, 52), 4.1, gap=13.5, op=.17)
    p = Vector((lerp(1.5, .5, up), lerp(MY - 6.0, MY - 9.4, up), lerp(1.35, 2.3, up))); shoot(p, (0, MY - 1.2, lerp(1.9, 6.7, up)), lerp(29, 33, up), .25, -.05 * (1 - up), T)
def s2(T, u, dt):                                                                     # Monday: the umbrella
    BT.mood(H, 'day'); STARS.hide_render = True; BT.lamps(H, 0); ta = W('a2', 3) - .06; tr = W('a2', 6) + .02; op = back(seg(T, ta, ta + .16), 2.6); x, y = -3.2, 12.0; b = bump(T - ta, .12); hit = sum(bump(T - tr - .13 * i, .09) for i in range(8)) * .5; put(N, T, x=x, y=y, ry=.12, yaw=.10, w=.2 + .4 * bump(T - tr, .3), mc=.75, by=.2 + .2 * b, lu=.25 * seg(T, tr + .3, tr + .5), sq=.10 * b, aL=.15, aR=1.0, eR=.8, gx=.3, z=.02); v = N.v; hp = Vector((x + .95, y - 1.0, 3.05 - .10 * hit)); N.reach('R', hp, v); UM.at(hp + Vector((0, 0, 2.55)), (.06, -.10 + .02 * math.sin(T * 30) * hit, T * .4), max(.05, op)); UM.r.location = UM.r.location if T >= ta - .02 else (0, -900, 0); bq = 1 + .10 * math.sin(T * 34) * seg(T, ta - .45, ta); BX.location = hp + Vector((0, -.05, .42)) if T < ta else (0, -900, 0); BX.scale = (.78 * bq, .78 * bq, .78 / bq); BX.rotation_euler = (0, 0, .35 + .1 * math.sin(T * 5)); rain(T, tr, (x + .9, y - 1.0), 5.4)
    put(FO['pim'], T, x=x + 3.9, y=y + 1.9, ry=-.25, yaw=-.35, **(dict(w=.1, by=.0, mc=.2) if T < tr + .05 else dict(w=.9, es=1.1, by=.5, o=.55, pu=.7)), up=.0, aL=.2 + 1.2 * seg(T, tr, tr + .2), aR=.2 + 1.2 * seg(T, tr, tr + .2), eL=1.2, eR=1.2, sL=.5, sR=.5)
    k = eio(u); p = Vector((lerp(-1.6, -2.3, k), lerp(2.6, 4.3, k), lerp(2.0, 2.4, k))); shoot(p, (lerp(-2.4, -2.5, k), 12, lerp(3.7, 4.0, k)), 27, .3, .02, T); RG.set((x, y, 3.2), p, key=60, rim=60, fill=20, side=1)
def s3(T, u, dt):                                                                     # Tuesday: the band-aid
    BT.mood(H, 'day'); STARS.hide_render = True; BT.lamps(H, 0); tb = W('a3', 3) + .03; LY = 24.3; x = -7.9; y1 = LY + 1.02; sp = 3.6; y = y1 + max(0, tb - T) * sp; ph = (tb - T) * 9.5; aft = T - tb; b = bump(aft, .16); st = seg(aft, .20, .36)
    walk = dict(lL=.55 * math.sin(ph), lR=-.55 * math.sin(ph), kL=.5 * max(0, math.cos(ph)), kR=.5 * max(0, -math.cos(ph)), bob=.05 * abs(math.cos(ph)), aL=-.4 * math.sin(ph)) if aft < 0 else {}
    f = dict(up=-.28, gy=-.5, w=.1, mc=.3, by=.1) if aft < 0 else dict(w=.9 - 1.2 * st, es=1.1, by=.5 - .5 * st, mc=-.6 * (1 - st), o=.5 * b, up=.25 * b, lean=-.22 * b, sq=.10 * b, pu=.6 + .4 * st, lt=.5 * st)
    q = put(N, T, x=x + .02 + .75 * eio(st), y=y + .30 * (1 - b) * seg(aft, 0, .2) + .25 * eio(st), z=gz(-8, 24), ry=lerp(0, .95, eio(st)), yaw=lerp(0, .25, eio(st)), aR=.95 if aft < 0 else .15 + 1.0 * (1 - st), eR=.95 if aft < 0 else .5, **{k_: v_ for k_, v_ in {**walk, **f}.items()})
    if st < .5: PLA.at(Matrix.Translation(hand(N, 'R') + Vector((0, -.10, .24))) @ Euler((.2, 0, .3)).to_matrix().to_4x4() @ Matrix.Scale(1.25, 4))
    else: bpy.context.view_layer.update(); PLA.at(N.neck.matrix_world @ Matrix.Translation((.12, -.69, 1.02)) @ Euler((0, .5, 0)).to_matrix().to_4x4() @ Matrix.Scale(1.2, 4))
    stars(T, aft, N, 5); k = eio(u); p = Vector((-1.7, lerp(20.6, 22.0, k), 3.3)); shoot(p + Vector((.05, 0, .06)) * b, (-7.6, lerp(26.4, 24.6, k), 3.3 + .1 * b), 30, .25, .03 * b, T); RG.set((x, y, 3.4), p, key=170, rim=60, fill=60, side=-1)
def s4(T, u, dt):                                                                     # it is never wrong: its face
    night(.4); r = eio(seg(T, W('a4', 2) - .1, W('a4', 3) + .1)); fl = .55 + .45 * math.sin(T * 50) * (1 if .2 < u < .42 else 0); M.set(max(.25, fl) if .2 < u < .42 else 1, 1.2 - .3 * r, .12 * math.sin(T * 5) ** 2, r, .5 * r); G.moons((0, 95, 57), 4.4, gap=14.5, op=.17 - .10 * r); k = eio(u); shoot((lerp(-1.6, -.5, k), lerp(MY - 11.0, MY - 8.4, k), 2.6), (0, MY, lerp(5.9, 6.6, k)), 25, .35, lerp(.10, -.03, k), T)
def s5(T, u, dt):                                                                     # the whole town stands in line; one of the moons blinks
    night(); M.set(1, 1, 0, 0, .4); queue(T); put(N, T, x=.15, y=2.4, ry=PI + .2, yaw=-.4 * eio(seg(T, W('a5', 5), W('a5', 7))), aL=.1, aR=.1); bl = bump(abs(T - (W('a5', 6) + .02)) * 1.0, .10); G.moons((0, 112, 45), 4.6, gap=15.5, op=.17)
    if abs(T - (W('a5', 6) + .06)) < .13: G.eyes(.17, R=4.6 / (15.5 / 3.24), k=2.4, op2=.035)
    k = eio(u); p = Vector((lerp(3.0, 1.3, k), lerp(-3.4, -6.0, k), lerp(3.0, 10.5, k))); shoot(p, (lerp(.6, 0, k), lerp(14, 20, k), lerp(4.6, 5.6, k)), 25, .25, .03 * (1 - k), T); RG.set((.1, 6, 3), p, key=90, rim=120, fill=16, side=-1)
def at_machine(T, ch, t_on, i, face, side=1, x=0.0, y=26.0, extra=None):
    """somebody stands in front of the machine and gets a flashlight"""
    night(.8); M.set(1, 1, 0, 0, .3); on = 1.0 if T >= t_on else 0.0; up = eout(seg(T, CUT_I - .1, CUT_I + .35)); v = dict(x=x, y=y, ry=PI - .10 * side, aR=.95 * up + .1, eR=1.25 * up + .2, aL=.12, yaw=.05, **face); v.update(extra or {}); put(ch, T, **v); q = ch.v; tp = Vector((x + .42 * side * -1, y + 1.35, lerp(2.0, 2.95, up) * ch.s / .95)); ch.reach('R', tp, q); TO[i].aim(tp + Vector((0, .10, .22)), tp + Vector((-.9 * side, .6, 10)), on * .55, e=2600, scale=1.15); return on
def s6(T, u, dt):                                                                     # Mom got a flashlight
    global CUT_I; CUT_I = CUT[6] + .5; tn = W('b1', 6) + .02; on = at_machine(T, MO, tn, 0, dict(w=.15 + .5 * bump(T - tn, .4), by=.35, bt=-.1, mc=-.1, gy=-.3 if T < tn + .3 else .1, up=-.10, tilt=.10 * eio(seg(T, tn + .15, tn + .4)))); queue(T, only=('granny', 'baker'), dy=2.4)
    k = eio(u); p = Vector((lerp(2.3, 1.1, k), lerp(30.6, 30.0, k), lerp(3.0, 3.5, k))); M.place((-6.5, MY + 3, 0), -.5); shoot(p, (-.38, 25.6, lerp(3.35, 3.75, k)), 30, .25, 0, T); RG.set((0, 26, 3.6), p, key=150, rim=150, fill=26, side=-1)
def s7(T, u, dt):                                                                     # Dad looks right into his
    global CUT_I; CUT_I = CUT[7] - .1; tn = W('b2', 3) + .05; bl = seg(T, tn, tn + .06); at_machine(T, DA, 99, 1, dict(w=.3 - 1.1 * bl, by=.2 - .4 * bl, mc=.1 - .5 * bl, o=.25 * bl, gy=-.5 * (1 - bl), up=-.18 + .30 * eout(bl), lean=-.10 * bl, tilt=.10 * bl)); tp = hand(DA, 'R'); hd = DA.neck.matrix_world @ Vector((0, -.6, .7)); TO[1].aim(tp + Vector((0, 0, .25)), hd, .22 if T >= tn else 0, e=16000, scale=1.15); queue(T, only=('granny', 'baker'), dy=2.4)
    k = eio(u); p = Vector((lerp(-1.9, -1.2, k), 30.2, 3.6)); M.place((6.5, MY + 3, 0), .5); shoot(p, (.05, 25.6, 3.95), 31, .25, 0, T); RG.set((0, 26, 3.8), p, key=150, rim=150, fill=26, side=1)
def s8(T, u, dt):                                                                     # everybody: click, click, click
    night(.7); G.moons((0, 120, 60), 4.6, gap=15.5, op=.17); row = ('granny', 'zig', 'baker', 'pim', 'guard', 'otto', 'clerk'); ts = W('b3', 0) + .10
    for i, n in enumerate(row):
        ch = ALL[n]; x = -5.1 + 1.72 * i; y = 14 + .5 * (i % 2); tn = ts + .13 * i; on = 1.0 if T >= tn else 0; put(ch, T, x=x, y=y, ry=yaw_to(.5 - x, -9) * .7, w=.1 + .6 * on, by=.1 + .3 * on, mc=.1, o=.25 * bump(T - tn, .3), gy=-.4 * (1 - on), aR=.9, eR=1.2, aL=.12, sq=.06 * bump(T - tn, .1)); tp = Vector((x - .62, y - 1.05, 2.35 * ch.s / .85)); ch.reach('R', tp, ch.v); TO[i].aim(tp + Vector((0, -.12, .2)), tp + Vector((.35 * (i - 3), .8, 9)), on * .5, e=1800, scale=1.0)
    k = eio(u); p = Vector((lerp(-2.4, 1.6, k), lerp(3.6, 2.2, k), lerp(2.2, 2.7, k))); shoot(p, (lerp(-1.4, .4, k), 14, lerp(4.2, 5.2, k)), 24, .3, lerp(-.03, .03, k), T); RG.set((lerp(-2, 1.5, k), 14, 3.2), p, key=130, rim=140, fill=30, side=-1); M.place((0, MY + 6, 0))
def s9(T, u, dt):                                                                     # and me? sunglasses
    night(.8); t1 = W('b4', 1); t2 = W('b5', 1); t3 = W('b5', 2); hold_ = eout(seg(T, t2 - .10, t3)); lk = eio(seg(T, t3 + .42, t3 + .66)); M.place((-7.0, MY + 3.4, 0), -.5); M.set(1, 1, 0, 0, .3)
    f = dict(w=.35, by=.35, mc=.35, o=.12) if T < t2 - .1 else dict(w=.55 * (1 - lk) - .05 * lk, by=.4 - .35 * lk, bt=-.25 * lk, mc=-.1 - .25 * lk, gy=-.35 * (1 - lk), gx=-.15 * (1 - lk)); ta_ = say(T, .55) if T < t3 + .5 else {}
    put(N, T, x=0, y=26, ry=PI - .1, yaw=.12 * (1 - lk), up=-.12 * hold_ * (1 - lk), tilt=.12 * lk, aL=1.2 - .6 * hold_, eL=.6, aR=1.2 - .3 * hold_, eR=.7, **{**f, **{k_: v_ for k_, v_ in ta_.items() if k_ != 'mc'}}); c = Vector((0, 27.35, lerp(1.7, 2.92, hold_))); q = N.v; N.reach('L', c + Vector((.62, -.05, 0)), q); N.reach('R', c + Vector((-.62, -.05, 0)), q)
    if hold_ > .02: SG.at(Matrix.Translation(c + Vector((0, .10, .10))) @ Euler((.25, 0, PI)).to_matrix().to_4x4() @ Matrix.Scale(1.12, 4))
    k = eio(u); p = Vector((lerp(1.6, .35, k), lerp(32.4, 31.0, k), lerp(3.0, 3.5, k))); shoot(p, (0, 26, lerp(3.2, 3.15, k)), lerp(30, 34, k), .2, 0, T); RG.set((0, 26, 3.4), p, key=150, rim=160, fill=26, side=-1); queue(T, only=('mom', 'dad'), dy=-1.5)
def dark(k=.35): BT.mood(H, 'night'); BT.lamps(H, k); BT.windows(H, .15)
def s10(T, u, dt):                                                                    # eight o'clock
    dark(.8); t8 = W('c1', 4); CK.location = (-2.55, 13.5, .02); CKL.data.energy = 90 * (1 + 2 * bump(T - t8, .2)); G.moons((8, 112, 66), 4.6, gap=15.5, op=.17); yw = eio(seg(T, CUT[10], CUT[10] + .5)); lk = eio(seg(T, t8 + .05, t8 + .30)); put(N, T, x=.35, y=12.4, ry=-.30 - .25 * lk, yaw=-.30 - .40 * lk, up=.10 + .22 * lk, w=-.4 + 1.2 * lk, by=.1 + .4 * lk, o=.55 * (1 - lk) * yw + .22 * lk, mc=.0, aR=1.9 * (1 - lk) + .15, eR=1.6 * (1 - lk) + .2, sR=.3, aL=.12)
    k = eio(u); p = Vector((lerp(.6, .2, k), lerp(5.4, 4.6, k), lerp(4.6, 2.3, k))); shoot(p, (lerp(-1.05, -.45, k), 13, lerp(7.2, 5.05, k)), 26, .2, 0, T); RG.set((.75, 12.4, 3.3), p, key=130, rim=150, fill=24, side=-1)
def s11(T, u, dt):                                                                    # still dark: everybody in the street
    dark(.55); G.moons((0, 112, 52), 4.8, gap=15.8, op=.17)
    for i, (n, x, y) in enumerate((('w', .5, 14.0), ('mom', -2.0, 16.2), ('dad', 3.0, 16.8), ('granny', -4.4, 19.0), ('baker', 5.2, 20.0), ('zig', -.4, 20.5), ('guard', -3.0, 23.5), ('pim', 2.2, 23.0), ('clerk', 4.6, 25.5), ('otto', -5.2, 26))): put(ALL[n], T, x=x, y=y, ry=PI + .25 * math.sin(i * 2.2), yaw=.3 * math.sin(T * 1.7 + i * 2), up=.35 + .06 * math.sin(T * 1.3 + i), aL=.12, aR=.12)
    k = eio(u); p = Vector((lerp(.6, -.3, k), lerp(8.2, 4.6, k), lerp(3.6, 1.5, k))); shoot(p, (0, 30, lerp(6.0, 11.5, k)), 23, .25, 0, T); RG.set((.5, 15, 3.3), p, key=60, rim=190, fill=10, side=1); M.place((0, 60, 0)); M.set(.0, .0)
RING = [('w', 0, 13.2), ('mom', -2.7, 14.4), ('dad', 2.8, 14.2), ('granny', -4.2, 17.0), ('baker', 4.3, 17.2), ('zig', -2.2, 19.4), ('guard', 1.6, 20.0), ('pim', -.2, 16.6), ('clerk', 4.4, 20.4), ('otto', -4.6, 20.8)]
def s12(T, u, dt):                                                                    # from high above: the lights come on, straight at us
    dark(.6); FLAGS(False); t1 = W('c3', 4) - .10; j = 0; k = eio(u); p = Vector((lerp(3.0, -1.5, k), lerp(6.5, 9.5, k), lerp(16.0, 25.0, k)))
    for i, (n, x, y) in enumerate(RING):
        ch = ALL[n]; tn = t1 + .16 * i * .72; up = eout(seg(T, tn - .22, tn)); on = 1.0 if T >= tn else 0; d = Vector((x, y, 0)); put(ch, T, x=x, y=y, ry=yaw_to(p.x - x, p.y - y - 6) if n != 'w' else 0, up=.45 + .30 * up, w=.5, by=.4, o=.18, aR=.3, eR=.3)
        if n == 'w': continue
        tp = Vector((x + .3, y - .75, lerp(2.6, 5.3, up) * ch.s / .92)); ch.reach('R', tp, ch.v); TO[j].aim(tp + Vector((0, 0, .15)), Vector((p.x + (x - p.x) * .55, p.y + (y - p.y) * .55, p.z + 4)), on * .28, e=0, scale=1.1); j += 1
    shoot(p, (lerp(.6, -.2, k), lerp(15.5, 16.8, k), 2), lerp(24, 26, k), .3, lerp(-.12, .16, k), T); RG.set((0, 15.5, 3.3), p, key=300, rim=130, fill=60, side=1); M.place((0, 60, 0)); M.set(0, 0)
def s13(T, u, dt):                                                                    # the sky was breathing
    dark(.5); tb = W('c4', 4); br = -.35 * math.cos((T - CUT[13]) * 1.6) * .5 + 1.0 * eio(seg(T, tb - .10, tb + .75)); BS.set(T, br, (0, 42, 47)); G.park(); STARS.hide_render = True; UPL.location = (0, 36, 27); UPL.data.energy = 26000; k = eio(u)
    for i, (n, x, y) in enumerate((('w', .35, 10.6), ('mom', -2.6, 12.0), ('dad', 3.0, 12.4), ('zig', -4.6, 15.0), ('baker', 1.6, 16.0))): put(ALL[n], T, x=x, y=y, ry=PI + .15 * math.sin(i * 2), up=.55, yaw=.1 * math.sin(T + i), aL=.12, aR=.12)
    for i, (x, y, r, w, f) in enumerate(((-3.2, 11.4, 13, .9, 0), (3.4, 12.0, 12, 1.1, 2.1), (-1.0, 16, 15, .7, 4.0), (2.4, 17, 10, 1.3, 5.2))):
        tp = Vector((x, y, 4.9)); tg = Vector((r * math.sin(T * w + f), 38 + 13 * math.cos(T * w * .8 + f * 1.7), 47)); TO[i].aim(tp, tg, .26, e=1500000, scale=1.1); TO[i].sp.data.spot_size = .24; TO[i].sp.data.spot_blend = .22
    p = Vector((lerp(-.8, .3, k), lerp(4.0, 5.4, k), 1.9)); shoot(p, (0, 26, lerp(23.0, 26.5, k)), 21, .3 + .8 * seg(T, tb, tb + .3), lerp(.05, -.03, k), T); RG.set((0, 11.5, 3.6), p, key=30, rim=170, fill=8, side=1); M.place((0, 60, 0)); M.set(0, 0)
def giant(T, br=0.0, op=.17, k=3.0, pupil=0.0, y=150, z=-2, sc=10.0, gx=0, gzz=0, rx=0.0): G.body(True); G.place((0, y, z), sc * (1 + .012 * br), 0, rx); G.fur.comb(round(T * 8) / 8, (0, 0, .15), sway=.12); G.eyes(op, R=1.05, k=k, pupil=pupil, gx=gx, gz=gzz)
def dawn(k=1.0):
    BT.mood(H, 'sunset', 'night', .30); BT.lamps(H, .5); BT.windows(H, .2); STARS.hide_render = True; SUNP.hide_render = False; SUNP.location = (0, 330, 200); SUNP.scale = (420, 1, 380); SUNP['k'] = 5.0 * k; SUNP.update_tag()
def crowd_up(T, n0=0):
    for i, (n, x, y) in enumerate((('w', .4, 9.6), ('mom', -2.4, 11.2), ('dad', 2.9, 11.6), ('granny', -4.6, 13.5), ('zig', 4.8, 14.0), ('baker', .9, 14.8), ('guard', -1.8, 16.4), ('pim', 3.2, 17.4))): put(ALL[n], T, x=x, y=y, ry=PI + .15 * math.sin(i * 2.4), up=.42, yaw=.08 * math.sin(T + i), aL=.12, aR=.12)
def s14(T, u, dt):                                                                    # the sun did come up
    t3 = W('c5', 3); k = eio(u); dawn(lerp(.55, 1.0, eio(seg(T, CUT[14], t3 + .3)))); giant(T, math.sin(T * 1.5)); crowd_up(T); p = Vector((lerp(2.2, .8, k), lerp(-2.5, -1.2, k), lerp(1.5, 1.8, k))); shoot(p, (lerp(1.2, .2, k), 60, lerp(10.0, 31.0, k)), lerp(22, 20, k), .25, .0, T); RG.set((.3, 11, 3.4), p, key=14, rim=200, fill=8, side=1); M.place((0, 60, 0)); M.set(0, 0)
def s15(T, u, dt):                                                                    # something is standing in front of it. Then it opens its eyes
    te = LN['c6']['t'] + LN['c6']['len'] + .12; o = eio(seg(T, te, te + .55)); fl = ein(seg(T, te + .25, CUT[16])); dawn(1.0); giant(T, math.sin(T * 1.5), lerp(.17, 1.0, o), lerp(3, 16, o), o, gzz=-.35, rx=lerp(0, .06, eio(seg(T, W('c6', 3), te + .4)))); crowd_up(T); FL.data.energy = 9 * fl; FL.rotation_euler = (Vector((0, 10, 3)) - Vector((0, 150, 100))).to_track_quat('-Z', 'Y').to_euler()
    k = eio(seg(T, CUT[15], te)); z_ = ein(seg(T, te, CUT[16])); p = Vector((lerp(.8, .1, k), lerp(-1.2, 1.5, k), 1.8)); shoot(p, (0, 60, lerp(31.0, 36.5, k)), lerp(20, 23, k) + 13 * z_, .25 + 1.2 * o, .0, T); RG.set((.3, 11, 3.4), p, key=14, rim=200, fill=8, side=1); M.place((0, 60, 0)); M.set(0, 0)
def s16(T, u, dt):                                                                    # oh, that's why
    BT.mood(H, 'gold'); STARS.hide_render = True; BT.lamps(H, 0); FL.data.energy = 11; FL.rotation_euler = (Vector((0, 12, 3)) - Vector((0, -120, 90))).to_track_quat('-Z', 'Y').to_euler(); td = W('d1', 0); on = eio(seg(T, CUT[16] + .02, CUT[16] + .26)); sm = eio(seg(T, td + .1, td + .5))
    put(N, T, x=0, y=12, ry=0, up=.10, w=.3, by=.2 + .35 * sm, mc=.1 + .6 * sm, tilt=.06 * sm, aR=.2, eR=.3, aL=.12, **{k_: v_ for k_, v_ in say(T, .8).items() if k_ != 'mc'}); SG.on(N, lift=lerp(.95, 0, on)); q = N.v
    if on < 1 or T < CUT[16] + .5: dn = eio(seg(T, CUT[16] + .3, CUT[16] + .5)); bpy.context.view_layer.update(); h_ = N.neck.matrix_world @ Vector((.62, -.62, .70)); N.reach('R', h_.lerp(Vector((1.15, 11.6, 1.6)), dn) + Vector((0, 0, lerp(.95, 0, on))), q)
    for i, (n, x, y) in enumerate((('mom', -2.3, 14.0), ('dad', 2.5, 14.2), ('granny', -4.3, 16.0), ('baker', 4.6, 16.4), ('zig', .9, 16.8), ('guard', -1.6, 18))):
        ch = ALL[n]; put(ch, T, x=x, y=y, ry=.1 * math.sin(i * 3), up=-.10, w=-1.0, by=-.4, mc=-.5, lt=.8, tilt=.12 * math.sin(i * 2 + T * 3), lean=.08); hd = ch.neck.matrix_world; bpy.context.view_layer.update(); [ch.reach(s_, ch.neck.matrix_world @ Vector((.30 * q_, -.98, .82)), ch.v, pole=(q_ * .8, .2, -.6)) for s_, q_ in (('L', -1), ('R', 1))]
    GLR(T, on); k = eio(u); p = Vector((lerp(.5, .15, k), lerp(5.6, 7.3, k), lerp(3.1, 3.4, k))); shoot(p, (0, 12, lerp(3.45, 3.62, k)), lerp(30, 33, k), .25, 0, T); RG.set((0, 12, 3.4), p, key=60, rim=60, fill=30, side=1); M.place((0, 60, 0)); M.set(0, 0)
def s17(T, u, dt):                                                                    # tonight: running shoes. And the moons are awake
    night(.9); t2 = W('e2', 2); t3 = W('e2', 3); op = eio(seg(T, t2 + .02, t2 + .42)); lk = eio(seg(T, t3 + .12, t3 + .50)); M.place((0, MY - 1, 0)); M.set(1, 1, 0, 0, .3); G.moons((0, 105, 60), 4.9, gap=15.6, op=lerp(.17, 1.0, op), k=lerp(2.4, 4.0, op)); [setattr(p_, 'hide_render', op < .3) for _, p_, _ in G.eye]
    for o_, p_, q_ in G.eye: r_ = 4.9 / (15.6 / 3.24); p_.scale = (r_ * .20 * op, 1, r_ * .20 * op); p_.location = (0, -.05, -r_ * .34)
    for i, (n, x, y) in enumerate((('w', 0, 12.0), ('mom', -2.35, 13.0), ('dad', 2.45, 13.2), ('granny', -4.5, 14.6), ('zig', 4.55, 14.8), ('baker', -1.25, 16.2), ('pim', 1.25, 15.6))):
        ch = ALL[n]; f = dict(w=.1, by=.15, mc=-.1, gy=-.45, up=-.12) if T < t3 + .1 else dict(w=.9 * lk, es=1.08, by=.2 + .3 * lk, bt=-.2, mc=-.35, gy=.6 * lk, up=lerp(-.12, .12, lk), pu=.75, o=.16 * lk); put(ch, T, x=x, y=y, ry=.05 * math.sin(i * 2), aL=1.0, aR=1.0, eL=.7, eR=.7, tilt=.05 * math.sin(i * 3 + T), **f); c = Vector((x, y - 1.35 * ch.s / .85, 2.50 * ch.s / .85)); [ch.reach(s_, c + Vector((.40 * q_, .10, -.04)), ch.v) for s_, q_ in (('L', -1), ('R', 1))]; shoes(i, c, .9 if n in ('w', 'zig', 'pim', 'granny') else 1.1, 0)
    k = eio(u); p = Vector((lerp(-.7, 0, k), lerp(5.2, 3.2, k), lerp(2.0, 2.3, k))); shoot(p, (0, 14, lerp(3.4, 6.3, k)), lerp(27, 23, k), .25, 0, T); RG.set((0, 12.5, 3.2), p, key=150, rim=160, fill=30, side=-1)
SH = [s0, s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11, s12, s13, s14, s15, s16, s17]
def pic(n):
    T = n / 24.0; i = max(j for j in range(18) if CUT[j] <= T + 1e-6); park(); d = CUT[i + 1] - CUT[i]; SH[i](T, clamp((T - CUT[i]) / d), T - CUT[i]); return i
if __name__ == '__main__':
    if MODE == 'stills':
        sel = [int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else range(18)
        for i in sel:
            for f in [float(x) for x in os.environ.get('FR', '.5').split(',')]:
                n = int((CUT[i] + f * (CUT[i + 1] - CUT[i] - .05)) * 24); t1 = time.time(); pic(n); SC.render.filepath = f'{P}/out/st/s{i:02d}_{int(f * 100):02d}.jpg'; bpy.ops.render.render(write_still=True); print(i, f, n, round(time.time() - t1, 1), flush=True)
    else:
        a, b = int(sys.argv[2]), int(sys.argv[3]); os.makedirs(P + '/out/fr', exist_ok=True)
        for n in range(a, min(b, int(round(END * 24)))):
            f = f'{P}/out/fr/g_{n:04d}.jpg'
            if os.path.exists(f) and os.path.getsize(f) > 5000: continue
            t1 = time.time(); pic(n); SC.render.filepath = f; bpy.ops.render.render(write_still=True); print(n, round(time.time() - t1, 1), flush=True)
