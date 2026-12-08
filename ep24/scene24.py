"""NOOB W 'In this town' Ep8 (kit style) — Seat 13.  python3 scene24.py stills t1,t2 | frames a b | gates"""
import bpy, math, json, os, sys, random
from mathutils import Vector, Euler
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
from rbx import RChar, noob_full, cloth, dress, wood, HR, HH
from world import text3d
from alive import act, blink
import env
AMP = json.load(open(os.path.join(HERE, "amp.json")))
HC = json.load(open(os.path.join(HERE, "hairs", "colors.json")))
FAR = Vector((0, 0, -900))
BI = Vector((600.0, 0.0, 0.0))     # bus interior (front = +y)
END = 55.5
BOXES = []

def box(name, a, b, m, bevel=0.03, parent=None, solid=True):
    a, b = Vector(a), Vector(b)
    if solid and parent is None: BOXES.append((name, Vector((min(a.x, b.x), min(a.y, b.y), min(a.z, b.z))), Vector((max(a.x, b.x), max(a.y, b.y), max(a.z, b.z)))))
    return rbox(name, tuple(b-a), tuple((a+b)/2), m, bevel, parent)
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
def add_hair(ch, key, col=None, z=0.0, s=None):
    for o in [o for o in ch.head.children if any(k in o.name for k in ("hair", "tuft", "fringe"))]: o.hide_render = True
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(HERE, "hairs", key+".glb"))
    h = [o for o in bpy.data.objects if o not in before and o.type == "MESH"][0]
    mw = h.matrix_world.copy(); h.parent = None; h.matrix_world = mw
    bpy.context.view_layer.objects.active = h; h.select_set(True); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); h.select_set(False)
    m = bpy.data.materials.new("hair_"+key+ch.name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*[c**2.2 for c in (col or HC[key])], 1); b.inputs["Roughness"].default_value = 0.32; b.inputs["Coat Weight"].default_value = 0.25; b.inputs["Coat Roughness"].default_value = 0.15
    h.data.materials.clear(); h.data.materials.append(m)
    for p in h.data.polygons: p.use_smooth = True
    h.parent = ch.head; h.location = (0, 0, z)
    if s: h.scale = s
    return h

