"""NOOB W Ep8 — Grow a Garden 2: the pro leaves his garden at night... python3 scene8.py stills t1,t2 | frames a b"""
import bpy, math, sys, os, json, random
from mathutils import Vector, Euler
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from base import *
from world import text3d
from blocky import mat, rbox
TL = json.load(open(os.path.join(HERE, "timeline.json"))); L = {int(k): v for k, v in TL["lines"].items()}; D = {int(k): v for k, v in TL["dur"].items()}; EV = TL["ev"]; END = TL["end"]
AMP = json.load(open(os.path.join(HERE, "amp.json")))
COLD, NIGHT, LEAVE, UNLOCK, GRAB, SIT, WHERE, MOON = (EV[k] for k in ("cold_end", "night", "leave", "unlock", "grab", "sit", "where", "moon"))
T = [L[i] for i in range(11)]
R = math.radians
PRO0 = Vector((-1.6, -1.8, 0)); NOOB0 = Vector((-3.2, -6.9, 0)); FRUIT0 = Vector((1.3, -0.6, 0)); GATE = Vector((0, -5.0, 0)); OUTSIDE = Vector((0, -7.2, 0))
SHOP = Vector((-13.0, -12.0, 0)); SHOPSPOT = Vector((-13.0, -14.3, 0)); NGATE = Vector((15.0, -5.0, 0)); NSEAT = Vector((14.6, -1.2, 0))
def wob(t, f, a, ph=0): return a*math.sin(t*f+ph)
def yaw_to(a, b): v = b-a; return math.degrees(math.atan2(v.x, -v.y))
def cube(name, size, loc, m, parent=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.name = name; o.scale = size; o.data.materials.append(m)
    if parent: o.parent = parent
    return o
def cyl(name, r, depth, loc, m, parent=None, rot=(0, 0, 0), v=16):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, vertices=v, location=(0, 0, 0)); o = bpy.context.object; o.name = name; o.data.materials.append(m)
    if parent: o.parent = parent
    o.location = loc; o.rotation_euler = rot; return o
def every(o): return [o]+list(o.children_recursive)
def set_vis(objs, on):
    for o in objs: o.hide_render = not on

