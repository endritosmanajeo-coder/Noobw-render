"""NOOB W 'In this town' Ep11 (kit style) — The scarecrow that dances.  python3 scene27.py stills t1,t2 | frames a b | gates"""
import bpy, math, json, os, sys, random
from mathutils import Vector, Euler, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
from rbx import RChar, noob_full, cloth, dress, wood, HR, HH
from world import text3d
from alive import act, blink
import env
AMP = json.load(open(os.path.join(HERE, "amp.json")))
HC = json.load(open(os.path.join(HERE, "hairs", "colors.json")))
FAR = Vector((0, 0, -900))
B = Vector((300.0, 0.0, 0.0))     # farmhouse bedroom
P = Vector((400.0, 0.0, 0.0))     # barn party (day)
END = 52.0
BOXES = []

def box(name, a, b, m, bevel=0.03, parent=None, solid=True):
    a, b = Vector(a), Vector(b)
    if solid and parent is None: BOXES.append((name, Vector((min(a.x, b.x), min(a.y, b.y), min(a.z, b.z))), Vector((max(a.x, b.x), max(a.y, b.y), max(a.z, b.z)))))
    return rbox(name, tuple(b-a), tuple((a+b)/2), m, bevel, parent)
def cyl(name, r, h, loc, m, rot=(0, 0, 0), v=24, parent=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=h, location=loc, rotation=rot); o = bpy.context.object; o.name = name; o.data.materials.append(m); bpy.ops.object.shade_smooth()
    if parent: o.parent = parent
    return o
def cone(name, r, h, loc, m, parent=None, v=10, r2=0.0):
    bpy.ops.mesh.primitive_cone_add(vertices=v, radius1=r, radius2=r2, depth=h, location=loc); o = bpy.context.object; o.name = name; o.data.materials.append(m)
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
def join(objs, name):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join(); o = bpy.context.object; o.name = name; return o

