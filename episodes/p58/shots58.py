# ---- the shots
PAN = {}; PN = [None]; SP_ = {}; A3 = lambda *q: np.array(q, float)
def spot(n, p, to, e, ang=30, size=.2, col=(1, 1, 1)):
    if n not in SP_: q = light('SPOT', (0, -900, 0), 0, (1, 1, 1), size, name='sp_' + n); q.visible_camera = False; q.data.spot_blend = .8; SP_[n] = q; PARK.append(lambda q=q: setattr(q.data, 'energy', 0))
    q = SP_[n]; lamp_to(q, p, to, e * 10); q.data.spot_size = math.radians(ang); q.data.shadow_soft_size = size; q.data.color = col
def view(p, to, lens, T, sh=.0016, ap=2, on=None, roll=0.0): br = Vector((.02 * math.sin(T * 1.9), 0, .03 * math.sin(T * 2.3))); shoot(Vector(p) + br, to, lens, sh=sh, roll=roll + .004 * math.sin(T * 1.1), T=T, ap=ap, on=on)
def fwd(k): return Vector((math.sin(YAW[k]), -math.cos(YAW[k]), 0))
def side(k): return Vector((math.cos(YAW[k]), math.sin(YAW[k]), 0))
def front(k, d, dx=0.0, dz=0.0): return seat(k) + fwd(k) * d + side(k) * dx + Vector((0, 0, dz))
def night0(): mood(0.0, lamp=0, moon=0, fill=0, glow=0)
def lit(k, e=1.0, rim=1.0, fl=1.0, low=-3.2, d=3.4, bg=1.0):
    """one of them alone: torch from below in front, moon from behind"""
    night0(); dark(0, .5 * rim, .4 * fl, bg); s_ = seat(k); lgt('u_key', s_ + fwd(k) * d + side(k) * .7 + Vector((0, 0, low)), s_ + Vector((0, 0, -.1)), 120 * e, .9, (1.0, .82, .56)); spot('rim', s_ - fwd(k) * 4.2 + side(k) * (-5.0 if s_.x < UO.x + 2 else 5.0) + Vector((0, 0, 2.6)), s_ + Vector((0, 0, .3)), 75 * rim, 50, .5, (.45, .66, 1.0))
def story(T, e=1.0, fl=1.0, bg=1.0, fk=1.0):
    """the teller with the torch below its chin"""
    night0(); dark(.15, 1.0, .45 * fl, .62 * bg); p = seat('tell') + Vector(TORP); spot('tor', p + Vector((-.85, -.95, -.35)), seat('tell') + Vector((0, -.9, -1.0)), 74 * e * fk, 84, .22, (1.0, .84, .60)); spot('rim', seat('tell') + Vector((-5.5, 3.4, 2.6)), seat('tell') + Vector((0, 0, .5)), 75, 50, .5, (.45, .66, 1.0)); trk('tor', p + Vector((-.12, .30, .78))); trk('torR', p + Vector((.28, .30, .78)))
MP = Vector((0, -1.55, -1.72))                                                                # where the small face is, from the head
def s0(T, t, d):
    a = say('01', T); g = eio(seg(t, .06, .50)); k = eio(t / d); story(T); tell(T, gape=g, say_=a, lids=1 - eio(seg(t, .46, .66)), nod=lerp(-.02, .07, g), feel=(.62 * math.sin(T * 2.3), .28 * math.sin(T * 1.7 + 1)), look=U_(.3, -9, 4.0)); p = V3(U_(.55, -6.6, 4.7), U_(.28, -2.9, 4.3), k); view(p, V3(seat('tell') + Vector((0, -1, -1.15)), seat('tell') + MP + Vector((0, 0, .25)), k), 40, T, ap=4, on=seat('tell') + MP)
