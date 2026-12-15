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


LAND = EV["land"]
SHORE = -40.0; LANEY = -56.0; JS0 = Vector((22.0, -42.2, 0)); XJ = None  # swell x set in main
CHAIR = Vector((44.0, -33.5, 0)); RENT = Vector((15.5, -35.5, 0))

def pizza_cap(name):
    root = empty(name); red = mat("capred", (0.9, 0.12, 0.1), 0.5)
    sph(name+"c", (0, 0, 0.12), (0.42, 0.4, 0.2), red, root, 16); cube(name+"b", (0.5, 0.35, 0.04), (0, -0.4, 0.02), red, root, (R(-8), 0, 0))
    cube(name+"l", (0.2, 0.02, 0.12), (0, -0.38, 0.18), mat("caplogo", (1, 1, 1), 0.5), root); return root

def cop_cap(name):
    root = empty(name); nv = mat("copnavy", (0.04, 0.06, 0.18), 0.4); gold = mat("copgold", (1.0, 0.75, 0.2), 0.25); gold.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.8
    cyl(name+"band", 0.4, 0.22, (0, 0, 0.1), nv, root, v=20); s = cyl(name+"top", 0.5, 0.12, (0, -0.04, 0.27), nv, root, v=20); s.scale = (1, 1.05, 1)
    cube(name+"visor", (0.62, 0.34, 0.04), (0, -0.42, 0.04), mat("copvis", (0.01, 0.01, 0.01), 0.15), root, (R(-12), 0, 0))
    cube(name+"badge", (0.16, 0.03, 0.17), (0, -0.42, 0.2), gold, root); return root

def gator():
    root = empty("gator"); g = mat("gatg", (0.2, 0.36, 0.15), 0.6); g2 = mat("gatg2", (0.15, 0.27, 0.1), 0.6); belly = mat("gatb", (0.7, 0.72, 0.45), 0.6); wh = mat("gatw", (0.97, 0.97, 0.95), 0.4)
    P = {"root": root, "legs": [], "tail": []}
    body = empty("gbody", (0, 0, 0.55), root); P["body"] = body
    rbox("gb", (1.2, 2.6, 0.7), (0, 0, 0), g, 0.18, body); rbox("gbelly", (1.0, 2.4, 0.2), (0, 0, -0.28), belly, 0.06, body)
    for k in range(6): cube("gscute", (0.16, 0.25, 0.14), (((k % 2)*2-1)*0.25, -1.0+k*0.4, 0.4), g2, body)
    # police vest
    vest = mat("gvest", (0.03, 0.04, 0.1), 0.5); rbox("gvest", (1.3, 1.2, 0.78), (0, -0.55, 0.02), vest, 0.15, body)
    text3d("POLICE", (0.66, -0.55, 0.05), 0.22, mat("gvt", (1, 0.85, 0.2), 0.4), rot=(R(90), 0, R(90)), parent=body); text3d("POLICE", (-0.66, -0.55, 0.05), 0.22, bpy.data.materials["gvt"], rot=(R(90), 0, R(-90)), parent=body)
    head = empty("ghead", (0, -1.3, 0.1), body); P["head"] = head
    rbox("gskull", (0.9, 0.7, 0.45), (0, -0.3, 0.05), g, 0.12, head); rbox("gsnout", (0.6, 1.2, 0.25), (0, -1.15, 0.0), g, 0.08, head)
    jaw = empty("gjaw", (0, -0.4, -0.15), head); P["jaw"] = jaw; rbox("gj", (0.58, 1.25, 0.16), (0, -0.75, -0.05), belly, 0.05, jaw)
    for s in (-1, 1):
        for k in range(6): cone("gtooth", 0.035, 0.12, (s*0.26, -1.6+k*0.18, -0.13), wh, head, (R(180), 0, 0)); cone("gtoothb", 0.035, 0.12, (s*0.25, -1.5+k*0.18, -0.08), wh, jaw, (0, 0, 0))
        sph("geye", (s*0.28, -0.35, 0.32), (0.14, 0.14, 0.12), mat("geyem", (1, 0.85, 0.2), 0.3), head, 10)
    # aviator shades
    sh = mat("gshade", (0.01, 0.01, 0.015), 0.05); sh.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.6
    for s in (-1, 1): rbox("glens", (0.3, 0.06, 0.2), (s*0.24, -0.62, 0.33), sh, 0.06, head)
    cube("gbridge", (0.2, 0.04, 0.04), (0, -0.62, 0.38), mat("gfr", (0.8, 0.65, 0.3), 0.3), head)
    t_ = body
    for k in range(4):
        seg = empty("gtail", (0, 1.3 if k == 0 else 0.75, 0), t_); rbox("gt", (0.8-0.17*k, 0.85, 0.5-0.08*k), (0, 0.4, 0), g, 0.1, seg); P["tail"].append(seg); t_ = seg
    for sx in (-1, 1):
        for sy in (-0.8, 0.8):
            lg = empty("gleg", (sx*0.62, sy, -0.15), body); rbox("gl", (0.28, 0.32, 0.5), (sx*0.1, 0, -0.2), g, 0.08, lg); P["legs"].append(lg)
    return P

