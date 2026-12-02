"""NOOB W Ep11 — Steal a Brainrot: the 'unstealable' base. python3 scene11.py stills t1,t2 | frames a b"""
import bpy, math, sys, os, json, random
from mathutils import Vector, Euler
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from base import *
from world import text3d
from blocky import mat, rbox
TL = json.load(open(os.path.join(HERE, "timeline.json"))); L = {int(k): v for k, v in TL["lines"].items()}; D = {int(k): v for k, v in TL["dur"].items()}; EV = TL["ev"]; END = TL["end"]
AMP = json.load(open(os.path.join(HERE, "amp.json")))
COLD, UNLOCK, HOLDE, GRAB, BONK, TRALA, CHANT, NOOBINI, HB = (EV[k] for k in ("cold_end", "unlock", "holde", "grab", "bonk", "trala", "chant", "noobini", "hookbonk"))
T = [L[i] for i in range(8)]
R = math.radians
PB = Vector((0, 10.0, 0)); NB = Vector((0, -12.0, 0)); ELE0 = PB+Vector((0, -0.6, 0.45)); PRO0 = PB+Vector((-2.4, -2.0, 0.4)); PAD = PB+Vector((4.0, -3.4, 0.4))
NOOB0 = Vector((5.4, 3.5, 0)); TUNG = NB+Vector((1.6, 5.4, 0.4)); NSLOT = NB+Vector((0, 1.0, 0.45)); LANDP = Vector((-0.4, -1.4, 0))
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
    bpy.ops.mesh.primitive_cone_add(radius1=r, depth=depth, vertices=12, location=(0, 0, 0)); o = bpy.context.object; o.name = name; o.data.materials.append(m)
    if parent: o.parent = parent
    o.location = loc; o.rotation_euler = rot; return o
def every(o): return [o]+list(o.children_recursive)
def set_vis(objs, on):
    for o in objs: o.hide_render = not on
def emis(name, col, s): m = mat(name, col, 0.3, s); m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (*col, 1); return m
def studs(name, base, scale=1.7, rough=0.7):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = rough
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale, scale, scale)
    fr = nt.nodes.new("ShaderNodeVectorMath"); fr.operation = "FRACTION"; sb = nt.nodes.new("ShaderNodeVectorMath"); sb.operation = "SUBTRACT"; sb.inputs[1].default_value = (0.5, 0.5, 0.5)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); com = nt.nodes.new("ShaderNodeCombineXYZ"); ln = nt.nodes.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"
    lt = nt.nodes.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = 0.27
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.inputs[6].default_value = (*base, 1); mix.inputs[7].default_value = (*(min(1, c*1.18) for c in base), 1)
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.35; L_ = nt.links.new
    L_(tc.outputs["Object"], mp.inputs[0]); L_(mp.outputs[0], fr.inputs[0]); L_(fr.outputs[0], sb.inputs[0]); L_(sb.outputs[0], sep.inputs[0])
    L_(sep.outputs[0], com.inputs[0]); L_(sep.outputs[1], com.inputs[1]); L_(com.outputs[0], ln.inputs[0]); L_(ln.outputs[1], lt.inputs[0])
    L_(lt.outputs[0], mix.inputs[0]); L_(mix.outputs[2], b.inputs["Base Color"]); L_(lt.outputs[0], bump.inputs["Height"]); L_(bump.outputs[0], b.inputs["Normal"]); return m

