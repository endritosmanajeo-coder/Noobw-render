def main():
    mode = ARGS[0]; sc = setup(50 if mode == "stills" else 100)
    sun = bpy.data.objects["sun"]
    # ---------------- WORLD: day/dusk HDRI, night HDRI, deep space with stars ----------------
    w = sc.world; nt = w.node_tree; nt.nodes.clear(); Nn = nt.nodes; Lk = nt.links.new
    out = Nn.new("ShaderNodeOutputWorld"); tc = Nn.new("ShaderNodeTexCoord"); mp = Nn.new("ShaderNodeMapping"); Lk(tc.outputs["Generated"], mp.inputs[0]); mp.inputs["Rotation"].default_value = (0, 0, R(200))
    ed = Nn.new("ShaderNodeTexEnvironment"); ed.image = bpy.data.images.load(os.path.join(HERE, "assets", "hdri", "kloofendal_38d_partly_cloudy_puresky.hdr")); Lk(mp.outputs[0], ed.inputs[0])
    en = Nn.new("ShaderNodeTexEnvironment"); en.image = bpy.data.images.load(os.path.join(HERE, "assets", "hdri", "qwantani_night_puresky.hdr")); Lk(mp.outputs[0], en.inputs[0])
    warm = Nn.new("ShaderNodeMix"); warm.data_type = "RGBA"; warm.blend_type = "MULTIPLY"; Lk(ed.outputs["Color"], warm.inputs[6]); warm.inputs[7].default_value = (1.0, 0.62, 0.42, 1)
    bd = Nn.new("ShaderNodeBackground"); Lk(warm.outputs[2], bd.inputs[0]); bn = Nn.new("ShaderNodeBackground"); Lk(en.outputs["Color"], bn.inputs[0]); bn.inputs[1].default_value = 0.35
    m1 = Nn.new("ShaderNodeMixShader"); Lk(bd.outputs[0], m1.inputs[1]); Lk(bn.outputs[0], m1.inputs[2])
    # stars: thresholded voronoi on the view direction
    vo = Nn.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 420; Lk(tc.outputs["Generated"], vo.inputs["Vector"])
    st = Nn.new("ShaderNodeMapRange"); st.clamp = True; Lk(vo.outputs["Distance"], st.inputs[0]); st.inputs[1].default_value = 0.06; st.inputs[2].default_value = 0.0; st.inputs[4].default_value = 6.0
    bs = Nn.new("ShaderNodeBackground"); Lk(st.outputs[0], bs.inputs[1]); bs.inputs[0].default_value = (0.85, 0.9, 1.0, 1)
    m2 = Nn.new("ShaderNodeMixShader"); Lk(m1.outputs[0], m2.inputs[1]); Lk(bs.outputs[0], m2.inputs[2]); Lk(m2.outputs[0], out.inputs[0])
    def world(day_strength, night, space, warmth):
        bd.inputs[1].default_value = day_strength; m1.inputs[0].default_value = night; m2.inputs[0].default_value = space
        warm.inputs[0].default_value = warmth
    # ---------------- materials ----------------
    WHITE = mat("white", (0.93, 0.93, 0.92), 0.5); GLASS = mat("glass", (0.1, 0.16, 0.22), 0.06); DARK = mat("dark", (0.05, 0.05, 0.06), 0.5)
    GRASS = env.pbr("grass", "leafy_grass", (0.75, 1.2, 0.55), 0.35, bump=0.8); asph = env.pbr("asphalt", "asphalt_02", (0.75, 0.75, 0.78), 0.3); side = mat("sidewalk", (0.7, 0.7, 0.68), 0.8)
    WINLIT = emit_mat("winlit", (1.0, 0.72, 0.38), 0.0)
    # ---------------- TOWN ----------------
    box("grassfar", (-160, -90, -0.05), (160, 160, 0.0), GRASS, 0.0)
    box("road", (-160, -3.2, 0), (160, 3.2, 0.05), asph, 0.0)
    for x in range(-150, 150, 6): box("dash", (x, -0.12, 0.05), (x+3, 0.12, 0.06), WHITE, 0.0)
    for sy in (1, -1):
        box("walk", (-160, 3.2 if sy > 0 else -5.2, 0), (160, 5.2 if sy > 0 else -3.2, 0.18), side, 0.0)
        box("curb", (-160, sy*3.2-0.12, 0), (160, sy*3.2+0.12, 0.22), mat("curb", (0.6, 0.6, 0.58), 0.7), 0.02)
    aging = []; lit_windows = []
    def house(x, wall, roof, door, y0=10.0, hero=False):
        box("wall", (x-3.2, y0, 0), (x+3.2, y0+6, 4.6), wall, 0.05)
        for s in (-1, 1):
            r = rbox("roof", (7.4, 3.9, 0.35), (x, y0+3+s*1.55, 5.5), roof, 0.05); r.rotation_euler = (math.radians(-s*35), 0, 0)
        box("door", (x-0.6, y0-0.06, 0), (x+0.6, y0+0.02, 2.4), door, 0.03)
        wins = []
        for wx in (-2.0, 2.0):
            wins.append(box("win", (wx+x-0.75, y0-0.05, 2.1), (wx+x+0.75, y0+0.02, 3.5), WINLIT if not hero else GLASS, 0.02)); box("sill", (wx+x-0.85, y0-0.15, 2.0), (wx+x+0.85, y0+0.02, 2.1), WHITE, 0.01)
        box("lawn", (x-4, 5.2, 0), (x+4, y0, 0.06), GRASS, 0.02)
        for k in range(9):
            if hero and k == 4: continue
            box("fence", (x-4+k, 5.25, 0), (x-3.9+k, 5.35, 0.9), WHITE, 0.01)
        box("rail", (x-4, 5.22, 0.6), (x-0.5, 5.38, 0.7), WHITE, 0.01); box("rail", (x+0.5, 5.22, 0.6), (x+4, 5.38, 0.7), WHITE, 0.01)
        return wins
    cols = [(0.9, 0.35, 0.3), (0.35, 0.55, 0.95), (0.98, 0.85, 0.45), (0.45, 0.75, 0.45), (0.95, 0.6, 0.4), (0.6, 0.5, 0.9), (0.9, 0.9, 0.85), (0.5, 0.8, 0.85)]
    roof1 = env.pbr("roofA", "clay_roof_tiles_02", (1, 1, 1), 0.6); roof2 = env.pbr("roofB", "grey_roof_tiles", (1, 1, 1), 0.6)
    for i, x in enumerate((-40, -30, -20, -10, 10, 20, 30, 40)):
        wl = env.pbr(f"wall{i}", "painted_plaster_wall", tuple(0.35+0.65*v for v in cols[i]), 0.5); aging.append(tint_mix(wl, (0.42, 0.4, 0.36)))
        house(x, wl, roof1 if i % 2 else roof2, mat(f"door{i}", (0.3, 0.4, 0.9) if i % 2 else (0.55, 0.25, 0.15), 0.5))
    # hero house (the Noob's): pale blue, white door, porch light
    hw = env.pbr("herowall", "painted_plaster_wall", (0.62, 0.8, 1.0), 0.5); hero_age = tint_mix(hw, (0.38, 0.4, 0.42))
    hdoor = mat("herodoor", (0.95, 0.95, 0.93), 0.4); hdoor_age = tint_mix(hdoor, (0.45, 0.42, 0.36))
    hero_wins = house(0, hw, roof2, hdoor, hero=True)
    porch = sph("porchlight", (1.0, 9.85, 2.6), (0.12, 0.08, 0.15), emit_mat("porchm", (1.0, 0.75, 0.4), 4.0))
    boards = []
    for wx in (-2.0, 2.0):
        for k, a in enumerate((25, -20)):
            b = rbox("board", (1.8, 0.06, 0.22), (wx, 9.88, 2.5+0.5*k), wood("plank"), 0.01); b.rotation_euler = (0, R(a), 0); boards.append(b)
    for k in range(3):
        b = rbox("board", (1.5, 0.06, 0.2), (0, 9.86, 0.7+0.6*k), wood("plank2"), 0.01); b.rotation_euler = (0, R(15 if k % 2 else -12), 0); boards.append(b)
    # the yard: swing set, mailbox with W, a sapling that becomes a big tree
    swm = mat("swingm", (0.85, 0.2, 0.15), 0.5); swing_age = tint_mix(swm, (0.42, 0.25, 0.15))
    for sx in (3.0, 6.0):
        for sy in (6.6, 8.4): a = cyl("swleg", 0.06, 3.0, (sx, sy, 1.45), swm); a.rotation_euler = (R(18 if sy > 7.5 else -18), 0, 0)
    cyl("swtop", 0.07, 3.4, (4.5, 7.5, 2.85), swm, rot=(0, R(90), 0))
    swing = empty("swing", (4.5, 7.5, 2.85))
    for sx in (-0.35, 0.35): cyl("rope", 0.015, 2.1, (sx, 0, -1.05), mat("rope", (0.8, 0.75, 0.6), 0.8), parent=swing, v=6)
    rbox("seat", (0.9, 0.35, 0.06), (0, 0, -2.1), wood("seatw"), 0.02, swing)
    box("mailpost", (-3.6, 5.6, 0), (-3.48, 5.72, 1.0), wood("mailpw")); box("mailb", (-3.85, 5.45, 1.0), (-3.23, 5.95, 1.35), mat("mailbm", (0.9, 0.9, 0.9), 0.4), 0.06)
    tree_root = empty("herotree", (-2.6, 7.6, 0)); env_tree = env.place("tree_small_02", (0, 0, 0), yaw=0.5, s=1.0)
    for o in env_tree:
        if o.parent is None: o.parent = tree_root; o.location = (0, 0, 0)
    weeds = []
    for k in range(26):
        rr = random.Random(k); e = env.place("shrub_03" if k % 2 else "shrub_01", (rr.uniform(-3.7, 3.7), rr.uniform(5.6, 9.6), 0.06), yaw=rr.uniform(0, 6), s=0.0001)
        weeds.append([o for o in e if o.parent is None])
    for k, x in enumerate((-35, -25, -15, -5.5, 15, 25, 35)): env.place("tree_small_02", (x, 7.4, 0.0), yaw=k*1.3, s=0.9+0.15*(k % 3))
    for k, x in enumerate(range(-43, 44, 4)):
        if abs(x) > 5: env.place("shrub_01" if k % 2 else "shrub_03", (x+0.5, 9.4, 0.0), yaw=k*0.9, s=0.9)
    env.place("fire_hydrant", (-9.6, -4.5, 0.18), yaw=0.3); env.place("painted_wooden_bench", (12.0, -4.8, 0.18), yaw=0.0)
    for x in (-13.5, 7.5): env.place("metal_trash_can", (x, -4.75, 0.18))
    lamps = []
    for lx in (-14, -4, 8, 22):
        cyl("lp", 0.08, 5.0, (lx, -4.7, 2.5), mat("lpm", (0.2, 0.2, 0.22), 0.4)); box("arm", (lx, -4.75, 4.9), (lx+1.0, -4.65, 5.0), mat("lpm2", (0.2, 0.2, 0.22), 0.4))
        sph("bulb", (lx+1.0, -4.7, 4.82), (0.22, 0.22, 0.12), emit_mat("bulbm", (1, 0.82, 0.5), 6.0), None, 12)
        pl = bpy.data.lights.new("pl", "POINT"); pl.energy = 250; pl.color = (1, 0.78, 0.5); pl.shadow_soft_size = 0.4; po = bpy.data.objects.new("pl", pl); sc.collection.objects.link(po); po.location = (lx+1.0, -4.7, 4.5); lamps.append(pl)
    # houses across the street (south side) so reverse angles are full
    for i, x in enumerate((-36, -24, -12, 0, 12, 24, 36)):
        wl = env.pbr(f"swall{i}", "brick_4" if i % 2 else "painted_plaster_wall", (1, 1, 1) if i % 2 else tuple(0.4+0.6*v for v in cols[(i+3) % 8]), 0.45); aging.append(tint_mix(wl, (0.4, 0.38, 0.35)))
        box("swall", (x-4, -16, 0), (x+4, -9, 5.2 + (i % 3)), wl, 0.05)
        for wx in (-2.2, 0, 2.2):
            for wz in (1.4, 3.6): box("swin", (x+wx-0.6, -9.06, wz), (x+wx+0.6, -8.98, wz+1.2), WINLIT, 0.02)
