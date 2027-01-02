# ---- who sits down there. Every one of them has a seat round the torch.
LV_ = int(os.environ.get('LV', 2)); CASTL = os.environ.get('CAST', 'tell,many,lid,skull,flesh,tall').split(',')
SEAT = dict(tell=(0, 4.6, 6.15), many=(-4.1, 3.2, 5.2), lid=(-4.5, -1.4, 4.5), skull=(4.1, 3.4, 4.7), flesh=(4.9, -1.2, 4.5), tall=(-1.2, -4.6, 4.3)); CEN = U_(0, .6, 3.9)
YAW = {k: math.atan2((CEN.x - U_(*v).x), -(CEN.y - U_(*v).y)) for k, v in SEAT.items()}; YAW['tell'] = 0.0
def seat(k): return U_(*SEAT[k])
def HM44(loc, yaw=0.0, nod=0.0, roll=0.0, k=1.0): return Matrix.Translation(loc) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(nod, 4, 'X') @ Matrix.Rotation(roll, 4, 'Y') @ Matrix.Diagonal((k, k, k, 1))
SHW = {}
def _sh(k, mt, h, r, seed, knees=1.0, neck=.42): SHW[k] = shawl('shawl_' + k, HM_[mt], h, r, seed, knees=knees, neck=neck); return SHW[k]
NM_ = mat('#6a5636', .32)
CAST = {}
class Who:
    """show(on), at(T, ...)"""
    def __init__(s, k, objs): s.k, s.all, s.on = k, objs, None
    def show(s, on):
        if on != s.on: [setattr(o, 'hide_render', not on) for o in s.all]; s.on = on
        SHW[s.k].hide_render = not on
if 'tell' in CASTL:
    TEL = TE_.Teller(LV_); TEL.hands and [o.data.materials.__setitem__(0, NM_) for h_ in TEL.hands for o in h_.nail]; TEL.i.em.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .10; _sh('tell', 'flannel', 2.55, 1.55, 3); CAST['tell'] = Who('tell', TEL.all + TEL.hall); TK = .34; THL = LL.LongHand(1, TEL.h.m, LV_, 'tellhand', puff=.0, nail=NM_); TRC = MC.Torch('#e2483d', L=7.)
    def tell(T, gape=1.0, say_=0.0, lids=0.0, nod=.06, yaw=0.0, roll=0.0, dz=0.0, dy=0.0, dx=0.0, look=None, feel=(0, 0), peek=1.0, hold=True, torch=True, **k):
        CAST['tell'].show(True); TEL.hon = None; loc = seat('tell') + Vector((dx, dy, dz)); SHW['tell'].location = seat('tell') + Vector((0, .75, 0)); SHW['tell'].location.z = 0; SHW['tell'].rotation_euler = (0, 0, yaw * .4); TEL.h.o.matrix_world = HM44(loc, yaw, nod, roll, TK); TEL.set(T=T, gape=gape, say=say_, lids=lids, peek=peek, **k); TEL.h.feel(*feel); bpy.context.view_layer.update(); TEL.hold(hold and gape > .45, T=T); TEL.i.look(look) if look is not None else TEL.i.look(None); show_torch(torch, T)
    TORP = (.55, -2.5, -4.05)                                                                 # where the torch is, seen from the head (in world units)
    def show_torch(on, T=0.0):
        LHS = [*THL.all]; [setattr(o, 'hide_render', not on) for o in LHS]
        if not on: TRC.park(); return
        p = seat('tell') + Vector(TORP) + Vector((.02 * math.sin(T * 5), 0, .02 * math.sin(T * 3.3))); to = seat('tell') + Vector((0, -1.0, .4)); TRC.aim(p, to, .07, scale=1.75); TRC.b.hide_render = True; TRC.le.inputs['Emission Strength'].default_value = 7; ax = (to - p).normalized(); THL.aim(tuple(p - ax * .75 + Vector((-.06, -.30, 0))), k=.088, down=(-1.0, -.10, .12), palm=(0, .85, .2), pair=(3, 4), curl=[(42, 62, 40), (46, 64, 42), (48, 66, 44), (50, 68, 46)], thumb=(10, 30, 30), spread=(3, 0, -3, -6))
else:
    def show_torch(on, T=0.0): pass