def group(T, look=None, scare=0.0, say_=0.0, gape=1.0, who=('many', 'lid', 'skull', 'flesh', 'tall'), nodup=0.0):
    tell(T, gape=gape, say_=say_, nod=.04 - .35 * nodup, look=look)
    lk = look if look is not None else tuple(seat('tell') + MP); who = [w for w in who if w in CASTL]
    if 'many' in who: many(T, target=lk, nod=-.45 * nodup, scare=scare)
    if 'lid' in who: lid(T, look=lk, nod=.05 - .45 * nodup, open=.9 * scare)
    if 'skull' in who: skull(T, eL=lk, eR=lk, nod=-.45 * nodup, jaw=4 + 18 * scare)
    if 'flesh' in who: flesh(T, look=lk, nod=.05 - .45 * nodup, open=.8 * scare)
    if 'tall' in who: tall(T, loc=seat('tall') + Vector((0, 0, -2.6)))
def tall(T, loc=None, yaw=PI, up=0.0, mo=0.0, **kw):
    if 'tall' not in CASTL: return
    l = seat('tall') if loc is None else loc; SHW['tall'].hide_render = False; SHW['tall'].location = (l.x, l.y, 0); SHW['tall'].rotation_euler = (0, 0, yaw); b = dict(TM.B0, x=l.x, y=l.y, z=l.z - 10.35 + up, ry=yaw, hs=1.08, jaw=6, lid=.12, eye=1.15); b.update(kw); TM.pose(b, T); TM.show(('head', 'jaw', 'eyeball', 'eyelid', 'neck', 'head_tl', 'head_tr', 'head_hole', 'head_ridge')); mouth(mo); bpy.context.view_layer.update()
def s1(T, t, d): a = say('01', T); up = eio(seg(t, .15, .80)); night0(); dark(.1, 1.2, 1.6, 1.0); lgt('u_key', U_(.2, -2.6, .8), U_(0, 3, 5.2), 330, 1.3); lk = tuple(V3(seat('tell') + MP, U_(0, 2.4, 8.6), up)); group(T, look=lk, say_=a, nodup=up, who=('many', 'lid', 'skull', 'flesh')); snore(T, 1.0); k = eio(seg(t, .35, d)); view(V3(U_(.3, -11.6, 4.3), U_(.2, -10.2, 3.5), k), V3(U_(0, 3, 4.4), U_(0, 2.4, 6.3), k), 27, T, ap=1, on=U_(0, 2, 4.5))
def tellclose(T, t, d, ln, lids=0.0, p0=(.35, -1.3, 4.25), p1=(.20, -.6, 4.15), lens=44, fk=1.0, **k): a = say(ln, T); story(T, fk=fk); tell(T, gape=1.0, say_=a, lids=lids, look=U_(*p1), feel=(.62 * math.sin(T * 2.3), .28 * math.sin(T * 1.7 + 1)), **k); view(V3(U_(*p0), U_(*p1), eio(t / d)), seat('tell') + MP + Vector((0, 0, .12)), lens, T, ap=4, on=seat('tell') + MP)
def s2(T, t, d): tellclose(T, t, d, '02')
def s3(T, t, d): a = say('03', T); w = eout(seg(t, .02, .14)); lit('many', 1.0); many(T, scare=.85 * w * (1 - .3 * seg(t, .5, d)), open=.3 + .7 * a, shake=.5, target=tuple(front('many', 9, 0, .2))); view(front('many', 7.0 - .9 * eout(seg(t, 0, .2)), .4, .1), seat('many') + Vector((0, 0, -.35)), 46, T, sh=.004 * w, ap=3)
def s4(T, t, d): tellclose(T, t, d, '04', lids=eio(seg(T, W_('04', 3), W_('04', 3) + .30)) * (1 - eout(seg(t, d - .10, d))), p0=(-.5, -1.1, 4.3), p1=(-.3, -.35, 4.2), lens=47)
def lidhands(u, T=0.0):
    """its long hands come up to its own eyes"""
    o = []; s_ = seat('lid'); f, q = fwd('lid'), side('lid')
    for sg in (1, -1): tip = s_ + f * (1.35 - .15 * u) + q * (sg * lerp(1.5, .42, u)) + Vector((0, 0, lerp(-2.2, .25, u) + .02 * math.sin(T * 27 + sg))); o.append((tip, tuple(-q * sg * .55 + Vector((0, 0, .9)) - f * .1), tuple(-f), [(8, 14, 10), (10, 16, 12), (12, 18, 14), (16, 24, 18)], .066))
    return o
