
def scooter():
    root = empty("scooter"); red = mat("scr", (0.9, 0.12, 0.1), 0.3); wh = mat("scw", (0.95, 0.95, 0.95), 0.4); tire = mat("tire", (0.03, 0.03, 0.03), 0.8)
    for x in (-0.75, 0.8):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.26, minor_radius=0.09, location=(0, 0, 0)); w = bpy.context.object; w.data.materials.append(tire); w.parent = root; w.location = (x, 0, 0.32); w.rotation_euler = (R(90), 0, 0)
    rbox("scbody", (1.4, 0.55, 0.35), (-0.1, 0, 0.55), red, 0.12, root); rbox("scshield", (0.2, 0.6, 0.9), (0.65, 0, 0.95), red, 0.08, root)
    rbox("scseat", (0.7, 0.45, 0.14), (-0.35, 0, 0.82), mat("scseatm", (0.1, 0.1, 0.1), 0.5), 0.05, root); cube("scbar", (0.08, 0.9, 0.06), (0.72, 0, 1.45), mat("barm", (0.7, 0.7, 0.75), 0.3), root)
    cube("schl", (0.06, 0.25, 0.18), (0.76, 0, 1.25), emis("headl", (1, 0.95, 0.8), 3.0), root)
    rbox("scbox", (0.75, 0.75, 0.65), (-0.95, 0, 1.25), red, 0.06, root); text3d("PIZZA", (-1.33, 0, 1.3), 0.17, wh, rot=(R(90), 0, R(-90)))
    return root

def pizza_box():
    root = empty("pbox"); rbox("pbx", (0.9, 0.9, 0.12), (0, 0, 0), mat("pbxm", (0.95, 0.92, 0.85), 0.6), 0.02, root)
    rbox("pbxlogo", (0.5, 0.02, 0.06), (0, -0.46, 0), mat("pbxl", (0.85, 0.1, 0.1), 0.5), 0.01, root); return root

def pizza():
    root = empty("pizza"); cyl("pz", 0.42, 0.06, (0, 0, 0), mat("pzc", (0.95, 0.75, 0.35), 0.6), root, v=24); cyl("pzs", 0.37, 0.065, (0, 0, 0.005), mat("pzsauce", (0.95, 0.85, 0.4), 0.6), root, v=24)
    pin = mat("pine", (1, 0.9, 0.2), 0.5); ham = mat("ham", (0.95, 0.5, 0.5), 0.6)
    for k in range(10): a = k*2.4; r_ = 0.1+0.24*((k*37) % 10)/10; cube("pchunk", (0.08, 0.08, 0.05), (r_*math.cos(a), r_*math.sin(a), 0.05), pin if k % 2 else ham, root)
    return root

def pizza_cap(name):
    root = empty(name); red = mat("capred", (0.9, 0.12, 0.1), 0.5)
    sph(name+"c", (0, 0, 0.12), (0.42, 0.4, 0.2), red, root, 16); cube(name+"b", (0.5, 0.35, 0.04), (0, -0.4, 0.02), red, root, (R(-8), 0, 0))
    cube(name+"l", (0.2, 0.02, 0.12), (0, -0.38, 0.18), mat("caplogo", (1, 1, 1), 0.5), root); return root

