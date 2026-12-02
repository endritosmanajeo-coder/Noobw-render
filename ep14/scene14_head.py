"""NOOB W Ep14 — GTA 6 part 3: cops can't catch him on water (Officer Chomp). python3 scene14.py stills t1,t2 | frames a b"""
import bpy, math, sys, os, json, random
from mathutils import Vector, Euler
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from base import *
from world import text3d
from blocky import mat, rbox
TL = json.load(open(os.path.join(HERE, "timeline.json"))); L = {int(k): v for k, v in TL["lines"].items()}; D = {int(k): v for k, v in TL["dur"].items()}; EV = TL["ev"]; END = TL["end"]
AMP = json.load(open(os.path.join(HERE, "amp.json")))
COLD, GO, STARS, JUMP, REVEAL, CHOMP, DRAG = (EV[k] for k in ("cold_end", "go", "stars", "jump", "reveal", "chomp", "drag"))
T = [L[i] for i in range(5)]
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

