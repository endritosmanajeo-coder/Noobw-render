# ---- set A: his bedroom at night, the album, the window
if SET == 'A':
    import monstermom as MMO, machine as MC, tears as TE; N = NK.make_kid(2, 'w'); BL = Blanket(); GH = MMO.GiantHead(2.42); TC = MC.Torch(); IC = AL.Camera(); TEAR = TE.Tears(N)
    pg = lambda i: f'{P}/build/page{i}.png'
    for i in range(1, 7):
        if not os.path.exists(pg(i)): AL.paper(seed=i).save(pg(i))
    ALB = AL.Album([pg(i) for i in range(1, 7)]); ALK = .66
    BLK = mat('#0b0910', .7); FING = []
    for i in range(5): o = D.objects.new('dark_hand', HANDS[i % 2].data.copy()); bpy.context.scene.collection.objects.link(o); o.data.materials.clear(); o.data.materials.append(BLK); o.location = (0, -900, 0); FING.append(o)
    EM1, EM2 = mat('#ffd84a', .4, emit=1.5), mat('#ff5a3a', .4, emit=1.4); r_ = random.Random(12); EYS = []
    for i in range(15):
        e_ = empty('dk_eye', (0, -900, 0)); k_ = r_.uniform(.10, .26); [obj('dk_e', sphere_mesh(1, 16), (0, sx * k_ * 1.35, 0), (0, 0, 0), e_, EM1 if i % 3 else EM2, scale=(k_ * .5, k_, k_ * r_.uniform(.7, 1.25))) for sx in (-1, 1)]; [obj('dk_p', sphere_mesh(1, 12), (-k_ * .42, sx * k_ * 1.35, 0), (0, 0, 0), e_, BLK, scale=(k_ * .18, k_ * .22, k_ * .6)) for sx in (-1, 1)]; EYS.append((e_, r_.uniform(.8, 4.2), r_.uniform(4.1, 8.0), r_.uniform(9.0, 11.5), r_.uniform(0, 6)))
    _w = D.objects['bd_window']; _bm = bmesh.new(); _bm.from_mesh(_w.data); _bm2 = _bm.copy(); _isb = lambda f: (lambda c, e: .60 < c.y < 4.40 and 3.80 < c.z < 8.22 and c.x > 7.9 and (abs(c.y - 2.5) < .12 or abs(c.z - 5.2) < .10 or abs(c.z - 6.8) < .10) and e < 5)(_w.matrix_world @ f.calc_center_median(), max(e_.calc_length() for e_ in f.edges))
    bmesh.ops.delete(_bm, geom=[f for f in _bm.faces if _isb(f)], context='FACES'); bmesh.ops.delete(_bm2, geom=[f for f in _bm2.faces if not _isb(f)], context='FACES'); _m2 = _w.data.copy(); _bm2.to_mesh(_m2); _bm.to_mesh(_w.data); SASH = D.objects.new('sash', _m2); SASH.matrix_world = _w.matrix_world.copy(); bpy.context.scene.collection.objects.link(SASH)
    def sash(k): SASH.location.z = 4.45 * k; SASH.hide_render = k > .98
    [setattr(o_, 'visible_camera', False) for o_ in H['front']]; HALL_E = H['hall'].data.energy; LMP = [(k, H[k], H[k].data.energy) for k in ('lamp', 'moon', 'fill', 'glow')]
    FLASHL = light('AREA', (0, -900, 0), 0, (1, .98, .94), 1.2, name='flash_l'); FLASHL.visible_camera = False; BOUNCE = light('AREA', (0, -900, 0), 0, (1.0, .86, .62), 1.5, name='bounce_l'); BOUNCE.visible_camera = False
    _h2 = [Vector(c) for c in TM.o['head'].bound_box]; _hy, _hz = sum(c.y for c in _h2) / 8 + .05, max(c.z for c in _h2) - .02
    import manyface as MF; MANY = MF.Many(3, hair=False); MCOL = D.collections.new('lit_many'); [MCOL.objects.link(o) for o in MANY.all]; MANYL = light('AREA', (5.9, 2.2, 6.6), 0, (1.0, .88, .76), 2.2, name='many_l'); MANYB = light('AREA', (15, 8.5, 12), 0, (.50, .66, 1.0), 4.0, name='many_b')
    for q_, p_ in ((MANYL, (9.9, 2.8, 5.7)), (MANYB, (9.8, 3, 6))): q_.visible_camera = False; q_.rotation_euler = (Vector(p_) - q_.location).to_track_quat('-Z', 'Y').to_euler(); q_.light_linking.receiver_collection = MCOL
    def many(T, loc, L=90, B=2300, at=(6.4, 2.6, 4.0), glow=.12, **kw): MANY.set(T, loc, **kw); MANY.glow(glow); MANYL.location = at; MANYL.rotation_euler = (Vector((loc[0] - .9, loc[1], loc[2] - .7)) - Vector(at)).to_track_quat('-Z', 'Y').to_euler(); MANYL.data.energy = L; MANYB.data.energy = B
    TDROP = D.objects.new('tm_tear', TE.drop_mesh()); bpy.context.scene.collection.objects.link(TDROP); TDROP.data.materials.append(TE.water()); RG.only(list(N.root.children_recursive) + TM.all + HANDS + [n.o for n in ND] + [q for o in GH.all for q in [o] + list(o.children)])
    def mood(k=.35, **kw): [setattr(o_.data, 'energy', e_ * kw.get(n, k)) for n, o_, e_ in LMP]
    def door(deg): H['door'].rotation_euler = (0, 0, math.radians(deg)); H['hall'].data.energy = HALL_E * clamp(deg / 25)
    def big(T, loc, ry, pitch=0, roll=0, sq=0, S=None, bend=.9, wob=0.0, say_=0.0, anc=None, **f): GH.place(loc, ry, pitch, roll, sq, S); GH.face(**{**dict(lid=.20, eye=1.15, jaw=4 + 26 * say_), **f}); GH.neck(anc or [(17, 1.5, -4), (13.5, 2.0, .8)], bend, T_=T, wob=wob)
    def lamp_to(L_, p, to, e): L_.location = p; L_.rotation_euler = (Vector(to) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); L_.data.energy = e
    def tm_tear(u, k=1.0, side='R'):
        """one big tear on his bony cheek: a ray from outside finds the skin"""
        hd = TM.o['head']; e = hd.matrix_world.inverted() @ bone('eyeball.' + side); o_ = Vector((e.x * 1.25, e.y - 3, e.z - .16 - .62 * u)); dg = bpy.context.evaluated_depsgraph_get(); ok, loc, nr, _ = hd.evaluated_get(dg).ray_cast(o_, Vector((0, 1, 0)))
        if not ok: TDROP.location = (0, -900, 0); return
        w = hd.matrix_world @ loc; n_ = (hd.matrix_world.to_3x3() @ nr).normalized(); TDROP.location = w + n_ * .03; TDROP.scale = (.11 * k, .09 * k, .125 * k)
    def park():
        N.root.location = (0, -900, 0); N.free(); TM.park(); arms_free(); RG.off(); GH.park(); TC.park(); IC.park(); ALB.park(); TEAR.set(0); TDROP.location = (0, -900, 0); FACEL.data.color = (.62, .74, 1.0); mood(); door(0); sash(0); BL.set([], T=0.0); TRK.clear(); FACEL.data.energy = WARM.data.energy = EYE.data.energy = FLASHL.data.energy = BOUNCE.data.energy = 0; [setattr(o, 'location', (0, -900, 0)) for o in FING]; [setattr(e[0], 'location', (0, -900, 0)) for e in EYS]; [setattr(o, 'visible_camera', False) for o in H['front']]; MANY.park(); MANYL.data.energy = MANYB.data.energy = 0
    def nsleep(T, v=None, x=2.0, off=.72):
        """asleep in his bed, only the head looks out"""
        br = .03 * math.sin(T * 2.2); BL.set([(x, 1.52 + br, .95)], edge=4.35, T=T); q = {**B0, **dict(aL=.9, aR=.9, eL=1.5, eR=1.5, lu=1.0, mc=.45, tilt=.24, up=-.10 + .02 * math.sin(T * 2.2), yaw=.12, x=x, y=5.05), **(v or {})}; q['z'] = BL.edge_z(x) + off + br * .4 - N.s * (4 + .62 * N.spec.get('head', 1.14)); N.T = T; N.pose(q, T); N.fc.draw(q, T); [setattr(N.arm[s_].o, 'hide_render', True) for s_ in 'LR']; [setattr(N.slv[s_].o, 'hide_render', True) for s_ in 'LR' if s_ in N.slv]
    def nsit(T, v, x=2.0, y=2.5, z=1.52, arms=True):
        """he sits on his bed, legs in front of him"""
        [setattr(q_.o, 'hide_render', False) for d_ in (N.arm, N.slv) for q_ in d_.values()]; q = {**B0, **dict(lL=1.50, lR=1.50, kL=.12, kR=.12, aL=.75, aR=.75, eL=.9, eR=.9, x=x, y=y, z=z), **v}; N.T = T; N.pose(q, T); N.fc.draw(q, T); return q
    def book(T, i=0, p=0.0, x=2.0, y=.55, z=3.02, tilt=.30, page_x=0.0): ALB.at((x + page_x, y, z), (tilt, 0, PI), ALK); ALB.set(i, p)
    def grab(T):
        for sd, u in (('L', 1.02), ('R', -1.02)):                            # both hands hold the book from the sides
            N.reach(sd, ALB.e.matrix_world @ Vector((-u * (AL.W + .02) if False else u * (AL.W + .02), -.9, .22)), None, pole=(0, .5, -1))
