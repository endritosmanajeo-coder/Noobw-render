"""NOOB W Ep10 — GTA 6 parody (Vice City vibes): the pro waited 13 years... python3 scene10.py stills t1,t2 | frames a b"""
import bpy, math, sys, os, json, random
from mathutils import Vector, Euler
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from base import *
from world import text3d
from blocky import mat, rbox
TL = json.load(open(os.path.join(HERE, "timeline.json"))); L = {int(k): v for k, v in TL["lines"].items()}; D = {int(k): v for k, v in TL["dur"].items()}; EV = TL["ev"]; END = TL["end"]
AMP = json.load(open(os.path.join(HERE, "amp.json")))
COLD, GO, CRASH, STORE, STARS, RED, RAMP, SPLASH = (EV[k] for k in ("cold_end", "go", "crash", "store", "stars", "redlight", "ramp", "splash"))
T = [L[i] for i in range(9)]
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
    box("mart", (-26, 9, 0), (-14, 20, 6.5), mat("martc", (0.95, 0.95, 0.9), 0.6)); box("martband", (-26, 8.9, 4.8), (-14, 8.95, 6.3), mat("martb", (0.1, 0.55, 0.3), 0.5))
    text3d("24/7 MART", (-20, 8.85, 5.5), 0.9, emis("martt", (1, 0.95, 0.6), 3.0), rot=(R(90), 0, 0)); box("martdoor", (-21, 8.9, 0), (-19, 8.95, 2.8), win)
    palms = []
    for k in range(18):
        px = -60+k*10
        for side in (5.8, -5.9):
            if side < 0 and px > RAMPX-4: continue
            if (abs(px-PALM1.x) < 1 and side < 0) or (side < 0 and (abs(px) < 5 or abs(px-NOOBBIKE.x) < 9)): continue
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

