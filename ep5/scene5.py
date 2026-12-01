"""NOOB W Ep5 — Brookhaven bank robbery: the pro's 3-week heist vs the noob's first day as a cop. python3 scene5.py stills t1,t2 | frames a b"""
import bpy, math, sys, os, json, random
from mathutils import Vector, Euler
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from base import *
from world import text3d
TL = json.load(open(os.path.join(HERE, "timeline.json"))); L = {int(k): v for k, v in TL["lines"].items()}; D = {int(k): v for k, v in TL["dur"].items()}; EV = TL["ev"]; END = TL["end"]
AMP = json.load(open(os.path.join(HERE, "amp.json")))
COLD, BOOM, CRASH, CUFF = EV["cold_end"], EV["boom"], EV["crash"], EV["cuff"]
T = [L[i] for i in range(0, 11)]
R = math.radians
VAULT = Vector((0, 9.8, 0)); DESK = Vector((-3.5, 3.0, 0)); PROHIT = Vector((0.6, 1.2, 0)); CAR0 = Vector((14, -10.5, 0)); CARHIT = Vector((0.6, -0.6, 0))
def wob(t, f, a, ph=0): return a*math.sin(t*f+ph)
def cube(name, size, loc, m, parent=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.name = name; o.scale = size; o.data.materials.append(m)
    if parent: o.parent = parent
    return o

def build_bank():
    random.seed(7)
    bpy.ops.mesh.primitive_plane_add(size=300, location=(0, 0, 0)); g = bpy.context.object; g.data.materials.append(ground_mat("grass", (0.25, 0.6, 0.22), (0.27, 0.64, 0.24), 0.3))
    cube("road", (60, 8, 0.04), (0, -10.5, 0.02), mat("asph", (0.18, 0.18, 0.2), 0.8)); cube("walk", (60, 3, 0.1), (0, -5.5, 0.05), mat("walk", (0.7, 0.7, 0.68), 0.8))
    for x in range(-28, 30, 4): cube("dash", (2, 0.2, 0.01), (x, -10.5, 0.045), mat("dash", (0.95, 0.9, 0.5), 0.6))
    wood = mat("floor", (0.82, 0.7, 0.55), 0.6); wall = mat("bwall", (0.93, 0.92, 0.9), 0.7); green = mat("bgreen", (0.2, 0.48, 0.25), 0.6); black = mat("bblack", (0.05, 0.05, 0.06), 0.4)
    cube("bfloor", (16, 14, 0.12), (0, 3, 0.06), wood); cube("ceil", (16, 14, 0.2), (0, 3, 5.1), wall)
    for x in (-8, 8): cube("side", (0.3, 14, 5.2), (x, 3, 2.6), wall); cube("sidegreen", (0.32, 14, 1.4), (x, 3, 0.8), green)
    cube("back", (16, 0.3, 5.2), (-4.8, 10, 2.6), wall).scale = (6.4, 0.3, 5.2); cube("back2", (6.4, 0.3, 5.2), (4.8, 10, 2.6), wall)
    cube("backtop", (3.2, 0.3, 1.6), (0, 10, 4.3), wall)
    cube("bgreenb", (16, 0.32, 1.4), (0, 9.95, 0.8), green).scale = (16, 0.32, 1.4)
    # glass front with black frames (y = -4)
    glass = mat("glass", (0.7, 0.85, 0.95), 0.05); glass.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.18
    panes = []
    for i, x in enumerate((-6, -2, 2, 6)):
        p = cube("pane", (3.9, 0.06, 4.6), (x, -4, 2.4), glass); panes.append(p)
    for x in (-8, -4, 0, 4, 8): cube("mull", (0.18, 0.2, 5.0), (x, -4, 2.5), black)
    cube("mullt", (16.2, 0.22, 0.25), (0, -4, 4.95), black); cube("mullb", (16.2, 0.22, 0.25), (0, -4, 0.15), black)
    # signs, desk, monitors, ATM, plants, ceiling lights
    for p, rot in (((0, 9.83, 3.3), (R(90), 0, math.pi)), ((-7.83, 3, 3.3), (R(90), 0, -math.pi/2))):
        bg = cube("signbg", (5.2, 0.05, 1.0) if rot[2] == math.pi else (0.05, 5.2, 1.0), p, mat("signw", (0.97, 0.97, 0.97), 0.4))
        text3d("BROOKHAVEN BANK", (p[0]+(0.06 if rot[2] != math.pi else 0), p[1]-(0.06 if rot[2] == math.pi else 0), p[2]), 0.55, mat("signg", (0.12, 0.45, 0.2), 0.4), rot=rot, extrude=0.01)
    cube("ext_sign", (8, 0.3, 1.2), (0, -4.25, 5.8), mat("signw2", (0.97, 0.97, 0.97), 0.4, 0.4)); text3d("BROOKHAVEN BANK", (0, -4.45, 5.8), 0.85, mat("signg2", (0.12, 0.45, 0.2), 0.4), rot=(R(90), 0, 0), extrude=0.02)
    cube("roof", (17, 15, 0.6), (0, 3, 5.5), mat("roofb", (0.25, 0.26, 0.28), 0.6))
    cube("desk", (5, 1.2, 1.1), (DESK.x, DESK.y, 0.55), black); cube("desktop", (5.2, 1.3, 0.08), (DESK.x, DESK.y, 1.12), mat("desktop", (0.92, 0.92, 0.9), 0.4))
    for x in (-1.2, 0.8):
        cube("mon", (0.9, 0.06, 0.6), (DESK.x+x, DESK.y+0.3, 1.55), black); cube("monstand", (0.08, 0.08, 0.3), (DESK.x+x, DESK.y+0.33, 1.25), black)
    cube("atm", (1.0, 0.8, 2.2), (6.8, -2.8, 1.1), mat("atm", (0.55, 0.57, 0.6), 0.4)); cube("atmscr", (0.6, 0.05, 0.45), (6.8, -3.22, 1.6), mat("atms", (0.2, 0.8, 0.3), 0.2, 2.0))
    leaf = mat("plant", (0.12, 0.38, 0.15), 0.8); pot = mat("pot", (0.12, 0.12, 0.13), 0.5)
    for x, y in ((-7, 9), (7, 9), (-7, -3), (3.5, 8.6)):
        cube("pot", (0.7, 0.7, 0.8), (x, y, 0.4), pot); sph("plantl", (x, y, 1.6), (0.7, 0.7, 0.9), leaf)
    for y in (0, 4, 8): cube("lightstrip", (12, 0.15, 0.05), (0, y, 4.98), mat("strip", (1, 1, 1), 0.2, 6.0))
    for (x, y) in ((-4, 2), (4, 2), (0, 7), (0, -2)):
        l = bpy.data.lights.new("in", "POINT"); l.energy = 260; l.shadow_soft_size = 1.0; o = bpy.data.objects.new("in", l); bpy.context.scene.collection.objects.link(o); o.location = (x, y, 4.4)
    # vault corridor with red lasers + money bags
    cube("vfloor", (3.4, 9, 0.1), (0, 14.5, 0.05), mat("vfl", (0.85, 0.85, 0.87), 0.4))
    for x in (-1.7, 1.7): cube("vwall", (0.2, 9, 4), (x, 14.5, 2), wall)
    cube("vceil", (3.4, 9, 0.2), (0, 14.5, 4.0), wall); cube("vend", (3.4, 0.2, 4), (0, 19, 2), wall)
    laser = mat("laser", (1.0, 0.05, 0.05), 0.2, 8.0)
    for k in range(5): cube("laser", (3.3, 0.03, 0.03), (0, 12+1.4*k, 0.6+0.7*(k % 3)), laser).rotation_euler = (0, R(12*(-1)**k), 0)
    l = bpy.data.lights.new("vl", "POINT"); l.energy = 120; l.color = (1, 0.5, 0.5); o = bpy.data.objects.new("vl", l); bpy.context.scene.collection.objects.link(o); o.location = (0, 15, 3.4)
    bags = []
    bagm = mat("bag", (0.06, 0.06, 0.07), 0.6); cash = mat("cashw", (0.92, 0.95, 0.88), 0.6)
    for i, (x, y) in enumerate(((-0.8, 11.4), (0.6, 11.6), (-0.2, 12.4), (0.9, 13.2), (-0.9, 13.6))):
        b = rbox(f"mbag{i}", (0.8, 0.5, 0.45), (x, y, 0.3), bagm, 0.18); c_ = rbox(f"mcash{i}", (0.5, 0.3, 0.12), (0, 0, 0.26), cash, 0.03, b); bags.append(b)
    # vault door (big round steel door)
    steel = mat("vsteel", (0.6, 0.62, 0.65), 0.25); steel.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 1.0
    bpy.ops.mesh.primitive_cylinder_add(radius=1.55, depth=0.45, vertices=48, location=(0, 9.85, 1.75), rotation=(R(90), 0, 0)); door = bpy.context.object; door.name = "vdoor"; door.data.materials.append(steel)
    for k in range(4):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.08, depth=1.6, location=(0, 0, 0)); sp = bpy.context.object; sp.data.materials.append(steel); sp.parent = door; sp.location = (0, 0, -0.3); sp.rotation_euler = (0, R(90), R(45*k))
    bpy.ops.mesh.primitive_torus_add(major_radius=1.7, minor_radius=0.14, location=(0, 9.82, 1.75), rotation=(R(90), 0, 0)); bpy.context.object.data.materials.append(steel)
    # street dressing
    for x in (-12, 12):
        cube("tree", (0.5, 0.5, 3), (x, -6.5, 1.5), mat("trk", (0.38, 0.25, 0.15), 0.8)); sph("treel", (x, -6.5, 3.8), (1.8, 1.8, 1.6), leaf)
    return panes, door, bags