def gator():
    root = empty("gator"); g = mat("gatg", (0.2, 0.36, 0.15), 0.6); g2 = mat("gatg2", (0.15, 0.27, 0.1), 0.6); belly = mat("gatb", (0.7, 0.72, 0.45), 0.6); wh = mat("gatw", (0.97, 0.97, 0.95), 0.4)
    P = {"root": root, "legs": [], "tail": []}
    body = empty("gbody", (0, 0, 0.55), root); P["body"] = body
    rbox("gb", (1.2, 2.6, 0.7), (0, 0, 0), g, 0.18, body); rbox("gbelly", (1.0, 2.4, 0.2), (0, 0, -0.28), belly, 0.06, body)
    for k in range(6): cube("gscute", (0.16, 0.25, 0.14), (((k % 2)*2-1)*0.25, -1.0+k*0.4, 0.4), g2, body)
    head = empty("ghead", (0, -1.3, 0.1), body); P["head"] = head
    rbox("gskull", (0.9, 0.7, 0.45), (0, -0.3, 0.05), g, 0.12, head); rbox("gsnout", (0.6, 1.2, 0.25), (0, -1.15, 0.0), g, 0.08, head)
    jaw = empty("gjaw", (0, -0.4, -0.15), head); P["jaw"] = jaw; rbox("gj", (0.58, 1.25, 0.16), (0, -0.75, -0.05), belly, 0.05, jaw)
    for s in (-1, 1):
        for k in range(6): cone("gtooth", 0.035, 0.12, (s*0.26, -1.6+k*0.18, -0.13), wh, head, (R(180), 0, 0)); cone("gtoothb", 0.035, 0.12, (s*0.25, -1.5+k*0.18, -0.08), wh, jaw, (0, 0, 0))
        sph("geye", (s*0.28, -0.35, 0.32), (0.14, 0.14, 0.12), mat("geyem", (1, 0.85, 0.2), 0.3), head, 10); cube("gpupil", (0.03, 0.02, 0.14), (s*0.3, -0.48, 0.33), mat("gpup", (0.02, 0.02, 0.02), 0.3), head)
    t_ = body
    for k in range(4):
        seg = empty("gtail", (0, 1.3 if k == 0 else 0.75, 0), t_); rbox("gt", (0.8-0.17*k, 0.85, 0.5-0.08*k), (0, 0.4, 0), g, 0.1, seg); P["tail"].append(seg); t_ = seg
    for sx in (-1, 1):
        for sy in (-0.8, 0.8):
            lg = empty("gleg", (sx*0.62, sy, -0.15), body); rbox("gl", (0.28, 0.32, 0.5), (sx*0.1, 0, -0.2), g, 0.08, lg); P["legs"].append(lg)
    return P

