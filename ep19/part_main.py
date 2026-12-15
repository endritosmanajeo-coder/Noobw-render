    def world(day_strength, night, space, warmth):
        bd.inputs[1].default_value = day_strength; m1.inputs[0].default_value = night; m2.inputs[0].default_value = space; warm.inputs[0].default_value = warmth
    # ---------------- NIGHT PROPS: lanterns, bunting, clouds ----------------
    lant = []
    for k in range(18):
        x = -26+k*3.1; y = 3.6 if k % 2 else -3.6
        lm = emit_mat(f"lantern{k}", [(1.0, 0.55, 0.2), (1.0, 0.35, 0.3), (1.0, 0.8, 0.35)][k % 3], 5.0)
        o = rbox("lantern", (0.35, 0.35, 0.45), (x, y, 5.2), lm, 0.08); lant.append(o)
    for y in (3.6, -3.6): cyl("lstring", 0.01, 56, (-0.5, y, 5.45), mat("lstr", (0.1, 0.1, 0.1), 0.6), rot=(0, R(90), 0), v=6)
    clouds = []; cmat = emit_mat("cloudm", (0.55, 0.6, 0.75), 0.0)
    ctex = bpy.data.textures.new("cloudtex", "CLOUDS"); ctex.noise_scale = 0.6
    for k in range(26):
        rr = random.Random(300+k); c = sph("cloud", (rr.uniform(-30, 30), rr.uniform(25, 60), rr.uniform(34, 42)), (rr.uniform(5, 9), rr.uniform(4, 7), rr.uniform(2, 3.5)), cmat, None, 24)
        dm = c.modifiers.new("dsp", "DISPLACE"); dm.texture = ctex; dm.strength = 1.6; clouds.append(c)
    glow = bpy.data.lights.new("cloudglow", "POINT"); glow.color = (0.55, 0.85, 1.0); glow.shadow_soft_size = 8; glo = bpy.data.objects.new("cloudglow", glow); sc.collection.objects.link(glo); glo.location = (0, 42, 36)
    moon = sph("moon", (-60, 160, 70), (6, 6, 6), emit_mat("moonm", (0.95, 0.95, 1.0), 6.0), None, 32)
    # ---------------- THE SKY WHALE ----------------
    W_ = empty("whale"); wb = bpy.data.materials.new("whaleb"); wb.use_nodes = True; wt = wb.node_tree; wbs = wt.nodes["Principled BSDF"]
    wbs.inputs["Base Color"].default_value = (0.06, 0.16, 0.42, 1); wbs.inputs["Roughness"].default_value = 0.35
    lw = wt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.3; rim = wt.nodes.new("ShaderNodeMath"); rim.operation = "MULTIPLY"; rim.inputs[1].default_value = 2.2
    wt.links.new(lw.outputs["Facing"], rim.inputs[0]); wt.links.new(rim.outputs[0], wbs.inputs["Emission Strength"]); wbs.inputs["Emission Color"].default_value = (0.3, 0.7, 1.0, 1)
    WHALE_RIM = rim
    belly = mat("whalebelly", (0.55, 0.7, 0.9), 0.45); spot = emit_mat("whalespot", (0.45, 0.95, 1.0), 6.0); fin = wb
    body = empty("wbody", (0, 0, 0), W_)
    rbox("wb_main", (7.0, 18.0, 6.0), (0, 0, 0), wb, 2.2, body); rbox("wb_head", (6.4, 6.0, 5.4), (0, -10.0, -0.2), wb, 2.0, body)
    rbox("wb_belly", (6.2, 20.0, 2.2), (0, -1.5, -2.4), belly, 1.0, body)
    for k in range(6): rbox("wb_groove", (5.0, 18.0, 0.18), (0, -2.0, -3.0-0.0*k+0.0), mat("groove", (0.42, 0.55, 0.75), 0.5), 0.05, body).location = (0, -2.0, -3.45+0.12*k)
    tail = empty("wtail", (0, 9.0, 0.6), body)
    rbox("wt1", (4.6, 6.0, 3.8), (0, 2.6, 0), wb, 1.4, tail); rbox("wt2", (2.6, 5.0, 2.4), (0, 7.0, 0.3), wb, 0.9, tail)
    fluke = empty("wfluke", (0, 9.3, 0.4), tail)
    for s_ in (-1, 1):
        f = rbox("wfl", (6.0, 3.0, 0.5), (s_*3.0, 1.0, 0), fin, 0.25, fluke); f.rotation_euler = (0, 0, R(s_*22))
    flippers = []
    for s_ in (-1, 1):
        p = empty("wflip", (s_*3.4, -5.0, -1.8), body); f = rbox("wflm", (5.5, 2.4, 0.5), (s_*2.6, 0.6, 0), fin, 0.25, p); f.rotation_euler = (0, R(s_*12), R(-s_*25)); flippers.append((p, s_))
    for s_ in (-1, 1):
        sph("weye", (s_*3.15, -10.8, 0.4), (0.18, 0.42, 0.42), mat("weyem", (0.01, 0.01, 0.02), 0.1), body, 16); sph("weyeg", (s_*3.22, -11.0, 0.55), (0.06, 0.12, 0.12), emit_mat("weyeh", (1, 1, 1), 3.0), body, 8)
    rr = random.Random(9)
    for k in range(70):  # bioluminescent spots along the back and sides
        y = rr.uniform(-12, 14); side = rr.choice((-1, 1)); ang = rr.uniform(0.2, 1.4)
        r_ = 3.3 if y < 9 else 2.0; sph("wspot", (side*r_*math.sin(ang), y, r_*math.cos(ang)*0.85), (0.16, 0.16, 0.16), spot, body if y < 9 else tail, 8)
    for k in range(9): rbox("wstripe", (0.25, 2.2, 0.12), (0, -9+k*2.2, 3.05), spot, 0.06, body)
    seat = empty("wseat", (0, -2.0, 3.0), body)
    wl = bpy.data.lights.new("whalelight", "POINT"); wl.color = (0.4, 0.8, 1.0); wl.energy = 0; wl.shadow_soft_size = 6; wlo = bpy.data.objects.new("whalelight", wl); sc.collection.objects.link(wlo); wlo.parent = W_; wlo.location = (0, 0, -6)
    BABY = empty("babywhale"); rbox("bb", (1.2, 3.2, 1.0), (0, 0, 0), wb, 0.4, BABY); rbox("bbt", (1.6, 0.6, 0.15), (0, 1.9, 0.1), wb, 0.08, BABY)
    for k in range(8): sph("bbs", (rr.uniform(-0.4, 0.4), rr.uniform(-1.4, 1.4), 0.45), (0.06, 0.06, 0.06), spot, BABY, 6)
    # ---------------- bench, hat, note ----------------
    BENCH = Vector((2.5, 4.55, 0.18)); env.place("painted_wooden_bench", tuple(BENCH), yaw=math.pi)
    hatm = mat("hatm", (0.3, 0.2, 0.12), 0.6); hatband = mat("hatband", (0.12, 0.08, 0.05), 0.5)
    HAT = empty("hat"); cyl("hatbrim", 0.42, 0.04, (0, 0, 0), hatm, parent=HAT); cyl("hatcrown", 0.27, 0.3, (0, 0, 0.17), hatm, parent=HAT); cyl("hatbnd", 0.275, 0.07, (0, 0, 0.07), hatband, parent=HAT)
    def notef(im, d, F):
        d.rectangle((0, 0, 520, 380), fill=(250, 244, 222)); d.text((260, 90), "YOUR TURN...", font=F(70), fill=(40, 40, 70), anchor="mm")
        d.text((260, 200), "IN 100 YEARS", font=F(78), fill=(40, 120, 200), anchor="mm"); d.text((260, 310), "- Grandpa", font=F(44), fill=(40, 40, 70), anchor="mm")
    NOTE, _ = plane_img("note", texture_img(os.path.join(HERE, "note.png"), (520, 380), notef), 0.42, 0.31, (0, 0, -900), (0, 0, 0))
    # ---------------- CAST ----------------
    GPA = RChar("gpa", (0.98, 0.79, 0.12), (0.45, 0.28, 0.16), (0.42, 0.42, 0.45), "npc", hair=(0.88, 0.88, 0.88), face_kind="old")
    dress(GPA, cloth("cardigan", (0.5, 0.3, 0.17), "knit", 0.8), cloth("gpants", (0.4, 0.4, 0.43), "denim", 0.8))
    for x in (-0.15, 0.15): rbox("gglass", (0.17, 0.02, 0.12), (x, -HR-0.02, 0.08), mat("gglassm", (0.2, 0.2, 0.22), 0.3), 0.03, GPA.head)
    KID = noob_full("kid"); KID.root.scale = (0.72, 0.72, 0.72)
    BULLY = RChar("bully", (0.95, 0.8, 0.65), (0.85, 0.15, 0.15), (0.15, 0.15, 0.2), "npc", hair=(0.1, 0.07, 0.05)); BULLY.root.scale = (0.72, 0.72, 0.72)
    WOMAN = RChar("woman", (0.55, 0.36, 0.24), (0.3, 0.55, 0.85), (0.2, 0.2, 0.25), "npc", hair=(0.08, 0.06, 0.05))
    specs = [((0.95, 0.8, 0.65), (0.85, 0.3, 0.3), (0.2, 0.2, 0.3), (0.25, 0.15, 0.07)), ((0.98, 0.79, 0.12), (1.0, 0.82, 0.15), (0.2, 0.2, 0.25), None),
             ((0.9, 0.72, 0.58), (0.25, 0.6, 0.3), (0.35, 0.3, 0.25), (0.6, 0.35, 0.1)), ((0.98, 0.79, 0.12), (0.5, 0.3, 0.8), (0.15, 0.15, 0.2), None),
             ((0.8, 0.6, 0.45), (0.95, 0.95, 0.95), (0.2, 0.25, 0.45), (0.1, 0.08, 0.06)), ((0.95, 0.85, 0.75), (0.3, 0.7, 0.85), (0.4, 0.4, 0.42), (0.85, 0.6, 0.2)),
             ((0.55, 0.36, 0.24), (0.95, 0.5, 0.2), (0.25, 0.25, 0.3), (0.05, 0.04, 0.03)), ((0.98, 0.79, 0.12), (0.2, 0.75, 0.6), (0.3, 0.3, 0.35), None)]
    folk = [RChar(f"folk{k}", *sp_[:3], "npc", hair=sp_[3]) for k, sp_ in enumerate(specs)]
    SPOTS = [(-6.5, -3.9), (-4.0, -4.3), (-1.2, -3.8), (1.4, -4.4), (4.2, -3.9), (6.8, -4.2), (-8.6, 3.9), (8.8, 4.1)]
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24
    FAR = Vector((0, 0, -900))
    def walk(ph, amp=28): s_ = math.sin(ph); return (amp*s_, 0, -6), (-amp*s_, 0, 6), -amp*1.1*s_, amp*1.1*s_
    def push(a, b, u): return Vector(a).lerp(Vector(b), ease(u))
    def mouth(ch, who, t):
        f = min(int(t*FPS), len(AMP[who])-1); ch.mouth(AMP[who][f], (t % 3.7) < 0.09)
    def yaw_to(a, b): v = Vector(b)-Vector(a); return math.degrees(math.atan2(v.x, -v.y))
    def whale_at(t):
        """whale path: out of the clouds, over the rooftops, down beside the bench, then up into the stars with grandpa"""
        e = EV
        if t < e["glow"]: return Vector((0, 70, 46)), 180, 0.0
        if t < e["land"]:
            u = ramp(t, e["glow"], e["land"]); p0 = Vector((-6, 62, 40)); p1 = Vector((-2, 30, 22)); p2 = Vector((BENCH.x-1.0, 14.0, 8.0)); p3 = Vector((BENCH.x-1.5, 1.5, 5.2))
            q = ease(u); p = (1-q)**3*p0+3*(1-q)**2*q*p1+3*(1-q)*q**2*p2+q**3*p3; return p, lerp(200, 270, ease(ramp(u, 0.55, 1.0))), q
        if t < e["ride"]: return Vector((BENCH.x-1.5, 1.5, 5.2+0.25*math.sin(t*1.3))), 270, 1.0
        u = ramp(t, e["ride"], e["after"]+2.0); return Vector((BENCH.x-1.5, 1.5, 5.2)).lerp(Vector((-30, 80, 95)), ease(u)**1.4), lerp(270, 200, ease(u)), 1.0-u

    def frame(t):
        e = EV
        world(0.03, 1.0, 0.0, 0.3); sun.data.energy = 0.35; sun.data.color = (0.6, 0.7, 1.0); sun.rotation_euler = (R(50), 0, R(140))
        for pl in lamps: pl.energy = 300
        WINLIT.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 3.0
        gl_ = ease(ramp(t, e["glow"]-0.5, e["glow"]+2.0))*(1-0.7*ease(ramp(t, e["after"], e["after"]+3)))
        glow.energy = 2.5e5*gl_; cmat.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.05+1.4*gl_
        wp, wy, wq = whale_at(t); W_.location = wp; W_.rotation_euler = (R(4*math.sin(t*0.7)), R(3*math.sin(t*0.5)), R(wy)); W_.hide_render = t < e["glow"]
        tail.rotation_euler = (R(12*math.sin(t*1.6)), 0, 0); fluke.rotation_euler = (R(10*math.sin(t*1.6-0.8)), 0, 0)
        for p, s_ in flippers: p.rotation_euler = (0, R(s_*14*math.sin(t*1.2)), 0)
        wl.energy = 0 if t < e["glow"] else 4000
        WHALE_RIM.inputs[1].default_value = 2.2+0.6*math.sin(t*2.0)
        BABY.location = Vector((-40+9*(t-e["note"]), 120, 64+2*math.sin(t*2))) if t > e["note"] else FAR; BABY.rotation_euler = (0, 0, R(270))
        for ch in (GPA, KID, BULLY, WOMAN, *folk): ch.root.location = FAR
        HAT.location = FAR; NOTE.location = FAR
        up = t >= e["night"]  # the town looks at the sky
        leave = ease(ramp(t, e["leave"]-1.0, e["leave"]+3.0))*(1-ease(ramp(t, e["glow"]+0.5, e["glow"]+2.0)))
        for k, ch in enumerate(folk):
            sx, sy = SPOTS[k]; dx = 0.0
            if k in (0, 2, 5): dx = -6*leave if k != 5 else 6*leave
            aL, aR, l1, l2 = walk(t*5+k, 20) if 0.02 < leave < 0.98 and k in (0, 2, 5) else ((-10, 0, -6), (-10, 0, 6), 0, 0)
            look = (25 if up else 0)+(-20*math.sin(t*0.5+k) if not up else 0)
            if t >= e["glow"]: aL = (-150, 0, -10) if k % 3 == 0 else aL; look = 40
            yaw = (180 if sy < 0 else 0)+12*math.sin(k*1.7)
            if t >= e["land"]: yaw = yaw_to((sx, sy), BENCH); look = 10
            ch.pose((sx+dx, sy, 0.18), yaw if not (0.02 < leave < 0.98 and k in (0, 2, 5)) else (-90 if k != 5 else 90), armL=aL, armR=aR, legL=l1, legR=l2, head=(look, 0, 0))
            ch.set_expr("shock" if t >= e["glow"]+1.0 else ("happy" if t < e["night"] else "neutral")); ch.mouth(0, (t+k) % 4.1 < 0.1)
        # grandpa + kid on the bench by default
        sitG = BENCH+Vector((0.5, 0.25, -0.55)); sitK = BENCH+Vector((-0.6, 0.2, -0.27))
        GPA.pose(tuple(sitG), 180, armL=(-40, 0, -6), armR=(-40, 0, 6), legL=-85, legR=-85, head=(28 if up else 0, 0, 0)); GPA.set_expr("oldsmile" if t < e["night"] or t >= e["glow"] else "neutral"); mouth(GPA, "gpa", t)
        HAT.location = GPA.head.matrix_world.translation if False else FAR
        KID.pose(tuple(sitK), 180, armL=(-40, 0, -6), armR=(-40, 0, 6), legL=-85, legR=-85, head=(-10 if t < e["night"] else 25, 0, -25 if L[2]-0.3 < t < L[3]+1 else 0)); KID.set_expr("sad" if L[2]-0.3 < t < L[4]+3 else "happy"); mouth(KID, "kid", t)
        bpy.context.view_layer.update(); gh = GPA.head.matrix_world; HAT.location = gh @ Vector((0, 0.02, 0.36)); HAT.rotation_euler = gh.to_euler()
        fstop = 0; shake = 0
        if t < L[1]-0.3:  # S1: crane down from the stars to the lantern-lit street
            u = ramp(t, 0, L[1]-0.3); loc = push((-14, -12, 26), (-4.5, -7.5, 3.0), u); tgt = push((0, 40, 34), (BENCH.x, BENCH.y, 1.6), u); lens = lerp(16, 22, u)
            BULLY.pose((BENCH.x-2.6, 2.4, 0.06), 30, armL=(-10, 0, -6), armR=(-10, 0, 6)); BULLY.set_expr("smug"); BULLY.mouth(0)
        elif t < L[2]-0.2:  # S2: the bully laughs and points at grandpa
            BULLY.pose((BENCH.x-2.6, 2.4, 0.06), 40, armR=(-95, 0, 8), armL=(-10, 0, -6), head=(0, 0, 6*math.sin(t*9))); BULLY.set_expr("smug"); mouth(BULLY, "bully", t)
            uu = ramp(t, L[1]-0.3, L[2]-0.2); bp = Vector((BENCH.x-2.6, 2.4, 0)); loc = push(bp+Vector((1.6, -2.2, 1.3)), bp+Vector((1.4, -1.9, 1.25)), uu); tgt = bp+Vector((0, 0, 1.55)); lens = 30; fstop = 2.8
        elif t < L[3]-0.2:  # S3: the kid looks up at grandpa
            BULLY.pose((BENCH.x-3.6, 1.4, 0.06), 200, armL=(-10, 0, -6), armR=(-10, 0, 6)); BULLY.set_expr("smug")
            uu = ramp(t, L[2]-0.2, L[3]-0.2); kp = sitK+Vector((0, 0, 0)); loc = push(kp+Vector((0.4, -2.3, 1.75)), kp+Vector((0.35, -2.0, 1.7)), uu); tgt = kp+Vector((0, 0, 1.75)); lens = 32; fstop = 2.8
        elif t < e["night"]-0.2:  # S4: grandpa remembers; he looks up at the sky on "for me"
            uu = ramp(t, L[3]-0.2, e["night"]-0.2); gp = sitG; loc = push(gp+Vector((-0.9, -2.4, 2.4)), gp+Vector((-0.7, -2.0, 2.35)), uu); tgt = gp+Vector((0, 0, 2.45)); lens = 32; fstop = 2.8
            if t > L[4]+1.0: GPA.pose(tuple(sitG), 180, armL=(-40, 0, -6), armR=(-40, 0, 6), legL=-85, legR=-85, head=(30, 0, 0)); GPA.set_expr("oldsmile")
        elif t < e["leave"]-1.0:  # S5: the whole town waits, looking up
            uu = ramp(t, e["night"]-0.2, e["leave"]-1.0); loc = push((7, -9, 8), (5, -8, 6.5), uu); tgt = push((0, 4, 3), (0, 10, 7), uu); lens = 18
        elif t < L[7]-0.3:  # S6: people give up and leave
            WOMAN.pose((BENCH.x+3.0-4*ease(ramp(t, L[6]-0.2, L[7])), 3.0, 0.06), -90 if t > L[6]+0.6 else 200, *(walk(t*5, 20)[:2] if t > L[6]+0.6 else ((-10, 0, -6), (-10, 0, 6))), legL=walk(t*5, 20)[2] if t > L[6]+0.6 else 0, legR=walk(t*5, 20)[3] if t > L[6]+0.6 else 0)
            WOMAN.set_expr("neutral"); mouth(WOMAN, "woman", t)
            uu = ramp(t, e["leave"]-1.0, L[7]-0.3); wp_ = WOMAN.root.location; loc = push(wp_+Vector((2.0, -3.0, 1.9)), wp_+Vector((1.7, -2.7, 1.85)), uu); tgt = wp_+Vector((0, 0, 2.2)); lens = 26
        elif t < e["glow"]-0.3:  # S7: "I'm sorry, Grandpa..."  "Just wait."
            uu = ramp(t, L[7]-0.3, e["glow"]-0.3); mid = (sitG+sitK)/2; loc = push(mid+Vector((0.3, -3.6, 1.9)), mid+Vector((0.25, -3.1, 1.85)), uu); tgt = mid+Vector((0, 0, 2.0)); lens = 28
            KID.set_expr("sad"); GPA.set_expr("oldsmile")
        elif t < e["whale"]:  # S8: the clouds start to glow — everyone turns
            uu = ramp(t, e["glow"]-0.3, e["whale"]); loc = push((BENCH.x+1.0, -1.5, 1.2), (BENCH.x+0.8, -1.2, 1.1), uu); tgt = push(Vector((0, 40, 30)), Vector((-4, 50, 38)), uu); lens = 20
        elif t < L[10]-0.4:  # S9: the whale glides over the rooftops — "Whoa..."
            if t < L[9]-0.5:
                uu = ramp(t, e["whale"], L[9]-0.5); loc = push((6, -6, 2.0), (5, -5.4, 2.4), uu); tgt = W_.location+Vector((0, 0, -1)); lens = 16
            else:  # the kid's face, lit blue
                uu = ramp(t, L[9]-0.5, L[10]-0.4); kp = sitK; loc = push(kp+Vector((0.2, -1.9, 1.35)), kp+Vector((0.15, -1.6, 1.3)), uu); tgt = kp+Vector((0, 0, 1.75)); lens = 30; fstop = 2.8
                KID.set_expr("shock")
        elif t < L[11]-0.3:  # S10: the whale lands beside the bench — grandpa stands: "Told you."
            st_ = ease(ramp(t, L[10]-0.6, L[10]+0.4)); gp = BENCH+Vector((0.6, -0.4, 0.0))
            GPA.pose(tuple(sitG.lerp(gp, st_)), 180, armL=(-10, 0, -6), armR=(-10, 0, 6), legL=-85*(1-st_), legR=-85*(1-st_), head=(10, 0, 0)); GPA.set_expr("oldsmile"); mouth(GPA, "gpa", t)
            KID.set_expr("shock")
            uu = ramp(t, L[10]-0.4, L[11]-0.3); loc = push(BENCH+Vector((2.6, -4.6, 2.2)), BENCH+Vector((2.3, -4.0, 2.1)), uu); tgt = BENCH+Vector((-0.6, -0.6, 2.6)); lens = 20
        elif t < e["ride"]:  # S11: goodbye hug; "where are you going?" "Home."
            gp = BENCH+Vector((0.6, -0.4, 0.0)); kp = BENCH+Vector((-0.3, -0.45, 0.06))
            hug = ease(ramp(t, L[11]+0.5, L[11]+1.2))*(1-ease(ramp(t, L[13]-0.3, L[13]+0.3)))
            GPA.pose(tuple(gp), 270, armL=(lerp(-10, -70, hug), 0, lerp(-6, 30, hug)), armR=(lerp(-10, -70, hug), 0, lerp(6, -30, hug)), lean=12*hug, head=(18, 0, 0)); GPA.set_expr("oldsmile"); mouth(GPA, "gpa", t)
            KID.pose(tuple(kp), 90, armL=(lerp(-10, -100, hug), 0, lerp(-6, 30, hug)), armR=(lerp(-10, -100, hug), 0, lerp(6, -30, hug)), head=(-25, 0, 0)); KID.set_expr("cry" if t > L[12]-0.3 else "sad"); mouth(KID, "kid", t)
            if t < L[12]-0.3:  # grandpa's face
                uu = ramp(t, L[11]-0.3, L[12]-0.3); loc = push(gp+Vector((-2.2, -1.6, 2.3)), gp+Vector((-1.9, -1.4, 2.25)), uu); tgt = gp+Vector((0, 0, 2.35)); lens = 30; fstop = 2.8
            elif t < L[13]-0.3:  # the kid crying
                uu = ramp(t, L[12]-0.3, L[13]-0.3); loc = push(kp+Vector((1.9, -1.4, 1.35)), kp+Vector((1.6, -1.2, 1.3)), uu); tgt = kp+Vector((0, 0, 1.65)); lens = 30; fstop = 2.8
            else:  # "Home." — grandpa smiles up at the whale
                GPA.pose(tuple(gp), 200, armL=(-10, 0, -6), armR=(-10, 0, 6), head=(30, 0, 0)); GPA.set_expr("oldsmile")
                uu = ramp(t, L[13]-0.3, e["ride"]); loc = push(gp+Vector((0.6, -2.6, 1.4)), gp+Vector((0.5, -2.2, 1.35)), uu); tgt = gp+Vector((-0.5, 0.5, 3.3)); lens = 22
        elif t < e["after"]:  # S12: up into the stars, grandpa waving from the whale's back
            bpy.context.view_layer.update(); sp_ = seat.matrix_world.translation
            GPA.pose(tuple(sp_+Vector((0, 0, -0.55))), W_.rotation_euler.z*180/math.pi+180, armL=(-160+20*math.sin(t*6), 0, -15), armR=(-40, 0, 6), legL=-85, legR=-85, head=(-15, 0, 0)); GPA.set_expr("happy")
            KID.pose((BENCH.x-0.3, BENCH.y-0.45, 0.24), 180, armL=(-150+20*math.sin(t*6), 0, -15), armR=(-10, 0, 6), head=(35, 0, 0)); KID.set_expr("tender")
            uu = ramp(t, e["ride"], e["after"]); loc = push(BENCH+Vector((1.2, -4.2, 1.0)), BENCH+Vector((1.0, -3.6, 0.9)), uu); tgt = W_.location.lerp(BENCH+Vector((0, 0, 2)), 0.25); lens = 18
        else:  # S13: the hat and the note on the bench; the kid reads it; a baby whale crosses the moon
            HAT.location = BENCH+Vector((0.6, 0.15, 0.45)); HAT.rotation_euler = (0, 0, R(20))
            kp = BENCH+Vector((-0.6, -0.5, 0.06))
            KID.pose(tuple(kp), 0 if t < e["note"] else 0, armL=(-75, 0, 10), armR=(-75, 0, -10), head=(14, 0, 0)); KID.set_expr("tender" if t < L[15] else "happy")
            bpy.context.view_layer.update(); hl = KID.hand["L"].matrix_world.translation; hr = KID.hand["R"].matrix_world.translation
            NOTE.location = (hl+hr)/2+Vector((0, -0.12, 0.18)); NOTE.rotation_euler = (R(65), 0, 0)
            if t < e["note"]:
                uu = ramp(t, e["after"], e["note"]); loc = push(BENCH+Vector((0.5, -1.6, 1.5)), BENCH+Vector((0.55, -1.3, 1.35)), uu); tgt = BENCH+Vector((0.4, 0.15, 0.6)); lens = 28
            elif t < L[15]+2.4:  # reading the note
                uu = ramp(t, e["note"], L[15]+2.4); loc = push(kp+Vector((0.25, -1.0, 1.65)), kp+Vector((0.22, -0.85, 1.6)), uu); tgt = NOTE.location; lens = 30
            else:  # the kid looks up — baby whale across the moon
                uu = ramp(t, L[15]+2.4, END); loc = push(kp+Vector((0.8, -2.4, 1.0)), kp+Vector((0.7, -2.0, 0.95)), uu); tgt = kp+Vector((0, 0, 1.9)).lerp(Vector((-30, 120, 60)), 0.12); lens = 22
                KID.pose(tuple(kp), 0, armL=(-30, 0, 10), armR=(-75, 0, -10), head=(-25, 0, 0)); KID.set_expr("happy")
        loc = Vector(loc)+Vector((0.03*math.sin(t*1.3), 0.03*math.sin(t*1.7), 0.03*math.sin(t*1.1)))
        cam.location = loc; cam.rotation_euler = (Vector(tgt)-loc).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = lens; cam.data.clip_end = 600
        cam.data.dof.use_dof = fstop > 0; cam.data.dof.focus_distance = (Vector(tgt)-loc).length; cam.data.dof.aperture_fstop = fstop or 8
    if mode == "stills":
        os.makedirs(os.path.join(HERE, "st"), exist_ok=True)
        for t in [float(x) for x in ARGS[1].split(",")]:
            frame(t); sc.render.filepath = os.path.join(HERE, "st", f"t{t:05.2f}.png"); bpy.ops.render.render(write_still=True)
    else:
        a, b = int(ARGS[1]), int(ARGS[2]); FR = os.environ.get("OUT", os.path.join(HERE, "fr")); os.makedirs(FR, exist_ok=True)
        for fr in range(a, b):
            out = os.path.join(FR, f"{fr:04d}.png")
            if os.path.exists(out) and not os.environ.get("FORCE"): continue
            frame(fr/FPS); sc.render.filepath = out; bpy.ops.render.render(write_still=True)
main()