def s5(T, t, d): a = say('05', T); lit('lid', 1.35); u = eio(seg(t, .15, d * .8)); lid(T, hands=lidhands(u, T), open=.55 * a, part=.3 * a, roll=.12 - .1 * u); view(front('lid', 6.6 - .7 * eio(t / d), -.4, -.15), seat('lid') + Vector((0, 0, -.35)), 44, T, ap=3)
def s6(T, t, d): tellclose(T, t, d, '06', p0=(2.1, -.9, 3.3), p1=(1.5, -.55, 3.5), lens=46)
def s7(T, t, d): a, b = say('07', T), say('08', T); lit('skull', 1.1); w = T > LN.get('08', 1e9) - .10; eL = tuple(front('skull', 3, 3.0, .6)) if T > LN.get('07', 0) + .5 else None; skull(T, jL=a, jR=b, eL=tuple(seat('skull') - side('skull') * 2 + fwd('skull') * 2) if w else None, eR=tuple(seat('skull') + side('skull') * 2 + fwd('skull') * 2) if T > LN.get('07', 0) + .45 else None, jaw=4 + 5 * max(a, b)); view(front('skull', 6.8 - .6 * eio(t / d), .3, .15), seat('skull') + Vector((0, 0, .15)), 46, T, ap=3)
def s8(T, t, d): a = say('09', T); night0(); dark(.9, .8, .5, .3); l = seat('tall') + Vector((0, 0, .55)); tall(T, loc=l, mo=.75 * a, lid=-.1, tr=.25); lgt('u_key', l + Vector((.5, 3.6, -3.0)), l + Vector((0, 0, .2)), 120, .9, (1.0, .82, .56)); view(l + Vector((.5, 6.3 - .6 * eio(t / d), -.1)), l + Vector((0, 0, -.72)), 46, T, ap=3)
def s9(T, t, d): u = seg(T, W_('10', 2), W_('10', 2) + .1); tellclose(T, t, d, '10', p0=(.15, -.5, 4.1), p1=(.08, .75, 4.02), lens=50, fk=1 - .55 * u * (abs(T - 23.167) < .02 or abs(T - 23.292) < .02) * .6)
def W_(k, i): w = VL.get(k, {}).get('words'); return LN.get(k, 0) + (w[min(i, len(w) - 1)]['start'] if w else .3 * i)
def s10(T, t, d): a = say('11', T); lit('flesh', 1.5); j = math.exp(-t / .12); flesh(T, look=tuple(seat('tell') + MP) if t < .4 else tuple(front('flesh', 9, 0, -.6)), open=.75 * a, part=.3 * a, nod=.05 + .06 * eio(seg(t, .3, .9)), wide=.6); view(front('flesh', 7.4 - .8 * eio(t / d), .3, .1), seat('flesh') + Vector((0, 0, -.30)), 46, T, sh=.004 * j + .0015, ap=3)
KFL = empty('kid_flip', (0, 0, 0)); N.root.parent = KFL
def kidhang(T, drop, v=None, at=(1.45, -9.3), yaw=PI):
    """he hangs down from his bed, head first, and looks under it"""
    KFL.matrix_world = Matrix.Translation(U_(at[0], at[1], lerp(13.0, 9.0, drop))) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(PI, 4, 'Y'); q = {**B0, **dict(x=0, y=0, z=0, aL=.3, aR=.3), **(v or {})}; N.T = T; N.pose(q, T); N.fc.draw(q, T)
def back(T, kid=0.0, v=None, scare=0.0, e=1.0, tk_=0.0, tl=None, eyes=None):
    """seen from the teller's place: the tall one in front, and behind him somebody looks under the bed"""
    night0(); dark(.9 * e, .9, .7, .2); lk = eyes or tuple(U_(0, 3, 4)); tall(T, loc=U_(-.80, -4.4, 4.5), yaw=PI, **{**dict(ht=.16), **(tl or {})}); lgt('u_bg', U_(0, -12, 9), U_(0, -26, 6), 170, 6.0, (.42, .58, 1.0)); spot('kid', U_(1.6, -2.6, 1.0), U_(1.2, -9.2, 5.6), 46 * e, 46, .3, (1.0, .85, .62)); spot('moonk', U_(8, -14, 8), U_(1.2, -9.2, 5.6), 60, 40, .4, (.5, .7, 1.0))
    if kid > 0: kidhang(T, kid, v)