def main():
    from bpy_extras.object_utils import world_to_camera_view
    mode = ARGS[0]; sc = setup(50 if mode == "stills" else 100)
    sun = bpy.data.objects["sun"]; sun.data.energy = 2.6; sun.data.color = (1.0, 0.78, 0.55); sun.rotation_euler = (R(68), R(8), R(-60))
    nt = sc.world.node_tree; rmp = [n for n in nt.nodes if n.type == "VALTORGB"][0]; bg = [n for n in nt.nodes if n.type == "BACKGROUND"][0]
    rmp.color_ramp.elements[0].color = (1.0, 0.55, 0.38, 1); rmp.color_ramp.elements[1].color = (0.32, 0.25, 0.62, 1); bg.inputs[1].default_value = 1.0
    hitpalm, redlamp = build()
    # pizza stand in front of the shop + villa front door
    SHOPC = Vector((-20.0, 6.6, 0))
    box("stand", (SHOPC.x-2.4, SHOPC.y-0.5, 0.15), (SHOPC.x+2.4, SHOPC.y+0.3, 1.2), mat("standm", (0.85, 0.12, 0.1), 0.5)); box("standtop", (SHOPC.x-2.5, SHOPC.y-0.6, 1.2), (SHOPC.x+2.5, SHOPC.y+0.4, 1.28), mat("standt", (0.95, 0.95, 0.95), 0.4))
    for k in range(6): cube("sawn", (0.85, 1.8, 0.1), (SHOPC.x-2.1+k*0.85, SHOPC.y+0.4, 3.3), mat("sawn"+str(k % 2), (0.85, 0.1, 0.1) if k % 2 == 0 else (0.97, 0.97, 0.97), 0.6), None, (R(-15), 0, 0))
    for k in range(4): pb = pizza_box(); pb.location = (SHOPC.x+1.2, SHOPC.y-0.1, 1.34+k*0.13)
    DOOR = POOL+Vector((0, -8.95, 0)); door = box("vdoor", (DOOR.x-0.9, DOOR.y, DECK_Z), (DOOR.x+0.9, DOOR.y+0.08, DECK_Z+2.6), mat("vdoorm", (0.55, 0.35, 0.2), 0.6))
    P = Char("pro", (0.62, 0.64, 0.68), (0.06, 0.06, 0.08), (0.08, 0.08, 0.1), "pro")
    N = Char("noob", (1.0, 0.78, 0.05), (0.1, 0.45, 1.0), (0.2, 0.72, 0.25), "noob")
    cops = [car(f"cop{i}", (0.04, 0.04, 0.05), True) for i in range(3)]
    H, rotor, hsp, hsl = heli()
    CA, carms, phone = npc_cashier(); CA.location = DOOR+Vector((0.0, 0.7, DECK_Z)); CA.rotation_euler = (0, 0, R(180))
    sco = scooter(); G = gator(); pz = pizza(); pzb = pizza_box(); capP = pizza_cap("capP"); capG = pizza_cap("capG"); capN = pizza_cap("capN")
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24
    PRO_SHOP = SHOPC+Vector((2.6, -2.6, 0.15)); SCO0 = SHOPC+Vector((4.6, -2.8, 0.15)); LANE2 = 1.8; LANDP = DOOR+Vector((3.0, 3.6, DECK_Z))
    T_RAMP = JUMP; RAMPTOP = Vector((RAMPX+5, LANE, 1.7))
    def scopath(tt):
        if tt < GO: return SCO0.copy(), 90.0, 0.0
        if tt < GO+0.7: u = (tt-GO)/0.7; p = SCO0.lerp(Vector((SCO0.x+8, LANE, 0)), ease(u)); return p, lerp(90, 90+25, math.sin(math.pi*u)), 0.0
        if tt < T_RAMP:
            u = (tt-GO-0.7)/(T_RAMP-GO-0.7); x = lerp(SCO0.x+8, RAMPX+5, u); z = 1.7*clamp((x-RAMPX+1)/6); return Vector((x, LANE, z)), 90.0, -16*clamp((x-RAMPX+1)/6)
        if tt < LAND: u = (tt-T_RAMP)/(LAND-T_RAMP); p = RAMPTOP.lerp(LANDP, u); p.z = lerp(RAMPTOP.z, LANDP.z, u)+7.0*math.sin(math.pi*u); return p, yaw_to(RAMPTOP, LANDP), lerp(-20, 15, u)
        return LANDP.copy(), yaw_to(RAMPTOP, LANDP), 0.0
    def frame(t):
        tt = t if t >= COLD else JUMP+0.25+0.45*(t/COLD); hook = t < COLD
        sp, sy, spitch = scopath(tt)
        sco.location = sp; sco.rotation_euler = (0, R(spitch), R(sy-90)); bpy.context.view_layer.update()
        seat = sco.matrix_world @ Vector((-0.3, 0, 0.6))
        # ---- PRO ----
        if tt < GO:
            yaw = yaw_to(PRO_SHOP, Vector((-17.5, -6.0, 0))); aR = (-150+wob(tt, 5, 10), 0, 30) if T[1] <= tt < STARS else (-60, 0, 10)
            if tt >= STARS: aR = (-170, 0, 40); aL = (-170, 0, -40)
            else: aL = (-60, 0, -10)
            P.pose(tuple(PRO_SHOP), yaw, armL=aL, armR=aR); P.set_expr("happy" if tt < STARS else "shock")
        elif tt < LAND+0.25:
            yawc = math.degrees(sco.rotation_euler.z)+90
            P.pose((seat.x, seat.y, 0), yawc, armL=(-80, 0, -10), armR=(-80, 0, 10), legL=-80, legR=-80); P.root.location = seat-Vector((0, 0, 0.6)); P.root.rotation_euler = (0, R(spitch), R(yawc)); P.set_expr("shock" if tt < T[2]+D[2] or tt > JUMP else "angry")
        elif tt < SHOP:
            pp = DOOR+Vector((-0.9, 2.6, DECK_Z)); yaw = yaw_to(pp, DOOR+Vector((0, 0.7, 0))); ex = "smug"; aL, aR = (-80, 0, -10), (-80, 0, 10)
            if T[4] <= tt < CHOMP: ex = "angry"; aR = (-140, 0, 20)
            if tt >= CHOMP: ex = "shock"; aL, aR = (-170, 0, -40), (-170, 0, 40)
            P.pose(tuple(pp), yaw, armL=aL, armR=aR); P.set_expr(ex)
        else:  # fired: slumped in front of the stand
            pp = SHOPC+Vector((-1.7, -2.6, 0.15)); P.pose(tuple(pp), yaw_to(pp, Vector((SHOPC.x+0.2, SHOPC.y-9.4, 0)))-15, armL=(-5, 0, -4), armR=(-5, 0, 4), lean=12); P.set_expr("sad")
        # ---- NOOB: boss behind the stand ----
        np_ = SHOPC+Vector((-0.9, 0.9, 0.15)); N.pose(tuple(np_), yaw_to(np_, Vector((-19, -6, 0))) if tt < SHOP else yaw_to(np_, SHOPC+Vector((-1.7, -2.6, 0))), armL=(-20, 0, -10), armR=(-20 if tt < T[5] else -100, 0, 10)); N.set_expr("smug" if tt >= SHOP else "happy")
        f = min(int(t*FPS), len(AMP["noob"])-1); N.mouth(AMP["noob"][f], (t % 3.2) < 0.08); P.mouth(AMP["pro"][f])
        # ---- cashier ----
        film = tt >= LAND+0.3; CA.location = DOOR+Vector((0.0, 0.9 if film else -0.6, DECK_Z)); carms[1].rotation_euler = (R(-95 if film else -10), 0, R(25)); door.rotation_euler = (0, 0, 0); door.hide_render = film
        # ---- cops, heli ----
        for i, (cr, lb) in enumerate(cops):
            on = tt >= STARS+0.3 and not (SHOP <= tt); set_vis(every(cr), on)
            if on:
                d = 0.7*(i+1); p, yw, _ = scopath(min(tt-d, JUMP-0.2)); p = Vector((p.x-4.5, LANE+(2.4 if i % 2 else -0.4), 0)) if tt-d < JUMP-0.2 else Vector((RAMPX-6-i*5.5, LANE+(2.2 if i % 2 else -0.6), 0))
                if tt-d < GO+0.3: p = Vector((lerp(-55, SCO0.x-2, clamp((tt-STARS)/2.0)), LANE+(2.4 if i % 2 else -0.4), 0))
                cr.location = p; cr.rotation_euler = (0, 0, 0)
            blink = int(tt*8+i) % 2 == 0
            lb[0].data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 12.0 if blink else 0.5
            lb[1].data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.5 if blink else 12.0
        hon = STARS+0.6 <= tt < SHOP; set_vis(every(H), hon); hsl.energy = 50000 if hon else 0
        if hon: H.location = (sco.location+Vector((-10, 6, 15))) if tt < LAND else POOL+Vector((-6, 8, 14)); H.rotation_euler = (R(8), R(-6), 0); rotor.rotation_euler = (0, 0, tt*40); hsp.parent = None; hsp.location = H.location+Vector((0, 0, -1)); hsp.rotation_euler = (-(sco.location-H.location).normalized()).to_track_quat("Z", "Y").to_euler()
        # ---- GATOR: chases, eats the pizza, gets hired ----
        if tt < STARS+0.6: gp = Vector((-40, -5.5, 0)); gyaw = 90; run = False
        elif tt < JUMP: u = ramp(tt, STARS+0.6, JUMP); gp = Vector((lerp(SCO0.x-10, RAMPX-3, u**0.9), -5.6, 0.15)); gyaw = 90; run = True
        elif tt < LAND: gp, gyaw, _ = scopath(tt-0.22); gp = gp+Vector((-0.6, -1.4, -0.4)); run = True
        elif tt < SHOP:
            u = ramp(tt, T[4]-0.3, CHOMP); a_ = DOOR+Vector((-7.0, 3.6, DECK_Z)); b_ = DOOR+Vector((-2.0, 2.3, DECK_Z)); gp = a_.lerp(b_, ease(u)); gyaw = yaw_to(a_, b_); run = 0 < u < 1
        else: gp = SHOPC+Vector((1.3, 0.5, 1.28)); gyaw = 0; run = False
        if hook: run = True
        G["root"].location = gp; G["root"].rotation_euler = (0, 0, R(gyaw))
        for k, lg in enumerate(G["legs"]): lg.rotation_euler = (R(35*math.sin(tt*14+k*1.6)*run), 0, 0)
        for k, sg in enumerate(G["tail"]): sg.rotation_euler = (0, 0, R(18*math.sin(tt*(10 if run else 2)-k*0.8)))
        bite = CHOMP-0.25 <= tt < CHOMP+0.9 or (JUMP <= tt < LAND)
        G["jaw"].rotation_euler = (R(-35*abs(math.sin((tt-CHOMP)*12)) if bite else (-30 if hook else 0)), 0, 0)
        bpy.context.view_layer.update()
        # ---- props: pizza, caps ----
        ph = P.head.matrix_world.translation
        capP.matrix_world = P.head.matrix_world.copy(); capP.location = P.head.matrix_world @ Vector((0, 0, 0.32)); capP.scale = (1, 1, 1); set_vis(every(capP), tt < SHOP)
        capN.matrix_world = N.head.matrix_world.copy(); capN.location = N.head.matrix_world @ Vector((0, 0, 0.42)); capN.scale = (1, 1, 1)
        capG.matrix_world = G["head"].matrix_world.copy(); capG.location = G["head"].matrix_world @ Vector((0, -0.3, 0.32)); capG.scale = (1.2, 1.2, 1.2); set_vis(every(capG), tt >= SHOP)
        hold = (P.hand["L"].matrix_world.translation+P.hand["R"].matrix_world.translation)/2
        if tt < LAND+0.2: pzb.location = sco.matrix_world @ Vector((-0.95, 0, 1.6)) if tt >= GO else hold+Vector((0, 0, 0.15)); pzb.rotation_euler = sco.rotation_euler if tt >= GO else (0, 0, 0); pz.hide_render = True; set_vis(every(pzb), True)
        elif tt < CHOMP: pz.hide_render = False; pz.location = hold+Vector((0, -0.2, 0.1)); pz.rotation_euler = (R(-15), 0, 0); set_vis(every(pzb), False)
        else: pz.hide_render = tt >= CHOMP+0.15; pz.location = G["jaw"].matrix_world @ Vector((0, -0.9, 0.1)); set_vis(every(pzb), False)
        for o in every(pz): o.hide_render = pz.hide_render
        bpy.context.view_layer.update()
        # ---- CAMERA ----
        ph = P.head.matrix_world.translation; nh = N.head.matrix_world.translation; gh = G["head"].matrix_world.translation
        def push(a, b, u): return Vector(a).lerp(Vector(b), ease(u))
        if hook or JUMP-0.3 <= t < LAND+0.6:  # tracking the flying scooter, gator leaping behind
            sp_ = sco.location if t < LAND-0.35 else LANDP
            loc = sp_+Vector((-3.0, -7.5, 0.6)) if t < LAND-0.35 else LANDP+Vector((-4.5, 6.5, 1.6)); tgt = sp_+Vector((-1.5, 0.5, 0.6)) if t < LAND-0.35 else LANDP+Vector((0, 0, 1.0)); lens = 20
        elif t < T[2]-0.05:  # at the pizza stand: five-star service
            u = ramp(t, COLD, T[2]); loc = push((SHOPC.x+6.0, SHOPC.y-10.5, 2.4), (SHOPC.x+5.2, SHOPC.y-9.6, 2.3), u); tgt = Vector((SHOPC.x+1.4, SHOPC.y-1.6, 1.9)); lens = 22
        elif t < JUMP-0.3:  # ride: tracking the scooter, cops + gator behind
            loc = sco.location+Vector((6.2, 3.4, 1.9)); tgt = sco.location+Vector((-2.6, -0.6, 1.3)); lens = 20
        elif t < T[4]-0.05:  # the door: bored cashier filming
            u = ramp(t, LAND+0.6, T[4]); loc = push(tuple(DOOR+Vector((-6.4, 1.4, DECK_Z+2.2))), tuple(DOOR+Vector((-5.8, 1.8, DECK_Z+2.2))), u); tgt = DOOR+Vector((-0.4, 1.7, DECK_Z+1.8)); lens = 22
        elif t < SHOP:  # pineapple is legit -> CHOMP
            loc = DOOR+Vector((-7.0, 5.0, DECK_Z+2.4)); tgt = DOOR+Vector((-1.6, 2.2, DECK_Z+1.2)); lens = 20
        else:  # fired. the gator got the job.
            u = ramp(t, SHOP, END); loc = push((SHOPC.x+0.4, SHOPC.y-9.8, 2.6), (SHOPC.x+0.1, SHOPC.y-9.0, 2.5), u); tgt = Vector((SHOPC.x-0.7, SHOPC.y-1.0, 1.7)); lens = 20
        for t0, a0 in ((STARS, .08), (LAND, .2), (CHOMP, .15)):
            if t0 <= t < t0+0.5 and not hook: a_ = a0*(1-(t-t0)/0.5)**2; loc = loc+Vector((math.sin(t*97)*a_, math.sin(t*71)*a_, math.sin(t*83)*a_))
        cam.location = loc; cam.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = lens
        bpy.context.view_layer.update()
        pts = {"pro": ph+Vector((0, 0, 0.55)), "noob": nh+Vector((0, 0, 0.55)), "gator": gh+Vector((0, 0, 0.8)), "cashier": CA.location+Vector((0, 0, 3.0))}
        A = {}
        for k_, p in pts.items():
            v = world_to_camera_view(sc, cam, p); A[k_] = [round(v.x, 4), round(1-v.y, 4), round(v.z, 3), round(cam.data.lens/max(0.5, (p-cam.location).length)/30, 4)]
        return A
    if mode == "stills":
        os.makedirs(os.path.join(HERE, "st"), exist_ok=True)
        for t in [float(x) for x in ARGS[1].split(",")]:
            A = frame(t); sc.render.filepath = os.path.join(HERE, "st", f"t{t:05.2f}.png"); bpy.ops.render.render(write_still=True); json.dump(A, open(os.path.join(HERE, "st", f"t{t:05.2f}.json"), "w"))
    else:
        a, b = int(ARGS[1]), int(ARGS[2]); FR = os.environ.get("OUT", os.path.join(HERE, "fr")); os.makedirs(FR, exist_ok=True)
        for f in range(a, b, int(os.environ.get("STEP", "1"))):
            out = os.path.join(FR, f"{f:04d}.png")
            if os.path.exists(out) and not os.environ.get("FORCE"): continue
            A = frame(f/FPS); json.dump(A, open(os.path.join(FR, f"{f:04d}.json"), "w")); sc.render.filepath = out; bpy.ops.render.render(write_still=True)
main()
