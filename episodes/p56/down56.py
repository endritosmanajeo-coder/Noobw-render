# ---- downstairs at night: the stairs, the hall, the living room where the REAL Mom sleeps in front of the TV, the open front door. Lives 200 units away from the rest.
from bedroom import Kit as BKit, T as BTm, rbox as brb, cbox as bcb, tube as btube, curve as bcurve, lathe as blat, ball as bball, card as bcard, grid as bgrid, flat as bflat, on_ as bon, pictureframe as bpic, mk as bmk
bmt = lambda n: D.materials['bd_' + n] if 'bd_' + n in D.materials else D.materials[n]
DO = Vector((0, -200, 0)); DV = lambda *q: Vector(q) + DO; RISE, RUN, NST = 6.6 / 14, 8.0 / 14, 14
def step_z(y): return min(6.6, max(0.0, (y - 4.0) / 8.0 * 6.6 + (RISE * .5 if 4 < y < 12 else 0)))
def _down():
    n0 = set(D.objects); O = BTm(*DO); K = BKit('dn_shell'); A = bon(K, O); wd, ok, cr, hw, fl, pl = (bmt(q) for q in ('wood', 'oak', 'cream', 'hallpaper', 'floor', 'plaster'))
    A(bcb(18, 24, .3), fl, 6.5, 3.0, -.15); A(bcb(4.4, 6, .3), fl, 0, 15.0, 6.45)                                                    # floors
    A(bcb(.3, 24, 13.6), hw, -2.35, 5.5, 6.8); A(bcb(13, .3, 7), hw, 8.7, 12.15, 3.4); A(bcb(.3, 18.6, 7), hw, 15.2, 3.0, 3.4)        # walls
    A(bcb(1.0, .3, 13.6), hw, -2.2, -6.15, 6.8); A(bcb(4.3, .3, 6.6), hw, 0, -6.15, 9.6); A(bcb(4.3, .3, 13.6), hw, 3.85, -6.15, 6.8); A(bcb(6.2, .3, 13.6), hw, 12.1, -6.15, 6.8); A(bcb(3, .3, 2.2), hw, 7.5, -6.15, 1.1); A(bcb(3, .3, 8.0), hw, 7.5, -6.15, 9.5)
    A(bcb(13.2, 18.6, .3), pl, 8.8, 3.0, 6.75); A(bcb(4.4, 24, .3), pl, 0, 5.5, 13.6); A(bcb(.3, 6, 6.8), hw, 2.2, 15.0, 10); A(bcb(4.4, .3, 7), hw, 0, 18, 10)
    for i in range(NST): y = 4 + (i + .5) * RUN; z = (i + 1) * RISE; A(brb(4.2, RUN + .14, .13, .04, 1), wd, 0, y - .05, z - .06); A(bcb(4.2, .08, RISE - .1), cr, 0, y - RUN / 2 + .04, z - RISE / 2 - .06); A(brb(2.1, RUN + .16, .05, .02, 1), bmt('cloth_r'), 0, y - .05, z + .02); A(bcb(2.1, .05, RISE - .08), bmt('cloth_r'), 0, y - RUN / 2 - .015, z - RISE / 2 - .04)
    for i in range(NST):                                                                                                              # the side of the stairs, posts and handrail
        y = 4 + (i + .5) * RUN; z = (i + 1) * RISE; A(bcb(.2, RUN, z), cr, 2.15, y, z / 2 - .06)
        for k in (-.25, .25): A(blat([(0, 0), (.07, 0), (.10, .25), (.055, .5), (.075, 1.2), (.05, 2.2), (.07, 2.5), (0, 2.5)], 10), cr, 2.1, y + k * RUN * 1.05, z)
    A(btube(bcurve([(2.1, 3.9, 3.1), (2.1, 4.2, 3.05), (2.1, 8, 5.95), (2.1, 12, 9.25), (2.1, 14, 9.35), (2.1, 17.8, 9.35)], 8), .13, 12), wd)
    for y, z in ((3.85, 0), (12.1, 6.6)): A(brb(.42, .42, 3.4, .07, 2), wd, 2.1, y, z + 1.7); A(bball(16), wd, 2.1, y, z + 3.55, s=.27)
    for i in range(11): A(blat([(0, 0), (.07, 0), (.10, .25), (.055, .5), (.075, 1.2), (.05, 2.2), (.07, 2.5), (0, 2.5)], 10), cr, 2.1, 12.6 + i * .48, 6.6)
    A(brb(.10, 11.8, .5, .03, 1), cr, -2.15, -.1, .25); A(btube([(-2.12, -5.8, 3.0), (-2.12, 3.6, 3.0)], .07, 8), cr)
    for y, z, w, h, p in ((9.6, 9.0, 1.5, 1.8, 'painting_lake'), (6.6, 6.7, 1.7, 1.4, 'picture_whale'), (2.4, 4.9, 1.3, 1.6, 'drawing_kid'), (-1.6, 4.9, 1.8, 1.5, 'poster_cat')): bpic(K, O @ BTm(-2.18, y, z, rz=PI / 2), w, h, bmt('brass') if y > 5 else wd, bmt(p))
    # coats, umbrella stand, mat
    A(brb(.14, 2.6, .3, .04, 1), wd, -2.1, -4.3, 5.3)
    for y, c, L in ((-5.1, 'cloth_n', 3.0), (-4.3, 'cloth_y', 2.6), (-3.6, 'cloth_g', 3.2)): A(brb(.5, .75, L, .2, 3), bmt(c), -1.82, y, 5.2 - L / 2)
    A(blat([(0, 0), (.36, 0), (.40, 1.2), (.36, 1.2), (.33, .08), (0, .06)], 20), bmt('teal'), -1.75, -2.6, 0); A(btube([(-1.75, -2.6, .3), (-1.62, -2.75, 2.3)], .05, 8), bmt('black')); A(brb(2.8, 1.5, .08, .03, 1), bmt('dark'), 0, -5.0, .04)
    for sx in (-1.85, 1.85): A(brb(.34, .5, 6.5, .06, 1), cr, sx, -6.05, 3.25)
    A(brb(4.0, .5, .4, .06, 1), cr, 0, -6.05, 6.5); [A(brb(.25, .4, 3.4, .05, 1), cr, x, -6.0, 3.8) for x in (5.95, 7.5, 9.05)]; [A(brb(3.4, .4, .25, .05, 1), cr, 7.5, -6.0, z) for z in (2.2, 3.8, 5.5)]
    A(brb(5.5, 6.5, .08, .03, 1), bmt('runner'), 8.6, 1.5, .03)                                                                        # rug
    # tv on a small table
    tv = O @ BTm(5.3, -3.6, 0, rz=math.radians(-52)); B = bon(K, tv); B(brb(3.0, 1.5, .18, .05, 1), wd, 0, 0, 1.35); [B(brb(.18, .18, 1.3, .04, 1), wd, x, y, .65) for x in (-1.3, 1.3) for y in (-.6, .6)]; B(brb(2.7, 1.5, 2.2, .18, 3), bmt('oak'), 0, .05, 2.55); B(brb(1.7, .9, 1.5, .2, 2), bmt('dark'), 0, -.95, 2.5)
    for x in (-.5, .5): B(btube([(0, .1, 3.6), (x * 1.6, .1, 5.0)], .03, 6), bmt('steel'))
    # her armchair
    ch = O @ BTm(11.6, 2.6, 0, rz=math.radians(-78)); B = bon(K, ch); g = bmt('cloth_g'); B(brb(3.5, 3.0, 1.0, .25, 3), g, 0, 0, .95); B(brb(2.5, 2.5, .55, .22, 3), g, 0, -.2, 1.55); B(brb(3.4, .85, 4.6, .35, 4), g, 0, 1.45, 2.95); [B(brb(.75, 2.9, 1.5, .33, 4), g, x, -.05, 1.95) for x in (-1.6, 1.6)]; [B(brb(.6, 1.1, 2.2, .28, 4), g, x, 1.1, 4.0) for x in (-1.5, 1.5)]; [B(brb(.22, .22, .5, .05, 1), wd, x, y, .2) for x in (-1.5, 1.5) for y in (-1.2, 1.4)]
    B(blat([(0, 0), (.9, 0), (.9, .12), (.1, .2), (.08, 2.0), (0, 2.0)], 20), wd, 2.9, .3, 0); B(blat([(0, 0), (.8, 0), (.8, .1), (0, .1)], 20), wd, 2.9, .3, 2.0); B(blat([(0, 0), (.22, 0), (.25, .5), (.21, .5), (.19, .06), (0, .06)], 18), bmt('white'), 2.8, .1, 2.1); B(btube(bcurve([(.24, 0, .4), (.42, 0, .35), (.40, 0, .12), (.22, 0, .1)], 4), .04, 6), bmt('white'), 2.8, .1, 2.1)
    K.make(); s = bmk('tv_screen', '#8fc4ff', .3, .3, emit=6.0); K = BKit('dn_tv'); B = bon(K, tv); B(brb(2.1, .06, 1.6, .03, 1), s, -.15, .83, 2.6); K.make()
    # the blue front door stands open
    K = BKit('dn_door'); A = bon(K, O @ BTm(-1.68, -5.95, 0, rz=math.radians(96))); b = D.materials.get('bt_blue') or TWN['m']['blue']; A(brb(3.3, .2, 6.25, .05, 1), b, 1.66, 0, 3.14); [A(brb(1.2, .06, 1.9, .04, 1), b, x, .1, z) for x in (.95, 2.35) for z in (1.6, 4.4)]; A(bball(14), bmt('brass'), 3.0, .2, 3.0, s=.13); K.make()
    # outside: ground and night
    K = BKit('dn_out'); A = bon(K, O); A(bcb(60, 40, .2), bmk('dn_grass', '#10200f', .95, .05), 0, -26.3, -.35); A(brb(4.6, 2.4, .3, .08, 1), bmt('grey'), 0, -7.4, -.12); K.make()
    return [o for o in D.objects if o not in n0]
