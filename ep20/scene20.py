"""NOOB W 'In this town' Ep5 — The last one awake.  python3 scene20.py stills t1,t2 | frames a b"""
import bpy, math, json, os, sys, random
from mathutils import Vector, Euler
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
from rbx import RChar, noob_full, cloth, dress, wood, HR, HH
from world import text3d
import env
TL = json.load(open(os.path.join(HERE, "timeline.json"))); AMP = json.load(open(os.path.join(HERE, "amp.json")))
L = {int(k): v for k, v in TL["lines"].items()}; D = {int(k): v for k, v in TL["dur"].items()}; EV = TL["ev"]; END = TL["end"]
HC = json.load(open(os.path.join(HERE, "hairs", "colors.json")))
FAR = Vector((0, 0, -900))
ROOM = Vector((200.0, 0.0, 0.0))     # the kids' bedroom set
SKY = Vector((-300.0, 0.0, 0.0))     # the town above the clouds

def box(name, a, b, m, bevel=0.03, parent=None):
    a, b = Vector(a), Vector(b); return rbox(name, tuple(b-a), tuple((a+b)/2), m, bevel, parent)
def cyl(name, r, h, loc, m, rot=(0, 0, 0), v=32, parent=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=h, location=loc, rotation=rot); o = bpy.context.object; o.name = name; o.data.materials.append(m); bpy.ops.object.shade_smooth()
    if parent: o.parent = parent
    return o
def emit_mat(name, col, strength):
    m = mat(name, col, 0.5); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = strength; return m
def estr(m, s): m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = s
def light(name, kind, col, energy, loc, size=0.5):
    l = bpy.data.lights.new(name, kind); l.color = col; l.energy = energy
    if kind == "AREA": l.size = size
    else: l.shadow_soft_size = size
    o = bpy.data.objects.new(name, l); bpy.context.scene.collection.objects.link(o); o.location = loc; return o
def texture_img(path, size, draw, bg=(250, 248, 240)):
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new("RGB", size, bg); d = ImageDraw.Draw(im); F = lambda s: ImageFont.truetype(os.path.join(HERE, "Anton-Regular.ttf"), s)
    draw(im, d, F); im.save(path); return path
def plane_img(name, path, w, h, loc, rot, emit=0.0, parent=None, rough=0.8):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.name = name; o.scale = (w, h, 1)
    m = bpy.data.materials.new(name+"m"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = rough
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(path); nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    if emit: nt.links.new(t.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    o.data.materials.append(m)
    if parent: o.parent = parent
    return o, b

def add_hair(ch, key):
    for o in [o for o in ch.head.children if any(k in o.name for k in ("hair", "tuft", "fringe"))]: o.hide_render = True
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(HERE, "hairs", key+".glb"))
    h = [o for o in bpy.data.objects if o not in before and o.type == "MESH"][0]
    mw = h.matrix_world.copy(); h.parent = None; h.matrix_world = mw
    bpy.context.view_layer.objects.active = h; h.select_set(True); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); h.select_set(False)
    m = bpy.data.materials.get("hair_"+key)
    if m is None:
        m = bpy.data.materials.new("hair_"+key); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*[c**2.2 for c in HC[key]], 1); b.inputs["Roughness"].default_value = 0.32; b.inputs["Coat Weight"].default_value = 0.25; b.inputs["Coat Roughness"].default_value = 0.15
    h.data.materials.clear(); h.data.materials.append(m)
    for p in h.data.polygons: p.use_smooth = True
    h.parent = ch.head; h.location = (0, 0, {'gpa': 0.1}.get(key, 0.0)); h.rotation_mode = "XYZ"; h.rotation_euler = (0, 0, 0); h.scale = (0.9, 0.9, 0.62) if key == 'gpa' else (1, 1, 1); return h