def jetski(name, c1, c2, police=False):
    """forward = -y. root at waterline."""
    root = empty(name); hull = mat(name+"h", c1, 0.2); acc = mat(name+"a", c2, 0.3); blk = mat("jsblk", (0.03, 0.03, 0.035), 0.4)
    hull.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value = 0.6
    rbox(name+"hb", (1.15, 2.8, 0.55), (0, 0.15, 0.3), hull, 0.22, root)
    n = rbox(name+"nose", (0.95, 1.0, 0.5), (0, -1.45, 0.42), hull, 0.25, root); n.rotation_euler = (R(-12), 0, 0)
    rbox(name+"stripe", (1.2, 2.4, 0.12), (0, 0.2, 0.2), acc, 0.05, root)
    rbox(name+"deck", (0.7, 1.3, 0.3), (0, 0.45, 0.68), acc, 0.12, root)
    rbox(name+"seat", (0.55, 1.3, 0.2), (0, 0.45, 0.88), blk, 0.09, root)
    rbox(name+"console", (0.75, 0.55, 0.4), (0, -0.55, 0.85), hull, 0.14, root); cube(name+"bar", (1.05, 0.08, 0.08), (0, -0.62, 1.12), blk, root)
    for s in (-1, 1): cube(name+"grip", (0.22, 0.12, 0.12), (s*0.55, -0.62, 1.12), blk, root)
    cube(name+"wind", (0.55, 0.05, 0.25), (0, -0.82, 1.08), mat("jsglass", (0.1, 0.15, 0.2), 0.05), root, (R(30), 0, 0))
    lb = []
    if police:
        text3d("POLICE", (0.6, 0.0, 0.35), 0.24, mat("polw", (1, 1, 1), 0.4), rot=(R(90), 0, R(90)), parent=root); text3d("POLICE", (-0.6, 0.0, 0.35), 0.24, bpy.data.materials["polw"], rot=(R(90), 0, R(-90)), parent=root)
        lb = [cube(name+"lbr", (0.22, 0.14, 0.12), (-0.2, -0.45, 1.12), emis(name+"red", (1, 0.05, 0.05), 0.0), root), cube(name+"lbb", (0.22, 0.14, 0.12), (0.2, -0.45, 1.12), emis(name+"blue", (0.1, 0.2, 1), 0.0), root)]
    return root, lb

def boat(name):
    root = empty(name); w = mat("boatw", (0.95, 0.95, 0.97), 0.3); k = mat("boatk", (0.04, 0.05, 0.08), 0.4); glass = mat("glass", (0.05, 0.08, 0.12), 0.05)
    rbox(name+"h", (2.8, 7.0, 1.2), (0, 0.3, 0.45), w, 0.4, root); n = rbox(name+"n", (2.2, 2.2, 1.0), (0, -3.4, 0.6), w, 0.5, root); n.rotation_euler = (R(-10), 0, 0)
    rbox(name+"stripe", (2.9, 6.6, 0.25), (0, 0.4, 0.55), k, 0.08, root); rbox(name+"cab", (2.0, 2.4, 1.3), (0, 0.6, 1.6), k, 0.2, root); rbox(name+"win", (1.9, 0.1, 0.6), (0, -0.62, 1.85), glass, 0.05, root)
    text3d("POLICE", (1.46, 0.6, 0.85), 0.42, mat("polw", (1, 1, 1), 0.4), rot=(R(90), 0, R(90)), parent=root); text3d("POLICE", (-1.46, 0.6, 0.85), 0.42, bpy.data.materials["polw"], rot=(R(90), 0, R(-90)), parent=root)
    lb = [cube(name+"lbr", (0.5, 0.3, 0.2), (-0.35, 0.6, 2.35), emis(name+"red", (1, 0.05, 0.05), 0.0), root), cube(name+"lbb", (0.5, 0.3, 0.2), (0.35, 0.6, 2.35), emis(name+"blue", (0.1, 0.2, 1), 0.0), root)]
    return root, lb

def lifeguard_chair():
    root = empty("lgchair", tuple(CHAIR)); wd = mat("lgwood", (0.95, 0.95, 0.92), 0.6); red = mat("lgred", (0.92, 0.15, 0.12), 0.5)
    for sx in (-1, 1):
        for sy in (-1, 1): cube("lgleg", (0.16, 0.16, 2.6), (sx*0.75, sy*0.7, 1.3), wd, root)
    cube("lgplat", (1.8, 1.7, 0.12), (0, 0, 2.4), wd, root); cube("lgback", (1.5, 0.12, 1.3), (0, 0.75, 3.1), red, root)
    for k in range(5): cube("lgrung", (1.5, 0.08, 0.08), (0, -0.72, 0.4+k*0.45), wd, root)
    text3d("LIFEGUARD", (0, -0.86, 1.35), 0.26, mat("lgt", (0.92, 0.15, 0.12), 0.5), rot=(R(90), 0, 0), parent=root)
    cube("lgpole", (0.08, 0.08, 2.6), (0.9, 0.6, 3.6), wd, root)
    u = cone("lgumb", 1.9, 0.7, (0.9, 0.6, 4.9), red, root); return root

def umbrella(x, y, col, seed):
    root = empty("umb", (x, y, 0)); cube("umbp", (0.08, 0.08, 2.6), (0, 0, 1.3), mat("umbpole", (0.9, 0.9, 0.9), 0.4), root, (R(6), 0, 0))
    cone("umbc", 1.6, 0.6, (0, 0.15, 2.7), mat("umb"+str(seed), col, 0.6), root)
    cube("towel", (1.0, 2.0, 0.03), (0.9, 0.4, 0.06), mat("towel"+str(seed), (col[1], col[2], col[0]), 0.8), root)
    return root

