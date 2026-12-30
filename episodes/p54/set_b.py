# ---- set B: the living room years ago, and the garden in the snow behind its window
if SET == 'B':
    import bedroom as B; from bedroom import Kit, T as TT, cbox, on_, rbox as brbox, ball, tube, wm
    BB = LI.Baby(); MO = make_mom(); F3.upgrade(MO); DA = make_dad(); F3.upgrade(DA); HC = LI.highchair(); CK = LI.Cake(); CU = LI.Cupcake(); CT = LI.coffeetable(); HB_ = Hat('#ff7ab8', '#fff3df', 6, .40, .86)
    # the outside: brick wall round the window, snow, dark pines, a fence
    BR = D.materials.new('brick'); BR.use_nodes = True; nt_ = BR.node_tree; b_ = nt_.nodes['Principled BSDF']; tx_ = nt_.nodes.new('ShaderNodeTexBrick'); tx_.inputs['Color1'].default_value = (*lin('#7d4636'), 1); tx_.inputs['Color2'].default_value = (*lin('#94523d'), 1); tx_.inputs['Mortar'].default_value = (*lin('#5d4a48'), 1); tx_.inputs['Scale'].default_value = 1.0; tx_.inputs['Mortar Size'].default_value = .035; tx_.inputs['Brick Width'].default_value = 1.05; tx_.inputs['Row Height'].default_value = .40; co_ = nt_.nodes.new('ShaderNodeTexCoord'); mp_ = nt_.nodes.new('ShaderNodeMapping'); mp_.inputs['Rotation'].default_value = (PI / 2, 0, PI / 2); nt_.links.new(co_.outputs['Object'], mp_.inputs['Vector']); nt_.links.new(mp_.outputs['Vector'], tx_.inputs['Vector']); nt_.links.new(tx_.outputs['Color'], b_.inputs['Base Color']); b_.inputs['Roughness'].default_value = .85
    OUT_ = empty('outside'); SNOWM = mat('#eaf2ff', .75); WHT = mat('#f7f3ea', .5); GLOWN = mat('#ffd38a', .5, emit=1.2)
    for y0, y1, z0, z1 in ((-14, .42, -3, 15), (4.58, 20, -3, 15), (.42, 4.58, -3, 3.52), (.42, 4.58, 8.48, 15)): rbox('o_wall', .18, (y1 - y0) / 2, z0, z1, .01, BR, OUT_, loc=(8.74, (y0 + y1) / 2, 0), e=30, ink=0)
    for a in ((8.98, .30, 3.34, 8.66, .14, .12), (8.98, 4.70, 3.34, 8.66, .14, .12)): rbox('o_fr', a[4], a[5], a[2], a[3], .03, WHT, OUT_, loc=(a[0], a[1], 0), e=14, ink=.014)
    for z in (3.40, 8.60): rbox('o_fr2', .20, 2.42, z - .13, z + .13, .04, WHT, OUT_, loc=(9.02, 2.5, 0), e=14, ink=.014)
    def lump(name, x, y, z, a, b, h, seed=1, m=SNOWM):
        r = np.random.default_rng(seed); ph = r.random(8) * 6.28; n = 34; k = 12; V = []
        for j in range(k):
            q = j / (k - 1) * PI / 2
            for i in range(n): t = 2 * PI * i / n; w = 1 + .07 * math.sin(3 * t + ph[0]) + .05 * math.sin(5 * t + ph[1]) + .03 * math.sin(9 * t + ph[2]); se = lambda c: abs(c) ** .6 * (1 if c > 0 else -1); V.append((a * w * se(math.cos(t)) * math.cos(q) ** .55, b * w * se(math.sin(t)) * math.cos(q) ** .55, h * math.sin(q) ** .8 * (1 + .10 * math.sin(2 * t + ph[3]))))
        F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(k - 1) for i in range(n)]; me = D.meshes.new(name); me.from_pydata(V, [], F); [setattr(p, 'use_smooth', True) for p in me.polygons]; me.materials.append(m); o = D.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.parent = OUT_; o.location = (x, y, z); return o
    lump('sill', 9.06, 2.5, 3.50, .24, 2.35, .30, 3); lump('drift', 9.6, 2.5, -1.2, 1.4, 9, 1.0, 4); lump('drift', 9.3, -4.6, -1.2, 1.7, 4, 1.9, 5); lump('drift', 9.4, 9.6, -1.2, 1.8, 4, 2.2, 6)
    n_ = 60; X_, Y_ = np.meshgrid(np.linspace(8.6, 80, n_), np.linspace(-45, 50, n_), indexing='ij'); Z_ = -1.2 + .30 * np.sin(X_ * .35 + 1) * np.cos(Y_ * .27) + .10 * np.sin(X_ * .9 + Y_ * .7) + np.clip((X_ - 26) / 50, 0, 1) ** 1.5 * 9; me_ = D.meshes.new('garden'); me_.from_pydata(np.stack([X_, Y_, Z_], -1).reshape(-1, 3).tolist(), [], [(i * n_ + j, (i + 1) * n_ + j, (i + 1) * n_ + j + 1, i * n_ + j + 1) for i in range(n_ - 1) for j in range(n_ - 1)]); [setattr(p, 'use_smooth', True) for p in me_.polygons]; me_.materials.append(SNOWM); o_ = D.objects.new('garden', me_); bpy.context.scene.collection.objects.link(o_); o_.parent = OUT_
    gz = lambda x, y: -1.2 + .30 * math.sin(x * .35 + 1) * math.cos(y * .27) + .10 * math.sin(x * .9 + y * .7) + clamp((x - 26) / 50) ** 1.5 * 9
    PINE, r_ = mat('#1f4a3c', .8), random.Random(6)
    for i in range(26):
        x, y = r_.uniform(22, 60), r_.uniform(-36, 42); k = r_.uniform(.8, 1.7)
        for j, (rr, z0, z1) in enumerate(((2.3, 1.2, 4.2), (1.8, 3.2, 6.0), (1.2, 5.0, 8.0))): o = LI.lathe('pine', [(rr * k, z0 * k), (0, z1 * k)], PINE, OUT_, n=11, ink=0, loc=(x, y, gz(x, y))); o = LI.lathe('pines', [(rr * .80 * k, (z0 + (z1 - z0) * .24) * k), (rr * .55 * k, (z0 + (z1 - z0) * .47) * k), (0, z1 * k + .10)], SNOWM, OUT_, n=11, ink=0, loc=(x, y, gz(x, y)))
    for i in range(15): y = -14 + i * 2.6; rbox('fence', .10, .32, -.6, 2.0, .05, WHT, OUT_, loc=(19, y, gz(19, y)), e=10, ink=.02); lump('fcap', 19, y, gz(19, y) + 1.96, .20, .40, .22, 20 + i)
    for z in (.6, 1.4): rbox('fence2', .06, 19, z - .12, z + .12, .03, WHT, OUT_, loc=(19.1, 4, gz(19, 4)), e=10, ink=.02)
    # birthday things: a table with a cloth, bunting, balloons
    BT_ = empty('btable', (0, -900, 0)); CLO = cloth('#58c2f0', 'tcloth', hex2='#fff3df', pattern='dots', folds=.3); rbox('bt', .95, 1.75, 2.02, 2.14, .05, CLO, BT_, e=16, ink=.016); rbox('bt2', .97, 1.77, 1.20, 2.03, .05, CLO, BT_, e=16, ink=.016)
    for sx in (-1, 1):
        for sy in (-1, 1): rbox('btl', .09, .09, 0, 1.3, .03, mat('#8a5a34', .4), BT_, loc=(sx * .8, sy * 1.55, 0), e=8, ink=.012)
    BUN = empty('bunting'); r_ = random.Random(3)
    for i in range(12): u = i / 11; y = 6.6 - 8.4 * u; z = 9.55 - .75 * math.sin(PI * u * 2) ** 2; o = TF.plate('bun', [(-.30, .30), (.30, .30), (0, -.42)], 0, mat(('#ff4d5e', '#ffd23a', '#58c2f0', '#7ad07a', '#ff8fb8')[i % 5], .6), BUN, ink=.010, th=.03); o.location = (7.35, y, z); o.rotation_euler = (0, 0, PI / 2 * -1)
    TF.tube('bunl', [(7.38, 6.6 - 8.4 * i / 24, 9.85 - .75 * math.sin(PI * i / 12) ** 2) for i in range(25)], .025, mat('#fff3df', .6), BUN, ink=0)
    BAL = []
    for (y, z, c, k) in ((5.3, 8.0, '#ff4d5e', 1.0), (6.1, 7.0, '#ffd23a', .9), (-.9, 7.9, '#58c26a', .95), (-1.6, 6.9, '#b06be0', .9)): e_ = empty('bal', (6.6, y, z), BUN); o = obj('balo', sphere_mesh(.72 * k, 28), (0, 0, 0), (0, 0, 0), e_, mat(c, .22, spec=.6), scale=(1, 1, 1.18)); add_ink(o, .014); TF.tube('bals', [(0, 0, -.85 * k), (.06, .05, -1.8), (-.05, 0, -3.0), (0, 0, -5.5)], .018, mat('#fff3df', .6), e_, ink=0); BAL.append(e_)
    WINL = light('AREA', (8.40, 2.5, 6.0), 0, (1.0, .70, .38), 3.6, name='win_l'); WINL.rotation_euler = (0, -PI / 2, 0); WINL.visible_camera = False                                    # the warm light that falls out of the window
    MOONL = light('AREA', (24, 16, 20), 0, (.55, .70, 1.0), 9.0, name='moon_o'); MOONL.visible_camera = False; MOONL.rotation_euler = (Vector((9, 2, 4)) - Vector((24, 16, 20))).to_track_quat('-Z', 'Y').to_euler()
    HE = {k: (H[k], H[k].data.energy) for k in ('moon', 'fill', 'lamp', 'hall', 'floorlamp')}; SOFA_ = [o for o in D.objects if o.name.split('.')[0] in ('sofa', 'cushion0', 'cushion1', 'cushion2', 'floorlamp', 'plant', 'rug', 'stand', 'vase', 'flowers')]
    RG.only(list(BB.k.root.children_recursive) + list(MO.root.children_recursive) + list(DA.root.children_recursive) + TM.all + HANDS + [n.o for n in ND])
    AWAY_ = [o for o in D.objects if any(k in o.name for k in ('floorlamp', 'plant', 'vase', 'flower', 'stand')) and o.type == 'MESH']; print('away', [o.name for o in AWAY_])
    def mood(day=1.0, **kw): [setattr(o.data, 'energy', e * kw.get(k, day)) for k, (o, e) in HE.items()]
    def park():
        for ch in (BB.k, MO, DA): ch.root.location = (0, -900, 0); ch.free()
        TM.park(); RG.off(); [o.__setattr__('location', (0, -900, 0)) for o in HANDS + [HC, CT, BT_]]; CK.at((0, -900, 0)); CU.park(); [h.park() for h in list(HT.values()) + [HB_]]; arms_free(); BUN.location = (0, -900, 0); OUT_.location = (0, 0, 0); mood(1.0); WINL.data.energy = MOONL.data.energy = FACEL.data.energy = WARM.data.energy = EYE.data.energy = 0; [setattr(o, 'hide_render', False) for o in AWAY_]; TRK.clear(); CK.flame(0, 0); CU.flame(0, 0)
    UEY = [obj('uey', sphere_mesh(.135, 20), (0, -900, 0), (0, 0, 0), None, mat('#fff8e0', .3, emit=.9)) for _ in 'LR']; UEP = [obj('uep', sphere_mesh(.058, 14), (0, -900, 0), (0, 0, 0), None, mat('#15101c', .3)) for _ in 'LR']
    BENCH = empty('bench', (0, -900, 0)); rbox('bn', .72, 1.55, 2.14, 2.36, .06, mat('#c98a4e', .45), BENCH, e=12, ink=.016); rbox('bn2', .62, 1.40, 0, 2.14, .05, mat('#a86d3a', .5), BENCH, e=12, ink=.014)
    _park = park
    def park(): _park(); [setattr(o, 'location', (0, -900, 0)) for o in UEY + UEP + [BENCH]]