def s11(T, t, d): u = eout(seg(t, .30, .75)); back(T, u, {**dict(w=.62, es=1.0, by=.1, bt=-.1, mc=-.1), **talk('12', T, .8, 1.0)}, tl=dict(gx=.7 * eio(seg(t, .9, 1.3)), lid=-.1)); k = eio(seg(t, .1, 1.0)); view(V3(U_(-.4, 4.6, 4.4), U_(.2, 2.6, 4.7), k), V3(U_(-1.2, -5, 4.2), U_(.1, -8, 5.0), k), lerp(36, 42, k), T, ap=2, on=U_(1.2, -9.2, 5.6))
def s12(T, t, d):
    n = int(t / (d / 5)); k = ('skull', 'many', 'lid', 'flesh', 'tall')[min(4, n)]; u = (t - n * d / 5); z = 1 - .12 * eout(u / .2)
    if k != 'tall': lit(k, 1.25)
    if k == 'skull': skull(T, jaw=42, jL=1, jR=1, teeth=.9 * eout(u / .12)); view(front('skull', 6.4 * z, .1, .1), seat('skull') + Vector((0, 0, .05)), 42, T, sh=.02, ap=2)
    elif k == 'many': many(T, scare=1.0, open=1.0, shake=1.5); view(front('many', 6.6 * z, 0, .1), seat('many') + Vector((0, 0, -.2)), 42, T, sh=.02, ap=2)
    elif k == 'lid': lid(T, open=1.6, part=.4, look=tuple(front('lid', 6)), hands=lidhands(.55, T)); view(front('lid', 6.2 * z, 0, .0), seat('lid') + Vector((0, 0, -.5)), 42, T, sh=.02, ap=2)
    elif k == 'flesh': flesh(T, open=1.7, jelly=.5, wide=1.0, look=tuple(front('flesh', 9))); view(front('flesh', 7.8 * z, 0, .0), seat('flesh') + Vector((0, 0, -.7)), 42, T, sh=.02, ap=2)
    else: night0(); dark(.9, .8, .5, .3); l = seat('tall'); tall(T, mo=1.1, lid=-.55, eye=1.4, tr=.4); lgt('u_key', l + Vector((.5, 3.6, -3.0)), l + Vector((0, 0, .2)), 140, .9, (1.0, .82, .56)); view(l + Vector((0, 5.6 * z, -.1)), l + Vector((0, 0, -.72)), 42, T, sh=.02, ap=2)
def s13(T, t, d):
    """Mom's voice: everybody freezes and looks to the door"""
    u = eout(seg(t, .12, .24)); lk = tuple(V3(U_(0, 3, 4), U_(-12, -7, 3.0), u)); back(T, 1.0, {**dict(w=1.0, es=1.28, pu=.5, by=1.0, bt=.7, mc=-.5, o=.16, gx=-.95 * u)}, scare=0, tl=dict(gx=.9 * u, lid=-.5, eye=1.35, tr=.3), eyes=lk); lgt('warm', U_(-9.5, -15.5, 4.2), U_(.4, -6.5, 4.2), 1500 * eout(seg(t, 0, .2)), 1.6, (1.0, .70, .38)); view(U_(.2, 2.9, 4.6), U_(.15, -8, 5.1), 40, T, sh=.0016, ap=2, on=U_(1.2, -9.2, 5.6))