def main():
    from bpy_extras.object_utils import world_to_camera_view
    mode = ARGS[0]; sc = setup(50 if mode == "stills" else 100)
    sun = bpy.data.objects["sun"]; sun.data.energy = 2.6; sun.data.color = (1.0, 0.78, 0.55); sun.rotation_euler = (R(68), R(8), R(-60))
    nt = sc.world.node_tree; rmp = [n for n in nt.nodes if n.type == "VALTORGB"][0]; bg = [n for n in nt.nodes if n.type == "BACKGROUND"][0]
    rmp.color_ramp.elements[0].color = (1.0, 0.55, 0.38, 1); rmp.color_ramp.elements[1].color = (0.32, 0.25, 0.62, 1); bg.inputs[1].default_value = 1.0
    hitpalm, redlamp = build(); build_store()
    P = Char("pro", (0.62, 0.64, 0.68), (0.06, 0.06, 0.08), (0.08, 0.08, 0.1), "pro")
    N = Char("noob", (1.0, 0.78, 0.05), (0.1, 0.45, 1.0), (0.2, 0.72, 0.25), "noob")
    sup, _ = car("super", (1.0, 0.25, 0.6))
    cops = [car(f"cop{i}", (0.04, 0.04, 0.05), True) for i in range(4)]
    bk = bike(); bk.location = NOOBBIKE; bk.rotation_euler = (0, 0, 0)
    ic = empty("icecream"); cone("icc", 0.11, 0.32, (0, 0, -0.16), mat("cone", (0.85, 0.6, 0.3), 0.7), ic, (R(180), 0, 0)); sph("ics", (0, 0, 0.05), (0.15, 0.15, 0.14), mat("scoop", (1, 0.55, 0.75), 0.5), ic, 12)
    banana = empty("banana"); bpy.ops.mesh.primitive_torus_add(major_radius=0.3, minor_radius=0.08, location=(0, 0, 0)); bn = bpy.context.object; bn.data.materials.append(mat("ban", (1, 0.85, 0.15), 0.5)); bn.parent = banana; bn.scale = (1, 1, 1.0); bn.rotation_euler = (R(90), 0, 0)
    H, rotor, hsp, hsl = heli()
    CA, carms, phone = npc_cashier(); CA.location = ST+Vector((3.0, 2.9, 0)); CA.rotation_euler = (0, 0, 0)
    smoke = [sph("smk", (0, 0, 0), (0.5, 0.5, 0.5), mat("smoke", (0.6, 0.6, 0.62), 0.9), None, 10) for _ in range(6)]
    coco = sph("fallco", (0, 0, 0), (0.24, 0.24, 0.26), bpy.data.materials["coco"], None, 12)
    dizzy = [cube("diz", (0.14, 0.14, 0.14), (0, 0, 0), emis("dizm", (1, 0.9, 0.2), 4.0), None, (R(45), R(45), 0)) for _ in range(4)]
    floatie = None; bpy.ops.mesh.primitive_torus_add(major_radius=0.55, minor_radius=0.2, location=(0, 0, 0)); floatie = bpy.context.object; floatie.data.materials.append(mat("floatie", (1, 0.9, 0.1), 0.4))
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24

    # the getaway path of the pro's car (time -> position): palm -> lane -> past the noob -> ramp -> flight -> pool
    T_GO2 = STARS+0.3; T_PASS = RED+0.9; T_RAMP = RAMP+0.2
    def carpath(tt):
        if tt < T_GO2: return PALM1+Vector((-1.4, 0.6, 0)), 10.0, 0.0
        if tt < T_GO2+0.6: u = (tt-T_GO2)/0.6; p = (PALM1+Vector((-1.4, 0.6, 0))).lerp(Vector((16, LANE, 0)), ease(u)); return p, 10.0*(1-u), 0.0
        if tt < T_PASS: u = (tt-T_GO2-0.6)/(T_PASS-T_GO2-0.6); return Vector((lerp(16, NOOBBIKE.x, u), LANE, 0)), 0.0, 0.0
        if tt < T_RAMP: u = (tt-T_PASS)/(T_RAMP-T_PASS); return Vector((lerp(NOOBBIKE.x, RAMPX+5, u), LANE, 1.7*clamp((lerp(NOOBBIKE.x, RAMPX+5, u)-RAMPX+1)/6))), 0.0, -16*clamp((lerp(NOOBBIKE.x, RAMPX+5, u)-RAMPX+1)/6)
        if tt < SPLASH: u = (tt-T_RAMP)/(SPLASH-T_RAMP); a = Vector((RAMPX+5, LANE, 1.7)); b = POOL+Vector((0, 0, WATER_Z-0.5)); p = a.lerp(b, u); p.z = lerp(a.z, b.z, u)+6.5*math.sin(math.pi*u); return p, yaw_to(a, b)+90, lerp(-16, 35, u)
        k = tt-SPLASH; return POOL+Vector((0, 0, WATER_Z-0.75-0.08*math.sin(k*3))), yaw_to(Vector((RAMPX+5, LANE, 0)), POOL)+90, 8.0
    def coppath(i, tt):
        d = 0.55*(i+1); p, yaw, pitch = carpath(min(tt-d, T_RAMP-0.15))
        if tt-d < T_GO2+0.6: p = Vector((lerp(-30, 16, clamp((tt-d-STARS)/1.8)), LANE+(1.8 if i % 2 else 0), 0)); yaw = 0
        if tt-d >= T_RAMP-0.15: p = Vector((RAMPX-6-i*5.5, LANE+(2.2 if i % 2 else -0.6), 0)); yaw = 0 if i % 2 else 12
        else: p = p+Vector((0, 1.8 if i % 2 else 0, 0)); pitch = 0
        return p, yaw, 0
    def frame(t):
        tt = t if t >= COLD else RED+0.25+0.55*t; hook = t < COLD
        # ---- supercar ----
        if tt < GO+0.2: cp, cy, cpitch = CAR0, 0.0, 0.0
        elif tt < CRASH: u = ramp(tt, GO+0.2, CRASH); cp = CAR0.lerp(PALM1+Vector((-1.4, 0.6, 0)), u**2); cy = lerp(0, -28, u); cpitch = 0
        elif tt < STARS+0.3: k = tt-CRASH; cp = PALM1+Vector((-1.4-0.3*math.exp(-k*6)*math.sin(k*20), 0.6, 0)); cy = -28+lerp(0, 38, ramp(tt, STARS, STARS+0.3)); cpitch = 4*math.exp(-k*5)*math.sin(k*25)
        else: cp, cy, cpitch = carpath(tt)
        sup.location = cp; sup.rotation_euler = (0, R(cpitch), R(cy)); bpy.context.view_layer.update()
        crunched = tt >= CRASH; sup.children[1].scale = (1.4*(0.45 if crunched else 1), 1.9, 0.4) if False else sup.children[1].scale
        for k, sm in enumerate(smoke):
            on = crunched and tt < SPLASH; sm.hide_render = not on
            if on: ph_ = (tt*0.8+k/6) % 1; sm.location = sup.matrix_world @ Vector((2.0 if tt < STARS+0.3 else -2.6-ph_*2.5, 0, 1.0))+Vector((0.3*math.sin(k), 0, ph_*(2.2 if tt < STARS+0.3 else 0.8))); s_ = 0.12+ph_*0.45; sm.scale = (s_, s_, s_)
        # ---- cops + heli ----
        for i, (cr, lb) in enumerate(cops):
            on = tt >= STARS-0.2; set_vis(every(cr), on)
            if on: p, yw, _ = coppath(i, tt); cr.location = p; cr.rotation_euler = (0, 0, R(yw))
            blink = int(tt*8+i) % 2 == 0
            lb[0].data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 12.0 if blink else 0.5
            lb[1].data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.5 if blink else 12.0
        hon = tt >= STARS+0.5; set_vis(every(H), hon); hsl.energy = 60000 if hon else 0
        if hon:
            tgt_h = sup.location+Vector((-9, 6, 15)) if tt < SPLASH else POOL+Vector((-6, 8, 14)); H.location = tgt_h+Vector((0, 0, wob(tt, 1.3, 0.4))); H.rotation_euler = (R(8), R(-6), R(0)); rotor.rotation_euler = (0, 0, tt*40)
            d_ = (sup.location-hsp.matrix_world.translation).normalized(); hsp.rotation_euler = (H.matrix_world.to_3x3().inverted() @ (-d_)).to_track_quat("Z", "Y").to_euler() if False else (-d_).to_track_quat("Z", "Y").to_euler(); hsp.parent = None; hsp.location = H.location+Vector((0, 0, -1))
        # ---- PRO ----
        seat = sup.matrix_world @ Vector((-0.4, 0.42, 0.2))
        hipz = 0
        if tt < GO:  # bragging next to the car
            P.pose(tuple(PROSTAND), yaw_to(PROSTAND, Vector((1.3, -11.8, 0)))-20, armL=(-30, 0, -20), armR=(-110+wob(tt, 5, 10), 0, 30) if tt > T[1]+0.6 else (-20, 0, 10)); P.set_expr("smug")
        elif tt < GO+0.2: P.pose(tuple(PROSTAND.lerp(seat, ramp(tt, GO, GO+0.2))), 90); P.set_expr("happy")
        elif tt < STORE:  # in the car -> crash -> dazed
            yawc = math.degrees(sup.rotation_euler.z)+90; ex = "happy" if tt < CRASH else ("shock" if tt < CRASH+0.4 else "sad")
            P.pose((seat.x, seat.y, 0), yawc, armL=(-80, 0, -10), armR=(-80, 0, 10), legL=-85, legR=-85, head=((0, R(wob(tt, 6, 12)), 0) if tt >= CRASH+0.4 else (0, 0, 0))); P.root.location.z = seat.z-0.75; P.set_expr(ex)
        elif tt < STARS+0.15:  # inside the store
            u = ramp(tt, STORE, STORE+0.9); pos = (ST+Vector((-1.0, -5.2, 0))).lerp(ST+Vector((2.4, 0.2, 0)), ease(u)); s_ = tt*10*(u < 1)
            rob = T[3] <= tt < T[4]+D[4]
            P.pose(tuple(pos), yaw_to(pos, ST+Vector((3.0, 2.9, 0))) if u >= 1 else yaw_to(ST+Vector((-1.0, -5.2, 0)), ST+Vector((2.4, 0.2, 0))), armL=(30*math.sin(s_), 0, -8), armR=(-160 if rob else -30*math.sin(s_), 0, 10), legL=30*math.sin(s_), legR=-30*math.sin(s_)); P.set_expr("angry" if T[3] <= tt < T[4] else ("shock" if tt >= T[4]+0.6*D[4] else "smug"))
        elif tt < SPLASH+0.05:  # driving the wreck, screaming
            yawc = math.degrees(sup.rotation_euler.z)+90
            P.pose((seat.x, seat.y, 0), yawc, armL=(-80, 0, -10), armR=(-150+wob(tt, 10, 20), 0, 25) if T[5] <= tt < T[5]+D[5] else (-80, 0, 10), legL=-85, legR=-85); P.root.location = seat-Vector((0, 0, 0.75)); P.root.rotation_euler = (0, R(math.degrees(sup.rotation_euler.y)), R(yawc)); P.set_expr("happy" if tt < RAMP else "shock")
        else:  # floating in the pool
            k = tt-SPLASH; pp = POOL+Vector((-1.6, -1.2, 0))
            P.pose(tuple(pp), yaw_to(pp, Vector((POOL.x-6, POOL.y-12, 0))), armL=(-60, 0, -40), armR=(-60, 0, 40)); P.root.location.z = WATER_Z-1.85+0.05*math.sin(k*3); P.set_expr("sad" if tt < T[8] else "shock")
            P.head.rotation_euler = (0, R(wob(tt, 3, 8)), 0)
        # ---- NOOB (bike at the red light, ice cream) ----
        if tt < SPLASH+0.4: bpos = NOOBBIKE
        else: u = ramp(tt, T[8]-1.4, T[8]-0.2); bpos = (POOL+Vector((-10.2, 6.6, DECK_Z))).lerp(POOL+Vector((-5.6, 5.6, DECK_Z)), ease(u)) if True else bpos
        bk.location = bpos; bk.rotation_euler = (0, 0, 0 if tt < SPLASH+0.4 else R(-30))
        nyaw = yaw_to(bpos, Vector((NOOBBIKE.x+5.2, -7.3, 0))) if tt < SPLASH else math.degrees(bk.rotation_euler.z)+90
        if tt < SPLASH: bk.rotation_euler = (0, 0, R(nyaw-90))
        N.pose((bpos.x-0.25*math.cos(bk.rotation_euler.z), bpos.y-0.25*math.sin(bk.rotation_euler.z), 0), nyaw,
               armL=(-75, 0, 8), armR=(-95, 0, -25), legL=-70, legR=-60)
        N.root.location.z = bpos.z+0.42; set_vis(every(N.root)+every(bk), not (SPLASH+0.4 <= tt < T[8]-1.4)); N.set_expr("happy" if tt < RED else ("lock" if tt < T[8] else "smug"))
        f = min(int(t*FPS), len(AMP["noob"])-1); N.mouth(AMP["noob"][f], (t % 3.2) < 0.08); P.mouth(AMP["pro"][f])
        # cashier: bored, filming
        film = tt >= T[4]-0.3; carms[1].rotation_euler = (R(-95 if film else -10), 0, R(25)); carms[-1].rotation_euler = (R(-10), 0, R(-8))
        bpy.context.view_layer.update()
        ic.matrix_world = N.hand["R"].matrix_world.copy(); ic.scale = (1, 1, 1); ic.location = ic.location+Vector((0, 0, 0.2))
        banana.matrix_world = P.hand["R"].matrix_world.copy(); banana.scale = (1, 1, 1); set_vis(every(banana), STORE <= tt < STARS+0.15)
        phone.matrix_world = carms[1].matrix_world @ Euler((0, 0, 0)).to_matrix().to_4x4(); phone.location = carms[1].matrix_world @ Vector((0, -0.25, -0.95)); phone.rotation_euler = (0, 0, 0)
        # coconut bonk + dizzy stars
        ph = P.head.matrix_world.translation
        cf = ramp(tt, CRASH+0.2, CRASH+0.55); coco.hide_render = not (CRASH+0.1 <= tt < STORE)
        coco.location = (PALM1+Vector((0, 0, 7.2))).lerp(ph+Vector((0, 0, 0.45)), cf**2) if cf < 1 else ph+Vector((0.6, -0.3, -0.6))
        for k, dz in enumerate(dizzy):
            on = CRASH+0.55 <= tt < STORE or (SPLASH+0.3 <= tt); dz.hide_render = not on; a_ = tt*6+k*1.57; dz.location = ph+Vector((0.45*math.cos(a_), 0.45*math.sin(a_), 0.5))
        floatie.hide_render = tt < SPLASH+0.2; floatie.location = ph+Vector((0, 0, -0.75)) if tt >= SPLASH else (0, 0, -50)
        redlamp.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 6.0
        bpy.context.view_layer.update()
        # ---- CAMERA ----
        ph = P.head.matrix_world.translation; nh = N.head.matrix_world.translation; cpw = sup.location
        def push(a, b, u): return Vector(a).lerp(Vector(b), ease(u))
        if hook:  # noob at the red light, the chase blasting past
            u = t/COLD; loc = push((NOOBBIKE.x+5.4, -7.4, 1.5), (NOOBBIKE.x+4.9, -7.1, 1.5), u); tgt = Vector((NOOBBIKE.x-2.5, -2.4, 2.0)); lens = 19
        elif t < GO+0.25:  # pro + supercar, Vice City strip at sunset
            u = ramp(t, COLD, GO); loc = push((1.6, -12.4, 2.4), (1.0, -11.2, 2.3), u); tgt = Vector((-0.7, -4.0, 1.8)); lens = 22
        elif t < CRASH+0.55:  # wide: floors it straight into the palm
            u = ramp(t, GO+0.25, CRASH+0.55); loc = push((0.8, -15.0, 2.6), (1.6, -14.4, 2.5), u); tgt = Vector((7.6, -4.6, 1.6)); lens = 21
        elif t < STORE:  # wrecked + coconut + dizzy
            u = ramp(t, CRASH+0.55, STORE); loc = push((PALM1.x-6.4, -10.6, 3.6), (PALM1.x-5.8, -9.8, 3.5), u); tgt = ph+Vector((0.4, 0, -0.6)); lens = 22
        elif t < T[4]-0.05:  # store wide: banana robbery
            u = ramp(t, STORE, T[4]); loc = push((ST.x+5.8, ST.y-3.9, 2.7), (ST.x+5.4, ST.y-3.4, 2.6), u); tgt = ST+Vector((2.6, 1.4, 1.9)); lens = 20
        elif t < STARS-0.05:  # cashier filming, bored
            u = ramp(t, T[4], STARS); loc = push((ST.x+7.4, ST.y-0.4, 3.0), (ST.x+6.9, ST.y+0.0, 3.0), u); tgt = ST+Vector((3.0, 2.9, 2.2)); lens = 24
        elif t < RED-0.05:  # driving the wreck, cops + heli behind
            loc = cpw+Vector((6.6, 3.4, 2.1)); tgt = cpw+Vector((-2.4, -0.4, 1.3)); lens = 20
        elif t < RAMP-0.05:  # red light: the noob, the chase passes
            u = ramp(t, RED, RAMP); loc = push((NOOBBIKE.x+5.4, -7.4, 1.5), (NOOBBIKE.x+4.9, -7.1, 1.5), u); tgt = Vector((NOOBBIKE.x-2.5, -2.4, 2.0)); lens = 19
        elif t < SPLASH+0.7:  # wide: off the ramp, into the pool
            loc = POOL+Vector((6.0, -7.2, 3.2)); tgt = Vector((104.0, -5.5, 4.5)); lens = 18
        elif t < T[8]-0.05:  # dazed in the pool with a floatie
            u = ramp(t, SPLASH+0.7, T[8]); loc = push(tuple(POOL+Vector((1.6, -6.6, 2.6))), tuple(POOL+Vector((1.2, -5.8, 2.5))), u); tgt = ph+Vector((0, 0, -0.3)); lens = 26
        else:  # the noob rolls up on his bike
            u = ramp(t, T[8], END); loc = push(tuple(POOL+Vector((-1.0, -2.0, 3.2))), tuple(POOL+Vector((-1.6, -1.2, 3.1))), u); tgt = POOL+Vector((-4.8, 4.6, 2.6)); lens = 22
        for t0, a0 in ((CRASH, .2), (STARS, .08), (SPLASH, .2)):
            if t0 <= t < t0+0.5 and not hook: a_ = a0*(1-(t-t0)/0.5)**2; loc = loc+Vector((math.sin(t*97)*a_, math.sin(t*71)*a_, math.sin(t*83)*a_))
        cam.location = loc; cam.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = lens
        bpy.context.view_layer.update()
        pts = {"pro": ph+Vector((0, 0, 0.55)), "noob": nh+Vector((0, 0, 0.55)), "car": cpw+Vector((0, 0, 2.2)), "cashier": CA.location+Vector((0, 0, 3.0))}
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
