"""NOOB W Ep7 — Animal Hospital (Anomaly): the pro approves every anomaly... and he was one. python3 scene7.py stills t1,t2 | frames a b"""
import bpy, math, sys, os, json, random
from mathutils import Vector, Euler
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from base import *
from world import text3d
from blocky import mat, rbox
TL = json.load(open(os.path.join(HERE, "timeline.json"))); L = {int(k): v for k, v in TL["lines"].items()}; D = {int(k): v for k, v in TL["dur"].items()}; EV = TL["ev"]; END = TL["end"]
AMP = json.load(open(os.path.join(HERE, "amp.json")))
COLD = EV["cold_end"]; HS = EV["hookstamp"]; P1, SL1, OP1, P2, ST2, P3, ST3, FLK, CCTV, KICK, SL2 = (EV[k] for k in ("p1", "slam1", "open1", "p2", "stamp2", "p3", "stamp3", "flick", "cctv", "kick", "slam2"))
T = [L[i] for i in range(12)]
R = math.radians
PROP = Vector((0, 1.15, 0)); NOOBP = Vector((-2.3, 1.5, 0)); NOOBK = Vector((0.0, 2.45, 0)); WIN = Vector((0, -0.95, 0)); LIN = Vector((-6.0, -2.6, 0)); LOUT = Vector((6.0, -2.6, 0))
LAND = Vector((-0.5, -2.9, 0)); BANG = Vector((0.25, -0.75, 0))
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
    o.location = loc; o.rotation_euler = rot; bpy.ops.object.shade_smooth(); return o