DN = _down(); TVM = D.materials['bd_tv_screen'] if 'bd_tv_screen' in D.materials else D.materials['tv_screen']
TVL = light('AREA', (0, -900, 0), 0, (.52, .74, 1.0), 1.8, name='tv_l'); TVL.visible_camera = False; DOORL = light('AREA', (0, -900, 0), 0, (.50, .66, 1.0), 3.0, name='dn_moon'); DOORL.visible_camera = False; TOPL = light('AREA', (0, -900, 0), 0, (.50, .62, 1.0), 2.0, name='dn_top'); TOPL.visible_camera = False
def tvf(T): n = lambda k: (math.sin(math.floor(T * 5.3 + k) * 78.233 + k) * 43758.5453) % 1.0; f = T * 5.3 % 1.0; return .55 + .55 * lerp(n(0), n(1), eio(min(1, f * 3)))
def down(T, on=True, tv=1.0, moon=1.0, top=1.0):
    [setattr(o, 'hide_render', not on) for o in DN]; f = tvf(T)
    if on: lamp_to(TVL, DV(6.0, -2.6, 2.7), DV(11, 2.5, 2.6), 1500 * f * tv); lamp_to(DOORL, DV(1.5, -13, 8.5), DV(0, -2, 0), 4200 * moon); lamp_to(TOPL, DV(-.9, 16.5, 12.8), DV(0, 9, 5), 420 * top); TVM.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 3 + 6 * f
    else: TVL.data.energy = DOORL.data.energy = TOPL.data.energy = 0
