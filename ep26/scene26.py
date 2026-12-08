"""NOOB W 'In this town' Ep10 (kit style) — The giant.  python3 scene26.py stills t1,t2 | frames a b | gates"""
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
END = 58.0
BOXES = []

def box(name, a, b, m, bevel=0.03, parent=None, solid=True):
    a, b = Vector(a), Vector(b)
    if solid and parent is None: BOXES.append((name, Vector((min(a.x, b.x), min(a.y, b.y), min(a.z, b.z))), Vector((max(a.x, b.x), max(a.y, b.y), max(a.z, b.z)))))
    return rbox(name, tuple(b-a), tuple((a+b)/2), m, bevel, parent)
def cyl(name, r, h, loc, m, rot=(0, 0, 0), v=32, parent=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=h, location=loc, rotation=rot); o = bpy.context.object; o.name = name; o.data.materials.append(m); bpy.ops.object.shade_smooth()
    if parent: o.parent = parent
    return o
def cone(name, r, h, loc, m, parent=None):
    bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=r, radius2=0, depth=h, location=loc); o = bpy.context.object; o.name = name; o.data.materials.append(m)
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
    def sky(name, top, bot, strength, stars=False):
        w = bpy.data.worlds.new(name); w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); N = nt.nodes; L = nt.links.new
        o = N.new("ShaderNodeOutputWorld"); tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Generated"], sp.inputs[0])
        dr = N.new("ShaderNodeValToRGB"); dr.color_ramp.elements[0].color = (*bot, 1); dr.color_ramp.elements[1].color = (*top, 1); dr.color_ramp.elements[0].position = 0.5; dr.color_ramp.elements[1].position = 0.85; L(sp.outputs["Z"], dr.inputs[0])
        bs = N.new("ShaderNodeBackground"); bs.inputs["Strength"].default_value = strength
        if stars:
            vo = N.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 380; L(tc.outputs["Generated"], vo.inputs["Vector"])
            mr = N.new("ShaderNodeMapRange"); mr.clamp = True; L(vo.outputs["Distance"], mr.inputs[0]); mr.inputs[1].default_value = 0.07; mr.inputs[2].default_value = 0.0; mr.inputs[4].default_value = 4.0
            ad = N.new("ShaderNodeMix"); ad.data_type = "RGBA"; ad.blend_type = "ADD"; ad.inputs[0].default_value = 1.0; L(dr.outputs[0], ad.inputs[6]); L(mr.outputs[0], ad.inputs[7]); L(ad.outputs[2], bs.inputs[0])
        else: L(dr.outputs[0], bs.inputs[0])
        L(bs.outputs[0], o.inputs[0]); return w
    DAY = sky("day", (0.2, 0.45, 0.95), (0.8, 0.9, 1.0), 0.9)
    DUSK = sky("dusk", (0.25, 0.2, 0.55), (1.0, 0.6, 0.35), 0.8)
    NIGHT = sky("night", (0.005, 0.008, 0.03), (0.04, 0.06, 0.16), 1.0, stars=True)
    WHITE = mat("white", (0.93, 0.93, 0.92), 0.5)
    GRASS = env.pbr("grass", "leafy_grass", (0.55, 0.9, 0.45), 0.35, bump=0.8); asph = env.pbr("asphalt", "asphalt_02", (0.75, 0.75, 0.78), 0.3); side = mat("sidewalk", (0.6, 0.6, 0.58), 0.8)
    BODYG = env.pbr("bodyg", "leafy_grass", (0.45, 0.75, 0.38), 0.4, bump=0.8); CLIFF = mat("cliff", (0.38, 0.5, 0.25), 0.9)
    TREEM = mat("treem", (0.12, 0.38, 0.15), 0.8); TRUNK = mat("trunk", (0.35, 0.22, 0.12), 0.8); LASH = mat("lash", (0.04, 0.12, 0.06), 0.9)
    rr = random.Random(7)
    def tree(p, s=1.0, m=TREEM):
        cyl("tt", 0.25*s, 1.6*s, (p[0], p[1], p[2]+0.8*s), TRUNK, v=8); cone("tc", 1.4*s, 3.6*s, (p[0], p[1], p[2]+3.2*s), m)
    # ================= THE GIANT (the land itself). torso top = street level z 0 =================
    box("lowland", (-400, -400, -12.2), (400, 400, -12.0), mat("fields", (0.78, 0.66, 0.38), 0.9), 0.0, solid=False)
    GIANT = []
    def gbox(n, a, b, bev=0.8, solid=True):
        o = box(n, a, b, BODYG, bev, solid=solid); GIANT.append(o); return o
    gbox("torso", (-30, -15, -12), (30, 15, 0.0), 1.5)
    gbox("neck", (-35, -8, -12), (-29, 8, -2), 1.0)
    HEADC = Vector((-48, 0, 0)); gbox("head", (-62, -14, -12), (-34, 14, 0.0), 3.0)
    for s_ in (-1, 1):
        gbox("arm", (-28, s_*15.5, -12), (16, s_*25, -3), 2.0); gbox("hand", (16, s_*15.5, -12), (24, s_*25, -2), 2.0)
        for k in range(4): gbox("finger", (24, s_*(16+k*2.2), -12), (28, s_*(17.6+k*2.2), -6), 0.6, solid=False)
        # legs: thigh hip(30,-4) -> knee(48, 26); shin knee -> ankle(66,-8); feet up
        th = rbox("thigh", (12, 11, 36), (39, s_*7.5, 11), BODYG, 2.5); th.rotation_euler = (0, math.atan2(18, 30), 0); GIANT.append(th)
        sh = rbox("shin", (11, 10, 39), (57, s_*7.5, 9), BODYG, 2.5); sh.rotation_euler = (0, math.atan2(18, -34), 0); GIANT.append(sh)
        GIANT.append(sph("knee", (48, s_*7.5, 25.5), (7, 6.2, 5.5), BODYG, None, 24))
        gbox("foot", (64, s_*(2.5), -12), (72, s_*(12.5), 6), 2.0)
        for k in range(7): tree((48+rr.uniform(-4, 4), s_*7.5+rr.uniform(-4, 4), 28+rr.uniform(-1, 1)), rr.uniform(0.8, 1.3))
    # the face (on top of the head, z = 8)
    EYE_L = Vector((-53, -6, 0.0)); EYE_R = Vector((-53, 6, 0.0))     # LAKE = EYE_L
    gbox("nose", (-46, -2.5, -1), (-41, 2.5, 4.5), 2.0)
    box("mouth", (-39, -7, -0.05), (-37.5, 7, 0.25), mat("mouthm", (0.2, 0.15, 0.1), 0.9), 0.3, solid=False)
    for s_ in (-1, 1):
        for k in range(8): sph("brow", (-59.5+0.3*k*0, s_*(3+k*0.9), 0.7), (1.2, 0.8, 0.8), TREEM, None, 10)
    # closed right eye: a grassy lid + lashes
    sph("lidR", EYE_R, (3.0, 4.6, 0.9), BODYG, None, 24)
    WATER = mat("water", (0.15, 0.35, 0.55), 0.04); wb = WATER.node_tree.nodes["Principled BSDF"]; wb.inputs["Coat Weight"].default_value = 1.0; wb.inputs["Coat Roughness"].default_value = 0.02
    # the lake (left eye): two half-lids that are lake on top; under them the eyeball
    LIDU = empty("lidU", EYE_L); LIDD = empty("lidD", EYE_L)
    for e_, sgn in ((LIDU, -1), (LIDD, 1)):
        o = cyl("lakehalf", 1.0, 0.3, (sgn*1.5, 0, 0.12), WATER, v=40, parent=e_); o.scale = (1.5, 4.6, 1)
        rbox("lidrim", (3.0, 9.2, 0.5), (sgn*1.5, 0, -0.15), BODYG, 0.2, e_)
    for e_, sgn in ((LIDU, -1), (LIDD, 1)):   # the halves are clipped by flat inner faces — fake it with the rim boxes; the lashes sit on the lower lid
        pass
    for k in range(11):
        a_ = (k-5)/5.0; tree_loc = Vector((3.4+0.6*(1-a_*a_), a_*4.2, 0.0))
        c_ = cone("lashc", 0.45, 3.0, (tree_loc.x, tree_loc.y, 1.3), LASH, parent=LIDD); c_.rotation_euler = (R(-20*a_), R(40), 0)
    for k in range(9):
        a_ = (k-4)/4.0; c_ = cone("lashr", 0.45, 3.0, (EYE_R.x+3.3+0.5*(1-a_*a_), EYE_R.y+a_*4.0, EYE_R.z+1.3), LASH); c_.rotation_euler = (R(-20*a_), R(40), 0)
    EYEB = empty("eyeball", EYE_L+Vector((0, 0, -2.6)))
    sph("sclera", (0, 0, 0), (4.3, 4.3, 4.3), mat("sclera", (0.96, 0.95, 0.9), 0.15), EYEB, 48)
    IRIS = empty("iris", (0, 0, 0), EYEB)
    sph("irisd", (0, 0, 3.95), (2.4, 2.4, 0.6), emit_mat("irism", (0.15, 0.75, 0.55), 0.6), IRIS, 40); sph("pupil", (0, 0, 4.35), (1.1, 1.1, 0.35), mat("pupil", (0.01, 0.01, 0.01), 0.1), IRIS, 32)
    sph("glint", (0.9, -0.8, 4.55), (0.35, 0.35, 0.1), emit_mat("glint", (1, 1, 1), 6), IRIS, 12)
    EYEL = light("eyel", "POINT", (0.5, 1.0, 0.8), 0, EYE_L+Vector((0, 0, 6)), 2.0)
    # trees scattered over the body (not on the street)
    for k in range(60):
        x, y = rr.uniform(-28, 28), rr.choice([-1, 1])*rr.uniform(12.5, 14.5); tree((x, y, 0), rr.uniform(0.7, 1.1))
    for k in range(40):
        x, y = rr.uniform(-26, 14), rr.choice([-1, 1])*rr.uniform(16, 24); tree((x, y, -3 if abs(y) < 25 else -12), rr.uniform(0.8, 1.2))
    for k in range(30):
        x, y = rr.uniform(-60, -36), rr.uniform(-13, 13)
        if (Vector((x, y))-EYE_L.xy).length > 6.5 and (Vector((x, y))-EYE_R.xy).length > 6.5 and not (-47 < x < -34 and abs(y) < 9): tree((x, y, 0), rr.uniform(0.7, 1.0))
    for k in range(60):
        p_ = (rr.uniform(-200, 200), rr.uniform(-200, 200), -12)
        if not (-75 < p_[0] < 85 and -40 < p_[1] < 40): tree(p_, rr.uniform(1.2, 2.2))
    # ================= the town on his chest =================
    box("road", (-29, -3.2, 0), (29, 3.2, 0.05), asph, 0.0, solid=False)
    for x in range(-28, 28, 6): box("dash", (x, -0.12, 0.05), (x+3, 0.12, 0.06), WHITE, 0.0, solid=False)
    for sy in (1, -1): box("walk", (-29, 3.2 if sy > 0 else -5.2, 0), (29, 5.2 if sy > 0 else -3.2, 0.18), side, 0.0, solid=False)
    cols = [(0.9, 0.35, 0.3), (0.35, 0.55, 0.95), (0.98, 0.85, 0.45), (0.45, 0.75, 0.45), (0.95, 0.6, 0.4), (0.6, 0.5, 0.9), (0.9, 0.9, 0.85), (0.5, 0.8, 0.85)]
    roof1 = env.pbr("roofA", "clay_roof_tiles_02", (1, 1, 1), 0.6); roof2 = env.pbr("roofB", "grey_roof_tiles", (1, 1, 1), 0.6)
    WINM = emit_mat("winm", (1.0, 0.8, 0.45), 0.0)
    HOUSES = []
    def house(x, wall, roof, door, y0=7.0, hollow=False):
        e = empty("house", (x, y0+3, 0)); HOUSES.append(e)
        if not hollow: rbox("wall", (6.4, 6, 4.2), (0, 0, 2.1), wall, 0.05, e)
        else:
            rbox("wE", (0.2, 6, 4.2), (3.1, 0, 2.1), wall, 0.02, e); rbox("wN", (6.4, 0.2, 4.2), (0, 2.9, 2.1), wall, 0.02, e); rbox("wS", (6.4, 0.2, 4.2), (0, -2.9, 2.1), wall, 0.02, e)
            rbox("wW1", (0.2, 6, 1.0), (-3.1, 0, 0.5), wall, 0.02, e); rbox("wW2", (0.2, 6, 1.6), (-3.1, 0, 3.4), wall, 0.02, e)
            rbox("wW3", (0.2, 2.6, 1.6), (-3.1, -1.7, 1.8), wall, 0.02, e); rbox("wW4", (0.2, 1.6, 1.6), (-3.1, 2.2, 1.8), wall, 0.02, e)
            rbox("ceil", (6.4, 6, 0.2), (0, 0, 4.2), WHITE, 0.02, e); rbox("ifl", (6.2, 5.8, 0.05), (0, 0, 0.03), wood("ifloor"), 0.0, e)
            rbox("part", (0.15, 6, 3.0), (0.3, 0, 1.5), wall, 0.02, e); rbox("part2", (0.15, 6, 1.2), (0.3, 0, 3.6), wall, 0.02, e)
        for s in (-1, 1):
            r = rbox("roof", (7.2, 3.8, 0.3), (0, s*1.5, 5.25), roof, 0.05, e); r.rotation_euler = (math.radians(-s*35), 0, 0)
        rbox("door", (1.1, 0.08, 2.2), (0, -3.02, 1.1), door, 0.03, e)
        for wx in (-1.9, 1.9): rbox("win", (1.3, 0.06, 1.2), (wx, -3.02, 2.4), WINM, 0.02, e)
        return e
    HX = [-21, -11, -1, 9, 19]
    for i, x in enumerate(HX):
        wl = env.pbr(f"wall{i}", "painted_plaster_wall", tuple(0.3+0.6*v for v in cols[i]), 0.5); house(x, wl, roof1 if i % 2 else roof2, mat(f"door{i}", (0.3, 0.4, 0.9) if i % 2 else (0.55, 0.25, 0.15), 0.5), hollow=(i == 0))
    KH = HOUSES[0]   # the kid's house (x -21), hollow. window in the WEST wall looking at the head
    KWIN = Vector((-24.1, 10.6, 1.8))
    PANE = rbox("pane", (0.04, 1.6, 1.6), (-3.1, 0.6, 1.8), mat("glass", (0.8, 0.9, 1.0), 0.02), 0.0, KH); gp = PANE.data.materials[0].node_tree.nodes["Principled BSDF"]; gp.inputs["Transmission Weight"].default_value = 1.0
    rbox("wframe", (0.12, 0.08, 1.7), (-3.05, 0.6, 1.8), WHITE, 0.01, KH)
    # kid's bed (west room) + grandma's armchair (east room)
    BEDP = Vector((-21.8, 11.6, 0)); bw = wood("bedw"); quilt = cloth("quilt", (0.85, 0.3, 0.3), "knit", 0.8); sheet = mat("sheet", (0.95, 0.95, 0.97), 0.7)
    box("bframe", BEDP+Vector((-0.8, -1.4, 0)), BEDP+Vector((0.8, 1.4, 0.45)), bw, 0.04, solid=False); box("bmatt", BEDP+Vector((-0.75, -1.35, 0.45)), BEDP+Vector((0.75, 1.35, 0.7)), sheet, 0.06, solid=False)
    box("bpil", BEDP+Vector((-0.5, 0.8, 0.68)), BEDP+Vector((0.5, 1.3, 0.78)), sheet, 0.04, solid=False); box("blanket", BEDP+Vector((-0.8, -1.42, 0.55)), BEDP+Vector((0.8, 0.55, 1.05)), quilt, 0.1, solid=False)
    TISS = []
    for k in range(6): TISS.append(sph("tissue", BEDP+Vector((0.9+0.2*math.cos(k*2), -0.6+0.3*math.sin(k*2.3), 0.05)), (0.12, 0.12, 0.08), WHITE, None, 8))
    ACH = Vector((-18.6, 11.4, 0)); box("achair", ACH+Vector((-0.6, -0.5, 0)), ACH+Vector((0.6, 0.6, 0.6)), mat("achm", (0.5, 0.3, 0.5), 0.7), 0.1, solid=False); box("achb", ACH+Vector((-0.6, 0.4, 0.5)), ACH+Vector((0.6, 0.6, 1.5)), mat("achm2", (0.5, 0.3, 0.5), 0.7), 0.1, solid=False)
    LAMPK = light("lampk", "POINT", (1.0, 0.75, 0.45), 0, Vector((-20.5, 9.0, 3.2)), 0.3)
    MOONL = light("moonl", "AREA", (0.5, 0.65, 1.0), 0, Vector((-30, 9.6, 6)), 6.0); MOONL.rotation_euler = (0, R(-60), 0)
    # the church (x 14, south side) with its sock-stuffed bell
    CH = Vector((14, -11.5, 0)); chw = mat("churchw", (0.92, 0.9, 0.85), 0.6)
    box("church", CH+Vector((-3, -3, 0)), CH+Vector((3, 3, 5)), chw, 0.05); box("tower", CH+Vector((-1.2, 1.8, 0)), CH+Vector((1.2, 4.2, 6.8)), chw, 0.05); box("ttop", CH+Vector((-1.25, 1.75, 9.0)), CH+Vector((1.25, 4.25, 9.3)), chw, 0.03)
    for dx in (-1.1, 1.0):
        for dy in (1.85, 4.0): box("tpost", CH+Vector((dx, dy, 6.8)), CH+Vector((dx+0.15, dy+0.15, 9.0)), chw, 0.01, solid=False)
    cone("spire", 1.8, 4, CH+Vector((0, 3.0, 11)), roof2)
    BELL = CH+Vector((0, 3.0, 7.8)); cone("bell", 0.7, 1.0, BELL, mat("bellm", (0.85, 0.65, 0.25), 0.25))
    for k in range(7):
        s_ = rbox("sock", (0.18, 0.12, 0.6), (BELL.x-0.45+k*0.15, BELL.y-0.75+0.1*math.sin(k), BELL.z-0.6), mat(f"sock{k}", cols[k], 0.8), 0.05); s_.rotation_euler = (R(10*math.sin(k*2)), R(15*math.cos(k)), 0)
        # the rooster (blocky) with a tiny muzzle
    ROO = empty("rooster", FAR); rw = mat("roow", (0.95, 0.92, 0.85), 0.6); rred = mat("roor", (0.9, 0.1, 0.1), 0.4); ry = mat("rooy", (1, 0.75, 0.1), 0.4)
    rbox("rbody", (0.5, 0.7, 0.5), (0, 0, 0.6), rw, 0.12, ROO); RHEAD = empty("rhead", (0, -0.35, 1.05), ROO)
    rbox("rh", (0.32, 0.32, 0.38), (0, 0, 0), rw, 0.08, RHEAD); rbox("comb", (0.08, 0.3, 0.25), (0, 0.02, 0.28), rred, 0.03, RHEAD); rbox("beak", (0.12, 0.16, 0.1), (0, -0.22, -0.02), ry, 0.02, RHEAD)
    rbox("muzzle", (0.2, 0.24, 0.16), (0, -0.22, -0.02), mat("muzm", (0.25, 0.15, 0.1), 0.7), 0.04, RHEAD); rbox("strap", (0.36, 0.05, 0.04), (0, -0.12, 0.0), mat("muzm2", (0.25, 0.15, 0.1), 0.7), 0.01, RHEAD)
    for x in (-0.12, 0.12): sph("reye", (x, -0.16, 0.06), (0.03, 0.01, 0.04), mat("reyem", (0.02, 0.02, 0.02), 0.3), RHEAD, 8); rbox("rleg", (0.06, 0.06, 0.35), (x, 0, 0.18), ry, 0.01, ROO)
    for k in range(4): t_ = rbox("tail", (0.08, 0.35, 0.08), (0, 0.4, 0.8+k*0.08), mat(f"tailm{k}", (0.1, 0.3+0.1*k, 0.2), 0.4), 0.02, ROO); t_.rotation_euler = (R(-40+15*k), 0, 0)
    # fireworks-banned sign
    SIGN = Vector((-6, -5.6, 0.18)); cyl("spost", 0.06, 2.4, SIGN+Vector((0, 0, 1.2)), mat("spm", (0.3, 0.3, 0.3), 0.4)); box("splate", SIGN+Vector((-0.8, -0.04, 1.8)), SIGN+Vector((0.8, 0.04, 2.8)), WHITE, 0.03, solid=False)
    t_ = text3d("NO", SIGN+Vector((0, -0.06, 2.45)), 0.32, mat("signr", (0.85, 0.1, 0.1), 0.4)); t_.data.extrude = 0.01; t_ = text3d("FIREWORKS", SIGN+Vector((0, -0.06, 2.05)), 0.2, mat("signk", (0.05, 0.05, 0.05), 0.4)); t_.data.extrude = 0.01
    t_ = text3d("FOREVER", SIGN+Vector((0, -0.06, 1.88)), 0.12, mat("signk2", (0.05, 0.05, 0.05), 0.4)); t_.data.extrude = 0.01
    ROCKET = empty("rocket", FAR); cyl("rk", 0.08, 0.6, (0, 0, 0.3), mat("rkm", (0.9, 0.2, 0.2), 0.4), v=12, parent=ROCKET); cone("rkt", 0.1, 0.2, (0, 0, 0.7), mat("rkt", (0.95, 0.85, 0.2), 0.4), parent=ROCKET)
    # ================= CAST =================
    KID = noob_full("kid"); KID.root.scale = (0.72,)*3
    NOSE = sph("rednose", (0, -HR-0.02, -0.02), (0.08, 0.05, 0.07), mat("rnose", (0.95, 0.25, 0.25), 0.4), KID.head, 12)
    MOM = RChar("mom", (0.86, 0.64, 0.47), (0.55, 0.75, 0.95), (0.85, 0.85, 0.9), "npc"); dress(MOM, cloth("momr", (0.55, 0.75, 0.95), "knit", 0.8), cloth("momp", (0.85, 0.85, 0.9), "knit", 0.8)); add_hair(MOM, "long"); MOM.root.scale = (0.85,)*3
    GMA = RChar("gma", (0.95, 0.8, 0.68), (0.7, 0.55, 0.85), (0.55, 0.5, 0.6), "npc"); dress(GMA, cloth("gms", (0.7, 0.55, 0.85), "knit", 0.8), cloth("gmp", (0.55, 0.5, 0.6), "knit")); add_hair(GMA, "bob", col=(0.85, 0.85, 0.88)); GMA.root.scale = (0.85,)*3
    for x in (-1, 1): cyl("muff", 0.17, 0.12, (x*(HR+0.06), 0, 0.02), mat("muffm", (0.95, 0.35, 0.6), 0.9), rot=(0, R(90), 0), v=20, parent=GMA.head)
    cyl("muffband", 0.02, 2*HR+0.12, (0, 0, HH/2+0.04), mat("muffb", (0.3, 0.3, 0.3), 0.4), rot=(0, R(90), 0), v=8, parent=GMA.head)
    BROWN = RChar("brown", (0.62, 0.42, 0.3), (0.55, 0.35, 0.2), (0.25, 0.3, 0.45), "npc"); dress(BROWN, cloth("brs", (0.55, 0.35, 0.2), "knit", 0.8), cloth("brp", (0.25, 0.3, 0.45), "denim")); add_hair(BROWN, "gpa", z=0.1, s=(0.9, 0.9, 0.62)); BROWN.root.scale = (0.85,)*3
    K1 = RChar("k1", (0.92, 0.72, 0.56), (0.95, 0.5, 0.2), (0.3, 0.3, 0.45), "npc"); dress(K1, cloth("k1s", (0.95, 0.5, 0.2), "knit", 0.8), cloth("k1p", (0.3, 0.3, 0.45), "denim")); add_hair(K1, "messy"); K1.root.scale = (0.72,)*3
    K2 = RChar("k2", (0.62, 0.42, 0.3), (0.95, 0.55, 0.75), (0.3, 0.3, 0.45), "npc"); dress(K2, cloth("k2s", (0.95, 0.55, 0.75), "knit", 0.8), cloth("k2p", (0.3, 0.3, 0.45), "denim")); add_hair(K2, "pig"); K2.root.scale = (0.72,)*3
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24
    CAST = (KID, MOM, GMA, BROWN, K1, K2)
    FILL = light("fill", "AREA", (0.9, 0.92, 1.0), 0, (0, 0, 0), 1.2)
    HBASE = [h.location.copy() for h in HOUSES]
    PANE.hide_render = True
    for o in KH.children:
        if o.name.startswith('wframe'): o.hide_render = True

    def amp(t): f = min(int(t*FPS), len(AMP)-1); return AMP[f] if f >= 0 else 0.0
    def push(a, b, u): return Vector(a).lerp(Vector(b), ease(u))
    def yaw_to(a, b): v = Vector(tuple(b)[:2])-Vector(tuple(a)[:2]); return math.degrees(math.atan2(v.x, -v.y))
    def orbit(c, r, a0, a1, u, z, tz=None):
        a = R(lerp(a0, a1, ease(u))); c = Vector(c); return c+Vector((r*math.sin(a), -r*math.cos(a), z)), c+Vector((0, 0, tz if tz is not None else z))
    def face(ch, expr, t, seed, talk=0.0):
        ch.set_expr(expr); ch.mouth(talk if talk > 0.12 else 0.0, blink(t, seed) and expr not in ("sleep", "creepy"))
    def eye(open_, look=(0.0, 0.0)):
        o = ease(max(0.0, min(1.0, open_)))
        LIDU.location = EYE_L+Vector((-3.4*o, 0, -0.6*o)); LIDD.location = EYE_L+Vector((3.4*o, 0, -0.6*o))
        LIDU.rotation_euler = (0, R(-25*o), 0); LIDD.rotation_euler = (0, R(25*o), 0)
        EYEB.location = EYE_L+Vector((0, 0, lerp(-4.5, -0.6, o))); IRIS.rotation_euler = (R(look[0]), R(look[1]), 0)
    def weather(kind):
        sc.world = {"day": DAY, "dusk": DUSK, "night": NIGHT}[kind]
        sun.data.energy = {"day": 3.2, "dusk": 2.0, "night": 0.9}[kind]; sun.data.color = {"day": (1, 0.93, 0.8), "dusk": (1, 0.6, 0.35), "night": (0.5, 0.6, 1.0)}[kind]
        sun.rotation_euler = {"day": (R(50), 0, R(160)), "dusk": (R(78), 0, R(110)), "night": (R(55), 0, R(150))}[kind]
        estr(WINM, 3.0 if kind == "night" else 0.0)
    def shake_houses(t, amt, slide=0.0):
        for h, b in zip(HOUSES, HBASE):
            ph = b.x*0.37; h.location = b+Vector((amt*0.08*math.sin(t*31+ph)-slide*(b.x+40)*0.04, amt*0.05*math.sin(t*27+ph)-slide*1.2, 0)); h.rotation_euler = (R(amt*0.6*math.sin(t*23+ph)+slide*3), R(slide*(6 if b.x > 0 else -4)), 0)

    REVEAL = [0.0]
    def frame(t):
        for ch in CAST: ch.root.location = FAR
        ROO.location = FAR; ROCKET.location = FAR; NOSE.hide_render = True
        for h, b in zip(HOUSES, HBASE): h.location = b; h.rotation_euler = (0, 0, 0)
        for o in (LAMPK, MOONL, EYEL): o.data.energy = 0
        for o in TISS: o.hide_render = True
        PANE.hide_render = True; PANE.rotation_euler = (0, 0, 0); PANE.location = (-3.1, 0.6, 1.8)
        eye(0.0)
        fstop = 0; fill = 0.0; shake = 0.015; lens = 30; tk = amp(t); w = "day"
        KP = Vector((-23.0, 5.2, 0.18))
        # ======== HOOK ========
        if t < 2.15:     # "In this town, the hills are knees..." — rising over the roofs toward two green hills
            u = ramp(t, 0, 2.15); loc = push((-6, -2.2, 1.4), (2, -2.0, 4.5), u); tgt = Vector((48, 0, 19)); lens = 20
        elif t < 3.68:   # "...and the lake is an eye." — skimming toward the lake; its tall lash-trees
            u = ramp(t, 2.15, 3.68); loc = push(EYE_L+Vector((16, -10, 6)), EYE_L+Vector((10, -6, 4.5)), u); tgt = EYE_L+Vector((0, 0, 0.5)); lens = 22
        elif t < 4.8:    # "Closed." — low over the water. it bulges, just a little.
            eye(0.04+0.03*math.sin(t*6)); u = ramp(t, 3.68, 4.8); loc = push(EYE_L+Vector((6.5, -8, 6.5)), EYE_L+Vector((5.5, -6.5, 5.5)), u); tgt = EYE_L+Vector((-0.5, 0, 0.2)); lens = 26
        elif t < 6.5:    # "We live on a sleeping giant." — rush over the town to the edge of the chest; the drop to the land far below
            u = ramp(t, 4.8, 6.5); loc = push((-2, -6, 6), (6, -40, 7), u); tgt = push((2, -8, 0.5), (0, -6, -3), u); lens = 20
        elif t < 7.45:   # "If he wakes up..." — the street shudders
            shake_houses(t, 1.5); u = ramp(t, 6.5, 7.45); loc = push((-6, -4.2, 1.6), (-5, -3.8, 1.8), u); tgt = Vector((-3, 7, 2.5)); lens = 18; shake = 0.08
        elif t < 9.2:    # "...the whole town slides off." — the houses tilt and slide toward the edge
            sl = 2.5*ease(ramp(t, 7.5, 9.0)); shake_houses(t, 1.0, sl); u = ramp(t, 7.45, 9.2); loc = push((-12, -12, 7), (-14, -14, 9), u); tgt = Vector((-2, 6, 1)); lens = 20; shake = 0.06
        # ======== WORLD ========
        elif t < 10.6:   # "That's why the church bell..." — up the steeple
            u = ramp(t, 9.2, 10.6); loc = push(CH+Vector((3, -8, 2.0)), CH+Vector((2.5, -6, 6.0)), u); tgt = BELL+Vector((0, 0, lerp(-5, -0.2, ease(u)))); lens = 24
        elif t < 11.26:  # "...is stuffed with socks." — snap close on the bell
            loc = BELL+Vector((1.2, -2.4, -0.4)); tgt = BELL+Vector((0, 0, -0.4)); lens = lerp(30, 40, ease(ramp(t, 10.6, 10.9))); shake = 0.02
        elif t < 13.47:  # "Why Mr. Brown's rooster wears a tiny muzzle." — it tries to crow: "mmmf"
            rp = Vector((-9, -5.4, 0.18)); ROO.location = rp; ROO.rotation_euler = (0, 0, R(-20)); RHEAD.rotation_euler = (R(-30*max(0, math.sin((t-11.3)*5))), 0, 0)
            act(BROWN, t, (-10.6, -6.4, 0.18), -30, seed=5); face(BROWN, "smug", t, 5)
            if t < 12.3: u = ramp(t, 11.26, 12.3); loc = push(rp+Vector((1.6, -2.6, 1.0)), rp+Vector((1.1, -1.9, 0.9)), u); tgt = rp+Vector((-0.6, 0, 0.9)); lens = 24
            else: u = ramp(t, 12.3, 13.47); loc = push(rp+Vector((0.7, -1.8, 1.1)), rp+Vector((0.5, -1.4, 1.1)), u); tgt = rp+Vector((0, -0.35, 1.05)); lens = 30; fstop = 2.4
        elif t < 16.1:   # "And why fireworks are banned. Forever." — a kid with a rocket; the sign; Mr. Brown takes it
            kp = SIGN+Vector((1.6, 0.4, 0)); act(K1, t, tuple(kp), 0, base={"armR": (-60, 0, 10)}, seed=6); face(K1, "happy" if t < 14.9 else "sad", t, 6)
            if t < 15.0: ROCKET.location = kp+Vector((0.45, -0.5, 0.9))
            act(BROWN, t, tuple(kp+Vector((1.6, 0.6, 0))), yaw_to(kp+Vector((1.6, 0.6, 0)), kp), base={"armR": (-60, 0, 10)} if t > 14.7 else None, seed=5); face(BROWN, "angry", t, 5)
            if t < 14.85: u = ramp(t, 13.47, 14.85); loc = push(kp+Vector((-0.5, -3.0, 1.4)), kp+Vector((-0.3, -2.3, 1.3)), u); tgt = kp+Vector((0, 0, 1.1)); lens = 24
            else: u = ramp(t, 14.85, 16.1); loc = push(SIGN+Vector((0.3, -2.6, 2.3)), SIGN+Vector((0.2, -1.6, 2.35)), u); tgt = SIGN+Vector((0, 0, 2.3)); lens = 28
        # ======== THE RULE (dusk) ========
        elif t < 17.54:  # "There's only one rule." — dusk; two kids tiptoe past on the sidewalk
            w = "dusk"
            for c, x0, sd in ((K1, -4, 6), (K2, -2.8, 7)):
                p = Vector((x0+0.6*(t-16.1), 4.2, 0.18+0.05*abs(math.sin(t*6)))); act(c, t, tuple(p), 90, walk=2.0, base={"armL": (-40, 0, -20), "armR": (-40, 0, 20)}, seed=sd); face(c, "scared", t, sd)
            u = ramp(t, 16.1, 17.54); loc = push((-6, -1.5, 0.6), (-5, -1.2, 0.7), u); tgt = Vector((-2.5, 4.2, 0.7)); lens = 24
        elif t < 17.73:  # "Never."
            w = "dusk"; act(KID, t, tuple(KP), 0, base={"armR": (-110, 0, -20)}, seed=1); face(KID, "neutral", t, 1)
            loc = KP+Vector((0.1, -1.6, 1.5)); tgt = KP+Vector((0, 0, 1.55)); lens = 30
        elif t < 18.35:  # "Wake." — the lake, its lashes against the dusk
            w = "dusk"; loc = EYE_L+Vector((7, -3, 2.2)); tgt = EYE_L; lens = lerp(26, 32, ramp(t, 17.73, 18.35))
        elif t < 19.42:  # "Him." — from high above: the closed lake-eye, the nose-hill... almost a face
            w = "dusk"; u = ramp(t, 18.35, 19.42); loc = push(HEADC+Vector((6, -1, 26)), HEADC+Vector((5, -1, 22)), u); tgt = HEADC+Vector((1, 0, 0)); lens = 22
        # ======== THE HERO (night, his room) ========
        elif t < 19.97:  # "Me?" — whip-in to him snoring in bed
            w = "night"; LAMPK.data.energy = 60; MOONL.data.energy = 300; fill = 1.0
            lp = BEDP+Vector((0, 1.25-2.65*0.72+0.1, 0.7+0.25*0.72)); KID.pose(tuple(lp), 0, armL=(0, 0, -4), armR=(0, 0, 4), lean=-90); face(KID, "sleep", t, 1); KID.mouth(0.6+0.4*math.sin(t*8), False)
            u = eout(ramp(t, 19.42, 19.7)); loc = push(Vector((-23.7, 7.6, 2.4)), Vector((-23.0, 9.0, 2.0)), u); tgt = BEDP+Vector((0, 0.7, 0.9)); lens = 22
        elif t < 21.65:  # "I'm the loudest snorer in town." — the blanket flaps with every snore; orbit
            w = "night"; LAMPK.data.energy = 60; MOONL.data.energy = 300; fill = 1.0; sn = 0.5+0.5*math.sin(t*5)
            lp = BEDP+Vector((0, 1.25-2.65*0.72+0.1, 0.7+0.25*0.72)); KID.pose(tuple(lp), 0, armL=(0, 0, -4), armR=(0, 0, 4), lean=-90); face(KID, "sleep", t, 1); KID.mouth(sn, False)
            u = ramp(t, 19.97, 21.65); loc = push(Vector((-23.7, 9.6, 2.3)), Vector((-22.9, 9.4, 2.0)), u); tgt = BEDP+Vector((0, 0.6, 0.95)); lens = 24; shake = 0.015+0.02*sn
        elif t < 23.42:  # "My snoring shakes the windows." — the window rattles in its frame
            w = "night"; LAMPK.data.energy = 60; MOONL.data.energy = 300; fill = 0.8; sn = max(0, math.sin(t*5))
            h0 = HOUSES[0]; b0 = HBASE[0]; h0.location = b0+Vector((0.04*sn*math.sin(t*55), 0.03*sn*math.sin(t*61), 0)); h0.rotation_euler = (R(0.4*sn*math.sin(t*43)), 0, 0)
            u = ramp(t, 21.65, 23.42); loc = push(Vector((-17.5, -1.5, 1.4)), Vector((-18.3, -0.5, 1.6)), u); tgt = Vector((-21.0, 7.0, 2.8)); lens = 20; shake = 0.01+0.03*sn
        elif t < 25.25:  # "Grandma sleeps with earmuffs." — next room: grandma in her armchair, pink earmuffs, smiling
            w = "night"; LAMPK.data.energy = 60; MOONL.data.energy = 300; fill = 1.0
            act(GMA, t, tuple(ACH+Vector((0, 0.05, -0.05))), 0, legs=(-90, -90), base={"armL": (-30, 0, -8), "armR": (-30, 0, 8)}, head=(10, 0, 8*math.sin(t)), seed=8, energy=0.2); face(GMA, "sleep", t, 8)
            u = ramp(t, 23.42, 25.25); loc = push(ACH+Vector((-0.7, -2.2, 1.6)), ACH+Vector((-0.5, -1.6, 1.55)), u); tgt = ACH+Vector((0, 0.1, 1.45)); lens = 26
        elif t < 28.3:   # "Mom always says: your snoring sounds just like the wind, sweetie..."
            w = "night"; LAMPK.data.energy = 60; MOONL.data.energy = 300; fill = 1.0
            lp = BEDP+Vector((0, 1.25-2.65*0.72+0.1, 0.7+0.25*0.72)); KID.pose(tuple(lp), 0, armL=(0, 0, -4), armR=(0, 0, 4), lean=-90); face(KID, "sleep", t, 1); KID.mouth(0.5+0.5*math.sin(t*5), False)
            mp = Vector((-21.0, 9.6, 0.03)); act(MOM, t, tuple(mp), yaw_to(mp, BEDP), talk=tk, seed=3); face(MOM, "tender", t, 3, talk=tk)
            if t < 26.9: u = ramp(t, 25.25, 26.9); loc = push(Vector((-23.6, 11.8, 2.1)), Vector((-23.4, 11.2, 2.0)), u); tgt = Vector((-21.4, 10.3, 1.4)); lens = 22
            else: u = ramp(t, 26.9, 28.3); loc = push(mp+Vector((-0.7, 1.6, 1.85)), mp+Vector((-0.45, 1.15, 1.85)), u); tgt = mp+Vector((0, 0, 1.85)); lens = 28; fstop = 2.6
        elif t < 29.5:   # "...it's his lullaby." — outside: the sleeping lake under the stars, calm
            w = "night"; eye(0.0); EYEL.data.energy = 300; u = ramp(t, 28.3, 29.5); loc = push(EYE_L+Vector((12, -6, 5)), EYE_L+Vector((10, -5, 4)), u); tgt = EYE_L; lens = 24
        # ======== THE NIGHT IT WENT QUIET ========
        elif t < 31.68:  # "Then one night, I caught a cold." — red nose, tissues, ACHOO
            w = "night"; LAMPK.data.energy = 60; MOONL.data.energy = 300; fill = 1.0; NOSE.hide_render = False
            for o in TISS: o.hide_render = False
            sp = BEDP+Vector((0.0, -0.3, 0.7)); act(KID, t, tuple(sp), 0, legs=(-90, -90), react="flinch" if t > 30.7 else None, react_t0=30.75, seed=1); face(KID, "sad" if t < 30.7 else "shock", t, 1)
            u = ramp(t, 29.5, 31.68); loc = push(sp+Vector((0.6, -2.0, 1.6)), sp+Vector((0.4, -1.5, 1.6)), u); tgt = sp+Vector((0, 0, 1.55)); lens = 26; shake = 0.015+0.06*math.exp(-((t-30.8)/0.08)**2)
        elif t < 33.75:  # "My nose was blocked. No snoring." — asleep, mouth shut, silent. the room is too still
            w = "night"; LAMPK.data.energy = 15; MOONL.data.energy = 300; fill = 0.6; NOSE.hide_render = False
            lp = BEDP+Vector((0, 1.25-2.65*0.72+0.1, 0.7+0.25*0.72)); KID.pose(tuple(lp), 0, armL=(0, 0, -4), armR=(0, 0, 4), lean=-90); face(KID, "sleep", t, 1); KID.mouth(0.0, False)
            u = ramp(t, 31.68, 33.75); loc = push(lp+Vector((0.5, 0.2, 1.6)), lp+Vector((0.3, 0.6, 1.2)), u); tgt = lp+Vector((0, 1.3, 0.35)); lens = 28
        elif t < 35.33:  # "And the town was quiet." — the night street, nothing moves
            w = "night"; u = ramp(t, 33.75, 35.33); loc = push((10, -2, 1.0), (8, -2, 1.0), u); tgt = Vector((-10, 2, 1.5)); lens = 22; shake = 0.0
        elif t < 36.28:  # "Too quiet." — the lake. a ripple.
            w = "night"; EYEL.data.energy = 300; eye(0.05*ease(ramp(t, 35.4, 36.2))); loc = EYE_L+Vector((7.5, -6, 5.5)); tgt = EYE_L+Vector((0, 0, 0.2)); lens = 28; shake = 0.0
        elif t < 37.48:  # "The ground rumbled." — the street shakes, lamps sway
            w = "night"; shake_houses(t, 2.0); eye(0.08); u = ramp(t, 36.28, 37.48); loc = push((-6, -3, 1.0), (-5.5, -2.6, 1.2), u); tgt = Vector((-3, 7, 2.6)); lens = 20; shake = 0.12
        elif t < 38.88:  # "The houses started to slide." — they tilt toward the edge
            w = "night"; sl = 0.5*ease(ramp(t, 37.5, 38.8)); shake_houses(t, 2.0, sl); u = ramp(t, 37.48, 38.88); loc = push((-14, -10, 6), (-15, -11, 7), u); tgt = Vector((-4, 7, 1)); lens = 20; shake = 0.1
        elif t < 40.46:  # "And the lake... opened." — the water splits: underneath, a GIANT eye
            w = "night"; o = ease(ramp(t, 39.0, 40.4)); eye(o, (0, 0)); EYEL.data.energy = 2500*o
            u = ramp(t, 38.88, 40.46); loc = push(EYE_L+Vector((9, -9, 6)), EYE_L+Vector((12, -11, 9)), u); tgt = EYE_L+Vector((0, 0, 0.5)); lens = 22; shake = 0.06
        elif t < 41.8:   # "A giant eye." — the iris swivels... toward the houses
            w = "night"; lk = ease(ramp(t, 40.5, 41.6)); eye(1.0, (0, 40*lk)); EYEL.data.energy = 2500
            loc = EYE_L+Vector((7, -1, 7.5)); tgt = EYE_L+Vector((0, 0, 1.5)); lens = lerp(24, 30, ramp(t, 40.46, 41.8)); shake = 0.03
        elif t < 42.94:  # "Looking right at me." — through his window: the huge eye, staring in. he's frozen.
            w = "night"; eye(1.0, (0, 40)); EYEL.data.energy = 2500; NOSE.hide_render = False; MOONL.data.energy = 300; fill = 0.3
            kp = Vector((-23.5, 10.6, 0.03)); act(KID, t, tuple(kp), yaw_to(kp, EYE_L), react="scared", react_t0=41.85, seed=1); face(KID, "shock", t, 1)
            u = ramp(t, 41.8, 42.94); loc = push(EYE_L+Vector((6.0, 10.0, 4.0)), EYE_L+Vector((6.8, 10.4, 3.8)), u); tgt = kp+Vector((0, 0, 1.5)); lens = lerp(40, 60, u)
        elif t < 45.5:   # "So I did the only thing I'm good at." — he breathes in... and IN... chest swells
            w = "night"; eye(1.0, (0, 40)); EYEL.data.energy = 2500; NOSE.hide_render = False; MOONL.data.energy = 300; fill = 0.6
            kp = Vector((-23.5, 10.6, 0.03)); inh = ease(ramp(t, 43.6, 45.4)); act(KID, t, tuple(kp), yaw_to(kp, EYE_L), base={"armL": (-20, 0, -30*inh), "armR": (-20, 0, 30*inh)}, head=(-15*inh, 0, 0), seed=1); face(KID, "lock", t, 1)
            KID.torso.scale = (1+0.15*inh, 1+0.2*inh, 1)
            u = ramp(t, 42.94, 45.5); loc = push(Vector((-27.2, 9.6, 1.9)), Vector((-26.4, 9.9, 1.8)), u); tgt = kp+Vector((0, 0, 1.45)); lens = 26
        elif t < 47.62:  # *HHHNNNNNK* — the snore blasts the window open; trees bend; the whole town hears it
            w = "night"; eye(1.0, (0, 40)); EYEL.data.energy = 2500; NOSE.hide_render = False; MOONL.data.energy = 300; fill = 0.6
            kp = Vector((-23.5, 10.6, 0.03)); act(KID, t, tuple(kp), yaw_to(kp, EYE_L), base={"armL": (-10, 0, -10), "armR": (-10, 0, 10)}, head=(-20, 0, 0), seed=1); face(KID, "sleep", t, 1); KID.mouth(1.0, False)
            KID.torso.scale = (1.15-0.15*ramp(t, 45.5, 47.4), 1.2-0.2*ramp(t, 45.5, 47.4), 1)
            PANE.hide_render = t < 45.5; PANE.rotation_euler = (0, 0, R(-80*ease(ramp(t, 45.55, 45.8))))
            if t < 46.5: loc = Vector((-26.0, 10.0, 1.8)); tgt = kp+Vector((0, 0, 1.45)); lens = 24; shake = 0.12
            else: u = ramp(t, 46.5, 47.62); loc = push(KWIN+Vector((-3, -5, 5)), KWIN+Vector((-10, -11, 8)), u); tgt = EYE_L+Vector((0, 0, 1)); lens = 22; shake = 0.07
        elif t < 50.73:  # "The eye blinked. Slowly... and closed." — the lids slide back; the lake is a lake again
            w = "night"; o = 1-ease(ramp(t, 47.9, 50.2)); bl = 1-math.exp(-((t-48.3)/0.18)**2)
            eye(o*bl if t < 48.6 else o, (0, 40*o)); EYEL.data.energy = 2500*o
            u = ramp(t, 47.62, 50.73); loc = push(EYE_L+Vector((10, -6, 6)), EYE_L+Vector((8, -5, 5)), u); tgt = EYE_L+Vector((0, 0, 0.5)); lens = 24
        # ======== THE REVEAL ========
        else:            # "In this town, never wake the giant. And never... let me stop snoring." — up, up, up: the whole town is on a sleeping giant
            w = "day"
            u = ramp(t, 50.73, END-1.2); ue = ease(u)
            loc = Vector((-22, 3, 4)).lerp(Vector((4, 0, 150)), ue); tgt = Vector((-24, 9, 2)).lerp(Vector((4, 0, 0)), ue); lens = lerp(22, 18, ue); shake = 0.0; REVEAL[0] = ue
        weather(w)
        loc = Vector(loc)+Vector((shake*math.sin(t*1.9)+0.5*shake*math.sin(t*5.3), shake*math.sin(t*1.7), shake*math.sin(t*2.3)+0.4*shake*math.sin(t*6.1)))
        cam.location = loc; q = (Vector(tgt)-loc).to_track_quat("-Z", "Y")
        if t >= 50.73: q = q.slerp(Euler((0, 0, R(90))).to_quaternion(), ease(ramp(REVEAL[0], 0.35, 1.0)))
        cam.rotation_euler = q.to_euler(); cam.data.lens = lens; cam.data.clip_start = 0.03; cam.data.clip_end = 2000
        cam.data.dof.use_dof = fstop > 0; cam.data.dof.focus_distance = (Vector(tgt)-loc).length; cam.data.dof.aperture_fstop = fstop or 8
        FILL.location = loc+(Vector(tgt)-loc).normalized()*0.6+Vector((0, 0, 0.4)); FILL.rotation_euler = cam.rotation_euler; FILL.data.energy = 18*fill
        KID.torso.scale = (1, 1, 1) if not (42.94 <= t < 47.62) else KID.torso.scale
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
            if hit and not any(ob.name.startswith(c.name) for c in CAST): print(f"GATE OCCL t={t:.2f} {ob.name} at {(p-loc).length:.2f}m"); bad += 1
        print("GATES", "PASS" if bad == 0 else f"FAIL {bad}")
    else:
        a, b = int(ARGS[1]), int(ARGS[2]); FR = os.environ.get("OUT", os.path.join(HERE, "fr")); os.makedirs(FR, exist_ok=True)
        for fr in range(a, b):
            out_ = os.path.join(FR, f"{fr:04d}.png")
            if os.path.exists(out_) and not os.environ.get("FORCE"): continue
            frame(fr/FPS); sc.render.filepath = out_; bpy.ops.render.render(write_still=True)
main()
