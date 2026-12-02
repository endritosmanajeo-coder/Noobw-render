"""NOOB W Ep12 — GTA 6 part 2: the pro goes legit (pizza delivery). python3 scene12.py stills t1,t2 | frames a b"""
import bpy, math, sys, os, json, random
from mathutils import Vector, Euler
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from base import *
from world import text3d
from blocky import mat, rbox
TL = json.load(open(os.path.join(HERE, "timeline.json"))); L = {int(k): v for k, v in TL["lines"].items()}; D = {int(k): v for k, v in TL["dur"].items()}; EV = TL["ev"]; END = TL["end"]
AMP = json.load(open(os.path.join(HERE, "amp.json")))
COLD, STARS, GO, JUMP, LAND, CHOMP, SHOP = (EV[k] for k in ("cold_end", "stars", "go", "jump", "land", "chomp", "shop"))
T = [L[i] for i in range(6)]
R = math.radians
CAR0 = Vector((0, -2.0, 0)); PALM1 = Vector((11.5, -5.9, 0)); PROSTAND = Vector((-1.6, -4.6, 0)); NOOBBIKE = Vector((40.0, -4.4, 0)); LANE = -1.6
RAMPX = 92.0; POOL = Vector((114.0, -11.0, 0)); DECK_Z = 1.2; WATER_Z = 0.95
ST = Vector((300.0, 0, 0))  # store interior set (far away)
def wob(t, f, a, ph=0): return a*math.sin(t*f+ph)
def yaw_to(a, b): v = b-a; return math.degrees(math.atan2(v.x, -v.y))
def cube(name, size, loc, m, parent=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.name = name; o.scale = size; o.data.materials.append(m)
    if parent: o.parent = parent
    return o
def box(name, a, b, m): a, b = Vector(a), Vector(b); return cube(name, tuple(b-a), tuple((a+b)/2), m)
def cyl(name, r, depth, loc, m, parent=None, rot=(0, 0, 0), v=16):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, vertices=v, location=(0, 0, 0)); o = bpy.context.object; o.name = name; o.data.materials.append(m)
    if parent: o.parent = parent
    o.location = loc; o.rotation_euler = rot; return o