if 'many' in CASTL:
    MNY = MF.Many(LV_, hair=False); _sh('many', 'track', 3.2, 1.45, 4); CAST['many'] = Who('many', [o for o in MNY.all if o.type != 'EMPTY' and not o.hide_render] if False else list(MNY.all))
    def many(T, loc=None, k=.34, yaw=None, **kw): CAST['many'].on = True; SHW['many'].hide_render = False; loc = seat('many') if loc is None else loc; yaw = YAW['many'] if yaw is None else yaw; SHW['many'].location = (loc.x, loc.y + .5, 0); SHW['many'].rotation_euler = (0, 0, yaw); MNY.set(T, tuple(loc), k=k, rz=PI / 2 + yaw, **{**dict(smile=.15, open=.1, blink=.3, target=tuple(seat('tell') + Vector((0, -1.2, -1.6)))), **kw}); MNY.glow(.10)
if 'lid' in CASTL:
    LM = LL.lid_mat(); LH = LL.Head(max(2, LV_), LM); hb_ = LH.hm.node_tree.nodes['Principled BSDF']; hb_.inputs['Roughness'].default_value = .50; hb_.inputs['Coat Weight'].default_value = .10; hb_.inputs['Specular IOR Level'].default_value = .30; LH.em.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .12; LHH = [LL.LongHand(sg, LM, LV_, f'lidh{sg}', puff=-.010, nail=NM_) for sg in (1, -1)]; _sh('lid', 'floral', 3.0, 1.25, 5); LNK = {}; CAST['lid'] = Who('lid', LH.all + [o for h in LHH for o in h.all]); INM = [LH.t, LH.gums, LH.tg[0], LH.spit]
    def lid(T, look=None, loc=None, k=.235, yaw=None, nod=.05, roll=.12, hands=None, **kw):
        """hands: None or [(tip place, way of the fingers, way of the palm, curl)] * 2"""
        CAST['lid'].on = None; CAST['lid'].show(True); loc = seat('lid') if loc is None else loc; yaw = YAW['lid'] if yaw is None else yaw; SHW['lid'].location = (loc.x, loc.y + .25, 0); SHW['lid'].rotation_euler = (0, 0, yaw); M = HM44(loc, yaw, nod, roll, k); LH.o.matrix_world = M; bpy.context.view_layer.update(); LH.fall(T); LH.set(T=T, **{**dict(pup=.022), **kw}); LH.look(look if look is not None else tuple(seat('tell') + Vector((0, -1.2, -1.6)))) if 'tell' else None
        if not (kw.get('open', 0) > .04 or kw.get('part', 0) > .04): [setattr(z_, 'hide_render', True) for z_ in INM]
        kn = tuple(round(v / 3) for v in loc)                                                                                              # one neck for every place where it sits
        if kn not in LNK:
            a = Vector((loc.x, loc.y + .25, 2.2)); b = M @ Vector((0, .6, -3.6)); J = {n: (tuple(a.lerp(b, u) + Vector((0, .25 * math.sin(u * PI), 0))),) for n, u in (('spine01', -.15), ('neck01', .05), ('neck02', .30), ('neck03', .55), ('head', .80))}; LNK[kn] = LL.neck(J, np.array(M), LM, f'lidneck58_{len(LNK)}', r=.34); CAST['lid'].all.append(LNK[kn])
        for q_, o_ in LNK.items(): o_.hide_render = q_ != kn
        for h, q in zip(LHH, hands or (None, None)):
            if q is None: [setattr(o, 'hide_render', True) for o in h.all]
            else: h.aim(tuple(q[0]), k=q[4] if len(q) > 4 else .072, down=q[1], palm=q[2], pair=(3, 4), curl=q[3], thumb=(8, 10, 8), spread=(8, 2, -4, -10)); [setattr(z_, 'matrix_world', z_.matrix_world @ Matrix.Diagonal((.68, .92, .68, 1))) for z_ in h.nail]
if 'flesh' in CASTL:
    FM_ = FL.flesh_mat('flesh', s=1.0); FH = FL.Head(LV_, FM_); FH.em.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .14; _sh('flesh', 'curtain', 2.7, 1.9, 6); CAST['flesh'] = Who('flesh', list(FH.all))
    def flesh(T, look=None, loc=None, k=.285, yaw=None, nod=.05, roll=0.0, **kw): CAST['flesh'].show(True); loc = seat('flesh') if loc is None else loc; yaw = YAW['flesh'] if yaw is None else yaw; SHW['flesh'].location = (loc.x, loc.y + .6, 0); SHW['flesh'].rotation_euler = (0, 0, yaw); FH.o.matrix_world = HM44(loc, yaw, nod, roll, k); bpy.context.view_layer.update(); FH.set(T=T, **{**dict(pup=.045), **kw}); FH.look(look if look is not None else tuple(seat('tell') + Vector((0, -1.2, -1.6))))