SMILE = dict(mc=1.0, w=.2)
RING = dict(tell=(.05, 3.3, 6.2), many=(-1.95, .8, 4.95), skull=(2.2, 1.0, 4.75), lid=(-2.0, -1.4, 3.0), flesh=(2.15, -1.6, 2.85), tall=(-3.0, 4.4, 6.2)); KP = Vector((0, -2.9, 0))
def ksit(T, v=None, at=None, yaw=0.0):
    """he sits on the floor between them"""
    KFL.matrix_world = Matrix(); a = U_(*(at or KP)); return nsit(T, {**dict(up=.03, aL=.7, aR=.7, eL=1.9, eR=1.9, ry=yaw), **(v or {})}, x=a.x, y=a.y, z=a.z + .02)
def ring(T, look=None, scare=0.0, sh=None, say_=None, torch=False, gape=0.0, nod=.10, who=None):
    """all of them close together round him; sh = how far each one is pushed to the side"""
    sh = sh or {}; lk = look or tuple(U_(*KP) + Vector((0, -.5, 2.9))); who = who or CASTL
    def sc(k, a, b): SHW[k].scale = (a, a, b); return SHW[k]
    P = lambda k: U_(*RING[k]) + Vector((sh.get(k, 0), 0, .03 * math.sin(T * 1.7 + hash(k) % 7))); Y = lambda k: math.atan2(-(RING[k][0]) * .55, 9.0)
    if 'tell' in who: p = P('tell'); d = p - seat('tell'); tell(T, gape=gape, torch=False, hold=gape > .5, nod=.06, look=lk, yaw=sh.get('tell', 0) * .08, dx=d.x, dy=d.y, dz=d.z); SHW['tell'].location = (p.x, p.y + .75, 0); sc('tell', .8, 1.0)
    if 'many' in who: many(T, loc=P('many'), yaw=Y('many'), target=lk, scare=scare, nod=nod, eyes=1.5); sc('many', .62, 1.0)
    if 'skull' in who: skull(T, loc=P('skull'), yaw=Y('skull'), eL=lk, eR=lk, jaw=4 + 24 * scare, jL=.8 * scare, jR=.8 * scare, crown=.18, wave=.2); [setattr(o, 'hide_render', True) for o in CROWN]; sc('skull', .62, 1.0)
    if 'lid' in who: lid(T, look=lk, loc=P('lid'), yaw=Y('lid'), nod=nod, open=1.1 * scare); sc('lid', .7, .66)
    if 'flesh' in who: flesh(T, look=lk, loc=P('flesh'), yaw=Y('flesh'), nod=nod * .6, open=1.1 * scare); sc('flesh', .62, .68)
    if 'tall' in who: p = P('tall'); tall(T, loc=p, yaw=Y('tall'), ht=.42, mo=.8 * scare, lid=-.1 - .4 * scare); sc('tall', .7, 1.3)
def eyesfill(e=1.0): night0(); lgt('u_fill', U_(0, -15, 7.5), U_(0, 0, 4), 20 * e, 7.0); lgt('u_rim', U_(-11.5, 1, 4.6), U_(0, 1, 3.9), 120 * e, 3.0); lgt('u_rim2', U_(11.5, 2, 5.0), U_(0, 1, 3.9), 120 * e, 3.0)
def s14(T, t, d):
    """the torch is out. Only eyes. Somebody small wants a place in the middle"""
    u = spring(t - .10, 1.7, 5.0) if t > .10 else 0; b2 = bump(t - .78, .13) * math.sin(max(0, t - .78) * 34); q = 1.0 - u * .78; f = lambda k, a: a * (1 - u) + a * -.0 + .45 * b2 * (1 if RING[k][0] > 0 else -1)
    eyesfill(3.0); glow(.55); kx = lerp(4.6, 0.0, eout(seg(t, .05, .55))); push = {k: (.50 * bump(t - .22, .30) * math.sin(max(0, t - .22) * 15) + .45 * b2) * (-1 if RING[k][0] <= .5 else 1) for k in RING}; lk = tuple(U_(kx, -3.2, 2.9)); ring(T, look=lk, sh=push, gape=.95, scare=.30)
    ksit(T, {**dict(w=.75, es=1.25, pu=.8, by=.8, bt=.4, mc=-.2, tilt=.16 * math.sin(T * 13) * (1 - seg(t, 1.0, 1.4))), **talk('15', T, .7, 1.0)}, at=(kx, KP.y - .25 * abs(b2), 0)); spot('kid', U_(kx * .6, -8.5, 2.0), U_(kx, -2.5, 3.0), 26, 26, .3, (.70, .82, 1.0)); view(U_(.3, -14.6 + .25 * t, 6.2), U_(0, -1, 4.15), 44, T, sh=.0016 + .010 * bump(t - .22, .2) + .008 * bump(t - .78, .16), ap=2, on=U_(0, -2, 3))