PARK.append(lambda: down(0, False)); down(0, False)
# the way of the finger, from the garden to the top of the stairs
DPATH = [(1.2, -46, 3.0), (.9, -36, 2.4), (.6, -26, 1.8), (.3, -17, 1.6), (.1, -10, 1.45), (-.1, -5, 1.3), (0, 0, 1.2), (.1, 3.0, 1.35), (0, 4.8, 2.05), (0, 8, 4.6), (0, 11.2, 7.15), (0, 13.2, 7.85), (0, 16.5, 7.7)]
DPATHB = [(-1.9, -46, 3.4), (-1.7, -36, 2.8), (-1.4, -26, 2.1), (-1.0, -17, 1.75), (-.92, -10, 1.5), (-.92, -5, 1.35), (-1.12, 0, 1.45), (-1.30, 2.8, 3.0), (-1.34, 4.8, 5.0), (-1.36, 8, 7.4), (-1.36, 11.6, 9.8), (-1.25, 14.0, 9.7), (-1.0, 16.3, 8.4)]
WAYS = [(FL.curve(q, 600)) for q in ([(x + .42 * (y > -12) + .42 * (-12 <= y <= -4), y, z) for x, y, z in DPATH], DPATHB)]; dway = lambda k, s: np.array([np.interp(s, np.linspace(0, WAYS[k][2], 600), WAYS[k][0][:, j]) for j in range(3)])
def slide(a=(1.0, 1.0), L=30.0, wig=0.0, T=0.0, swell=None, hand=True):
    """one finger lies on the steps, the other one on the handrail; a = how far the tips are from the end of their way"""
    for k, F in enumerate((GPA, GPB)): e = WAYS[k][2] - a[k]; P = [dway(k, max(0, e - L + L * q)) + np.array(DO) + wig * np.array((math.sin(q * 14 - T * 5 + k * 2), 0, .4 * abs(math.sin(q * 11 - T * 4 + k * 2)))) for q in np.linspace(0, 1, 17)]; F.show(True); F.pose(P, swell=swell)
    if hand: [setattr(o, 'hide_render', False) for o in GHL.all]; GHL.pose(hmat(np.array(DO) + np.array((1.2, -37.5, 3.6)), (0, 1, -.05), (0, 0, 1), 1.42), curl=[(2, 4, 3), (2, 4, 3), (34, 50, 40), (40, 56, 44)])