def rental_hut():
    root = empty("hut", tuple(RENT)); wd = mat("hutw", (0.55, 0.38, 0.22), 0.8); th = mat("thatch", (0.85, 0.7, 0.4), 0.9)
    rbox("hutc", (3.2, 1.2, 1.1), (0, 0, 0.6), mat("hutcol", (0.2, 0.75, 0.8), 0.5), 0.05, root)
    for sx in (-1.5, 1.5): cube("hutp", (0.15, 0.15, 3.2), (sx, 0.5, 1.6), wd, root)
    cube("hutroof", (3.8, 2.4, 0.3), (0, 0.2, 3.25), th, root, (R(-8), 0, 0))
    text3d("JET SKI RENTAL", (0, -0.62, 0.75), 0.27, mat("hutt", (1, 1, 1), 0.4), rot=(R(90), 0, 0), parent=root)
    return root

def build_sea():
    """moving displaced water grid that follows the action (world-space waves, so it reads continuous)."""
    import numpy as np
    n = 200; sz = 240.0
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=n, y_subdivisions=n, size=sz); g = bpy.context.object; g.name = "sea"
    m = bpy.data.materials.new("seam"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.02, 0.28, 0.4, 1); b.inputs["Roughness"].default_value = 0.06; b.inputs["Specular IOR Level"].default_value = 0.9
    # foam on crests: geometry Z -> ramp -> mix into base color
    geo = nt.nodes.new("ShaderNodeNewGeometry"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geo.outputs["Position"], sep.inputs[0])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.6; nz.inputs["Detail"].default_value = 6
    add = nt.nodes.new("ShaderNodeMath"); add.operation = "ADD"; nt.links.new(sep.outputs[2], add.inputs[0]); mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = 0.35
    nt.links.new(nz.outputs["Fac"], mul.inputs[0]); nt.links.new(mul.outputs[0], add.inputs[1])
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position = 0.78; cr.color_ramp.elements[0].color = (0.02, 0.28, 0.4, 1); cr.color_ramp.elements[1].position = 1.15; cr.color_ramp.elements[1].color = (0.85, 0.95, 1.0, 1)
    nt.links.new(add.outputs[0], cr.inputs[0]); nt.links.new(cr.outputs[0], b.inputs["Base Color"])
    g.data.materials.append(m)
    for p in g.data.polygons: p.use_smooth = True
    co = np.zeros(len(g.data.vertices)*3, dtype=np.float32); g.data.vertices.foreach_get("co", co); base = co.reshape(-1, 3)[:, :2].copy()
    return g, base

def wave(x, y, t):
    import numpy as np
    x = np.asarray(x, dtype=np.float64); y = np.asarray(y, dtype=np.float64)
    h = 0.28*np.sin(0.33*x+1.4*t)+0.2*np.sin(0.47*y-1.0*t+0.11*x)+0.1*np.sin(0.9*x+0.6*y+2.3*t)+0.05*np.sin(2.1*x-1.7*y+3.1*t)
    if XJ is not None: h = h+1.9*np.exp(-((x-XJ)/3.2)**2)*np.clip((-y-46)/4, 0, 1)
    return h*np.clip((-y-SHORE)/7.0, 0, 1)-0.05