def s15(T, t, d):
    """Mom's slippers come to the bed. In the gap under it: eyes"""
    mood(.05, lamp=0, moon=.9, fill=.10, glow=0); [setattr(o, 'hide_render', True) for o in RUGS]; door(166); w = eio(seg(t, .0, .70)); st = math.sin(t * 14) * (1 - seg(t, .58, .76)); x, y = lerp(-5.2, -2.95, w), lerp(0, 2.3, w); q = kid_pose(MO, T, {**dict(x=x, y=y, z=0, ry=lerp(yaw_to(.6, .8), yaw_to(1, .25), eio(seg(t, .55, .95))), lL=.34 * st, lR=-.34 * st, aL=.12, aR=.12), **SMILE})
    e_ = LN['16'] - CUT['s15'] + 1.12; lk = V3(V3((-3.2, -2.0, .9), (-3.1, -.6, .4), seg(t, .2, .6)), (-3.2, -.9, 2.3), eio(seg(t, .95, 1.25))); eyerow(T, tuple(lk), lambda yy: eio(seg(t, e_ + .05 + .050 * (yy + 1), e_ + .13 + .050 * (yy + 1))))
    lgt('warm', (-8.4, -3.4, 7.4), (-2.6, 1.0, .5), 720, 1.3, (1.0, .70, .38)); lgt('low', (-6.4, -5.2, 2.6), (-2.2, 1.0, .9), 46, 1.6, (1.0, .74, .50)); lgt('rim', (.5, -7.0, 5.5), (-1.6, 1.0, 1.0), 110, 2.0, (.42, .62, 1.0)); k = eio(t / d); view(V3((-3.6, -2.7, .50), (-3.35, -2.15, .40), k), V3((-2.05, 2.0, 1.15), (-1.93, 2.0, .86), k), 32, T, sh=.0012, ap=2, on=(-1.5, .6, .4))
def s16(T, t, d):
    """now he has the torch. They all lean in"""
    on = 1.0 if t > .10 else 0.0; L0 = LN['17'] - CUT['s16']; g = eout(seg(t, W_('17', 9) + .30 - CUT['s16'], W_('17', 9) + .48 - CUT['s16'])); fk = 1 - .5 * (math.sin(T * 43) > .5) * (bump(t - .10, .12) > .2); lean = eio(seg(t, .2, d * .75)); eyesfill(.8); glow(.16); sd = {k: -RING[k][0] * .07 * lean for k in RING}
    lk = tuple(V3(U_(*KP) + Vector((0, -.6, 3.0)), U_(-16, -14, 5), eout(seg(t, d - .45, d - .22)))); ring(T, look=lk, sh=sd, gape=.95, scare=.95 * g, nod=.10 + .05 * lean)
    a = talk('17', T, .75, 1.0); ksit(T, {**dict(w=.35 + .5 * g, es=1.05 + .15 * g, by=-.1, bt=-.35, mc=.25, up=-.02 + .03 * math.sin(T * 1.3), yaw=.10 * math.sin(T * .9), tilt=.06 * math.sin(T * 1.1)), **a}); bpy.context.view_layer.update(); k0 = U_(*KP); [N.reach(s_, tuple(k0 + Vector((sx * .25, -.98, 2.02 + .01 * math.sin(T * 7)))), None, pole=(sx * .25, .2, -1)) for s_, sx in (('L', -1), ('R', 1))]
    TRC.b.hide_render = True; TRC.r.scale = (1, 1, 1); p = k0 + Vector((0, -1.05, 1.98)); TRC.aim(tuple(p), tuple(k0 + Vector((0, -.70, 4.0))), 0.0 if not on else .05, scale=1.15); TRC.b.hide_render = True; TRC.le.inputs['Emission Strength'].default_value = 9 * on; trk('tor', p + Vector((0, .03, .36))); trk('torR', p + Vector((.25, .03, .36))); spot('tor', p + Vector((0, -.75, .10)), k0 + Vector((0, .1, 3.1)), 17 * on * fk, 100, .12, (1.0, .84, .58)); lgt('low', U_(-4.0, -6.5, 1.6), U_(-2.0, -1.4, 3.3), 125 * on * fk, .8, (1.0, .78, .50)); lgt('warm', U_(4.2, -6.6, 1.4), U_(2.1, -1.6, 3.0), 85 * on * fk, .8, (1.0, .78, .50)); spot('lf', U_(-1.5, -7.2, 1.7), U_(-2.0, -1.4, 3.1), 52 * on * fk, 22, .3, (1.0, .80, .54)); spot('ring', k0 + Vector((0, 1.15, 4.3)), k0 + Vector((0, 4.4, 5.0)), 52 * on * fk, 150, .5, (1.0, .80, .52))
    view(V3(U_(.35, -14.9, 6.3), U_(.08, -12.4, 5.9), eio(t / d)), V3(U_(0, -1, 4.15), U_(0, -1, 4.15), eio(t / d)), 44, T, sh=.0012 + .010 * bump(t - (W_('17', 9) + .30 - CUT['s16']), .15), ap=2, on=U_(0, -4.1, 3))