def police_suv():
    root = empty("suv"); blue = mat("suvb", (0.08, 0.14, 0.42), 0.35); white = mat("suvw", (0.95, 0.95, 0.96), 0.35); blk = mat("suvk", (0.04, 0.04, 0.05), 0.5); win = mat("suvg", (0.6, 0.75, 0.85), 0.1); win.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.2
    rbox("body", (2.2, 4.4, 1.1), (0, 0, 1.0), white, 0.2, root); rbox("lower", (2.25, 4.45, 0.45), (0, 0, 0.62), blue, 0.12, root)
    rbox("cab", (2.0, 2.6, 0.9), (0, 0.4, 1.95), blue, 0.2, root); rbox("ws", (1.8, 0.05, 0.7), (0, -0.92, 1.95), win, 0.03, root).rotation_euler = (R(-20), 0, 0)
    for s in (-1, 1): rbox("sw", (0.05, 2.2, 0.6), (s*1.01, 0.4, 2.0), win, 0.02, root)
    rbox("hood", (2.1, 1.5, 0.12), (0, -1.5, 1.6), blue, 0.05, root); rbox("bump", (2.3, 0.3, 0.4), (0, -2.25, 0.7), blk, 0.08, root)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.32, depth=0.06, location=(0, 0, 0)); sh = bpy.context.object; sh.data.materials.append(white); sh.parent = root; sh.location = (1.14, 0, 1.15); sh.rotation_euler = (0, R(90), 0)
    rbox("shieldi", (0.04, 0.3, 0.35), (1.17, 0, 1.15), blue, 0.05, root)
    for s in (-1, 1):
        for y in (-1.4, 1.4):
            bpy.ops.mesh.primitive_cylinder_add(radius=0.48, depth=0.4, location=(0, 0, 0)); w = bpy.context.object; w.data.materials.append(blk); w.parent = root; w.location = (s*1.05, y, 0.48); w.rotation_euler = (0, R(90), 0)
    red = mat("lbr", (1, 0.05, 0.05), 0.2, 8.0); blu = mat("lbb", (0.1, 0.3, 1.0), 0.2, 8.0)
    lr = rbox("lbar_r", (0.7, 0.35, 0.2), (-0.4, 0.3, 2.5), red, 0.05, root); lb = rbox("lbar_b", (0.7, 0.35, 0.2), (0.4, 0.3, 2.5), blu, 0.05, root)
    for s in (-1, 1): rbox("head", (0.4, 0.05, 0.2), (s*0.75, -2.23, 1.1), mat("hl", (1, 1, 0.9), 0.1, 5.0), 0.03, root)
    return root, lr, lb