def cone(name, r, depth, loc, m, parent=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cone_add(radius1=r, depth=depth, vertices=16, location=(0, 0, 0)); o = bpy.context.object; o.name = name; o.data.materials.append(m)
    if parent: o.parent = parent
    o.location = loc; o.rotation_euler = rot; return o
def every(o): return [o]+list(o.children_recursive)
def set_vis(objs, on):
    for o in objs: o.hide_render = not on
def emis(name, col, s): m = mat(name, col, 0.3, s); m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (*col, 1); return m

def palm(x, y, h=7.0, lean=0.0, seed=0):
    rnd = random.Random(seed); trunk = mat("palmtr", (0.55, 0.4, 0.25), 0.8); fr = mat("palmfr", (0.2, 0.62, 0.25), 0.7); co = mat("coco", (0.35, 0.22, 0.1), 0.7)
    root = empty("palm", (x, y, 0)); top = Vector((0, 0, 0))
    for i in range(8):
        z = i*h/8; off = Vector((lean*(z/h)**2, 0, z)); cube("ptr", (0.55-0.02*i, 0.55-0.02*i, h/8+0.05), tuple(off+Vector((0, 0, h/16))), trunk, root, (0, R(lean*6*(i/8)), R(i*9)))
        top = off+Vector((0, 0, h/8))
    for k in range(8):
        a = k/8*6.283+rnd.uniform(-0.2, 0.2); f = empty("frond", tuple(top), root); f.rotation_euler = (0, 0, a)
        cube("fr", (2.8, 0.55, 0.08), (1.4, 0, -0.35), fr, f, (0, R(22), 0)); cube("fr2", (1.4, 0.4, 0.06), (2.9, 0, -1.1), fr, f, (0, R(45), 0))
    coc = [sph("coco", tuple(top+Vector((0.3*math.cos(k*2.1), 0.3*math.sin(k*2.1), -0.35))), (0.2, 0.2, 0.22), co, root, 10) for k in range(3)]
    return root, top, coc

def car(name, body_col, police=False):
    root = empty(name); bm = mat(name+"b", body_col, 0.25); bm.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.4
    glass = mat("glass", (0.05, 0.08, 0.12), 0.05); tire = mat("tire", (0.03, 0.03, 0.03), 0.8); rim = mat("rim", (0.75, 0.75, 0.8), 0.25)
    rbox(name+"bd", (4.4, 2.0, 0.62), (0, 0, 0.62), bm, 0.18, root); rbox(name+"nose", (1.4, 1.9, 0.4), (1.7, 0, 0.5), bm, 0.15, root)
    cab = rbox(name+"cab", (2.0, 1.7, 0.6), (-0.3, 0, 1.15), glass if not police else bm, 0.25, root)
    if police:
        for s in (-1, 1): cube(name+"door", (1.6, 0.04, 0.5), (-0.1, s*1.01, 0.62), mat("pw", (0.95, 0.95, 0.95), 0.4), root)
        for s in (-1, 1): cube(name+"win", (1.6, 0.04, 0.4), (-0.3, s*0.86, 1.18), glass, root)
        lb = [cube(name+"lbr", (0.35, 0.6, 0.16), (-0.3, -0.35, 1.52), emis(name+"red", (1, 0.05, 0.05), 0.0), root), cube(name+"lbb", (0.35, 0.6, 0.16), (-0.3, 0.35, 1.52), emis(name+"blue", (0.1, 0.2, 1), 0.0), root)]
    else: lb = []
    for sx in (-1.4, 1.45):
        for sy in (-1, 1): cyl(name+"tire", 0.42, 0.34, (sx, sy*0.98, 0.42), tire, root, (R(90), 0, 0), 20); cyl(name+"rim", 0.25, 0.36, (sx, sy*0.98, 0.42), rim, root, (R(90), 0, 0), 12)
    for sy in (-0.65, 0.65): cube(name+"hl", (0.05, 0.4, 0.14), (2.42, sy, 0.68), emis("headl", (1, 0.95, 0.8), 3.0), root); cube(name+"tl", (0.05, 0.4, 0.12), (-2.22, sy, 0.72), emis("taill", (1, 0.05, 0.05), 2.0), root)
    return root, lb

def bike():
    root = empty("bike"); fr = mat("bikef", (0.95, 0.25, 0.55), 0.3); tire = mat("tire", (0.03, 0.03, 0.03), 0.8)
    for x in (-0.65, 0.65): bpy.ops.mesh.primitive_torus_add(major_radius=0.36, minor_radius=0.06, location=(0, 0, 0)); w = bpy.context.object; w.data.materials.append(tire); w.parent = root; w.location = (x, 0, 0.42); w.rotation_euler = (R(90), 0, 0)
    cube("bf1", (1.3, 0.08, 0.08), (0, 0, 0.75), fr, root, (0, R(-8), 0)); cube("bf2", (0.08, 0.08, 0.6), (-0.3, 0, 0.75), fr, root); cube("bf3", (0.08, 0.08, 0.7), (0.55, 0, 0.75), fr, root, (0, R(15), 0))
    cube("seat", (0.4, 0.25, 0.08), (-0.32, 0, 1.08), mat("seatm", (0.1, 0.1, 0.1), 0.5), root); cube("bar", (0.08, 0.8, 0.06), (0.62, 0, 1.12), mat("barm", (0.7, 0.7, 0.75), 0.3), root)
    return root

def heli():
    root = empty("heli"); b = mat("helib", (0.1, 0.12, 0.2), 0.4); w = mat("heliw", (0.9, 0.9, 0.92), 0.4)
    sph("hb", (0, 0, 0), (2.0, 1.1, 1.1), b, root); cyl("htail", 0.25, 4.5, (-3.3, 0, 0.3), b, root, (0, R(90), 0)); cube("hstripe", (2.2, 1.12, 0.25), (0, 0, -0.1), w, root)
    for s in (-1, 1): cube("hskid", (2.6, 0.12, 0.12), (0, s*0.8, -1.3), b, root)
    rot = empty("rotor", (0, 0, 1.3), root); cube("blade", (8.0, 0.35, 0.05), (0, 0, 0), b, rot); cube("blade2", (0.35, 8.0, 0.05), (0, 0, 0), b, rot)
    sl = bpy.data.lights.new("hspot", "SPOT"); sl.spot_size = R(30); sl.energy = 0; so = bpy.data.objects.new("hspot", sl); bpy.context.scene.collection.objects.link(so); so.parent = root; so.location = (0.5, 0, -1.0)
    return root, rot, so, sl

def npc_cashier():
    root = empty("cashier"); skin = mat("csk", (0.85, 0.62, 0.45), 0.6); uni = mat("cuni", (0.15, 0.55, 0.35), 0.6); hair = mat("chair", (0.75, 0.35, 0.2), 0.8)
    rbox("ct", (1.0, 0.52, 1.0), (0, 0, 1.5), uni, 0.06, root); rbox("ctag", (0.2, 0.02, 0.12), (0.25, -0.27, 1.75), mat("tagm", (1, 1, 1), 0.4), 0.01, root)
    for s in (-1, 1): rbox("cl", (0.48, 0.5, 1.0), (s*0.26, 0, 0.5), mat("cpants", (0.15, 0.15, 0.2), 0.6), 0.05, root)
    arms = {}
    for s in (-1, 1): a = empty("carm", (s*0.74, 0, 1.95), root); rbox("ca", (0.44, 0.44, 0.95), (0, 0, -0.45), skin, 0.06, a); arms[s] = a
    h = rbox("ch", (0.78, 0.7, 0.68), (0, 0, 2.38), skin, 0.2, root); h.modifiers["bv"].segments = 6
    for k in range(14): a_ = k/14*6.283; sph("curl", (0.36*math.cos(a_), 0.33*math.sin(a_)+0.06, 2.62+0.12*math.sin(k*1.7)), (0.16, 0.16, 0.16), hair, root, 10)
    sph("curltop", (0, 0.05, 2.75), (0.4, 0.38, 0.18), hair, root, 12)
    blk = mat("cblk", (0.03, 0.03, 0.03), 0.3)
    for s in (-1, 1): cube("clid", (0.13, 0.02, 0.04), (s*0.15, -0.355, 2.44), blk, root); sph("cey", (s*0.15, -0.352, 2.4), (0.045, 0.02, 0.04), blk, root)
    cube("cmouth", (0.18, 0.02, 0.025), (0, -0.355, 2.24), blk, root)
    phone = empty("phone"); cube("pb", (0.32, 0.04, 0.58), (0, 0, 0), blk, phone); cube("ps", (0.28, 0.02, 0.5), (0, -0.025, 0), emis("pscr", (0.6, 0.8, 1.0), 1.5), phone)
    return root, arms, phone

def build():
    random.seed(10)
    road = mat("road", (0.12, 0.12, 0.14), 0.6); line = mat("line", (0.95, 0.9, 0.6), 0.5); walk = mat("walk", (0.75, 0.72, 0.68), 0.7); sand = mat("sand", (0.95, 0.82, 0.58), 0.9)
    ocean = mat("ocean", (0.05, 0.45, 0.62), 0.08); ocean.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.8
    box("road", (-80, -4, -0.02), (140, 4, 0.0), road)
    for i in range(55): box("dash", (-80+i*4, -0.08, 0.0), (-78+i*4, 0.08, 0.005), line)
    box("walkN", (-80, 4, 0), (140, 8, 0.15), walk); box("walkS", (-80, -8, 0), (RAMPX-2, -4, 0.15), walk)
    box("sand", (-80, -40, -0.02), (140, -8, 0.05), sand); box("ocean", (-200, -400, -0.1), (300, -40, 0.0), ocean)
    box("grass", (-200, 8, -0.05), (300, 300, 0.0), mat("grassv", (0.3, 0.55, 0.25), 0.8))
    cols = [(1.0, 0.62, 0.75), (0.45, 0.85, 0.85), (1.0, 0.88, 0.5), (0.75, 0.6, 0.95), (0.98, 0.98, 0.95), (1.0, 0.7, 0.5)]
    neon = [emis("neonp", (1, 0.2, 0.7), 4.0), emis("neonc", (0.2, 0.9, 1), 4.0)]; win = mat("win", (0.15, 0.3, 0.5), 0.1)
    x = -70; i = 0
    while x < 130:
        w = random.uniform(9, 15); h = random.uniform(9, 18); c = mat(f"bld{i}", cols[i % len(cols)], 0.6)
        if not (-26 < x+w/2 < -14):
            box("bld", (x, 9, 0), (x+w-0.6, 22, h), c)
            for zz in range(1, int(h/3)):
                for k in range(int(w/2.5)): box("w", (x+1+k*2.5, 8.95, zz*3), (x+2.4+k*2.5, 9.0, zz*3+1.6), win)
            box("neon", (x, 8.9, h-0.5), (x+w-0.6, 8.95, h-0.3), neon[i % 2]); box("neonv", (x+0.3, 8.9, 0.5), (x+0.5, 8.95, h-0.5), neon[(i+1) % 2])
        x += w; i += 1
    # the 24/7 mart front
    box("mart", (-26, 9, 0), (-14, 20, 6.5), mat("martc", (0.95, 0.95, 0.9), 0.6)); box("martband", (-26, 8.9, 4.8), (-14, 8.95, 6.3), mat("martb", (0.8, 0.12, 0.1), 0.5))
    text3d("NOOB'S PIZZA", (-20, 8.85, 5.5), 0.8, emis("martt", (1, 0.95, 0.6), 3.0), rot=(R(90), 0, 0)); box("martdoor", (-21, 8.9, 0), (-19, 8.95, 2.8), win)
    palms = []
    for k in range(18):
        px = -60+k*10
        for side in (5.8, -5.9):
            if side < 0 and px > RAMPX-4: continue
            if (abs(px-PALM1.x) < 1 and side < 0) or (side < 0 and (abs(px) < 5 or abs(px-NOOBBIKE.x) < 9)) or (side > 0 and -28 < px+2 < -12): continue
            palms.append(palm(px+(2 if side > 0 else 0), side, random.uniform(6.5, 8), random.uniform(-0.6, 0.6), k*7+int(side)))
    hit = palm(PALM1.x, PALM1.y, 7.2, 0.3, 99)
    # traffic light near the noob
    box("tlpole", (35.6, -5.0, 0), (35.8, -4.8, 5.5), mat("pole", (0.2, 0.2, 0.22), 0.5)); box("tlarm", (35.6, -5.0, 5.3), (35.8, -1.5, 5.5), bpy.data.materials["pole"])
    tlb = box("tlbox", (35.4, -2.2, 4.0), (36.0, -1.6, 5.5), mat("tlb", (0.08, 0.08, 0.08), 0.5))
    redlamp = sph("tlred", (36.05, -1.9, 5.15), (0.2, 0.06, 0.2), emis("tlredm", (1, 0.05, 0.03), 5.0), None, 12); sph("tlg", (36.05, -1.9, 4.35), (0.2, 0.06, 0.2), mat("tlgm", (0.05, 0.25, 0.05), 0.3), None, 12)
    # construction ramp + barrier at the end of the road, then the villa pool
    rm = mat("rampm", (0.6, 0.45, 0.3), 0.8); bpy.ops.mesh.primitive_cube_add(size=1); rp = bpy.context.object; rp.data.materials.append(rm); rp.scale = (6, 4, 0.3); rp.location = (RAMPX+2, LANE, 0.8); rp.rotation_euler = (0, R(-16), 0)
    stripe = mat("barrier", (1, 0.5, 0.05), 0.5)
    for k in range(3): cube("barr", (0.2, 1.6, 0.35), (RAMPX-4, LANE+2.2*(k-1)+0.6, 0.9), stripe, None); cube("barrleg", (0.15, 0.15, 0.9), (RAMPX-4, LANE+2.2*(k-1)+0.6, 0.45), bpy.data.materials["pole"])
    text3d("ROAD CLOSED", (RAMPX-4.15, LANE+0.4, 1.6), 0.4, mat("rc", (1, 1, 1), 0.4, 0.5), rot=(R(90), 0, R(-90)))
    deck = mat("deck", (0.95, 0.93, 0.88), 0.5); water = mat("water", (0.15, 0.7, 0.95), 0.05); water.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (0.1, 0.6, 0.9, 1); water.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.35
    px, py = POOL.x, POOL.y
    box("deck1", (px-11, py-9, 0), (px+11, py-4, DECK_Z), deck); box("deck2", (px-11, py+4, 0), (px+11, py+9, DECK_Z), deck); box("deck3", (px-11, py-4, 0), (px-7, py+4, DECK_Z), deck); box("deck4", (px+7, py-4, 0), (px+11, py+4, DECK_Z), deck)
    box("water", (px-7, py-4, 0), (px+7, py+4, WATER_Z), water)
    box("villa", (px-10, py-22, 0), (px+10, py-9, 9), mat("villa", (1.0, 0.85, 0.78), 0.6)); box("villaneon", (px-10, py-9.05, 8.2), (px+10, py-9.0, 8.5), neon[1])
    for k in range(4): box("vwin", (px-8+k*4.5, py-9.05, 3), (px-5.5+k*4.5, py-9.0, 6.5), win)
    for x_, y_ in ((px-9, py+7), (px+9, py+7), (px-9, py-6.5)): palm(x_, y_, 6.5, 0.4, int(x_))
    for k in range(2): cube("lounger", (2.2, 0.9, 0.3), (px-4+k*3, py+6, DECK_Z+0.2), mat("loung", (1, 1, 1), 0.5), None, (0, R(-12), 0))
    return hit, redlamp

def build_store():
    o = ST; tile = mat("tile", (0.9, 0.9, 0.88), 0.4); wall = mat("swall", (0.85, 0.95, 0.92), 0.7)
    box("sfloor", (o.x-8, o.y-6, -0.05), (o.x+8, o.y+6, 0), tile); box("sback", (o.x-8, o.y+6, 0), (o.x+8, o.y+6.2, 5), wall); box("sleft", (o.x-8.2, o.y-6, 0), (o.x-8, o.y+6, 5), wall); box("sright", (o.x+8, o.y-6, 0), (o.x+8.2, o.y+6, 5), wall)
    box("sceil", (o.x-8, o.y-6, 5), (o.x+8, o.y+6.2, 5.1), mat("sceilm", (0.95, 0.95, 0.95), 0.7))
    box("counter", (o.x+0.5, o.y+1.2, 0), (o.x+5.5, o.y+2.2, 1.1), mat("scnt", (0.1, 0.5, 0.3), 0.5)); box("ctop", (o.x+0.4, o.y+1.1, 1.1), (o.x+5.6, o.y+2.3, 1.18), mat("sctop", (0.9, 0.9, 0.9), 0.3))
    box("register", (o.x+3.8, o.y+1.4, 1.18), (o.x+4.8, o.y+2.0, 1.7), mat("reg", (0.2, 0.2, 0.22), 0.4))
    cols = [(0.95, 0.2, 0.2), (0.2, 0.6, 0.95), (1, 0.85, 0.2), (0.3, 0.8, 0.3), (0.9, 0.4, 0.9)]
    for s in range(2):
        x0 = o.x-6.5+s*3.2
        box("shelf", (x0, o.y-3, 0), (x0+1.2, o.y+3, 3.2), mat("shelfm", (0.7, 0.7, 0.72), 0.5))
        for lvl in range(4):
            for k in range(8): box("prod", (x0-0.15, o.y-2.8+k*0.7, 0.3+lvl*0.75), (x0+1.35, o.y-2.3+k*0.7, 0.75+lvl*0.75), mat(f"prod{(k+lvl+s) % 5}", cols[(k+lvl+s) % 5], 0.5))
    text3d("24/7", (o.x+3, o.y+6.1, 3.6), 1.2, emis("s247", (0.1, 0.6, 0.35), 2.0), rot=(R(90), 0, 0))
    for p in ((o.x-3, o.y), (o.x+3, o.y)):
        ld = bpy.data.lights.new("sl", "AREA"); ld.size = 2.5; ld.energy = 350; lo = bpy.data.objects.new("sl", ld); bpy.context.scene.collection.objects.link(lo); lo.location = (p[0], p[1], 4.9)
    box("sdoor", (o.x-2, o.y-6.05, 0), (o.x+0.5, o.y-6.0, 2.9), mat("sdoorm", (0.6, 0.8, 0.9), 0.1))
    box("sfront", (o.x-8, o.y-6.2, 0), (o.x-2, o.y-6, 5), wall); box("sfront2", (o.x+0.5, o.y-6.2, 0), (o.x+8, o.y-6, 5), wall)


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