def strawberry_elephant():
    root = empty("ele"); red = mat("sered", (0.85, 0.08, 0.1), 0.45); seed = mat("seseed", (1.0, 0.85, 0.3), 0.4); leaf = mat("seleaf", (0.15, 0.55, 0.15), 0.7); tusk = mat("setusk", (0.97, 0.95, 0.88), 0.4)
    body = sph("seb", (0, 0, 1.35), (1.3, 0.95, 0.9), red, root, 24); head = sph("seh", (0, -1.1, 1.75), (0.75, 0.7, 0.7), red, root, 20)
    random.seed(4)
    for k in range(60):
        th = random.uniform(0, 6.283); ph = random.uniform(-1.2, 1.2); p = Vector((1.3*math.cos(ph)*math.cos(th), 0.95*math.cos(ph)*math.sin(th), 1.35+0.9*math.sin(ph)))
        sph("seds", tuple(p), (0.05, 0.05, 0.07), seed, root, 6)
    for i in range(5): sph("setr", (0, -1.75-0.08*i, 1.55-0.28*i), (0.2-0.02*i, 0.2-0.02*i, 0.2), red, root, 10)
    for s in (-1, 1):
        e = sph("seear", (s*0.72, -0.9, 1.85), (0.08, 0.6, 0.55), red, root, 14); e.rotation_euler = (0, 0, R(s*-25))
        cone("setusk", 0.07, 0.55, (s*0.28, -1.6, 1.4), tusk, root, (R(-60), 0, 0))
        for y in (-0.55, 0.55): cyl("seleg", 0.3, 1.0, (s*0.6, y, 0.5), red, root, v=14)
        sph("seeye", (s*0.3, -1.7, 1.95), (0.08, 0.05, 0.1), mat("seeyem", (0.02, 0.02, 0.02), 0.3), root, 8)
    for k in range(7): a = k/7*6.283; c = cone("secrown", 0.22, 0.7, (0.3*math.cos(a), 0.3*math.sin(a)-0.1, 2.35), leaf, root, (R(70)*math.cos(a), R(70)*math.sin(a), 0))
    return root

def tung():
    root = empty("tung"); wood = mat("tungw", (0.85, 0.55, 0.28), 0.7); dark = mat("tungd", (0.55, 0.32, 0.15), 0.7); wh = mat("tungwh", (1, 1, 1), 0.3); blk = mat("tungb", (0.03, 0.03, 0.03), 0.3)
    body = cyl("tlog", 0.45, 2.3, (0, 0, 2.15), wood, root, v=20); cyl("tlogtop", 0.43, 0.05, (0, 0, 3.32), dark, root, v=20)
    for s in (-1, 1):
        sph("tew", (s*0.17, -0.42, 2.85), (0.13, 0.04, 0.1), wh, root, 10); sph("tep", (s*0.15, -0.46, 2.84), (0.06, 0.03, 0.07), blk, root, 8); cube("tbr", (0.2, 0.03, 0.04), (s*0.17, -0.44, 3.0), blk, root, (0, R(s*12), 0))
        lg = cyl("tleg", 0.08, 1.05, (s*0.2, 0, 0.52), wood, root, v=8); cube("tfoot", (0.18, 0.3, 0.08), (s*0.2, -0.08, 0.04), wood, root)
    cube("tsmile", (0.32, 0.03, 0.035), (0, -0.44, 2.55), blk, root)
    arms = {}
    for s in (-1, 1):
        a = empty("tarm", (s*0.45, 0, 2.4), root); cyl("tarmc", 0.07, 1.4, (0, 0, -0.7), wood, a, v=8); arms[s] = a
    bat = empty("tbat", (0, 0, -1.35), arms[1]); cyl("bat", 0.12, 1.5, (0, -0.6, 0), mat("batm", (0.62, 0.4, 0.2), 0.6), bat, (R(90), 0, 0), 12); cyl("batk", 0.06, 0.4, (0, 0.2, 0), dark, bat, (R(90), 0, 0), 8)
    return root, arms

def noobini():
    root = empty("noobini"); y = mat("nby", (1.0, 0.82, 0.1), 0.6); b = mat("nbb", (0.25, 0.55, 0.95), 0.6); g = mat("nbg", (0.5, 0.9, 0.3), 0.6)
    rbox("nbt", (0.8, 0.45, 0.8), (0, 0, 1.2), b, 0.05, root); rbox("nbh", (0.55, 0.5, 0.5), (0, 0, 1.9), y, 0.1, root)
    for s in (-1, 1): rbox("nbl", (0.38, 0.4, 0.8), (s*0.2, 0, 0.4), g, 0.04, root); rbox("nba", (0.32, 0.35, 0.75), (s*0.58, 0, 1.2), y, 0.04, root)
    cyl("nbhat", 0.36, 0.06, (0, 0, 2.18), mat("nbhatm", (0.85, 0.7, 0.35), 0.8), root); blk = mat("nbblk", (0.02, 0.02, 0.02), 0.3)
    for s in (-1, 1): sph("nbe", (s*0.1, -0.255, 1.97), (0.03, 0.02, 0.05), blk, root, 6)
    cube("nbm", (0.16, 0.02, 0.03), (0, -0.255, 1.82), blk, root); return root