if 'skull' in CASTL:
    import boneman as BM; NINE = BM.Nine(arms=0, crown=7, warts=0, neck=9, cages=0); _sh('skull', 'knit', 2.9, 1.5, 7); CAST['skull'] = Who('skull', list(NINE.all)); CROWN = [NINE.o[i] for c_ in NINE.cr for i in (lambda q: [j for v in (q['f'], q['h']) for j in (np.ravel(np.array(list(v.values()) if isinstance(v, dict) else v, dtype=object)).tolist())])(c_) if isinstance(i, (int, np.integer))]; print('crown', len(CROWN))
    def skull(T, loc=None, k=.82, yaw=None, nod=0.0, roll=0.0, jaw=4, eL=None, eR=None, jL=0.0, jR=0.0, **kw):
        CAST['skull'].show(True); loc = seat('skull') if loc is None else loc; yaw = YAW['skull'] if yaw is None else yaw; SHW['skull'].location = (loc.x, loc.y + .4, 0); SHW['skull'].rotation_euler = (0, 0, yaw); W = np.array(HM44(loc, yaw, nod, roll, k)); t_ = tuple(seat('tell') + Vector((0, -1.2, -1.6))); NINE.head(W, jaw=jaw, eL=eL or t_, eR=eR or t_, jL=jL, jR=jR, T=T, **{**dict(teeth=.0, crown=.55, wave=.5), **kw}); q = (W @ np.array((0, .5, -1.6, 1)))[:3]; NINE.neck([q, q + np.array((0, .3, -.5)), np.array((loc.x, loc.y + .5, 1.9))], 1.1 * k, 1.0 * k, T, rib=.4); NINE.draw()
if 'tall' in CASTL:
    _h = open('/home/claude/p54/head54.py').read(); _a = _h.index("TM = Monster(1.55)"); _b = _h.index("RG = TN.Rig()"); exec(compile(_h[_a:_b], 'tall', 'exec')); _sh('tall', 'sheet', 2.75, 1.35, 8, neck=.10); CAST['tall'] = Who('tall', [])
    PILW = D.objects.new('hugpillow', D.objects['bd_pillow'].data) if 'bd_pillow' in D.objects else None
# ---- two real eyes in the back of Mom's head
MOM_EYES = {'caucasian-female-old': .55, 'caucasian-female-young': .45, 'eyeL': .35, 'eyeR': .35, **FL.two('eye-scale-incr', .9), **FL.two('eye-height2-incr', .8), **FL.two('eye-bag-incr', .5)}
class BackEyes:
    """only the lids, the lashes and the eyes of a real head, set into her hair"""
    def __init__(s, lv=2, k=.168, at=(0, .635, .66)):
        import bmesh; old = FL.EYECOL[:], FL.flesh_shape; FL.EYECOL[:] = [('#a8794a', '#4a2c16'), .030]; FL.flesh_shape = lambda v, hang=0.0, sh=None: v.copy(); FL.hairs = TE_.nohair
        try: s.h = FL.Head(lv, FL.flesh_mat('momskin', a='#7d4a2c', b='#5c3420', pale='#8e5836', red='#7a3322', vein='#4a2a26', deep='#1d0a06', wet=.9), face=MOM_EYES, sh=(0, 0, 0), folds=.7, brow=.1, eyek=(1.05, 1.12, .0, 1.08), lash=(70, .46, .012), iris=.13, hairs_=(0, 1, 2, .01))
        finally: FL.EYECOL[:] = old[0]; FL.flesh_shape = old[1]; FL.hairs = TE_._hairs
        h = s.h; ex, ey, ez = (abs(float(h.eyes0[0][0])), float(h.eyes0[0][1]), float(h.eyes0[0][2])); V = h.V; r_ = np.hypot((np.abs(V[:, 0]) - ex) / 1.16, (V[:, 2] - ez - .08) / .86); h.V = (V + np.float32((0, 1, 0)) * (1.15 * TE_.S01((r_ - .55) / .42))[:, None]).astype(np.float32); bm = bmesh.new(); bm.from_mesh(h.o.data); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table(); f_ = [f for f in bm.faces if not (lambda c: ((abs(c.x) - ex) / 1.16) ** 2 + ((c.z - ez - .08) / .86) ** 2 < 1 and c.y < -1.0)(f.calc_center_median())]; bmesh.ops.delete(bm, geom=f_, context='FACES_ONLY'); bm.to_mesh(h.o.data); bm.free()
        s.show_ = [h.o, *h.eyes, h.lash]; [setattr(o, 'hide_render', o not in s.show_) for o in h.all]; s.r = empty('backeyes', (0, -900, 0)); h.o.parent = s.r; h.o.location = (0, -ey, -ez); s.k, s.at, s.ex = k, at, ex; s.on = True; print('back eyes', ex, ey, ez, len(h.o.data.polygons), flush=True)
    def set(s, T, open_=0.0, out=1.0, look=None, pup=.03):
        """open_ 0 = shut; out 0 = still inside the hair"""
        if not s.on: [setattr(o, 'hide_render', False) for o in s.show_]; s.on = True
        M = MO.neck.matrix_world @ Matrix.Translation((s.at[0], s.at[1] - .30 * (1 - out), s.at[2])) @ Matrix.Rotation(PI, 4, 'Z') @ Matrix.Diagonal((s.k, s.k, s.k, 1)); s.r.parent = None; s.r.matrix_world = M; bpy.context.view_layer.update(); s.h.set(T=T, shutL=1 - open_, shutR=1 - open_, wide=.9 * max(0, open_ - .2), pup=pup); s.h.look(look)
    def hide(s): [setattr(o, 'hide_render', True) for o in s.show_]; s.on = False