def stripes(name, c1, c2, scale=9.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.4; b.inputs["Metallic"].default_value = 0.6
    tc = nt.nodes.new("ShaderNodeTexCoord"); w = nt.nodes.new("ShaderNodeTexWave"); w.bands_direction = "Z"; w.inputs["Scale"].default_value = scale; w.inputs["Distortion"].default_value = 0
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (*c1, 1); cr.color_ramp.elements[1].color = (*c2, 1); cr.color_ramp.interpolation = "CONSTANT"; cr.color_ramp.elements[1].position = 0.5
    nt.links.new(tc.outputs["Object"], w.inputs["Vector"]); nt.links.new(w.outputs["Fac"], cr.inputs[0]); nt.links.new(cr.outputs[0], b.inputs["Base Color"]); return m

def every(o): return [o]+list(o.children_recursive)
def set_vis(objs, on):
    for o in objs: o.hide_render = not on

# ---------------- PATIENTS (chubby pastel animals with flat drawn eyes, like the game) ----------------
BLK = None
def patient(name, col, ears, anomaly=None, scale=1.0, extras=()):
    global BLK
    BLK = BLK or mat("pblk", (0.02, 0.02, 0.02), 0.3)
    root = empty(name); sk = mat(name+"sk", col, 0.55); dk = mat(name+"dk", tuple(c*0.72 for c in col), 0.6); wh = mat("pwh", (0.97, 0.97, 0.97), 0.3)
    body = empty(name+"body", (0, 0, 0), root); P = {"root": root, "body": body, "legs": {}, "arms": {}}
    sph(name+"torso", (0, 0, 0.92), (0.5, 0.43, 0.58), sk, body)
    for s in (-1, 1):
        lg = empty(name+"leg", (s*0.22, 0, 0.55), body); sph(name+"lg", (0, 0, -0.26), (0.17, 0.17, 0.3), sk, lg); sph(name+"ft", (0, -0.06, -0.5), (0.18, 0.22, 0.09), sk, lg); P["legs"][s] = lg
        ar = empty(name+"arm", (s*0.44, 0, 1.25), body); sph(name+"ar", (0, 0, -0.3), (0.13, 0.13, 0.34), sk, ar); sph(name+"hd", (0, 0, -0.62), (0.15, 0.15, 0.13), sk, ar); P["arms"][s] = ar
    head = empty(name+"head", (0, 0, 1.42), body); P["head"] = head
    hb = rbox(name+"hb", (1.06, 0.9, 0.86), (0, 0, 0.42), sk, 0.36, head); hb.modifiers["bv"].segments = 6
    if ears == "dog":
        for s in (-1, 1): e = sph(name+"ear", (s*0.56, 0.02, 0.38), (0.13, 0.13, 0.42), dk, head); e.rotation_euler = (0, R(s*12), 0)
    elif ears == "cat":
        for s in (-1, 1): cone(name+"ear", 0.21, 0.42, (s*0.31, 0.0, 0.93), sk, head, (0, R(s*22), 0))
    else:
        for s in (-1, 1): e = sph(name+"ear", (s*0.22, 0.02, 1.2), (0.12, 0.09, 0.46), sk, head); e.rotation_euler = (0, R(s*8), 0); sph(name+"eari", (s*0.22, -0.06, 1.2), (0.07, 0.04, 0.34), mat(name+"ei", (1, 0.6, 0.65), 0.5), head).rotation_euler = (0, R(s*8), 0)
    fy = -0.452; N = []
    for s in (-1, 1):
        o = sph(name+"eo", (s*0.21, fy, 0.47), (0.14, 0.02, 0.1), BLK, head); o.rotation_euler = (0, R(s*-14), 0)
        w = sph(name+"ew", (s*0.21, fy-0.01, 0.47), (0.12, 0.02, 0.082), wh, head); w.rotation_euler = (0, R(s*-14), 0)
        p = sph(name+"ep", (s*0.18, fy-0.02, 0.465), (0.062, 0.02, 0.072), BLK, head); N += [o, w, p]
        b = cube(name+"m", (0.1, 0.02, 0.022), (s*0.04, fy-0.005, 0.22), BLK, head, (0, R(s*-32), 0)); N.append(b)
    P["normal"] = N; A = []
    if anomaly in ("eyes3", "both"):
        red = mat("redglow", (1.0, 0.08, 0.05), 0.3, 3.0); ring = mat("redring", (0.6, 0.02, 0.02), 0.4, 1.5)
        for (x, z) in ((-0.24, 0.45), (0.24, 0.45), (0.0, 0.7)):
            A += [sph(name+"ar1", (x, fy, z), (0.135, 0.02, 0.135), red, head), sph(name+"ar2", (x, fy-0.012, z), (0.09, 0.02, 0.09), ring, head), sph(name+"ar3", (x, fy-0.02, z), (0.05, 0.02, 0.05), BLK, head)]
    if anomaly in ("grin", "both"):
        if anomaly == "grin":
            for s in (-1, 1): A += [sph(name+"bw", (s*0.21, fy-0.005, 0.52), (0.15, 0.03, 0.15), wh, head), sph(name+"bp", (s*0.2, fy-0.03, 0.52), (0.04, 0.02, 0.04), BLK, head),
                                     cube(name+"bag", (0.2, 0.02, 0.02), (s*0.21, fy-0.01, 0.34), mat(name+"bg", tuple(c*0.55 for c in col), 0.6), head, (0, R(s*10), 0))]
        A.append(rbox(name+"go", (0.74, 0.03, 0.28), (0, fy+0.005, 0.15), BLK, 0.1, head)); A.append(rbox(name+"gt", (0.68, 0.03, 0.22), (0, fy-0.012, 0.15), wh, 0.08, head))
        A.append(cube(name+"gl", (0.66, 0.02, 0.014), (0, fy-0.03, 0.15), BLK, head))
        for k in range(9): A.append(cube(name+"gg", (0.012, 0.02, 0.21), (-0.3+k*0.075, fy-0.03, 0.15), BLK, head))
    P["anom"] = A; set_vis(A, False)
    if "crutch" in extras:
        gm = mat("crutch", (0.75, 0.77, 0.8), 0.25)
        for s in (-1, 1): c = cyl(name+"cr", 0.035, 1.5, (s*0.62, -0.05, 0.72), gm, body, (0, R(s*-6), 0), 8); cyl(name+"crt", 0.04, 0.3, (s*0.6, -0.05, 1.45), gm, body, (0, R(90), 0), 8)
    if "bandage" in extras:
        bd = mat("band", (0.95, 0.93, 0.88), 0.7); sph(name+"bd", (0, 0, -0.3), (0.19, 0.19, 0.14), bd, P["legs"][1]); sph(name+"bd2", (-0.33, fy+0.01, 0.62), (0.12, 0.02, 0.05), bd, head).rotation_euler = (0, R(20), 0)
    if "tear" in extras: P["tear"] = sph(name+"tear", (0.27, fy-0.03, 0.33), (0.035, 0.015, 0.07), mat("tearm", (0.35, 0.7, 1.0), 0.05, 0.8), head)
    root.scale = (scale,)*3; return P

def anomaly_on(P, on):
    set_vis(P["anom"], on)
    if any("ar1" in o.name for o in P["anom"]) or any("bw" in o.name for o in P["anom"]): set_vis([o for o in P["normal"] if "eo" in o.name or "ew" in o.name or "ep" in o.name], not on)
    if any("go" in o.name for o in P["anom"]): set_vis([o for o in P["normal"] if o.name.startswith(P["root"].name+"m")], not on)

def skinwalker():
    root = empty("skin"); blk = mat("skinb", (0.005, 0.005, 0.006), 0.5); wh = mat("skinw", (1, 1, 1), 0.3, 1.5); red = mat("skinr", (1, 0.05, 0.03), 0.3, 8)
    body = empty("skbody", (0, 0, 0), root); P = {"root": root, "arms": {}, "legs": {}}
    rbox("sktorso", (0.6, 0.35, 1.0), (0, 0, 2.05), blk, 0.15, body)
    for s in (-1, 1):
        lg = empty("skleg", (s*0.18, 0, 1.6), body); cyl("skl", 0.07, 1.6, (0, 0, -0.8), blk, lg, v=8); P["legs"][s] = lg
        ar = empty("skarm", (s*0.38, 0, 2.45), body); cyl("ska", 0.06, 1.5, (0, 0, -0.75), blk, ar, v=8); P["arms"][s] = ar
        for k in range(3): cone("skc", 0.035, 0.35, ((k-1)*0.06, 0, -1.62), blk, ar, (R(180), R((k-1)*12), 0))
    head = empty("skhead", (0, 0, 2.6), body); P["head"] = head
    sph("skh", (0, 0, 0.35), (0.42, 0.36, 0.38), blk, head)
    for s in (-1, 1): sph("skear", (s*0.17, 0, 1.05), (0.1, 0.07, 0.45), blk, head).rotation_euler = (0, R(s*10), 0)
    for s in (-1, 1): sph("skew", (s*0.15, -0.33, 0.45), (0.1, 0.03, 0.08), wh, head); sph("sker", (s*0.15, -0.36, 0.45), (0.05, 0.02, 0.05), red, head)
    rbox("skg", (0.5, 0.03, 0.14), (0, -0.345, 0.2), wh, 0.06, head)
    for k in range(7): cube("skgg", (0.012, 0.03, 0.14), (-0.21+k*0.07, -0.37, 0.2), blk, head)
    return P

# ---------------- HOSPITAL ----------------
def build_hospital():
    navy = mat("navy", (0.07, 0.14, 0.32), 0.6); cream = mat("cream", (0.86, 0.74, 0.5), 0.75); strip = mat("strip", (0.9, 0.9, 0.92), 0.5)
    carpet = mat("carpet", (0.11, 0.2, 0.48), 0.95); tile = mat("tile", (0.78, 0.8, 0.83), 0.4); ceil = mat("ceil", (0.9, 0.9, 0.9), 0.8); panel = mat("panel", (1, 1, 0.97), 0.5, 3.0)
    W = {}
    def wall(name, a, b, segs=True):
        a, b = Vector(a), Vector(b); objs = [box(name+"lo", a, (b.x, b.y, 1.3), navy), box(name+"st", (a.x, a.y, 1.3), (b.x, b.y, 1.42), strip), box(name+"up", (a.x, a.y, 1.42), b, cream)]
        for o in objs: o.dimensions = (max(o.dimensions.x, 0.001), max(o.dimensions.y, 0.001), o.dimensions.z)
        W[name] = objs; return objs
    def wallz(name, a, b, m): o = box(name, a, b, m); W[name] = [o]; return o
    box("lobbyfloor", (-7, -10, -0.05), (7, 0, 0), carpet); box("boothfloor", (-4.2, 0, -0.05), (4.2, 4.6, 0), tile)
    box("ceilL", (-7, -10, 4.6), (7, 0, 4.7), ceil); box("ceilB", (-4.2, 0, 4.6), (4.2, 4.6, 4.7), ceil)
    # window wall (y 0) with the check-in opening x[-1.6,1.6] z[1.05,2.9]
    wall("wL", (-7, -0.1, 0), (-1.6, 0.1, 4.6)); wall("wR", (1.6, -0.1, 0), (7, 0.1, 4.6))
    wallz("wB", (-1.6, -0.1, 0), (1.6, 0.1, 1.05), navy); wallz("wT", (-1.6, -0.1, 2.9), (1.6, 0.1, 4.6), cream)
    wall("lobL", (-7.2, -10, 0), (-7, 0, 4.6)); wall("lobR", (7, -10, 0), (7.2, 0, 4.6)); wall("lobBk", (-7, -10.2, 0), (7, -10, 4.6))
    wall("bL", (-4.4, 0, 0), (-4.2, 4.6, 4.6)); wall("bR", (4.2, 0, 0), (4.4, 4.6, 4.6)); wall("bBk", (-4.2, 4.6, 0), (4.2, 4.8, 4.6))
    frame = mat("frame", (0.85, 0.86, 0.88), 0.35)
    for a, b in (((-1.75, -0.2, 0.95), (1.75, 0.2, 1.08)), ((-1.75, -0.2, 2.88), (1.75, 0.2, 3.0)), ((-1.75, -0.2, 0.95), (-1.6, 0.2, 3.0)), ((1.6, -0.2, 0.95), (1.75, 0.2, 3.0))): box("frame", a, b, frame)
    box("housing", (-1.8, -0.42, 3.0), (1.8, -0.12, 3.35), mat("hous", (0.45, 0.47, 0.5), 0.4))
    box("counter", (-2.2, 0.12, 0), (2.2, 0.85, 1.0), mat("ctr", (0.92, 0.92, 0.94), 0.4)); box("ctrtop", (-2.25, 0.08, 1.0), (2.25, 0.9, 1.07), mat("ctrt", (0.25, 0.32, 0.45), 0.3))
    box("ledge", (-1.6, -0.45, 0.98), (1.6, -0.1, 1.05), frame)
    red = mat("signr", (0.9, 0.1, 0.1), 0.4); whs = mat("signw", (1, 1, 1), 0.4, 0.5)
    t = text3d("ANIMAL HOSPITAL", (-0.3, -0.13, 3.9), 0.55, mat("signt", (0.12, 0.2, 0.45), 0.4), rot=(R(90), 0, 0));
    cube("crossv", (0.16, 0.05, 0.5), (2.55, -0.13, 3.9), red); cube("crossh", (0.5, 0.05, 0.16), (2.55, -0.13, 3.9), red)
    text3d("CHECK-IN", (0, -0.43, 3.17), 0.22, whs, rot=(R(90), 0, 0))
    t2 = text3d("ANIMAL HOSPITAL", (0, -9.98, 3.4), 0.7, mat("signt", (0.12, 0.2, 0.45), 0.4), rot=(R(90), 0, R(180)))
    # door to treatment rooms + posters
    box("door", (5.2, -0.13, 0), (6.6, -0.1, 2.8), mat("doorm", (0.75, 0.8, 0.85), 0.35)); text3d("ROOMS", (5.9, -0.14, 3.1), 0.25, whs, rot=(R(90), 0, 0))
    for x, c in ((-4.5, (0.5, 0.75, 0.95)), (-3.0, (0.95, 0.85, 0.5)), (4.0, (0.7, 0.9, 0.6))): box("poster", (x-0.45, -0.13, 2.0), (x+0.45, -0.11, 3.1), mat("post"+str(x), c, 0.6))
    for p in ((-3, -3), (3, -3), (-3, -7), (3, -7), (0, 2.3)):
        box("lpanel", (p[0]-0.9, p[1]-0.6, 4.56), (p[0]+0.9, p[1]+0.6, 4.6), panel)
    # chairs (black folding chairs, two rows facing the window)
    cm = mat("chair", (0.05, 0.05, 0.06), 0.4); seats = []
    for row, y in ((0, -4.6), (1, -6.6)):
        for i in range(6):
            x = -4.4+i*1.75
            if row == 0 and abs(x) < 1.0: continue
            box("seat", (x-0.4, y-0.35, 0.55), (x+0.4, y+0.35, 0.62), cm); box("back", (x-0.4, y-0.45, 0.62), (x+0.4, y-0.38, 1.45), cm)
            for dx in (-0.36, 0.36):
                for dy in (-0.32, 0.3): box("cleg", (x+dx-0.025, y+dy-0.025, 0), (x+dx+0.025, y+dy+0.025, 0.55), cm)
            seats.append(Vector((x, y-0.05, 0)))
    # desk props: CCTV monitor (left), stamp pad, papers, coffee, red shutter button
    mon = empty("monitor", (-1.55, 0.5, 1.07)); rbox("monb", (0.75, 0.45, 0.55), (0, 0, 0.36), mat("monm", (0.12, 0.12, 0.14), 0.4), 0.04, mon)
    scr = cube("mons", (0.62, 0.02, 0.42), (0, -0.23, 0.38), mat("monscr", (0.3, 0.9, 0.7), 0.2, 2.0), mon); mon.rotation_euler = (0, 0, R(-35))
    cube("paper", (0.5, 0.36, 0.005), (0.15, 0.35, 1.075), mat("paperm", (0.98, 0.98, 0.95), 0.6)); cube("pad", (0.32, 0.22, 0.04), (0.75, 0.45, 1.09), mat("padm", (0.1, 0.55, 0.2), 0.5))
    cyl("mug", 0.09, 0.2, (1.4, 0.55, 1.17), mat("mugm", (0.95, 0.95, 0.95), 0.3)); cyl("btnb", 0.12, 0.06, (-0.75, 0.4, 1.1), mat("btnbm", (0.2, 0.2, 0.22), 0.4)); cyl("btn", 0.09, 0.08, (-0.75, 0.4, 1.15), mat("btnm", (1, 0.1, 0.1), 0.3, 1.0))
    cyl("plant", 0.25, 0.6, (-6.3, -0.8, 0.3), mat("pot", (0.6, 0.35, 0.2), 0.6)); sph("plantl", (-6.3, -0.8, 1.1), (0.55, 0.55, 0.7), mat("leafp", (0.15, 0.5, 0.2), 0.7))
    return W, seats, scr

def main():
    from bpy_extras.object_utils import world_to_camera_view
    mode = ARGS[0]; sc = setup(50 if mode == "stills" else 100)
    s = bpy.data.objects["sun"]; s.data.energy = 0.0
    for n in sc.world.node_tree.nodes:
        if n.type == "BACKGROUND": n.inputs[1].default_value = 0.08
    W, seats, scr = build_hospital()
    LIGHTS = []
    for p, e in (((0, 2.3, 4.4), 130), ((-3, -3, 4.4), 240), ((3, -3, 4.4), 240), ((-3, -7, 4.4), 200), ((3, -7, 4.4), 200)):
        ld = bpy.data.lights.new("ceil", "AREA"); ld.size = 1.8; ld.energy = e; ld.color = (1.0, 0.97, 0.92); lo = bpy.data.objects.new("ceil", ld); sc.collection.objects.link(lo); lo.location = p; LIGHTS.append((ld, e))
    fill = bpy.data.lights.new("fill", "AREA"); fill.size = 4; fill.energy = 70; fo = bpy.data.objects.new("fill", fill); sc.collection.objects.link(fo); fo.location = (0, -5, 2.6); fo.rotation_euler = (R(-90), 0, 0)
    fill2 = bpy.data.lights.new("fill2", "AREA"); fill2.size = 3; fill2.energy = 45; fo2 = bpy.data.objects.new("fill2", fill2); sc.collection.objects.link(fo2); fo2.location = (0, 4.2, 2.6); fo2.rotation_euler = (R(90), 0, 0)
    redl = bpy.data.lights.new("red", "POINT"); redl.color = (1, 0.1, 0.08); redl.energy = 0; rlo = bpy.data.objects.new("red", redl); sc.collection.objects.link(rlo); rlo.location = (0, -5, 3.5)
    monl = bpy.data.lights.new("monl", "POINT"); monl.color = (0.4, 1.0, 0.8); monl.energy = 25; mlo = bpy.data.objects.new("monl", monl); sc.collection.objects.link(mlo); mlo.location = (-1.6, 0.0, 1.6)
    # shutter (rolls down from the housing)
    piv = empty("shpiv", (0, -0.27, 3.0)); sh = cube("shutter", (3.3, 0.06, 1.95), (0, 0, -0.975), stripes("shm", (0.55, 0.57, 0.6), (0.38, 0.4, 0.43), 14.0), piv)
    # cast
    P = Char("pro", (0.62, 0.64, 0.68), (0.06, 0.06, 0.08), (0.08, 0.08, 0.1), "pro")
    N = Char("noob", (1.0, 0.78, 0.05), (0.25, 0.62, 0.75), (0.2, 0.5, 0.62), "noob")
    coat = mat("coat", (0.96, 0.96, 0.97), 0.55)
    for s in (-1, 1): rbox("coatf", (0.32, 0.06, 1.05), (s*0.36, -0.27, 1.48), coat, 0.03, P.body)
    rbox("coatb", (1.06, 0.08, 1.4), (0, 0.27, 1.32), coat, 0.03, P.body)
    for s in (-1, 1): rbox("coats", (0.07, 0.56, 1.4), (s*0.52, 0, 1.32), coat, 0.03, P.body); rbox("coatsk", (0.34, 0.06, 0.45), (s*0.36, -0.27, 0.75), coat, 0.03, P.body)
    for s in ("L", "R"): rbox("sleeve", (0.54, 0.54, 0.78), (0, 0, -0.38), coat, 0.06, P.arm[s])
    rbox("pocket", (0.22, 0.02, 0.18), (0.36, -0.31, 1.25), mat("pk", (0.85, 0.85, 0.88), 0.5), 0.01, P.body); cyl("pen", 0.02, 0.2, (0.3, -0.32, 1.38), mat("penm", (0.1, 0.3, 0.9), 0.3), P.body)
    hm = mat("hmir", (0.9, 0.92, 0.95), 0.05); hm.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 1.0
    cyl("hmirror", 0.12, 0.03, (0.0, -0.37, 0.33), hm, P.head, (R(80), 0, 0))
    badge = rbox("badge", (0.18, 0.02, 0.24), (0.3, -0.27, 1.75), mat("badgem", (1, 1, 1), 0.4), 0.01, N.body)
    # pro anomaly face (only on CCTV + a glint)
    PA = [sph("pae", (x, -0.4, 0.07), (0.1, 0.02, 0.1), mat("paem", (1, 0.03, 0.02), 0.3, 4.0), P.head) for x in (-0.15, 0.15)]
    PA += [rbox("pag", (0.56, 0.03, 0.17), (0, -0.37, -0.17), mat("pagw", (1, 1, 1), 0.3, 0.3), 0.06, P.head)] + [cube("pagg", (0.012, 0.03, 0.17), (-0.24+k*0.06, -0.39, -0.17), BLK or mat("pblk", (0.02, 0.02, 0.02), 0.3), P.head) for k in range(9)]
    set_vis(PA, False)
    stamp = empty("stamp"); cyl("sth", 0.06, 0.32, (0, 0, -0.1), mat("sthm", (0.45, 0.25, 0.12), 0.5), stamp); rbox("stb", (0.26, 0.18, 0.1), (0, 0, -0.3), mat("stbm", (0.1, 0.6, 0.2), 0.4), 0.02, stamp)
    p1 = patient("dog", (0.38, 0.62, 0.98), "dog", None, 1.0, ("crutch", "bandage", "tear"))
    p2 = patient("cat", (0.45, 0.78, 0.45), "cat", "eyes3")
    p3 = patient("bun", (1.0, 0.62, 0.72), "bunny", "both")
    crowd = []
    for i, (col, ears, an) in enumerate((((1.0, 0.6, 0.15), "dog", "grin"), ((0.55, 0.8, 1.0), "cat", "grin"), ((0.85, 0.66, 0.5), "cat", "both"), ((0.4, 0.4, 0.65), "cat", "grin"), ((0.96, 0.96, 0.97), "bunny", "eyes3"), ((0.7, 0.55, 0.95), "dog", "eyes3"))):
        c = patient(f"cr{i}", col, ears, an, 0.95); crowd.append(c)
    CSEAT = [seats[k] for k in (0, 2, 3, 5, 7, 9)]
    SK = skinwalker()
    torch_ = None
    # camera
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24; cam.data.clip_start = 0.05

    def walk(Pt, a, b, u, t, speed=8, limp=False):
        pos = a.lerp(b, ease(u) if not limp else u); moving = 0 < u < 1; s_ = t*speed
        Pt["root"].location = pos; Pt["root"].rotation_euler = (0, 0, R(yaw_to(a, b)))
        for s in (-1, 1): Pt["legs"][s].rotation_euler = (R(28*math.sin(s_+(0 if s > 0 else math.pi))*moving), 0, 0); Pt["arms"][s].rotation_euler = (R(-20*math.sin(s_+(math.pi if s > 0 else 0))*moving), 0, R(s*8))
        Pt["body"].rotation_euler = (0, R(7*math.sin(s_)*moving*(2.2 if limp else 1)), 0); Pt["body"].location = (0, 0, 0.06*abs(math.sin(s_))*moving)
    def stand(Pt, pos, yaw, t, ph=0):
        Pt["root"].location = pos; Pt["root"].rotation_euler = (0, 0, R(yaw)); Pt["body"].rotation_euler = (0, R(2*math.sin(t*1.5+ph)), 0); Pt["body"].location = (0, 0, 0.015*math.sin(t*2+ph))
        for s in (-1, 1): Pt["legs"][s].rotation_euler = (0, 0, 0); Pt["arms"][s].rotation_euler = (R(-8+3*math.sin(t*2+ph+s)), 0, R(s*10))
    def sit(Pt, pos, t, ph=0):
        Pt["root"].location = pos+Vector((0, 0, 0.18)); Pt["root"].rotation_euler = (0, 0, R(180)); Pt["body"].rotation_euler = (R(-6), 0, 0); Pt["body"].location = (0, 0, 0.01*math.sin(t*2+ph))
        for s in (-1, 1): Pt["legs"][s].rotation_euler = (R(-88), 0, 0); Pt["arms"][s].rotation_euler = (R(-30), 0, R(s*12))

    def stamp_arm(tt, t0):
        k = tt-t0
        if -0.5 < k < 0: return -150+40*math.sin(k*30)*0.1  # raised
        if 0 <= k < 0.35: return -60  # SLAM on the counter
        return None

    def frame(t):
        tt = t-HS+ST3 if t < COLD else t  # hook = flash-forward to the 3rd approval
        hook = t < COLD
        # ---- lights ----
        fk = 1.0; tl = min(tt, FLK-0.01) if hook else tt
        if FLK <= tl < FLK+1.2: fk = 1.0 if int(tt*13) % 3 == 0 else 0.08
        dim = 1.0 if tl < FLK else (0.55 if tt < KICK else 0.75)
        for ld, e in LIGHTS: ld.energy = e*fk*dim
        redl.energy = 0 if tl < FLK else (900 if tt < KICK else 450)
        # ---- shutter ----
        sz = 0.02
        for a_, b_ in ((SL1-0.3, OP1), (SL2-0.3, 1e9)):
            if a_ <= tt < b_: sz = max(sz, min(1, ((tt-a_)/0.3)**2))
            if b_ <= tt < b_+0.6: sz = max(sz, 1-ease((tt-b_)/0.6))
        if sz >= 1 and (SL1 <= tt < SL1+0.25 or SL2 <= tt < SL2+0.25): sz = 1.0-0.04*math.sin((tt-(SL1 if tt < OP1 else SL2))*40)*math.exp(-(tt-(SL1 if tt < OP1 else SL2))*12)
        piv.scale = (1, 1, sz)
        # ---- PRO ----
        set_vis(PA, CCTV <= tt < T[9]-0.05 or (T[9]+D[9]-0.2 <= tt < T[9]+D[9]-0.05))
        rootrot = None
        if tt < P1-0.2:  # streaming to chat, faces the camera
            P.pose(tuple(PROP), 180-15, armL=(-35+wob(tt, 4, 10), 0, -20), armR=(-100 if T[1] <= tt < T[1]+D[1] else -20, 0, 15), lean=-4); P.set_expr("smug")
        elif tt < KICK:
            yaw = 0; aL, aR = (-10, 0, -8), (-15, 0, 8); ex = "smug"; lean = 0
            if T[2] <= tt < SL1+0.4: aL = (-95, 0, -5); ex = "angry"; lean = 6; aR = (-40 if tt < SL1-0.2 else -75, 0, 10)
            for t0 in (ST2, ST3):
                a = stamp_arm(tt, t0)
                if a is not None: aR = (a, 0, 5); ex = "happy"
            if T[4] <= tt < ST2-0.5 or T[5] <= tt < ST3-0.5: aL = (-60, 0, -25)
            if FLK <= tt < T[7]: yaw = 0; ex = "smug" if tt > FLK+1.2 else "shock"
            if T[7] <= tt < T[8]: yaw = yaw_to(PROP, NOOBP.lerp(Vector((1.0, 3.9, 0)), 0.6)); ex = "smug"; aL = (-20, 0, -40)
            if T[8] <= tt < CCTV: yaw = yaw_to(PROP, NOOBP); ex = "lock"
            if CCTV <= tt < T[9]: yaw = yaw_to(PROP, Vector((3.6, 3.9, 0)))-5; ex = "happy"
            if T[9] <= tt < KICK: yaw = yaw_to(PROP, NOOBP.lerp(Vector((1.1, 3.9, 0)), 0.6)); ex = "shock"; aL = (-60, 0, -30); aR = (-60, 0, 30)
            P.pose(tuple(PROP), yaw, armL=aL, armR=aR, lean=lean, head=((-12, 0, 0) if CCTV <= tt < T[9] else (0, 0, 0))); P.set_expr(ex)
        elif tt < SL2+0.2:  # YEET through the window, lands in the lobby
            u = clamp((tt-KICK)/0.75); pos = PROP.lerp(LAND, u); z = 1.5*math.sin(math.pi*min(1, u))+0.35*u if u < 1 else 0.35
            P.pose((pos.x, pos.y, 0), 0, armL=(-170, 0, -20), armR=(-170, 0, 20), legL=20, legR=-10); rootrot = (R(lerp(60, 90, u)), 0, 0)
            P.root.location = (pos.x, pos.y, max(0.35, z+0.6*(1-u)) if u < 1 else 0.35); P.set_expr("shock")
        else:  # banging on the shutter
            k = tt-SL2; bang = math.sin(k*16) > 0
            P.pose(tuple(BANG), 180, armL=(-120 if bang else -90, 0, -10), armR=(-90 if bang else -120, 0, 10), lean=-6); P.set_expr("sad" if k < 1.0 else "shock")
        if rootrot: P.root.rotation_euler = rootrot
        # ---- NOOB ----
        if tt < KICK-0.7:
            look = PROP if tt < FLK else Vector((0, -4, 0))
            if T[8] <= tt < CCTV+0.3: look = Vector((-1.55, 0.5, 0))
            if tt < P1-0.2: look = Vector((0.9, 4.0, 0))
            yaw = yaw_to(NOOBP, look); ex = "lock"
            if T[3] <= tt < T[3]+D[3]+0.3: yaw = yaw_to(NOOBP, PROP)+25
            if T[6] <= tt < T[7]: yaw = yaw_to(NOOBP, Vector((-1.0, 3.6, 0)))+10; ex = "shock"
            if T[8] <= tt < CCTV+1: ex = "shock"
            if FLK <= tt < T[6]: ex = "shock"
            N.pose(tuple(NOOBP), yaw, armL=(-10, 0, -8), armR=(-10, 0, 8), lean=6 if T[8] <= tt < CCTV else 0); N.set_expr(ex)
        elif tt < KICK+0.4:  # runs behind the pro and kicks
            u = ramp(tt, KICK-0.7, KICK-0.15); pos = NOOBP.lerp(NOOBK, ease(u)); s_ = tt*14
            kk = ramp(tt, KICK-0.15, KICK+0.05)
            N.pose(tuple(pos), yaw_to(NOOBP, NOOBK) if u < 1 else 0, armL=(30*math.sin(s_)*(u < 1), 0, -10), armR=(-30*math.sin(s_)*(u < 1), 0, 10), legL=(30*math.sin(s_) if u < 1 else 0), legR=(-30*math.sin(s_) if u < 1 else -100*math.sin(math.pi*kk)), lean=-10*kk)
            N.set_expr("angry")
        else:
            N.pose(tuple(NOOBK), 0+wob(tt, 1, 3), armL=(-15, 0, -10), armR=(-15, 0, 10)); N.set_expr("smug" if tt < SL2+0.6 else "happy")
        f = min(int(t*FPS), len(AMP["noob"])-1); N.mouth(AMP["noob"][f], (t % 3.3) < 0.08); P.mouth(AMP["pro"][f])
        # ---- PATIENTS ----
        # dog: limps in, gets denied, cries, limps away
        set_vis(every(p1["root"]), P1-1.2 <= tt < OP1+2.0)
        if tt < P1: walk(p1, LIN, WIN, ramp(tt, P1-1.2, P1), tt, 7, True)
        elif tt < SL1+0.3: stand(p1, WIN, 180, tt)
        elif tt < OP1+0.2: stand(p1, WIN, 180-170*ease(ramp(tt, SL1+0.3, SL1+0.8)), tt); p1["head"].rotation_euler = (R(-12), 0, R(wob(tt, 9, 3)))  # turns to us, sobbing
        else: walk(p1, WIN, LOUT, ramp(tt, OP1+0.2, OP1+2.0), tt, 7, True)
        if tt < SL1+0.3: p1["head"].rotation_euler = (0, 0, 0)
        p1["tear"].hide_render = not (SL1 < tt < OP1+2.0)
        # cat (3 eyes): walks in, approved, walks to ROOMS
        set_vis(every(p2["root"]), P2-1.1 <= tt < ST2+1.6); anomaly_on(p2, True)
        if tt < P2: walk(p2, LIN, WIN, ramp(tt, P2-1.1, P2), tt)
        elif tt < ST2+0.4: stand(p2, WIN, 180, tt)
        else: walk(p2, WIN, Vector((5.9, -0.9, 0)), ramp(tt, ST2+0.4, ST2+1.6), tt)
        # bunny (grin + eyes): in the hook its head is turned all the way round to us
        set_vis(every(p3["root"]), (P3-1.0 <= tt < ST3+1.4) or hook); anomaly_on(p3, True)
        if hook: stand(p3, WIN+Vector((-0.95, -0.25, 0)), 180, tt); p3["head"].rotation_euler = (0, R(-10), R(180-25*ramp(t, 0, 0.5)))
        elif tt < P3: walk(p3, LIN, WIN, ramp(tt, P3-1.0, P3), tt); p3["head"].rotation_euler = (0, 0, 0)
        elif tt < ST3+0.3: stand(p3, WIN, 180, tt); p3["head"].rotation_euler = (0, R(12*math.sin(tt*3)), 0)
        else: walk(p3, WIN, Vector((5.9, -0.9, 0)), ramp(tt, ST3+0.3, ST3+1.4), tt); p3["head"].rotation_euler = (0, 0, 0)
        # waiting room: normal until the lights flicker, then every patient is an anomaly staring at the booth
        for i, c in enumerate(crowd):
            sit(c, CSEAT[i], tt, i); an = tl >= FLK+0.15; anomaly_on(c, an)
            c["head"].rotation_euler = (R(-8), R((15 if i % 2 else -15)*an), 0)
            if tt >= SL2+0.2 and i in (1, 2):  # two of them walk up behind the pro at the end
                walk(c, CSEAT[i], BANG+Vector((-0.9+1.8*(i-1), -1.6, 0)), ramp(tt, SL2+0.5, SL2+2.6), tt, 6)
        sk_on = tl >= FLK+0.15; set_vis(every(SK["root"]), sk_on)
        if sk_on:
            if tt < SL2+0.2: skp = Vector((0.6, -8.6, 0)); syaw = 180
            else: skp = Vector((0.6, -8.6, 0)).lerp(BANG+Vector((0.2, -1.1, 0)), ease(ramp(tt, SL2+0.4, T[11]+1.3))); syaw = 180
            SK["root"].location = skp; SK["root"].rotation_euler = (0, 0, R(syaw)); SK["head"].rotation_euler = (0, R(15*math.sin(tt*0.8)), 0)
            reach = ramp(tt, T[11]+1.0, T[11]+1.5)
            for s in (-1, 1): SK["arms"][s].rotation_euler = (R(-8-80*reach*(s > 0)+wob(tt, 2, 3, s)), 0, R(s*6)); SK["legs"][s].rotation_euler = (R(18*math.sin(tt*5+s*1.6)*(0 < ramp(tt, SL2+0.4, T[11]+1.3) < 1)), 0, 0)
        bpy.context.view_layer.update()
        # ---- props ----
        stamp.matrix_world = P.hand["R"].matrix_world.copy(); stamp.scale = (1, 1, 1); set_vis(every(stamp), (P2 <= tt < ST3+0.6) or hook)
        scr.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 2.0 if not (CCTV-0.3 <= tt < CCTV) else 6.0
        # ---- CAMERA ----
        ph = P.head.matrix_world.translation; nh = N.head.matrix_world.translation; hide_side = False
        def push(a, b, u): return Vector(a).lerp(Vector(b), ease(u))
        if hook:
            u = t/COLD; loc = push((-0.45, -4.6, 2.15), (-0.4, -4.0, 2.15), u); tgt = Vector((-0.62, -0.5, 2.05)); lens = 22
        elif t < P1-0.2:  # intro: streaming to chat in the booth
            u = ramp(t, COLD, P1); loc = push((0.6, 4.4, 2.5), (0.45, 3.9, 2.4), u); tgt = Vector((-0.9, 1.1, 1.75)); lens = 19
        elif t < SL1+0.55:  # lobby, over the dog: ANOMALY! -> shutter slams in our face
            u = ramp(t, P1-0.2, SL1); loc = push((-1.7, -3.7, 3.05), (-1.4, -3.1, 3.0), u); tgt = Vector((0.15, 0.9, 2.0)); lens = 22
        elif t < OP1+0.5:  # the poor dog with crutches (noob VO)
            u = ramp(t, SL1+0.55, OP1+0.5); loc = push((0.9, -3.7, 1.55), (0.7, -3.3, 1.6), u); tgt = Vector((0.05, -1.0, 1.55)); lens = 26
        elif t < T[4]+0.45*D[4]:  # booth OTS: three-eyed cat
            u = ramp(t, OP1+0.5, T[4]+0.45*D[4]); loc = push((2.5, 2.9, 3.0), (2.3, 2.5, 2.95), u); tgt = Vector((-0.1, -0.95, 1.95)); lens = 26
        elif t < ST2+0.5:  # lobby reverse on the pro: approved
            u = ramp(t, T[4], ST2+0.5); loc = push((1.6, -3.6, 3.1), (1.3, -3.0, 3.0), u); tgt = Vector((-0.05, 1.0, 2.0)); lens = 24
        elif t < T[5]+0.4*D[5]:  # booth OTS: grin bunny
            u = ramp(t, ST2+0.5, T[5]+0.4*D[5]); loc = push((2.5, 2.9, 3.0), (2.3, 2.5, 2.95), u); tgt = Vector((-0.1, -0.95, 1.95)); lens = 26
        elif t < ST3+0.6:  # lobby reverse: approved again
            u = ramp(t, T[5], ST3+0.6); loc = push((-1.6, -3.6, 3.1), (-1.3, -3.0, 3.0), u); tgt = Vector((0.05, 1.0, 2.0)); lens = 24
        elif t < T[6]-0.05:  # lights flicker: the whole waiting room is staring
            u = ramp(t, ST3+0.6, T[6]); loc = push((-1.55, 4.25, 2.45), (-1.45, 3.8, 2.4), u); tgt = Vector((0.25, -4.5, 1.55)); lens = 26
        elif t < T[7]-0.05:  # noob: sanity at zero
            u = ramp(t, T[6], T[7]); loc = push((-0.7, 4.1, 2.45), (-0.95, 3.6, 2.4), u); tgt = nh+Vector((0.2, 0, -0.75)); lens = 22
        elif t < T[8]-0.05:  # pro: sanity is a mindset
            u = ramp(t, T[7], T[8]); loc = push((1.1, 4.2, 2.45), (0.9, 3.6, 2.4), u); tgt = ph+Vector((-0.3, 0, -0.75)); lens = 22
        elif t < CCTV:  # noob staring at the monitor, lit green
            u = ramp(t, T[8], CCTV); loc = push((-0.2, 0.35, 2.3), (-0.45, 0.45, 2.3), u); tgt = nh+Vector((0, 0, -0.45)); lens = lerp(22, 27, ease(u))
        elif t < T[9]-0.05:  # CCTV: the pro stares into the camera
            u = ramp(t, CCTV, T[9]); loc = Vector((3.7, 4.2, 4.2)); tgt = ph+Vector((0, 0, -0.3)); lens = lerp(16, 42, ease(clamp(u*1.4)))
        elif t < KICK-0.1:  # pro: what? I look normal
            u = ramp(t, T[9], KICK); loc = push((1.3, 4.2, 2.4), (1.0, 3.7, 2.35), u); tgt = ph+Vector((-0.2, 0, -0.75)); lens = 22
        elif t < T[10]-0.1:  # side cutaway: YEET through the window
            loc = Vector((3.8, -4.4, 2.5)); tgt = Vector((-0.1, -1.2, 1.6)); lens = 19
        elif t < SL2+0.7:  # lobby: noob through the window, "Rejected." -> shutter slam
            u = ramp(t, T[10], SL2); loc = push((0.4, -3.0, 2.05), (0.25, -2.5, 2.1), u); tgt = nh+Vector((0, 0, -0.3)); lens = 30
        else:  # pro banging on the shutter, the anomalies (and the Skinwalker) creeping up behind him
            u = ramp(t, SL2+0.7, END); loc = push((-3.4, -2.9, 2.3), (-3.0, -2.6, 2.25), u); tgt = Vector((0.15, -1.0, 2.0)); lens = 18
        for t0, a0 in ((SL1, .12), (ST2, .08), (ST3, .08), (FLK, .1), (CCTV, .06), (KICK+0.7, .15), (SL2, .12)):
            if t0 <= t < t0+0.45 and not hook: a_ = a0*(1-(t-t0)/0.45)**2; loc = loc+Vector((math.sin(t*97)*a_, math.sin(t*71)*a_, math.sin(t*83)*a_))
        if hook and HS <= t < HS+0.4: a_ = .08*(1-(t-HS)/0.4)**2; loc = loc+Vector((math.sin(t*97)*a_, 0, math.sin(t*83)*a_))
        for k_ in ("wR", "bR"):
            for o in W[k_]: o.hide_render = hide_side
        cam.location = loc; cam.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = lens
        bpy.context.view_layer.update()
        pts = {"pro": ph+Vector((0, 0, 0.55)), "noob": nh+Vector((0, 0, 0.55)), "p3": p3["head"].matrix_world.translation+Vector((0, 0, 0.45)), "p2": p2["head"].matrix_world.translation+Vector((0, 0, 0.45)), "skin": SK["head"].matrix_world.translation+Vector((0, 0, 0.4))}
        A = {}
        for k_, p in pts.items():
            v = world_to_camera_view(sc, cam, p); A[k_] = [round(v.x, 4), round(1-v.y, 4), round(v.z, 3), round(cam.data.lens/max(0.5, (p-cam.location).length)/30, 4)]
        A["cctv"] = CCTV <= t < T[9]-0.05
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
