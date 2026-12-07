"""NOOB W 'In this town' Ep3 — One minute in space is ten years at home.  python3 scene18.py stills t1,t2 | frames a b"""
import bpy, math, json, os, sys, random
from mathutils import Vector, Euler
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
from rbx import RChar, noob_full, cloth, dress, wood, HR, HH
from world import text3d
import env
TL = json.load(open(os.path.join(HERE, "timeline.json"))); AMP = json.load(open(os.path.join(HERE, "amp.json")))
L = {int(k): v for k, v in TL["lines"].items()}; D = {int(k): v for k, v in TL["dur"].items()}; EV = TL["ev"]; END = TL["end"]
SPACE = Vector((5000.0, 0.0, 0.0)); HERO = Vector((0.0, 0.0, 0.0)); PAD = Vector((14.0, 64.0, 0.0)); HOSP = Vector((-46.0, 22.0, 4.2))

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

def drawing(path, aged=False):
    """the son's crayon drawing: COME BACK DAD, a rocket, two noobs holding hands"""
    def dr(im, d, F):
        import random as r_; rr = r_.Random(4)
        if aged:
            d.rectangle((0, 0, 600, 450), fill=(222, 205, 160))
            for k in range(30): x, y = rr.randint(0, 600), rr.randint(0, 450); d.ellipse((x, y, x+rr.randint(20, 70), y+rr.randint(10, 40)), fill=(205, 186, 140))
        def crayon(pts, col, w=9):
            d.line(pts, fill=col, width=w, joint="curve")
        d.text((300, 62), "COME BACK DAD", font=F(70), fill=(225, 60, 50) if not aged else (170, 80, 60), anchor="mm")
        cx = 470; crayon([(cx, 360), (cx, 170)], (120, 120, 140), 34); d.polygon([(cx-17, 170), (cx+17, 170), (cx, 120)], fill=(225, 60, 50))
        d.polygon([(cx-17, 330), (cx-40, 370), (cx-17, 360)], fill=(225, 60, 50)); d.polygon([(cx+17, 330), (cx+40, 370), (cx+17, 360)], fill=(225, 60, 50))
        crayon([(cx-10, 375), (cx, 420), (cx+10, 375)], (255, 160, 30), 8)
        for (x, s, c) in ((130, 1.0, (240, 200, 40)), (230, 0.7, (240, 200, 40))):
            d.rectangle((x-30*s, 380-170*s, x+30*s, 380-140*s+30*s), fill=c)                      # head
            d.rectangle((x-35*s, 380-110*s, x+35*s, 380-40*s), fill=(40, 110, 220))               # body
            d.rectangle((x-30*s, 380-40*s, x+30*s, 380), fill=(80, 180, 60))                     # legs
            d.ellipse((x-12*s, 380-155*s, x-4*s, 380-145*s), fill=(20, 20, 20)); d.ellipse((x+4*s, 380-155*s, x+12*s, 380-145*s), fill=(20, 20, 20))
            d.arc((x-14*s, 380-150*s, x+14*s, 380-128*s), 20, 160, fill=(20, 20, 20), width=4)
            d.ellipse((x-40*s, 380-165*s, x-26*s, 380-140*s), fill=(255, 130, 20)); d.ellipse((x+26*s, 380-165*s, x+40*s, 380-140*s), fill=(255, 130, 20))
        crayon([(165, 290), (195, 300)], (240, 200, 40), 12)
        for k in range(5): x = 60+k*35; d.line([(x, 120), (x+10, 108)], fill=(255, 200, 0), width=5)
        crayon([(40, 430), (560, 430)], (80, 180, 60), 10)
    return texture_img(path, (600, 450), dr)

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
    # future: tall glass towers rise behind the houses
    towers = []
    tglass = mat("towerglass", (0.35, 0.5, 0.65), 0.08); tglass.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.7
    for k, (tx, ty, th, tw) in enumerate(((-28, 34, 38, 9), (-8, 44, 52, 10), (18, 38, 30, 8), (38, 30, 44, 9), (-66, 46, 26, 8), (52, 46, 60, 11), (2, 70, 70, 12))):
        root = empty("tower", (tx, ty, 0)); rbox("tw", (tw, tw, th), (0, 0, th/2), tglass, 0.2, root)
        for j in range(int(th/4)): rbox("tband", (tw+0.1, tw+0.1, 0.25), (0, 0, 2+j*4), mat("tband", (0.85, 0.88, 0.9), 0.3), 0.02, root)
        rbox("tlit", (tw-0.6, tw+0.12, th*0.8), (0, 0, th*0.45), emit_mat("tlitm", (0.95, 0.85, 0.6), 0.6), 0.1, root)
        root.scale = (1, 1, 0.0001); towers.append(root)
    # ---------------- ROCKET + launch tower ----------------
    rk = empty("rocket", PAD+Vector((0, 0, 2.6))); rw = mat("rocketw", (0.93, 0.93, 0.95), 0.35); ro = mat("rocketo", (1.0, 0.45, 0.08), 0.4); rb = mat("rocketb", (0.12, 0.3, 0.75), 0.4)
    cyl("rbody", 1.6, 18, (0, 0, 11), rw, parent=rk); cone("rnose", 1.6, 0.0, 5.5, (0, 0, 22.75), rw, parent=rk)
    for z in (6, 15): cyl("rband", 1.62, 0.8, (0, 0, z), ro, parent=rk)
    cyl("rbandb", 1.62, 0.5, (0, 0, 18.5), rb, parent=rk)
    for k in range(4):
        a = k*math.pi/2; f = rbox("fin", (0.25, 2.6, 3.4), (2.4*math.cos(a), 2.4*math.sin(a), 3.2), ro, 0.05, rk); f.rotation_euler = (0, 0, a+math.pi/2)
    cone("nozzle", 0.9, 1.3, 1.6, (0, 0, 1.2), mat("nozm", (0.2, 0.2, 0.22), 0.3), parent=rk)
    wlogo = text3d("W", (0, -1.62, 12.5), 2.2, mat("rlogo", (0.12, 0.3, 0.75), 0.4), parent=rk); wlogo.data.extrude = 0.02
    flame = empty("flame", (0, 0, 0.4), rk); fm = emit_mat("flamem", (1.0, 0.6, 0.15), 25.0); fm2 = emit_mat("flamem2", (1.0, 0.92, 0.7), 40.0)
    cone("fl1", 1.1, 0.1, 7.0, (0, 0, -3.5), fm, rot=(math.pi, 0, 0), parent=flame); cone("fl2", 0.6, 0.05, 4.0, (0, 0, -2.0), fm2, rot=(math.pi, 0, 0), parent=flame)
    flame_light = bpy.data.lights.new("fll", "POINT"); flame_light.color = (1, 0.6, 0.25); flo = bpy.data.objects.new("fll", flame_light); sc.collection.objects.link(flo); flo.parent = rk; flo.location = (0, 0, -3)
    smoke = []; smm = emit_mat("smoke", (0.95, 0.93, 0.9), 0.12); smm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 1.0
    ctex = bpy.data.textures.new("smoketex", "CLOUDS"); ctex.noise_scale = 0.45
    for k in range(46):
        rr = random.Random(100+k); s = sph("smoke", PAD+Vector((rr.uniform(-1, 1), rr.uniform(-1, 1), 0.5)), (1, 1, 1), smm, None, 24)
        dm = s.modifiers.new("dsp", "DISPLACE"); dm.texture = ctex; dm.strength = 0.7; dm.mid_level = 0.5
        smoke.append((s, rr.uniform(0, 6.28), rr.uniform(4, 14), rr.uniform(0.0, 1.4), rr.uniform(3.0, 6.0)))
    tw_m = mat("towerm", (0.75, 0.2, 0.12), 0.5)
    for k in range(7):
        for (dx, dy) in ((-5.0, -1.2), (-5.0, 1.2), (-7.4, -1.2), (-7.4, 1.2)): box("lat", PAD+Vector((dx-0.12, dy-0.12, k*4)), PAD+Vector((dx+0.12, dy+0.12, k*4+4)), tw_m, 0.02)
        box("latx", PAD+Vector((-7.5, -1.3, k*4+3.8)), PAD+Vector((-4.9, 1.3, k*4+4.0)), tw_m, 0.02)
    box("padbase", PAD+Vector((-10, -8, -0.1)), PAD+Vector((8, 8, 0.4)), mat("padm", (0.5, 0.5, 0.5), 0.8), 0.05)
    for (dx, dy) in ((-2.4, -2.4), (2.4, -2.4), (-2.4, 2.4), (2.4, 2.4)): box("stand", PAD+Vector((dx-0.4, dy-0.4, 0.4)), PAD+Vector((dx+0.4, dy+0.4, 2.7)), mat("standm", (0.35, 0.35, 0.37), 0.5), 0.03)
    # ---------------- SPACE ----------------
    em = bpy.data.materials.new("earthm"); em.use_nodes = True; ent = em.node_tree; eb = ent.nodes["Principled BSDF"]; eb.inputs["Roughness"].default_value = 0.6
    etc = ent.nodes.new("ShaderNodeTexCoord"); nz = ent.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.2; nz.inputs["Detail"].default_value = 12; ent.links.new(etc.outputs["Object"], nz.inputs["Vector"])
    cr = ent.nodes.new("ShaderNodeValToRGB"); E_ = cr.color_ramp.elements; E_[0].position = 0.5; E_[0].color = (0.01, 0.05, 0.2, 1); E_[1].position = 0.56; E_[1].color = (0.12, 0.28, 0.08, 1)
    e3 = cr.color_ramp.elements.new(0.65); e3.color = (0.55, 0.45, 0.25, 1); ent.links.new(nz.outputs["Fac"], cr.inputs[0]); ent.links.new(cr.outputs[0], eb.inputs["Base Color"])
    earth = sph("earth", SPACE+Vector((0, 0, -620)), (600, 600, 600), em, None, 96)
    cm = bpy.data.materials.new("cloudm"); cm.use_nodes = True; cnt = cm.node_tree; cb = cnt.nodes["Principled BSDF"]; cb.inputs["Base Color"].default_value = (1, 1, 1, 1)
    ctc = cnt.nodes.new("ShaderNodeTexCoord"); cnz = cnt.nodes.new("ShaderNodeTexNoise"); cnz.inputs["Scale"].default_value = 5; cnz.inputs["Detail"].default_value = 10; cnt.links.new(ctc.outputs["Object"], cnz.inputs["Vector"])
    cmr = cnt.nodes.new("ShaderNodeMapRange"); cmr.inputs[1].default_value = 0.56; cmr.inputs[2].default_value = 0.75; cmr.inputs[4].default_value = 0.85; cnt.links.new(cnz.outputs["Fac"], cmr.inputs[0]); cnt.links.new(cmr.outputs[0], cb.inputs["Alpha"])
    clouds = sph("clouds", SPACE+Vector((0, 0, -620)), (603, 603, 603), cm, None, 96)
    am = bpy.data.materials.new("atmom"); am.use_nodes = True; ant = am.node_tree; ant.nodes.clear(); ao = ant.nodes.new("ShaderNodeOutputMaterial")
    lw = ant.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35; aem = ant.nodes.new("ShaderNodeEmission"); aem.inputs["Color"].default_value = (0.3, 0.6, 1.0, 1)
    amr = ant.nodes.new("ShaderNodeMath"); amr.operation = "MULTIPLY"; amr.inputs[1].default_value = 0.9; ant.links.new(lw.outputs["Facing"], amr.inputs[0]); ant.links.new(amr.outputs[0], aem.inputs["Strength"])
    tr = ant.nodes.new("ShaderNodeBsdfTransparent"); ad = ant.nodes.new("ShaderNodeAddShader"); ant.links.new(aem.outputs[0], ad.inputs[0]); ant.links.new(tr.outputs[0], ad.inputs[1]); ant.links.new(ad.outputs[0], ao.inputs["Surface"])
    atmo = sph("atmo", SPACE+Vector((0, 0, -620)), (612, 612, 612), am, None, 96)
    cap = empty("capsule", SPACE); capm = mat("capm", (0.92, 0.92, 0.94), 0.35)
    cone("capbody", 2.2, 1.1, 3.2, (0, 0, 0), capm, rot=(0, R(90), 0), parent=cap); cyl("capnose", 1.1, 0.9, (2.0, 0, 0), capm, rot=(0, R(90), 0), parent=cap)
    cyl("capheat", 2.25, 0.4, (-1.8, 0, 0), mat("heat", (0.25, 0.18, 0.12), 0.7), rot=(0, R(90), 0), parent=cap)
    for k in range(2):
        p = rbox("panel", (4.5, 0.06, 1.6), (-0.6, (k*2-1)*4.2, 0), mat("solar", (0.08, 0.12, 0.35), 0.15), 0.02, cap)
        rbox("strut", (0.12, 2.2, 0.12), (-0.6, (k*2-1)*2.0, 0), capm, 0.02, cap)
    capwin = cyl("capwin", 0.55, 0.06, (0.2, -1.66, 0.35), emit_mat("capwinm", (1.0, 0.85, 0.6), 1.5), rot=(R(90), 0, R(-8)), parent=cap)
    text3d("W", (0.2, -1.62, -0.6), 0.7, mat("caplogo", (0.12, 0.3, 0.75), 0.4), rot=(R(90), 0, R(-8)), parent=cap)
    # capsule interior (for the window shot): small cockpit around the noob
    cock = empty("cockpit", SPACE+Vector((0, 120, 0))); cpm = mat("cockm", (0.75, 0.76, 0.8), 0.4)
    box("cockfloor", (-3, -3, -0.1), (3, 3, 0), cpm, 0.02, cock); box("cockback", (-3, 2.6, 0), (3, 3, 4), cpm, 0.02, cock)
    for sx in (-1, 1): box("cockside", (sx*3-0.2, -3, 0), (sx*3+0.2, 3, 4), cpm, 0.02, cock)
    box("cockroof", (-3, -3, 4), (3, 3, 4.3), cpm, 0.02, cock)
    box("cockfrontL", (-3, -3.2, 0), (-1.1, -2.8, 4), cpm, 0.02, cock); box("cockfrontR", (1.1, -3.2, 0), (3, -2.8, 4), cpm, 0.02, cock)
    box("cockfrontB", (-1.1, -3.2, 0), (1.1, -2.8, 1.4), cpm, 0.02, cock); box("cockfrontT", (-1.1, -3.2, 3.6), (1.1, -2.8, 4), cpm, 0.02, cock)
    for k in range(6): box("btn", (-2.6+k*0.4, -2.75, 1.3), (-2.4+k*0.4, -2.65, 1.45), emit_mat(f"btn{k}", [(1, .2, .2), (.2, 1, .3), (.3, .6, 1)][k % 3], 3.0), 0.01, cock)
    clk = text3d("00:05:00", (1.9, -2.7, 2.6), 0.32, emit_mat("clockm", (1.0, 0.3, 0.2), 4.0), parent=cock)
    fl_ = bpy.data.lights.new("cockfill", "POINT"); fl_.energy = 60; fl_.color = (1.0, 0.92, 0.85); flo_ = bpy.data.objects.new("cockfill", fl_); sc.collection.objects.link(flo_); flo_.parent = cock; flo_.location = (0.4, -2.2, 2.4)
    al = bpy.data.lights.new("cockl", "AREA"); al.energy = 220; al.size = 3; al.color = (0.85, 0.9, 1.0); alo = bpy.data.objects.new("cockl", al); sc.collection.objects.link(alo); alo.parent = cock; alo.location = (0, 0, 3.9)
    # ---------------- HOSPITAL (room on the 2nd floor, window faces the town) ----------------
    H = HOSP; hw_ = mat("hospw", (0.88, 0.9, 0.86), 0.7); hfl = mat("hospfloor", (0.6, 0.66, 0.68), 0.35)
    box("hosp_bldg_lo", H+Vector((-6, -8, -4.4)), H+Vector((6, 8, -0.2)), env.pbr("hospbrick", "brick_4", (1.1, 1.1, 1.15), 0.45), 0.05)
    box("hfloor", H+Vector((-6, -8, -0.2)), H+Vector((6, 8, 0)), hfl, 0.0); box("hceil", H+Vector((-6, -8, 3.4)), H+Vector((6, 8, 3.8)), hw_, 0.0)
    box("hback", H+Vector((-6, 4, 0)), H+Vector((-5.7, 8, 3.4)), hw_, 0.0)
    box("hwallW", H+Vector((-6, -8, 0)), H+Vector((-5.7, 8, 3.4)), hw_, 0.0)
    box("hwallN", H+Vector((-6, 3.7, 0)), H+Vector((6, 4.0, 3.4)), hw_, 0.0); box("hwallS", H+Vector((-6, -4.0, 0)), H+Vector((6, -3.7, 3.4)), hw_, 0.0)
    # east wall with the big window (x = +5.7..6), opening y -2.2..2.2, z 0.9..3.0
    for a, b in (((5.7, -4, 0), (6, -2.2, 3.4)), ((5.7, 2.2, 0), (6, 4, 3.4)), ((5.7, -2.2, 0), (6, 2.2, 0.9)), ((5.7, -2.2, 3.0), (6, 2.2, 3.4))): box("hwallE", H+Vector(a), H+Vector(b), hw_, 0.0)
    box("hwinframe", H+Vector((5.75, -2.25, 0.85)), H+Vector((5.95, 2.25, 0.95)), WHITE, 0.01)
    box("hwinmull", H+Vector((5.8, -0.05, 0.9)), H+Vector((5.9, 0.05, 3.0)), WHITE, 0.01)
    # outside facade of the building above floor 2
    box("hosp_bldg_hi", H+Vector((-6, -8, 3.8)), H+Vector((6, 8, 7.5)), env.pbr("hospbrick2", "brick_4", (1.1, 1.1, 1.15), 0.45), 0.05)
    text3d("HOSPITAL", H+Vector((6.1, 0, 5.4)), 1.0, emit_mat("hosign", (1.0, 0.3, 0.25), 3.0), rot=(R(90), 0, R(90)))
    # room door on the west/north side: dad enters from the doorway at (-5.7, 2..3.2)
    box("hdoorframe", H+Vector((-5.72, 1.6, 0)), H+Vector((-5.68, 3.4, 2.5)), mat("dframe", (0.6, 0.62, 0.65), 0.4), 0.01)
    box("hdoorgap", H+Vector((-6.2, 1.8, 0)), H+Vector((-5.65, 3.2, 2.4)), mat("corridor", (0.95, 0.97, 1.0), 0.5, 0.6), 0.0)
    # bed with raised backrest
    bed = empty("bed", H+Vector((2.4, -0.2, 0))); bm = mat("bedframe", (0.75, 0.77, 0.8), 0.3); sheet = cloth("sheet", (0.82, 0.88, 0.95), "knit", 0.6)
    box("bedbase", (-1.3, -2.4, 0.45), (1.3, 2.4, 0.75), bm, 0.03, bed); box("mattress", (-1.2, -2.3, 0.75), (1.2, 2.3, 1.05), sheet, 0.08, bed)
    br_ = rbox("backrest", (2.3, 0.3, 1.9), (0, 2.0, 1.75), sheet, 0.1, bed); br_.rotation_euler = (R(-28), 0, 0)
    box("blanket", (-1.25, -2.35, 1.0), (1.25, 0.6, 1.22), cloth("blanket", (0.55, 0.7, 0.9), "knit", 0.8), 0.1, bed)
    for (x, y) in ((-1.2, -2.3), (1.2, -2.3), (-1.2, 2.3), (1.2, 2.3)): box("bedleg", (x-0.06, y-0.06, 0), (x+0.06, y+0.06, 0.45), bm, 0.01, bed)
    box("headboard", (-1.3, 2.35, 0.45), (1.3, 2.5, 1.9), bm, 0.04, bed)
    # monitor, chair, table with birthday cake, balloons, flowers, drawing on the wall
    mon = empty("monitor", H+Vector((4.5, 2.9, 0))); cyl("monpole", 0.05, 2.0, (0, 0, 1.0), bm, parent=mon); box("monscr", (-0.4, -0.06, 1.8), (0.4, 0.06, 2.35), DARK, 0.03, mon)
    def ecg(im, d, F):
        d.rectangle((0, 0, 400, 260), fill=(5, 12, 10)); pts = []
        for i in range(400):
            x = i; ph = (i % 130)/130; y = 150 - (90 if 0.45 < ph < 0.48 else (-30 if 0.48 < ph < 0.5 else 0)); pts.append((x, y))
        d.line(pts, fill=(60, 255, 120), width=4); d.text((330, 40), "72", font=F(50), fill=(60, 255, 120), anchor="mm")
    ecgp = texture_img(os.path.join(HERE, "ecg.png"), (400, 260), ecg); plane_img("ecg", ecgp, 0.74, 0.48, (0, -0.07, 2.075), (R(90), 0, 0), emit=2.5, parent=mon)
    chair = empty("chair", H+Vector((0.2, 0.3, 0))); cm_ = mat("chairm", (0.35, 0.45, 0.6), 0.5)
    box("cseat", (-0.55, -0.55, 0.85), (0.55, 0.55, 1.0), cm_, 0.04, chair); box("cback", (-0.55, -0.62, 1.0), (0.55, -0.5, 2.0), cm_, 0.04, chair)
    for (x, y) in ((-0.5, -0.5), (0.5, -0.5), (-0.5, 0.5), (0.5, 0.5)): box("cleg", (x-0.04, y-0.04, 0), (x+0.04, y+0.04, 0.85), bm, 0.01, chair)
    chair.rotation_euler = (0, 0, R(-90))
    tab = empty("table", H+Vector((4.6, -1.0, 0))); box("tabtop", (-0.7, -0.5, 1.2), (0.7, 0.5, 1.3), wood("tabw"), 0.02, tab); cyl("tableg", 0.06, 1.2, (0, 0, 0.6), bm, parent=tab)
    cake = empty("cake", (0, 0, 1.3), tab); cyl("cake1", 0.42, 0.35, (0, 0, 0.175), mat("cakem", (1.0, 0.92, 0.85), 0.6), parent=cake); cyl("icing", 0.43, 0.08, (0, 0, 0.36), mat("icing", (1.0, 0.55, 0.7), 0.4), parent=cake)
    candles = []
    for k in range(5):
        a = k*2*math.pi/5; cyl("candle", 0.025, 0.25, (0.25*math.cos(a), 0.25*math.sin(a), 0.52), mat(f"cdl{k}", [(0.3, .6, 1), (1, .8, .2), (.5, 1, .5)][k % 3], 0.5), parent=cake, v=8)
        candles.append(sph("flamec", (0.25*math.cos(a), 0.25*math.sin(a), 0.7), (0.03, 0.03, 0.06), emit_mat("cflame", (1.0, 0.7, 0.3), 20.0), cake, 8))
    cl = bpy.data.lights.new("candlel", "POINT"); cl.energy = 40; cl.color = (1, 0.65, 0.3); clo = bpy.data.objects.new("candlel", cl); sc.collection.objects.link(clo); clo.parent = cake; clo.location = (0, 0, 0.9)
    for k, (bx, by, col) in enumerate(((-4.9, -3.0, (0.95, 0.2, 0.25)), (-4.4, -3.3, (0.25, 0.5, 1.0)), (-5.1, -2.5, (1.0, 0.8, 0.15)))):
        sph("balloon", H+Vector((bx, by, 2.75+0.15*k)), (0.3, 0.3, 0.37), mat(f"bal{k}", col, 0.25), None, 16); cyl("bstring", 0.006, 1.5, H+Vector((bx, by, 1.9)), WHITE, v=6)
    oldpic = drawing(os.path.join(HERE, "drawing_old.png"), aged=True)
    plane_img("walldrawing", oldpic, 1.3, 0.98, H+Vector((2.4, 3.68, 2.35)), (R(90), 0, 0))
    hb = texture_img(os.path.join(HERE, "banner.png"), (900, 200), lambda im, d, F: (d.rectangle((0, 0, 900, 200), fill=(255, 235, 120)), d.text((450, 100), "HAPPY 56th BIRTHDAY, GRANDPA!", font=F(70), fill=(220, 60, 60), anchor="mm")))
    plane_img("bdaybanner", hb, 3.4, 0.75, H+Vector((-5.68, -0.8, 2.8)), (R(90), 0, R(-90)))
    for (lx, ly) in ((-2, -1), (2, 1.5)):
        a2 = bpy.data.lights.new("hl", "AREA"); a2.energy = 140; a2.size = 2.2; a2.color = (1.0, 0.95, 0.88); ao2 = bpy.data.objects.new("hl", a2); sc.collection.objects.link(ao2); ao2.location = H+Vector((lx, ly, 3.3))
    # sunset glow coming through the window
    sl = bpy.data.lights.new("winsun", "AREA"); sl.energy = 900; sl.size = 4; sl.color = (1.0, 0.6, 0.32); slo = bpy.data.objects.new("winsun", sl); sc.collection.objects.link(slo)
    slo.location = H+Vector((8.5, 0, 2.6)); slo.rotation_euler = (0, R(-90), 0)
    # door note for the abandoned house
    def note(im, d, F):
        d.rectangle((0, 0, 500, 400), fill=(255, 250, 220)); d.text((250, 70), "DAD,", font=F(80), fill=(40, 40, 60), anchor="mm")
        d.text((250, 180), "I'M AT THE", font=F(60), fill=(40, 40, 60), anchor="mm"); d.text((250, 260), "HOSPITAL", font=F(80), fill=(200, 40, 40), anchor="mm"); d.text((250, 350), "- your son", font=F(42), fill=(40, 40, 60), anchor="mm")
    notep = texture_img(os.path.join(HERE, "note.png"), (500, 400), note)
    note_o, _ = plane_img("doornote", notep, 0.62, 0.5, (0.15, 9.86, 1.55), (R(90), 0, R(4)))
    oldpic2_o, _ = plane_img("doordrawing", oldpic, 0.6, 0.45, (-0.25, 9.87, 1.0), (R(90), 0, R(-6)))
    newpic = drawing(os.path.join(HERE, "drawing_new.png"), aged=False)
    # ---------------- CAST ----------------
    def astro(ch):
        sw = cloth(ch.name+"suit", (0.92, 0.92, 0.94), "knit", 0.7); dress(ch, sw, sw)
        rbox(ch.name+"chest", (0.5, 0.04, 0.3), (-0.12, -0.27, 0.2), mat(ch.name+"chestp", (0.12, 0.3, 0.75), 0.4), 0.02, ch.torso)
        for k, c in enumerate(((1, .2, .2), (.2, 1, .3))): rbox(ch.name+"led", (0.06, 0.02, 0.06), (-0.25+k*0.12, -0.3, 0.2), emit_mat(ch.name+f"led{k}", c, 4.0), 0.01, ch.torso)
        rbox(ch.name+"pack", (0.85, 0.35, 0.85), (0, 0.42, 0.05), mat(ch.name+"packm", (0.85, 0.85, 0.88), 0.4), 0.06, ch.torso)
        for s in ("L", "R"): rbox(ch.name+"glove", (0.54, 0.54, 0.22), (0, 0, -0.85), mat(ch.name+"glovem", (0.3, 0.3, 0.33), 0.5), 0.04, ch.arm[s])
        vm = bpy.data.materials.new(ch.name+"visor"); vm.use_nodes = True; vt = vm.node_tree; vt.nodes.clear(); vo_ = vt.nodes.new("ShaderNodeOutputMaterial")
        tp = vt.nodes.new("ShaderNodeBsdfTransparent"); gl = vt.nodes.new("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = 0.05
        fr = vt.nodes.new("ShaderNodeFresnel"); fr.inputs["IOR"].default_value = 1.5; mx_ = vt.nodes.new("ShaderNodeMixShader")
        vt.links.new(fr.outputs[0], mx_.inputs[0]); vt.links.new(tp.outputs[0], mx_.inputs[1]); vt.links.new(gl.outputs[0], mx_.inputs[2]); vt.links.new(mx_.outputs[0], vo_.inputs["Surface"])
        ch.helmet = sph(ch.name+"helmet", (0, 0, 0.0), (0.62, 0.62, 0.6), vm, ch.head, 32)
        ch.ring = cyl(ch.name+"hring", 0.6, 0.12, (0, 0, -0.38), mat(ch.name+"ringm", (0.85, 0.85, 0.88), 0.3), parent=ch.head)
        return ch
    DAD = astro(noob_full("dad"))
    SON = noob_full("son"); SON.root.scale = (0.6, 0.6, 0.6)
    OLD = RChar("old", (0.98, 0.79, 0.12), (0.7, 0.82, 0.92), (0.7, 0.82, 0.92), "noob", hair=(0.86, 0.86, 0.86), face_kind="old")
    dress(OLD, cloth("gown", (0.72, 0.84, 0.94), "knit", 0.8), cloth("gownp", (0.72, 0.84, 0.94), "knit", 0.8))
    ohp = bpy.data.materials.get("oldhp")
    if ohp: ohp.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.75, 0.42, 0.2, 1)
    for x in (-0.15, 0.15): rbox("oglass", (0.17, 0.02, 0.12), (x, -HR-0.02, 0.08), mat("oglassm", (0.2, 0.2, 0.22), 0.3), 0.03, OLD.head)
    GIRL = RChar("girl", (0.98, 0.79, 0.12), (1.0, 0.5, 0.72), (0.25, 0.35, 0.75), "npc", hair=(0.38, 0.2, 0.08)); GIRL.root.scale = (0.66, 0.66, 0.66)
    hm_g = mat("girlbow", (1.0, 0.3, 0.55), 0.4)
    for s in (-1, 1): sph("pigtail", (s*0.36, 0.12, 0.05), (0.1, 0.1, 0.22), mat("girlhair2", (0.38, 0.2, 0.08), 0.6), GIRL.head, 16); sph("bow", (s*0.32, 0.05, 0.25), (0.08, 0.05, 0.06), hm_g, GIRL.head, 12)
    # townspeople: young (start) and the same street 50 years later (old, grey hair)
    folk = []
    specs = [((0.95, 0.8, 0.65), (0.85, 0.3, 0.3), (0.2, 0.2, 0.3), (0.25, 0.15, 0.07)), ((0.55, 0.36, 0.24), (1.0, 0.82, 0.15), (0.2, 0.2, 0.25), (0.08, 0.06, 0.05)),
             ((0.9, 0.72, 0.58), (0.25, 0.6, 0.3), (0.35, 0.3, 0.25), (0.6, 0.35, 0.1)), ((0.98, 0.79, 0.12), (0.5, 0.3, 0.8), (0.15, 0.15, 0.2), None),
             ((0.8, 0.6, 0.45), (0.95, 0.95, 0.95), (0.2, 0.25, 0.45), (0.1, 0.08, 0.06)), ((0.95, 0.85, 0.75), (0.3, 0.7, 0.85), (0.4, 0.4, 0.42), (0.85, 0.6, 0.2))]
    for k, (sk, sh, pa, hr) in enumerate(specs):
        folk.append(RChar(f"folk{k}", sk, sh, pa, "npc", hair=hr))
    elders = []
    for k, (sk, sh, pa, hr) in enumerate(specs):
        elders.append(RChar(f"elder{k}", sk, tuple(c*0.7+0.15 for c in sh), pa, "npc", hair=(0.85, 0.85, 0.85), face_kind="old"))
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24
    # paper props
    paper_new, _ = plane_img("paper", newpic, 0.5, 0.38, (0, 0, 0), (0, 0, 0)); paper_old, _ = plane_img("paperold", oldpic, 0.5, 0.38, (0, 0, 0), (0, 0, 0))
    FAR = Vector((0, 0, -900))
    def walk(ph, amp=28): s_ = math.sin(ph); return (amp*s_, 0, -6), (-amp*s_, 0, 6), -amp*1.1*s_, amp*1.1*s_
    def hide(ch): ch.root.location = FAR
    def hand_prop(o, ch, side="R", off=(0, -0.05, -0.12), rot=(R(90), 0, 0)):
        bpy.context.view_layer.update(); mw = ch.hand[side].matrix_world; o.location = mw @ Vector(off); o.rotation_euler = (mw.to_euler().x+rot[0], mw.to_euler().y+rot[1], mw.to_euler().z+rot[2])
    def push(a, b, u): return Vector(a).lerp(Vector(b), ease(u))
    def orbit(c, r, a0, a1, u, z): a = math.radians(lerp(a0, a1, ease(u))); return Vector((c.x+r*math.sin(a), c.y-r*math.cos(a), z))
    def mouth(ch, who, t):
        f = min(int(t*FPS), len(AMP[who])-1); ch.mouth(AMP[who][f], (t % 3.7) < 0.09)

    def frame(t):
        e = EV; fut = ease(ramp(t, e["lapse"]+0.4, e["street"]-0.6))
        # ---- world & sun per set ----
        inspace = e["space"] <= t < e["lapse"]
        lapse = e["lapse"] <= t < e["street"]
        inhosp = e["hospital"] <= t < e["outside"] or t >= e["girl"]
        if inspace: world(0.0, 0.0, 1.0, 0.0); sun.data.energy = 2.6; sun.data.color = (1, 0.97, 0.92); sun.rotation_euler = (R(55), 0, R(-140))
        elif lapse:
            u = ramp(t, e["lapse"], e["street"]); cyc = 0.5+0.5*math.sin(u*2*math.pi*5)  # five day/night cycles
            world(1.2*cyc+0.05, 1-cyc, 0.0, 0.6); sun.data.energy = 4.0*cyc; sun.rotation_euler = (R(30+50*cyc), 0, R(-30+360*u)); sun.data.color = (1, 0.8, 0.6)
        else:
            world(0.75, 0.25, 0.0, 1.0); sun.data.energy = 3.0; sun.data.color = (1.0, 0.62, 0.38); sun.rotation_euler = (R(76), R(4), R(-60))
        for pl in lamps: pl.energy = 250 if not inspace else 0
        WINLIT.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 2.5 if not lapse else 2.5*(1-cyc)
        # ---- aging of the town ----
        for f_ in aging: f_(0.55*fut)
        hero_age(0.7*fut); hdoor_age(0.8*fut); swing_age(0.8*fut)
        for b in boards: b.hide_render = fut < 0.95
        porch.hide_render = fut > 0.5
        ts = lerp(0.55, 1.9, fut); tree_root.scale = (ts, ts, ts)
        for k, ws in enumerate(weeds):
            s_ = 0.0001+lerp(0, 0.9+0.4*((k*7) % 5)/5, ease(ramp(fut, 0.1+0.02*k, 0.6+0.015*k)))
            for o in ws: o.scale = (s_, s_, s_)
        for k, tw_ in enumerate(towers): tw_.scale = (1, 1, 0.0001+ease(ramp(fut, 0.1*k/len(towers)*5, 0.3+0.1*k)))
        swing.rotation_euler = (R(8*math.sin(t*1.4)) if fut < 0.5 else R(0), R(0 if fut < 0.9 else 24), 0)
        note_o.hide_render = fut < 0.95; oldpic2_o.hide_render = fut < 0.95
        # ---- rocket ----
        lift = ramp(t, e["lift"], e["lift"]+5.0); rz = 260*lift**2.2
        rk.location = PAD+Vector((0, 0, 2.6+rz)); rk.hide_render = fut > 0.05 or t >= e["space"]
        ig = ramp(t, e["ignite"], e["ignite"]+1.0)*(1 if t < e["space"] else 0); flame.scale = (ig, ig, ig*(1+0.15*math.sin(t*40))); flame.hide_render = ig <= 0.01
        flame_light.energy = 30000*ig
        for s_, ph, sp, dl, sz in smoke:
            u = max(0, t-e["ignite"]-dl)
            if u <= 0 or t >= e["space"]: s_.location = FAR; continue
            r_ = min(u*sp*0.45, 22); s_.location = PAD+Vector((r_*math.cos(ph), r_*math.sin(ph), 1.0+0.6*u)); k_ = min(sz, 1.0+u*1.6); s_.scale = (k_, k_, k_*0.85)
        # ---- space objects only near the capsule ----
        cap.location = SPACE+Vector((0, 0, 0)); cap.rotation_euler = (R(10*math.sin(t*0.3)), R(-8), R(20+3*t))
        clouds.rotation_euler = (0, 0, R(t*0.4)); earth.rotation_euler = (0, 0, R(t*0.25))
        clk.data.body = "00:0" + str(min(5, int(5*ramp(t, e["space"], e["lapse"])))) + ":00" if False else "00:05:00"
        # ---- cast defaults ----
        for ch in (DAD, SON, OLD, GIRL, *folk, *elders): hide(ch)
        for o in (paper_new, paper_old): o.location = FAR
        DAD.helmet.hide_render = True; DAD.ring.hide_render = True
        shake = 0.0; fstop = 0
        # ================= SHOTS =================
        if t < e["yard"]:  # S1: dusk town, crane down the street toward the hero house; rocket glows behind the roofs
            u = ramp(t, 0, e["yard"])
            for k, ch in enumerate(folk):
                d_ = 1 if k % 2 else -1; x = (-14+k*5.5) + d_*1.15*t; y = 4.3 if k % 2 else -4.3; aL, aR, l1, l2 = walk(t*5.5+k, 24)
                ch.pose((x, y, 0.18), 90 if d_ > 0 else -90, armL=aL, armR=aR, legL=l1, legR=l2, bob=0.04*abs(math.sin(t*5.5+k))); ch.set_expr("happy"); ch.mouth(0, (t+k) % 4 < 0.1)
            DAD.pose((0.6, 7.6, 0.06), 180, armL=(-10, 0, -6), armR=(-10, 0, 6)); DAD.set_expr("happy"); mouth(DAD, "dad", t)
            SON.pose((-0.4, 7.3, 0.06), 200, armL=(-150, 0, 0), armR=(-10, 0, 0)); SON.set_expr("happy"); mouth(SON, "son", t)
            loc = push((-9, -7, 9.5), (-3.2, -1.8, 3.6), u); tgt = push((0, 10, 3.0), (0.6, 8, 2.2), u)+Vector((0, 0, 0)); lens = lerp(20, 24, u)
            if u < 0.35: tgt = tgt.lerp(PAD+Vector((0, 0, 18)), 0.6*(1-u/0.35))
        elif t < e["ignite"]:  # S2: the promise in the yard (kid with the drawing, dad in his suit)
            kneel = ease(ramp(t, L[2]-0.7, L[2]+0.2)); hug = ease(ramp(t, e["hug"], e["hug"]+0.6))
            dpos = Vector((0.75, 7.55, 0.06)); spos = Vector((-0.45, 7.3, 0.06)).lerp(Vector((0.05, 7.35, 0.06)), hug)
            DAD.pose(tuple(dpos-Vector((0, 0, 0.62*kneel))), 294, armL=(lerp(-12, -80, hug), 0, lerp(-6, 40, hug)), armR=(lerp(lerp(-12, -28, kneel), -80, hug), 0, lerp(6, -40, hug)),
                     legL=-88*kneel, legR=lerp(0, 25, kneel), lean=lerp(0, 8, hug), head=(lerp(0, -8, kneel), 0, 0))
            DAD.set_expr("tender" if t > L[2]-0.4 else "happy"); mouth(DAD, "dad", t)
            SON.pose(tuple(spos), 62, armL=(lerp(-55, -100, hug), 0, lerp(0, 40, hug)), armR=(lerp(-35, -100, hug), 0, lerp(0, -40, hug)), head=(lerp(-18, -5, hug), 0, 0))
            SON.set_expr(("sad" if t > L[1]+0.6 else "happy") if t < L[2]+1.0 else ("happy" if t < e["hug"] else "tender")); mouth(SON, "son", t)
            if t < e["hug"]-0.2: hand_prop(paper_new, SON, "R", (0, -0.3, -0.9), (R(-75), 0, 0))
            else: paper_new.location = FAR
            if t < L[2]-0.4:  # the kid asks: low front 3/4 on his face, dad's suit edge in frame
                uu = ramp(t, e["yard"], L[2]-0.4); loc = push((0.45, 4.3, 1.35), (0.35, 4.6, 1.3), uu); tgt = spos+Vector((0, 0, 1.15)); lens = 34; fstop = 2.8
            elif t < e["hug"]:  # the dad kneels and promises
                uu = ramp(t, L[2]-0.4, e["hug"]); loc = push((0.5, 5.0, 1.6), (0.45, 5.35, 1.55), uu); tgt = dpos+Vector((0, 0, 1.5)); lens = 30; fstop = 2.8
            else:  # the hug: slow push from the street, rocket waiting behind the roof
                uu = ramp(t, e["hug"], e["ignite"]); loc = push((-2.4, 5.0, 1.35), (-2.0, 5.4, 1.4), uu); tgt = Vector((0.35, 7.45, 1.35)).lerp(Vector((0.35, 7.45, 2.6)), uu*0.5); lens = lerp(28, 24, uu)
        elif t < e["space"]:  # S3: launch — town on the street watching, the kid waving
            u_ = ramp(t, e["ignite"], e["space"])
            for k, ch in enumerate(folk):
                x = -9+k*3.3; ch.pose((x, -3.9+0.4*(k % 2), 0.18), 160+8*k, armL=(-150 if k % 3 == 0 else -10, 0, -10), armR=(-10, 0, 10), head=(25, 0, 0)); ch.set_expr("shock" if k % 2 else "happy"); ch.mouth(0)
            SON.pose((1.0, 4.2, 0.18), 167, armL=(-160+25*math.sin(t*9), 0, -20), armR=(-10, 0, 10), head=(-32, 0, 0)); SON.set_expr("tender"); mouth(SON, "son", t)
            if t < L[3]-0.2:  # low at the pad: ignition, smoke, shaking
                uu = ramp(t, e["ignite"], L[3]-0.2); loc = push(PAD+Vector((12, -26, 2.0)), PAD+Vector((10, -22, 2.5)), uu); tgt = PAD+Vector((0, 0, 9+rz*0.5)); lens = 20; shake = 0.06*ig
            elif t < L[3]+1.4:  # the kid's face, looking up, waving goodbye (rocket light on him)
                uu = ramp(t, L[3]-0.2, L[3]+1.4); kh = Vector((1.0, 4.2, 0.18+1.38*0.6/0.6*0.6+0.7)); loc = push(kh+Vector((0.35, 2.1, 1.35)), kh+Vector((0.3, 1.8, 1.25)), uu); tgt = kh; lens = 30; fstop = 2.8
            else:  # tracking the rocket into the sky
                uu = ramp(t, L[3]+1.4, e["space"]); loc = push(PAD+Vector((40, -70, 6)), PAD+Vector((38, -66, 8)), uu); tgt = PAD+Vector((0, 0, rz+8)); lens = lerp(35, 60, uu)
        elif t < e["lapse"]:  # S4: space — capsule over Earth, then the noob in the cockpit with the drawing
            if t < L[4]+1.0:
                uu = ramp(t, e["space"], L[4]+1.0); loc = push(SPACE+Vector((-14, -16, 5)), SPACE+Vector((-10, -12, 3.5)), uu); tgt = SPACE+Vector((1.5, 0, -1.0)); lens = 24
            else:
                cp = cock.location; DAD.pose(tuple(cp+Vector((0, 0.3, 0.0))), 0, armL=(-55, 0, 18), armR=(-55, 0, -18), head=(14, 0, 0)); DAD.set_expr("tender"); DAD.mouth(0, (t % 3.1) < 0.1)
                DAD.helmet.hide_render = False; DAD.ring.hide_render = False
                bpy.context.view_layer.update(); hl = DAD.hand["L"].matrix_world.translation; hr = DAD.hand["R"].matrix_world.translation
                paper_new.location = (hl+hr)/2+Vector((0, -0.12, 0.25)); paper_new.rotation_euler = (R(70), 0, 0)
                uu = ramp(t, L[4]+1.0, e["lapse"]); loc = push(cp+Vector((0.0, -4.4, 2.6)), cp+Vector((0.0, -3.5, 2.45)), uu); tgt = cp+Vector((0, 0.2, 1.75)); lens = 26
        elif t < e["street"]:  # S5: time-lapse of the hero house, fifty years
            uu = ramp(t, e["lapse"], e["street"]); loc = push((7.5, -6.5, 2.4), (6.2, -5.2, 2.6), uu); tgt = Vector((0, 8.5, 3.2)); lens = 18
        elif t < e["house"]:  # S6: the noob walks down the changed street, old strangers stare
            uu = ramp(t, e["street"], e["house"]); x = lerp(-22, -7, uu); aL, aR, l1, l2 = walk(t*5.0, 22)
            DAD.pose((x, 4.3, 0.18), 90+10*math.sin(t*0.9), armL=aL, armR=aR, legL=l1, legR=l2, head=(0, 0, 25*math.sin(t*1.3))); DAD.set_expr("scared" if t > L[5]-0.4 else "shock"); mouth(DAD, "dad", t)
            for k, ch in enumerate(elders):
                ex_ = (x-2.6-2.4*(k//2)) if k % 2 == 0 else (x-1.5-3.0*(k//2)); ey = 4.7 if k % 2 == 0 else -4.0
                ch.pose((ex_, ey, 0.18), -math.degrees(math.atan2(x-ex_, -(4.3-ey)))*-1 if False else math.degrees(math.atan2(x-ex_, -(4.3-ey))), armL=(-10, 0, -8), armR=(-10, 0, 8)); ch.set_expr("neutral" if k % 2 else "oldsmile"); ch.mouth(0, (t+k) % 4 < 0.1)
            loc = Vector((x+5.2, 1.0, 2.3)); tgt = Vector((x, 4.3, 1.9)); lens = 24
        elif t < e["hospital"]:  # S7: the abandoned house, the note on the door
            if t < e["note"]:
                p = Vector((-0.2, lerp(5.0, 8.4, ease(ramp(t, e["house"], e["note"]-0.4))), 0.06)); aL, aR, l1, l2 = walk(t*4.5, 18) if t < e["note"]-0.4 else ((-10, 0, -6), (-10, 0, 6), 0, 0)
                DAD.pose(tuple(p), 0, armL=aL, armR=aR, legL=l1, legR=l2, head=(0, 0, 20*math.sin(t*0.8))); DAD.set_expr("shock"); DAD.mouth(0)
                uu2 = ramp(t, e["house"], e["note"]); loc = push((-3.4, 4.2, 2.0), (-2.8, 5.0, 2.1), uu2); tgt = Vector((-0.2, p.y, 1.9)); lens = 22
            else:
                DAD.pose((-1.35, 8.9, 0.06), 30, armL=(-10, 0, -6), armR=(-95, 0, -20), head=(-4, 0, -12)); DAD.set_expr("cry" if t > e["note"]+1.6 else "shock"); DAD.mouth(0)
                if t < e["note"]+1.8:  # read the note over his shoulder
                    uu2 = ramp(t, e["note"], e["note"]+1.8); loc = push((-0.25, 7.3, 2.3), (-0.15, 7.7, 2.2), uu2); tgt = Vector((0.0, 9.86, 1.4)); lens = 26
                else:  # his face breaking
                    uu2 = ramp(t, e["note"]+1.8, e["hospital"]); loc = push((0.3, 7.0, 2.0), (0.1, 7.4, 1.95), uu2); tgt = Vector((-1.35, 8.9, 2.3)); lens = 30; fstop = 2.8
        elif t < e["outside"]:  # S8: the hospital room
            OLDP = H+Vector((2.4, 1.15, 1.12)); door = H+Vector((-5.0, 2.5, 0)); seat = H+Vector((0.55, 0.3, 0))
            look_door = -40 if t < e["kneel"]+0.4 else -60
            OLD.pose((0, 0, -1.0), 0, armL=(-20, 0, -10), armR=(-20, 0, 10), legL=-64, legR=-64, head=(0, 0, look_door if t >= L[6]-0.4 else -10))
            GIRL.pose(tuple(H+Vector((3.0, -1.7, 0))), 200, armL=(-10, 0, -6), armR=(-10, 0, 6), head=(0, 0, -20)); GIRL.set_expr("sad" if t < e["hug2"] else "tender"); GIRL.mouth(0, (t % 4) < 0.1)
            OLD.set_expr("oldsmile" if t >= L[6]-0.3 else "sleep"); mouth(OLD, "old", t)
            yaw_in = math.degrees(math.atan2((OLDP-door).x, -(OLDP-door).y)); OH = H+Vector((2.4, 1.72, 2.29))
            if t < e["walk"]:  # dad appears in the doorway, helmet under his arm
                DAD.pose(tuple(door), yaw_in, armL=(-10, 0, -6), armR=(-30, 0, 20)); DAD.set_expr("shock" if t < L[6]+1.6 else "cry"); DAD.mouth(0, (t % 3) < 0.1)
                if t < L[6]-0.3:  # establishing: the old son asleep, cake, the girl
                    uu = ramp(t, e["hospital"], L[6]-0.3); loc = push(H+Vector((-1.5, -3.2, 2.9)), H+Vector((-0.8, -3.0, 2.7)), uu); tgt = OLDP+Vector((0.4, -0.6, 0.6)); lens = 20
                elif t < L[6]+2.4:  # the old son's face: "Dad...?"
                    uu = ramp(t, L[6]-0.3, L[6]+2.4); loc = push(OH+Vector((-1.5, -2.3, 0.05)), OH+Vector((-1.25, -1.95, 0.02)), uu); tgt = OH+Vector((0, 0, -0.1)); lens = 34; fstop = 2.8
                else:  # the dad in the doorway, from beside the bed
                    uu = ramp(t, L[6]+2.4, e["walk"]); loc = push(H+Vector((1.7, -1.4, 2.2)), H+Vector((1.3, -1.1, 2.15)), uu); tgt = door+Vector((0, 0, 1.95)); lens = 30; fstop = 2.8
            elif t < e["hug2"]:  # he walks in, sits beside the bed, takes his son's hand
                wk = ease(ramp(t, e["walk"], e["kneel"])); p = door.lerp(seat, wk); aL, aR, l1, l2 = walk(t*4.2, 18) if wk < 0.98 else ((-60, 0, 8), (-60, 0, -8), 0, 0)
                sit = ease(ramp(t, e["kneel"], e["kneel"]+0.6)); DAD.pose(tuple(p+Vector((0, 0, -0.08*sit))), lerp(yaw_in, 90, sit), armL=aL, armR=aR, legL=lerp(l1, -85, sit), legR=lerp(l2, -85, sit), lean=12*sit)
                DAD.set_expr("cry" if t < L[7] else "tender"); DAD.mouth(0, (t % 3) < 0.1)
                OLD.pose((0, 0, -1.0), 0, armL=(lerp(-20, -45, sit), 0, lerp(-10, -35, sit)), armR=(-20, 0, 10), legL=-64, legR=-64, head=(0, 0, -50 if t < L[7]+2.0 else -12))
                if t < L[7]+2.0:
                    uu = ramp(t, e["walk"], L[7]+2.0); loc = push(H+Vector((5.0, -2.2, 2.4)), H+Vector((4.6, -1.8, 2.3)), uu); tgt = (DAD.root.location*0.65+(H+Vector((2.4, 1.2, 0)))*0.35)+Vector((0, 0, 1.7)); lens = 20
                else:  # close on the old son: "...for my birthday", candles glowing behind
                    uu = ramp(t, L[7]+2.0, e["hug2"]); loc = push(OH+Vector((-0.5, -2.6, 0.0)), OH+Vector((-0.4, -2.2, -0.02)), uu); tgt = OH+Vector((0, 0, -0.12)); lens = 32; fstop = 2.8
            elif t < e["drawing"]:  # the hug: dad sobbing
                DAD.pose(tuple(H+Vector((1.2, 0.9, 0.05))), 90, armL=(-95, 0, 30), armR=(-95, 0, -30), legL=-30, legR=-30, lean=24, head=(-24, 0, -18)); DAD.set_expr("cry"); mouth(DAD, "dad", t)
                OLD.pose((0, 0, -1.0), 0, armL=(-75, 0, -35), armR=(-60, 0, 20), legL=-64, legR=-64, head=(0, 0, 0)); OLD.set_expr("oldsmile")
                uu = ramp(t, e["hug2"], e["drawing"]); loc = push(H+Vector((4.3, -1.9, 2.25)), H+Vector((3.9, -1.5, 2.2)), uu); tgt = H+Vector((2.15, 1.3, 2.18)); lens = 27
            else:  # the old drawing: the son holds it up, both smile through tears
                DAD.pose(tuple(seat+Vector((0, 0, -0.08))), 90, armL=(-60, 0, 8), armR=(-60, 0, -8), legL=-85, legR=-85, lean=12, head=(0, 0, 10)); DAD.set_expr("tender"); DAD.mouth(0)
                OLD.pose((0, 0, -1.0), 0, armL=(-58, 0, 22), armR=(-58, 0, -22), legL=-64, legR=-64, head=(8, 0, -10)); OLD.set_expr("oldsmile")
                bpy.context.view_layer.update(); hl = OLD.hand["L"].matrix_world.translation; hr = OLD.hand["R"].matrix_world.translation
                paper_old.location = (hl+hr)/2+Vector((0, -0.1, 0.12)); paper_old.rotation_euler = (R(75), 0, R(-15))
                uu = ramp(t, e["drawing"], e["outside"]); loc = push(OLDP+Vector((1.9, -2.8, 1.85)), OLDP+Vector((1.6, -2.4, 1.8)), uu); tgt = OLDP+Vector((-0.6, -0.3, 1.55)); lens = 24
        elif t < e["girl"]:  # S9: outside the window at sunset, pull back over the town
            OLDP = H+Vector((2.4, 1.15, 1.12)); seat = H+Vector((0.55, 0.3, 0))
            OLD.pose((0, 0, -1.0), 0, armL=(-45, 0, -35), armR=(-20, 0, 10), legL=-64, legR=-64, head=(0, 0, -40)); OLD.set_expr("sleep" if t > L[9]+2.6 else "oldsmile")
            DAD.pose(tuple(seat+Vector((0, 0, -0.08))), 90, armL=(-60, 0, 8), armR=(-60, 0, -8), legL=-85, legR=-85, lean=12); DAD.set_expr("tender"); DAD.mouth(0)
            GIRL.pose(tuple(H+Vector((3.0, -1.7, 0))), 200, head=(0, 0, -20)); GIRL.set_expr("tender")
            uu = ramp(t, e["outside"], e["girl"]); loc = push(H+Vector((9.0, -1.2, 2.0)), H+Vector((30, -8, 9.0)), uu); tgt = push(H+Vector((2.2, 0.4, 1.7)), H+Vector((2.0, 0.0, 2.2)), uu); lens = lerp(24, 22, uu)
        else:  # S10: the granddaughter tugs his sleeve: "Grandpa? Can you take me to space?"
            OLDP = H+Vector((2.4, 1.15, 1.12))
            OLD.pose((0, 0, -1.0), 0, armL=(-20, 0, -10), armR=(-20, 0, 10), legL=-64, legR=-64); OLD.set_expr("sleep")
            dp = H+Vector((0.4, -1.2, 0)); gp = H+Vector((1.2, -1.95, 0))
            turn = ease(ramp(t, L[10]+2.4, L[10]+3.2))
            DAD.pose(tuple(dp), lerp(49, 95, turn), armL=(-8, 0, -6), armR=(-8, 0, 6), head=(lerp(12, 0, turn), 0, 0)); DAD.set_expr("tender" if t < L[10]+2.4 else "happy"); DAD.mouth(0)
            GIRL.pose(tuple(gp), 29, armL=(-105+15*math.sin(t*6), 0, -22), armR=(-10, 0, 6), head=(-20, 0, 0)); GIRL.set_expr("happy"); mouth(GIRL, "girl", t)
            if t < L[10]+2.4:
                uu = ramp(t, e["girl"], L[10]+2.4); loc = push(H+Vector((3.4, -3.45, 1.7)), H+Vector((3.2, -3.3, 1.65)), uu); tgt = H+Vector((0.8, -1.55, 1.55)); lens = 26; fstop = 3.2
            else:  # dad looks out the window toward the rocket pad — he smiles
                uu = ramp(t, L[10]+2.4, END); loc = push(H+Vector((5.3, -2.7, 2.2)), H+Vector((5.1, -2.4, 2.15)), uu); tgt = dp+Vector((0, 0, 2.2)); lens = 30
        # ---- camera ----
        loc = Vector(loc)+Vector((0.03*math.sin(t*1.3), 0.03*math.sin(t*1.7), 0.03*math.sin(t*1.1)))
        if shake: loc = loc+Vector((math.sin(t*91)*shake, math.sin(t*73)*shake, math.sin(t*83)*shake))
        cam.location = loc; cam.rotation_euler = (Vector(tgt)-loc).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = lens
        cam.data.clip_end = 3000 if inspace else 800; cam.data.dof.use_dof = fstop > 0; cam.data.dof.focus_distance = (Vector(tgt)-loc).length; cam.data.dof.aperture_fstop = fstop or 8
    oldrig = empty("oldrig", HOSP+Vector((2.4, 1.15, 1.12))); oldrig.rotation_euler = (R(-26), 0, 0); OLD.root.parent = oldrig
    if mode == "stills":
        os.makedirs(os.path.join(HERE, "st"), exist_ok=True)
        for t in [float(x) for x in ARGS[1].split(",")]:
            frame(t)
            bpy.context.view_layer.update()
            if os.environ.get("DBG"): print("DBG", t, "dad", tuple(round(v, 2) for v in DAD.root.matrix_world.translation-HOSP), "old", tuple(round(v, 2) for v in OLD.head.matrix_world.translation-HOSP), "cam", tuple(round(v, 2) for v in cam.location-HOSP)); continue
            sc.render.filepath = os.path.join(HERE, "st", f"t{t:05.2f}.png"); bpy.ops.render.render(write_still=True)
    else:
        a, b = int(ARGS[1]), int(ARGS[2]); FR = os.environ.get("OUT", os.path.join(HERE, "fr")); os.makedirs(FR, exist_ok=True)
        for fr in range(a, b):
            out = os.path.join(FR, f"{fr:04d}.png")
            if os.path.exists(out) and not os.environ.get("FORCE"): continue
            frame(fr/FPS); sc.render.filepath = out; bpy.ops.render.render(write_still=True)
main()