if 'eyes' in CASTL: BEY = BackEyes(max(2, LV_)); PARK.append(BEY.hide)
def glow(e=.10):
    """how much the eyes shine in the dark"""
    if 'tell' in CASTL: TEL.i.em.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = e
    if 'many' in CASTL: MNY.glow(e * (1 if e < .2 else 4.0))
    if 'lid' in CASTL: LH.em.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = e * 1.2
    if 'flesh' in CASTL: FH.em.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = e * 1.4
    if 'skull' in CASTL: NINE.eye.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = e * 1.1
# ---- the small dark gap under his real bed, full of eyes
import boneman as BM_
def _row():
    rr = np.random.default_rng(4); bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, radius=1); b = bpy.context.object; me0 = b.data; D.objects.remove(b); R_ = []; em = lambda n, c, i, g: BM_.eye_mat('row_' + n, c, i, g); M_ = dict(kid=em('kid', '#ffffff', '#15100c', .22), many=em('many', '#dfe6c2', '#6f8f5c', .22), lid=em('lid', '#f4ead8', '#9db6bd', .22), bone=em('bone', '#f2f4f2', '#6fa4c4', .22), flesh=em('flesh', '#efe2c8', '#5d86b4', .22), tell=em('tell', '#f2e6b8', '#7ea3b4', .22), tall=em('tall', '#050505', '#ffffff', 1.2))
    L_ = [('kid', 1.52, .25, .165), ('kid', 1.95, .25, .165), ('lid', 2.42, .27, .155), ('lid', 2.82, .25, .165), ('bone', 3.22, .30, .10), ('bone', 3.46, .30, .10), ('bone', 3.76, .25, .10), ('bone', 4.00, .25, .10), ('tell', 4.34, .22, .075), ('tell', 4.52, .22, .075), ('flesh', 4.90, .28, .10), ('flesh', 5.45, .28, .10)] + [('many', .02 + .135 * i + rr.uniform(-.02, .02), (.15, .33, .23)[i % 3] + rr.uniform(-.02, .02), rr.uniform(.062, .092)) for i in range(9)]
    for i, (k, y, z, r) in enumerate(L_): me = me0.copy(); me.materials.clear(); me.materials.append(M_[k]); y += .58; [setattr(q, 'use_smooth', True) for q in me.polygons]; o = D.objects.new(f'row{i}', me); SC.collection.objects.link(o); o.location = (0, -900, 0); o.visible_shadow = False; R_.append((o, k, y, z, r))
    return R_
EROW = _row(); PARK.append(lambda: [setattr(o, 'location', (0, -900, 0)) for o, *_ in EROW])
RUGS = [o for o in D.objects if o.name.startswith(('bd_rug', 'rug', 'bd_print', 'bd_mud', 'print'))]; PARK.append(lambda: [setattr(o, 'hide_render', False) for o in RUGS]); print('rug', len(RUGS))
def eyerow(T, look, shut=lambda y: 0.0):
    for i, (o, k, y, z, r) in enumerate(EROW): bl = max(shut(y), 1.0 if (T * .9 + i * .37) % 2.3 < .09 and k != 'lid' else 0.0); p = (-1.40 + .05 * (k == 'many'), y, z + .006 * math.sin(T * 9 + i)); m = Matrix(BM_.look(p, look).tolist()); o.matrix_world = m @ Matrix.Diagonal((r, r, r * (1 - .985 * bl), 1)); o.hide_render = bl > .93