def studs(name, base, scale=1.7, rough=0.7):
    """Roblox-style studded surface: little raised circles on a grid (procedural)."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = rough
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale, scale, scale)
    fr = nt.nodes.new("ShaderNodeVectorMath"); fr.operation = "FRACTION"; sb = nt.nodes.new("ShaderNodeVectorMath"); sb.operation = "SUBTRACT"; sb.inputs[1].default_value = (0.5, 0.5, 0.5)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); com = nt.nodes.new("ShaderNodeCombineXYZ"); ln = nt.nodes.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"
    lt = nt.nodes.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = 0.27
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.inputs[6].default_value = (*base, 1); mix.inputs[7].default_value = (*(min(1, c*1.18) for c in base), 1)
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.35
    L_ = nt.links.new
    L_(tc.outputs["Object"], mp.inputs[0]); L_(mp.outputs[0], fr.inputs[0]); L_(fr.outputs[0], sb.inputs[0]); L_(sb.outputs[0], sep.inputs[0])
    L_(sep.outputs[0], com.inputs[0]); L_(sep.outputs[1], com.inputs[1]); L_(com.outputs[0], ln.inputs[0]); L_(ln.outputs[1], lt.inputs[0])
    L_(lt.outputs[0], mix.inputs[0]); L_(mix.outputs[2], b.inputs["Base Color"]); L_(lt.outputs[0], bump.inputs["Height"]); L_(bump.outputs[0], b.inputs["Normal"]); return m

def npc_sam():
    root = empty("sam"); skin = mat("samsk", (0.93, 0.78, 0.62), 0.6); ov = mat("samov", (0.22, 0.45, 0.78), 0.6); boot = mat("samb", (0.08, 0.08, 0.08), 0.5); straw = mat("straw", (0.78, 0.62, 0.32), 0.85)
    for s in (-1, 1): rbox("saml", (0.48, 0.5, 1.0), (s*0.26, 0, 0.5), ov, 0.05, root); rbox("samboot", (0.5, 0.56, 0.18), (s*0.26, -0.02, 0.09), boot, 0.04, root)
    rbox("samt", (1.0, 0.52, 1.0), (0, 0, 1.5), skin, 0.06, root); rbox("samov", (1.02, 0.54, 0.62), (0, 0, 1.3), ov, 0.05, root)
    for s in (-1, 1): rbox("samstrap", (0.12, 0.56, 0.5), (s*0.3, 0, 1.78), ov, 0.02, root); rbox("sama", (0.46, 0.46, 1.0), (s*0.74, 0, 1.5), skin, 0.06, root)
    h = rbox("samh", (0.78, 0.7, 0.68), (0, 0, 2.38), skin, 0.2, root); h.modifiers["bv"].segments = 6
    blk = mat("samblk", (0.03, 0.03, 0.03), 0.3); wh = mat("samwh", (1, 1, 1), 0.3)
    for s in (-1, 1): sph("same", (s*0.15, -0.352, 2.48), (0.05, 0.02, 0.07), blk, root); cube("sambr", (0.13, 0.02, 0.03), (s*0.15, -0.352, 2.6), blk, root, (0, R(s*-15), 0))
    rbox("samgo", (0.42, 0.03, 0.17), (0, -0.35, 2.25), blk, 0.07, root); rbox("samgw", (0.36, 0.03, 0.11), (0, -0.362, 2.27), wh, 0.05, root)
    cyl("hatb", 0.72, 0.05, (0, 0, 2.75), straw, root, v=24); cyl("hatc", 0.4, 0.35, (0, 0, 2.92), straw, root, v=24); cyl("hatband", 0.41, 0.08, (0, 0, 2.8), mat("hatbd", (0.4, 0.22, 0.1), 0.6), root, v=24)
    return root

def build_world():
    random.seed(8)
    bpy.ops.mesh.primitive_plane_add(size=300, location=(0, 0, 0)); g = bpy.context.object; g.data.materials.append(studs("grass", (0.25, 0.62, 0.2), 1.6))
    soil = studs("soil", (0.42, 0.26, 0.13), 1.6, 0.9); wood = studs("wood", (0.36, 0.22, 0.12), 2.2, 0.8)
    def plot(cx, cy, sx, sy, name):
        rbox(name+"soil", (sx, sy, 0.2), (cx, cy, 0.1), soil, 0.02)
        posts = []
        for side in range(4):
            if side < 2: y = cy+(sy/2+0.4)*(1 if side else -1); xs = [cx-sx/2-0.4+i*((sx+0.8)/6) for i in range(7)]; pts = [(x, y) for x in xs]
            else: x = cx+(sx/2+0.4)*(1 if side == 3 else -1); ys = [cy-sy/2-0.4+i*((sy+0.8)/5) for i in range(6)]; pts = [(x, y) for y in ys]
            for i, (x, y) in enumerate(pts):
                gate = side == 0 and abs(x-cx) < 1.4
                if not gate: rbox("post", (0.3, 0.3, 1.5), (x, y, 0.75), wood, 0.03)
                if i < len(pts)-1:
                    x2, y2 = pts[i+1]; mx, my = (x+x2)/2, (y+y2)/2
                    if side == 0 and abs(mx-cx) < 1.6: continue
                    for z in (0.55, 1.15): rbox("rail", (abs(x2-x)+0.1 if side < 2 else 0.18, abs(y2-y)+0.1 if side >= 2 else 0.18, 0.18), (mx, my, z), wood, 0.03)
        return
    plot(0, 0, 11, 9, "pro"); plot(15, 0, 8, 8, "noob"); plot(-15, 2, 8, 8, "rnd")
    # sign posts with names
    for (x, y, txt) in ((-2.4, -5.6, "ProW's Garden"), (12.6, -4.6, "NoobW's Garden")):
        rbox("signpost", (0.18, 0.18, 1.6), (x, y, 0.8), wood, 0.02); rbox("signb", (2.3, 0.15, 0.8), (x, y, 1.7), wood, 0.03)
        text3d(txt, (x, y-0.09, 1.7), 0.26, mat("signtxt", (1, 1, 1), 0.4, 0.3), rot=(R(90), 0, 0))
    # Candy Blossom (blocky purple twisty trunk, light-blue cube canopy)
    trunk = studs("cbtrunk", (0.66, 0.55, 0.88), 2.5); canopy = studs("cbcan", (0.45, 0.82, 1.0), 2.0, 0.6)
    tx, ty = 3.0, 1.6
    for i, (dx, dy) in enumerate(((0, 0), (0.25, 0.1), (0.45, 0.0), (0.4, -0.2), (0.15, -0.3), (-0.15, -0.2), (-0.35, 0.05))):
        rbox("cbt", (0.65, 0.65, 0.75), (tx+dx, ty+dy, 0.35+i*0.7), trunk, 0.04)
    for k in range(4): rbox("cbbr", (0.5, 0.5, 0.5), (tx-0.6-0.4*k, ty+0.1, 3.4+0.45*k), trunk, 0.04); rbox("cbbr2", (0.5, 0.5, 0.5), (tx+0.5+0.4*k, ty-0.1, 3.6+0.4*k), trunk, 0.04)
    for (dx, dy, dz, sx, sy, sz) in ((-2.0, 0, 5.4, 2.4, 2.2, 1.4), (1.9, 0, 5.6, 2.6, 2.3, 1.5), (0, 0.4, 6.2, 2.4, 2.4, 1.3), (-0.6, -0.3, 5.0, 1.6, 1.6, 1.0), (0.9, 0.5, 5.2, 1.7, 1.6, 1.0), (-2.6, 0.2, 4.5, 1.0, 1.0, 1.0), (2.8, -0.2, 4.7, 1.0, 1.0, 1.0)):
        rbox("cbc", (sx, sy, sz), (tx+dx, ty+dy, dz), canopy, 0.05)
    # small crops: carrots + blueberry bushes + strawberries
    leaf = mat("crleaf", (0.2, 0.62, 0.18), 0.7); car = mat("carrot", (1.0, 0.5, 0.1), 0.5); bb = mat("bberry", (0.25, 0.3, 0.9), 0.4); sb_ = mat("sberry", (0.95, 0.15, 0.18), 0.4)
    for i in range(5):
        for j in range(2):
            x, y = -4.2+i*0.9, 2.6+j*1.0; rbox("cl", (0.12, 0.12, 0.45), (x, y, 0.42), leaf, 0.02); rbox("ct", (0.22, 0.22, 0.2), (x, y, 0.22), car, 0.03)
    for (x, y) in ((-4.0, -2.8), (-2.8, -3.4), (4.2, -3.0)):
        sph("bush", (x, y, 0.6), (0.55, 0.55, 0.45), leaf, None, 10)
        for k in range(5): sph("bbf", (x+0.4*math.cos(k*1.3), y+0.4*math.sin(k*1.3), 0.6+0.2*math.sin(k)), (0.1, 0.1, 0.1), bb if x < 0 else sb_, None, 8)
    for i in range(4):
        x, y = 13.0+i*1.1, 2.4; rbox("ncl", (0.12, 0.12, 0.45), (x, y, 0.42), leaf, 0.02); rbox("nct", (0.22, 0.22, 0.2), (x, y, 0.22), car, 0.03)
    # stalls (Seed Shop: blue/white awning + Sam; Sell Stuff: red/white awning)
    def stall(cx, cy, c1, c2, label):
        for dx in (-2.0, 2.0):
            for dy in (-0.9, 0.9): rbox("sp", (0.22, 0.22, 2.9), (cx+dx, cy+dy, 1.45), wood, 0.02)
        rbox("scounter", (4.4, 0.45, 1.1), (cx, cy-0.95, 0.55), wood, 0.03); rbox("stop", (4.6, 0.6, 0.12), (cx, cy-0.95, 1.12), wood, 0.03)
        for k in range(8): cube("awn", (0.6, 2.4, 0.12), (cx-2.1+k*0.6, cy-0.15, 3.0+0.25*(k % 2 == 0)*0), mat(label+str(k % 2), c1 if k % 2 == 0 else c2, 0.6), None, (R(-14), 0, 0))
        rbox("ssign", (2.2, 0.18, 1.2), (cx-3.6, cy-1.2, 1.4), wood, 0.03); rbox("ssp", (0.2, 0.2, 1.2), (cx-3.6, cy-1.2, 0.5), wood, 0.02)
        text3d(label, (cx-3.6, cy-1.31, 1.4), 0.36, mat("stxt", (1, 1, 1), 0.4, 0.3), rot=(R(90), 0, 0))
    stall(SHOP.x, SHOP.y, (0.18, 0.45, 0.95), (0.97, 0.97, 0.97), "SEED SHOP"); stall(-24, 3.5, (0.9, 0.12, 0.12), (0.97, 0.97, 0.97), "SELL STUFF")
    sam = npc_sam(); sam.location = (SHOP.x, SHOP.y+0.2, 0)
    for i in range(40):
        a = random.uniform(0, 6.283); r = random.uniform(38, 80); tree(r*math.cos(a), r*math.sin(a), random.uniform(1.0, 1.6), i)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=5, location=(-40, 110, 55)); moon = bpy.context.object; moon.data.materials.append(mat("moon", (0.85, 0.85, 1.0), 0.5, 0.0))
    stars = []
    for i in range(80):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.35, segments=6, ring_count=4, location=(random.uniform(-150, 150), random.uniform(110, 160), random.uniform(25, 110))); o = bpy.context.object
        o.data.materials.append(bpy.data.materials.get("star") or mat("star", (1, 1, 1), 0.5, 0.0)); stars.append(o)
    return sam, moon

def giant_fruit():
    root = empty("fruit"); gold = mat("gold_f", (1.0, 0.72, 0.15), 0.25); gold.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.85
    gold.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1.0, 0.6, 0.1, 1); gold.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.25
    body = rbox("fb", (2.3, 2.3, 2.1), (0, 0, 1.05), gold, 0.75, root); body.modifiers["bv"].segments = 6
    lf = studs("cbleaf", (0.45, 0.82, 1.0), 3.0)
    for k in range(5): o = rbox("fleaf", (0.8, 0.28, 0.12), (0.45*math.cos(k*1.256), 0.45*math.sin(k*1.256), 2.2), lf, 0.04, root); o.rotation_euler = (0, R(20), k*1.256)
    rbox("fstem", (0.16, 0.16, 0.45), (0, 0, 2.35), mat("fstemm", (0.5, 0.38, 0.75), 0.6), 0.03, root)
    spark = mat("spark", (1, 0.9, 0.5), 0.3, 6.0); S = []
    for k in range(14): S.append(cube("spk", (0.09, 0.09, 0.09), (0, 0, 0), spark, root, (R(45), R(45), 0)))
    moonm = mat("moonlit", (0.75, 0.4, 1.0), 0.3, 0.0); halo = sph("fhalo", (0, 0, 1.05), (1.45, 1.45, 1.35), moonm, root, 24)
    halo.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.0
    return root, body, S, halo, moonm

def main():
    from bpy_extras.object_utils import world_to_camera_view
    mode = ARGS[0]; sc = setup(50 if mode == "stills" else 100)
    sun = bpy.data.objects["sun"]; nt = sc.world.node_tree; bg = [n for n in nt.nodes if n.type == "BACKGROUND"][0]; ramp_ = [n for n in nt.nodes if n.type == "VALTORGB"][0]
    sam, moon = build_world()
    fr, fbody, SPK, halo, moonm = giant_fruit()
    P = Char("pro", (0.62, 0.64, 0.68), (0.06, 0.06, 0.08), (0.08, 0.08, 0.1), "pro")
    N = Char("noob", (1.0, 0.78, 0.05), (0.1, 0.45, 1.0), (0.2, 0.72, 0.25), "noob")
    ml = bpy.data.lights.new("moonl", "SUN"); ml.angle = R(2); ml.color = (0.55, 0.6, 1.0); mo = bpy.data.objects.new("moonl", ml); sc.collection.objects.link(mo); mo.rotation_euler = (R(55), R(-15), R(200))
    fl = bpy.data.lights.new("fruitl", "POINT"); fl.color = (1.0, 0.75, 0.3); flo = bpy.data.objects.new("fruitl", fl); sc.collection.objects.link(flo)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24

    def walk_pose(C, a, b, u, t, speed=9, arms=None):
        pos = a.lerp(b, ease(u)); m = 0 < u < 1; s_ = t*speed
        C.pose(tuple(pos), yaw_to(a, b), armL=arms[0] if arms else (32*math.sin(s_)*m, 0, -8), armR=arms[1] if arms else (-32*math.sin(s_)*m, 0, 8), legL=32*math.sin(s_)*m, legR=-32*math.sin(s_)*m, bob=0.06*abs(math.sin(s_))*m)
        return pos
    # noob carry path: fruit -> gate -> along the path -> own gate -> seat
    CARRY = [FRUIT0+Vector((0, -1.6, 0)), GATE+Vector((0, -0.6, 0)), Vector((6, -7.0, 0)), NGATE+Vector((-0.4, -1.2, 0)), NGATE, NSEAT+Vector((0, -1.4, 0))]
    def along(path, u):
        segs = [(path[i+1]-path[i]).length for i in range(len(path)-1)]; tot = sum(segs); d = u*tot
        for i, sl in enumerate(segs):
            if d <= sl: return path[i].lerp(path[i+1], d/sl if sl else 0), path[i], path[i+1]
            d -= sl
        return path[-1], path[-2], path[-1]

    def frame(t):
        tt = t if t >= COLD else GRAB+0.55*(SIT-GRAB)+0.6*t  # hook = mid-heist flash-forward
        hook = t < COLD
        # ---- day -> night ----
        n = ease(ramp(tt, NIGHT-0.4, NIGHT+1.6)); sun.data.energy = lerp(3.2, 0.0, n); sun.data.color = (1.0, lerp(0.85, 0.5, n), lerp(0.7, 0.4, n)); sun.rotation_euler = (R(lerp(62, 80, n)), R(10), R(-40))
        ml.energy = lerp(0.0, 1.6, n); bg.inputs[1].default_value = lerp(1.1, 0.55, n)
        ramp_.color_ramp.elements[0].color = (lerp(1.0, 0.25, n), lerp(0.7, 0.15, n), lerp(0.55, 0.45, n), 1); ramp_.color_ramp.elements[1].color = (lerp(0.35, 0.05, n), lerp(0.55, 0.06, n), lerp(0.95, 0.25, n), 1)
        moon.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 3.0*n; bpy.data.materials["star"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 6.0*n
        # ---- PRO ----
        if tt < LEAVE:
            yaw = yaw_to(PRO0, Vector((-0.3, -6.0, 0))); aL, aR, ex = (-20, 0, -15), (-20, 0, 15), "smug"
            if T[1] <= tt < T[2]: aR = (-100+wob(tt, 5, 10), 0, 30)  # presenting the fruit
            if T[3] <= tt < T[4]: aL = (-80, 0, -20); aR = (-80, 0, 20); ex = "happy"
            if tt >= T[4]: yaw = yaw_to(PRO0, GATE); aR = (-110, 0, 10)
            P.pose(tuple(PRO0), yaw, armL=aL, armR=aR); P.set_expr(ex)
        elif tt < T[6]-0.3:  # speedrun to the shop
            u = ramp(tt, LEAVE, T[6]-0.3); path = [PRO0, GATE, OUTSIDE, SHOPSPOT]; pos, a, b = along(path, ease(u)); s_ = tt*15
            P.pose(tuple(pos), yaw_to(a, b), armL=(45*math.sin(s_), 0, -8), armR=(-45*math.sin(s_), 0, 8), legL=45*math.sin(s_), legR=-45*math.sin(s_), lean=14, bob=0.1*abs(math.sin(s_))); P.set_expr("happy")
        elif tt < T[6]+D[6]+0.1:  # at Sam's
            P.pose(tuple(SHOPSPOT), yaw_to(SHOPSPOT, SHOP), armL=(-150, 0, -30), armR=(-150, 0, 30), bob=0.1*abs(math.sin(tt*12))); P.set_expr("happy")
        elif tt < T[7]:
            u = ramp(tt, T[6]+D[6]+0.1, T[7]); P.pose(tuple(SHOPSPOT.lerp(PRO0+Vector((0.4, 0.6, 0)), ease(u))), yaw_to(SHOPSPOT, PRO0), lean=15); P.set_expr("happy")
        else:
            panic = tt >= WHERE; yaw = yaw_to(PRO0, Vector((-1.1, -6.6, 0)))+15 if tt < T[8] else yaw_to(PRO0, NSEAT)
            aL, aR = ((-170, 0, -40), (-170, 0, 40)) if panic and tt < T[8] else ((-20, 0, -10), (-20, 0, 10))
            if T[9] <= tt < T[10]: aR = (-95, 0, 0); aL = (-150+wob(tt, 14, 20), 0, -30)
            if tt >= T[10]: aL, aR = (-160, 0, -20), (-160, 0, 20)
            P.pose(tuple(PRO0+Vector((0.4, 0.6, 0))), yaw, armL=aL, armR=aR, bob=0.25*abs(math.sin(tt*9)) if WHERE <= tt < WHERE+1.0 else 0)
            P.set_expr("shock" if panic and tt < T[10] else ("sad" if tt >= T[10] else "smug"))
        # ---- NOOB + FRUIT ----
        carry = GRAB <= tt
        if tt < GRAB-0.3:
            look = PRO0 if tt < LEAVE+1 else Vector((0, -12, 0))
            if T[5] <= tt: look = Vector((-1.5, -10, 0))
            yaw = yaw_to(NOOB0, look); ex = "happy" if tt < T[2] else ("lock" if tt < LEAVE else "smug")
            N.pose(tuple(NOOB0), yaw, armL=(-60, 0, -10) if tt < LEAVE else (-10, 0, -8), armR=(-60, 0, 10) if tt < LEAVE else (-10, 0, 8), lean=8 if tt < LEAVE else 0); N.set_expr(ex)
        elif tt < GRAB:  # sneaks to the fruit
            u = ramp(tt, GRAB-0.3, GRAB); pos = NOOB0.lerp(CARRY[0], ease(u)); N.pose(tuple(pos), yaw_to(NOOB0, CARRY[0]), lean=10); N.set_expr("smug")
        elif tt < SIT:
            u = ramp(tt, GRAB, SIT); lift = ramp(tt, GRAB, GRAB+0.5); pos, a, b = along(CARRY, ramp(tt, GRAB+0.5, SIT)); s_ = tt*11
            N.pose(tuple(pos), yaw_to(a, b) if tt > GRAB+0.5 else yaw_to(CARRY[0], FRUIT0), armL=(-175, 0, -12), armR=(-175, 0, 12), legL=30*math.sin(s_)*(tt > GRAB+0.5), legR=-30*math.sin(s_)*(tt > GRAB+0.5), sq=1-0.08*abs(math.sin(s_)), bob=0.05*abs(math.sin(s_)))
            N.set_expr("smug")
        else:  # chilling on top of the fruit
            N.pose(tuple(NSEAT+Vector((0, 0, 2.05))), yaw_to(NSEAT, PRO0)+(10 if tt < T[10] else -5), armL=(-15, 0, -25), armR=(-15 if tt < T[10] else -100, 0, 25), legL=-85, legR=-80)
            N.root.location.z = 2.05-0.75; N.set_expr("happy" if tt < T[10] else "smug")
        f = min(int(t*FPS), len(AMP["noob"])-1); N.mouth(AMP["noob"][f], (t % 3.2) < 0.08); P.mouth(AMP["pro"][f])
        bpy.context.view_layer.update()
        if not carry: fr.location = FRUIT0; fr.rotation_euler = (0, 0, R(20)); fr.scale = (1, 1, 1)
        elif tt < SIT:
            hp = (N.hand["L"].matrix_world.translation+N.hand["R"].matrix_world.translation)/2; lift = ease(ramp(tt, GRAB, GRAB+0.5))
            fr.location = FRUIT0.lerp(hp+Vector((0, 0, -0.35)), lift); fr.rotation_euler = (R(wob(tt, 11, 4)), R(wob(tt, 9, 5)), N.root.rotation_euler.z); fr.scale = (0.9, 0.9, 0.9)
        else: fr.location = NSEAT; fr.rotation_euler = (0, 0, R(10)); fr.scale = (1, 1, 1)
        for k, sp in enumerate(SPK):
            a = tt*1.3+k*0.45; sp.location = (1.5*math.cos(a+k), 1.5*math.sin(a*1.1+k), 1.0+1.1*math.sin(a*0.7+k*2)); sp.scale = (0.09*(1+0.5*math.sin(tt*9+k)),)*3
        ml_ = ramp(tt, MOON, MOON+0.6); halo.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.22*ml_; halo.hide_render = ml_ <= 0
        moonm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.7*ml_
        flo.location = fr.matrix_world.translation+Vector((0, -1.5, 1.4)); fl.energy = 180+60*math.sin(tt*5)+500*ml_; fl.color = (lerp(1, 0.75, ml_), lerp(0.75, 0.45, ml_), lerp(0.3, 1.0, ml_))
        sam.rotation_euler = (0, 0, R(wob(tt, 1.3, 4)))
        bpy.context.view_layer.update()
        # ---- CAMERA ----
        ph = P.head.matrix_world.translation; nh = N.head.matrix_world.translation; fp = fr.matrix_world.translation
        def push(a, b, u): return Vector(a).lerp(Vector(b), ease(u))
        if hook:  # noob waddles toward us with the stolen fruit, the pro clueless at the shop behind
            loc = nh+Vector((4.8, -1.7, 0.3)); tgt = nh+Vector((0, 0, 0.45)); lens = 22
        elif t < T[2]-0.05:  # pro flexing the fruit to chat (day)
            u = ramp(t, COLD, T[2]); loc = push((-0.8, -8.2, 2.6), (-0.6, -7.2, 2.5), u); tgt = Vector((0.2, -0.8, 1.7)); lens = 22
        elif t < T[3]-0.05:  # noob at the fence: night is coming
            u = ramp(t, T[2], T[3]); loc = push((-5.6, -10.2, 2.3), (-5.2, -9.6, 2.3), u); tgt = nh+Vector((0.3, 0, -0.8)); lens = 24
        elif t < LEAVE+0.2:  # pro: garden locks if I stand in it; night falls
            u = ramp(t, T[3], LEAVE); loc = push((-3.6, -9.4, 3.4), (-3.2, -8.6, 3.2), u); tgt = Vector((-0.4, -1.2, 1.9)); lens = 20
        elif t < UNLOCK+0.6:  # wide: he runs out the gate -> UNLOCKED
            u = ramp(t, LEAVE, UNLOCK+0.6); loc = push((7.5, -13.5, 4.2), (6.5, -13.0, 4.0), u); tgt = Vector((-2.0, -4.5, 1.2)); lens = 18
        elif t < GRAB+0.2:  # noob to camera: he left the garden
            u = ramp(t, UNLOCK+0.6, GRAB); loc = push((-2.0, -11.5, 2.2), (-2.3, -10.6, 2.2), u); tgt = nh+Vector((0, 0, -0.6)); lens = 26
        elif t < T[6]-0.1:  # the heist: lifts the giant fruit
            u = ramp(t, GRAB, T[6]); loc = push((-5.0, -9.5, 2.0), (-4.2, -10.0, 2.2), u); tgt = fp+Vector((0, 0, 0.2)); lens = 20
        elif t < T[6]+D[6]+0.25:  # Seed Shop with Sam
            u = ramp(t, T[6], T[6]+D[6]); loc = push((-7.6, -15.6, 2.5), (-8.2, -15.0, 2.45), u); tgt = Vector((-13.0, -13.4, 2.0)); lens = 22
        elif t < T[7]-0.05:  # waddling home with it
            u = ramp(t, T[6]+D[6]+0.25, T[7]); loc = push((9.0, -12.5, 2.4), (10.5, -12.0, 2.4), u); tgt = fp+Vector((0, 0, -0.3)); lens = 22
        elif t < T[8]-0.05:  # back: garden locked... where's my fruit?!
            k = t-WHERE; u = ramp(t, T[7], T[8]); loc = push((-1.2, -7.0, 2.4), (-1.0, -6.2, 2.4), u); tgt = ph+Vector((0, 0, -0.6)); lens = 24+(9*math.exp(-k*6) if k > 0 else 0)
        elif t < T[9]-0.05:  # noob sitting on it: what fruit?
            u = ramp(t, T[8], T[9]); loc = push((12.0, -8.6, 3.3), (12.4, -8.0, 3.3), u); tgt = Vector((14.4, -1.2, 2.4)); lens = 24
        elif t < T[10]-0.05:  # pro yelling, pointing
            u = ramp(t, T[9], T[10]); loc = push((3.4, -4.2, 2.4), (3.0, -3.6, 2.4), u); tgt = ph+Vector((-0.2, 0, -0.6)); lens = 24
        else:  # finders keepers + MOONLIT
            u = ramp(t, T[10], END); loc = push((11.0, -7.0, 3.0), (11.8, -6.6, 3.0), u); tgt = Vector((14.5, -1.2, 2.5)); lens = 22
        for t0, a0 in ((NIGHT, .06), (UNLOCK, .1), (WHERE, .18), (T[9], .1), (MOON, .1)):
            if t0 <= t < t0+0.45 and not hook: a_ = a0*(1-(t-t0)/0.45)**2; loc = loc+Vector((math.sin(t*97)*a_, math.sin(t*71)*a_, math.sin(t*83)*a_))
        cam.location = loc; cam.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = lens
        bpy.context.view_layer.update()
        pts = {"pro": ph+Vector((0, 0, 0.55)), "noob": nh+Vector((0, 0, 0.55)), "fruit": fp+Vector((0, 0, 2.5)), "garden": Vector((0, 0, 3.6)), "sam": Vector((SHOP.x, SHOP.y, 3.4))}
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