def main():
    global XJ
    import numpy as np
    from bpy_extras.object_utils import world_to_camera_view
    mode = ARGS[0]; sc = setup(50 if mode == "stills" else 100)
    sun = bpy.data.objects["sun"]; sun.data.energy = 3.0; sun.data.color = (1.0, 0.8, 0.6); sun.rotation_euler = (R(62), R(6), R(-150))
    nt = sc.world.node_tree; rmp = [n for n in nt.nodes if n.type == "VALTORGB"][0]; bg = [n for n in nt.nodes if n.type == "BACKGROUND"][0]
    rmp.color_ramp.elements[0].color = (1.0, 0.6, 0.4, 1); rmp.color_ramp.elements[1].color = (0.3, 0.42, 0.8, 1); bg.inputs[1].default_value = 1.1
    if os.environ.get("NOCITY"): box("sand", (-80, -40, -0.02), (140, -8, 0.05), mat("sand", (0.95, 0.82, 0.58), 0.9)); box("ocean", (-200, -400, -0.1), (300, -40, 0.0), mat("ocean", (0.05, 0.45, 0.62), 0.08)); hsp = None
    else: build()
    bpy.data.objects["ocean"].location.z -= 0.25
    kill = set()
    for o in bpy.data.objects:
        if o.type in ("MESH", "EMPTY", "FONT") and o.parent is None and RAMPX-8 < o.location.x < 130 and -36 < o.location.y < -1.5: kill.update(c_.name for c_ in every(o))
    for nm in kill: bpy.data.objects.remove(bpy.data.objects[nm], do_unlink=True)
    sea, sbase = build_sea()
    P = Char("pro", (0.62, 0.64, 0.68), (0.06, 0.06, 0.08), (0.08, 0.08, 0.1), "pro")
    N = Char("noob", (1.0, 0.78, 0.05), (0.1, 0.45, 1.0), (0.2, 0.72, 0.25), "noob")
    X1 = Char("npc1", (0.55, 0.38, 0.25), (1.0, 0.45, 0.6), (0.2, 0.5, 0.9), "noob"); X2 = Char("npc2", (0.95, 0.8, 0.65), (0.3, 0.85, 0.5), (0.9, 0.85, 0.6), "noob")
    JS, _ = jetski("js", (0.97, 0.97, 0.98), (1.0, 0.2, 0.6)); GJ, glb = jetski("gjs", (0.97, 0.97, 0.98), (0.04, 0.05, 0.1), True)
    boats = [boat(f"boat{i}") for i in range(2)]
    H, rotor, hsp, hsl = heli()
    CA, carms, phone = npc_cashier(); CA.location = RENT+Vector((-0.6, 1.1, 0)); CA.rotation_euler = (0, 0, R(yaw_to(RENT, JS0)))
    G = gator(); capG = cop_cap("capG"); lifeguard_chair(); rental_hut()
    for k, (x, y, c) in enumerate(((27, -31, (1, 0.85, 0.2)), (33, -30, (0.2, 0.75, 1)), (52, -31, (1, 0.4, 0.6)), (8, -30, (0.5, 0.9, 0.5)))): umbrella(x, y, c, k)
    can = rbox("rescue", (0.75, 0.28, 0.3), (0, 0, 0), mat("rescm", (0.95, 0.2, 0.1), 0.4), 0.1)
    # spray / wake / splash particles
    foam = mat("foam", (0.95, 0.98, 1.0), 0.5); foam.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (0.9, 0.95, 1, 1); foam.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.25
    NSP = 18; spray = [[sph("spr", (0, 0, -50), (0.3, 0.3, 0.3), foam, None, 8) for _ in range(NSP)] for _ in range(2)]
    NW = 18; wake = [[sph("wk", (0, 0, -50), (0.6, 0.6, 0.05), foam, None, 10) for _ in range(NW)] for _ in range(2)]
    NB = 22; burst = [sph("bst", (0, 0, -50), (0.35, 0.35, 0.35), foam, None, 8) for _ in range(NB)]
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24; cam.data.clip_end = 1500
    V = 15.0; GS = 0.72
    def path(tt):
        """pro jet ski: returns xy point (Vector, z=0)"""
        u = tt-GO
        if u <= 0: return JS0.copy()
        if u < 1.3:
            s = ease(u/1.3)*0.6+0.4*(u/1.3); a, b, c = JS0, Vector((24.0, -54.0, 0)), Vector((36.0, LANEY, 0)); return a.lerp(b, s).lerp(b.lerp(c, s), s)
        x = 36.0+V*(u-1.3); return Vector((x, LANEY+1.6*math.sin((u-1.3)*1.1), 0))
    XJ = path(JUMP).x+1.6
    def heading(tt):
        a, b = path(tt-0.05), path(tt+0.05)
        if (b-a).length < 1e-4: return yaw_to(JS0, Vector((24.0, -54.0, 0)))
        return yaw_to(a, b)
    def surf(p, tt, yaw, L_=1.4):
        f = Vector((math.sin(R(yaw)), -math.cos(R(yaw)), 0)); r = Vector((math.cos(R(yaw)), math.sin(R(yaw)), 0))
        hf, hb = float(wave(p.x+f.x*L_, p.y+f.y*L_, tt)), float(wave(p.x-f.x*L_, p.y-f.y*L_, tt)); hr, hl = float(wave(p.x+r.x*0.6, p.y+r.y*0.6, tt)), float(wave(p.x-r.x*0.6, p.y-r.y*0.6, tt))
        return (hf+hb)/2, math.degrees(math.atan2(hf-hb, 2*L_)), math.degrees(math.atan2(hr-hl, 1.2))
    T_AIR = LAND-JUMP
    def ride(tt, delay=0.0, jump_h=4.2):
        """position, yaw, pitch, roll of a jet ski following the path with delay (s)."""
        t2 = tt-delay; p = path(t2); yaw = heading(t2)
        if t2 < GO+0.05:  # beached at the shoreline
            return Vector((p.x, p.y, 0.15)), yaw, 0.0, 0.0
        h, pit, rol = surf(p, tt, yaw)
        bob = 0.06*math.sin(tt*9.0+delay*3)
        if JUMP <= t2 < LAND:
            u = (t2-JUMP)/T_AIR; base = lerp(1.2, float(wave(p.x, p.y, tt)), u); z = base+jump_h*4*u*(1-u); pit = lerp(24, -14, u); rol = 10*math.sin(u*math.pi)
            return Vector((p.x, p.y, z)), yaw, pit, rol
        if LAND <= t2 < LAND+0.35: pit = lerp(-14, pit, (t2-LAND)/0.35)
        lean = 9*math.sin((t2-GO)*1.1) if t2 > GO+1.3 else -14*math.sin(math.pi*clamp((t2-GO)/1.3))
        return Vector((p.x, p.y, h+0.05+bob)), yaw, -pit*0.8, rol+lean
    def place(root, pos, yaw, pit, rol): root.location = pos; root.rotation_euler = Euler((R(-pit), R(rol), R(yaw)), "ZXY") if False else Euler((R(-pit), R(rol), R(yaw)))
    def gdelay(tt):  # gator closes the gap: 1.3 s behind -> alongside at the chomp
        return lerp(1.3, 0.0, ease(ramp(tt, REVEAL-0.6, CHOMP-0.15)))
    def frame(t):
        hook = t < COLD; tt = JUMP+0.42+0.28*(t/COLD) if hook else t
        # ---- sea ----
        c = path(min(tt, CHOMP)); cx, cy = round(c.x), -100
        if tt >= DRAG: cx = round(CHAIR.x)
        sea.location = (cx, cy, 0); X = sbase[:, 0]+cx; Y = sbase[:, 1]+cy; Z = wave(X, Y, tt)
        Z = np.where(Y > SHORE+1.0, -0.6, Z)
        co = np.stack([sbase[:, 0], sbase[:, 1], Z], 1).astype(np.float32).ravel(); sea.data.vertices.foreach_set("co", co); sea.data.update()
        # ---- PRO jet ski ----
        drag_u = ramp(tt, DRAG, DRAG+0.7)
        if tt < CHOMP:
            jp, jy, jpit, jrol = ride(tt)
        elif tt < DRAG:  # bitten: jerked to a stop, nose up
            u = ramp(tt, CHOMP, CHOMP+0.25); jp, jy, jpit, jrol = ride(CHOMP); jp = jp+Vector((0, 0, 0.5*math.sin(math.pi*u))); jpit = lerp(jpit, 28, u)-8*math.sin(tt*20)*(1-u); jrol = lerp(jrol, -12, u)
        else:  # dragged up onto the sand
            a_ = CHAIR+Vector((-14.0, -11.5, 0)); b_ = CHAIR+Vector((-7.6, -6.0, 0)); jp = a_.lerp(b_, eout(drag_u)); jp.z = 0.12 if drag_u > 0.55 else float(wave(jp.x, jp.y, tt))+0.05; jy = 20.0; jpit = 0; jrol = 0 if drag_u >= 1 else 6*math.sin(tt*30)
        place(JS, jp, jy, jpit, jrol); bpy.context.view_layer.update()
        seat = JS.matrix_world @ Vector((0, 0.55, 0.98))
        # ---- PRO ----
        f = min(int(t*FPS), len(AMP["noob"])-1)
        if tt < GO:
            pp = JS0+Vector((-2.0, 2.6, 0.05)); yaw = yaw_to(pp, Vector((CAM_A.x, CAM_A.y, 0))) if tt < T[1]+D[1]-0.6 else yaw_to(pp, JS0)
            aR = (-130+wob(tt, 6, 15), 0, 25) if T[1] <= tt < T[1]+D[1] else (-30, 0, 10); aL = (-25, 0, -10)
            if tt > T[1]+D[1]-0.6: aR = (-170, 0, 30)
            P.pose(tuple(pp), yaw, armL=aL, armR=aR, head=(0, 0, 0), bob=0.04*abs(math.sin(tt*6))); P.set_expr("smug")
        elif tt < DRAG:
            P.pose((0, 0, 0), 0, armL=(-75, 0, -12), armR=(-75, 0, 12), legL=-78, legR=-78)
            ex = "happy"
            if STARS <= tt < JUMP: P.arm["R"].rotation_euler = (R(-170+wob(tt, 9, 10)), 0, R(25)); ex = "happy"
            if JUMP <= tt < LAND or hook: P.arm["L"].rotation_euler = (R(-175), 0, R(-30)); P.arm["R"].rotation_euler = (R(-175), 0, R(30)); ex = "happy"
            if tt >= REVEAL:
                tw = ease(ramp(tt, REVEAL, REVEAL+0.4))*(1-ramp(tt, CHOMP-0.3, CHOMP)); P.body.rotation_euler = (0, 0, R(115*tw)); P.neck.rotation_euler = (0, 0, R(50*tw)); P.arm["R"].rotation_euler = (R(-75+20*tw), 0, R(12+40*tw)); ex = "shock"
            if tt >= CHOMP: P.arm["L"].rotation_euler = (R(-160), 0, R(-50)); P.arm["R"].rotation_euler = (R(-160), 0, R(50)); ex = "shock"
            P.set_expr(ex)
            P.root.location = seat-Vector((0, 0, 1.0)); P.root.rotation_euler = JS.rotation_euler.copy()
            if CHOMP+0.15 <= tt:  # yeeted forward a bit
                u = ramp(tt, CHOMP+0.15, CHOMP+0.6); P.root.location = P.root.location+Vector((math.sin(R(jy)), -math.cos(R(jy)), 0))*1.6*u+Vector((0, 0, 1.4*math.sin(math.pi*u))); P.body.rotation_euler = (R(-60*u), 0, 0)
        else:  # tumbled into the sand, dazed, gator standing over him
            u = ramp(tt, DRAG+0.35, DRAG+0.9); a_ = jp+Vector((0, 0, 1.0)); b_ = CHAIR+Vector((-4.4, -5.2, 0.05)); pp = a_.lerp(b_, u); pp.z = lerp(a_.z, b_.z, u)+1.2*math.sin(math.pi*u)
            P.pose(tuple(pp), yaw_to(b_, CAM_E)+10, armL=(-20, 0, -40), armR=(-20, 0, 40), legL=-85, legR=-85, lean=-15 if u >= 1 else -200*u, head=(0, 0, R(8*math.sin(tt*5)) if False else 8*math.sin(tt*5)))
            if u >= 1: P.root.location.z = -0.45
            P.set_expr("sad" if tt < T[4]+D[4] else "shock")
        P.mouth(AMP["pro"][f])
        # ---- GATOR on the police jet ski ----
        if hook or STARS <= tt < DRAG:
            d = gdelay(tt) if not hook else 0.26
            if tt < REVEAL-0.6 and not hook: d = 1.3+max(0, 3.5-(tt-STARS)*1.2)
            if tt >= CHOMP: gp, gy, gpit, grol = ride(CHOMP, 0.0); side = Vector((math.cos(R(gy)), math.sin(R(gy)), 0)); gp = gp+side*(-1.9)+Vector((math.sin(R(gy)), -math.cos(R(gy)), 0))*1.0
            else:
                gp, gy, gpit, grol = ride(tt, d, 3.6); side = Vector((math.cos(R(gy)), math.sin(R(gy)), 0)); gp = gp+side*(-2.2*ramp(tt, REVEAL-0.6, CHOMP-0.2) if not hook else -2.6)
                if hook: gpit = 6.0
            place(GJ, gp, gy, gpit, grol); set_vis(every(GJ), True)
        elif tt >= DRAG:  # gator walked up the beach
            set_vis(every(GJ), False)
        else: set_vis(every(GJ), False)
        bpy.context.view_layer.update()
        G["root"].scale = (GS, GS, GS)
        if hook or STARS <= tt < DRAG:
            G["root"].matrix_world = GJ.matrix_world.copy(); G["root"].location = GJ.matrix_world @ Vector((0, 1.05, 0.75)); G["root"].scale = (GS, GS, GS) if not hook else (0.95, 0.95, 0.95)
            G["body"].rotation_euler = (R(-22 if hook else -48), 0, 0); G["head"].rotation_euler = (R(40), 0, R(-25*ramp(tt, CHOMP-0.4, CHOMP))); run = False
            for k, lg in enumerate(G["legs"]): lg.rotation_euler = (R(-95 if k in (0, 2) else -30), 0, 0)
        else:
            u = ramp(tt, DRAG+0.2, DRAG+1.4); a_ = CHAIR+Vector((-2.6, -15.0, -0.3)); b_ = CHAIR+Vector((-1.6, -5.0, 0.06)); gp = a_.lerp(b_, ease(u)); gp.z = min(gp.z, 0.06) if u > 0.4 else lerp(-0.3, 0.06, u/0.4)
            G["root"].location = gp; G["root"].rotation_euler = (0, 0, R(yaw_to(a_, b_) if u < 1 else yaw_to(b_, CAM_E)-15)); G["root"].scale = (0.85, 0.85, 0.85)
            G["body"].rotation_euler = (R(-18*ramp(tt, DRAG+1.4, DRAG+1.8)), 0, 0); G["head"].rotation_euler = (R(10), 0, 0); run = 0 < u < 1
            for k, lg in enumerate(G["legs"]): lg.rotation_euler = (R(35*math.sin(tt*14+k*1.6)*run), 0, 0)
        for k, sg in enumerate(G["tail"]): sg.rotation_euler = (0, 0, R(18*math.sin(tt*6-k*0.8)))
        bite = CHOMP-0.3 <= tt < CHOMP+0.5
        jaw = 40*abs(math.sin((tt-CHOMP+0.3)*10)) if bite else (40 if hook else 28 if (T[3] <= tt < CHOMP) else 4*abs(math.sin(tt*3)))
        if CHOMP+0.5 <= tt < DRAG: jaw = 6
        G["jaw"].rotation_euler = (R(jaw), 0, 0)
        bpy.context.view_layer.update()
        capG.matrix_world = G["head"].matrix_world.copy(); capG.location = G["head"].matrix_world @ Vector((0, -0.3, 0.3)); capG.scale = (0.75, 0.75, 0.75)
        # ---- NOOB: lifeguard on the chair ----
        sp = CHAIR+Vector((0, 0.15, 2.46-1.0)); N.pose(tuple(sp), yaw_to(CHAIR, CAM_E if tt >= DRAG else Vector((CHAIR.x-12, CHAIR.y-30, 0))), armL=(-20, 0, -10), armR=(-80 if tt >= T[4] else -25, 0, 12), legL=-80, legR=-80, head=(0, 0, 0))
        N.set_expr("smug" if tt >= DRAG else "happy"); N.mouth(AMP["noob"][f], (t % 3.1) < 0.08)
        bpy.context.view_layer.update(); can.matrix_world = N.hand["L"].matrix_world.copy(); can.location = N.hand["L"].matrix_world.translation+Vector((0, 0, -0.1))
        # ---- extras ----
        X1.pose(tuple(CHAIR+Vector((-9.0, 1.5, 0.05))), yaw_to(CHAIR+Vector((-9, 1.5, 0)), CHAIR+Vector((-5, -6, 0))), armL=(-150 if tt >= DRAG+0.4 else -20, 0, -20), armR=(-150 if tt >= DRAG+0.4 else -90, 0, 20), bob=0.1*abs(math.sin(tt*8)) if tt >= DRAG+0.4 else 0); X1.set_expr("shock" if tt >= DRAG else "happy"); X1.mouth(0)
        X2.pose(tuple(CHAIR+Vector((4.5, 0.5, 0.05))), yaw_to(CHAIR+Vector((4.5, 0.5, 0)), CHAIR+Vector((-4, -6, 0))), armL=(-20, 0, -10), armR=(-95, 0, 15)); X2.set_expr("smug"); X2.mouth(0)
        film = tt >= GO; carms[1].rotation_euler = (R(-95 if film else -10), 0, R(25)); CA.location = (RENT+Vector((-0.6, 1.1, 0))) if tt < DRAG else CHAIR+Vector((-10.5, -3.0, 0)); CA.rotation_euler = (0, 0, R(yaw_to(CA.location, JS0 if tt < DRAG else CHAIR+Vector((-4, -6, 0)))+180))
        bpy.context.view_layer.update(); phone.matrix_world = carms[1].matrix_world @ __import__("mathutils").Matrix.Translation((0, -0.15, -1.0)); phone.rotation_euler = (R(90), 0, CA.rotation_euler.z)
        # ---- police boats ----
        for i, (bt, lb) in enumerate(boats):
            on = (STARS+0.2 <= tt < CHOMP) and not hook; set_vis(every(bt), on)
            if on:
                d = 0.9+i*0.5+0.22*(tt-STARS); p = path(max(GO+1.4, tt-d)); y_ = heading(max(GO+1.4, tt-d))
                if tt-d < GO+1.4: p = Vector((lerp(10, 36, ramp(tt, STARS+0.2, STARS+2.2)), LANEY-6+i*12, 0)); y_ = 90.0
                p = p+Vector((0, (-4.5 if i == 0 else 4.5), 0)); h, pit, rol = surf(p, tt, y_, 3.0); place(bt, Vector((p.x, p.y, h+0.05)), y_, -pit*0.6, rol*0.5)
            for lbx in (lb, glb if i == 0 else []):
                if not lbx: continue
                bl = int(tt*8+i) % 2 == 0
                lbx[0].data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 14.0 if bl else 0.5
                lbx[1].data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.5 if bl else 14.0
        hon = (STARS+0.5 <= tt < CHOMP+1.0) or hook; set_vis(every(H), hon); hsl.energy = 40000 if hon else 0
        if hon:
            H.location = jp+Vector((-9, 9, 16)); H.rotation_euler = (R(8), R(-6), R(-90)); rotor.rotation_euler = (0, 0, tt*40)
            hsp.parent = None; hsp.location = H.location+Vector((0, 0, -1)); hsp.rotation_euler = (-(jp-H.location).normalized()).to_track_quat("Z", "Y").to_euler()
        # ---- spray + wake ----
        for j, (root, dl) in enumerate(((JS, 0.0), (GJ, None))):
            vis = (tt >= GO+0.1 and tt < CHOMP+0.2) if j == 0 else ((hook or STARS <= tt < CHOMP+0.2) and not root.hide_render)
            for k in range(NSP):
                o = spray[j][k]; a = (k+((tt*30) % 1))*0.028+0.02
                if not vis: o.location = (0, 0, -50); continue
                if j == 0: pa, ya, _, _ = ride(tt-a) if tt-a < CHOMP else ride(CHOMP)
                else: pa, ya, _, _ = ride(tt-a, (0.26 if hook else gdelay(tt-a)), 3.6)
                wa = float(wave(pa.x, pa.y, tt-a))
                if pa.z > wa+0.6 or tt-a < GO+0.1: o.location = (0, 0, -50); continue
                fw = Vector((math.sin(R(ya)), -math.cos(R(ya)), 0)); rt = Vector((math.cos(R(ya)), math.sin(R(ya)), 0)); sd = ((k % 5)-2)/2.0
                o.location = pa+fw*1.6+(-fw)*(7.0*a)+rt*(sd*2.2*a)+Vector((0, 0, wa+0.3+5.5*a-9.8*a*a*1.4)); s_ = 0.1+0.5*a
                if o.location.z < wa-0.2: o.location = (0, 0, -50)
                o.scale = (s_, s_, s_*0.8)
            for k in range(NW):
                o = wake[j][k]
                if not vis or (j == 0 and JUMP <= tt < LAND+0.1): o.location = (0, 0, -50); continue
                mw = root.matrix_world; fwd = (mw.to_3x3() @ Vector((0, -1, 0))); fwd.z = 0; fwd.normalize(); p = mw.translation-fwd*(2.0+k*1.15); p.z = float(wave(p.x, p.y, tt))+0.03
                w_ = 0.35+0.07*k; p.z -= 0.06; o.location = p; o.scale = (w_*1.3, 0.45, 0.015); o.rotation_euler = (0, 0, R(math.degrees(math.atan2(fwd.y, fwd.x))))
        # ---- splash bursts: landing, chomp, beaching ----
        bt0 = None
        for e0, pos in ((LAND, None), (CHOMP, None), (DRAG+0.35, None)):
            if e0 <= tt < e0+0.9: bt0 = e0
        for k, o in enumerate(burst):
            if bt0 is None or hook: o.location = (0, 0, -50); continue
            a = tt-bt0; ang = k/NB*6.283; sp_ = 3.0+1.5*((k*7) % 5)/5; ctr = ride(bt0)[0] if bt0 < DRAG else CHAIR+Vector((-7.9, -8.5, 0))
            o.location = Vector((ctr.x+math.cos(ang)*sp_*a, ctr.y+math.sin(ang)*sp_*a, 0.2+(5+2*(k % 3))*a-9.8*a*a)); s = max(0.04, 0.26*(1-a/0.9)); o.scale = (s, s, s)
            if o.location.z < -0.2: o.location = (0, 0, -50)
        bpy.context.view_layer.update()
        # ---- CAMERA ----
        def push(a, b, u): return Vector(a).lerp(Vector(b), ease(u))
        ph = P.head.matrix_world.translation; nh = N.head.matrix_world.translation; gh = G["head"].matrix_world.translation; fstop = 0
        if hook:  # low on the water, side-front: jet ski flying over the swell, gator cop leaping right behind
            fw = Vector((math.sin(R(jy)), -math.cos(R(jy)), 0)); rt = Vector((math.cos(R(jy)), math.sin(R(jy)), 0)); loc = jp+fw*11.0-rt*4.2+Vector((0, 0, -0.6)); loc.z = max(loc.z, 1.4); tgt = jp-fw*1.8-rt*0.9+Vector((0, 0, 1.2)); lens = 27
        elif tt < GO:  # beach, pro hyping to chat beside the rental jet ski
            u = ramp(t, COLD, GO); loc = push(tuple(CAM_A+Vector((0, 0, 0))), tuple(CAM_A+Vector((0.6, 1.2, -0.1))), u); tgt = JS0+Vector((-1.4, 2.4, 1.7)); lens = 21
        elif tt < STARS+0.5:  # launch, from the sand
            loc = Vector((JS0.x+9.0, JS0.y+3.0, 2.6)); tgt = jp+Vector((0, 0, 1.0)); lens = 22
        elif tt < JUMP-0.35:  # tracking side: boats + heli behind
            fw = Vector((math.sin(R(jy)), -math.cos(R(jy)), 0)); rt = Vector((math.cos(R(jy)), math.sin(R(jy)), 0)); loc = jp.copy(); loc.z = 0; loc = loc-rt*9.0+fw*4.5+Vector((0, 0, 3.0)); tgt = jp+fw*(-2.0)+Vector((0, 0, 1.2)); lens = 18
        elif tt < REVEAL:  # the jump, wide from ahead-side on the water
            sp_ = path(JUMP); loc = Vector((sp_.x+12.0, sp_.y-10.0, 1.8)); tgt = jp+Vector((0, 0, 0.6)) if tt < LAND+0.2 else ride(LAND+0.2)[0]+Vector((0, 0, 0.8)); lens = 22
        elif tt < T[3]+D[3]*0.45:  # pro looks back: "wait..."
            fw = Vector((math.sin(R(jy)), -math.cos(R(jy)), 0)); rt = Vector((math.cos(R(jy)), math.sin(R(jy)), 0)); loc = jp-fw*5.0-rt*2.8+Vector((0, 0, 2.0)); loc.z = max(loc.z, 1.4); tgt = jp+Vector((0, 0, 1.7)); lens = 24; fstop = 2.8
        elif tt < CHOMP:  # REVEAL: officer chomp, slow push, shallow focus
            fw = Vector((math.sin(R(gy)), -math.cos(R(gy)), 0)); rt = Vector((math.cos(R(gy)), math.sin(R(gy)), 0)); u = ramp(tt, T[3]+D[3]*0.45, CHOMP)
            loc = GJ.location+fw*lerp(5.6, 4.4, ease(u))-rt*lerp(3.4, 2.7, ease(u))+Vector((0, 0, 2.0)); tgt = gh+Vector((0, 0, 0.0)); lens = 26; fstop = 2.8
        elif tt < DRAG:  # CHOMP: wide side
            fw = Vector((math.sin(R(jy)), -math.cos(R(jy)), 0)); rt = Vector((math.cos(R(jy)), math.sin(R(jy)), 0)); c0 = ride(CHOMP)[0]; c0.z = 0; loc = c0-rt*9.0+fw*2.5+Vector((0, 0, 2.6)); tgt = c0+Vector((0, 0, 1.3))-rt*1.0; lens = 18
        else:  # beach: dragged in, lifeguard noob judging from the chair
            u = ramp(tt, T[4]-0.1, T[4]+D[4]); e_ = nh+(CAM_E-nh).normalized()*7.0+Vector((0, 0, 0.9)); loc = push(tuple(CAM_E), tuple(e_), u) if tt >= T[4]-0.1 else CAM_E.copy()
            tgt = Vector((CHAIR.x-2.8, CHAIR.y-4.0, 2.2)).lerp(nh, ease(u)*0.75); lens = 20
            if tt >= T[4]+D[4]+0.3: loc = CAM_E.copy(); tgt = Vector((CHAIR.x-2.8, CHAIR.y-4.0, 2.2)); lens = 20
        for t0, a0 in ((STARS, .06), (LAND, .22), (CHOMP, .25), (DRAG+0.35, .15)):
            if t0 <= t < t0+0.5 and not hook: a_ = a0*(1-(t-t0)/0.5)**2; loc = loc+Vector((math.sin(t*97)*a_, math.sin(t*71)*a_, math.sin(t*83)*a_))
        if hook: loc = loc+Vector((math.sin(t*31)*.05, 0, math.sin(t*27)*.05))
        loc.z = max(loc.z, float(wave(loc.x, loc.y, tt))+0.5)
        cam.location = loc; cam.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = lens
        cam.data.dof.use_dof = fstop > 0; cam.data.dof.focus_distance = (Vector(tgt)-loc).length; cam.data.dof.aperture_fstop = fstop or 8
        bpy.context.view_layer.update()
        pts = {"pro": ph+Vector((0, 0, 0.55)), "noob": nh+Vector((0, 0, 0.55)), "gator": gh+Vector((0, 0, 0.8)), "cashier": CA.location+Vector((0, 0, 3.0)), "js": jp+Vector((0, 0, 1.0))}
        A = {}
        for k_, p in pts.items():
            v = world_to_camera_view(sc, cam, p); A[k_] = [round(v.x, 4), round(1-v.y, 4), round(v.z, 3), round(cam.data.lens/max(0.5, (p-cam.location).length)/30, 4)]
        return A
    if mode == "dbg":
        for t in [float(x) for x in ARGS[1].split(",")]:
            frame(t); print("DBG", t, "js", tuple(round(v,1) for v in JS.location), "gj", tuple(round(v,1) for v in GJ.location), GJ.hide_render, "g", tuple(round(v,1) for v in G["root"].matrix_world.translation), "cam", tuple(round(v,1) for v in cam.location))
        return
    if mode == "rig":
        os.makedirs(os.path.join(HERE, "st"), exist_ok=True); t = float(ARGS[1])
        frame(t); gp = GJ.location.copy(); jy_ = math.radians(math.degrees(GJ.rotation_euler.z)); fw = Vector((math.sin(jy_), -math.cos(jy_), 0)); rt = Vector((math.cos(jy_), math.sin(jy_), 0))
        for nm, off in (("side", -rt*7+Vector((0, 0, 1.5))), ("front", fw*5-rt*3+Vector((0, 0, 2.0))), ("pro", None)):
            if off is None: cam.location = JS.location-Vector((math.sin(JS.rotation_euler.z), -math.cos(JS.rotation_euler.z), 0))*5+Vector((0, 0, 2)); tg = JS.location+Vector((0, 0, 1.6))
            else: cam.location = gp+off; tg = G["head"].matrix_world.translation
            cam.rotation_euler = (tg-cam.location).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = 30; cam.data.dof.use_dof = False
            sc.render.filepath = os.path.join(HERE, "st", f"rig_{nm}.png"); bpy.ops.render.render(write_still=True)
        return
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
CAM_A = JS0+Vector((2.6, -7.8, 2.1)); CAM_E = CHAIR+Vector((-9.0, -15.5, 2.2))
main()