def hide_all():
    for k, c in CAST.items(): c.show(False); c.on = None; SHW[k].location = (0, -900, 0); SHW[k].scale = (1, 1, 1)
    glow(.10)
    if 'tell' in CASTL: show_torch(False); [setattr(o, 'hide_render', True) for o in TEL.hall]
    if 'many' in CASTL: MNY.park()
    if 'lid' in CASTL: [setattr(o, 'hide_render', True) for h in LHH for o in h.all]
    if 'tall' in CASTL: TM.show(()); arms_free(); mouth(0)
PARK.append(hide_all); print('cast', CASTL, round(time.time() - t0, 1), flush=True)
if os.environ.get('DBG'): hide_all(); tell(0.0); print('DBG hands', [tuple(round(v, 2) for v in o.matrix_world.translation) for o in TEL.hall], [o.hide_render for o in TEL.hall][:4], 'lip', [tuple(round(v, 2) for v in (TEL.h.o.matrix_world @ TEL.h.o.data.vertices[int(TEL.h.L[i])].co)) for i in (0, 22, -1)])
if os.environ.get('NOSSS'):
    for m_ in D.materials:
        if m_.use_nodes and 'Principled BSDF' in m_.node_tree.nodes and (m_.name.startswith(('teller', 'flesh', 'lid', 'many', 'momskin')) or 'skin' in m_.name):
            i_ = m_.node_tree.nodes['Principled BSDF'].inputs; w_ = i_['Subsurface Weight'].default_value
            if w_ > 0 or i_['Subsurface Weight'].is_linked: print('sss', m_.name, round(w_, 2)); [m_.node_tree.links.remove(l) for l in list(i_['Subsurface Weight'].links)]; i_['Subsurface Weight'].default_value = 0
def cheap():
    """light that bounces sees only the plain colour of a thing, not every pore (Cycles skips the rest)"""
    n_ = 0
    for m_ in D.materials:
        if not m_.use_nodes or m_.get('cheap'): continue
        nt = m_.node_tree; out = next((n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL' and n.is_active_output), None); tex = sum(n.type.startswith('TEX_') or n.type in ('BUMP', 'DISPLACEMENT') for n in nt.nodes)
        if out is None or not out.inputs['Surface'].is_linked or tex < 2: continue
        src = out.inputs['Surface'].links[0].from_socket; pb = nt.nodes.get('Principled BSDF')
        if pb is None or src.node != pb or pb.inputs['Alpha'].is_linked or pb.inputs['Transmission Weight'].default_value > 0: continue
        col = CHEAP.get(m_.name.split('.')[0]) or tuple(m_.diffuse_color)[:3]; df = nt.nodes.new('ShaderNodeBsdfDiffuse'); mx = nt.nodes.new('ShaderNodeMixShader'); lp = nt.nodes.new('ShaderNodeLightPath'); c_ = pb.inputs['Base Color']
        img = next((n for n in nt.nodes if n.type == 'TEX_IMAGE'), None)
        if img is not None: nt.links.new(img.outputs['Color'], df.inputs['Color'])
        else: df.inputs['Color'].default_value = (*(col if col else (.3, .3, .3)), 1)
        nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); nt.links.new(df.outputs[0], mx.inputs[1]); nt.links.new(src, mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs['Surface']); m_['cheap'] = 1; n_ += 1; print('cheap:', m_.name, tex, 'image' if img is not None else [round(q, 2) for q in (col or (9, 9, 9))])
    print('cheap', n_)
_l = lambda h: tuple(((int(h[i:i + 2], 16) / 255) ** 2.2) for i in (1, 3, 5))
CHEAP = dict(teller=_l('#b89f8a'), teller_in=_l('#c9b3aa'), flesh=_l('#b8887a'), momskin=_l('#6d4028'), bone=_l('#b8a684'), bigbone=_l('#b8a684'), lidskin=_l('#7d6656'), manyskin=_l('#b3ac98'), giantnail=_l('#6a5636'), flesh_tooth=_l('#b8a05a'), robe=_l('#f080a4'), robe_belt=_l('#c85880'), robe_trim=_l('#f0e4d8'), slip_fur=_l('#f098bc'), pom=_l('#eeeeee'), lining=_l('#3a3f55'), w_yl=_l('#d99a1e'))