_sy = lambda k, y: float(np.interp(y, WAYS[k][0][:, 1], np.linspace(0, WAYS[k][2], 600)))
def drag(T, y, L=30.0, wide=1.5, wig=.03, hand=True):
    """both fingers pull something down the stairs; y = where the tips are"""
    e = _sy(0, y)
    for F, sg in ((GPA, -1), (GPB, 1)):
        P = []
        for q in np.linspace(0, 1, 17): c = dway(0, e - L + L * q) if e - L + L * q > 0 else dway(0, 0) + np.array((0, e - L + L * q, 0)); w = lerp(.95, .80, q) if q < .86 else lerp(.80, wide, (q - .86) / .14); P.append(c + np.array(DO) + np.array((sg * w, 0, .12)) + wig * np.array((math.sin(q * 14 - T * 9 + sg), 0, abs(math.sin(q * 11 - T * 8 + sg)))))
        F.show(True); F.pose(P)
    if hand: [setattr(o, 'hide_render', False) for o in GHL.all]; r = dway(0, max(0, e - L)) if e > L else dway(0, 0) + np.array((0, e - L, 0)); GHL.pose(hmat(np.array(DO) + r + np.array((.9, -23.5, 2.0)), (0, 1, -.05), (0, 0, 1), 1.42), curl=[(2, 4, 3), (2, 4, 3), (34, 50, 40), (40, 56, 44)])
# the plaid over her knees
def _plaid():
    n, m = 34, 30; u, v = np.meshgrid(np.linspace(-1, 1, n), np.linspace(0, 1, m)); K_ = np.array([(-.72, 1.55), (-.95, .85), (-1.35, .55), (-2.05, .62), (-2.42, .35), (-2.52, -.5), (-2.55, -1.2)]); s = np.linspace(0, 1, len(K_)); y, z = np.interp(v, s, K_[:, 0]), np.interp(v, s, K_[:, 1]); w = 1.28 + .10 * np.sin(v * 3); x = u * w; d = np.clip(np.abs(u) - .72, 0, 1) / .28; z = z - .85 * d ** 2 * np.clip(v * 4, 0, 1); x = x - np.sign(u) * .16 * d ** 2; q = .05 * np.sin(u * 17 + v * 5) * v + .04 * np.sin(u * 7 - v * 13); y = y - q; z = z + q * .5
    P_ = np.stack([x, y, z], -1); K = BKit('dn_plaid'); K.add(bgrid(P_, uv=(2.6, 3.4)), bmt('flannel')); before = set(D.objects); K.make(); return [o for o in D.objects if o not in before][0]
PLAID = _plaid(); PLAID.hide_render = True; PARK.append(lambda: setattr(PLAID, 'hide_render', True))
MOSK = [o for o in MO.root.children_recursive if o.name.startswith(('mom_skirt', 'mom_hem', 'mom_tie', 'mom_belt', 'mom_knot'))]; MOLEG = [o for o in MO.root.children_recursive if o.name.startswith(('mom_sl', 'mom_pom'))]; MOLEG += [o for sd in 'LR' for o in _kids(MO.shoe[sd]) if o not in MOLEG and o.type == 'MESH']
def mom_parts(skirt=True, legs=True):
    [setattr(o, 'hide_render', not skirt) for o in MOSK]; [setattr(o, 'hide_render', not legs) for o in MOLEG]
    for sd in 'LR':
        if hasattr(MO, 'leg') and sd in MO.leg: MO.leg[sd].o.hide_render = not legs
PARK.append(lambda: mom_parts(True, True))
def mom_sleeps(T):
    """the real one: she has feet"""
    mom_parts(False, True); br = math.sin(T * 1.9); M = BTm(*DO) @ BTm(11.6, 2.6, 0, rz=math.radians(-78)); a = math.radians(-78); p = M @ Vector((0, .15, 0)); q = {**B0, **dict(x=p.x, y=p.y, z=1.05, ry=a, lL=1.50, lR=1.50, kL=1.35, kR=1.35, aL=.55, aR=.55, eL=1.0, eR=1.0, tilt=.34, up=-.16 + .03 * br, yaw=.12, w=0.0, es=1.0, lu=1.0, ll=0.0, o=.22 + .10 * max(0, br), mw=.7, mc=-.2, by=.1)}; MO.T = T; MO.pose(q, T); MO.fc.draw(q, T); bpy.context.view_layer.update(); PLAID.hide_render = False; PLAID.matrix_world = MO.body.matrix_world.copy(); return q