def main():
    mode = ARGS[0]; sc = setup(50 if mode == "stills" else 100)
    sun = bpy.data.objects["sun"]
    # ---------------- WORLD: day HDRI / night HDRI / starry dream sky ----------------
    w = sc.world; nt = w.node_tree; nt.nodes.clear(); Nn = nt.nodes; Lk = nt.links.new
    out = Nn.new("ShaderNodeOutputWorld"); tc = Nn.new("ShaderNodeTexCoord"); mp = Nn.new("ShaderNodeMapping"); Lk(tc.outputs["Generated"], mp.inputs[0]); mp.inputs["Rotation"].default_value = (0, 0, R(200))
    ed = Nn.new("ShaderNodeTexEnvironment"); ed.image = bpy.data.images.load(os.path.join(HERE, "assets", "hdri", "kloofendal_38d_partly_cloudy_puresky.hdr")); Lk(mp.outputs[0], ed.inputs[0])
    en = Nn.new("ShaderNodeTexEnvironment"); en.image = bpy.data.images.load(os.path.join(HERE, "assets", "hdri", "qwantani_night_puresky.hdr")); Lk(mp.outputs[0], en.inputs[0])
    bd = Nn.new("ShaderNodeBackground"); Lk(ed.outputs["Color"], bd.inputs[0]); bn = Nn.new("ShaderNodeBackground"); Lk(en.outputs["Color"], bn.inputs[0]); bn.inputs[1].default_value = 0.12
    m1 = Nn.new("ShaderNodeMixShader"); Lk(bd.outputs[0], m1.inputs[1]); Lk(bn.outputs[0], m1.inputs[2])
    sep = Nn.new("ShaderNodeSeparateXYZ"); Lk(tc.outputs["Generated"], sep.inputs[0])
    dr = Nn.new("ShaderNodeValToRGB"); dr.color_ramp.elements[0].color = (0.32, 0.18, 0.55, 1); dr.color_ramp.elements[1].color = (0.03, 0.05, 0.2, 1); dr.color_ramp.elements[0].position = 0.45; dr.color_ramp.elements[1].position = 0.85; Lk(sep.outputs["Z"], dr.inputs[0])
    vo = Nn.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 380; Lk(tc.outputs["Generated"], vo.inputs["Vector"])
    stv = Nn.new("ShaderNodeMapRange"); stv.clamp = True; Lk(vo.outputs["Distance"], stv.inputs[0]); stv.inputs[1].default_value = 0.07; stv.inputs[2].default_value = 0.0; stv.inputs[4].default_value = 5.0
    add = Nn.new("ShaderNodeMix"); add.data_type = "RGBA"; add.blend_type = "ADD"; add.inputs[0].default_value = 1.0; Lk(dr.outputs[0], add.inputs[6]); Lk(stv.outputs[0], add.inputs[7])
    bs = Nn.new("ShaderNodeBackground"); Lk(add.outputs[2], bs.inputs[0]); bs.inputs[1].default_value = 1.0
    m2 = Nn.new("ShaderNodeMixShader"); Lk(m1.outputs[0], m2.inputs[1]); Lk(bs.outputs[0], m2.inputs[2]); Lk(m2.outputs[0], out.inputs[0])
    DR0, DR1 = dr.color_ramp.elements[0], dr.color_ramp.elements[1]
    def world(day, night, dream, sky=False):
        bd.inputs[1].default_value = day; m1.inputs[0].default_value = night; m2.inputs[0].default_value = dream
        if sky: DR0.color = (0.32, 0.18, 0.55, 1); DR1.color = (0.03, 0.05, 0.2, 1); bs.inputs[1].default_value = 1.0
        else: DR0.color = (0.05, 0.08, 0.2, 1); DR1.color = (0.006, 0.01, 0.04, 1); bs.inputs[1].default_value = 1.0
    # ---------------- materials ----------------
    WHITE = mat("white", (0.93, 0.93, 0.92), 0.5); GLASS = mat("glass", (0.1, 0.16, 0.22), 0.06)
    GRASS = env.pbr("grass", "leafy_grass", (0.75, 1.2, 0.55), 0.35, bump=0.8); asph = env.pbr("asphalt", "asphalt_02", (0.75, 0.75, 0.78), 0.3); side = mat("sidewalk", (0.7, 0.7, 0.68), 0.8)
    # ================= SET A: the town at night =================
    box("grassfar", (-160, -90, -0.05), (160, 160, 0.0), GRASS, 0.0); box("road", (-160, -3.2, 0), (160, 3.2, 0.05), asph, 0.0)
    for x in range(-150, 150, 6): box("dash", (x, -0.12, 0.05), (x+3, 0.12, 0.06), WHITE, 0.0)
    for sy in (1, -1):
        box("walk", (-160, 3.2 if sy > 0 else -5.2, 0), (160, 5.2 if sy > 0 else -3.2, 0.18), side, 0.0)
        box("curb", (-160, sy*3.2-0.12, 0), (160, sy*3.2+0.12, 0.22), mat("curb", (0.6, 0.6, 0.58), 0.7), 0.02)
    WIN = []   # (x, material, off_time_key) — each house has its own window light so they can go out one by one
    def house(x, wall, roof, door, y0=10.0, two=False):
        hgt = 7.6 if two else 4.6
        box("wall", (x-3.2, y0, 0), (x+3.2, y0+6, hgt), wall, 0.05)
        for s in (-1, 1):
            r = rbox("roof", (7.4, 3.9, 0.35), (x, y0+3+s*1.55, hgt+0.9), roof, 0.05); r.rotation_euler = (math.radians(-s*35), 0, 0)
        box("door", (x-0.6, y0-0.06, 0), (x+0.6, y0+0.02, 2.4), door, 0.03)
        ms = []
        rows = (2.1, 5.1) if two else (2.1,)
        for wx in (-2.0, 2.0):
            wm = emit_mat(f"win{len(WIN)}_{wx}", (1.0, 0.72, 0.38), 3.0); ms.append(wm)
            for wz in rows:
                box("win", (wx+x-0.75, y0-0.05, wz), (wx+x+0.75, y0+0.02, wz+1.4), wm, 0.02); box("sill", (wx+x-0.85, y0-0.15, wz-0.1), (wx+x+0.85, y0+0.02, wz), WHITE, 0.01)
        box("lawn", (x-4, 5.2, 0), (x+4, y0, 0.06), GRASS, 0.02)
        for k in range(9): box("fence", (x-4+k, 5.25, 0), (x-3.9+k, 5.35, 0.9), WHITE, 0.01)
        WIN.append((x, ms)); return ms
    cols = [(0.9, 0.35, 0.3), (0.35, 0.55, 0.95), (0.98, 0.85, 0.45), (0.45, 0.75, 0.45), (0.95, 0.6, 0.4), (0.6, 0.5, 0.9), (0.9, 0.9, 0.85), (0.5, 0.8, 0.85)]
    roof1 = env.pbr("roofA", "clay_roof_tiles_02", (1, 1, 1), 0.6); roof2 = env.pbr("roofB", "grey_roof_tiles", (1, 1, 1), 0.6)
    for i, x in enumerate((-40, -30, -20, -10, 10, 20, 30, 40)):
        wl = env.pbr(f"wall{i}", "painted_plaster_wall", tuple(0.35+0.65*v for v in cols[i]), 0.5)
        house(x, wl, roof1 if i % 2 else roof2, mat(f"door{i}", (0.3, 0.4, 0.9) if i % 2 else (0.55, 0.25, 0.15), 0.5))
    hw = env.pbr("herowall", "painted_plaster_wall", (0.62, 0.8, 1.0), 0.5)
    HWIN = house(0, hw, roof2, mat("herodoor", (0.95, 0.95, 0.93), 0.4), two=True)   # [sister's (left), Noob's (right)]
    for k, x in enumerate((-35, -25, -15, -5.5, 15, 25, 35)): env.place("tree_small_02", (x, 7.4, 0.0), yaw=k*1.3, s=0.9+0.15*(k % 3))
    for k, x in enumerate(range(-43, 44, 4)):
        if abs(x) > 5: env.place("shrub_01" if k % 2 else "shrub_03", (x+0.5, 9.4, 0.0), yaw=k*0.9, s=0.9)
    env.place("fire_hydrant", (-9.6, -4.5, 0.18), yaw=0.3)
    lamps = []
    for lx in (-14, -4, 8, 22):
        cyl("lp", 0.08, 5.0, (lx, -4.7, 2.5), mat("lpm", (0.2, 0.2, 0.22), 0.4)); box("arm", (lx, -4.75, 4.9), (lx+1.0, -4.65, 5.0), mat("lpm2", (0.2, 0.2, 0.22), 0.4))
        sph("bulb", (lx+1.0, -4.7, 4.82), (0.22, 0.22, 0.12), emit_mat("bulbm", (1, 0.82, 0.5), 6.0), None, 12)
        lamps.append(light("pl", "POINT", (1, 0.78, 0.5), 220, (lx+1.0, -4.7, 4.5), 0.4).data)
    SWIN = []
    for i, x in enumerate((-36, -24, -12, 0, 12, 24, 36)):
        wl = env.pbr(f"swall{i}", "brick_4" if i % 2 else "painted_plaster_wall", (1, 1, 1) if i % 2 else tuple(0.4+0.6*v for v in cols[(i+3) % 8]), 0.45)
        box("swall", (x-4, -16, 0), (x+4, -9, 5.2+(i % 3)), wl, 0.05); wm = emit_mat(f"swin{i}", (1.0, 0.72, 0.38), 3.0); SWIN.append(wm)
        for wx in (-2.2, 0, 2.2):
            for wz in (1.4, 3.6): box("swin", (x+wx-0.6, -9.06, wz), (x+wx+0.6, -8.98, wz+1.2), wm, 0.02)
    # the clock tower at the end of the street
    CT = Vector((-22.0, 22.0, 0.0)); stone = env.pbr("stone", "concrete_tiles", (0.85, 0.8, 0.72), 0.4)
    box("tower", CT+Vector((-2.2, -2.2, 0)), CT+Vector((2.2, 2.2, 15)), stone, 0.1); box("towertop", CT+Vector((-2.6, -2.6, 15)), CT+Vector((2.6, 2.6, 15.6)), stone, 0.1)
    r_ = bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=3.4, radius2=0.1, depth=4.0, location=CT+Vector((0, 0, 17.6)), rotation=(0, 0, R(45))); bpy.context.object.data.materials.append(roof2)
    CF = CT+Vector((0, -2.25, 11.5)); cyl("clockface", 1.6, 0.12, CF, emit_mat("clockm", (1.0, 0.9, 0.7), 0.9), rot=(R(90), 0, 0), v=48)
    cyl("clockrim", 1.72, 0.08, CF+Vector((0, 0.03, 0)), mat("rim", (0.15, 0.12, 0.1), 0.4), rot=(R(90), 0, 0), v=48)
    dk = mat("hand", (0.05, 0.05, 0.06), 0.4)
    for k in range(12):
        a = R(k*30); box("tick", CF+Vector((1.25*math.sin(a)-0.05, -0.1, 1.25*math.cos(a)-0.12)), CF+Vector((1.25*math.sin(a)+0.05, -0.07, 1.25*math.cos(a)+0.12)), dk, 0.01)
    HMIN = empty("hmin", CF+Vector((0, -0.12, 0))); box("hmn", (-0.05, -0.02, -0.1), (0.05, 0.02, 1.25), dk, 0.02, HMIN)
    HHR = empty("hhr", CF+Vector((0, -0.14, 0))); box("hhrm", (-0.08, -0.02, -0.1), (0.08, 0.02, 0.85), dk, 0.02, HHR)
    moon = sph("moon", (-60, 160, 70), (6, 6, 6), emit_mat("moonm", (0.95, 0.95, 1.0), 6.0), None, 32)
    # ================= SET B: the kids' bedroom (night + morning) =================
    O = ROOM; floor = env.pbr("floorw", "wood_planks_grey", (1.0, 0.82, 0.62), 0.6)
    wallm = env.pbr("roomwall", "painted_plaster_wall", (0.55, 0.62, 0.95), 0.5)
    box("rfloor", O+Vector((-4, -3.5, -0.1)), O+Vector((4, 3.0, 0)), floor, 0.0)
    box("rback", O+Vector((-4, 3.0, 0)), O+Vector((4, 3.2, 4.0)), wallm, 0.0)
    box("rleft", O+Vector((-4.2, -3.5, 0)), O+Vector((-4.0, 3.2, 4.0)), wallm, 0.0); box("rright", O+Vector((4.0, -3.5, 0)), O+Vector((4.2, 3.2, 4.0)), wallm, 0.0)
    box("rceil", O+Vector((-4.2, -3.5, 4.0)), O+Vector((4.2, 3.2, 4.2)), WHITE, 0.0)
    # window on the back wall between the beds, looking at the night town (a painted backdrop)
    WX = O+Vector((0, 3.0, 2.3))
    def town_bd(im, d, F):
        import random as r0; rr = r0.Random(5); d.rectangle((0, 0, 800, 600), fill=(14, 22, 52))
        for k in range(160): x, y = rr.randint(0, 800), rr.randint(0, 300); d.ellipse((x, y, x+3, y+3), fill=(220, 230, 255))
        d.ellipse((560, 60, 660, 160), fill=(240, 240, 255))
        for k in range(9):
            x0 = k*95-20; h = rr.randint(160, 260); d.rectangle((x0, 600-h, x0+80, 600), fill=(30, 34, 60)); d.polygon([(x0-8, 600-h), (x0+40, 600-h-50), (x0+88, 600-h)], fill=(40, 30, 50))
        # clock tower silhouette, lit face
        d.rectangle((120, 250, 190, 600), fill=(36, 36, 58)); d.ellipse((130, 280, 180, 330), fill=(255, 235, 190)); d.line((155, 305, 155, 285), fill=(30, 30, 30), width=4); d.line((155, 305, 155, 290), fill=(30, 30, 30), width=6)
    BDW, _ = plane_img("backdrop", texture_img(os.path.join(HERE, "backdrop.png"), (800, 600), town_bd), 5.2, 3.9, WX+Vector((0, 2.0, 0.2)), (R(90), 0, 0), emit=1.1)
    def day_bd(im, d, F):
        import random as r0; rr = r0.Random(5)
        for y in range(600): c = int(150+90*y/600); d.line((0, y, 800, y), fill=(int(c*0.75), int(c*0.9), 255))
        d.ellipse((560, 50, 680, 170), fill=(255, 245, 200))
        for k in range(9):
            x0 = k*95-20; h = rr.randint(160, 260); d.rectangle((x0, 600-h, x0+80, 600), fill=[(230, 140, 120), (150, 180, 240), (245, 220, 140), (150, 210, 150)][k % 4]); d.polygon([(x0-8, 600-h), (x0+40, 600-h-50), (x0+88, 600-h)], fill=(170, 90, 70))
        d.rectangle((120, 250, 190, 600), fill=(200, 190, 170)); d.ellipse((130, 280, 180, 330), fill=(255, 250, 235))
    BDD, _ = plane_img("backdrop_day", texture_img(os.path.join(HERE, "backdrop_day.png"), (800, 600), day_bd), 5.2, 3.9, WX+Vector((0, 2.0, 0.2)), (R(90), 0, 0), emit=1.3)
    BDL = []  # lit windows on the backdrop that go out one by one
    rr = random.Random(11); lm_ = []
    for k in range(9):
        m_ = emit_mat(f"bdwin{k}", (1.0, 0.75, 0.4), 4.0); lm_.append(m_)
        x = -2.2+k*0.55; box("bdw", WX+Vector((x-0.07, 1.95, -1.0+rr.uniform(-0.3, 0.2))), WX+Vector((x+0.07, 1.96, -0.82+rr.uniform(-0.3, 0.2))), m_, 0.0)
    BDL = lm_
    wf = mat("winframe", (0.95, 0.95, 0.95), 0.4)
    box("wfl", WX+Vector((-1.1, -0.1, -0.9)), WX+Vector((-1.0, 0.25, 0.9)), wf, 0.01); box("wfr", WX+Vector((1.0, -0.1, -0.9)), WX+Vector((1.1, 0.25, 0.9)), wf, 0.01)
    box("wft", WX+Vector((-1.1, -0.1, 0.9)), WX+Vector((1.1, 0.25, 1.0)), wf, 0.01); box("wfb", WX+Vector((-1.2, -0.2, -1.0)), WX+Vector((1.2, 0.25, -0.9)), wf, 0.01)
    box("wfm", WX+Vector((-0.03, -0.06, -0.9)), WX+Vector((0.03, 0.2, 0.9)), wf, 0.01)
    # hole in the back wall for the window: cut by placing the backdrop behind a frame; wall pieces around it
    bpy.data.objects["rback"].hide_render = True
    box("rbackL", O+Vector((-4, 3.0, 0)), O+Vector((-1.05, 3.2, 4.0)), wallm, 0.0); box("rbackR", O+Vector((1.05, 3.0, 0)), O+Vector((4, 3.2, 4.0)), wallm, 0.0)
    box("rbackB", O+Vector((-1.05, 3.0, 0)), O+Vector((1.05, 3.2, 1.4)), wallm, 0.0); box("rbackT", O+Vector((-1.05, 3.0, 3.2)), O+Vector((1.05, 3.2, 4.0)), wallm, 0.0)
    curt = mat("curtain", (0.95, 0.55, 0.35), 0.8)
    for s in (-1, 1): box("curt", WX+Vector((s*1.15-0.25, -0.25, -1.2)), WX+Vector((s*1.15+0.25, -0.15, 1.25)), curt, 0.08)
    def bed(cx, quilt_col, name, chest, sc_):
        bw = wood(name+"bw"); quilt = cloth(name+"quilt", quilt_col, "knit", 0.8); sheet = mat(name+"sheet", (0.95, 0.95, 0.97), 0.7)
        P = O+Vector((cx, 0.6, 0))
        box(name+"frame", P+Vector((-0.85, -1.6, 0.0)), P+Vector((0.85, 1.6, 0.45)), bw, 0.04); box(name+"head", P+Vector((-0.9, 1.6, 0)), P+Vector((0.9, 1.78, 1.35)), bw, 0.06)
        box(name+"foot", P+Vector((-0.9, -1.78, 0)), P+Vector((0.9, -1.6, 0.8)), bw, 0.06)
        box(name+"matt", P+Vector((-0.8, -1.55, 0.45)), P+Vector((0.8, 1.55, 0.7)), sheet, 0.08)
        box(name+"pillow", P+Vector((-0.55, 0.85, 0.68)), P+Vector((0.55, 1.5, 0.76)), sheet, 0.04)
        bl = box(name+"blanket", P+Vector((-0.86, -1.62, 0.55)), P+Vector((0.86, chest, 0.72+0.55*sc_)), quilt, 0.1)
        return P, bl
    NB, NBL = bed(-2.0, (0.1, 0.4, 0.85), "nbed", 0.62, 0.72)      # the Noob's bed (blue)
    SB, SBL = bed(2.0, (0.95, 0.5, 0.7), "sbed", 0.65, 0.5)       # the sister's bed (pink)
    box("table", O+Vector((-0.45, 1.6, 0)), O+Vector((0.45, 2.4, 0.75)), wood("tablew"), 0.04)
    NL = sph("nightlamp", O+Vector((0.0, 2.0, 0.95)), (0.18, 0.18, 0.2), emit_mat("nlm", (1.0, 0.7, 0.35), 6.0), None, 20)
    NLL = light("nlight", "POINT", (1.0, 0.65, 0.35), 60, O+Vector((0, 1.9, 1.2)), 0.25)
    STARM = emit_mat("starm", (0.6, 0.85, 1.0), 0.0); STAR = empty("star"); sph("starb", (0, 0, 0), (0.09, 0.09, 0.09), STARM, STAR, 16)
    for k in range(5): sph("starp", (0.12*math.sin(R(k*72)), 0, 0.12*math.cos(R(k*72))), (0.05, 0.05, 0.05), STARM, STAR, 8)
    STARL = light("starl", "POINT", (0.5, 0.8, 1.0), 0, (0, 0, 0), 0.1); STARL.parent = STAR
    # poster + rug + teddy
    def posterf(im, d, F): d.rectangle((0, 0, 300, 420), fill=(30, 90, 220)); d.text((150, 200), "W", font=F(260), fill=(255, 255, 255), anchor="mm"); d.text((150, 380), "NOOB", font=F(60), fill=(255, 210, 60), anchor="mm")
    plane_img("poster", texture_img(os.path.join(HERE, "poster.png"), (300, 420), posterf), 0.75, 1.05, O+Vector((-3.98, -0.4, 2.4)), (R(90), 0, R(90)))
    cyl("rug", 0.85, 0.02, O+Vector((0, -0.4, 0.01)), mat("rugm", (0.95, 0.85, 0.45), 0.9), v=48)
    tb = mat("teddy", (0.6, 0.4, 0.22), 0.9); TED = empty("teddy")
    sph("tbody", (0, 0, 0.18), (0.16, 0.13, 0.19), tb, TED, 16); sph("thead", (0, 0, 0.42), (0.13, 0.12, 0.12), tb, TED, 16)
    for s in (-1, 1): sph("tear", (s*0.1, 0, 0.53), (0.05, 0.03, 0.05), tb, TED, 10)
    MOONL = light("moonl", "AREA", (0.55, 0.7, 1.0), 120, WX+Vector((0, 0.6, 0.4)), 2.0); MOONL.rotation_euler = (R(-70), 0, 0)
    MORNL = light("mornl", "AREA", (1.0, 0.85, 0.6), 0, WX+Vector((0, -0.4, 0.5)), 2.4); MORNL.rotation_euler = (R(-62), 0, R(10))
    FILL = light("fill", "AREA", (0.75, 0.8, 1.0), 0, (0, 0, 0), 1.5)     # soft key that follows the camera so faces read
    # ================= SET C: the town above the clouds =================
    S = SKY; cl = emit_mat("cloudfl", (0.92, 0.9, 1.0), 0.25); ctex = bpy.data.textures.new("ctex", "CLOUDS"); ctex.noise_scale = 0.8
    for k in range(70):
        r0 = random.Random(500+k); c = sph("cfl", S+Vector((r0.uniform(-26, 26), r0.uniform(-12, 40), r0.uniform(-1.6, -0.6))), (r0.uniform(3, 6), r0.uniform(3, 6), r0.uniform(1.0, 1.8)), cl, None, 20)
        dm = c.modifiers.new("d", "DISPLACE"); dm.texture = ctex; dm.strength = 0.8
    pal = [(1.0, 0.8, 0.9), (0.8, 0.9, 1.0), (1.0, 0.95, 0.75), (0.85, 1.0, 0.85), (0.95, 0.85, 1.0)]
    for k, (x, y) in enumerate([(-9, 14), (-3.5, 18), (3, 16), (9, 13), (-14, 22), (14, 21), (0, 26)]):
        hm = mat(f"skyh{k}", pal[k % 5], 0.5); P = S+Vector((x, y, -0.2))
        box("skyh", P+Vector((-1.8, -1.6, 0)), P+Vector((1.8, 1.6, 3.2)), hm, 0.12)
        rf = rbox("skyr", (4.2, 2.2, 0.3), tuple(P+Vector((0, -0.75, 3.75))), mat(f"skyrf{k}", (0.95, 0.95, 1.0), 0.4), 0.08); rf.rotation_euler = (R(-35), 0, 0)
        rf = rbox("skyr", (4.2, 2.2, 0.3), tuple(P+Vector((0, 0.75, 3.75))), mat(f"skyrf{k}", (0.95, 0.95, 1.0), 0.4), 0.08); rf.rotation_euler = (R(35), 0, 0)
        for wx in (-0.9, 0.9): box("skyw", P+Vector((wx-0.4, -1.65, 1.4)), P+Vector((wx+0.4, -1.58, 2.3)), emit_mat(f"skywm{k}", (1.0, 0.85, 0.55), 5.0), 0.02)
    LAN = []
    for k in range(24):
        r0 = random.Random(800+k); lm = emit_mat(f"lan{k}", [(1.0, 0.75, 0.35), (0.6, 0.85, 1.0), (1.0, 0.6, 0.8)][k % 3], 7.0)
        LAN.append((sph("lantern", S+Vector((r0.uniform(-14, 14), r0.uniform(0, 30), r0.uniform(3, 10))), (0.18, 0.18, 0.24), lm, None, 12), r0.uniform(0, 6)))
    SKYL = light("skyl", "AREA", (0.85, 0.8, 1.0), 0, S+Vector((0, -6, 9)), 10); SKYL.rotation_euler = (R(40), 0, 0)
    # the sky whale (Ep4) gliding far behind
    W_ = empty("whale"); wbm = mat("whaleb", (0.08, 0.2, 0.5), 0.3); bwm = wbm.node_tree.nodes["Principled BSDF"]; bwm.inputs["Emission Color"].default_value = (0.3, 0.7, 1.0, 1); bwm.inputs["Emission Strength"].default_value = 0.6
    spot = emit_mat("whalespot", (0.5, 0.95, 1.0), 12.0)
    for nm, loc, scl in (("wb1", (0, -1.5, 0), (3.9, 10.5, 3.3)), ("wb2", (0, -8.6, -0.15), (3.6, 4.8, 3.1)), ("wb3", (0, 6.0, 0.2), (2.2, 5.2, 1.9)), ("wb4", (0, 10.5, 0.35), (1.0, 2.6, 0.9))):
        o = sph(nm, loc, scl, wbm, W_, 32); o.modifiers.new("s", "SUBSURF").levels = 1
    for s_ in (-1, 1):
        f = sph("wfl", (s_*2.8, 13.0, 0.4), (3.2, 1.4, 0.28), wbm, W_, 24); f.rotation_euler = (0, 0, R(s_*28))
        f = sph("wfp", (s_*5.5, -4.6, -1.8), (3.4, 1.1, 0.25), wbm, W_, 24); f.rotation_euler = (0, R(s_*18), R(-s_*30))
    for k in range(40): r0 = random.Random(k); th = r0.uniform(0.4, 2.6); ph = r0.uniform(0.4, 2.7); sph("ws", (3.95*math.sin(th)*math.cos(ph), -1.5+10.5*math.cos(th), 3.3*math.sin(th)*math.sin(ph)), (0.2, 0.2, 0.2), spot, W_, 8)
    W_.scale = (0.9, 0.9, 0.9)
    SPARK = [sph("spark", FAR, (0.05, 0.05, 0.05), emit_mat(f"spk{k % 3}", [(0.7, 0.9, 1.0), (1.0, 0.9, 0.6), (0.9, 0.7, 1.0)][k % 3], 18.0), None, 8) for k in range(60)]
    GLOWL = light("glowl", "POINT", (0.6, 0.85, 1.0), 0, FAR, 0.6)
    # ================= CAST =================
    KID = noob_full("kid"); KID.root.scale = (0.72, 0.72, 0.72)
    SIS = RChar("sis", (0.98, 0.79, 0.12), (0.98, 0.55, 0.75), (0.95, 0.85, 0.95), "npc"); dress(SIS, cloth("sispj", (0.98, 0.55, 0.75), "knit", 0.8), cloth("sispp", (0.95, 0.82, 0.92), "knit", 0.8)); add_hair(SIS, "pig"); SIS.root.scale = (0.5, 0.5, 0.5)
    GPA = RChar("gpa", (0.98, 0.79, 0.12), (0.45, 0.28, 0.16), (0.42, 0.42, 0.45), "npc", face_kind="old"); dress(GPA, cloth("cardigan", (0.5, 0.3, 0.17), "knit", 0.8), cloth("gpants", (0.4, 0.4, 0.43), "denim", 0.8)); add_hair(GPA, "gpa")
    hatm = mat("hatm", (0.3, 0.2, 0.12), 0.6); HAT = empty("hat"); cyl("hatbrim", 0.42, 0.04, (0, 0, 0), hatm, parent=HAT); cyl("hatcrown", 0.27, 0.3, (0, 0, 0.17), hatm, parent=HAT); cyl("hatbnd", 0.275, 0.07, (0, 0, 0.07), mat("hatband", (0.12, 0.08, 0.05), 0.5), parent=HAT)
    specs = [((0.95, 0.8, 0.65), (0.85, 0.3, 0.3), (0.2, 0.2, 0.3), "messy"), ((0.55, 0.36, 0.24), (0.25, 0.6, 0.3), (0.35, 0.3, 0.25), "afro"),
             ((0.9, 0.72, 0.58), (0.5, 0.3, 0.8), (0.15, 0.15, 0.2), "long"), ((0.98, 0.79, 0.12), (0.95, 0.6, 0.15), (0.2, 0.25, 0.45), "spiky"),
             ((0.8, 0.6, 0.45), (0.3, 0.7, 0.85), (0.4, 0.4, 0.42), "pony"), ((0.95, 0.85, 0.75), (0.95, 0.95, 0.95), (0.25, 0.25, 0.3), "bob"),
             ((0.55, 0.36, 0.24), (0.2, 0.75, 0.6), (0.3, 0.3, 0.35), "slick"), ((0.98, 0.79, 0.12), (0.9, 0.2, 0.25), (0.15, 0.15, 0.2), "blue")]
    folk = []
    for k, sp_ in enumerate(specs): f = RChar(f"folk{k}", *sp_[:3], "npc"); add_hair(f, sp_[3]); folk.append(f)
    SKYFOLK = []   # the gentle people of the sky town wave from a distance
    for k, (sk, sh, key) in enumerate([((0.95, 0.85, 0.75), (0.85, 0.85, 1.0), "long"), ((0.55, 0.36, 0.24), (1.0, 0.85, 0.5), "messy"), ((0.98, 0.79, 0.12), (0.8, 1.0, 0.85), "bob")]):
        f = RChar(f"sky{k}", sk, sh, (0.9, 0.9, 0.95), "npc"); add_hair(f, key); SKYFOLK.append(f)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24
    def walk(ph, amp=28): s_ = math.sin(ph); return (amp*s_, 0, -6), (-amp*s_, 0, 6), -amp*1.1*s_, amp*1.1*s_
    def push(a, b, u): return Vector(a).lerp(Vector(b), ease(u))
    def mouth(ch, who, t):
        f = min(int(t*FPS), len(AMP[who])-1); ch.mouth(AMP[who][f], (t % 3.7) < 0.09)
    def yaw_to(a, b): v = Vector(tuple(b)[:2])-Vector(tuple(a)[:2]); return math.degrees(math.atan2(v.x, -v.y))
    def lying(ch, P, scale, roll=0.0):  # on the bed: feet toward -y, head on the pillow (+y), face up
        ch.pose(tuple(P+Vector((0, 1.25-2.65*scale, 0.7+0.25*scale))), 0, armL=(0, 0, -4), armR=(0, 0, 4), lean=-90, roll=roll, head=(0, 0, 0))
    def clock(t):  # minutes: 11:58 -> 12:00 exactly at the strike
        mins = 59.0+ramp(t, 0, EV["strike"]) if t < EV["strike"] else 60.0
        mins = 58.2+1.8*ease(ramp(t, 0, EV["strike"])) if t < EV["strike"] else 60.0
        HMIN.rotation_euler = (0, R(mins*6), 0); HHR.rotation_euler = (0, R((11+mins/60)*30), 0)
    def sparkles(center, t0, t, inward=False, n=60, spread=1.4):
        for k, s_ in enumerate(SPARK[:n]):
            r0 = random.Random(k); u = ramp(t, t0+r0.uniform(0, 0.6), t0+1.6+r0.uniform(0, 0.6))
            if u <= 0 or u >= 1: s_.location = FAR; continue
            d = Vector((r0.uniform(-1, 1), r0.uniform(-1, 1), r0.uniform(0.2, 1.5))).normalized()*spread*r0.uniform(0.4, 1.0)
            uu = (1-u) if inward else u
            s_.location = center+Vector((0, 0, r0.uniform(0, 1.2)))+d*uu+Vector((0, 0, 1.2*uu)); z = 0.028*math.sin(math.pi*u); s_.scale = (z, z, z)
        for s_ in SPARK[n:]: s_.location = FAR

    def frame(t):
        e = EV
        for ch in (KID, SIS, GPA, *folk, *SKYFOLK): ch.root.location = FAR
        KID.root.scale = (0.72, 0.72, 0.72); BDW.hide_render = False; BDD.hide_render = True
        for s_ in SPARK: s_.location = FAR
        HAT.location = FAR; STAR.location = FAR; TED.location = FAR; W_.location = FAR; GLOWL.location = FAR; GLOWL.data.energy = 0; STARL.data.energy = 0; FILL.data.energy = 0
        clock(t)
        # window lights: the town goes dark during the race to sleep, one by one
        order = [3, 6, 1, 5, 0, 7, 2, 4]
        for j, (x, ms) in enumerate(WIN[:-1]):
            off = e["rush"]+0.6+order[j]*((e["lights"]+2.0-e["rush"])/8)
            for m_ in ms: estr(m_, 0.0 if t > off else 3.0)
        for j, m_ in enumerate(SWIN): estr(m_, 0.0 if t > e["rush"]+0.3+j*0.45 else 3.0)
        sis_on = t < e["sisoff"]; kid_on = t < e["strike"]+0.4 or (t >= e["final"])
        estr(HWIN[0], 3.0 if sis_on else 0.0); estr(HWIN[1], 3.5 if kid_on else 0.0)
        for k, m_ in enumerate(BDL): estr(m_, 0.0 if t > e["lights"]+0.4+k*0.35 else 4.0)
        morning = e["morning"] <= t < e["final"]
        world(0.0, 1.0, 1.0); sun.data.energy = 0.25; sun.data.color = (0.6, 0.7, 1.0); sun.rotation_euler = (R(50), 0, R(140))
        for pl in lamps: pl.energy = 220
        MOONL.data.energy = 140; MORNL.data.energy = 0; NLL.data.energy = 60; estr(NL.data.materials[0], 6.0); SKYL.data.energy = 0
        fstop = 0; fill = 0.0
        if t < e["bed"]:  # ---- A: the hook over the town, then the race to sleep
            if t < L[1]-0.3:  # S1: slow crane down from the clock tower to the street
                u = ramp(t, 0, L[1]-0.3); loc = push(CF+Vector((6, -16, 2)), Vector((6, -12, 4.5)), u); tgt = push(CF, Vector((0, 8, 3.5)), ease(ramp(t, 1.2, L[1]-0.3))); lens = lerp(26, 20, u)
            else:  # S2: everyone runs home, lights snap off
                u = ramp(t, L[1]-0.3, e["bed"]); loc = push((15, -6.5, 4.5), (13, -6.0, 4.0), u); tgt = push((-6, 3, 1.0), (-7, 4, 1.2), u); lens = 20
            run = ramp(t, L[1]-0.5, e["bed"])
            for k, ch in enumerate(folk):
                r0 = random.Random(k); x0 = -12+k*2.6+r0.uniform(-0.6, 0.6); y0 = -1.5+r0.uniform(-1, 1); door = Vector((round(x0/10)*10 or 10, 9.9, 0.06))
                if t < L[1]-0.5:
                    ch.pose((x0, y0, 0.06), yaw_to((x0, y0), (x0+1, y0+2))+r0.uniform(-30, 30), armL=(-10, 0, -6), armR=(-10, 0, 6)); ch.set_expr("happy"); ch.mouth(0, (t+k) % 4 < 0.1)
                else:
                    u2 = clamp(run*1.4-r0.uniform(0, 0.3)); p = Vector((x0, y0, 0.06)).lerp(door, u2); aL, aR, l1, l2 = walk(t*11+k, 45)
                    if u2 >= 1: ch.root.location = FAR; continue
                    ch.pose(tuple(p), yaw_to((x0, y0), door), armL=aL, armR=aR, legL=l1, legR=l2, lean=12); ch.set_expr("shock"); ch.mouth(0.6)
        elif t < e["lights"]:  # ---- B: the bedroom, night
            fill = 1.0
            if t < L[3]-0.3:  # S3: the Noob tossing, eyes squeezed shut: "Come on... sleep..."
                rl = 4*math.sin(t*2.4); lying(KID, NB, 0.72, rl); KID.neck.rotation_euler = (0, 0, R(-25*math.sin(t*1.7))); KID.set_expr("angry" if t < L[2]+D[2] else "sad"); mouth(KID, "kid", t)
                lying(SIS, SB, 0.5); SIS.set_expr("sad"); SIS.mouth(0)
                u = ramp(t, e["bed"], L[3]-0.3)
                if u < 0.3: loc = push(O+Vector((-0.4, -3.2, 2.6)), O+Vector((-0.7, -2.8, 2.4)), u/0.3); tgt = NB+Vector((0, 0.7, 0.9)); lens = 22
                else: loc = push(NB+Vector((0.55, -0.05, 1.75)), NB+Vector((0.45, 0.1, 1.65)), (u-0.3)/0.7); tgt = NB+Vector((0, 0.95, 0.92)); lens = 30; fstop = 2.8
            elif t < L[4]-0.3:  # S4: the sister sits up, scared, with her teddy
                lying(KID, NB, 0.72); KID.set_expr("neutral"); KID.mouth(0)
                sp = SB+Vector((0, 0.2, 0.23)); SIS.pose(tuple(sp), 270, armL=(-70, 0, 20), armR=(-70, 0, -20), legL=-90, legR=-90, head=(8, 0, 0)); SIS.set_expr("cry"); mouth(SIS, "sis", t)
                TED.location = sp+Vector((-0.3, 0.05, 0.6)); TED.rotation_euler = (0, 0, R(-90)); TED.scale = (0.7, 0.7, 0.7)
                u = ramp(t, L[3]-0.3, L[4]-0.3); loc = push(sp+Vector((-1.75, -0.45, 1.5)), sp+Vector((-1.5, -0.4, 1.47)), u); tgt = sp+Vector((0, 0, 1.25)); lens = 32; fstop = 2.8
            else:  # S5: the Noob kneels by her bed: "it's okay..."; she lies down; he tucks her in
                kp = SB+Vector((-1.25, -0.3, 0)); kn = ease(ramp(t, L[4]-0.3, L[4]+0.4))
                KID.pose(tuple(kp+Vector((0, 0, -0.35*kn))), 90, armL=(-60, 0, 10), armR=(-75+10*math.sin(t*2), 0, -10), legL=-90*kn, legR=-10*kn, head=(10, 0, 0)); KID.set_expr("tender"); mouth(KID, "kid", t)
                if t < e["tuck"]:
                    sp = SB+Vector((0, 0.2, 0.23)); SIS.pose(tuple(sp), 270, armL=(-70, 0, 20), armR=(-70, 0, -20), legL=-90, legR=-90, head=(8, 0, 0)); SIS.set_expr("sad" if t < L[4]+1.5 else "tender"); SIS.mouth(0)
                else: lying(SIS, SB, 0.5); SIS.set_expr("tender" if t < e["tuck"]+1.0 else "sleep")
                TED.location = SB+Vector((0.35, 0.6, 0.95)); TED.rotation_euler = (R(-60), 0, R(-90))
                if t < e["tuck"]:
                    u = ramp(t, L[4]-0.3, e["tuck"]); sp_ = SB+Vector((0, 0.2, 0.7)); loc = push(sp_+Vector((0.75, -0.8, 0.75)), sp_+Vector((0.65, -0.7, 0.72)), u); tgt = kp+Vector((0, 0, 1.25)); lens = 30; fstop = 2.8
                else:
                    u = ramp(t, e["tuck"], e["lights"]); loc = push(SB+Vector((0.4, 0.25, 1.75)), SB+Vector((0.32, 0.4, 1.6)), u); tgt = SB+Vector((0, 1.05, 0.85)); lens = 30; fstop = 2.8
        elif t < e["sleep"]:  # ---- C: outside, the lights go out one by one; then her "Goodnight"
            if t < L[6]-0.3:
                u = ramp(t, e["lights"], L[6]-0.3); loc = push((14, -10, 7), (9, -9, 6), u); tgt = push((0, 10, 3.5), (0, 11, 4.5), u); lens = 18
            else:  # S6: she whispers goodnight, half asleep; he sits on his bed watching her
                lying(SIS, SB, 0.5, -10); SIS.set_expr("sleep"); mouth(SIS, "sis", t)
                sp = NB+Vector((0.75, 0.2, 0.02)); KID.pose(tuple(sp), 90, armL=(-40, 0, -6), armR=(-40, 0, 6), legL=-85, legR=-85, head=(5, 0, 0)); KID.set_expr("tender"); KID.mouth(0)
                fill = 0.8; u = ramp(t, L[6]-0.3, e["sleep"]); hp = SB+Vector((0, 1.05, 0.85))
                loc = push(hp+Vector((0.4, -0.8, 0.85)), hp+Vector((0.32, -0.65, 0.75)), u); tgt = hp; lens = 32; fstop = 2.8
        elif t < e["strike"]:  # ---- D: only one light left — the clock creeps to midnight
            if t < L[8]-0.3:
                u = ramp(t, e["sleep"], L[8]-0.3)
                if u < 0.55: loc = push((5, -6, 3.0), (4, -5.5, 4.0), u/0.55); tgt = Vector((2.0, 10, 6.0)); lens = 22
                else: loc = push(CF+Vector((0.6, -6.5, -0.6)), CF+Vector((0.4, -5.0, -0.4)), (u-0.55)/0.45); tgt = CF; lens = 32
            else:  # S8: "Oh no." — the Noob in bed, wide awake, staring at the ceiling
                lying(SIS, SB, 0.5); SIS.set_expr("sleep"); SIS.mouth(0)
                lying(KID, NB, 0.72); KID.set_expr("scared"); mouth(KID, "kid", t)
                fill = 1.0; u = ramp(t, L[8]-0.3, e["strike"]); hp = NB+Vector((0, 1.0, 0.95))
                loc = push(hp+Vector((0.15, -0.6, 1.5)), hp+Vector((0.1, -0.45, 1.25)), u); tgt = hp; lens = 30; fstop = 2.8
        elif t < e["sky"]:  # ---- E: DONG. he turns to light and vanishes
            lying(SIS, SB, 0.5); SIS.set_expr("sleep"); SIS.mouth(0)
            va = ramp(t, e["strike"]+0.5, e["strike"]+1.8)
            if va < 1:
                lying(KID, NB, 0.72*(1-0.0*va)); KID.set_expr("shock"); KID.mouth(0)
                s = 0.72*(1-ease(va)); KID.root.scale = (s, s, s)
            sparkles(NB+Vector((0, 0.2, 0.6)), e["strike"]+0.4, t, False, 60, 1.6)
            GLOWL.location = NB+Vector((0, 0.3, 1.4)); GLOWL.data.energy = 900*math.sin(math.pi*ramp(t, e["strike"]+0.2, e["strike"]+2.6))
            fill = 0.6; u = ramp(t, e["strike"], e["sky"])
            if t < e["strike"]+0.45: loc = CF+Vector((0.4, -7.5, -0.6)); tgt = CF; lens = 30  # the clock hits 12
            else: loc = push(O+Vector((-2.6, -2.8, 2.6)), O+Vector((-2.4, -2.4, 2.4)), u); tgt = NB+Vector((0, 0.3, 0.9)); lens = 24
        elif t < e["back"]:  # ---- F: the town above the clouds
            world(0.0, 0.0, 1.0, True); MOONL.data.energy = 0; NLL.data.energy = 0; SKYL.data.energy = 900; sun.data.energy = 0.6; sun.data.color = (0.8, 0.75, 1.0)
            for o, ph in LAN: o.location.z += 0.0
            W_.location = S+Vector((-30+2.2*(t-e["sky"]), 46, 13+math.sin(t*0.6))); W_.rotation_euler = (0, 0, R(90))
            kp = S+Vector((0, 4, 0)); gp0 = S+Vector((3.5, 12, 0)); gp1 = kp+Vector((0.9, 1.2, 0))
            arr = ramp(t, e["sky"], e["sky"]+1.6)
            for k, f in enumerate(SKYFOLK):
                fp = S+Vector((-6+k*5.5, 17+k, 0)); f.pose(tuple(fp), yaw_to(fp, kp), armL=(-150+25*math.sin(t*5+k), 0, -12), armR=(-10, 0, 6)); f.set_expr("happy"); f.mouth(0, (t+k) % 4 < 0.1)
            if arr < 1: sparkles(kp, e["sky"], t, True, 60, 1.6)
            s = 0.72*ease(arr); KID.root.scale = (max(s, 0.001),)*3
            walkin = ramp(t, L[9]+D[9]-0.2, L[10]-0.2)
            if t < L[10]-0.3:  # S9: he appears, looks around in awe: "Where... am I?"
                KID.pose(tuple(kp), 40*math.sin(ramp(t, e["sky"]+1.0, L[10])*math.pi*2), armL=(-10, 0, -6), armR=(-10, 0, 6), head=(18, 0, 0)); KID.set_expr("shock"); mouth(KID, "kid", t)
                GPA.pose(tuple(gp0.lerp(gp1, ease(walkin))), yaw_to(gp0, kp), *walk(t*5, 18)[:2], legL=walk(t*5, 18)[2]*(0 < walkin < 1), legR=walk(t*5, 18)[3]*(0 < walkin < 1)); GPA.set_expr("oldsmile")
                u = ramp(t, e["sky"], L[10]-0.3)
                if u < 0.6: loc = push(kp+Vector((2.5, -7.5, 1.2)), kp+Vector((1.6, -5.0, 1.5)), u/0.6); tgt = kp+Vector((0, 4, 1.8)); lens = 16
                else: loc = push(kp+Vector((0.4, -1.9, 1.5)), kp+Vector((0.35, -1.6, 1.45)), (u-0.6)/0.4); tgt = kp+Vector((0, 0, 1.6)); lens = 30; fstop = 2.8
            elif t < e["gift"]:  # S10-12: grandpa — "Took you long enough", "Grandpa?!", "Only the bravest..."
                hug = ease(ramp(t, L[11]+0.3, L[11]+1.0))*(1-ease(ramp(t, L[12]-0.2, L[12]+0.4)))
                KID.pose(tuple(kp), yaw_to(kp, gp1), armL=(lerp(-10, -100, hug), 0, lerp(-6, 30, hug)), armR=(lerp(-10, -100, hug), 0, lerp(6, -30, hug)), head=(-18, 0, 0)); KID.set_expr("cry" if L[11]-0.2 < t < L[12] else "tender"); mouth(KID, "kid", t)
                GPA.pose(tuple(gp1), yaw_to(gp1, kp), armL=(lerp(-10, -70, hug), 0, lerp(-6, 30, hug)), armR=(lerp(-10, -70, hug), 0, lerp(6, -30, hug)), lean=10*hug, head=(15, 0, 0)); GPA.set_expr("oldsmile"); mouth(GPA, "gpa", t)
                if t < L[11]-0.3:  # grandpa's face
                    u = ramp(t, L[10]-0.3, L[11]-0.3); loc = push(gp1+Vector((-1.6, -2.4, 2.4)), gp1+Vector((-1.35, -2.1, 2.35)), u); tgt = gp1+Vector((0, 0, 2.35)); lens = 30; fstop = 2.8
                elif t < L[12]-0.3:  # the Noob, overjoyed — then the hug wide
                    u = ramp(t, L[11]-0.3, L[12]-0.3)
                    d_ = (gp1-kp).normalized(); pp = Vector((d_.y, -d_.x, 0))
                    v_ = (d_*0.6+pp*0.8).normalized()
                    if u < 0.5: loc = push(kp+v_*1.7+Vector((0, 0, 1.5)), kp+v_*1.5+Vector((0, 0, 1.48)), u*2); tgt = kp+Vector((0, 0, 1.55)); lens = 30; fstop = 2.8
                    else: mid = (kp+gp1)/2; loc = push(mid+Vector((2.4, -3.4, 1.6)), mid+Vector((2.1, -3.0, 1.6)), u*2-1); tgt = mid+Vector((0, 0, 1.4)); lens = 24
                else:  # "Only the bravest stay up last... for someone they love."
                    u = ramp(t, L[12]-0.3, e["gift"]); loc = push(gp1+Vector((-1.5, -2.5, 2.3)), gp1+Vector((-1.25, -2.15, 2.3)), u); tgt = gp1+Vector((0, 0, 2.3)); lens = 30; fstop = 2.8
            else:  # S13: he gives him a little star — "Now go home. She needs you." — the Noob fades back to light
                KID.pose(tuple(kp), yaw_to(kp, gp1), armL=(-60, 0, 8), armR=(-60, 0, -8), head=(-12, 0, 0)); KID.set_expr("tender"); mouth(KID, "kid", t)
                GPA.pose(tuple(gp1), yaw_to(gp1, kp), armL=(-55, 0, 10), armR=(-10, 0, 6), head=(15, 0, 0)); GPA.set_expr("oldsmile"); mouth(GPA, "gpa", t)
                bpy.context.view_layer.update(); hp = KID.hand["L"].matrix_world.translation.lerp(KID.hand["R"].matrix_world.translation, 0.5)
                STAR.location = hp+Vector((0, -0.1, 0.12)); estr(STARM, 10.0); STARL.data.energy = 30
                fa = ramp(t, e["back"]-1.8, e["back"]-0.2)
                if fa > 0: s = 0.72*(1-ease(fa)); KID.root.scale = (max(s, 0.001),)*3; sparkles(kp, e["back"]-2.0, t, False, 60, 1.4)
                mid = (kp+gp1)/2; d_ = (gp1-kp).normalized(); pp = Vector((d_.y, -d_.x, 0)); u = ramp(t, e["gift"], e["back"]); loc = push(mid+pp*4.4+Vector((0, 0, 1.8)), mid+pp*3.9+Vector((0, 0, 1.75)), u); tgt = mid+Vector((0, 0, 1.55)); lens = 24
            fill = 0.7
        elif t < e["final"]:  # ---- G: morning. sunlight. she runs to his bed: "You came back!"
            world(0.6, 0.0, 0.0); sun.data.energy = 2.5; sun.data.color = (1.0, 0.9, 0.75); MOONL.data.energy = 0; MORNL.data.energy = 1400; FILL.data.energy = 0; NLL.data.energy = 0; estr(NL.data.materials[0], 0.3)
            BDW.hide_render = True; BDD.hide_render = False
            STAR.location = O+Vector((-0.25, 2.0, 0.82)); STAR.rotation_euler = (0, 0, R(20)); estr(STARM, 4.0); STARL.data.energy = 8
            hug = ease(ramp(t, L[14]-0.4, L[14]+0.3)); up_ = t >= L[14]-1.6
            if up_: KID.pose(tuple(NB+Vector((0, 0.1, 0.02))), lerp(0, 40, ease(ramp(t, L[14]-1.6, L[14]-0.8))), armL=(-20-25*hug, 0, -6), armR=(-20-25*hug, 0, 6), legL=-90, legR=-90, head=(-10, 0, 0)); KID.set_expr("happy"); mouth(KID, "kid", t)
            else: lying(KID, NB, 0.72); KID.set_expr("sleep"); KID.mouth(0)
            run = ramp(t, e["morning"]+0.8, L[14]-0.4); sp0 = SB+Vector((-0.9, -1.6, 0)); sp1 = NB+Vector((1.25, -0.35, 0.0))
            if run < 1: sp = sp0.lerp(sp1, ease(run)); aL, aR, l1, l2 = walk(t*12, 40); SIS.pose(tuple(sp), yaw_to(sp0, sp1), aL, aR, legL=l1, legR=l2); SIS.set_expr("shock")
            else: SIS.pose(tuple(sp1+Vector((0, 0, 0.25*abs(math.sin(t*7))*hug))), -40, armL=(-160, 0, -25), armR=(-160, 0, 25)); SIS.set_expr("happy"); mouth(SIS, "sis", t)
            fill = 0.0; u = ramp(t, e["morning"], e["final"])
            if t < L[14]-0.6: loc = push(O+Vector((2.2, -3.3, 2.0)), O+Vector((1.8, -3.0, 1.9)), u*2); tgt = O+Vector((-1.0, 0.6, 1.0)); lens = 20
            else: mid = NB+Vector((0.8, -0.1, 1.15)); loc = push(mid+Vector((0.5, -3.9, 0.6)), mid+Vector((0.45, -3.6, 0.55)), ramp(t, L[14]-0.6, e["final"])); tgt = mid; lens = 28; fstop = 2.8
        else:  # ---- H: that night again — every window dark but his. slow push to it.
            u = ramp(t, e["final"], END); loc = push((3.5, -8.4, 1.4), (2.4, -4.5, 5.0), u); tgt = push((1.5, 10, 5.0), (2.0, 10, 5.8), u); lens = lerp(18, 26, u)
            for m_ in [m for _, ms in WIN[:-1] for m in ms]+SWIN: estr(m_, 0.0)
            estr(HWIN[0], 0.0); estr(HWIN[1], 3.5)
        loc = Vector(loc)+Vector((0.02*math.sin(t*1.3), 0.02*math.sin(t*1.7), 0.02*math.sin(t*1.1)))
        cam.location = loc; cam.rotation_euler = (Vector(tgt)-loc).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = lens; cam.data.clip_end = 600
        cam.data.dof.use_dof = fstop > 0; cam.data.dof.focus_distance = (Vector(tgt)-loc).length; cam.data.dof.aperture_fstop = fstop or 8
        FILL.location = loc+(Vector(tgt)-loc).normalized()*0.6+Vector((0, 0, 0.5)); FILL.rotation_euler = cam.rotation_euler; FILL.data.energy = 25*fill
    if mode == "stills":
        os.makedirs(os.path.join(HERE, "st"), exist_ok=True)
        for t in [float(x) for x in ARGS[1].split(",")]:
            frame(t); sc.render.filepath = os.path.join(HERE, "st", f"t{t:05.2f}.png"); bpy.ops.render.render(write_still=True)
    else:
        a, b = int(ARGS[1]), int(ARGS[2]); FR = os.environ.get("OUT", os.path.join(HERE, "fr")); os.makedirs(FR, exist_ok=True)
        for fr in range(a, b):
            out_ = os.path.join(FR, f"{fr:04d}.png")
            if os.path.exists(out_) and not os.environ.get("FORCE"): continue
            frame(fr/FPS); sc.render.filepath = out_; bpy.ops.render.render(write_still=True)
main()