def main():
    mode = ARGS[0]; sc = setup(50 if mode == "stills" else 100)
    sun = bpy.data.objects["sun"]
    def sky(name, top, mid, bot, strength):
        w = bpy.data.worlds.new(name); w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); N = nt.nodes; L = nt.links.new
        o = N.new("ShaderNodeOutputWorld"); tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Generated"], sp.inputs[0])
        dr = N.new("ShaderNodeValToRGB"); el = dr.color_ramp.elements; el[0].color = (*bot, 1); el[0].position = 0.497; el[1].color = (*top, 1); el[1].position = 0.56
        e2 = el.new(0.51); e2.color = (*mid, 1); L(sp.outputs["Z"], dr.inputs[0])
        vo = N.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 420; L(tc.outputs["Generated"], vo.inputs["Vector"])
        mr = N.new("ShaderNodeMapRange"); mr.clamp = True; L(vo.outputs["Distance"], mr.inputs[0]); mr.inputs[1].default_value = 0.06; mr.inputs[2].default_value = 0.0; mr.inputs[4].default_value = 3.0
        ad = N.new("ShaderNodeMix"); ad.data_type = "RGBA"; ad.blend_type = "ADD"; ad.inputs[0].default_value = 1.0; L(dr.outputs[0], ad.inputs[6]); L(mr.outputs[0], ad.inputs[7])
        bs = N.new("ShaderNodeBackground"); bs.inputs["Strength"].default_value = strength; L(ad.outputs[2], bs.inputs[0]); L(bs.outputs[0], o.inputs[0]); return w
    NIGHT = sky("harvest", (0.03, 0.01, 0.09), (0.25, 0.06, 0.22), (0.9, 0.35, 0.12), 1.0)
    DAWN = sky("dawn", (0.25, 0.35, 0.75), (0.9, 0.6, 0.6), (1.0, 0.75, 0.45), 1.0)
    # ================= the farm =================
    SOIL = mat("soil", (0.22, 0.13, 0.07), 0.95); DIRT = mat("dirt", (0.42, 0.28, 0.16), 0.95)
    GR = env.pbr("grass", "leafy_grass", (0.55, 0.7, 0.35), 0.35, bump=0.8)
    box("ground", (-300, -300, -0.05), (300, 300, 0.0), GR, 0.0, solid=False)
    box("cornsoil", (-60, 4, -0.04), (60, 90, 0.01), SOIL, 0.0, solid=False)
    box("road", (-120, -2.2, 0.0), (120, 2.2, 0.03), DIRT, 0.0, solid=False)
    for x in range(-110, 110, 3):
        for y in (-0.8, 0.8): box("rut", (x, y-0.15, 0.03), (x+2.5, y+0.15, 0.035), mat("rutm", (0.32, 0.2, 0.11), 0.95), 0.0, solid=False)
    WOOD = wood("planks"); OLDW = mat("oldwood", (0.45, 0.32, 0.2), 0.85); RED = mat("barnred", (0.62, 0.12, 0.08), 0.7); TRIM = mat("trim", (0.95, 0.92, 0.85), 0.6)
    LAMPM = emit_mat("lantern", (1.0, 0.65, 0.25), 6.0)
    for x in range(-40, 41, 3):
        if -6 < x < 4: continue
        box("fpost", (x-0.07, 3.0, 0), (x+0.07, 3.14, 1.2), OLDW, 0.01, solid=False); box("frail", (x, 3.02, 0.75), (x+3, 3.12, 0.85), OLDW, 0.01, solid=False); box("frail2", (x, 3.02, 0.35), (x+3, 3.12, 0.45), OLDW, 0.01, solid=False)
    LANTS = []
    for x in (-24, -12, 8, 20):
        cyl("lpost", 0.06, 2.4, (x, 2.8, 1.2), OLDW, v=8); box("lbox", (x-0.15, 2.65, 2.25), (x+0.15, 2.95, 2.65), LAMPM, 0.03, solid=False); LANTS.append(light("lant", "POINT", (1.0, 0.6, 0.25), 60, (x, 2.6, 2.3), 0.2))
    # farmhouse (the kid's)
    FH = Vector((-6, -11, 0)); box("fh", FH+Vector((-4, -3, 0)), FH+Vector((4, 3, 4.2)), mat("fhw", (0.75, 0.62, 0.45), 0.8), 0.05)
    for s in (-1, 1):
        r = rbox("fhroof", (8.6, 3.8, 0.3), tuple(FH+Vector((0, s*1.5, 5.2))), mat("fhr", (0.35, 0.2, 0.15), 0.8), 0.05); r.rotation_euler = (R(-s*38), 0, 0)
    box("porch", FH+Vector((-3, 3, 0)), FH+Vector((3, 5, 0.3)), OLDW, 0.02, solid=False); box("porchr", FH+Vector((-3, 3, 2.7)), FH+Vector((3, 5, 2.85)), OLDW, 0.02, solid=False)
    for x in (-2.9, 2.75): box("ppost", FH+Vector((x, 4.8, 0.3)), FH+Vector((x+0.15, 4.95, 2.7)), OLDW, 0.01, solid=False)
    FHWIN = emit_mat("fhwin", (1.0, 0.75, 0.4), 4.0)
    for x in (-2.3, 1.3): box("fhwin", FH+Vector((x, 2.98, 1.5)), FH+Vector((x+1.0, 3.04, 2.6)), FHWIN, 0.02, solid=False)
    box("fhdoor", FH+Vector((-0.5, 2.98, 0.3)), FH+Vector((0.5, 3.04, 2.4)), WOOD, 0.02, solid=False)
    # red barn
    BN = Vector((-24, -13, 0)); box("barn", BN+Vector((-5, -4, 0)), BN+Vector((5, 4, 6)), RED, 0.05)
    for s in (-1, 1):
        r = rbox("barnroof", (10.6, 5.2, 0.3), tuple(BN+Vector((0, s*2.1, 7.6))), mat("barnr", (0.2, 0.2, 0.22), 0.6), 0.05); r.rotation_euler = (R(-s*42), 0, 0)
    box("bdoor", BN+Vector((-1.8, 3.98, 0)), BN+Vector((1.8, 4.05, 4)), RED, 0.02, solid=False)
    for d in ((-1.8, 1.8, 0, 4), ): pass
    for z in (0.05, 3.9): box("btrim", BN+Vector((-1.9, 4.04, z)), BN+Vector((1.9, 4.1, z+0.15)), TRIM, 0.01, solid=False)
    for x in (-1.9, 1.75): box("btrimv", BN+Vector((x, 4.04, 0)), BN+Vector((x+0.15, 4.1, 4)), TRIM, 0.01, solid=False)
    xb = box("bx1", BN+Vector((-1.8, 4.05, 1.9)), BN+Vector((1.8, 4.1, 2.05)), TRIM, 0.01, solid=False)
    # windmill
    WM = Vector((18, -14, 0)); t_ = rbox("wmtower", (3, 3, 12), tuple(WM+Vector((0, 0, 6))), mat("wmw", (0.85, 0.82, 0.75), 0.7), 0.1)
    cone("wmcap", 2.4, 2.6, WM+Vector((0, 0, 13.2)), mat("wmc", (0.35, 0.2, 0.15), 0.7), v=8)
    BLADES = empty("blades", WM+Vector((0, 1.8, 10.5)))
    for k in range(4):
        b_ = empty("bladearm", (0, 0, 0), BLADES); b_.rotation_euler = (0, R(90*k), 0); rbox("blade", (0.5, 0.08, 5.0), (0, 0, 2.8), mat("bladem", (0.7, 0.6, 0.45), 0.8), 0.02, b_); rbox("sail", (1.1, 0.04, 4.0), (0.6, 0, 3.0), mat("sailm", (0.9, 0.88, 0.8), 0.8), 0.02, b_)
    # hay bales
    HAY = mat("hay", (0.85, 0.68, 0.3), 0.9)
    for p in ((-12, -6), (-14, -7), (9, -6), (10, -8.5), (-30, -5)): cyl("bale", 0.8, 1.2, (p[0], p[1], 0.8), HAY, rot=(R(90), 0, R(30)), v=20)
    # ---- the corn (instanced) ----
    stk = cyl("stk", 0.05, 2.6, (0, 0, 1.3), mat("stalk", (0.45, 0.55, 0.22), 0.8), v=6)
    lv = []
    for k in range(4):
        l_ = rbox("leaf", (0.9, 0.04, 0.16), (0.42*(1 if k % 2 else -1), 0, 0.9+k*0.4), mat("leafm", (0.4, 0.55, 0.2), 0.8), 0.01); l_.rotation_euler = (0, R(-25 if k % 2 else 25), R(k*47)); lv.append(l_)
    tas = cone("tassel", 0.12, 0.5, (0, 0, 2.8), mat("tasm", (0.85, 0.7, 0.35), 0.8), v=6)
    cob = cyl("cob", 0.07, 0.35, (0.1, 0, 1.4), mat("cobm", (0.95, 0.8, 0.3), 0.6), rot=(0, R(25), 0), v=8)
    CORN = join([stk, *lv, tas, cob], "corn"); CORN.location = FAR
    LANES = (9.0, 15.0, 21.0); rr = random.Random(5); CORNS = []
    # ---- the moon, fireflies ----
    MOON = sph("moon", (6, 320, 70), (55, 55, 55), emit_mat("moonm", (1.0, 0.42, 0.1), 1.6), None, 64)
    MOONL = light("moonl", "SUN", (1.0, 0.6, 0.35), 0, (0, 0, 0)); MOONL.rotation_euler = (R(-75), 0, R(180)); MOONL.data.angle = R(2)
    FILLP = light("fillp", "SUN", (0.45, 0.35, 0.9), 0, (0, 0, 0)); FILLP.rotation_euler = (R(40), 0, R(20))
    FFM = emit_mat("firefly", (1.0, 0.95, 0.4), 25.0); FLIES = []
    for k in range(160):
        o = sph("ff", (0, 0, 0), (0.025, 0.025, 0.025), FFM, None, 6); o.visible_shadow = False; FLIES.append((o, Vector((rr.uniform(-35, 35), rr.uniform(3, 40), rr.uniform(0.5, 3.5))), rr.random()*6.28))
    # ================= THE SCARECROW (manual rig) =================
    BURLAP = cloth("burlap", (0.72, 0.58, 0.38), "knit", 0.9); COAT = cloth("coat", (0.25, 0.3, 0.42), "denim"); PATCH = [cloth(f"patch{k}", c, "knit", 0.8) for k, c in enumerate(((0.6, 0.15, 0.12), (0.2, 0.5, 0.25), (0.8, 0.65, 0.2)))]
    STRAW = mat("straw", (0.95, 0.78, 0.35), 0.8); STITCH = mat("stitch", (0.08, 0.05, 0.04), 0.8); HATM = mat("hatm", (0.55, 0.42, 0.22), 0.9)
    EYEG = emit_mat("redeye", (1.0, 0.02, 0.0), 0.0)
    def part(name, objs):
        e = empty(name, FAR); [setattr(o, "parent", e) for o in objs]; return e
    def straw_tuft(loc, n, size, parent, direction=-1):
        for k in range(n): c_ = cone("st", 0.08*size, 0.9*size, (loc[0]+0.15*math.cos(k*2.3)*size, loc[1]+0.15*math.sin(k*2.3)*size, loc[2]+direction*0.3*size), STRAW, parent, v=5); c_.rotation_euler = (R(180 if direction < 0 else 0)+R(15*math.sin(k)), R(15*math.cos(k*1.7)), 0)
    SC = {}
    p = empty("pelvis", FAR); rbox("pel", (2.2, 1.2, 0.8), (0, 0, 0), COAT, 0.2, p); SC["pelvis"] = p
    p = empty("torso", FAR); rbox("tor", (2.8, 1.5, 3.2), (0, 0, 1.6), COAT, 0.3, p); rbox("p1", (0.7, 0.05, 0.6), (-0.7, -0.78, 1.0), PATCH[0], 0.05, p); rbox("p2", (0.5, 0.05, 0.5), (0.8, -0.78, 2.2), PATCH[1], 0.05, p)
    rbox("rope", (2.9, 1.6, 0.15), (0, 0, 0.35), STRAW, 0.05, p); straw_tuft((0, 0, 3.3), 7, 1.3, p, 1)
    for k in range(3): sph("button", (0, -0.78, 0.9+k*0.8), (0.12, 0.05, 0.12), PATCH[2], p, 10)
    SC["torso"] = p
    p = empty("head", FAR); sph("sack", (0, 0, 1.2), (1.35, 1.25, 1.45), BURLAP, p, 32)
    for x in (-0.5, 0.5): cyl("eye", 0.28, 0.1, (x, -1.2, 1.5), STITCH, rot=(R(90), 0, 0), v=20, parent=p); sph("pupil", (x, -1.28, 1.5), (0.14, 0.06, 0.14), EYEG, p, 12)
    for k in range(9):
        a_ = (k-4)/4.0; rbox("grin", (0.22, 0.06, 0.06), (a_*0.9, -1.22+0.15*a_*a_, 0.75+0.18*a_*a_), STITCH, 0.01, p)
        if k % 2 == 0: rbox("gx", (0.05, 0.06, 0.28), (a_*0.9, -1.22+0.15*a_*a_, 0.75+0.18*a_*a_), STITCH, 0.01, p)
    cyl("brim", 2.3, 0.12, (0, 0, 2.45), HATM, v=32, parent=p); cone("crown", 1.3, 1.4, (0, 0, 3.1), HATM, p, v=24, r2=0.9); rbox("band", (2.0, 2.0, 0.2), (0, 0, 2.62), PATCH[0], 0.3, p)
    straw_tuft((0, 0, 2.3), 10, 1.5, p, 1); SC["head"] = p
    for s_ in ("L", "R"):
        sg = -1 if s_ == "L" else 1
        p = empty("up"+s_, FAR); rbox("ua", (0.75, 0.75, 2.5), (0, 0, -1.25), COAT, 0.15, p); SC["up"+s_] = p
        p = empty("fo"+s_, FAR); rbox("fa", (0.7, 0.7, 2.4), (0, 0, -1.2), COAT, 0.15, p); straw_tuft((0, 0, -2.4), 8, 1.2, p, -1); SC["fo"+s_] = p
        p = empty("th"+s_, FAR); rbox("tl", (0.8, 0.8, 2.1), (0, 0, -1.05), mat("pants", (0.35, 0.25, 0.15), 0.8), 0.15, p); SC["th"+s_] = p
        p = empty("sh"+s_, FAR); rbox("sl", (0.7, 0.7, 2.0), (0, 0, -1.0), mat("pants2", (0.35, 0.25, 0.15), 0.8), 0.15, p); straw_tuft((0, 0, -2.0), 6, 1.0, p, -1); SC["sh"+s_] = p
    CROWS = []
    for k in range(4):
        c = empty("crow", FAR); cm = mat("crowm", (0.03, 0.03, 0.04), 0.4); rbox("cb", (0.35, 0.6, 0.35), (0, 0, 0.2), cm, 0.08, c); rbox("ch", (0.28, 0.28, 0.28), (0, -0.35, 0.42), cm, 0.06, c)
        rbox("cbk", (0.1, 0.22, 0.08), (0, -0.55, 0.4), mat("beakm", (0.9, 0.7, 0.1), 0.4), 0.02, c); sph("ce", (0.1, -0.48, 0.48), (0.03, 0.01, 0.03), emit_mat("ceye", (1, 0.9, 0.2), 4), c, 6)
        W1 = empty("wL", (-0.2, 0, 0.3), c); rbox("w", (0.6, 0.4, 0.05), (-0.3, 0, 0), cm, 0.02, W1); W2 = empty("wR", (0.2, 0, 0.3), c); rbox("w", (0.6, 0.4, 0.05), (0.3, 0, 0), cm, 0.02, W2)
        CROWS.append((c, W1, W2))
    STRAWP = []
    for k in range(140):
        o = cone("sp", 0.1, 0.9, (0, 0, 0), STRAW, None, v=4); o.location = FAR; STRAWP.append((o, Vector((rr.uniform(-1, 1), rr.uniform(-1, 1), rr.uniform(0.2, 1.6))).normalized()*rr.uniform(4, 12), Vector((rr.uniform(-1, 1), rr.uniform(-1, 1), rr.uniform(-1, 1)))*8))
    SCROOT = Vector((0.0, 9.0, 0.0))   # stands in the first corn lane, facing the road (-y)
    def fk(t, ang, root, yaw):
        """ang: dict of joint -> (x,y,z) degrees. returns dict part -> world Matrix"""
        def Rm(a): return Euler((R(a[0]), R(a[1]), R(a[2]))).to_matrix().to_4x4()
        Mroot = Matrix.Translation(root+Vector((0, 0, 4.2+ang.get("bob", 0)))) @ Euler((R(ang.get("lean", 0)), R(ang.get("roll", 0)), R(yaw))).to_matrix().to_4x4()
        M = {"pelvis": Mroot}
        M["torso"] = Mroot @ Matrix.Translation((0, 0, 0.2)) @ Rm(ang.get("torso", (0, 0, 0)))
        M["head"] = M["torso"] @ Matrix.Translation((0, 0, 3.2)) @ Rm(ang.get("head", (0, 0, 0)))
        for s_, sx in (("L", -1), ("R", 1)):
            M["up"+s_] = M["torso"] @ Matrix.Translation((sx*1.75, 0, 2.9)) @ Rm(ang.get("up"+s_, (0, 0, 0)))
            M["fo"+s_] = M["up"+s_] @ Matrix.Translation((0, 0, -2.5)) @ Rm(ang.get("fo"+s_, (0, 0, 0)))
            M["th"+s_] = Mroot @ Matrix.Translation((sx*0.7, 0, -0.2)) @ Rm(ang.get("th"+s_, (0, 0, 0)))
            M["sh"+s_] = M["th"+s_] @ Matrix.Translation((0, 0, -2.1)) @ Rm(ang.get("sh"+s_, (0, 0, 0)))
        return M
    def sync_dance(t, k=1.0):    # the creepy, perfect dance (also what the dancing kids do)
        b = t*4.2; s = math.sin(b); c = math.cos(b)
        return {"upL": (-90-60*s, 0, -30), "upR": (-90+60*s, 0, 30), "foL": (-70*max(0, s), 0, 0), "foR": (-70*max(0, -s), 0, 0),
                "thL": (25*s, 0, 0), "thR": (-25*s, 0, 0), "shL": (40*max(0, -s), 0, 0), "shR": (40*max(0, s), 0, 0),
                "head": (10*c, 0, 25*s), "torso": (0, 12*s, 10*c), "bob": 0.25*abs(s), "roll": 4*s}
    def bad_dance(t, seed=0):    # flailing chaos (the hero) — the scarecrow copies this and tangles
        n = lambda f, ph: math.sin(t*f+ph+seed)
        return {"upL": (-100+90*n(7.3, 0), 40*n(5.1, 1), -60+50*n(3.3, 2)), "upR": (-80+100*n(6.1, 3), 30*n(4.7, 4), 70+40*n(3.9, 5)),
                "foL": (-90*abs(n(8.2, 6)), 0, 40*n(5.5, 7)), "foR": (-100*abs(n(7.7, 8)), 0, -50*n(6.3, 9)),
                "thL": (50*n(6.6, 10), 0, 20*n(3.1, 11)), "thR": (-60*n(5.2, 12), 0, -20*n(4.4, 13)), "shL": (70*abs(n(9.1, 14)), 0, 0), "shR": (70*abs(n(8.3, 15)), 0, 0),
                "head": (25*n(5.9, 16), 25*n(4.1, 17), 40*n(3.7, 18)), "torso": (15*n(4.8, 19), 20*n(3.6, 20), 30*n(2.9, 21)), "bob": 0.3*abs(n(6.0, 22)), "roll": 10*n(3.0, 23)}
    def kid_from(d, scale=1.0):
        return {"armL": tuple(v*scale for v in d["upL"]), "armR": tuple(v*scale for v in d["upR"])}
    TC = 43.39
    def scarecrow(t, ang, root=SCROOT, yaw=0.0, collapse_t=None, eyes=1.0):
        M = fk(t, ang, root, yaw); estr(EYEG, 3.0*eyes)
        if collapse_t is not None and t > collapse_t:
            M0 = fk(collapse_t, ang_at_collapse(collapse_t), root, yaw); dt = t-collapse_t; rnd = random.Random(9)
            for name in SC:
                m0 = M0[name]; p0 = m0.to_translation(); v = Vector((rnd.uniform(-3, 3), rnd.uniform(-3, 3), rnd.uniform(1, 5)))
                p = p0+v*dt+Vector((0, 0, -9.8*dt*dt*0.5)); land = 0.4
                if p.z < land: p.z = land+0.15*abs(math.sin(dt*12))*math.exp(-dt*3)
                rq = m0.to_quaternion(); spin = Euler((rnd.uniform(-6, 6)*min(dt, 0.7), rnd.uniform(-6, 6)*min(dt, 0.7), rnd.uniform(-3, 3)*min(dt, 0.7))).to_quaternion()
                M[name] = Matrix.Translation(p) @ (rq @ spin).to_matrix().to_4x4()
            for o, v, w in STRAWP:
                pp = M0["torso"].to_translation()+Vector((0, 0, 1.5))+v*dt+Vector((0, 0, -4.0*dt*dt)); pp.z = max(0.05, pp.z); o.location = pp; o.rotation_euler = (w.x*dt, w.y*dt, w.z*dt)
            estr(EYEG, 3.0*max(0, 1-dt*2))
        else:
            for o, v, w in STRAWP: o.location = FAR
        for name, obj in SC.items(): obj.matrix_world = M[name]
        return M
    def ang_at_collapse(tc):
        d = bad_dance(tc, 0.3); tw = 1.0
        for k in d:
            if isinstance(d[k], tuple): d[k] = tuple(v*(1+tw) for v in d[k])
        return d
    def crows(t, M, fly_t=None):
        for i, (c, w1, w2) in enumerate(CROWS):
            side = "upL" if i % 2 == 0 else "upR"; base = M[side].to_translation()+Vector((0, 0, 0.45))+Vector((0.4*(i//2-0.5), 0, 0)) if M else FAR
            if fly_t is not None and t > fly_t:
                dt = t-fly_t; base = base+Vector((2.0*(i-1.5)*dt, 3*dt, 4.0*dt+1.0*dt*dt)); fl = math.sin(t*30+i)
            else: fl = 0.15*math.sin(t*3+i)
            c.location = base; c.rotation_euler = (0, 0, R(180*(i % 2)+10*math.sin(t+i))); w1.rotation_euler = (0, R(-40*fl), 0); w2.rotation_euler = (0, R(40*fl), 0)
    # ================= interiors =================
    O = B; flw = wood("bfloor"); wl = mat("bwall", (0.55, 0.4, 0.28), 0.8)
    box("bfl", O+Vector((-3, -3, -0.1)), O+Vector((3, 3, 0)), flw, 0.0, solid=False)
    for a, b in (((-3.2, -3, 0), (-3, 3.2, 3.2)), ((3, -3, 0), (3.2, 3.2, 3.2)), ((-3.2, -3.2, 3.2), (3.2, 3.2, 3.4))): box("bw", O+Vector(a), O+Vector(b), wl, 0.0)
    WX = O+Vector((0.8, 3.0, 1.8))
    box("bwl", O+Vector((-3, 3.0, 0)), WX+Vector((-0.8, 0.2, 1.4)), wl, 0.0); box("bwr", WX+Vector((0.8, 0, -1.8)), O+Vector((3, 3.2, 3.2)), wl, 0.0)
    box("bwb", WX+Vector((-0.8, 0, -1.8)), WX+Vector((0.8, 0.2, -0.7)), wl, 0.0); box("bwt", WX+Vector((-0.8, 0, 0.7)), WX+Vector((0.8, 0.2, 1.4)), wl, 0.0)
    BMOON = light("bmoon", "AREA", (1.0, 0.55, 0.3), 0, WX+Vector((0, 0.4, 0.1)), 1.4); BMOON.rotation_euler = (R(-70), 0, 0)
    BED = O+Vector((-1.2, 1.4, 0)); quilt = cloth("quilt", (0.75, 0.25, 0.2), "knit", 0.8)
    box("bedf", BED+Vector((-0.85, -1.5, 0)), BED+Vector((0.85, 1.5, 0.45)), WOOD, 0.04, solid=False); box("bedm", BED+Vector((-0.8, -1.45, 0.45)), BED+Vector((0.8, 1.45, 0.7)), mat("sheet", (0.95, 0.93, 0.88), 0.7), 0.05, solid=False)
    box("bedq", BED+Vector((-0.86, -1.52, 0.55)), BED+Vector((0.86, 0.5, 1.0)), quilt, 0.1, solid=False); box("bedp", BED+Vector((-0.5, 0.8, 0.68)), BED+Vector((0.5, 1.35, 0.78)), mat("pillow", (0.95, 0.95, 0.95), 0.7), 0.04, solid=False)
    BLAMP = light("blamp", "POINT", (1.0, 0.7, 0.4), 0, O+Vector((1.6, 1.0, 2.0)), 0.3)
    # barn party (day)
    Q = P; box("pfl", Q+Vector((-6, -6, -0.1)), Q+Vector((6, 6, 0)), flw, 0.0, solid=False)
    for a, b in (((-6.2, -6, 0), (-6, 6.2, 5)), ((6, -6, 0), (6.2, 6.2, 5)), ((-6.2, 6, 0), (6.2, 6.2, 5)), ((-6.2, -6.2, 5), (6.2, 6.2, 5.2))): box("pw", Q+Vector(a), Q+Vector(b), RED, 0.0)
    for k in range(5): cyl("pbale", 0.7, 1.1, Q+Vector((-5+k*1.5, 5.0, 0.7)), HAY, rot=(R(90), 0, 0), v=16)
    for k in range(14):
        s_ = box("streamer", Q+Vector((-5.5+k*0.8, -4, 4.3)), Q+Vector((-5.3+k*0.8, 5.5, 4.35)), mat(f"str{k%5}", [(1, 0.3, 0.3), (0.3, 0.6, 1), (1, 0.85, 0.2), (0.4, 0.9, 0.4), (0.9, 0.4, 0.9)][k % 5], 0.5), 0.0, solid=False)
    PT = Q+Vector((2.5, 2.0, 0)); box("ptable", PT+Vector((-1.2, -0.6, 0.9)), PT+Vector((1.2, 0.6, 1.0)), WOOD, 0.02, solid=False)
    CAKE = cyl("cake", 0.35, 0.3, PT+Vector((0, -0.25, 1.15)), mat("cakem", (0.98, 0.85, 0.9), 0.5)); ICING = cyl("icing", 0.36, 0.06, PT+Vector((0, -0.25, 1.32)), mat("icingm", (0.4, 0.7, 1.0), 0.4))
    BOOM = PT+Vector((-0.8, 0.1, 1.0)); box("boombox", BOOM+Vector((-0.35, -0.12, 0)), BOOM+Vector((0.35, 0.12, 0.35)), mat("boomm", (0.15, 0.15, 0.18), 0.4), 0.03, solid=False)
    for x in (-0.18, 0.18): cyl("spk", 0.1, 0.03, BOOM+Vector((x, -0.13, 0.17)), mat("spkm", (0.4, 0.4, 0.45), 0.3), rot=(R(90), 0, 0), v=16)
    PSUN = light("psun", "AREA", (1.0, 0.92, 0.8), 0, Q+Vector((0, 0, 4.8)), 8.0)
    # ================= CAST =================
    KID = noob_full("kid"); KID.root.scale = (0.72,)*3
    PJ = cloth("pj", (0.55, 0.7, 0.95), "knit", 0.8)
    MOM = RChar("mom", (0.86, 0.64, 0.47), (0.55, 0.75, 0.55), (0.45, 0.35, 0.3), "npc"); dress(MOM, cloth("momr", (0.55, 0.75, 0.55), "knit", 0.8), cloth("momp", (0.45, 0.35, 0.3), "denim")); add_hair(MOM, "long"); MOM.root.scale = (0.85,)*3
    HILL = RChar("hill", (0.92, 0.72, 0.56), (0.85, 0.2, 0.15), (0.2, 0.3, 0.6), "npc"); dress(HILL, cloth("hills", (0.85, 0.2, 0.15), "knit", 0.8), cloth("hillp", (0.2, 0.3, 0.6), "denim")); add_hair(HILL, "gpa", z=0.1, s=(0.9, 0.9, 0.62)); HILL.root.scale = (0.85,)*3
    TW1 = RChar("tw1", (0.62, 0.42, 0.3), (0.55, 0.7, 0.95), (0.55, 0.7, 0.95), "npc"); dress(TW1, PJ, PJ); add_hair(TW1, "afro"); TW1.root.scale = (0.72,)*3
    TW2 = RChar("tw2", (0.62, 0.42, 0.3), (0.55, 0.7, 0.95), (0.55, 0.7, 0.95), "npc"); dress(TW2, PJ, PJ); add_hair(TW2, "afro"); TW2.root.scale = (0.72,)*3
    hairs = ["messy", "pig", "blue", "spiky", "pony", "slick"]; shirts = [(0.95, 0.5, 0.2), (0.95, 0.55, 0.75), (0.35, 0.6, 0.95), (0.95, 0.85, 0.3), (0.4, 0.75, 0.5), (0.6, 0.4, 0.85)]
    DANCERS = []
    for i in range(6):
        c = RChar(f"d{i}", [(0.92, 0.72, 0.56), (0.62, 0.42, 0.3), (0.86, 0.64, 0.47)][i % 3], shirts[i], (0.3, 0.3, 0.45), "npc"); dress(c, cloth(f"d{i}s", shirts[i], "knit", 0.8), cloth(f"d{i}p", (0.3, 0.3, 0.45), "denim")); add_hair(c, hairs[i]); c.root.scale = (0.72,)*3; DANCERS.append(c)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24
    CAST = (KID, MOM, HILL, TW1, TW2, *DANCERS)
    FILL = light("fill", "AREA", (0.9, 0.8, 1.0), 0, (0, 0, 0), 1.2)
    SCPARTS = list(SC.values())
    for x in [i*0.9 for i in range(-55, 56)]:
        for y in [4.6+j*0.9 for j in range(0, 70)]:
            if any(abs(y-l) < 1.3 for l in LANES) or (x*x+(y-9)**2 < 30) or (abs(x) < 3.5 and y < 9): continue
            if rr.random() < 0.2: continue
            o = bpy.data.objects.new("corn", CORN.data); sc.collection.objects.link(o)
            s = rr.uniform(0.85, 1.2); o.location = (x+rr.uniform(-0.3, 0.3), y+rr.uniform(-0.3, 0.3), 0); o.scale = (s, s, s*rr.uniform(0.9, 1.15)); o.rotation_euler = (0, 0, rr.uniform(0, 6.28)); CORNS.append((o, o.rotation_euler[2], rr.random()))

    def amp(t): f = min(int(t*FPS), len(AMP)-1); return AMP[f] if f >= 0 else 0.0
    def push(a, b, u): return Vector(a).lerp(Vector(b), ease(u))
    def yaw_to(a, b): v = Vector(tuple(b)[:2])-Vector(tuple(a)[:2]); return math.degrees(math.atan2(v.x, -v.y))
    def orbit(c, r, a0, a1, u, z, tz=None):
        a = R(lerp(a0, a1, ease(u))); c = Vector(c); return c+Vector((r*math.sin(a), -r*math.cos(a), z)), c+Vector((0, 0, tz if tz is not None else z))
    def face(ch, expr, t, seed, talk=0.0):
        ch.set_expr(expr); ch.mouth(talk if talk > 0.12 else 0.0, blink(t, seed) and expr not in ("sleep", "creepy"))
    def dancer(ch, p, t, seed, yaw=0.0, expr="creepy"):
        d = sync_dance(t); act(ch, t, tuple(Vector(p)+Vector((0, 0, 0.18*d["bob"]))), yaw, base={"armL": d["upL"], "armR": d["upR"]}, legs=(d["thL"][0], d["thR"][0]), head=(d["head"][0], 0, d["head"][2]), seed=seed, energy=0.0); ch.body.rotation_euler[1] = R(d["torso"][1]); face(ch, expr, t, seed)
    def bad(ch, p, t, yaw=0.0, expr="happy", seed=0.0):
        d = bad_dance(t, seed); act(ch, t, tuple(p), yaw, base={"armL": d["upL"], "armR": d["upR"]}, legs=(d["thL"][0], d["thR"][0]), head=(d["head"][0], d["head"][1], d["head"][2]), seed=1, energy=0.0); ch.body.rotation_euler[1] = R(d["torso"][1]*0.6); face(ch, expr, t, 1)
    def night(on=True):
        sc.world = NIGHT if on else DAWN
        MOONL.data.energy = 1.5 if on else 0.0; FILLP.data.energy = 0.35 if on else 0.0; sun.data.energy = 0.0 if on else 3.0; sun.data.color = (1.0, 0.8, 0.6)
        sun.rotation_euler = (R(70), 0, R(170)); estr(bpy.data.materials["moonm"], 1.6 if on else 0.0)
        for l_ in LANTS: l_.data.energy = 60 if on else 0
        estr(LAMPM, 6.0 if on else 0.3); estr(FHWIN, 4.0 if on else 0.5)
    def ambient(t, on=True):
        for o, r0, ph in CORNS: o.rotation_euler = (R(4*math.sin(t*1.3+o.location.x*0.15+ph)), R(3*math.sin(t*1.1+o.location.y*0.2)), r0)
        for o, p, ph in FLIES: o.location = (p+Vector((0.6*math.sin(t*0.7+ph), 0.5*math.cos(t*0.5+ph*1.3), 0.4*math.sin(t*1.1+ph*0.7)))) if on else FAR
        BLADES.rotation_euler = (0, R(t*25), 0)

    def frame(t):
        for ch in CAST: ch.root.location = FAR
        for p_ in SCPARTS: p_.location = FAR
        for c, w1, w2 in CROWS: c.location = FAR
        for o, v, w in STRAWP: o.location = FAR
        for o in (BMOON, BLAMP, PSUN): o.data.energy = 0
        CAKE.scale = (1, 1, 1); ICING.scale = (1, 1, 1); ICING.location.z = PT.z+1.32
        is_day = 17.1 <= t < 22.88 or t >= 44.56
        night(not is_day or t >= 44.56 and False); ambient(t, not is_day)
        if t >= 44.56: night(False); sc.world = DAWN
        fstop = 0; fill = 0.0; shake = 0.012; lens = 30; tk = amp(t); M = None
        S0 = SCROOT
        # ======== HOOK ========
        if t < 1.58:     # "In this town, at midnight..." — sweep over a sea of corn toward a GIANT orange moon
            M = scarecrow(t, {"head": (0, 0, 0)}, eyes=0.0); crows(t, M)
            u = ramp(t, 0, 1.58); loc = push((-10, -6, 4.0), (-4, -2, 6.0), u); tgt = Vector((4, 60, 16)); lens = 20
        elif t < 3.0:    # "...the scarecrow dances." — its silhouette against the moon; the head snaps toward us, eyes ignite
            eyes = ease(ramp(t, 2.0, 2.4)); ang = sync_dance(t) if t > 2.3 else {"head": (0, 0, 40*ease(ramp(t, 1.7, 2.1)))}
            M = scarecrow(t, ang, eyes=eyes); crows(t, M)
            u = ramp(t, 1.58, 3.0); loc = push(S0+Vector((-3, -16, 1.0)), S0+Vector((-2, -13, 1.2)), u); tgt = S0+Vector((0, 0, 7.5)); lens = 24
        elif t < 4.27:   # "If you watch it dance..." — a kid peeks through the corn; the moonlit eyes
            M = scarecrow(t, sync_dance(t)); kp = Vector((-1.5, 5.2, 0.0))
            act(DANCERS[0], t, tuple(kp), 160, base={"armL": (-90, 0, -40), "armR": (-90, 0, 40)}, seed=20); face(DANCERS[0], "scared", t, 20)
            u = ramp(t, 3.0, 4.27); loc = push(kp+Vector((0.7, 2.0, 1.5)), kp+Vector((0.5, 1.5, 1.45)), u); tgt = kp+Vector((0, 0, 1.5)); lens = 30; fstop = 2.4
        elif t < 5.84:   # "...you have to dance with it." — his feet start to move on their own
            M = scarecrow(t, sync_dance(t)); kp = Vector((-1.5, 5.2, 0.0)); k = ease(ramp(t, 4.3, 5.4))
            d = sync_dance(t); act(DANCERS[0], t, tuple(kp), 160, base={"armL": tuple(v*k for v in d["upL"]), "armR": tuple(v*k for v in d["upR"])}, legs=(d["thL"][0]*k, d["thR"][0]*k), seed=20); face(DANCERS[0], "shock", t, 20)
            u = ramp(t, 4.27, 5.84); loc = push(kp+Vector((0.4, -1.6, 0.5)), kp+Vector((0.4, -2.2, 1.2)), u); tgt = kp+Vector((0, 0, lerp(0.3, 1.0, u))); lens = 26
        elif t < 6.85:   # "Forever." — rows of kids in the corn lanes, all doing the same dance under the moon
            M = scarecrow(t, sync_dance(t)); crows(t, M)
            for i, c in enumerate(DANCERS): dancer(c, (-8+i*2.2, LANES[1], 0.0), t, 30+i, 180)
            u = ramp(t, 5.84, 6.85); loc = push((-16, 14.2, 1.6), (-14, 14.6, 2.6), u); tgt = Vector((-2, 15.6, 1.2)); lens = 26
        # ======== WORLD ========
        elif t < 8.26:   # "Mr. Hill watched once." — old farmer, alone in a corn lane, moonlit
            M = scarecrow(t, sync_dance(t), root=S0+Vector((14, 6, 0))); hp = Vector((-8.0, LANES[0], 0.0))
            d = sync_dance(t); act(HILL, t, tuple(hp), 90, base={"armL": (-40, 0, -50), "armR": (-40, 0, 50)}, legs=(20*math.sin(t*6), -20*math.sin(t*6)), seed=5, energy=0.0); HILL.body.rotation_euler[2] = R(30*math.sin(t*6)); face(HILL, "creepy", t, 5)
            u = ramp(t, 6.85, 8.26); loc = push(hp+Vector((4.0, -0.7, 2.4)), hp+Vector((3.0, -0.5, 2.1)), u); tgt = hp+Vector((0, 0, 1.7)); lens = 26
        elif t < 10.1:   # "He's still out there, doing the twist." — orbit; his hips won't stop
            hp = Vector((-8.0, LANES[0], 0.0)); act(HILL, t, tuple(hp), 90, base={"armL": (-40, 0, -50), "armR": (-40, 0, 50)}, legs=(20*math.sin(t*6), -20*math.sin(t*6)), seed=5, energy=0.0); HILL.body.rotation_euler[2] = R(30*math.sin(t*6)); face(HILL, "creepy", t, 5)
            u = ramp(t, 8.26, 10.1); loc, tgt = orbit(hp, 3.4, 70, 110, u, 2.0, 1.7); lens = 24; fstop = 2.8
        elif t < 11.92:  # "The Johnson twins watched from their window." — two faces in the lit farmhouse window
            fill = 0.9
            for c, dx in ((TW1, -2.1), (TW2, -1.3)): act(c, t, tuple(FH+Vector((dx, 3.45, 0.3))), 180, seed=40+int(dx*10)); face(c, "shock", t, 40)
            u = ramp(t, 10.1, 11.92); loc = push(FH+Vector((-0.6, 8.5, 1.9)), FH+Vector((-1.2, 7.0, 2.0)), u); tgt = FH+Vector((-1.7, 3.4, 1.85)); lens = 26
        elif t < 13.58:  # "Now they moonwalk in their sleep." — eyes shut, gliding backwards across the porch in perfect sync
            for i, c in enumerate((TW1, TW2)):
                x = -3.0+1.6*(t-11.92)+i*1.3; act(c, t, (x, 0.6*i, 0.0), -90, base={"armL": (-20, 0, -10), "armR": (-60, 0, 30)}, legs=(25*math.sin(t*8), -25*math.sin(t*8)), seed=40+i, energy=0.0); face(c, "sleep", t, 40)
            u = ramp(t, 11.92, 13.58); loc = push((-1.5, -5.5, 0.8), (-0.3, -4.8, 0.7), u); tgt = Vector((-0.8, 0.3, 1.4)); lens = 24
        # ======== THE RULE ========
        elif t < 14.99:  # "There's only one rule." — the whole valley: windmill turning, the moon, the field
            M = scarecrow(t, sync_dance(t)); crows(t, M)
            u = ramp(t, 13.58, 14.99); loc = push((30, -6, 9), (26, -4, 10), u); tgt = Vector((0, 12, 4)); lens = 20
        elif t < 17.1:   # "At midnight... close your eyes." — in bed, eyes squeezed shut, hands over them. the moon in the window
            BMOON.data.energy = 120; fill = 0.5
            lp = BED+Vector((0, 1.25-2.65*0.72+0.1, 0.7+0.25*0.72)); KID.pose(tuple(lp), 0, armL=(-150, 0, 25), armR=(-150, 0, -25), lean=-90); face(KID, "sleep", t, 1)
            u = ramp(t, 14.99, 17.1); loc = push(BED+Vector((0.5, -0.6, 2.6)), BED+Vector((0.3, -0.1, 2.3)), u); tgt = BED+Vector((0, 0.9, 0.9)); lens = 26
        # ======== THE HERO (day, the barn party) ========
        elif t < 17.63:  # "Me?"
            PSUN.data.energy = 900; fill = 0.6; kp = Q+Vector((0, 0, 0))
            bad(KID, kp, t, 0); u = eout(ramp(t, 17.1, 17.4)); loc = push(kp+Vector((1.2, -4.5, 1.6)), kp+Vector((0.4, -2.4, 1.4)), u); tgt = kp+Vector((0, 0, 1.3)); lens = 26
        elif t < 19.46:  # "I'm the worst dancer in the world." — flailing in the middle of the barn; kids stare
            PSUN.data.energy = 900; fill = 0.5; kp = Q+Vector((0, 0, 0))
            bad(KID, kp, t, 0)
            for i, c in enumerate(DANCERS[:4]): p_ = Q+Vector((-3+i*2, 3.0+0.5*(i % 2), 0)); act(c, t, tuple(p_), yaw_to(p_, kp), seed=50+i); face(c, "shock" if i % 2 else "neutral", t, 50+i)
            u = ramp(t, 17.63, 19.46); loc, tgt = orbit(kp, 4.0, -35, 25, u, 1.6, 1.2); lens = 22
        elif t < 21.1:   # "I tripped at my own birthday party." — he trips... face-first into the cake
            PSUN.data.energy = 900; fill = 0.5; fall = ease(ramp(t, 19.9, 20.5)); kp = PT+Vector((0, -1.75+0.15*fall, 0))
            act(KID, t, tuple(kp), 0, base={"armL": (-150, 0, -30), "armR": (-150, 0, 30)}, lean=lerp(0, -50, fall), seed=1, energy=0.0); face(KID, "shock", t, 1)
            CAKE.scale = (1+0.6*fall, 1+0.6*fall, 1-0.7*fall); ICING.location.z = PT.z+1.32-0.2*fall; ICING.scale = (1+0.8*fall, 1+0.8*fall, 1)
            u = ramp(t, 19.46, 21.1); loc = push(PT+Vector((3.2, -3.0, 2.0)), PT+Vector((2.9, -2.7, 1.9)), u); tgt = PT+Vector((0, -1.0, 1.1)); lens = 26; shake = 0.012+0.05*math.exp(-((t-20.5)/0.08)**2)
        elif t < 22.88:  # "The music stopped just to laugh at me." — the boombox... then everyone laughing
            PSUN.data.energy = 900; fill = 0.5
            for i, c in enumerate(DANCERS[:4]): p_ = Q+Vector((-3+i*2, 3.0+0.5*(i % 2), 0)); act(c, t, tuple(p_), 0, react="laugh" if t > 21.7 else None, react_t0=21.75+0.1*i, seed=50+i); face(c, "happy", t, 50+i)
            if t < 21.7: loc = BOOM+Vector((0.6, -1.4, 0.5)); tgt = BOOM+Vector((0, 0, 0.2)); lens = 30; fstop = 2.2
            else: u = ramp(t, 21.7, 22.88); loc = push(Q+Vector((0, -2.5, 1.6)), Q+Vector((0, -1.5, 1.5)), u); tgt = Q+Vector((0, 3.0, 1.3)); lens = 22
        # ======== MOM ========
        elif t < 26.94:  # "Mom always says: the scarecrow can only copy what it sees, sweetie."
            BMOON.data.energy = 90; BLAMP.data.energy = 30; fill = 0.6
            lp = BED+Vector((0, 1.25-2.65*0.72+0.1, 0.7+0.25*0.72)); KID.pose(tuple(lp), 0, armL=(0, 0, -4), armR=(0, 0, 4), lean=-90); face(KID, "tender", t, 1)
            mp = BED+Vector((1.15, 0.2, 0)); act(MOM, t, tuple(mp), yaw_to(mp, BED), talk=tk, seed=3); face(MOM, "tender", t, 3, talk=tk)
            if t < 24.6: u = ramp(t, 22.88, 24.6); loc = push(O+Vector((-2.6, -2.6, 2.6)), O+Vector((-2.4, -2.2, 2.4)), u); tgt = BED+Vector((0.7, 0.4, 1.0)); lens = 22
            else: u = ramp(t, 24.6, 26.94); loc = push(mp+Vector((-1.7, -2.0, 2.0)), mp+Vector((-1.5, -1.7, 1.95)), u); tgt = mp+Vector((0, 0, 1.75)); lens = 28; fstop = 2.6
        # ======== THE NIGHT ========
        elif t < 28.98:  # "Then one night, I opened my eyes." — in the corn lane at night (he went out for the dog...) — eyes snap open
            M = scarecrow(t, sync_dance(t)); kp = S0+Vector((0.0, -6.5, 0.0))
            act(KID, t, tuple(kp), 0, seed=1, energy=0.2); face(KID, "sleep" if t < 28.1 else "shock", t, 1)
            loc = kp+Vector((0.1, -1.0, 1.65)); tgt = kp+Vector((0, 0, 1.65)); lens = lerp(30, 40, ease(ramp(t, 28.0, 28.4))); shake = 0.012+0.03*math.exp(-((t-28.15)/0.06)**2)
        elif t < 30.21:  # "It was right there." — over his shoulder: the scarecrow, filling the frame, dancing
            M = scarecrow(t, sync_dance(t)); crows(t, M); kp = S0+Vector((0.0, -6.5, 0.0))
            act(KID, t, tuple(kp), 0, seed=1); face(KID, "shock", t, 1)
            u = ramp(t, 28.98, 30.21); loc = push(kp+Vector((0.6, -1.6, 1.4)), kp+Vector((0.4, -1.2, 1.3)), u); tgt = S0+Vector((0, 0, 6.5)); lens = 20
        elif t < 31.38:  # "Ten meters tall." — worm's-eye tilt up the whole thing to the moon
            M = scarecrow(t, sync_dance(t)); crows(t, M)
            u = ramp(t, 30.21, 31.38); loc = S0+Vector((1.5, -5.0, 0.3)); tgt = S0+Vector((0, 0, lerp(2.0, 10.5, ease(u)))); lens = 16
        elif t < 33.18:  # "Looking at me. Dancing." — the face, close: stitched grin, glowing eyes, head locked on him while the body dances
            d = sync_dance(t); d["head"] = (15, 0, -d["torso"][2]); M = scarecrow(t, d); crows(t, M)
            hp = M["head"].to_translation()+Vector((0, 0, 1.3)); u = ramp(t, 31.38, 33.18); loc = push(hp+Vector((1.0, -5.5, -1.0)), hp+Vector((0.6, -4.0, -0.6)), u); tgt = hp; lens = 26
        elif t < 35.17:  # "And my feet... started to move." — his shoes, twitching into the dance
            M = scarecrow(t, sync_dance(t)); kp = S0+Vector((0.0, -6.5, 0.0)); k = ease(ramp(t, 33.4, 34.6)); d = sync_dance(t)
            act(KID, t, tuple(kp), 0, base={"armL": tuple(v*k for v in d["upL"]), "armR": tuple(v*k for v in d["upR"])}, legs=(d["thL"][0]*k, d["thR"][0]*k), seed=1, energy=0.0); face(KID, "scared", t, 1)
            u = ramp(t, 33.18, 35.17); loc = push(kp+Vector((0.5, -1.4, 0.35)), kp+Vector((0.5, -2.2, 1.0)), u); tgt = kp+Vector((0, 0, lerp(0.3, 1.0, u))); lens = 24
        elif t < 38.03:  # "But I dance so badly... it had to copy me." — two-shot: his chaos, its desperate copy
            kp = S0+Vector((0.0, -6.5, 0.0)); bad(KID, kp, t, 0, "happy"); M = scarecrow(t, bad_dance(t-0.15, 0.3)); crows(t, M)
            u = ramp(t, 35.17, 38.03); loc = push(kp+Vector((4.5, -5.5, 2.0)), kp+Vector((5.5, -4.5, 3.0)), u); tgt = S0+Vector((0, -3.0, 3.5)); lens = 18
        elif t < 40.29:  # "I spun the wrong way. It spun the wrong way." — both spinning; it overshoots, arms wrap around itself
            kp = S0+Vector((0.0, -6.5, 0.0)); sp = 360*ease(ramp(t, 38.1, 38.9)); sp2 = 720*ease(ramp(t, 39.2, 40.1))
            bad(KID, kp, t, sp, "happy"); d = bad_dance(t-0.15, 0.3); d["upL"] = (-90, 0, -120*ramp(t, 39.2, 40.2)); d["upR"] = (-90, 0, 120*ramp(t, 39.2, 40.2))
            M = scarecrow(t, d, yaw=sp2); crows(t, M)
            if t < 39.2: loc = kp+Vector((0.8, -2.3, 1.5)); tgt = kp+Vector((0, 0, 1.2)); lens = 24
            else: loc = S0+Vector((2.5, -11.0, 3.5)); tgt = S0+Vector((0, 0, 6)); lens = 20
        elif t < 41.86:  # "I tripped. It tripped." — he stumbles; the giant stumbles, one leg crossed over the other
            kp = S0+Vector((0.0, -6.5, 0.0)); st = math.exp(-((t-40.5)/0.25)**2)
            act(KID, t, tuple(kp+Vector((0.3*st, 0, 0))), 20, base={"armL": (-120, 0, -50), "armR": (-60, 0, 70)}, lean=-25*st, seed=1, energy=0.0); face(KID, "shock", t, 1)
            st2 = math.exp(-((t-41.25)/0.25)**2); d = bad_dance(t-0.15, 0.3); d["thL"] = (40, 0, 35); d["thR"] = (-30, 0, -35); d["lean"] = -20*st2; d["roll"] = 25*st2
            M = scarecrow(t, d, yaw=720); crows(t, M)
            u = ramp(t, 40.29, 41.86); loc = push(S0+Vector((6, -12, 2.5)), S0+Vector((5, -11, 3.0)), u); tgt = S0+Vector((0, -2.5, 3.5)); lens = 18; shake = 0.02+0.06*st2
        elif t < 43.39:  # "I fell flat on my face..." — SPLAT
            kp = S0+Vector((0.0, -6.5, 0.0)); f = ease(ramp(t, 41.9, 42.3))
            act(KID, t, tuple(kp), 0, base={"armL": (-160, 0, -20), "armR": (-160, 0, 20)}, lean=lerp(0, -88, f), seed=1, energy=0.0); face(KID, "shock", t, 1)
            d = ang_at_collapse(t); M = scarecrow(t, d, yaw=720); crows(t, M)
            loc = kp+Vector((1.4, -1.2, 0.5)); tgt = kp+Vector((0, 0.5, 0.35)); lens = 22; shake = 0.012+0.08*math.exp(-((t-42.3)/0.06)**2)
        elif t < 44.56:  # "...and it fell apart." — BOOM: limbs fly, straw explodes, the crows burst into the sky
            M = scarecrow(t, ang_at_collapse(t), yaw=720, collapse_t=TC); crows(t, fk(TC, ang_at_collapse(TC), SCROOT, 720), fly_t=TC)
            u = ramp(t, 43.39, 44.56); loc = push(S0+Vector((7, -14, 4)), S0+Vector((9, -17, 6)), u); tgt = S0+Vector((0, 0, lerp(4, 2, u))); lens = 18; shake = 0.02+0.1*math.exp(-((t-43.5)/0.12)**2)
        # ======== DAWN ========
        elif t < 47.5:   # "In this town, never watch the scarecrow dance." — sunrise: the dancers drop to the ground, free, yawning; a pile of straw
            M = scarecrow(t, ang_at_collapse(t), yaw=720, collapse_t=TC)
            for i, c in enumerate(DANCERS): p_ = Vector((-8+i*2.2, LANES[1], 0.0)); act(c, t, tuple(p_), 180, react="cheer" if i % 2 else "laugh", react_t0=45.0+0.2*i, seed=60+i); face(c, "happy", t, 60+i)
            act(HILL, t, (-8.0, LANES[0], 0.0), 180, react="cheer", react_t0=45.2, seed=5); face(HILL, "happy", t, 5)
            u = ramp(t, 44.56, 47.5); loc = push((2, -4, 3.5), (0, -8, 14), u); tgt = Vector((0, 14, 0.5)); lens = 20
        else:            # "Unless you dance like me." — him, proudly doing the worst dance at sunrise... the pile of straw behind him TWITCHES (end card on top)
            M = scarecrow(t, ang_at_collapse(t), yaw=720, collapse_t=TC); kp = S0+Vector((0.0, -6.5, 0.0))
            bad(KID, kp, t, 0, "smug")
            if t > 49.5:   # a straw hand in the pile moves... doing HIS dance
                hm = SC["foR"]; mw = hm.matrix_world.copy(); hm.matrix_world = mw @ Euler((R(40*math.sin(t*9)), R(30*math.sin(t*7)), 0)).to_matrix().to_4x4()
            if t < 49.5: u = ramp(t, 47.5, 49.5); loc = push(kp+Vector((0.6, -2.6, 1.4)), kp+Vector((0.4, -2.0, 1.4)), u); tgt = kp+Vector((0, 0, 1.25)); lens = 26
            else: u = ramp(t, 49.5, END); loc = push(kp+Vector((-1.8, -3.4, 3.0)), kp+Vector((-2.0, -3.9, 3.3)), u); tgt = kp+Vector((0.5, 4.5, 0.6)); lens = 24
        loc = Vector(loc)+Vector((shake*math.sin(t*1.9)+0.5*shake*math.sin(t*5.3), shake*math.sin(t*1.7), shake*math.sin(t*2.3)+0.4*shake*math.sin(t*6.1)))
        cam.location = loc; cam.rotation_euler = (Vector(tgt)-loc).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = lens; cam.data.clip_start = 0.03; cam.data.clip_end = 2000
        cam.data.dof.use_dof = fstop > 0; cam.data.dof.focus_distance = (Vector(tgt)-loc).length; cam.data.dof.aperture_fstop = fstop or 8
        FILL.location = loc+(Vector(tgt)-loc).normalized()*0.6+Vector((0, 0, 0.4)); FILL.rotation_euler = cam.rotation_euler; FILL.data.energy = 18*fill
        return loc, Vector(tgt)
    if mode == "stills":
        os.makedirs(os.path.join(HERE, "st"), exist_ok=True)
        for t in [float(x) for x in ARGS[1].split(",")]:
            frame(t); sc.render.filepath = os.path.join(HERE, "st", f"t{t:05.2f}.png"); bpy.ops.render.render(write_still=True)
    elif mode == "gates":
        bad_ = 0
        for i in range(int(END*4)):
            t = i/4; loc, tgt = frame(t); bpy.context.view_layer.update()
            for n_, a, b in BOXES:
                if a.x-0.05 < loc.x < b.x+0.05 and a.y-0.05 < loc.y < b.y+0.05 and a.z-0.05 < loc.z < b.z+0.05: print(f"GATE CAMIN t={t:.2f} {n_}"); bad_ += 1
        print("GATES", "PASS" if bad_ == 0 else f"FAIL {bad_}")
    else:
        a, b = int(ARGS[1]), int(ARGS[2]); FR = os.environ.get("OUT", os.path.join(HERE, "fr")); os.makedirs(FR, exist_ok=True)
        for fr in range(a, b):
            out_ = os.path.join(FR, f"{fr:04d}.png")
            if os.path.exists(out_) and not os.environ.get("FORCE"): continue
            frame(fr/FPS); sc.render.filepath = out_; bpy.ops.render.render(write_still=True)
main()
