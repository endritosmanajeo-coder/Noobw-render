"""NOOB W 'In this town' Ep4 — The sky whale.  python3 scene19.py stills t1,t2 | frames a b"""
import bpy, math, json, os, sys, random
from mathutils import Vector, Euler
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
from rbx import RChar, noob_full, cloth, dress, wood, HR, HH
from world import text3d
import env
TL = json.load(open(os.path.join(HERE, "timeline.json"))); AMP = json.load(open(os.path.join(HERE, "amp.json")))
L = {int(k): v for k, v in TL["lines"].items()}; D = {int(k): v for k, v in TL["dur"].items()}; EV = TL["ev"]; END = TL["end"]
HERO = Vector((0.0, 0.0, 0.0))

def box(name, a, b, m, bevel=0.03, parent=None):
    a, b = Vector(a), Vector(b); return rbox(name, tuple(b-a), tuple((a+b)/2), m, bevel, parent)
def cyl(name, r, h, loc, m, rot=(0, 0, 0), v=32, parent=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=h, location=loc, rotation=rot); o = bpy.context.object; o.name = name; o.data.materials.append(m); bpy.ops.object.shade_smooth()
    if parent: o.parent = parent
    return o
def cone(name, r1, r2, h, loc, m, rot=(0, 0, 0), v=32, parent=None):
    bpy.ops.mesh.primitive_cone_add(vertices=v, radius1=r1, radius2=r2, depth=h, location=loc, rotation=rot); o = bpy.context.object; o.name = name; o.data.materials.append(m); bpy.ops.object.shade_smooth()
    if parent: o.parent = parent
    return o
def emit_mat(name, col, strength):
    m = mat(name, col, 0.5); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = strength; return m
def glass_mat(name, tint=(0.85, 0.92, 1.0), rough=0.02):
    m = mat(name, tint, rough); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Transmission Weight"].default_value = 1.0; b.inputs["IOR"].default_value = 1.2; return m
def tint_mix(m, col):
    """returns a setter u->[0..1] that fades a material's base colour toward col (aging / fading paint)"""
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]; inp = b.inputs["Base Color"]
    if inp.is_linked: src = inp.links[0].from_socket
    else: rgb = nt.nodes.new("ShaderNodeRGB"); rgb.outputs[0].default_value = inp.default_value[:]; src = rgb.outputs[0]
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; nt.links.new(src, mx.inputs[6]); mx.inputs[7].default_value = (*col, 1); nt.links.new(mx.outputs[2], inp)
    return lambda u: mx.inputs[0].__setattr__("default_value", u)
def texture_img(path, size, draw):
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new("RGB", size, (250, 248, 240)); d = ImageDraw.Draw(im); F = lambda s: ImageFont.truetype(os.path.join(HERE, "Anton-Regular.ttf"), s)
    draw(im, d, F); im.save(path); return path