def story_time(t):
    if t < COLD: return CRASH+0.05+0.55*(t/COLD)   # hook: slow-mo crash through the glass
    return t

def main():
    from bpy_extras.object_utils import world_to_camera_view
    mode = ARGS[0]; sc = setup(50 if mode == "stills" else 100)
    s = bpy.data.objects["sun"]; s.data.energy = 3.6; s.rotation_euler = (R(50), R(5), R(30))
    panes, door, bags = build_bank()
    P = Char("pro", (0.62, 0.64, 0.68), (0.06, 0.06, 0.08), (0.08, 0.08, 0.1), "pro")
    N = Char("noob", (1.0, 0.78, 0.05), (0.1, 0.16, 0.38), (0.1, 0.14, 0.32), "noob")   # police uniform
    navy = mat("cap", (0.08, 0.1, 0.25), 0.5); rbox("cap", (0.82, 0.76, 0.22), (0, 0.02, 0.42), navy, 0.08, N.head); rbox("visor", (0.7, 0.35, 0.06), (0, -0.4, 0.34), mat("visor", (0.03, 0.03, 0.04), 0.3), 0.03, N.head)
    rbox("badge", (0.18, 0.04, 0.22), (0.28, -0.27, 0.3), mat("badge", (1, 0.8, 0.2), 0.2, 0.5), 0.04, N.torso)
    mask = rbox("mask", (0.84, 0.74, 0.3), (0, 0, 0.36), mat("beanie", (0.05, 0.05, 0.06), 0.8), 0.12, P.head)
    card = rbox("keycard", (0.28, 0.04, 0.18), (0, 0, 0), mat("kc", (0.15, 0.85, 0.3), 0.3, 1.0), 0.02)
    pack = rbox("backpack", (0.7, 0.4, 0.75), (0, 0, 0), mat("bpk", (0.12, 0.12, 0.14), 0.6), 0.12); rbox("bomb", (0.35, 0.08, 0.2), (0, -0.22, 0.1), mat("bombscr", (1, 0.15, 0.1), 0.2, 4.0), 0.02, pack)
    held = rbox("heldbag", (0.8, 0.5, 0.45), (0, 0, 0), bpy.data.materials["bag"], 0.18); rbox("heldcash", (0.5, 0.3, 0.12), (0, 0, 0.26), bpy.data.materials["cashw"], 0.03, held)
    cuffs = [sph(f"cuff{i}", (0, 0, 0), (0.14, 0.14, 0.04), mat("cuffm", (0.85, 0.86, 0.9), 0.15), None, 12) for i in range(2)]
    suv, lr, lb = police_suv()
    shards = [cube(f"shard{i}", (0.25, 0.04, 0.35), (0, 0, 0), bpy.data.materials["glass"]) for i in range(16)]
    bills = [cube(f"bill{i}", (0.28, 0.13, 0.01), (0, 0, 0), mat("bill", (0.55, 0.85, 0.45), 0.6)) for i in range(18)]
    smoke = [sph(f"smk{i}", (0, 0, 0), (0.6, 0.6, 0.6), mat(f"smk{i}", (0.45, 0.45, 0.47), 0.95), None, 10) for i in range(10)]
    fl = bpy.data.lights.new("flash", "POINT"); fl.color = (1, 0.7, 0.4); flash = bpy.data.objects.new("flash", fl); sc.collection.objects.link(flash); flash.location = VAULT+Vector((0, -1.5, 1.6))
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24
    random.seed(11); SH = [(Vector((random.uniform(-3, 3), random.uniform(1, 5), random.uniform(1, 4))), random.uniform(0, 6)) for _ in shards]
    BL = [(Vector((random.uniform(-2.5, 2.5), random.uniform(-2.5, 2.5), random.uniform(2, 5))), random.uniform(0, 6)) for _ in bills]
    def frame(t):
        tt = story_time(t)
        # ---- PRO ----
        if tt < T[3]-0.2:  # walks to the vault with the green keycard, dramatic
            u = ramp(tt, T[1], T[3]-0.4); pos = (DESK+Vector((2.0, -1.0, 0))).lerp(VAULT+Vector((0, -1.6, 0)), ease(u)); s_ = tt*7*(0 < u < 1)
            P.pose(tuple(pos), 180 if u > 0.05 else 30, armL=(-15, 0, -8), armR=(-100 if tt < T[2] else -15, 0, 10), legL=30*math.sin(s_), legR=-30*math.sin(s_), lean=-4); P.set_expr("smug")
        elif tt < BOOM+0.05:  # kneels, places the bomb backpack, countdown
            P.pose(tuple(VAULT+Vector((0, -1.6, 0))), 180, armL=(-70, 0, -10), armR=(-70, 0, 10), legL=-70, legR=0, bob=-0.45, lean=20); P.set_expr("lock")
        elif tt < T[5]-0.2:  # blown back by the blast, then cheering with a money bag
            k = tt-BOOM; fly = eout(min(1, k*2.5)); pos = (VAULT+Vector((0, -1.6, 0))).lerp(PROHIT+Vector((0, 1.2, 0)), fly)
            cheer = tt > T[4]-0.2; P.pose(tuple(pos), 180 if not cheer else 0, armL=(-170 if cheer else -90+wob(k, 14, 40), 0, -15), armR=(-170 if cheer else -90+wob(k, 15, 40), 0, 15),
                                           bob=0.5*math.sin(min(math.pi, k*3))*(k < 1.05)+(0.15*abs(math.sin(k*10)) if cheer else 0), lean=-25*(1-fly)); P.set_expr("happy" if cheer else "shock")
        elif tt < CRASH:  # strutting toward the exit with the bag
            k = tt-T[5]; pos = (PROHIT+Vector((0, 1.2, 0))).lerp(PROHIT, ramp(tt, T[5]-0.2, CRASH)); s_ = k*8
            P.pose(tuple(pos), 0, armL=(-170, 0, -10), armR=(-20, 0, 10), legL=30*math.sin(s_), legR=-30*math.sin(s_), head=(0, 0, 0)); P.set_expr("smug")
        else:  # pinned flat under the SUV bumper, then cuffed
            k = tt-CRASH; sq = 1-0.35*math.exp(-k*3)
            P.pose(tuple(PROHIT+Vector((0, 0.6, 0))), 0, armL=(-150+wob(k, 12, 25)*(tt < CUFF), 0, -50), armR=(-150+wob(k, 13, 25)*(tt < CUFF), 0, 50), legL=wob(k, 10, 25)*(tt < CUFF), legR=-wob(k, 10, 25)*(tt < CUFF),
                   sq=sq, head=(-20, 0, wob(k, 6, 12)))
            P.root.location.z = -0.9; P.body.rotation_euler = (R(-90), 0, 0); P.body.location = Vector((0, 0, 1.2))-Euler((R(-90), 0, 0)).to_matrix() @ Vector((0, 0, 1.2))
            P.set_expr("shock" if k < 1.0 else ("angry" if tt < T[10] else "sad"))
        # ---- NOOB ----
        if tt < CRASH+0.6:  # outside: picks the police job, then (hidden) driving
            N.pose((CAR0.x-2.2, CAR0.y+1.0, 0), 90+40*math.sin(tt*2)*(tt < T[2]), armL=(-150 if T[2] <= tt < T[2]+D[2] else -10, 0, -20), armR=(-150 if T[2] <= tt < T[2]+D[2] else -10, 0, 20),
                   bob=0.2*abs(math.sin(tt*9))*(T[2] <= tt < T[2]+D[2])); N.set_expr("happy")
            drive = tt >= T[5]-0.6
            if drive:
                bpy.context.view_layer.update(); seat = suv.matrix_world @ Vector((-0.45, 0.35, 0.35))
                N.pose(tuple(seat), math.degrees(suv.rotation_euler.z), armL=(-80+wob(tt, 18, 15), 0, 0), armR=(-80-wob(tt, 18, 15), 0, 0), legL=-90, legR=-90, head=(0, 0, wob(tt, 9, 25)))
                N.set_expr("shock")
        else:
            for o in [N.root]+list(N.root.children_recursive): o.hide_render = False
            N.set_expr("happy")
            k = tt-CRASH-0.6; pos = (CARHIT+Vector((2.2, -1.0, 0))).lerp(PROHIT+Vector((1.6, 1.4, 0)), ease(ramp(tt, CRASH+0.6, CUFF-0.1)))
            N.pose(tuple(pos), 220, armL=(-90 if CUFF-0.2 < tt < CUFF+0.6 else -10, 0, -10), armR=(-90 if CUFF-0.2 < tt < CUFF+0.6 else -10, 0, 10), head=(0, 0, 0))
            N.set_expr("smug" if tt >= T[10]-0.2 else ("lock" if T[9] <= tt < T[10]-0.2 else "happy"))
        f = min(int(t*FPS), len(AMP["noob"])-1); N.mouth(AMP["noob"][f], (t % 3.1) < 0.08); P.mouth(AMP["pro"][f])
        bpy.context.view_layer.update()
        hp = (P.hand["L"].matrix_world.translation+P.hand["R"].matrix_world.translation)/2
        card.hide_render = not (T[1] <= tt < T[3]-0.2); card.location = P.hand["R"].matrix_world.translation+Vector((0, -0.1, 0.05)); card.rotation_euler = (0, 0, R(20*math.sin(tt*3)))
        pv = T[3]-0.4 <= tt < BOOM
        for o in [pack]+list(pack.children): o.hide_render = not pv
        pack.location = VAULT+Vector((0.4, -0.7, 0.4)); pack.children[0].data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 4.0 if (tt*2) % 1 < 0.5 else 0.5
        hv = T[4]-0.3 <= tt < CRASH+0.05
        for o in [held]+list(held.children): o.hide_render = not hv
        held.location = hp+Vector((0, 0, 0.35)); held.rotation_euler = (0, 0, R(10*math.sin(tt*5)))
        # vault door blasts off
        k = tt-BOOM
        if k >= 0: door.location = Vector((0, 9.85, 1.75)).lerp(Vector((-3.2, 6.6, 0.4)), eout(min(1, k*2))); door.rotation_euler = (R(90)+R(80)*eout(min(1, k*2)), R(30)*eout(min(1, k*2)), 0)
        else: door.location = (0, 9.85, 1.75); door.rotation_euler = (R(90), 0, 0)
        fl.energy = 6000*math.exp(-max(0, k)*6) if k >= 0 else 0
        for i, sm in enumerate(smoke):
            sm.hide_render = not (0 <= k < 2.5); a = i/10*6.28; d_ = eout(min(1, k*1.5))*2.2
            sm.location = VAULT+Vector((d_*math.cos(a)*0.8, -0.8-1.6*d_*abs(math.sin(a*1.7)), 0.6+0.9*i/10+1.0*eout(min(1, k)))); sm.scale = ((1.3*(1-min(1, k/2.5)))+0.1,)*3
        # SUV: parked -> drives -> crashes through the glass into the pro
        if tt < T[5]-0.6: suv.location = CAR0+Vector((0.5, 1.6, 0)); suv.rotation_euler = (0, 0, R(90))
        elif tt < CRASH:
            u = ramp(tt, T[5]-0.6, CRASH); a_ = ease(u)
            p0 = CAR0+Vector((0.5, 1.6, 0)); p1 = Vector((0.6, -9.5, 0)); p2 = CARHIT
            suv.location = (p0.lerp(p1, min(1, a_*1.6)) if a_ < 0.62 else p1.lerp(p2, (a_-0.62)/0.38)); suv.rotation_euler = (R(-4*math.sin(u*30)), 0, R(lerp(90, 0, min(1, a_*1.6))))
        else:
            k2 = tt-CRASH; suv.location = CARHIT+Vector((0, 0.15*math.exp(-k2*5)*math.sin(k2*30), 0)); suv.rotation_euler = (R(-3*math.exp(-k2*4)*math.sin(k2*25)), 0, 0)
        siren = tt >= T[5]-0.6
        for o_, ph in ((lr, 0), (lb, 0.5)): o_.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = (10 if ((tt*3+ph) % 1) < 0.5 else 0.5) if siren else 0.5
        k3 = tt-CRASH
        for i, pn in enumerate(panes): pn.hide_render = (k3 >= 0 and i in (1, 2))
        for (sh, (v, rr)) in zip(shards, SH):
            sh.hide_render = not (0 <= k3 < 3.0); sh.location = Vector((0.6, -4.0, 2.2))+Vector((v.x, v.y, 0))*eout(min(1, k3*1.6))+Vector((0, 0, v.z*math.sin(min(math.pi, k3*2.5))-max(0, k3-0.6)*2.2*(k3 < 1.2)))
            sh.location.z = max(0.05, sh.location.z); sh.rotation_euler = (k3*rr*3, k3*rr*2, rr)
        for (bl, (v, rr)) in zip(bills, BL):
            kb = tt-CRASH; bl.hide_render = not (0 <= kb < 6)
            bl.location = PROHIT+Vector((v.x*eout(min(1, kb)), v.y*eout(min(1, kb)), max(0.05, 1.0+v.z*math.sin(min(math.pi, kb*1.2))-kb*0.4)))+Vector((0.3*math.sin(kb*2+rr), 0, 0)); bl.rotation_euler = (kb*rr, kb*2, rr)
        for i, c_ in enumerate(cuffs):
            c_.hide_render = tt < CUFF; c_.location = P.hand["L" if i == 0 else "R"].matrix_world.translation; c_.rotation_euler = (R(90), 0, 0)
        # ---- CAMERA ----
        ph = P.head.matrix_world.translation; nh = N.head.matrix_world.translation
        if t < COLD:  # HOOK: inside the bank, SUV bursting through the glass in slow-mo
            u = t/COLD; loc = Vector((lerp(4.2, 3.6, u), lerp(5.0, 4.2, u), lerp(1.3, 1.6, u))); tgt_ = Vector((0.4, -1.6, 1.3)); lens = 20
        elif t < T[2]-0.05:  # pro with the green keycard, push-in
            u = ease(ramp(t, COLD, T[2])); loc = ph+Vector((lerp(1.8, 1.2, u), lerp(3.6, 2.6, u), 0.2)); tgt_ = ph+Vector((0, 0, -0.35)); lens = 30
        elif t < T[3]-0.1:  # noob outside picking the police job next to the SUV
            loc = nh+Vector((-2.6, -3.2, 0.3)); tgt_ = nh+Vector((0.6, 0.4, -0.5)); lens = 26
        elif t < BOOM:  # countdown: low on the backpack, pro behind
            u = ramp(t, T[3]-0.1, BOOM); loc = VAULT+Vector((lerp(3.8, 3.2, u), lerp(-3.4, -2.9, u), 1.3)); tgt_ = VAULT+Vector((0, -1.1, 0.8)); lens = lerp(24, 28, u)
        elif t < T[5]-0.6:  # BOOM wide, then cheering
            u = ramp(t, BOOM, T[5]); loc = Vector((-4.0, -1.6, 2.6)).lerp(ph+Vector((-2.6, -3.2, 0.4)), ease(ramp(t, T[4]-0.4, T[4]+0.4))); tgt_ = Vector((0.0, 5.0, 1.8)).lerp(ph+Vector((0, 0, 0.2)), ease(ramp(t, T[4]-0.4, T[4]+0.4))); lens = 22
        elif t < CRASH-0.25:  # noob driving: through-windshield-ish front shot, then the bank ahead
            sl = suv.location; loc = sl+Vector((0, 0, 2.5))+(suv.matrix_world.to_3x3() @ Vector((0.6, -5.5, 0))); tgt_ = sl+Vector((0, 0, 1.9)); lens = 28
        elif t < T[6]-0.1:  # crash: inside, wide
            u = ramp(t, CRASH-0.25, T[6]); loc = Vector((4.0, 4.6, 1.6)); tgt_ = Vector((0.4, -0.8, 1.2)); lens = 20
        elif t < T[7]-0.1:  # pro squished under the bumper
            loc = ph+Vector((-1.8, 1.6, 0.6)); tgt_ = ph+Vector((0, 0, 0.1)); lens = 28
        elif t < T[8]-0.1:  # first day bro + cuffs
            loc = nh+Vector((-1.66*1.4+0.5, 2.0*1.4, 0.1)); tgt_ = nh+Vector((0, 0, -0.4)); lens = 28
        elif t < T[9]-0.05:  # pro argues from the floor
            loc = ph+Vector((-1.4, 1.8, 0.7)); tgt_ = ph; lens = 30
        elif t < T[10]-0.1:  # noob confused
            loc = nh+Vector((-1.66+0.3, 2.0, 0.0)); tgt_ = nh+Vector((0, 0, -0.3)); lens = 32
        else:  # skill issue: low hero shot with the SUV lights behind
            u = ease(ramp(t, T[10]-0.1, END)); loc = nh+Vector((lerp(-2.6, -1.4, u), lerp(3.2, 2.6, u), -0.7)); tgt_ = nh+Vector((0, 0, 0.0)); lens = 26
        for t0, p_ in ((BOOM, .35), (CRASH, .4), (CUFF, .05)):
            if t0 <= tt < t0+0.6 and t >= COLD: a_ = p_*(1-(tt-t0)/0.6)**2; loc = loc+Vector((math.sin(t*97)*a_, math.sin(t*71)*a_, math.sin(t*83)*a_))
        cam.location = loc; cam.rotation_euler = (Vector(tgt_)-Vector(loc)).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = lens
        bpy.context.view_layer.update()
        pts = {"pro": ph+Vector((0, 0, 0.75)), "noob": nh+Vector((0, 0, 0.75)), "suv": suv.location+Vector((0, 0, 3.2)), "vault": VAULT+Vector((0, -0.6, 3.6))}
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
