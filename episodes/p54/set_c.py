# ---- set C: the town, one rainy morning and one sunny afternoon
if SET == 'C':
    import machine as MC, townprops as TP; from bedroom import T as TT
    TP.mats(H) if hasattr(TP, 'mats') else None; BT.MOODS['rain'] = (('#b3c1cc', '#8fa2b5', '#6a7f97'), .85, (.84, .90, 1.0), 1.25, (58, -30))
    KS = NK.make_kid(1, 'ks', .60); KS.spec['head'] = 1.42; BAG = LI.schoolbag(KS); UM = MC.Umbrella(); PV = TP.PAVE; BIKE = TP.bicycle(H, 0, -900, 0, 0, 0.0, 'teal'); PIG = TP.pigeon(H, 0, -900, 0)
    BIKE.rotation_mode = 'XYZ'; PIG.rotation_mode = 'XYZ'; PUD = [TP.puddle(H, x, y, rz, z, sd, k) for x, y, rz, z, sd, k in ((5.0, 69.5, .3, .02, 1, 1.5), (7.9, 66.6, 1.1, PV + .015, 2, .8), (9.9, 73.5, .2, PV + .015, 3, 1.0), (2.6, 76, .8, .02, 4, 1.9), (6.0, 80.5, 0, .02, 5, 1.7))]; PZ = [o.location.z for o in PUD]
    SIGN = empty('busstop', (0, -900, 0)); rbox('bs_p', .07, .07, 0, 5.2, .03, mat('#8d93a3', .35, metal=.6), SIGN, e=6, ink=.012); rbox('bs_s', .62, .07, 3.9, 5.1, .08, mat('#2f7fd0', .4), SIGN, e=8, ink=.016); studio.text('bs_t', 'BUS', (0, -.085, 4.5), .55, mat('#ffffff', .4), SIGN, extrude=.02)
    GR = [m_ for m_ in D.materials if any(k in m_.name.lower() for k in ('road', 'asphalt', 'pave', 'cobble', 'slab'))]; print('ground', [m_.name for m_ in GR], 'PAVE', PV); RGH = {}
    def wet(on):
        for m_ in GR:
            b_ = next((n for n in m_.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None) if m_.use_nodes else None
            if b_ is None: continue
            q = b_.inputs['Roughness']; RGH.setdefault(m_.name, (q.default_value, [(l.from_socket, l.to_socket) for l in q.links]))
            if on: [m_.node_tree.links.remove(l) for l in list(q.links)]; q.default_value = .22
            else: q.default_value = RGH[m_.name][0]; [m_.node_tree.links.new(a, b) for a, b in RGH[m_.name][1]]
    CLD = [o for o in D.objects if 'cloud' in o.name.lower()]; print('clouds', len(CLD))
    RG.only(list(KS.root.children_recursive) + TM.all + HANDS + [n.o for n in ND] + [BIKE])
    def park():
        KS.root.location = (0, -900, 0); KS.free(); TM.park(); arms_free(); RG.off(); UM.park(); BIKE.location = PIG.location = SIGN.location = (0, -900, 0); FACEL.data.energy = WARM.data.energy = 0; TRK.clear(); [setattr(o, 'location', (o.location.x, o.location.y, -50)) for o in PUD]; [setattr(o, 'hide_render', False) for o in BAG.children_recursive]
    def legs(T, f=13.0, a=52, lift=1.0):
        """he runs"""
        X = (1, 0, 0)
        for sd, ph in (('L', 0), ('R', PI)): q = math.sin(T * f + ph); TM.rot('thigh.' + sd, (X, -a * q - 14)); TM.rot('shin.' + sd, (X, 46 + 40 * math.cos(T * f + ph)))