def hall_light(k=1.0, end=1.0): lgt('end', hpos(CL_ - .3, 0, 5.4), hpos(8, 0, 0.5), 620 * end, 2.2, (.42, .60, 1.0)); lgt('rim', hpos(CL_ - 1.2, 1.6, 11.0), hpos(22, 0, 7), 420 * end, 1.2, (.50, .68, 1.0)); lgt('sky', hpos(CL_ - .5, 0, 6.5), hpos(4, 0, 0), 300 * end, 2.0, (.42, .60, 1.0)); lgt('low', hpos(3, 0, 7.2), hpos(24, 0, 9), 240 * k, 1.0, (.66, .78, 1.0))
def s17(T, t, d):
    """she walks away down the hallway. Then something opens in her hair"""
    mood(.05, lamp=0, moon=.5, fill=.08, glow=0); door(166); hall_light(.25, .45); w = eio(seg(t, 0, .55)); st = math.sin(t * 13) * (1 - seg(t, .42, .6)); a0 = lerp(8.2, 9.6, w); q = hpos(a0, .05); dv = hpos(1, 0) - hpos(0, 0); kid_pose(MO, T, {**dict(x=q.x, y=q.y, z=0, ry=yaw_to(dv.x, dv.y), lL=.30 * st, lR=-.30 * st, aL=.10 + .2 * st, aR=.10 - .2 * st, up=.02), **SMILE}); bpy.context.view_layer.update(); hd = MO.neck.matrix_world @ Vector((0, .6, .66))
    if 'eyes' in CASTL: o = eout(seg(t, .62, .86)) * (1 - .9 * bump(t - 1.02, .05) * (t < 1.09)); BEY.set(T, open_=o, out=eio(seg(t, .48, .66)), look=tuple(cam.matrix_basis.translation) if t > .9 else tuple(hd + Vector((3 * math.cos(T * 9), -6, 2))), pup=.05 - .02 * seg(t, .9, 1.2))
    k = eio(seg(t, .15, 1.15)); p = V3(hpos(2.6, .25, 5.3), hpos(a0 - 3.3, .10, hd.z + .12), k); spot('kid', tuple(p + Vector((.2, .3, 1.2))), tuple(hd), 9 + 5 * k, 40, .35, (1.0, .88, .74)); lgt('warm', hpos(a0 - 1.0, 1.9, 9.8), tuple(hd), 110, .9, (1.0, .72, .42)); view(p, V3(hpos(a0, .05, 4.6), hd, k), lerp(34, 56, k), T, sh=.0012 + .012 * bump(t - .62, .10), ap=3, on=tuple(hd))