def tralalero():
    root = empty("trala"); bl = mat("trb", (0.3, 0.55, 0.85), 0.6); wh = mat("trw", (0.95, 0.95, 0.97), 0.6); sh = mat("trs", (0.2, 0.45, 0.9), 0.5)
    rbox("trbody", (1.0, 2.6, 0.9), (0, 0, 1.7), bl, 0.2, root); rbox("trbelly", (0.9, 1.6, 0.3), (0, -0.4, 1.35), wh, 0.1, root); cone("trfin", 0.35, 0.8, (0, 0.2, 2.45), bl, root)
    rbox("trtail", (0.2, 0.7, 0.9), (0, 1.45, 1.9), bl, 0.05, root); rbox("trmouth", (0.8, 0.05, 0.08), (0, -1.31, 1.5), mat("trm", (0.7, 0.3, 0.6), 0.5), 0.02, root)
    for s in (-1, 1): sph("treye", (s*0.38, -0.95, 1.85), (0.06, 0.08, 0.08), mat("tre", (0.02, 0.02, 0.02), 0.3), root, 6)
    legs = []
    for x, y in ((-0.3, -0.6), (0.3, -0.6), (0, 0.6)):
        lg = empty("trleg", (x, y, 1.3), root); cyl("trl", 0.1, 1.0, (0, 0, -0.5), bl, lg, v=8); rbox("trshoe", (0.32, 0.55, 0.25), (0, -0.1, -1.05), sh, 0.06, lg); rbox("trsole", (0.33, 0.56, 0.06), (0, -0.1, -1.17), wh, 0.02, lg); legs.append(lg)
    return root, legs

def build_base(c, facing, wallcol, label):
    """facing=-1: entrance toward -y (pro). facing=+1: entrance toward +y (noob)."""
    floor = studs("bfloor", (0.55, 0.57, 0.62), 1.6); wall = studs("bwall"+label[:2], wallcol, 1.6); roof = studs("broof", (0.45, 0.47, 0.52), 1.4)
    rbox("bplat", (14, 10, 0.4), (c.x, c.y, 0.2), floor, 0.02)
    back = c.y-facing*5.0
    rbox("bback", (14, 0.6, 5.2), (c.x, back-facing*0.3+facing*0.6, 2.8), wall, 0.02)
    for s in (-1, 1): rbox("bside", (0.6, 10, 5.2), (c.x+s*7, c.y, 2.8), wall, 0.02)
    rbox("broof", (14.6, 10.6, 0.4), (c.x, c.y, 5.6), roof, 0.02)
    for s in (-1, 1): rbox("bpillar", (0.6, 0.6, 5.2), (c.x+s*6.7, c.y+facing*4.7, 2.8), wall, 0.02)
    slots = []
    for i in range(4):
        for j in range(2):
            p = Vector((c.x-4.5+i*3.0, c.y+facing*(0.6-j*2.8), 0.4)); rbox("slot", (2.2, 2.2, 0.3), (p.x, p.y, 0.55), mat("slotg", (0.6, 0.62, 0.66), 0.5), 0.03); rbox("slotpad", (1.9, 1.9, 0.04), (p.x, p.y, 0.72), emis("slotpad", (0.2, 0.9, 0.35), 0.6), 0.02); slots.append(p)
    lasers = []
    for k in range(7): lasers.append(cyl("laser", 0.05, 4.6, (c.x-5.4+k*1.8, c.y+facing*5.0, 2.7), emis("laserm", (1, 0.05, 0.05), 6.0), None, v=8))
    rbox("bsign", (6.0, 0.3, 1.0), (c.x, c.y+facing*5.2, 6.4), mat("bsignm", (0.95, 0.95, 0.95), 0.5), 0.05)
    text3d(label, (c.x, c.y+facing*5.36, 6.4), 0.5, mat("bsignt", (0.1, 0.1, 0.12), 0.4), rot=(R(90), 0, R(0 if facing < 0 else 180)))
    return slots, lasers