def plane_img(name, path, w, h, loc, rot, emit=0.0, parent=None, rough=0.8):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.name = name; o.scale = (w, h, 1)
    m = bpy.data.materials.new(name+"m"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = rough
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(path); nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    if emit: nt.links.new(t.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    o.data.materials.append(m)
    if parent: o.parent = parent
    return o, b

def main():
    mode = ARGS[0]; sc = setup(50 if mode == "stills" else 100)
    sun = bpy.data.objects["sun"]
    # ---------------- WORLD: day/dusk HDRI, night HDRI, deep space with stars ----------------
    w = sc.world; nt = w.node_tree; nt.nodes.clear(); Nn = nt.nodes; Lk = nt.links.new
    out = Nn.new("ShaderNodeOutputWorld"); tc = Nn.new("ShaderNodeTexCoord"); mp = Nn.new("ShaderNodeMapping"); Lk(tc.outputs["Generated"], mp.inputs[0]); mp.inputs["Rotation"].default_value = (0, 0, R(200))
    ed = Nn.new("ShaderNodeTexEnvironment"); ed.image = bpy.data.images.load(os.path.join(HERE, "assets", "hdri", "kloofendal_38d_partly_cloudy_puresky.hdr")); Lk(mp.outputs[0], ed.inputs[0])
    en = Nn.new("ShaderNodeTexEnvironment"); en.image = bpy.data.images.load(os.path.join(HERE, "assets", "hdri", "qwantani_night_puresky.hdr")); Lk(mp.outputs[0], en.inputs[0])
    warm = Nn.new("ShaderNodeMix"); warm.data_type = "RGBA"; warm.blend_type = "MULTIPLY"; Lk(ed.outputs["Color"], warm.inputs[6]); warm.inputs[7].default_value = (1.0, 0.62, 0.42, 1)
    bd = Nn.new("ShaderNodeBackground"); Lk(warm.outputs[2], bd.inputs[0]); bn = Nn.new("ShaderNodeBackground"); Lk(en.outputs["Color"], bn.inputs[0]); bn.inputs[1].default_value = 0.12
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
    def world(day_strength, night, space, warmth):
        bd.inputs[1].default_value = day_strength; m1.inputs[0].default_value = night; m2.inputs[0].default_value = space; warm.inputs[0].default_value = warmth
    # ---------------- NIGHT PROPS: lanterns, bunting, clouds ----------------
    lant = []
    for k in range(18):
        x = -26+k*3.1; y = 3.6 if k % 2 else -3.6
        lm = emit_mat(f"lantern{k}", [(1.0, 0.55, 0.2), (1.0, 0.35, 0.3), (1.0, 0.8, 0.35)][k % 3], 5.0)
        o = rbox("lantern", (0.35, 0.35, 0.45), (x, y, 5.2), lm, 0.08); lant.append(o)
    for y in (3.6, -3.6): cyl("lstring", 0.01, 56, (-0.5, y, 5.45), mat("lstr", (0.1, 0.1, 0.1), 0.6), rot=(0, R(90), 0), v=6)
    clouds = []; cmat = emit_mat("cloudm", (0.35, 0.4, 0.55), 0.0)
    ctex = bpy.data.textures.new("cloudtex", "CLOUDS"); ctex.noise_scale = 0.6
    for k in range(14):
        rr = random.Random(300+k); c = sph("cloud", (rr.uniform(-30, 30), rr.uniform(35, 70), rr.uniform(40, 48)), (rr.uniform(5, 9), rr.uniform(4, 7), rr.uniform(2, 3.5)), cmat, None, 24)
        dm = c.modifiers.new("dsp", "DISPLACE"); dm.texture = ctex; dm.strength = 1.6; clouds.append(c)
    glow = bpy.data.lights.new("cloudglow", "POINT"); glow.color = (0.55, 0.85, 1.0); glow.shadow_soft_size = 8; glo = bpy.data.objects.new("cloudglow", glow); sc.collection.objects.link(glo); glo.location = (0, 50, 42)
    moon = sph("moon", (-60, 160, 70), (6, 6, 6), emit_mat("moonm", (0.95, 0.95, 1.0), 6.0), None, 32)
    # ---------------- THE SKY WHALE ----------------
    W_ = empty("whale"); W_.scale = (1.7, 1.7, 1.7)
    def whale_mat(name, top, bot, rim_col, rim_k):
        m = bpy.data.materials.new(name); m.use_nodes = True; t_ = m.node_tree; bs_ = t_.nodes["Principled BSDF"]; bs_.inputs["Roughness"].default_value = 0.3
        tc_ = t_.nodes.new("ShaderNodeTexCoord"); sp_ = t_.nodes.new("ShaderNodeSeparateXYZ"); t_.links.new(tc_.outputs["Object"], sp_.inputs[0])
        mr_ = t_.nodes.new("ShaderNodeMapRange"); mr_.inputs[1].default_value = -1.6; mr_.inputs[2].default_value = 1.2; t_.links.new(sp_.outputs["Z"], mr_.inputs[0])
        cr_ = t_.nodes.new("ShaderNodeValToRGB"); cr_.color_ramp.elements[0].color = (*bot, 1); cr_.color_ramp.elements[1].color = (*top, 1); cr_.color_ramp.elements[0].position = 0.35; cr_.color_ramp.elements[1].position = 0.6
        t_.links.new(mr_.outputs[0], cr_.inputs[0]); t_.links.new(cr_.outputs[0], bs_.inputs["Base Color"])
        lw_ = t_.nodes.new("ShaderNodeLayerWeight"); lw_.inputs["Blend"].default_value = 0.25; rm_ = t_.nodes.new("ShaderNodeMath"); rm_.operation = "MULTIPLY"; rm_.inputs[1].default_value = rim_k
        t_.links.new(lw_.outputs["Facing"], rm_.inputs[0]); t_.links.new(rm_.outputs[0], bs_.inputs["Emission Strength"]); bs_.inputs["Emission Color"].default_value = (*rim_col, 1)
        return m, rm_
    wb, WHALE_RIM = whale_mat("whaleb", (0.04, 0.12, 0.38), (0.62, 0.78, 0.95), (0.35, 0.8, 1.0), 1.4)
    spot = emit_mat("whalespot", (0.5, 0.95, 1.0), 14.0); spot2 = emit_mat("whalespot2", (0.85, 0.6, 1.0), 10.0)
    body = empty("wbody", (0, 0, 0), W_)
    def blob(name, loc, scl, m, parent, seg=48):
        o = sph(name, loc, scl, m, parent, seg); sub = o.modifiers.new("sub", "SUBSURF"); sub.levels = 1; sub.render_levels = 1; return o
    # one smooth organic body: big rounded head, wide chest, long tapering tail stock
    blob("wbody_main", (0, -1.5, 0.0), (3.9, 10.5, 3.3), wb, body)
    blob("wbody_head", (0, -8.6, -0.15), (3.6, 4.8, 3.1), wb, body)
    blob("wbody_jaw", (0, -8.2, -1.35), (3.3, 4.6, 1.9), wb, body)
    for s_ in (-1, 1): rbox("wmouth", (0.08, 6.4, 0.1), (s_*3.05, -8.6, -1.05), mat("wmouthm", (0.02, 0.04, 0.1), 0.4), 0.03, body).rotation_euler = (R(-7), 0, R(s_*3))
    for k in range(7): rbox("wgroove", (0.12, 9.0, 0.08), (-1.8+0.6*k, -5.5, -3.05+0.12*abs(k-3)), mat("groove", (0.42, 0.55, 0.78), 0.5), 0.03, body)
    tail = empty("wtail", (0, 7.0, 0.1), body)
    blob("wtail_stock", (0, 2.8, 0.2), (2.2, 5.2, 1.9), wb, tail); blob("wtail_end", (0, 7.0, 0.35), (1.0, 2.6, 0.9), wb, tail)
    fluke = empty("wfluke", (0, 8.6, 0.4), tail)
    for s_ in (-1, 1):
        f = blob("wfl", (s_*2.8, 1.0, 0), (3.2, 1.4, 0.28), wb, fluke, 32); f.rotation_euler = (0, R(-s_*5), R(s_*28))
    flippers = []
    for s_ in (-1, 1):
        p = empty("wflip", (s_*3.4, -5.2, -1.5), body); f = blob("wflm", (s_*2.6, 0.6, -0.3), (3.4, 1.1, 0.25), wb, p, 32); f.rotation_euler = (0, R(s_*18), R(-s_*30)); flippers.append((p, s_))
    blob("wdorsal", (0, 4.5, 2.9), (0.3, 1.5, 0.9), wb, body, 24)
    for s_ in (-1, 1):  # big kind eye with highlight and a soft lid
        sph("weye", (s_*3.25, -9.0, 0.35), (0.2, 0.55, 0.55), mat("weyem", (0.01, 0.01, 0.02), 0.08), body, 20); sph("weyeg", (s_*3.4, -9.25, 0.58), (0.07, 0.16, 0.16), emit_mat("weyeh", (1, 1, 1), 4.0), body, 10)
    def on_ellipsoid(c, r, th, ph): return (c[0]+r[0]*math.sin(th)*math.cos(ph), c[1]+r[1]*math.cos(th), c[2]+r[2]*math.sin(th)*math.sin(ph))
    rr = random.Random(9)
    for row, ph in enumerate((R(25), R(50), R(75), R(105), R(130), R(155))):  # rows of glowing spots wrapping the back
        for k in range(14):
            th = 0.45+k*0.17; p_ = on_ellipsoid((0, -1.5, 0.0), (3.95, 10.55, 3.35), th, ph)
            sz = 0.2 if row in (2, 3) else 0.15; sph("wspot", p_, (sz, sz, sz), spot if (k+row) % 3 else spot2, body, 10)
    for k in range(9): th = 0.35+k*0.3; p_ = on_ellipsoid((0, 2.8, 0.2), (2.25, 5.25, 1.95), th, R(90)); sph("wtspot", p_, (0.14, 0.14, 0.14), spot, tail, 10)
    # ethereal halo around the whale
    halo_m = bpy.data.materials.new("whalehalo"); halo_m.use_nodes = True; ht = halo_m.node_tree; ht.nodes.clear(); ho = ht.nodes.new("ShaderNodeOutputMaterial")
    hlw = ht.nodes.new("ShaderNodeLayerWeight"); hlw.inputs["Blend"].default_value = 0.6; hem = ht.nodes.new("ShaderNodeEmission"); hem.inputs["Color"].default_value = (0.35, 0.75, 1.0, 1)
    hpw = ht.nodes.new("ShaderNodeMath"); hpw.operation = "POWER"; hpw.inputs[1].default_value = 5.0; ht.links.new(hlw.outputs["Facing"], hpw.inputs[0])
    hmm = ht.nodes.new("ShaderNodeMath"); hmm.operation = "MULTIPLY"; hmm.inputs[1].default_value = 0.0; ht.links.new(hpw.outputs[0], hmm.inputs[0])
    ht.links.new(hmm.outputs[0], hem.inputs["Strength"]); htr = ht.nodes.new("ShaderNodeBsdfTransparent"); had = ht.nodes.new("ShaderNodeAddShader")
    ht.links.new(hem.outputs[0], had.inputs[0]); ht.links.new(htr.outputs[0], had.inputs[1]); ht.links.new(had.outputs[0], ho.inputs["Surface"])
    HALO_K = hmm
    sph("whalehalo", (0, -2.5, -0.1), (4.5, 12.6, 3.9), halo_m, body, 32)
    # sparkle trail
    trail = [sph("sparkle", (0, 0, -900), (0.12, 0.12, 0.12), spot, None, 8) for k in range(36)]
    seat = empty("wseat", (0, -3.5, 3.25), body)
    wl = bpy.data.lights.new("whalelight", "POINT"); wl.color = (0.4, 0.8, 1.0); wl.energy = 0; wl.shadow_soft_size = 6; wlo = bpy.data.objects.new("whalelight", wl); sc.collection.objects.link(wlo); wlo.parent = W_; wlo.location = (0, 0, -6)
    BABY = empty("babywhale"); rbox("bb", (1.2, 3.2, 1.0), (0, 0, 0), wb, 0.4, BABY); rbox("bbt", (1.6, 0.6, 0.15), (0, 1.9, 0.1), wb, 0.08, BABY)
    for k in range(8): sph("bbs", (rr.uniform(-0.4, 0.4), rr.uniform(-1.4, 1.4), 0.45), (0.06, 0.06, 0.06), spot, BABY, 6)
    # ---------------- bench, hat, note ----------------
    BENCH = Vector((2.5, 4.55, 0.18)); bw = wood("benchwood"); bmet = mat("benchmetal", (0.1, 0.1, 0.11), 0.4)
    box("bseat", BENCH+Vector((-1.7, -0.45, 0.82)), BENCH+Vector((1.7, 0.45, 0.95)), bw, 0.03); box("bback", BENCH+Vector((-1.7, 0.42, 0.95)), BENCH+Vector((1.7, 0.55, 1.95)), bw, 0.03)
    for x in (-1.5, 1.5):
        box("bleg", BENCH+Vector((x-0.06, -0.4, 0)), BENCH+Vector((x+0.06, 0.5, 0.82)), bmet, 0.01); box("barm", BENCH+Vector((x-0.08, -0.45, 1.25)), BENCH+Vector((x+0.08, 0.5, 1.35)), bmet, 0.02)
    hatm = mat("hatm", (0.3, 0.2, 0.12), 0.6); hatband = mat("hatband", (0.12, 0.08, 0.05), 0.5)
    HAT = empty("hat"); cyl("hatbrim", 0.42, 0.04, (0, 0, 0), hatm, parent=HAT); cyl("hatcrown", 0.27, 0.3, (0, 0, 0.17), hatm, parent=HAT); cyl("hatbnd", 0.275, 0.07, (0, 0, 0.07), hatband, parent=HAT)
    def notef(im, d, F):
        d.rectangle((0, 0, 520, 380), fill=(250, 244, 222)); d.text((260, 90), "YOUR TURN...", font=F(70), fill=(40, 40, 70), anchor="mm")
        d.text((260, 200), "IN 100 YEARS", font=F(78), fill=(40, 120, 200), anchor="mm"); d.text((260, 310), "- Grandpa", font=F(44), fill=(40, 40, 70), anchor="mm")
    NOTE, _ = plane_img("note", texture_img(os.path.join(HERE, "note.png"), (520, 380), notef), 0.42, 0.31, (0, 0, -900), (0, 0, 0))
    # ---------------- CAST ----------------
    GPA = RChar("gpa", (0.98, 0.79, 0.12), (0.45, 0.28, 0.16), (0.42, 0.42, 0.45), "npc", hair=(0.88, 0.88, 0.88), face_kind="old")
    dress(GPA, cloth("cardigan", (0.5, 0.3, 0.17), "knit", 0.8), cloth("gpants", (0.4, 0.4, 0.43), "denim", 0.8))
    for o in GPA.head.children:  # keep grandpa's face clear: no fringe, no front tufts
        if "fringe" in o.name or ("tuft" in o.name and o.location.y < -0.12): o.hide_render = True
    pass  # no glasses: keep his eyes visible
    KID = noob_full("kid"); KID.root.scale = (0.72, 0.72, 0.72)
    BULLY = RChar("bully", (0.95, 0.8, 0.65), (0.85, 0.15, 0.15), (0.15, 0.15, 0.2), "npc", hair=(0.1, 0.07, 0.05)); BULLY.root.scale = (0.72, 0.72, 0.72)
    WOMAN = RChar("woman", (0.55, 0.36, 0.24), (0.3, 0.55, 0.85), (0.2, 0.2, 0.25), "npc", hair=(0.08, 0.06, 0.05))
    specs = [((0.95, 0.8, 0.65), (0.85, 0.3, 0.3), (0.2, 0.2, 0.3), (0.25, 0.15, 0.07)), ((0.98, 0.79, 0.12), (1.0, 0.82, 0.15), (0.2, 0.2, 0.25), None),
             ((0.9, 0.72, 0.58), (0.25, 0.6, 0.3), (0.35, 0.3, 0.25), (0.6, 0.35, 0.1)), ((0.98, 0.79, 0.12), (0.5, 0.3, 0.8), (0.15, 0.15, 0.2), None),
             ((0.8, 0.6, 0.45), (0.95, 0.95, 0.95), (0.2, 0.25, 0.45), (0.1, 0.08, 0.06)), ((0.95, 0.85, 0.75), (0.3, 0.7, 0.85), (0.4, 0.4, 0.42), (0.85, 0.6, 0.2)),
             ((0.55, 0.36, 0.24), (0.95, 0.5, 0.2), (0.25, 0.25, 0.3), (0.05, 0.04, 0.03)), ((0.98, 0.79, 0.12), (0.2, 0.75, 0.6), (0.3, 0.3, 0.35), None)]
    folk = [RChar(f"folk{k}", *sp_[:3], "npc", hair=sp_[3]) for k, sp_ in enumerate(specs)]
    SPOTS = [(-6.5, -3.9), (-4.0, -4.3), (-1.4, -3.8), (0.2, -4.4), (5.4, -3.9), (7.6, -4.2), (-8.6, 3.9), (8.8, 4.1)]
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24
    FAR = Vector((0, 0, -900))
    def walk(ph, amp=28): s_ = math.sin(ph); return (amp*s_, 0, -6), (-amp*s_, 0, 6), -amp*1.1*s_, amp*1.1*s_
    def push(a, b, u): return Vector(a).lerp(Vector(b), ease(u))
    def mouth(ch, who, t):
        f = min(int(t*FPS), len(AMP[who])-1); ch.mouth(AMP[who][f], (t % 3.7) < 0.09)
    def yaw_to(a, b): v = Vector(b)-Vector(a); return math.degrees(math.atan2(v.x, -v.y))
    WREST = Vector((BENCH.x+0.5, 12.5, 14.0))
    def whale_at(t):
        """out of the clouds, gliding sideways over the rooftops, settling above the lawn behind the bench, then up into the stars"""
        e = EV
        if t < e["glow"]+0.6: return Vector((0, 0, -900)), -90, 0.0
        if t < e["land"]:
            u = ramp(t, e["glow"]+0.6, e["land"]); p0 = Vector((46, 48, 42)); p1 = Vector((26, 26, 24)); p2 = WREST+Vector((16, 0, 4)); p3 = WREST
            q = ease(u); p = (1-q)**3*p0+3*(1-q)**2*q*p1+3*(1-q)*q**2*p2+q**3*p3; return p, -90, q
        if t < e["ride"]: return WREST+Vector((0, 0, 0.25*math.sin(t*1.3))), -90, 1.0
        u = ramp(t, e["ride"]+2.0, e["after"]+2.0); return WREST.lerp(Vector((-40, 90, 95)), ease(u)**1.4), lerp(-90, -150, ease(u)), 1.0-u

    def frame(t):
        e = EV
        for b_ in boards: b_.hide_render = True
        world(0.03, 1.0, 0.0, 0.3); sun.data.energy = 0.35; sun.data.color = (0.6, 0.7, 1.0); sun.rotation_euler = (R(50), 0, R(140))
        for pl in lamps: pl.energy = 300
        WINLIT.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 3.0
        gl_ = ease(ramp(t, e["glow"]-0.5, e["glow"]+2.0))*(1-0.7*ease(ramp(t, e["after"], e["after"]+3)))
        glow.energy = 2.5e5*gl_; cmat.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.05+1.4*gl_
        wp, wy, wq = whale_at(t); W_.location = wp; W_.rotation_euler = (R(4*math.sin(t*0.7)), R(3*math.sin(t*0.5)), R(wy)); pass
        tail.rotation_euler = (R(12*math.sin(t*1.6)), 0, 0); fluke.rotation_euler = (R(10*math.sin(t*1.6-0.8)), 0, 0)
        for p, s_ in flippers: p.rotation_euler = (0, R(s_*14*math.sin(t*1.2)), 0)
        wl.energy = 0 if t < e["glow"] else 4000
        WHALE_RIM.inputs[1].default_value = 1.4+0.4*math.sin(t*2.0); HALO_K.inputs[1].default_value = 0.0 if t < e["glow"]+0.6 else 1.0+0.3*math.sin(t*1.5)
        for k, sp_o in enumerate(trail):
            tb = t-0.08*(k+1)
            if t < e["glow"]+0.8 or tb < e["glow"]+0.7: sp_o.location = FAR; continue
            pk, _, _ = whale_at(tb); rr_ = random.Random(k); sp_o.location = pk+Vector((rr_.uniform(-2, 2)+14*1.0*(0 if k < 0 else 0), rr_.uniform(-2, 2), rr_.uniform(-2, 2))); s__ = 0.15*(1-k/36)+0.03; sp_o.scale = (s__, s__, s__)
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
            if t >= e["land"]: yaw = yaw_to((sx, sy, 0.18), BENCH); look = 10
            ch.pose((sx+dx, sy, 0.18), yaw if not (0.02 < leave < 0.98 and k in (0, 2, 5)) else (-90 if k != 5 else 90), armL=aL, armR=aR, legL=l1, legR=l2, head=(look, 0, 0))
            ch.set_expr("shock" if t >= e["glow"]+1.0 else ("happy" if t < e["night"] else "neutral")); ch.mouth(0, (t+k) % 4.1 < 0.1)
        # grandpa + kid on the bench by default
        sitG = BENCH+Vector((0.55, 0.12, -0.05)); sitK = BENCH+Vector((-0.6, 0.12, 0.23))
        GPA.pose(tuple(sitG), 0, armL=(-40, 0, -6), armR=(-40, 0, 6), legL=-85, legR=-85, head=(28 if up else 0, 0, 0)); GPA.set_expr("oldsmile" if t < e["night"] or t >= e["glow"] else "neutral"); mouth(GPA, "gpa", t)
        HAT.location = GPA.head.matrix_world.translation if False else FAR
        KID.pose(tuple(sitK), 0, armL=(-40, 0, -6), armR=(-40, 0, 6), legL=-85, legR=-85, head=(-10 if t < e["night"] else 25, 0, -25 if L[2]-0.3 < t < L[3]+1 else 0)); KID.set_expr("sad" if L[2]-0.3 < t < L[4]+3 else "happy"); mouth(KID, "kid", t)
        fstop = 0; shake = 0
        if t < L[1]-0.3:  # S1: crane down from the stars to the lantern-lit street
            u = ramp(t, 0, L[1]-0.3); loc = push((2.8, -8.4, 1.6), (2.8, -6.8, 2.5), u); tgt = push((-30, 120, 60), (BENCH.x, BENCH.y, 1.7), ease(ramp(t, 1.5, L[1]-0.3))); lens = lerp(18, 24, u)
            BULLY.pose((BENCH.x-2.6, 2.4, 0.06), 30, armL=(-10, 0, -6), armR=(-10, 0, 6)); BULLY.set_expr("smug"); BULLY.mouth(0)
        elif t < L[2]-0.2:  # S2: the bully laughs and points at grandpa
            BULLY.pose((BENCH.x-2.6, 2.4, 0.06), 40, armR=(-95, 0, 8), armL=(-10, 0, -6), head=(0, 0, 6*math.sin(t*9))); BULLY.set_expr("smug"); mouth(BULLY, "bully", t)
            uu = ramp(t, L[1]-0.3, L[2]-0.2); bp = Vector((BENCH.x-2.6, 2.4, 0)); loc = push(bp+Vector((1.6, -2.2, 1.3)), bp+Vector((1.4, -1.9, 1.25)), uu); tgt = bp+Vector((0, 0, 1.55)); lens = 30; fstop = 2.8
        elif t < L[3]-0.2:  # S3: the kid looks up at grandpa
            BULLY.pose((BENCH.x-3.6, 1.4, 0.06), 200, armL=(-10, 0, -6), armR=(-10, 0, 6)); BULLY.set_expr("smug")
            uu = ramp(t, L[2]-0.2, L[3]-0.2); kp = sitK+Vector((0, 0, 0)); loc = push(kp+Vector((0.4, -2.3, 1.75)), kp+Vector((0.35, -2.0, 1.7)), uu); tgt = kp+Vector((0, 0, 1.75)); lens = 32; fstop = 2.8
        elif t < e["night"]-0.2:  # S4: grandpa remembers; he looks up at the sky on "for me"
            uu = ramp(t, L[3]-0.2, e["night"]-0.2); gp = sitG; loc = push(gp+Vector((-0.9, -2.4, 2.4)), gp+Vector((-0.7, -2.0, 2.35)), uu); tgt = gp+Vector((0, 0, 2.45)); lens = 32; fstop = 2.8
            if t > L[4]+1.0: GPA.pose(tuple(sitG), 0, armL=(-40, 0, -6), armR=(-40, 0, 6), legL=-85, legR=-85, head=(30, 0, 0)); GPA.set_expr("oldsmile")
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
                uu = ramp(t, e["whale"], L[9]-0.5); loc = push((BENCH.x-6, -7, 1.8), (BENCH.x-5, -6.4, 2.2), uu); tgt = W_.location.lerp(Vector((BENCH.x, 4, 3)), 0.3); lens = 16
            elif t >= L[9]+1.4:  # wide: the whale settles over grandpa's house, the town below in awe
                uu = ramp(t, L[9]+1.4, L[10]-0.4); loc = push((BENCH.x+2.0, -9.5, 1.6), (BENCH.x+1.5, -8.6, 2.0), uu); tgt = Vector((BENCH.x, 6, 7.5)).lerp(W_.location, 0.35); lens = 15
            else:  # the kid's face, lit blue
                uu = ramp(t, L[9]-0.5, L[10]-0.4); kp = sitK; loc = push(kp+Vector((0.2, -1.9, 1.35)), kp+Vector((0.15, -1.6, 1.3)), uu); tgt = kp+Vector((0, 0, 1.75)); lens = 30; fstop = 2.8
                KID.set_expr("shock")
        elif t < L[11]-0.3:  # S10: the whale lands beside the bench — grandpa stands: "Told you."
            st_ = ease(ramp(t, L[10]-0.6, L[10]+0.4)); gp = BENCH+Vector((0.6, -0.4, 0.0))
            GPA.pose(tuple(sitG.lerp(gp, st_)), 0, armL=(-10, 0, -6), armR=(-10, 0, 6), legL=-85*(1-st_), legR=-85*(1-st_), head=(10, 0, 0)); GPA.set_expr("oldsmile"); mouth(GPA, "gpa", t)
            KID.set_expr("shock")
            uu = ramp(t, L[10]-0.4, L[11]-0.3); loc = push(BENCH+Vector((0.6, -5.4, 1.9)), BENCH+Vector((0.5, -4.8, 1.85)), uu); tgt = BENCH+Vector((0.0, -0.3, 2.1)); lens = 22
        elif t < e["ride"]:  # S11: goodbye hug; "where are you going?" "Home."
            gp = BENCH+Vector((0.6, -0.4, 0.0)); kp = BENCH+Vector((-0.3, -0.45, 0.06))
            hug = ease(ramp(t, L[11]+0.4, L[11]+1.0))*(1-ease(ramp(t, L[12]-0.7, L[12]-0.2)))
            GPA.pose(tuple(gp), -45, armL=(lerp(-10, -70, hug), 0, lerp(-6, 30, hug)), armR=(lerp(-10, -70, hug), 0, lerp(6, -30, hug)), lean=12*hug, head=(18, 0, 0)); GPA.set_expr("oldsmile"); mouth(GPA, "gpa", t)
            KID.pose(tuple(kp), 45, armL=(lerp(-10, -100, hug), 0, lerp(-6, 30, hug)), armR=(lerp(-10, -100, hug), 0, lerp(6, -30, hug)), head=(-25, 0, 0)); KID.set_expr("cry" if t > L[12]-0.3 else "sad"); mouth(KID, "kid", t)
            if t < L[12]-0.3:  # grandpa's face
                uu = ramp(t, L[11]-0.3, L[12]-0.3); loc = push(gp+Vector((-0.9, -2.5, 2.35)), gp+Vector((-0.8, -2.2, 2.3)), uu); tgt = gp+Vector((0, 0, 2.35)); lens = 30; fstop = 2.8
            elif t < L[13]-0.3:  # the kid crying
                uu = ramp(t, L[12]-0.3, L[13]-0.3); loc = push(kp+Vector((0.8, -2.2, 1.45)), kp+Vector((0.7, -1.9, 1.4)), uu); tgt = kp+Vector((0, 0, 1.65)); lens = 30; fstop = 2.8
            else:  # "Home." — grandpa smiles up at the whale
                GPA.pose(tuple(gp), 15, armL=(-10, 0, -6), armR=(-10, 0, 6), head=(30, 0, 0)); GPA.set_expr("oldsmile")
                uu = ramp(t, L[13]-0.3, e["ride"]); loc = push(gp+Vector((0.6, -2.6, 1.4)), gp+Vector((0.5, -2.2, 1.35)), uu); tgt = gp+Vector((-0.5, 0.5, 3.3)); lens = 22
        elif t < e["after"]:  # S12: up into the stars, grandpa waving from the whale's back
            bpy.context.view_layer.update(); sp_ = seat.matrix_world.translation
            fl = 1.0; gp0 = BENCH+Vector((0.6, -0.4, 0.0)); GPA.pose(tuple(gp0.lerp(sp_+Vector((0, 0, -0.45)), fl)), lerp(15, W_.rotation_euler.z*180/math.pi+180, fl), armL=(-160+20*math.sin(t*6), 0, -15), armR=(-40, 0, 6), legL=-85*fl, legR=-85*fl, head=(-15, 0, 0)); GPA.set_expr("happy")
            KID.pose((BENCH.x-0.3, BENCH.y-1.0, 0.18), 0, armL=(-150+20*math.sin(t*6), 0, -15), armR=(-10, 0, 6), head=(35, 0, 0)); KID.set_expr("tender")
            uu = ramp(t, e["ride"], e["after"]); bpy.context.view_layer.update(); sp2 = seat.matrix_world.translation
            if t < e['ride']+2.6: kp_ = Vector((BENCH.x-0.3, BENCH.y-1.0, 0.18)); loc = push(kp_+Vector((0.5, -2.2, 1.0)), kp_+Vector((0.45, -1.9, 0.95)), ramp(t, e['ride'], e['ride']+2.6)); tgt = kp_+Vector((0, 0, 1.75)); lens = 28; fstop = 2.8
            else: loc = sp2+Vector((11, -9, 3.2)); tgt = sp2+Vector((0, 0, 0.6)); lens = 28
        else:  # S13: the hat and the note on the bench; the kid reads it; a baby whale crosses the moon
            GPA.root.location = FAR
            HAT.location = BENCH+Vector((0.6, 0.0, 0.97)); HAT.rotation_euler = (0, 0, R(20))
            kp = BENCH+Vector((-0.6, -0.5, 0.06))
            KID.pose(tuple(kp), 0 if t < e["note"] else 0, armL=(-75, 0, 10), armR=(-75, 0, -10), head=(14, 0, 0)); KID.set_expr("tender" if t < L[15] else "happy")
            bpy.context.view_layer.update(); hl = KID.hand["L"].matrix_world.translation; hr = KID.hand["R"].matrix_world.translation
            NOTE.location = (hl+hr)/2+Vector((0, -0.12, 0.18)); NOTE.rotation_euler = (R(65), 0, 0)
            if t < e["note"]:
                uu = ramp(t, e["after"], e["note"]); loc = push(BENCH+Vector((0.7, -2.8, 2.2)), BENCH+Vector((0.65, -2.4, 2.0)), uu); tgt = BENCH+Vector((0.5, 0.0, 1.1)); lens = 26
            elif t < L[15]+2.4:  # reading the note
                uu = ramp(t, e["note"], L[15]+2.4); loc = push(kp+Vector((0.25, -1.0, 1.65)), kp+Vector((0.22, -0.85, 1.6)), uu); tgt = NOTE.location; lens = 30
            else:  # the kid looks up — baby whale across the moon
                uu = ramp(t, L[15]+2.4, END); loc = push(kp+Vector((0.8, -2.4, 1.0)), kp+Vector((0.7, -2.0, 0.95)), uu); tgt = kp+Vector((0, 0, 1.9)).lerp(Vector((-30, 120, 60)), 0.12); lens = 22
                KID.pose(tuple(kp), 0, armL=(-30, 0, 10), armR=(-75, 0, -10), head=(-25, 0, 0)); KID.set_expr("happy")
        if t < e["after"]: bpy.context.view_layer.update(); gh = GPA.head.matrix_world; HAT.location = gh @ Vector((0, 0.02, 0.36)); HAT.rotation_euler = gh.to_euler()
        for lo_ in lant: lo_.hide_render = (lo_.location-Vector(loc)).length < 7.0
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
