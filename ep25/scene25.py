"""NOOB W 'In this town' Ep9 (kit style) — When it rains up.  python3 scene25.py stills t1,t2 | frames a b | gates"""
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
END = 50.0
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
    # ---- two skies: sunny, and the storm (purple-teal, glowing horizon) ----
    def sky(name, top, bot, strength):
        w = bpy.data.worlds.new(name); w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); N = nt.nodes; L = nt.links.new
        o = N.new("ShaderNodeOutputWorld"); tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Generated"], sp.inputs[0])
        dr = N.new("ShaderNodeValToRGB"); dr.color_ramp.elements[0].color = (*bot, 1); dr.color_ramp.elements[1].color = (*top, 1); dr.color_ramp.elements[0].position = 0.5; dr.color_ramp.elements[1].position = 0.85; L(sp.outputs["Z"], dr.inputs[0])
        bs = N.new("ShaderNodeBackground"); bs.inputs["Strength"].default_value = strength; L(dr.outputs[0], bs.inputs[0]); L(bs.outputs[0], o.inputs[0]); return w
    SUNNY = sky("sunny", (0.2, 0.45, 0.95), (0.8, 0.9, 1.0), 0.9)
    STORM = sky("storm", (0.12, 0.08, 0.3), (0.55, 0.7, 0.85), 0.7)
    WHITE = mat("white", (0.93, 0.93, 0.92), 0.5)
    GRASS = env.pbr("grass", "leafy_grass", (0.55, 0.9, 0.45), 0.35, bump=0.8); asph = env.pbr("asphalt", "asphalt_02", (0.75, 0.75, 0.78), 0.3); side = mat("sidewalk", (0.6, 0.6, 0.58), 0.8)
    WET = mat("wet", (0.2, 0.22, 0.26), 0.05)
    # ================= the street =================
    box("grassfar", (-160, -90, -0.05), (160, 160, 0.0), GRASS, 0.0, solid=False); ROAD = box("road", (-160, -3.2, 0), (160, 3.2, 0.05), asph, 0.0, solid=False)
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
        box("frail", (x-4, 5.22, 0.6), (x+4, 5.38, 0.7), WHITE, 0.01, solid=False)
    for i, x in enumerate((-30, -20, -10, 0, 10, 20, 30)):
        wl = env.pbr(f"wall{i}", "painted_plaster_wall", tuple(0.3+0.6*v for v in cols[i]), 0.5); house(x, wl, roof1 if i % 2 else roof2, mat(f"door{i}", (0.3, 0.4, 0.9) if i % 2 else (0.55, 0.25, 0.15), 0.5))
    for k, x in enumerate((-25, -15, -5.5, 5.5, 15, 25)): env.place("tree_small_02", (x, 7.4, 0.0), yaw=k*1.3, s=0.9+0.15*(k % 3))
    for lx in (-14, -4, 8): cyl("lp", 0.08, 5.0, (lx, -4.7, 2.5), mat("lpm", (0.2, 0.2, 0.22), 0.4))
    # Mrs Lee's porch roof (house x=10) + ladder + milk bowl
    LX = 10; box("proof", (LX-1.6, 9.0, 2.9), (LX+1.6, 10.0, 3.05), mat("proofm", (0.5, 0.3, 0.25), 0.6), 0.02, solid=False)
    for k in (-1.4, 1.4): cyl("ppost", 0.07, 2.9, (LX+k, 9.1, 1.45), WHITE, v=12)
    for s_ in (-1, 1):
        r_ = box("lrail", (LX+2.0+s_*0.25-0.04, 8.6, 0), (LX+2.0+s_*0.25+0.04, 8.68, 3.3), wood("ladw"), 0.01, solid=False); r_.rotation_euler = (R(-12), 0, 0)
    for k in range(8): box("lrung", (LX+1.75, 8.55+k*0.05, 0.35+k*0.38), (LX+2.25, 8.62+k*0.05, 0.4+k*0.38), wood("ladw2"), 0.01, solid=False)
    BOWL = sph("bowl", (LX+0.6, 9.5, 3.1), (0.2, 0.2, 0.07), mat("bowlm", (0.95, 0.4, 0.4), 0.3), None, 20); sph("milk", (LX+0.6, 9.5, 3.13), (0.17, 0.17, 0.02), mat("milkm", (0.98, 0.97, 0.94), 0.3), None, 20)
    # ================= the sky: clouds + things that fell up =================
    CLM = mat("cloud", (0.95, 0.95, 0.98), 0.9); rr = random.Random(7); CLOUDS = []
    for k in range(26):
        cx, cy, cz = rr.uniform(-40, 40), rr.uniform(-10, 40), rr.uniform(26, 34)
        for j in range(5): CLOUDS.append(sph("cl", (cx+rr.uniform(-3, 3), cy+rr.uniform(-1.5, 1.5), cz+rr.uniform(-0.5, 0.8)), (rr.uniform(1.8, 3.2), rr.uniform(1.4, 2.4), rr.uniform(1.0, 1.6)), CLM, None, 16))
    def car(name, col):
        e = empty(name, FAR); cm = mat(name+"m", col, 0.25)
        rbox("cb", (3.6, 1.7, 0.8), (0, 0, 0.75), cm, 0.15, e); rbox("ct", (2.0, 1.5, 0.7), (-0.2, 0, 1.45), cm, 0.15, e); rbox("cw", (2.05, 1.52, 0.45), (-0.2, 0, 1.5), mat("cwin", (0.1, 0.12, 0.16), 0.05), 0.08, e)
        for x in (1.2, -1.2):
            for y in (-0.85, 0.85): cyl("whl", 0.38, 0.28, (x, y, 0.4), mat("tire", (0.05, 0.05, 0.05), 0.5), rot=(R(90), 0, 0), v=20, parent=e)
        return e
    PCAR = car("pcar", (0.2, 0.5, 0.95))
    SKY = []   # (object, base position, spin speed)
    def floaty(o, p, spin): SKY.append((o, Vector(p), spin))
    floaty(car("skycar", (0.95, 0.3, 0.25)), (6, 18, 24), 0.2)
    mb = empty("mailbox", FAR); rbox("mbb", (0.4, 0.7, 0.45), (0, 0, 1.2), mat("mbm", (0.2, 0.35, 0.8), 0.4), 0.1, mb); cyl("mbp", 0.05, 1.0, (0, 0, 0.5), mat("mbp", (0.3, 0.3, 0.3), 0.5), parent=mb); floaty(mb, (-5, 12, 18), 0.6)
    um = empty("umbrella", FAR); cyl("ums", 0.02, 1.2, (0, 0, 0), mat("umh", (0.2, 0.2, 0.2), 0.4), parent=um)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=0.8, location=(0, 0, 0.6)); u_ = bpy.context.object; u_.scale = (1, 1, 0.45); u_.data.materials.append(mat("umt", (1.0, 0.85, 0.1), 0.4)); u_.parent = um; floaty(um, (3, 9, 14), 0.9)
    ch_ = empty("chair", FAR); cw_ = mat("chairm", (0.4, 0.75, 0.4), 0.5); rbox("cs", (0.7, 0.7, 0.1), (0, 0, 0.5), cw_, 0.03, ch_); rbox("cbk", (0.7, 0.1, 0.8), (0, 0.3, 0.9), cw_, 0.03, ch_)
    for x in (-0.3, 0.3):
        for y in (-0.3, 0.3): rbox("cl", (0.06, 0.06, 0.5), (x, y, 0.25), cw_, 0.01, ch_)
    floaty(ch_, (-9, 16, 21), 1.1)
    for k in range(9):
        b_ = sph("ball", (0, 0, 0), (0.25, 0.25, 0.25), mat(f"ballm{k}", cols[k % 8], 0.3), None, 16); b_.location = FAR; floaty(b_, (rr.uniform(-12, 12), rr.uniform(4, 20), rr.uniform(8, 22)), rr.uniform(0.5, 2))
    # ---- the cat ----
    CAT = empty("cat", FAR); ctm = mat("catm", (1.0, 0.6, 0.2), 0.6); cwm = mat("catw", (1, 0.95, 0.9), 0.6); ck = mat("catk", (0.05, 0.05, 0.05), 0.3)
    rbox("ctorso", (0.32, 0.7, 0.3), (0, 0, 0.45), ctm, 0.08, CAT); CH = empty("chead", (0, -0.42, 0.62), CAT); rbox("cskull", (0.34, 0.3, 0.3), (0, 0, 0), ctm, 0.08, CH)
    for x in (-0.1, 0.1): sph("ceye", (x, -0.16, 0.04), (0.04, 0.015, 0.05), ck, CH, 10); e_ = rbox("cear", (0.1, 0.05, 0.12), (x*1.3, 0, 0.18), ctm, 0.02, CH); e_.rotation_euler = (0, R(-15 if x < 0 else 15), 0)
    rbox("cmuz", (0.14, 0.06, 0.08), (0, -0.16, -0.06), cwm, 0.02, CH)
    for x in (-0.1, 0.1):
        for y in (-0.25, 0.25): rbox("cleg", (0.08, 0.08, 0.3), (x, y, 0.15), ctm, 0.02, CAT)
    CTAIL = empty("ctail", (0, 0.35, 0.55), CAT); rbox("ctl", (0.06, 0.06, 0.45), (0, 0, 0.2), ctm, 0.02, CTAIL)
    # ---- rain that goes UP: drops (shared mesh), puddles that lift as water blobs ----
    DROPM = mat("drop", (0.75, 0.88, 1.0), 0.05); db = DROPM.node_tree.nodes["Principled BSDF"]; db.inputs["Emission Color"].default_value = (0.7, 0.85, 1.0, 1); db.inputs["Emission Strength"].default_value = 0.9
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.008, depth=0.32, location=FAR); proto = bpy.context.object; proto.data.materials.append(DROPM)
    DROPS = []; dr_ = random.Random(11)
    for k in range(700):
        o = bpy.data.objects.new("drop", proto.data); sc.collection.objects.link(o); o.visible_shadow = False
        DROPS.append((o, dr_.uniform(-1, 1), dr_.uniform(-1, 1), dr_.random(), dr_.uniform(0.8, 1.3)))
    WATER = mat("water", (0.55, 0.75, 0.95), 0.03); wb = WATER.node_tree.nodes["Principled BSDF"]; wb.inputs["Transmission Weight"].default_value = 0.6; wb.inputs["IOR"].default_value = 1.33; wb.inputs["Emission Color"].default_value = (0.5, 0.75, 1.0, 1); wb.inputs["Emission Strength"].default_value = 0.35
    BLOBS = []
    for k in range(14):
        p = Vector((dr_.uniform(-6, 6), dr_.uniform(-1.5, 2.8), 0.07)); s = dr_.uniform(0.18, 0.4)
        o = sph("blob", p, (s, s, 0.02), WATER, None, 20); BLOBS.append((o, p, s, dr_.uniform(0, 1)))
    # pocket things
    ROCK = mat("rock", (0.45, 0.45, 0.47), 0.8); BRASS = mat("brass", (0.85, 0.65, 0.25), 0.25); BRASS.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 1.0
    BRICK = mat("brick", (0.7, 0.25, 0.18), 0.9)
    ITEMS = []
    def item(kind):
        e = empty("it"+kind, FAR)
        if kind == "rock": sph("rk", (0, 0, 0.12), (0.16, 0.13, 0.12), ROCK, e, 10)
        if kind == "marbles":
            for j in range(5): sph("mb", (0.08*math.cos(j*1.3), 0.08*math.sin(j*1.3), 0.05), (0.05, 0.05, 0.05), mat(f"mar{j}", cols[j], 0.05), e, 12)
        if kind == "knob": sph("kn", (0, 0, 0.12), (0.1, 0.1, 0.1), BRASS, e, 16); cyl("kns", 0.03, 0.2, (0, 0.12, 0.12), BRASS, rot=(R(90), 0, 0), v=10, parent=e)
        if kind == "brick": rbox("bk", (0.22, 0.12, 0.14), (0, 0, 0.07), BRICK, 0.01, e)
        ITEMS.append(e); return e
    IROCK, IMARB, IKNOB, IBRICK = item("rock"), item("marbles"), item("knob"), item("brick")
    # ================= CAST =================
    KID = noob_full("kid"); KID.root.scale = (0.72,)*3
    for s_ in ("L", "R"): rbox("pocket", (0.38, 0.22, 0.32), (0.0, -0.2, -0.45), mat("pock", (0.25, 0.5, 0.3), 0.8), 0.1, KID.leg[s_])   # bulging pockets
    MOM = RChar("mom", (0.86, 0.64, 0.47), (0.55, 0.75, 0.95), (0.85, 0.85, 0.9), "npc"); dress(MOM, cloth("momr", (0.55, 0.75, 0.95), "knit", 0.8), cloth("momp", (0.85, 0.85, 0.9), "knit", 0.8)); add_hair(MOM, "long"); MOM.root.scale = (0.85,)*3
    LEE = RChar("lee", (0.95, 0.82, 0.7), (0.85, 0.5, 0.6), (0.5, 0.5, 0.6), "npc"); dress(LEE, cloth("les", (0.85, 0.5, 0.6), "knit", 0.8), cloth("lep", (0.5, 0.5, 0.6), "knit")); add_hair(LEE, "bob", col=(0.85, 0.85, 0.88)); LEE.root.scale = (0.85,)*3
    hairs = ["messy", "pig", "blue", "afro", "spiky", "pony", "slick", "long"]
    shirts = [(0.95, 0.5, 0.2), (0.95, 0.55, 0.75), (0.35, 0.6, 0.95), (0.95, 0.85, 0.3), (0.4, 0.75, 0.5), (0.6, 0.4, 0.85), (0.9, 0.3, 0.35), (0.5, 0.85, 0.85)]
    skins = [(0.92, 0.72, 0.56), (0.62, 0.42, 0.3), (0.86, 0.64, 0.47), (0.95, 0.8, 0.68), (0.75, 0.55, 0.42)]
    KIDS = []
    for i in range(8):
        c = RChar(f"k{i}", skins[i % 5], shirts[i], (0.3, 0.3, 0.45), "npc"); dress(c, cloth(f"k{i}s", shirts[i], "knit", 0.8), cloth(f"k{i}p", (0.3, 0.3, 0.45), "denim")); add_hair(c, hairs[i]); c.root.scale = (0.72,)*3; KIDS.append(c)
    FRIEND, SISTER, TOBY = KIDS[0], KIDS[1], KIDS[2]
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24
    CAST = (KID, MOM, LEE, *KIDS)
    FILL = light("fill", "AREA", (0.9, 0.92, 1.0), 0, (0, 0, 0), 1.2)
    RIM = light("rim", "AREA", (0.6, 0.85, 1.0), 0, (0, 30, 12), 20.0); RIM.rotation_euler = (R(-60), 0, R(180))

    def amp(t): f = min(int(t*FPS), len(AMP)-1); return AMP[f] if f >= 0 else 0.0
    def push(a, b, u): return Vector(a).lerp(Vector(b), ease(u))
    def yaw_to(a, b): v = Vector(tuple(b)[:2])-Vector(tuple(a)[:2]); return math.degrees(math.atan2(v.x, -v.y))
    def orbit(c, r, a0, a1, u, z, tz=None):
        a = R(lerp(a0, a1, ease(u))); c = Vector(c); return c+Vector((r*math.sin(a), -r*math.cos(a), z)), c+Vector((0, 0, tz if tz is not None else z))
    def face(ch, expr, t, seed, talk=0.0):
        ch.set_expr(expr); ch.mouth(talk if talk > 0.12 else 0.0, blink(t, seed) and expr not in ("sleep", "creepy"))
    def rain(t, c, on=1.0, size=(7, 7, 12), speed=7.0):
        c = Vector(c); n = int(len(DROPS)*on)
        for i, (o, rx, ry, ph, sp) in enumerate(DROPS):
            if i >= n: o.location = FAR; continue
            z = ((ph+t*speed*sp/size[2]) % 1.0)*size[2]
            o.location = c+Vector((rx*size[0], ry*size[1], z-1.0)); o.rotation_euler = (0, 0, 0)
    def blobs(t, t0, c=Vector((0, 0, 0))):
        for o, p, s, ph in BLOBS:
            u = max(0.0, t-t0-ph*0.8)
            if u <= 0: o.location = c+p; o.scale = (s, s, 0.02); continue
            h = 0.9*u*u+0.4*u; sq = 0.5+0.5*math.sin(u*9+ph*6)
            o.location = c+p+Vector((0.1*math.sin(u*3+ph*5), 0, h+0.1)); r_ = s*max(0.35, 1-0.25*u); o.scale = (r_*(0.8+0.2*sq), r_*(0.8+0.2*sq), r_*(0.7+0.3*(1-sq)))
    def sky_things(t, c=Vector((0, 0, 0))):
        for o, p, spin in SKY:
            o.location = c+p+Vector((0.4*math.sin(t*0.5*spin), 0.3*math.cos(t*0.4*spin), 0.3*math.sin(t*0.7*spin)))
            o.rotation_euler = (R(15*math.sin(t*0.3*spin)), R(t*12*spin), R(t*18*spin))
    def floating(ch, p, t, seed, expr="scared", spin=0.0, arms=None):
        act(ch, t, tuple(p), yaw=spin, base=arms or {"armL": (-160, 0, -25), "armR": (-160, 0, 25)}, legs=(20*math.sin(t*5+seed), -20*math.sin(t*5+seed)), seed=seed, energy=0.6); face(ch, expr, t, seed)
    def weather(storm):
        sc.world = STORM if storm else SUNNY
        sun.data.energy = 1.4 if storm else 3.2; sun.data.color = (0.75, 0.8, 1.0) if storm else (1.0, 0.93, 0.8); sun.rotation_euler = (R(60), 0, R(150)) if storm else (R(50), 0, R(160))
        RIM.data.energy = 4000 if storm else 0
        for o in CLOUDS: o.data.materials[0] = CLM
        estr(DROPM, 0.9)

    def frame(t):
        for ch in CAST: ch.root.location = FAR
        for o in (CAT, PCAR, *ITEMS): o.location = FAR
        for o, p, spin in SKY: o.location = FAR
        rain(t, FAR, 0.0); blobs(t, 999, FAR)
        fstop = 0; fill = 0.0; shake = 0.012; lens = 30; tk = amp(t); storm = True
        S0 = Vector((-4.0, 0.0, 0.05))   # middle of the street
        # ======== HOOK ========
        if t < 2.85:     # "In this town, when it rains... it rains up." — at puddle level: the puddles peel off the road and drops shoot UP past the lens
            rain(t, S0+Vector((0, 0, 0)), 1.0 if t > 0.9 else 0.4, size=(5, 4, 9)); blobs(t, 0.6, S0)
            u = ramp(t, 0, 2.85); loc = push(S0+Vector((0.5, -3.5, 0.35)), S0+Vector((0.3, -2.8, 0.8)), u); tgt = S0+Vector((0, 0, lerp(0.2, 3.5, ease(ramp(t, 1.0, 2.85))))); lens = 18
        elif t < 5.6:    # "Anything not holding on... falls into the sky." — follow a red ball up, up, into a sky full of things
            rain(t, S0+Vector((0, 0, 4*ramp(t, 2.85, 5.6))), 1.0, size=(6, 6, 12)); sky_things(t, Vector((-4, -2, 0)))
            bz = 0.3+lerp(0, 14, ease(ramp(t, 2.85, 5.6))); b0 = SKY[-1][0]; b0.location = S0+Vector((0.2, 0.5, bz))
            loc = S0+Vector((1.6, -5.5, 1.0+bz*0.85)); tgt = S0+Vector((0.2, 0.5, bz+1.2)); lens = 20
        # ======== WORLD ========
        elif t < 7.45:   # "Mrs. Lee's cat went up with the puddles." — the cat paddles in the air, inside a bubble of rain
            cp = Vector((LX-1.0, 6.5, 0.0)); h = lerp(0.6, 3.2, ease(ramp(t, 5.6, 7.45)))
            CAT.location = cp+Vector((0, 0, h)); CAT.rotation_euler = (R(10*math.sin(t*3)), R(15*math.sin(t*2)), R(30+20*t)); CTAIL.rotation_euler = (R(-30), R(40*math.sin(t*12)), 0)
            rain(t, cp, 0.8, size=(4, 4, 8)); blobs(t, 5.0, cp+Vector((0, 0, 0)))
            act(LEE, t, (LX+0.4, 8.6, 0.2), 200, react="scared", react_t0=5.8, seed=5); face(LEE, "shock", t, 5)
            u = ramp(t, 5.6, 7.45); loc = push(cp+Vector((1.4, -3.4, 1.2)), cp+Vector((1.0, -2.6, 2.2)), u); tgt = cp+Vector((0, 0, h+0.4)); lens = 24
        elif t < 9.15:   # "She still leaves milk on the roof." — sunny, quiet: she sets the bowl on the porch roof from the ladder
            storm = False
            act(LEE, t, (LX+2.0, 8.95, 1.15), 180, base={"armL": (-120, 0, -10), "armR": (-95, 0, 25)}, head=(-15, 0, 0), seed=5, energy=0.3); face(LEE, "sad", t, 5)
            u = ramp(t, 7.45, 9.15); loc = push((LX+0.3, 9.85, 4.8), (LX+0.5, 9.8, 4.5), u); tgt = Vector((LX+1.7, 8.9, 2.9)); lens = 22
        elif t < 10.75:  # "The Parkers' car is still up there." — among the clouds: a blue car, slowly turning
            cc = Vector((0, 20, 28)); PCAR.location = cc; PCAR.rotation_euler = (R(12), R(8*math.sin(t)), R(20+8*t)); sky_things(t, Vector((-2, 10, 12)))
            u = ramp(t, 9.15, 10.75); loc, tgt = orbit(cc, 7.5, -30, -5, u, 1.5, 0.6); lens = 24
        elif t < 12.13:  # "You can see it when it's cloudy." — from the ground: a car-shaped hole in the clouds
            cc = Vector((0, 20, 28)); PCAR.location = cc; PCAR.rotation_euler = (R(12), 0, R(20+8*t))
            kp = Vector((-1.0, 4.2, 0.18)); act(KIDS[3], t, tuple(kp), 160, base={"armR": (-150, 0, 10)}, head=(-35, 0, 0), seed=6); face(KIDS[3], "happy", t, 6)
            u = ramp(t, 10.75, 12.13); loc = push(kp+Vector((0.6, -2.6, 0.6)), kp+Vector((0.4, -2.2, 0.5)), u); tgt = cc+Vector((0, 0, 0)); lens = lerp(20, 30, u)
        elif t < 14.64:  # "And Toby let go of the fence... to wave hi." — he lets go, waves, drifts up — smiling
            fp = Vector((-10.0, 5.0, 0.0)); up = ease(ramp(t, 13.4, 14.64))*2.2
            rain(t, fp, 1.0, size=(5, 5, 10))
            if t < 13.4: act(TOBY, t, tuple(fp), 180, base={"armL": (-80, 0, -10), "armR": (-80, 0, 10)}, seed=7); face(TOBY, "scared", t, 7)
            else: act(TOBY, t, tuple(fp+Vector((0, -0.2, up))), 0, react="wave", react_t0=13.45, legs=(15*math.sin(t*4), -15*math.sin(t*4)), seed=7); face(TOBY, "happy", t, 7)
            act(KIDS[4], t, (-11.4, 5.0, 0.0), 180, base={"armL": (-80, 0, -10), "armR": (-80, 0, 10)}, seed=8); face(KIDS[4], "scared", t, 8)
            u = ramp(t, 12.13, 14.64); loc = push(fp+Vector((1.2, -3.6, 1.3)), fp+Vector((0.8, -3.0, 1.6+up*0.6)), u); tgt = fp+Vector((0, 0, 1.2+up)); lens = 24
        # ======== THE RULE ========
        elif t < 16.0:   # "There's only one rule." — the whole street, every kid gripping a fence, drops starting to lift
            rain(t, Vector((-4, 3, 0)), 0.5, size=(9, 6, 10)); blobs(t, 14.8, Vector((-4, 0, 0)))
            for i, c in enumerate(KIDS[3:8]):
                p = Vector((-12+i*3.2, 4.75, 0.18)); act(c, t, tuple(p), 180, base={"armL": (-60, 0, -10), "armR": (-60, 0, 10)}, seed=20+i); face(c, "scared", t, 20+i)
            u = ramp(t, 14.64, 16.0); loc = push((-2.3, -6.5, 3.5), (-2.6, -5.0, 2.5), u); tgt = Vector((-5, 5, 1.2)); lens = 20
        elif t < 18.11:  # "When the drops go up... hold on." — close on the knuckles on the fence; the drops whip past upward
            rain(t, Vector((-6, 5, 0)), 1.0, size=(3, 3, 6)); c = KIDS[5]; p = Vector((-5.6, 4.75, 0.18))
            act(c, t, tuple(p), 180, base={"armL": (-60, 0, -10), "armR": (-60, 0, 10)}, lean=-8, seed=22); face(c, "scared", t, 22)
            u = ramp(t, 16.0, 18.11); loc = push(p+Vector((1.1, 2.6, 1.5)), p+Vector((0.8, 2.0, 1.4)), u); tgt = p+Vector((0, 0.45, lerp(1.0, 1.4, ease(ramp(u, 0.5, 1))))); lens = 26; fstop = 2.4; shake = 0.03
        # ======== THE HERO (sunny) ========
        elif t < 20.62:  # "Me? I'm the kid with the messiest pockets." — sunny street, he pats two huge pockets
            storm = False; kp = Vector((0.0, 4.2, 0.18))
            act(KID, t, tuple(kp), 0, base={"armL": (-15, 0, -8), "armR": (-15, 0, 8)}, seed=1); face(KID, "happy", t, 1)
            u = eout(ramp(t, 18.11, 18.5)); loc = push(kp+Vector((1.4, -4.2, 1.5)), kp+Vector((0.5, -2.3, 1.2)), u); tgt = kp+Vector((0, 0, lerp(1.3, 0.8, ease(ramp(t, 19.0, 20.6))))); lens = 24
        elif t < 23.26:  # "Rocks. Marbles. A doorknob. Half a brick." — each one thunks onto the sidewalk, close and low
            storm = False; kp = Vector((0.0, 4.2, 0.18))
            act(KID, t, tuple(kp), 0, base={"armL": (-40, 0, -8), "armR": (-40, 0, 8)}, seed=1); face(KID, "smug", t, 1)
            drops_ = [(20.62, IROCK, (-0.25, -0.6)), (21.15, IMARB, (0.15, -0.65)), (21.76, IKNOB, (-0.05, -0.85)), (22.5, IBRICK, (0.3, -0.9))]
            for td, o, (dx, dy) in drops_:
                if t >= td-0.15: z = max(0.0, 1.0-((t-(td-0.15))/0.15)**2*1.0); o.location = kp+Vector((dx, dy, z)); o.rotation_euler = (0, 0, R(30*dx*10))
            k_ = max([i for i, (td, o, d) in enumerate(drops_) if t >= td-0.1] or [0])
            tdp = drops_[k_][2]; foc = kp+Vector((tdp[0], tdp[1], 0.1))
            loc = foc+Vector((0.35, -0.9, 0.45)); tgt = foc+Vector((0, 0, 0.12)); lens = 26; fstop = 2.2; shake = 0.012+0.03*math.exp(-((t-drops_[k_][0])/0.06)**2)
        elif t < 27.25:  # "Mom always says: empty your pockets, sweetie... or you'll sink through the floor one day."
            storm = False; hp = Vector((0.0, 9.2, 0.2)); kp = Vector((0.3, 8.0, 0.06))
            act(MOM, t, tuple(hp), 0, base={"armR": (-100, 0, 10)} if t > 24.3 else None, talk=tk, seed=3); face(MOM, "happy", t, 3, talk=tk)
            act(KID, t, tuple(kp), 180, seed=1, energy=0.5); face(KID, "happy", t, 1)
            for i, (o, d) in enumerate(((IROCK, (-0.3, -0.2)), (IBRICK, (0.3, -0.3)))): o.location = kp+Vector((d[0], d[1], 0.0))
            if t < 25.4: u = ramp(t, 23.26, 25.4); loc = push((2.4, 5.4, 1.6), (1.7, 6.2, 1.6), u); tgt = Vector((0.0, 8.8, 1.5)); lens = 24
            else: u = ramp(t, 25.4, 27.25); loc = push(hp+Vector((0.6, -1.9, 1.85)), hp+Vector((0.35, -1.3, 1.85)), u); tgt = hp+Vector((0, 0, 1.85)); lens = 30; fstop = 2.6
        # ======== THE DAY IT RAINED ========
        elif t < 30.8:   # "Then one day... the rain came. And I was in the middle of the street." — crane up: him alone on the road, everyone at the fences
            on = ramp(t, 27.8, 28.6); rain(t, S0, on, size=(9, 9, 12)); blobs(t, 28.0, S0)
            act(KID, t, tuple(S0), 0, react="scared", react_t0=29.0, seed=1); face(KID, "shock" if t > 28.2 else "happy", t, 1)
            for i, c in enumerate(KIDS[3:8]):
                p = Vector((-12+i*3.2, 4.75, 0.18)); act(c, t, tuple(p), 180, base={"armL": (-60, 0, -10), "armR": (-60, 0, 10)}, seed=20+i); face(c, "scared", t, 20+i)
            u = ramp(t, 27.25, 30.8); loc = push(S0+Vector((1.5, -3.0, 1.6)), S0+Vector((0.6, -1.5, 9.0)), u); tgt = S0+Vector((0, 0.3, 0.8)); lens = lerp(24, 20, u)
        elif t < 33.18:  # "Nothing to hold. Everyone was screaming." — around him, kids lift off, screaming, tumbling up
            rain(t, S0, 1.0, size=(8, 8, 12)); blobs(t, 28.0, S0)
            act(KID, t, tuple(S0), 0, react="scared", react_t0=29.0, head=(0, 0, 35*math.sin(t*3)), seed=1); face(KID, "scared", t, 1)
            for i, c in enumerate(KIDS[:6]):
                a_ = i*1.05; r_ = 2.2+0.4*(i % 2); h = max(0.0, (t-30.8-i*0.12))*1.6*(1+0.2*i)
                floating(c, S0+Vector((r_*math.cos(a_), r_*math.sin(a_)+1.0, h)), t, 40+i, spin=t*40*(1 if i % 2 else -1))
            u = ramp(t, 30.8, 33.18); loc, tgt = orbit(S0, 4.0, -30, 30, u, 1.2, lerp(1.2, 2.6, u)); lens = 20
        elif t < 35.34:  # "My feet left the ground... and stopped." — low on his shoes: they lift... hover... THUNK back down
            rain(t, S0, 1.0, size=(4, 4, 8)); blobs(t, 28.0, S0)
            lift = 0.35*ease(ramp(t, 33.3, 34.0))*(1-ease(ramp(t, 34.55, 34.75)))
            act(KID, t, tuple(S0+Vector((0, 0, lift))), 0, base={"armL": (-60, 0, -40), "armR": (-60, 0, 40)}, seed=1); face(KID, "scared", t, 1)
            loc = S0+Vector((1.0, -2.6, 0.55)); tgt = S0+Vector((0, 0, 0.5)); lens = 24; fstop = 2.6; shake = 0.012+0.05*math.exp(-((t-34.7)/0.06)**2)
        elif t < 37.7:   # "My pockets were too heavy. I didn't float." — he looks down at his pockets... and grins
            rain(t, S0, 1.0, size=(5, 5, 9))
            act(KID, t, tuple(S0), 0, base={"armL": (-25, 0, -10), "armR": (-25, 0, 10)}, head=(25*(1-ease(ramp(t, 36.4, 36.9))), 0, 0), seed=1); face(KID, "neutral" if t < 36.5 else "smug", t, 1)
            u = ramp(t, 35.34, 37.7); loc = push(S0+Vector((0.6, -2.4, 1.0)), S0+Vector((0.4, -1.8, 1.25)), u); tgt = S0+Vector((0, 0, lerp(0.65, 1.3, ease(ramp(u, 0.4, 1))))); lens = 26
        elif t < 40.22:  # "So I grabbed my best friend. Then his sister." — he catches a hand flying past; a chain starts, straight up
            rain(t, S0, 1.0, size=(6, 6, 12))
            act(KID, t, tuple(S0), 0, base={"armL": (-25, 0, -10), "armR": (-178, 0, 0)}, seed=1); face(KID, "happy", t, 1)
            fp = S0+Vector((0.25, 0.0, 1.85)); floating(FRIEND, fp, t, 50, expr="shock", arms={"armL": (-160, 0, -10), "armR": (-178, 0, 0)}); FRIEND.root.rotation_euler = (R(180), 0, R(10*math.sin(t*2)))
            FRIEND.root.location = fp+Vector((0, 0, 2.2))
            if t > 39.36: SISTER.root.location = fp+Vector((0, 0, 4.4)); floating(SISTER, fp+Vector((0.05, 0, 4.4)), t, 51, expr="shock", arms={"armL": (-160, 0, -10), "armR": (-178, 0, 0)}); SISTER.root.rotation_euler = (R(180), 0, R(10*math.sin(t*2+1)))
            u = ramp(t, 37.7, 40.22); loc = push(S0+Vector((1.6, -3.4, 1.0)), S0+Vector((1.4, -3.6, 2.5)), u); tgt = S0+Vector((0.1, 0, lerp(1.4, 3.6, ease(u)))); lens = 20
        elif t < 42.74:  # "Then the whole street held on... to me." — THE picture: a tower of kids hanging up into the rain, all from one boy. crane up it.
            rain(t, S0+Vector((0, 0, 4)), 1.0, size=(8, 8, 18))
            act(KID, t, tuple(S0), 0, base={"armL": (-25, 0, -10), "armR": (-178, 0, 0)}, seed=1); face(KID, "happy", t, 1)
            chain = [FRIEND, SISTER]+KIDS[2:8]
            for i, c in enumerate(chain):
                p = S0+Vector((0.25+0.25*math.sin(i*1.7+t*0.8)*min(1, i/3), 0.1*math.sin(i), 1.85+2.2*(i+1)))
                floating(c, p-Vector((0, 0, 2.2)), t, 50+i, expr="happy" if i < 3 else "shock", arms={"armL": (-160, 0, -10), "armR": (-178, 0, 0)})
                c.root.location = p; c.root.rotation_euler = (R(180), R(6*math.sin(t+i)), R(20*math.sin(t*0.7+i)))
            u = ramp(t, 40.22, 42.74); loc = push(S0+Vector((2.6, -6.5, 1.5)), S0+Vector((2.2, -7.5, 12.0)), u); tgt = S0+Vector((0.3, 0, lerp(3.0, 14.0, ease(u)))); lens = 18
        # ======== ENDING (sun comes out) ========
        elif t < 45.2:   # "In this town, when it rains, everyone looks up." — the sky full of floating things; the street looking up
            storm = False; sky_things(t, Vector((-4, -2, 0))); PCAR.location = Vector((0, 20, 28)); PCAR.rotation_euler = (R(12), 0, R(20+8*t))
            for i, c in enumerate(KIDS[:6]):
                p = Vector((-8+i*1.6, 4.2+0.6*(i % 2), 0.18)); act(c, t, tuple(p), 170, head=(-35, 0, 0), seed=60+i); face(c, "happy", t, 60+i)
            act(MOM, t, (-1.0, 4.6, 0.18), 170, head=(-35, 0, 0), seed=3); face(MOM, "happy", t, 3)
            u = ramp(t, 42.74, 45.2); loc = push((-4, -1.0, 0.5), (-4, -2.5, 0.6), u); tgt = Vector((-4, 8, lerp(2.0, 9.0, ease(u)))); lens = 18
        else:            # "I just check my pockets." — him, patting a pocket, a wink. (end card over this)
            storm = False; kp = Vector((0.0, 4.2, 0.18))
            act(KID, t, tuple(kp), 0, base={"armL": (-10, 0, -8), "armR": (-25, 0, 15)}, seed=1); face(KID, "smug", t, 1)
            u = ramp(t, 45.2, END); loc = push(kp+Vector((0.4, -2.4, 1.3)), kp+Vector((0.25, -1.8, 1.35)), u); tgt = kp+Vector((0, 0, 1.15)); lens = 26
        weather(storm)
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
            if hit and not any(ob.name.startswith(c.name) for c in CAST) and not ob.name.startswith(("drop", "blob", "cl", "ball")): print(f"GATE OCCL t={t:.2f} {ob.name} at {(p-loc).length:.2f}m"); bad += 1
        print("GATES", "PASS" if bad == 0 else f"FAIL {bad}")
    else:
        a, b = int(ARGS[1]), int(ARGS[2]); FR = os.environ.get("OUT", os.path.join(HERE, "fr")); os.makedirs(FR, exist_ok=True)
        for fr in range(a, b):
            out_ = os.path.join(FR, f"{fr:04d}.png")
            if os.path.exists(out_) and not os.environ.get("FORCE"): continue
            frame(fr/FPS); sc.render.filepath = out_; bpy.ops.render.render(write_still=True)
main()