def main():
    from bpy_extras.object_utils import world_to_camera_view
    mode = ARGS[0]; sc = setup(50 if mode == "stills" else 100)
    sun = bpy.data.objects["sun"]; sun.data.energy = 3.2; sun.rotation_euler = (R(50), R(15), R(-30))
    bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, 0)); g = bpy.context.object; g.data.materials.append(studs("grass", (0.25, 0.68, 0.25), 1.6))
    rbox("carpet", (200, 4.2, 0.12), (0, 0, 0.06), studs("carpet", (0.8, 0.08, 0.08), 1.6), 0.01)
    pslots, plasers = build_base(PB, -1, (0.75, 0.3, 0.25), "ProW's Base")
    nslots, nlasers = build_base(NB, 1, (0.3, 0.5, 0.85), "NoobW's Base")
    for x, col in ((-22, (0.4, 0.7, 0.4)), (22, (0.85, 0.75, 0.3))): build_base(Vector((x, 10, 0)), -1, col, "Base"); build_base(Vector((x, -12, 0)), 1, col, "Base")
    lockpad = rbox("lockpad", (2.0, 1.4, 0.06), (PB.x, PB.y+3.6, 0.43), emis("lockm", (1, 0.85, 0.1), 0.8), 0.02)
    collect = rbox("collect", (2.0, 2.0, 0.06), (PAD.x, PAD.y, 0.43), emis("collm", (0.2, 1, 0.4), 1.2), 0.02)
    P = Char("pro", (0.62, 0.64, 0.68), (0.06, 0.06, 0.08), (0.08, 0.08, 0.1), "pro")
    N = Char("noob", (1.0, 0.78, 0.05), (0.1, 0.45, 1.0), (0.2, 0.72, 0.25), "noob")
    EL = strawberry_elephant(); TG, tarms = tung()
    NBS = []
    for k, p in enumerate(nslots[:3]): nb = noobini(); nb.location = p+Vector((0, 0, 0.35)); nb.rotation_euler = (0, 0, R(180)); nb.scale = (0.9,)*3; NBS.append((nb, p))
    for k, p in enumerate((pslots[1], pslots[2], pslots[5])):
        tr, _ = tralalero(); tr.location = p+Vector((0, 0, 0.35)); tr.scale = (0.75,)*3
    walkers = []
    for k in range(3):
        if k == 1: w, lg = tralalero(); walkers.append((w, lg))
        else: w = noobini(); walkers.append((w, None))
    cash = [cube("cash", (0.35, 0.18, 0.02), (0, 0, 0), mat("cashm", (0.3, 0.85, 0.35), 0.6), None) for _ in range(10)]
    dizzy = [cube("diz", (0.14, 0.14, 0.14), (0, 0, 0), emis("dizm", (1, 0.9, 0.2), 4.0), None, (R(45), R(45), 0)) for _ in range(4)]
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24
    CARRY = [ELE0.copy(), PB+Vector((0, -5.6, 0.4)), Vector((0, 0, 0)), NB+Vector((0, 6.0, 0.4)), NSLOT+Vector((0, 1.6, 0))]
    def along(path, u):
        segs = [(path[i+1]-path[i]).length for i in range(len(path)-1)]; tot = sum(segs); d = u*tot
        for i, sl in enumerate(segs):
            if d <= sl: return path[i].lerp(path[i+1], d/sl if sl else 0), path[i], path[i+1]
            d -= sl
        return path[-1], path[-2], path[-1]
    def frame(t):
        tt = t if t >= COLD else BONK+(t-HB)*0.8; hook = t < COLD
        # lasers
        lon = tt < UNLOCK
        for lz in plasers: lz.hide_render = not lon or (UNLOCK-0.6 < tt < UNLOCK and int(tt*16) % 2 == 0)
        for lz in nlasers: lz.hide_render = not (tt >= T[4]+D[4])
        # ---- PRO ----
        HOME = BONK+0.05; ydz = 0
        if tt < T[3]+D[3]:
            yaw = yaw_to(PRO0, Vector((0.5, -4, 0))); aL, aR = (-20, 0, -15), (-20, 0, 15); ex = "smug"
            if T[1] <= tt < T[2]: aR = (-100+wob(tt, 5, 10), 0, 40); ex = "happy"
            if T[3] <= tt: yaw = yaw_to(PRO0, PAD)
            P.pose(tuple(PRO0), yaw, armL=aL, armR=aR); P.set_expr(ex)
        elif tt < T[5]:  # standing on COLLECT, holding E, money rain, eyes closed in bliss
            u = ramp(tt, T[3]+D[3], HOLDE); pos = PRO0.lerp(PAD, ease(u)); bob = 0.08*abs(math.sin(tt*10)) if tt > HOLDE else 0
            P.pose(tuple(pos), yaw_to(PAD, Vector((PAD.x, -4, 0))) if u >= 1 else yaw_to(PRO0, PAD), armL=(-150, 0, -30) if tt > HOLDE else (0, 0, 0), armR=(-150, 0, 30) if tt > HOLDE else (0, 0, 0), bob=bob); P.set_expr("happy" if tt < T[4]+D[4] else "shock")
        elif tt < BONK:  # chase
            u = ramp(tt, T[5]+0.2, BONK); path = [PAD, PB+Vector((0.6, -5.6, 0.4)), NB+Vector((0.4, 6.8, 0.4))]; pos, a, b = along(path, ease(u) if u < 1 else 1); s_ = tt*15
            P.pose(tuple(pos), yaw_to(a, b), armL=(45*math.sin(s_), 0, -8), armR=(-45*math.sin(s_), 0, 8), legL=45*math.sin(s_), legR=-45*math.sin(s_), lean=14, bob=0.1*abs(math.sin(s_))); P.set_expr("angry")
        else:  # BONK: flies back onto the carpet, dazed
            u = clamp((tt-BONK)/0.7); a_ = NB+Vector((0.4, 6.8, 0.4)); pos = a_.lerp(LANDP, ease(u)); z = 2.6*math.sin(math.pi*min(1, u))
            P.pose((pos.x, pos.y, 0), yaw_to(LANDP, a_), armL=(-170, 0, -30), armR=(-170, 0, 30), legL=-20, legR=10, lean=-88 if u >= 1 else -88*u, bob=0.32 if u >= 1 else 0)
            P.root.location.z = z+(0.0 if u < 1 else 0.12); P.set_expr("shock" if u < 1 else "sad"); P.head.rotation_euler = (0, R(wob(tt, 4, 10)), 0)
        # ---- NOOB ----
        if tt < GRAB-0.9:
            look = PRO0 if tt < T[3] else PAD; yaw = yaw_to(NOOB0, look); aR = (-95, 0, 10) if T[2] <= tt < T[3] else (-10, 0, 8)
            N.pose(tuple(NOOB0), yaw, armL=(-10, 0, -8), armR=aR); N.set_expr("lock" if tt < T[3] else "smug")
        elif tt < GRAB:  # tiptoe in
            u = ramp(tt, GRAB-0.9, GRAB); a_ = NOOB0; b_ = ELE0+Vector((0, -2.3, -0.45)); pos = a_.lerp(b_, ease(u)); s_ = tt*12
            N.pose(tuple(pos), yaw_to(a_, b_), armL=(-40, 0, -20), armR=(-40, 0, 20), legL=25*math.sin(s_), legR=-25*math.sin(s_), lean=10); N.set_expr("smug")
        else:  # carry the elephant home
            u = ramp(tt, GRAB+0.5, BONK-0.6); pos, a, b = along(CARRY[1:]+[NSLOT+Vector((0.9, 0.6, 0))], u) if tt > GRAB+0.5 else (ELE0+Vector((0, -2.3, -0.45)), ELE0, PB+Vector((0, -5.6, 0))); s_ = tt*11
            moving = GRAB+0.5 < tt < BONK-0.6
            if tt >= BONK-0.6: pos = NSLOT+Vector((1.6, 1.2, 0)); a, b = pos, pos+Vector((0, -1, 0))
            yaw = yaw_to(a, b) if moving else (yaw_to(pos, Vector((2.6, -2.0, 0))) if tt > BONK-0.6 else 180)
            hold = tt < BONK-0.6
            N.pose((pos.x, pos.y, 0), yaw, armL=(-175 if hold else -20, 0, -12), armR=(-175 if hold else -100, 0, 12), legL=30*math.sin(s_)*moving, legR=-30*math.sin(s_)*moving, bob=0.05*abs(math.sin(s_))*moving)
            N.root.location.z = 0.4 if pos.y > PB.y-5.2 or pos.y < NB.y+5.2 else 0.0; N.set_expr("happy" if tt < T[7] else "smug")
        f = min(int(t*FPS), len(AMP["noob"])-1); N.mouth(AMP["noob"][f], (t % 3.2) < 0.08); P.mouth(AMP["pro"][f])
        bpy.context.view_layer.update()
        # ---- elephant ----
        if tt < GRAB: EL.location = ELE0; EL.rotation_euler = (0, 0, R(180+wob(tt, 1, 6))); EL.scale = (1, 1, 1)
        elif tt < BONK-0.6:
            hp = (N.hand["L"].matrix_world.translation+N.hand["R"].matrix_world.translation)/2; lift = ease(ramp(tt, GRAB, GRAB+0.5))
            EL.location = ELE0.lerp(hp+Vector((0, 0, 0.15)), lift); EL.scale = (lerp(1, 0.58, lift),)*3; EL.rotation_euler = (R(wob(tt, 10, 4)), 0, N.root.rotation_euler.z+R(90))
        else: EL.location = NSLOT; EL.rotation_euler = (0, 0, R(0)); EL.scale = (1, 1, 1)
        # ---- tung: swings the bat at BONK ----
        k = tt-BONK; sw = (-60 if k < -0.35 else (-160 if k < -0.05 else lerp(-160, 20, clamp((k+0.05)/0.12)))) if -0.6 < k < 1.0 else -15
        TG.location = TUNG+Vector((0, 0, 0.12*abs(math.sin(tt*11)) if CHANT <= tt < BONK or hook else 0)); TG.rotation_euler = (0, 0, R(yaw_to(TUNG, NB+Vector((0.4, 9, 0))) if tt < BONK+1.0 else yaw_to(TUNG, Vector((2.6, -2.0, 0)))))
        tarms[1].rotation_euler = (R(sw), 0, R(-20)); tarms[-1].rotation_euler = (R(-10+(80 if tt > T[7] else 0)*abs(math.sin(tt*6))), 0, R(10))
        # ---- walkers on the carpet ----
        for i, (w, lg) in enumerate(walkers):
            x = ((tt*2.2+i*16) % 60)-30
            if i == 1 and TRALA-1.0 <= tt < T[5]+0.5: x = 3.2-(tt-TRALA+1.0)*1.4
            w.location = (x, (0.8 if i % 2 else -0.8), 0.12); w.rotation_euler = (0, 0, R(90)); w.scale = (0.7 if lg is None else 0.6,)*3
            if lg:
                for j, l_ in enumerate(lg): l_.rotation_euler = (R(25*math.sin(tt*8+j*2.1)), 0, 0)
        for k_, (nb, p) in enumerate(NBS): hop = max(0, math.sin((tt-NOOBINI)*9-k_*0.6))*0.5 if NOOBINI <= tt < NOOBINI+1.4 else 0; nb.location = p+Vector((0, 0, 0.35+hop))
        # cash rain + dizzy
        for i, cs in enumerate(cash):
            on = HOLDE <= tt < T[5]; cs.hide_render = not on
            if on: ph_ = ((tt-HOLDE)*1.3+i*0.1) % 1; cs.location = PAD+Vector((0.6*math.sin(i*2.3), 0.6*math.cos(i*1.7), 4.0-3.6*ph_)); cs.rotation_euler = (tt*3+i, tt*2+i, i)
        ph = P.head.matrix_world.translation
        for i, dz in enumerate(dizzy):
            on = tt >= BONK+0.7; dz.hide_render = not on; a_ = tt*6+i*1.57; dz.location = ph+Vector((0.45*math.cos(a_), 0.45*math.sin(a_), 0.5))
        bpy.context.view_layer.update()
        # ---- CAMERA ----
        ph = P.head.matrix_world.translation; nh = N.head.matrix_world.translation; eh = EL.matrix_world.translation
        def push(a, b, u): return Vector(a).lerp(Vector(b), ease(u))
        if hook or BONK-0.45 <= t < T[6]-0.05:  # side wide at the noob's base: TUNG TUNG TUNG
            loc = Vector((5.6, 1.4, 2.5)); tgt = Vector((0.8, -5.8, 2.0)); lens = 20
        elif t < T[2]-0.05:  # the pro's base, lasers on, flexing the Strawberry Elephant
            u = ramp(t, COLD, T[2]); loc = push((1.2, -1.0, 2.4), (0.8, 0.2, 2.4), u); tgt = Vector((-0.9, 8.6, 1.8)); lens = 21
        elif t < T[3]-0.05:  # noob at the door: your lock ran out
            u = ramp(t, T[2], T[3]); loc = push((3.0, 7.2, 2.5), (3.3, 6.6, 2.4), u); tgt = nh+Vector((0, 0, -0.6)); lens = 24
        elif t < HOLDE-0.05:  # pro: then I'll just hold E
            u = ramp(t, T[3], HOLDE); loc = push((-0.2, 3.8, 2.6), (-0.6, 4.4, 2.5), u); tgt = ph+Vector((0, 0, -0.6)); lens = 24
        elif t < GRAB+0.6:  # wrong pad: COLLECT, money rain; the noob sneaks in behind
            u = ramp(t, HOLDE, GRAB+0.6); loc = push((6.4, 4.0, 3.0), (6.0, 4.4, 2.9), u); tgt = Vector((1.6, 7.4, 1.4)); lens = 18
        elif t < T[5]-0.05:  # the noob walks off with it toward us
            loc = nh+Vector((-3.0, -5.2, -0.3)); tgt = nh+Vector((0, 0, 0.8)); lens = 22
        elif t < BONK-0.45:  # the chase, tracking
            loc = ph+Vector((6.0, 1.0, 0.4)); tgt = ph+Vector((0, -1.0, -0.4)); lens = 20
        elif t < T[7]-0.05:  # dazed on the carpet
            u = ramp(t, T[6], T[7]); loc = ph+Vector((0.8, -2.6, 2.3)); tgt = ph+Vector((0, 0, -0.2)); lens = 24
        else:  # the noob home with his new elephant, Tung waving
            u = ramp(t, T[7], END); loc = push((-3.8, -4.4, 3.0), (-3.4, -4.9, 2.9), u); tgt = NB+Vector((0.6, 1.4, 1.9)); lens = 22
        for t0, a0 in ((UNLOCK, .06), (GRAB, .06), (BONK, .2)):
            if t0 <= t < t0+0.45 and not hook: a_ = a0*(1-(t-t0)/0.45)**2; loc = loc+Vector((math.sin(t*97)*a_, math.sin(t*71)*a_, math.sin(t*83)*a_))
        if hook and 0.3 <= t < 0.75: a_ = .2*(1-(t-0.3)/0.45)**2; loc = loc+Vector((math.sin(t*97)*a_, 0, math.sin(t*83)*a_))
        cam.location = loc; cam.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = lens
        bpy.context.view_layer.update()
        pts = {"pro": ph+Vector((0, 0, 0.55)), "noob": nh+Vector((0, 0, 0.55)), "ele": eh+Vector((0, 0, 3.1 if tt < GRAB else 2.3)), "base": PB+Vector((0, -5.2, 7.4)), "pad": PAD+Vector((0, 0, 0.2))}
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