def main():
    mode = ARGS[0]; sc = setup(50 if mode == "stills" else 100)
    sun = bpy.data.objects["sun"]
    day = sc.world; nt2 = day.node_tree; nt2.nodes.clear(); N2 = nt2.nodes; L2 = nt2.links.new
    o2 = N2.new("ShaderNodeOutputWorld"); tc2 = N2.new("ShaderNodeTexCoord"); sp2 = N2.new("ShaderNodeSeparateXYZ"); L2(tc2.outputs["Generated"], sp2.inputs[0])
    dr2 = N2.new("ShaderNodeValToRGB"); dr2.color_ramp.elements[0].color = (0.85, 0.85, 0.95, 1); dr2.color_ramp.elements[1].color = (0.3, 0.5, 0.95, 1); dr2.color_ramp.elements[0].position = 0.5; dr2.color_ramp.elements[1].position = 0.9; L2(sp2.outputs["Z"], dr2.inputs[0])
    bs2 = N2.new("ShaderNodeBackground"); bs2.inputs["Strength"].default_value = 0.9; L2(dr2.outputs[0], bs2.inputs[0]); L2(bs2.outputs[0], o2.inputs[0])
    sun.data.energy = 3.0; sun.data.color = (1.0, 0.92, 0.8); sun.rotation_euler = (R(55), 0, R(150))
    WHITE = mat("white", (0.93, 0.93, 0.92), 0.5)
    GRASS = env.pbr("grass", "leafy_grass", (0.55, 0.9, 0.45), 0.35, bump=0.8); asph = env.pbr("asphalt", "asphalt_02", (0.75, 0.75, 0.78), 0.3); side = mat("sidewalk", (0.6, 0.6, 0.58), 0.8)
    # ================= SET A: the street (morning) =================
    box("grassfar", (-160, -90, -0.05), (160, 160, 0.0), GRASS, 0.0, solid=False); box("road", (-160, -3.2, 0), (160, 3.2, 0.05), asph, 0.0, solid=False)
    for x in range(-150, 150, 6): box("dash", (x, -0.12, 0.05), (x+3, 0.12, 0.06), WHITE, 0.0, solid=False)
    for sy in (1, -1): box("walk", (-160, 3.2 if sy > 0 else -5.2, 0), (160, 5.2 if sy > 0 else -3.2, 0.18), side, 0.0, solid=False)
    cols = [(0.9, 0.35, 0.3), (0.35, 0.55, 0.95), (0.98, 0.85, 0.45), (0.45, 0.75, 0.45), (0.95, 0.6, 0.4), (0.6, 0.5, 0.9), (0.9, 0.9, 0.85), (0.5, 0.8, 0.85)]
    roof1 = env.pbr("roofA", "clay_roof_tiles_02", (1, 1, 1), 0.6); roof2 = env.pbr("roofB", "grey_roof_tiles", (1, 1, 1), 0.6); DARKWIN = mat("darkwin", (0.03, 0.04, 0.07), 0.1)
    def house(x, wall, roof, door, y0=10.0):
        box("wall", (x-3.2, y0, 0), (x+3.2, y0+6, 7.6), wall, 0.05)
        for s in (-1, 1):
            r = rbox("roof", (7.4, 3.9, 0.35), (x, y0+3+s*1.55, 8.5), roof, 0.05); r.rotation_euler = (math.radians(-s*35), 0, 0)
        box("door", (x-0.6, y0-0.06, 0), (x+0.6, y0+0.02, 2.4), door, 0.03)
        box("step", (x-1.0, y0-0.9, 0), (x+1.0, y0, 0.2), side, 0.02, solid=False)
        for wx in (-2.0, 2.0):
            for wz in (2.1, 5.1): box("win", (wx+x-0.75, y0-0.05, wz), (wx+x+0.75, y0+0.02, wz+1.4), DARKWIN, 0.02, solid=False)
        box("lawn", (x-4, 5.2, 0), (x+4, y0, 0.06), GRASS, 0.02, solid=False)
        for k in range(9): box("fence", (x-4+k, 5.25, 0), (x-3.9+k, 5.35, 0.9), WHITE, 0.01, solid=False)
    for i, x in enumerate((-30, -20, -10, 0, 10, 20, 30)):
        wl = env.pbr(f"wall{i}", "painted_plaster_wall", tuple(0.3+0.6*v for v in cols[i]), 0.5); house(x, wl, roof1 if i % 2 else roof2, mat(f"door{i}", (0.3, 0.4, 0.9) if i % 2 else (0.55, 0.25, 0.15), 0.5))
    for k, x in enumerate((-25, -15, -5.5, 5.5, 15, 25)): env.place("tree_small_02", (x, 7.4, 0.0), yaw=k*1.3, s=0.9+0.15*(k % 3))
    # bus-stop sign
    cyl("stoppole", 0.05, 2.6, (2.6, 4.6, 1.3), mat("stopp", (0.3, 0.3, 0.32), 0.4)); box("stopsign", (2.3, 4.55, 2.2), (2.9, 4.62, 2.7), mat("stops", (0.95, 0.8, 0.1), 0.4), 0.02, solid=False)
    # ---- exterior school bus (drives along x, front = +x) ----
    YEL = mat("busyel", (1.0, 0.72, 0.05), 0.35); BLK = mat("busblk", (0.05, 0.05, 0.05), 0.4); GLS = mat("busglass", (0.08, 0.1, 0.14), 0.05)
    BUS = empty("bus", FAR)
    rbox("bbody", (8.3, 2.6, 2.4), (0.35, 0, 1.9), YEL, 0.15, BUS)
    for s_ in (-1, 1): rbox("bside", (0.75, 0.08, 2.4), (-4.12, s_*1.26, 1.9), YEL, 0.02, BUS)
    rbox("bfloor", (0.75, 2.5, 0.08), (-4.12, 0, 0.74), YEL, 0.02, BUS)
    rbox("bbk1", (0.08, 2.6, 1.25), (-4.47, 0, 1.33), YEL, 0.02, BUS); rbox("bbk2", (0.08, 2.6, 0.35), (-4.47, 0, 2.93), YEL, 0.02, BUS)
    rbox("bbk3", (0.08, 0.25, 0.8), (-4.47, -1.18, 2.35), YEL, 0.02, BUS); rbox("bbk4", (0.08, 1.15, 0.8), (-4.47, 0.72, 2.35), YEL, 0.02, BUS)
    rbox("bdark", (0.05, 2.4, 2.3), (-3.78, 0, 1.9), mat("busin", (0.08, 0.07, 0.07), 0.8), 0.0, BUS); rbox("bhood", (1.6, 2.4, 1.1), (5.2, 0, 1.25), YEL, 0.15, BUS); rbox("broof", (8.9, 2.5, 0.2), (0, 0, 3.15), mat("busroof", (0.95, 0.9, 0.8), 0.4), 0.1, BUS)
    rbox("bstripe", (9.05, 2.65, 0.12), (0, 0, 1.4), BLK, 0.02, BUS); rbox("bbump", (0.2, 2.5, 0.3), (6.0, 0, 0.75), BLK, 0.05, BUS); rbox("bbump2", (0.2, 2.5, 0.3), (-4.55, 0, 0.75), BLK, 0.05, BUS)
    for k in range(7):
        for s_ in (-1, 1): rbox("bwin", (0.9, 0.05, 0.7), (-3.6+k*1.1, s_*1.31, 2.35), GLS, 0.03, BUS)
    rbox("bwind", (0.06, 2.2, 0.9), (4.5, 0, 2.4), GLS, 0.03, BUS); rbox("bbackwin", (0.06, 0.9, 0.7), (-4.52, 0.7, 2.35), GLS, 0.03, BUS)
    for x in (3.6, -2.9):
        for s_ in (-1, 1): cyl("wheel", 0.55, 0.4, (x, s_*1.25, 0.55), BLK, rot=(R(90), 0, 0), v=24, parent=BUS)
    t_ = text3d("SCHOOL BUS", (0.3, -1.33, 2.95), 0.32, BLK, parent=BUS); t_.data.extrude = 0.01
    t2 = text3d("SCHOOL BUS", (0.3, 1.33, 2.95), 0.32, BLK, parent=BUS); t2.data.extrude = 0.01; t2.rotation_euler = (R(90), 0, R(180))
    for s_ in (-1, 1): sph("hl", (6.08, s_*0.9, 1.15), (0.04, 0.18, 0.18), emit_mat("hlm", (1, 0.95, 0.8), 3), BUS, 12)
    # ================= SET B: inside the bus =================
    O = BI; flr = mat("busfloor", (0.25, 0.25, 0.27), 0.8); wallm = mat("buswall", (0.92, 0.9, 0.84), 0.5)
    box("ifl", O+Vector((-1.5, -4.5, -0.1)), O+Vector((1.5, 6.5, 0)), flr, 0.0, solid=False)
    box("iaisle", O+Vector((-0.35, -4.5, 0.0)), O+Vector((0.35, 6.5, 0.01)), mat("aislem", (0.15, 0.15, 0.17), 0.7), 0.0, solid=False)
    for s_ in (-1, 1):
        x0 = 1.5*s_
        box("iwl", O+Vector((x0, -4.5, 0)), O+Vector((x0+0.15*s_, 6.5, 1.25)), wallm, 0.0)
        box("iwu", O+Vector((x0, -4.5, 2.15)), O+Vector((x0+0.15*s_, 6.5, 2.9)), wallm, 0.0)
        for k in range(10): box("ipost", O+Vector((x0, -4.4+k*1.1, 1.25)), O+Vector((x0+0.15*s_, -4.25+k*1.1, 2.15)), wallm, 0.0, solid=False)
    box("iceil", O+Vector((-1.7, -4.5, 2.9)), O+Vector((1.7, 6.5, 3.0)), WHITE, 0.0)
    box("iback", O+Vector((-1.7, -4.7, 0)), O+Vector((1.7, -4.5, 3.0)), wallm, 0.0)
    box("ibackwin", O+Vector((-1.0, -4.52, 1.4)), O+Vector((1.0, -4.49, 2.2)), emit_mat("ibw", (0.85, 0.92, 1.0), 1.5), 0.0, solid=False)
    box("ifront", O+Vector((-1.7, 6.5, 0)), O+Vector((1.7, 6.7, 1.3)), wallm, 0.0)
    box("iwindsh", O+Vector((-1.5, 6.55, 1.3)), O+Vector((1.5, 6.6, 2.6)), emit_mat("iws", (0.85, 0.93, 1.0), 0.6), 0.0, solid=False)
    for k in range(8): cyl("lightc", 0.12, 0.04, O+Vector((0, -3.8+k*1.3, 2.88)), emit_mat("ceilm", (1, 0.97, 0.9), 3.0), v=16)
    # scrolling outside strips (houses + trees), one per side
    from PIL import Image, ImageDraw
    def strip(im, d):
        rr = random.Random(3); d.rectangle((0, 0, 2400, 300), fill=(150, 200, 250)); d.rectangle((0, 210, 2400, 300), fill=(90, 160, 80))
        x = 0
        while x < 2400:
            w = rr.randint(140, 220); h = rr.randint(90, 150); c = tuple(int(255*(0.4+0.5*v)) for v in cols[rr.randint(0, 7)])
            if rr.random() < 0.65: d.rectangle((x, 210-h, x+w, 215), fill=c); d.polygon([(x-10, 210-h), (x+w/2, 210-h-50), (x+w+10, 210-h)], fill=(140, 70, 60)); d.rectangle((x+20, 230-h, x+60, 270-h), fill=(40, 50, 70))
            else: d.ellipse((x+20, 70, x+w-20, 200), fill=(50, 130, 60)); d.rectangle((x+w/2-8, 180, x+w/2+8, 215), fill=(100, 70, 40))
            x += w+rr.randint(20, 60)
    p_ = os.path.join(HERE, "strip.png"); im = Image.new("RGB", (2400, 300)); strip(im, ImageDraw.Draw(im)); im.save(p_)
    SMATS = []; STRIPS = []
    for s_ in (-1, 1):
        bpy.ops.mesh.primitive_plane_add(size=1, location=O+Vector((s_*4.0, 1.0, 1.6)), rotation=(R(90), 0, R(90*s_))); o = bpy.context.object; o.scale = (24, 3.0, 1)
        m = bpy.data.materials.new("stripm"); m.use_nodes = True; nt_ = m.node_tree; b = nt_.nodes["Principled BSDF"]; t = nt_.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(p_); t.extension = "REPEAT"
        mp = nt_.nodes.new("ShaderNodeMapping"); tc = nt_.nodes.new("ShaderNodeTexCoord"); nt_.links.new(tc.outputs["UV"], mp.inputs["Vector"]); nt_.links.new(mp.outputs["Vector"], t.inputs["Vector"])
        nt_.links.new(t.outputs["Color"], b.inputs["Base Color"]); nt_.links.new(t.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1.2
        o.data.materials.append(m); SMATS.append((mp, s_)); STRIPS.append(o)
    # seats: 6 rows x 2 + seat 13 alone at the back right
    seatm = mat("seatg", (0.2, 0.42, 0.3), 0.55); s13m = mat("seat13", (0.45, 0.08, 0.08), 0.6)
    SEATS = {}; n = 1
    for r in range(6):
        y = 4.6-r*1.35
        for s_ in (-1, 1):
            SEATS[n] = O+Vector((0.9*s_, y, 0)); n += 1
    SEATS[13] = O+Vector((0.9, 4.6-6*1.35, 0))
    for k, p in SEATS.items():
        m_ = s13m if k == 13 else seatm
        box("seat", p+Vector((-0.55, -0.35, 0.35)), p+Vector((0.55, 0.3, 0.55)), m_, 0.06, solid=False)
        box("sback", p+Vector((-0.55, -0.5, 0.35)), p+Vector((0.55, -0.35, 1.35)), m_, 0.06, solid=False)
        box("sleg", p+Vector((-0.05*1 + 0.0, -0.1, 0)), p+Vector((0.05, 0.0, 0.35)), mat("legm", (0.3, 0.3, 0.32), 0.4), 0.01, solid=False)
        x_ = 1.48 if p.x > BI.x else -1.48
        pl = text3d(str(k), p+Vector((x_-p.x+BI.x*0 - (0.0), 0.0, 2.35)) if False else Vector((BI.x+x_*0.985, p.y, 2.45)), 0.2, mat(f"num{k}", (0.95, 0.15, 0.1) if k == 13 else (0.1, 0.1, 0.12), 0.4))
        pl.data.extrude = 0.004; pl.rotation_euler = (R(90), 0, R(-90 if x_ > 0 else 90))
        box("plate", Vector((BI.x+x_*0.995, p.y-0.2, 2.33)), Vector((BI.x+x_*1.0, p.y+0.2, 2.6)), WHITE, 0.0, solid=False)
    SEATMAT13 = s13m
    FROST = sph("frost", SEATS[13]+Vector((0.0, -0.05, 0.56)), (0.5, 0.33, 0.02), emit_mat("frostm", (0.75, 0.9, 1.0), 0.0), None, 20); FROST.scale = (0.01, 0.01, 0.01)
    # backpack on seat 13 (Zoe's)
    PACK = empty("pack", SEATS[13]+Vector((-0.15, 0.0, 0.55)))
    rbox("pk", (0.42, 0.25, 0.5), (0, 0, 0.25), mat("packm", (0.95, 0.45, 0.7), 0.5), 0.08, PACK); rbox("pkp", (0.3, 0.08, 0.22), (0, -0.15, 0.17), mat("packm2", (0.85, 0.3, 0.55), 0.5), 0.05, PACK)
    # driver area: steering wheel + the mirror
    DRV = O+Vector((-0.85, 5.6, 0)); box("dseat", DRV+Vector((-0.4, -0.35, 0.35)), DRV+Vector((0.4, 0.3, 0.6)), mat("dseatm", (0.15, 0.15, 0.17), 0.6), 0.05, solid=False)
    box("dback", DRV+Vector((-0.4, -0.5, 0.35)), DRV+Vector((0.4, -0.35, 1.5)), mat("dseatm2", (0.15, 0.15, 0.17), 0.6), 0.05, solid=False)
    whl = bpy.ops.mesh.primitive_torus_add(major_radius=0.28, minor_radius=0.035, location=DRV+Vector((0, 0.65, 1.35)), rotation=(R(60), 0, 0)); bpy.context.object.data.materials.append(mat("wheelm", (0.08, 0.08, 0.08), 0.4))
    box("dash", O+Vector((-1.5, 6.25, 0.8)), O+Vector((1.5, 6.5, 1.3)), mat("dashm", (0.12, 0.12, 0.13), 0.6), 0.03, solid=False)
    MIRP = O+Vector((0.0, 6.35, 2.5)); mirm = mat("mirror", (0.75, 0.75, 0.75), 0.02); mirm.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 1.0
    MIR = empty("mir", MIRP); rbox("mirframe", (1.0, 0.08, 0.32), (0, 0.02, 0), BLK, 0.03, MIR); rbox("mirglass", (0.92, 0.02, 0.26), (0, -0.03, 0), mirm, 0.0, MIR); MIR.rotation_euler = (R(-8), 0, 0)
    INSUN = light("insun", "AREA", (1.0, 0.93, 0.8), 0, O+Vector((2.2, 1.0, 2.0)), 9.0); INSUN.rotation_euler = (0, R(-80), 0)
    INFILL = light("infill", "AREA", (0.95, 0.97, 1.0), 0, O+Vector((0, 1.0, 2.8)), 8.0)
    COLDL = light("coldl", "POINT", (0.5, 0.8, 1.0), 0, SEATS[13]+Vector((0.0, 0.2, 0.9)), 0.1)
    # the cold hand that comes up through seat 13
    GH = mat("ghost", (0.7, 0.9, 1.0), 0.2); gbs = GH.node_tree.nodes["Principled BSDF"]; gbs.inputs["Emission Color"].default_value = (0.5, 0.8, 1.0, 1); gbs.inputs["Emission Strength"].default_value = 1.5; gbs.inputs["Alpha"].default_value = 0.75
    HAND = empty("ghand", FAR); rbox("garm", (0.16, 0.16, 0.7), (0, 0, -0.35), GH, 0.06, HAND); rbox("gpalm", (0.22, 0.12, 0.22), (0, 0, 0.08), GH, 0.04, HAND)
    for k in range(4): rbox("gfing", (0.04, 0.04, 0.2), (-0.08+k*0.055, 0, 0.28), GH, 0.015, HAND)
    rbox("gthumb", (0.04, 0.04, 0.14), (0.13, 0, 0.12), GH, 0.015, HAND).rotation_euler = (0, R(-35), 0)
    # ================= CAST =================
    KID = noob_full("kid"); KID.root.scale = (0.72,)*3
    MOM = RChar("mom", (0.86, 0.64, 0.47), (0.55, 0.75, 0.95), (0.85, 0.85, 0.9), "npc"); dress(MOM, cloth("momr", (0.55, 0.75, 0.95), "knit", 0.8), cloth("momp", (0.85, 0.85, 0.9), "knit", 0.8)); add_hair(MOM, "long"); MOM.root.scale = (0.85,)*3
    DRIVER = RChar("driver", (0.75, 0.55, 0.42), (0.35, 0.35, 0.4), (0.25, 0.25, 0.3), "npc"); dress(DRIVER, cloth("drs", (0.35, 0.35, 0.4), "knit", 0.8), cloth("drp", (0.25, 0.25, 0.3), "denim")); add_hair(DRIVER, "gpa", z=0.1, s=(0.9, 0.9, 0.62)); DRIVER.root.scale = (0.85,)*3
    cap = cyl("dcap", HR+0.03, 0.14, (0, 0.0, HH/2+0.02), mat("capm", (0.15, 0.2, 0.45), 0.5), parent=DRIVER.head); rbox("dbill", (0.4, 0.25, 0.04), (0, -HR-0.08, HH/2-0.03), mat("capm2", (0.12, 0.16, 0.4), 0.5), 0.02, DRIVER.head)
    MAX = RChar("max", (0.8, 0.82, 0.85), (0.6, 0.65, 0.7), (0.45, 0.48, 0.52), "npc"); add_hair(MAX, "spiky", col=(0.6, 0.62, 0.66)); MAX.root.scale = (0.72,)*3   # pale, grey, faded
    hairs = ["messy", "slick", "afro", "long", "pony", "pig", "bob", "blue", "messy", "spiky", "afro"]
    shirts = [(0.95, 0.5, 0.2), (0.3, 0.7, 0.4), (0.6, 0.4, 0.85), (0.95, 0.85, 0.3), (0.9, 0.3, 0.35), (0.35, 0.6, 0.95), (0.95, 0.55, 0.75), (0.5, 0.85, 0.85), (0.85, 0.85, 0.85), (0.4, 0.75, 0.5), (0.98, 0.65, 0.35)]
    skins = [(0.92, 0.72, 0.56), (0.62, 0.42, 0.3), (0.86, 0.64, 0.47), (0.95, 0.8, 0.68), (0.75, 0.55, 0.42)]
    KIDS = []
    for i in range(11):
        c = RChar(f"k{i}", skins[i % 5], shirts[i], (0.3, 0.3, 0.45), "npc"); dress(c, cloth(f"k{i}s", shirts[i], "knit", 0.8), cloth(f"k{i}p", (0.3, 0.3, 0.45), "denim")); add_hair(c, hairs[i]); c.root.scale = (0.72,)*3; KIDS.append(c)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24
    CAST = (KID, MOM, DRIVER, MAX, *KIDS)
    FILL = light("fill", "AREA", (0.9, 0.92, 1.0), 0, (0, 0, 0), 1.2)

    def amp(t): f = min(int(t*FPS), len(AMP)-1); return AMP[f] if f >= 0 else 0.0
    def push(a, b, u): return Vector(a).lerp(Vector(b), ease(u))
    def yaw_to(a, b): v = Vector(tuple(b)[:2])-Vector(tuple(a)[:2]); return math.degrees(math.atan2(v.x, -v.y))
    def orbit(c, r, a0, a1, u, z, tz=None):
        a = R(lerp(a0, a1, ease(u))); c = Vector(c); return c+Vector((r*math.sin(a), -r*math.cos(a), z)), c+Vector((0, 0, tz if tz is not None else z))
    def face(ch, expr, t, seed, talk=0.0):
        ch.set_expr(expr); ch.mouth(talk if talk > 0.12 else 0.0, blink(t, seed) and expr not in ("sleep", "creepy"))
    def seated(ch, k, t, seed, look=None, expr="neutral", react=None, react_t0=0.0, head=None):
        p = SEATS[k]+Vector((0, 0.05, 0.02)); hd = head
        if look is not None: hd = (0, 0, look)
        act(ch, t, tuple(p), 180, legs=(-90, -90), base={"armL": (-30, 0, -6), "armR": (-30, 0, 6)}, head=hd, seed=seed, energy=0.4, react=react, react_t0=react_t0); face(ch, expr, t, seed)
    FULL = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11]   # the others; seat 12 is where... (he never reaches it)
    def bus_inside(t, n_kids=11, expr="neutral", look=None, turn_to_13=0.0):
        INSUN.data.energy = 900; INFILL.data.energy = 250
        for mp, s_ in SMATS: mp.inputs["Location"].default_value[0] = (t*0.18*s_) % 1.0
        for i, c in enumerate(KIDS[:n_kids]):
            seat = FULL[i] if i < len(FULL) else 12
            lk = look
            if turn_to_13 > 0: lk = -100*turn_to_13 if SEATS[seat].x < BI.x else 140*turn_to_13
            seated(c, seat, t, 30+i, look=lk, expr=expr)
        act(DRIVER, t, tuple(DRV+Vector((0, 0.05, -0.03))), 180, legs=(-90, -90), base={"armL": (-75, 0, -10), "armR": (-75, 0, 10)}, seed=7, energy=0.2); face(DRIVER, "neutral", t, 7)
        BUS.location = FAR

    def frame(t):
        for ch in CAST: ch.root.location = FAR
        BUS.location = FAR; HAND.location = FAR; PACK.location = FAR; FROST.scale = (0.01, 0.01, 0.01); estr(bpy.data.materials["frostm"], 0)
        for o in (INSUN, INFILL, COLDL): o.data.energy = 0
        sun.data.energy = 3.0
        fstop = 0; fill = 0.0; shake = 0.012; lens = 30; tk = amp(t)
        # ======== HOOK: the bus ========
        if t < 2.7:     # "In this town, the school bus has thirteen seats..." — low on the road, the bus rolls in
            bx = lerp(-22, -6, ease(ramp(t, 0, 2.7))); BUS.location = (bx, 1.4, 0.05)
            u = ramp(t, 0, 2.7); loc = push((2.0, -2.6, 0.6), (1.2, -2.2, 0.9), u); tgt = Vector((bx+2, 1.4, 1.6)); lens = 22
        elif t < 4.19:  # "...but only twelve kids." — inside, wide down the aisle: 12 kids, seat 13 empty at the back, red
            bus_inside(t)
            seated(KID, 12, t, 1, expr="happy")
            u = ramp(t, 2.7, 4.19); loc = push(BI+Vector((0.0, 5.9, 1.9)), BI+Vector((0.0, 5.2, 1.8)), u); tgt = BI+Vector((0.2, -3.0, 1.0)); lens = 20
        elif t < 7.3:   # "Kids who sit in seat thirteen... never get off the bus." — push on seat 13, the red seat, the 13 plate
            bus_inside(t, expr="neutral")
            u = ramp(t, 4.19, 7.3); loc = push(SEATS[13]+Vector((-0.9, 2.4, 2.2)), SEATS[13]+Vector((-0.6, 1.5, 2.0)), u); tgt = SEATS[13]+Vector((0.2, -0.2, 1.0)); lens = 24; fstop = 2.8
        # ======== WORLD EXAMPLES ========
        elif t < 12.1:  # "Max sat in it for a joke..." — the bus crawls past his house; in the back window: Max, grey, pressed to the glass
            bx = lerp(-14, -7, ease(ramp(t, 7.3, 12.1))); BUS.location = (bx, 1.4, 0.05)
            act(MAX, t, (bx-4.15, 1.4-0.6, 0.78), -90, base={"armL": (-125, 0, 0), "armR": (-10, 0, 0)}, seed=8, energy=0.1, still=True); face(MAX, "neutral", t, 8)
            act(MOM, t, (-10.0, 9.2, 0.2), 0, base={"armR": (-120, 0, 20)}, seed=3); face(MOM, "sad", t, 3)
            if t < 9.0: u = ramp(t, 7.3, 9.0); loc = push((bx-9.0, 0.2, 2.2), (bx-8.0, 0.4, 2.25), u); tgt = Vector((bx-4.5, 0.8, 2.25)); lens = 30
            else: u = ramp(t, 9.0, 12.1); loc = push((-15.0, -6.8, 2.3), (-13.8, -6.2, 2.4), u); tgt = Vector((-10.5, 5.5, 2.0)); lens = 20
        elif t < 15.38: # "Zoe's backpack is still on seat thirteen. Nobody touches it." — kids lean away from it
            bus_inside(t, n_kids=11, expr="scared"); PACK.location = SEATS[13]+Vector((-0.15, 0.0, 0.55))
            u = ramp(t, 12.1, 15.38); loc = push(SEATS[13]+Vector((-0.9, 1.1, 1.0)), SEATS[13]+Vector((-0.55, 0.8, 0.95)), u); tgt = SEATS[13]+Vector((-0.15, 0, 0.8)); lens = 26; fstop = 2.4
        elif t < 17.97: # "And the driver never looks in the mirror. Ever." — his eyes, locked forward; the mirror above shows the empty red seat
            bus_inside(t)
            if t < 16.7: u = ramp(t, 15.38, 16.7); loc = push(DRV+Vector((1.1, 0.9, 1.75)), DRV+Vector((0.9, 0.75, 1.75)), u); tgt = DRV+Vector((0, 0, 1.75)); lens = 30; fstop = 2.4
            else: u = ramp(t, 16.7, 17.97); loc = push(MIRP+Vector((-0.6, -1.6, -0.4)), MIRP+Vector((-0.3, -1.0, -0.25)), u); tgt = MIRP; lens = 34
        # ======== THE RULE ========
        elif t < 19.42: # "There's only one rule."
            bus_inside(t)
            u = ramp(t, 17.97, 19.42); loc = push(BI+Vector((0.0, 2.5, 1.7)), BI+Vector((0.1, 0.5, 1.6)), u); tgt = SEATS[13]+Vector((0, 0, 0.9)); lens = 24
        elif t < 20.2:  # "Never. Sit."
            bus_inside(t)
            loc = push(SEATS[13]+Vector((-0.7, 0.9, 1.9)), SEATS[13]+Vector((-0.55, 0.7, 1.75)), ramp(t, 19.42, 20.2)); tgt = SEATS[13]+Vector((0, -0.05, 0.6)); lens = 28
        elif t < 21.68: # "In seat thirteen." — the number plate, snap
            bus_inside(t); pz = SEATS[13]+Vector((0.585, 0, 2.47))
            z = eout(ramp(t, 20.55, 20.75)); loc = pz+Vector((-1.1, 0.1, -0.05)); tgt = pz; lens = lerp(30, 55, z); shake = 0.01+0.03*z
        # ======== THE WEAK HERO ========
        elif t < 23.09: # "Me? I'm the worst at numbers." — at the bus stop, hands up, counting
            sp = Vector((2.0, 4.2, 0.18)); act(KID, t, tuple(sp), 0, base={"armL": (-110, 0, -25), "armR": (-110, 0, 25)}, seed=1); face(KID, "happy", t, 1)
            u = eout(ramp(t, 21.68, 22.0)); loc = push(sp+Vector((1.2, -4.0, 1.5)), sp+Vector((0.3, -2.2, 1.4)), u); tgt = sp+Vector((0, 0, 1.3)); lens = 26
        elif t < 25.92: # "This morning I counted my fingers... I got eleven." — close on his hands, then his proud face
            sp = Vector((2.0, 4.2, 0.18)); act(KID, t, tuple(sp), 0, base={"armL": (-110, 0, -25), "armR": (-110, 0, 25)}, seed=1); face(KID, "happy" if t < 25.0 else "smug", t, 1)
            if t < 25.0: u = ramp(t, 23.09, 25.0); loc = push(sp+Vector((0.1, -1.9, 1.6)), sp+Vector((0.05, -1.5, 1.55)), u); tgt = sp+Vector((0, -0.3, 1.5)); lens = 24; fstop = 2.8
            else: loc = sp+Vector((0.3, -1.4, 1.6)); tgt = sp+Vector((0, 0, 1.6)); lens = 30
        # ======== MOM'S LINE ========
        elif t < 30.37: # "Mom always says: seat thirteen can only take you... if you KNOW it's seat thirteen."
            hp = Vector((0.0, 9.2, 0.2)); act(MOM, t, tuple(hp), 0, base={"armR": (-100, 0, 10)} if t > 27.0 else None, talk=tk, seed=3); face(MOM, "happy", t, 3, talk=tk)
            act(KID, t, (0.3, 8.0, 0.06), 180, seed=1, energy=0.5); face(KID, "happy", t, 1)
            if t < 28.4: u = ramp(t, 25.92, 28.4); loc = push((2.2, 5.6, 1.6), (1.6, 6.3, 1.6), u); tgt = Vector((0.0, 8.8, 1.5)); lens = 24
            else: u = ramp(t, 28.4, 30.37); loc = push(hp+Vector((0.6, -1.9, 1.85)), hp+Vector((0.35, -1.3, 1.85)), u); tgt = hp+Vector((0, 0, 1.85)); lens = 30; fstop = 2.6
        # ======== THEN ONE DAY ========
        elif t < 33.54: # "Then one day, the bus was full. Except one seat." — he steps on; every seat full; one red seat at the back
            bus_inside(t)
            seated(KIDS[0], 12, t, 50, expr="neutral")  # someone is in 12 today
            kp = BI+Vector((0.0, 5.6, 0.0)); act(KID, t, tuple(kp), 180, seed=1, energy=0.5); face(KID, "neutral", t, 1)
            seated(KIDS[1], 1, t, 51); seated(KIDS[2], 2, t, 52)
            u = ramp(t, 30.37, 33.54); loc = push(kp+Vector((0.5, 0.5, 1.75)), kp+Vector((0.4, 0.3, 1.75)), u); tgt = SEATS[13]+Vector((0, 0, 0.9)); lens = lerp(22, 30, ease(ramp(t, 32.3, 33.5)))
        elif t < 38.96: # "I counted. One, two, three... nine, eleven, twelve! Phew. Seat twelve." — he walks the aisle pointing
            bus_inside(t); seated(KIDS[0], 12, t, 50)
            stops = [(34.32, 1), (34.70, 2), (35.55, 3), (36.00, 9), (36.42, 11), (36.93, 13)]
            pos = 0.0
            for i, (ts, k) in enumerate(stops):
                if t >= ts: pos = i
            yy = SEATS[1].y - (SEATS[13].y-SEATS[1].y)*0  # path along the aisle
            seg = [BI+Vector((0, 5.4, 0))]+[Vector((BI.x, SEATS[k].y+0.2, 0)) for ts, k in stops]
            tt_ = [33.54]+[ts for ts, k in stops]
            i_ = 0
            for i in range(len(tt_)-1):
                if t >= tt_[i]: i_ = i
            f_ = ramp(t, tt_[i_], tt_[i_+1]) if i_+1 < len(tt_) else 1.0
            kp = seg[i_].lerp(seg[min(i_+1, len(seg)-1)], ease(f_)) if t < 36.93 else seg[-1]
            point = stops[min(i_, len(stops)-1)][1]; ps = SEATS[point]
            side = 1 if ps.x > BI.x else -1
            act(KID, t, tuple(kp), 0 if t < 36.93 else yaw_to(kp, BI+Vector((-0.2, -1.2, 0))), walk=3.0 if (f_ < 0.9 and t < 36.93) else 0, base={"armR" if side < 0 else "armL": (-80, 0, 30*side)} if t < 36.93 else {"armL": (-60, 0, -40)}, seed=1, energy=0.4); face(KID, "happy" if t < 37.6 else "smug", t, 1)
            if t < 36.93: loc = kp+Vector((0.0, -1.7, 2.45)); loc.y = max(loc.y, BI.y-4.2); tgt = kp+Vector((0, 0, 1.35)); lens = 22
            else: u = ramp(t, 36.93, 38.96); loc = push(BI+Vector((-0.25, -0.9, 2.45)), BI+Vector((-0.2, -1.4, 2.4)), u); tgt = BI+Vector((0.55, -3.45, lerp(1.5, 1.95, ease(ramp(u, 0.3, 0.9))))); lens = 24
        elif t < 41.34: # "I sat down. The whole bus went silent." — he sits in the red seat; every head turns, slowly
            bus_inside(t, turn_to_13=ease(ramp(t, 39.4, 40.6)), expr="shock"); seated(KIDS[0], 12, t, 50, look=-100*ease(ramp(t, 39.4, 40.6)), expr="shock")
            seated(KID, 13, t, 1, expr="happy")
            u = ramp(t, 38.96, 41.34); loc = push(BI+Vector((0.0, 0.6, 2.6)), BI+Vector((0.0, -0.6, 2.55)), u); tgt = SEATS[13]+Vector((0, 0, 1.2)); lens = 22
        elif t < 43.38: # "And the driver... looked in the mirror." — his eyes slide up; the mirror: the boy in the red seat
            bus_inside(t, turn_to_13=1.0, expr="shock"); seated(KIDS[0], 12, t, 50, look=-100, expr="shock"); seated(KID, 13, t, 1, expr="happy")
            DRIVER.neck.rotation_euler = (R(-25*ease(ramp(t, 41.8, 42.4))), 0, 0)
            if t < 42.5: u = ramp(t, 41.34, 42.5); loc = push(DRV+Vector((1.0, 0.85, 1.8)), DRV+Vector((0.85, 0.75, 1.8)), u); tgt = DRV+Vector((0, 0, 1.85)); lens = 30; fstop = 2.4
            else: u = ramp(t, 42.5, 43.38); loc = push(MIRP+Vector((-0.5, -1.2, -0.35)), MIRP+Vector((-0.35, -0.85, -0.25)), u); tgt = MIRP; lens = 36; fstop = 2.0
        elif t < 45.6:  # "Something cold came up through the seat... and stopped." — a pale hand rises out of the red seat beside him; frost; it STOPS
            bus_inside(t, turn_to_13=1.0, expr="scared"); seated(KID, 13, t, 1, expr="happy")
            COLDL.data.energy = 60*ease(ramp(t, 43.4, 44.2)); fr = ease(ramp(t, 43.4, 44.6)); FROST.scale = (max(0.01, 0.5*fr), max(0.01, 0.33*fr), 0.02); estr(bpy.data.materials["frostm"], 1.2*fr)
            rise = ease(ramp(t, 43.6, 45.1)); HAND.location = SEATS[13]+Vector((-0.58, -0.1, 0.5+0.9*rise)); HAND.rotation_euler = (R(-20*rise), R(-30*rise), 0)
            if t > 45.28: HAND.location = SEATS[13]+Vector((-0.58, -0.1, 1.4)); HAND.rotation_euler = (R(-20), R(-30), R(3*math.sin(t*40)))
            u = ramp(t, 43.38, 45.6); loc = push(BI+Vector((-0.35, -1.7, 2.5)), BI+Vector((-0.3, -2.1, 2.4)), u); tgt = SEATS[13]+Vector((-0.35, 0, 1.0)); lens = 24; fstop = 2.6; fill = 0.3
        elif t < 48.72: # "It couldn't take me. Because I really thought it was seat twelve." — the hand sinks back. he smiles. the 13 plate right above his head.
            bus_inside(t, turn_to_13=1.0, expr="shock"); seated(KID, 13, t, 1, expr="smug")
            sink = ease(ramp(t, 45.6, 46.8)); HAND.location = SEATS[13]+Vector((-0.58, -0.1, 1.4-1.0*sink)); COLDL.data.energy = 60*(1-sink); fr = 1-ease(ramp(t, 46.0, 47.2)); FROST.scale = (max(0.01, 0.5*fr), max(0.01, 0.33*fr), 0.02); estr(bpy.data.materials["frostm"], 1.2*fr)
            u = ramp(t, 45.6, 48.72); loc = push(SEATS[13]+Vector((-0.9, 2.0, 2.3)), SEATS[13]+Vector((-0.75, 1.6, 2.2)), u); tgt = SEATS[13]+Vector((0.15, 0, lerp(1.0, 1.55, ease(ramp(u, 0.5, 1))))); lens = 24
        elif t < 51.1:  # "In this town, never sit in seat thirteen." — outside: the bus drives off; in the back window, he waves
            bx = lerp(-4, 8, ease(ramp(t, 48.72, 51.1))); BUS.location = (bx, 1.4, 0.05)
            act(KID, t, (bx-4.15, 1.4-0.6, 0.78), -90, base={"armR": (-150, 0, 20+20*math.sin(t*9))}, seed=1, energy=0.3); face(KID, "happy", t, 1)
            u = ramp(t, 48.72, 51.1); loc = push((-11.0, 0.9, 2.1), (-11.5, 0.9, 2.2), u); tgt = Vector((bx-4.5, 0.8, 2.3)); lens = lerp(26, 40, u)
        else:           # "Good thing I can't count." — him in the red seat, fingers up, wink. (end card over this)
            bus_inside(t, turn_to_13=1.0, expr="shock"); KP = SEATS[13]+Vector((0, 0.05, 0.02))
            act(KID, t, tuple(KP), 180, legs=(-90, -90), base={"armL": (-80, 0, -20), "armR": (-80, 0, 20)}, seed=1); face(KID, "smug", t, 1)
            u = ramp(t, 51.1, END); loc = push(KP+Vector((-0.2, 1.7, 1.55)), KP+Vector((-0.1, 1.3, 1.55)), u); tgt = KP+Vector((0, 0, 1.45)); lens = 26
        loc = Vector(loc)+Vector((shake*math.sin(t*1.9)+0.5*shake*math.sin(t*5.3), shake*math.sin(t*1.7), shake*math.sin(t*2.3)+0.4*shake*math.sin(t*6.1)))
        cam.location = loc; cam.rotation_euler = (Vector(tgt)-loc).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = lens; cam.data.clip_start = 0.03; cam.data.clip_end = 600
        cam.data.dof.use_dof = fstop > 0; cam.data.dof.focus_distance = (Vector(tgt)-loc).length; cam.data.dof.aperture_fstop = fstop or 8
        FILL.location = loc+(Vector(tgt)-loc).normalized()*0.6+Vector((0, 0, 0.4)); FILL.rotation_euler = cam.rotation_euler; FILL.data.energy = 18*fill
        return loc, Vector(tgt)
    if mode == "stills":
        os.makedirs(os.path.join(HERE, "st"), exist_ok=True)
        for t in [float(x) for x in ARGS[1].split(",")]:
            frame(t); sc.render.filepath = os.path.join(HERE, "st", f"t{t:05.2f}.png"); bpy.ops.render.render(write_still=True)
    elif mode == "gates":
        bad = 0
        for i in range(int(END*4)):
            t = i/4; loc, tgt = frame(t); bpy.context.view_layer.update()
            for n_, a, b in BOXES:
                if a.x-0.05 < loc.x < b.x+0.05 and a.y-0.05 < loc.y < b.y+0.05 and a.z-0.05 < loc.z < b.z+0.05: print(f"GATE CAMIN t={t:.2f} {n_}"); bad += 1
            d = tgt-loc; hit, p, nrm, idx, ob, mw = sc.ray_cast(bpy.context.evaluated_depsgraph_get(), loc, d.normalized(), distance=max(0.0, d.length-0.6))
            if hit and not any(ob.name.startswith(c.name) for c in CAST): print(f"GATE OCCL t={t:.2f} {ob.name} at {(p-loc).length:.2f}m"); bad += 1
        print("GATES", "PASS" if bad == 0 else f"FAIL {bad}")
    else:
        a, b = int(ARGS[1]), int(ARGS[2]); FR = os.environ.get("OUT", os.path.join(HERE, "fr")); os.makedirs(FR, exist_ok=True)
        for fr in range(a, b):
            out_ = os.path.join(FR, f"{fr:04d}.png")
            if os.path.exists(out_) and not os.environ.get("FORCE"): continue
            frame(fr/FPS); sc.render.filepath = out_; bpy.ops.render.render(write_still=True)
main()
