"""NOOB W Ep3 — Noob vs Pro at the Blox Fruits Gacha (Middletown). python3 scene3.py stills t1,t2 | frames a b"""
import bpy, math, sys, os, json, random
from mathutils import Vector, Euler
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from base import *
from world import text3d
TL = json.load(open(os.path.join(HERE, "timeline.json"))); L = {int(k): v for k, v in TL["lines"].items()}; D = {int(k): v for k, v in TL["dur"].items()}; EV = TL["ev"]; END = TL["end"]
AMP = json.load(open(os.path.join(HERE, "amp.json")))
COLD, ROLL1, REV1, DROP, ROLL2, REV2, CRACK, CHOMP, TRANS, FIRE = (EV[k] for k in ("cold_end", "roll1", "reveal1", "drop", "roll2", "reveal2", "crack", "chomp", "transform", "fire"))
T = [L[i] for i in range(0, 11)]
NOOBP = Vector((-2.3, 1.0, 0)); PROP = Vector((0.0, 1.6, 0)); VEND = Vector((2.3, 2.4, 0)); CART = Vector((3.7, 2.4, 0))
R = math.radians
def wob(t, f, a, ph=0): return a*math.sin(t*f+ph)
def cube(name, size, loc, m, parent=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.name = name; o.scale = size; o.data.materials.append(m)
    if parent: o.parent = parent
    return o
def cone(name, r, depth, loc, m, parent=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cone_add(radius1=r, depth=depth, vertices=12, location=(0, 0, 0)); o = bpy.context.object; o.name = name; o.data.materials.append(m)
    if parent: o.parent = parent
    o.location = loc; o.rotation_euler = rot; return o

# ---------------- FRUITS (boxy, like the game) ----------------
def fruit_rocket(name):
    root = empty(name); g = mat(name+"g", (0.55, 0.57, 0.6), 0.35); w = mat(name+"w", (0.97, 0.97, 0.97), 0.3); lf = mat(name+"lf", (0.25, 0.85, 0.2), 0.5)
    rbox(name+"b", (0.5, 0.5, 0.46), (0, 0, 0.3), g, 0.09, root); rbox(name+"base", (0.56, 0.56, 0.1), (0, 0, 0.05), g, 0.03, root)
    for s in (-1, 1): f = rbox(name+"fin", (0.08, 0.26, 0.3), (s*0.3, 0.02, 0.18), g, 0.03, root); f.rotation_euler = (0, R(s*-20), 0)
    for x in (-0.07, 0.07): sph(name+"em", (x, -0.255, 0.36), (0.07, 0.012, 0.05), w, root)
    sph(name+"em2", (0, -0.255, 0.26), (0.05, 0.012, 0.05), w, root)
    for i in range(4): c = rbox(name+"lf", (0.05, 0.05, 0.22), (0.02*i, 0, 0.62+0.02*i), lf, 0.01, root); c.rotation_euler = (R(-30+18*i), R(10*i), 0)
    return root
def fruit_spin(name):
    root = empty(name); bl = mat(name+"bl", (0.12, 0.3, 0.85), 0.35); dk = mat(name+"dk", (0.15, 0.18, 0.28), 0.4); w = mat(name+"w", (0.95, 0.95, 0.97), 0.3); lf = mat(name+"lf", (0.2, 0.62, 0.32), 0.5)
    b = rbox(name+"b", (0.46, 0.46, 0.52), (0, 0, 0.28), bl, 0.08, root)
    tw = b.modifiers.new("tw", "SIMPLE_DEFORM"); tw.deform_method = "TWIST"; tw.angle = R(35); tw.deform_axis = "Z"
    rbox(name+"band", (0.5, 0.5, 0.11), (0, 0, 0.24), dk, 0.02, root)
    for x in (-0.1, 0.1):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.045, minor_radius=0.012); s = bpy.context.object; s.data.materials.append(w); s.parent = root; s.location = (x, -0.256, 0.24); s.rotation_euler = (R(90), 0, 0)
    rbox(name+"stem", (0.05, 0.05, 0.14), (0, 0, 0.6), lf, 0.01, root)
    for i in range(5): l_ = rbox(name+"leaf", (0.06, 0.2, 0.03), (0.09*math.cos(i*1.26), 0.09*math.sin(i*1.26), 0.68), lf, 0.01, root); l_.rotation_euler = (R(-25), 0, i*1.26+R(90))
    return root
def fruit_dragon(name):
    root = empty(name); gr = mat(name+"gr", (0.08, 0.45, 0.14), 0.45); gr2 = mat(name+"gr2", (0.12, 0.55, 0.18), 0.5); gold = mat(name+"gd", (1.0, 0.78, 0.25), 0.3, 0.4)
    glow = mat(name+"gl", (1.0, 0.92, 0.2), 0.2, 8.0); pur = mat(name+"pu", (0.55, 0.2, 0.9), 0.35, 1.0)
    rbox(name+"b", (0.56, 0.52, 0.52), (0, 0, 0.3), gr, 0.08, root)
    for i in range(12): rbox(name+"sc", (0.16, 0.54, 0.05), (-0.2+0.14*(i % 4), 0, 0.58+0.0*(i//4)), gr2, 0.02, root) if i < 4 else None
    for s in (-1, 1):  # angry slanted glowing eyes
        e = rbox(name+"eye", (0.16, 0.03, 0.07), (s*0.12, -0.265, 0.4), glow, 0.01, root); e.rotation_euler = (0, R(s*-25), 0)
    rbox(name+"mouth", (0.38, 0.03, 0.1), (0, -0.265, 0.2), glow, 0.01, root)
    for k in range(5): cone(name+"fang", 0.03, 0.08, (-0.14+0.07*k, -0.27, 0.27-0.02*(k % 2)), gr, root, (R(180) if k % 2 else 0, 0, 0))
    for s in (-1, 1):
        for k in range(3): h = rbox(name+"horn", (0.09-0.015*k, 0.09-0.015*k, 0.2), (s*(0.16+0.04*k), 0.05, 0.62+0.16*k), gold, 0.03, root); h.rotation_euler = (0, R(s*(10+22*k)), 0)
        for k in range(3): h = rbox(name+"shorn", (0.08, 0.08, 0.16), (s*(0.32+0.08*k), 0.02, 0.36+0.06*k), gold, 0.02, root); h.rotation_euler = (0, R(s*(70-15*k)), 0)
    rbox(name+"sym", (0.08, 0.08, 0.1), (0, 0.05, 0.62), pur, 0.02, root)
    return root

# ---------------- WEST DRAGON (matches the game: bright green upright wyvern, huge ragged wings, yellow-green belly with orange glow lines) ----------------
def wing_mesh(name, m, s, parent):
    import bmesh
    me = bpy.data.meshes.new(name); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); o.parent = parent
    bm = bmesh.new(); root = bm.verts.new((0, 0, 0))
    tips = [(s*1.2, 0.2, 1.9), (s*2.6, 0.5, 2.4), (s*4.0, 0.7, 1.9), (s*4.6, 0.9, 0.9), (s*4.3, 1.0, -0.3)]
    edge = [(s*0.6, 0.5, -0.9), (s*1.5, 0.7, -0.6), (s*2.3, 0.8, -1.0), (s*3.1, 0.9, -0.5), (s*3.8, 1.0, -0.9)]  # ragged trailing edge
    pts = [bm.verts.new(p) for p in tips]+[bm.verts.new(p) for p in reversed(edge)]
    for i in range(len(pts)-1): bm.faces.new((root, pts[i], pts[i+1]))
    bm.to_mesh(me); bm.free(); o.data.materials.append(m)
    sol = o.modifiers.new("sol", "SOLIDIFY"); sol.thickness = 0.06
    return o, tips

def west_dragon(name):
    root = empty(name); G = mat(name+"g", (0.16, 0.62, 0.17), 0.45); G2 = mat(name+"g2", (0.28, 0.75, 0.25), 0.5); B = mat(name+"belly", (0.72, 0.8, 0.25), 0.5)
    org = mat(name+"or", (1.0, 0.42, 0.05), 0.2, 7.0); blk = mat(name+"blk", (0.05, 0.06, 0.06), 0.4); eye = mat(name+"eye", (1.0, 0.55, 0.1), 0.1, 10.0)
    wingm = mat(name+"wm", (0.3, 0.78, 0.22), 0.6)
    body = empty(name+"body", (0, 0, 2.3), root); body.rotation_euler = (R(25), 0, 0)   # upright stance, leaning forward
    rbox(name+"torso", (1.3, 1.1, 2.3), (0, 0, 0), G, 0.45, body); rbox(name+"bellyp", (0.9, 0.2, 1.9), (0, -0.52, -0.05), B, 0.08, body)
    for k in range(5): rbox(name+"glow", (0.92, 0.05, 0.06), (0, -0.63, -0.75+0.35*k), org, 0.02, body)
    neck = empty(name+"neck", (0, 0, 1.1), body); D_ = {"neck": neck}
    for k in range(4): rbox(name+"nseg", (0.62-0.05*k, 0.55-0.04*k, 0.55), (0, -0.28*k, 0.36*k), G, 0.18, neck)
    head = empty(name+"head", (0, -1.25, 1.55), neck); head.rotation_euler = (R(-25), 0, 0); D_["head"] = head
    rbox(name+"skull", (0.85, 1.0, 0.7), (0, 0, 0), G, 0.22, head); rbox(name+"snout", (0.62, 0.95, 0.42), (0, -0.85, -0.05), G2, 0.15, head)
    jaw = empty(name+"jawp", (0, 0.15, -0.28), head); D_["jaw"] = jaw
    rbox(name+"jaw", (0.56, 1.35, 0.2), (0, -0.75, -0.05), G2, 0.07, jaw); rbox(name+"tongue", (0.3, 1.0, 0.05), (0, -0.7, 0.07), org, 0.02, jaw)
    for k in range(5):
        for s in (-1, 1): cone(name+"tooth", 0.045, 0.14, (s*0.22, -0.6-0.2*k, -0.3), mat(name+"th", (0.97, 0.95, 0.9), 0.3), head, (R(180), 0, 0))
    for s in (-1, 1):
        sph(name+"eye", (s*0.4, -0.35, 0.18), (0.05, 0.13, 0.07), eye, head)
        rbox(name+"brow", (0.3, 0.45, 0.12), (s*0.3, -0.35, 0.36), G, 0.05, head).rotation_euler = (R(-12), 0, R(s*15))
        for k, (l, a) in enumerate(((0.9, 30), (0.6, 50))): cone(name+"horn", 0.11-0.03*k, l, (s*(0.25+0.12*k), 0.35+0.1*k, 0.35), blk, head, (R(-a), R(s*(18+10*k)), 0))
        sph(name+"nos", (s*0.15, -1.3, 0.12), (0.04, 0.03, 0.03), org, head)
    for k in range(6): cone(name+"spike", 0.12, 0.38, (0, 0.58, -0.9+0.38*k), blk, body, (R(-70), 0, 0))
    D_["wings"] = []
    for s in (-1, 1):
        wp = empty(name+"wingp", (s*0.5, 0.45, 0.7), body); wp.rotation_euler = (R(-25), 0, 0); D_["wings"].append((wp, s))
        o, tips = wing_mesh(name+"wing", wingm, s, wp)
        for p in tips: 
            v = Vector(p); arm = rbox(name+"bone", (0.09, 0.09, v.length), (v.x/2, v.y/2, v.z/2), G, 0.03, wp); arm.rotation_euler = Vector((0, 0, 1)).rotation_difference(v.normalized()).to_euler()
            cone(name+"claw", 0.06, 0.25, (v.x, v.y, v.z+0.1), blk, wp)
        rbox(name+"wglow", (0.06, 0.06, 1.4), (s*1.7, 0.45, 0.6), org, 0.02, wp).rotation_euler = (0, R(s*40), 0)
    tail = empty(name+"tail", (0, 0.4, 0.95), root); D_["tail"] = tail
    for k in range(8): rbox(name+"tseg", (0.62-0.06*k, 0.62-0.06*k, 0.6), (0, 0.55*k+0.3, 0.12-0.08*k), G if k % 2 else G2, 0.15, tail)
    cone(name+"tailtip", 0.3, 0.6, (0, 4.9, -0.55), blk, tail, (R(-90), 0, 0))
    for s in (-1, 1):
        rbox(name+"thigh", (0.6, 0.85, 1.1), (s*0.65, 0.2, 1.4), G, 0.2, root); rbox(name+"shin", (0.38, 0.4, 1.1), (s*0.7, 0.45, 0.6), G2, 0.1, root)
        rbox(name+"foot", (0.5, 0.8, 0.22), (s*0.7, 0.1, 0.1), G, 0.07, root)
        for k in range(3): cone(name+"toe", 0.06, 0.25, (s*0.7+(k-1)*0.15, -0.35, 0.1), blk, root, (R(-90), 0, 0))
        arm = rbox(name+"arm", (0.25, 0.25, 0.8), (s*0.62, -0.55, 0.1), G2, 0.06, body); arm.rotation_euler = (R(-50), 0, 0)
        for k in range(3): cone(name+"hclaw", 0.04, 0.18, (s*0.55+(k-1)*0.08, -0.85, -0.2), blk, body)
    return root, D_

# ---------------- MIDDLETOWN ----------------
def build_town():
    random.seed(9)
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, 0)); g = bpy.context.object; g.data.materials.append(ground_mat("street", (0.55, 0.5, 0.44), (0.5, 0.46, 0.4), 1.2))
    cube("plaza", (14, 12, 0.06), (0, 2, 0.03), mat("plz", (0.68, 0.64, 0.58), 0.85))
    yel = mat("hy", (0.95, 0.78, 0.3), 0.7); wht = mat("hw", (0.93, 0.9, 0.82), 0.7); roof = mat("roof", (0.3, 0.32, 0.36), 0.6); win = mat("win", (0.12, 0.13, 0.16), 0.3); trim = mat("trim", (0.97, 0.97, 0.95), 0.6)
    for i, (x, y, w, h, c) in enumerate([(-9, 11, 6, 6, yel), (-2.5, 12.5, 6, 7.5, wht), (4, 11.5, 6, 6.5, yel), (10.5, 11, 6, 7, wht), (-13, 3, 4, 6, wht), (13.5, 3, 4, 6.5, yel)]):
        cube("house", (w, 4.5, h), (x, y, h/2), c); cube("roof", (w+0.6, 5.0, 0.5), (x, y, h+0.25), roof); cube("trimb", (w+0.1, 4.6, 0.3), (x, y, h*0.48), trim)
        for r in range(2):
            for k in range(-1, 2):
                if abs(x) > 12: continue
                cube("win", (0.9, 0.1, 1.1), (x+k*1.8, y-2.27, h*0.3+r*h*0.38), win); cube("wfr", (1.1, 0.08, 1.3), (x+k*1.8, y-2.24, h*0.3+r*h*0.38), trim)
    stone = mat("stone", (0.6, 0.6, 0.62), 0.9)
    for x in (-7.5, 7.5): cube("wall", (0.8, 10, 1.0), (x, 1.5, 0.5), stone)
    for x, y in ((-6, -2), (6, -2), (-6, 7), (6, 7)):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.08, depth=3.2, location=(x, y, 1.6)); bpy.context.object.data.materials.append(mat("lampp", (0.1, 0.1, 0.12), 0.4))
        cube("lamp", (0.35, 0.35, 0.45), (x, y, 3.3), mat("lampg", (1, 0.9, 0.6), 0.2, 3.0))
    leaf = mat("tleaf", (0.12, 0.35, 0.15), 0.8); trunk = mat("ttr", (0.35, 0.24, 0.15), 0.8)
    for x, y in ((-10, 6), (9.5, 6.5), (-5, 9), (6.5, 9.2), (-14, -3), (14, -3)):
        cube("tr", (0.5, 0.5, 2.6), (x, y, 1.3), trunk); sph("tl", (x, y, 3.4), (1.6, 1.6, 1.5), leaf); sph("tl2", (x+0.5, y-0.3, 4.3), (1.0, 1.0, 0.9), leaf)
    # fountain (Middletown)
    bpy.ops.mesh.primitive_cylinder_add(radius=1.8, depth=0.6, location=(-4.5, 6.2, 0.3)); bpy.context.object.data.materials.append(stone)
    bpy.ops.mesh.primitive_cylinder_add(radius=1.6, depth=0.1, location=(-4.5, 6.2, 0.58)); bpy.context.object.data.materials.append(mat("water", (0.3, 0.6, 0.95), 0.05, 0.3))
    bpy.ops.mesh.primitive_cylinder_add(radius=0.3, depth=1.6, location=(-4.5, 6.2, 1.1)); bpy.context.object.data.materials.append(stone)
    # gacha cart: wooden cart with canvas awning
    wood = mat("wood", (0.55, 0.36, 0.2), 0.8); wood2 = mat("wood2", (0.42, 0.27, 0.15), 0.8); canvas = mat("canvas", (0.9, 0.82, 0.62), 0.9)
    cube("cart", (1.6, 3.0, 1.0), (CART.x, CART.y, 0.9), wood); cube("top", (1.8, 3.2, 0.12), (CART.x, CART.y, 1.45), wood2)
    for y in (-1.3, 1.3):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.5, depth=0.15, location=(CART.x-0.85, CART.y+y, 0.5), rotation=(0, R(90), 0)); bpy.context.object.data.materials.append(wood2)
        for x in (-0.7, 0.7): cube("pole", (0.1, 0.1, 1.9), (CART.x+x, CART.y+y, 2.4), wood2)
    aw = cube("awning", (2.2, 3.6, 0.1), (CART.x-0.2, CART.y, 3.35), canvas); aw.rotation_euler = (0, R(-12), 0)
    for k in range(6): cube("crate", (0.45, 0.45, 0.45), (CART.x+random.uniform(-0.5, 0.5), CART.y+random.uniform(-1.2, 1.2), 1.73), wood2)
    # green glowing ring under the dealer (like in game)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.85, minor_radius=0.06, location=(VEND.x, VEND.y, 0.08)); bpy.context.object.data.materials.append(mat("ring", (0.2, 1.0, 0.3), 0.2, 6.0))
    bpy.ops.mesh.primitive_cylinder_add(radius=0.82, depth=0.02, location=(VEND.x, VEND.y, 0.07)); bpy.context.object.data.materials.append(mat("ringf", (0.2, 1.0, 0.3), 0.2, 1.2))

def junk_pile():
    """Day 47 of rolling: a pile of Rockets and Spins behind the pro."""
    random.seed(4); objs = []
    for i in range(16):
        f = fruit_rocket(f"jr{i}") if i % 3 else fruit_spin(f"js{i}")
        f.location = (-0.6+random.uniform(-1.0, 1.0), 4.2+random.uniform(-0.6, 0.6), 0.45*(i//6)+random.uniform(0, 0.2)); f.rotation_euler = (random.uniform(-.4, .4), random.uniform(-.4, .4), random.uniform(0, 6.3)); f.scale = (1.4,)*3; objs.append(f)
    return objs

def story_time(t):
    if t < COLD: return FIRE+0.25+1.3*(t/COLD)   # hook: the dragon roasting the pro
    return t

def main():
    from bpy_extras.object_utils import world_to_camera_view
    mode = ARGS[0]; sc = setup(50 if mode == "stills" else 100)
    s = bpy.data.objects["sun"]; s.data.energy = 4.0; s.data.color = (1.0, 0.93, 0.82); s.rotation_euler = (R(55), R(5), R(-40))
    build_town(); junk = junk_pile()
    P = Char("pro", (0.62, 0.64, 0.68), (0.06, 0.06, 0.08), (0.08, 0.08, 0.1), "pro")
    N = Char("noob", (1.0, 0.78, 0.05), (0.1, 0.45, 1.0), (0.2, 0.72, 0.25), "noob")
    V = Char("vend", (0.95, 0.8, 0.65), (0.08, 0.08, 0.1), (0.1, 0.1, 0.12), "pro")   # our dealer: white spiky hair, black outfit, white fur collar
    for o in list(V.head.children):
        if "lens" in o.name or "bridge" in o.name or "lhi" in o.name or "hair" in o.name or "eyeh" in o.name: o.hide_render = True; o.hide_viewport = True
    for o in V.torso.children:
        if "chain" in o.name or "pend" in o.name: o.hide_render = True
        if o.type == "MESH" and o.data.materials and o.data.materials[0].name.startswith("vendgold"): o.hide_render = True
    wh = mat("vhair", (0.96, 0.96, 0.98), 0.5)
    for k in range(9): c = cone("vspike", 0.14, 0.45, (-0.32+0.08*k, 0.05, 0.42), wh, V.head, (R(-15+30*(k % 2)), R(-40+10*k), 0))
    rbox("vcollar", (1.1, 0.62, 0.3), (0, 0, 0.42), mat("fur", (0.95, 0.95, 0.95), 0.9), 0.12, V.torso)
    for x in (-0.15, 0.15): sph("veye", (x, -0.355, 0.06), (0.05, 0.02, 0.07), BS_INK(), V.head)
    rocket = fruit_rocket("rocket"); spin = fruit_spin("spin"); dfruit = fruit_dragon("dfruit")
    rockets = [fruit_rocket(f"fall{i}") for i in range(6)]
    dragon, DP = west_dragon("dragon"); dragon.location = (-4.8, 1.2, 0); dragon.rotation_euler = (0, 0, R(90))
    fire = [sph(f"fire{i}", (0, 0, 0), (0.1, 0.1, 0.1), mat(f"fm{i}", (1.0, 0.6, 0.1), 0.2, 6.0), None, 8) for i in range(10)]
    flames = []
    for j, (r, col, em) in enumerate(((1.0, (1.0, 0.35, 0.03), 3.5), (0.62, (1.0, 0.7, 0.1), 6.0), (0.3, (1.0, 0.95, 0.6), 9.0))):
        bpy.ops.mesh.primitive_cone_add(radius1=r, radius2=0.08*r+0.03, depth=1.0, vertices=24); fo = bpy.context.object; fo.name = f"flame{j}"; bpy.ops.object.shade_smooth()
        fm = mat(f"flm{j}", col, 0.3, em); fo.data.materials.append(fm); flames.append(fo)
    fl = bpy.data.lights.new("firel", "POINT"); fl.color = (1, 0.5, 0.15); firel = bpy.data.objects.new("firel", fl); sc.collection.objects.link(firel)
    gl = bpy.data.lights.new("gold", "POINT"); gl.color = (1, 0.85, 0.4); goldl = bpy.data.objects.new("goldl", gl); sc.collection.objects.link(goldl)
    smoke = [sph(f"smk{i}", (0, 0, 0), (0.25, 0.25, 0.25), mat(f"sm{i}", (0.35, 0.35, 0.37), 0.9), None, 10) for i in range(8)]
    afro = sph("afro", (0, 0, 0.55), (0.62, 0.55, 0.48), mat("afro", (0.05, 0.05, 0.05), 0.9), P.head, 16)
    puff = [sph(f"puff{i}", (0, 0, 0), (0.6, 0.6, 0.6), mat(f"pf{i}", (0.9, 0.9, 0.92), 0.9, 0.4), None, 10) for i in range(10)]
    burnt = mat("burnt", (0.2, 0.17, 0.15), 0.9)
    pro_mats = {}
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24

    def set_burnt(on):
        for o in P.root.children_recursive:
            if o.type != "MESH" or not o.data.materials: continue
            if o.name not in pro_mats: pro_mats[o.name] = o.data.materials[0]
            if o.name.startswith(("proink", "prosm", "prosa", "proan", "prosh", "proha", "prolo", "protalk", "protng", "prolens", "probridge", "prolhi", "proeyeh", "proafro")) or o == afro: continue
            o.data.materials[0] = burnt if on else pro_mats[o.name]

    def frame(t):
        tt = story_time(t)
        burnt_now = tt >= FIRE+0.9; set_burnt(burnt_now); afro.hide_render = not burnt_now
        # ---- PRO ----
        if tt < ROLL1:  # at the dealer, bored, day 47
            P.pose(tuple(PROP), 90 if tt > T[1]+1.0 else 30, armL=(-15, 0, -8), armR=(-15+(-60 if tt > ROLL1-0.4 else 0), 0, 8), lean=-3, head=(8, 0, 0)); P.set_expr("sad")
        elif tt < T[3]:  # reveal: Rocket... -> rockets rain on his head
            k = tt-REV1; dj = math.exp(-max(0, tt-DROP-0.15)*5)*(tt > DROP+0.15)
            P.pose(tuple(PROP), 20, armL=(-15, 0, -8), armR=(-120 if REV1 < tt < DROP else -15, 0, 10), head=(20*dj, 0, 0), sq=1-0.22*dj, lean=-4); P.set_expr("sad")
        elif tt < CHOMP:  # watching the noob, shock, then begging to trade
            beg = tt > T[5]-0.2; P.pose(tuple(PROP), -60 if beg else -40, armL=(-80 if beg else -10, 0, -20), armR=(-80 if beg else -10, 0, 20), lean=8 if beg else 0, head=(0, 0, 0))
            P.set_expr("shock" if tt < T[5]-0.2 else ("happy" if tt < T[6] else "shock"))
        elif tt < FIRE:  # screaming
            k = tt-T[7]; scream = T[7] <= tt < T[7]+D[7]+0.3
            P.pose(tuple(PROP), -70, armL=((-150+wob(k, 20, 25)) if scream else -30, 0, -30), armR=((-150+wob(k, 22, 25, 1)) if scream else -30, 0, 30), lean=12 if scream else 2, head=(wob(k, 18, 6), 0, 0)); P.set_expr("angry" if scream else "shock")
        else:  # roasted: crispy, smoking, coughing
            k = tt-FIRE; P.pose(tuple(PROP), -70, armL=(-20, 0, -15), armR=(-20+(-60*(T[9] < tt < T[9]+D[9])), 0, 15), lean=-6+3*math.sin(k*9), sq=1-0.06*abs(math.sin(k*9)), head=(10, 0, 0)); P.set_expr("sad")
        # ---- NOOB ----
        noob_vis = tt < TRANS
        if not noob_vis:
            for o in [N.root]+list(N.root.children_recursive): o.hide_render = True
        walk_in = ramp(tt, T[3]-0.6, T[3]+0.6)
        if tt < T[3]-0.6: N.pose((-9, 1.0, 0), 0)
        elif tt < ROLL2:
            w = math.sin(tt*10)*30*(1-walk_in); N.pose(tuple(Vector((-7, 1.0, 0)).lerp(NOOBP, ease(walk_in))), -90 if walk_in < 1 else 60, legL=w, legR=-w, armL=(-w, 0, 0), armR=(-60 if tt > ROLL2-0.4 else w, 0, 0)); N.set_expr("happy")
        elif tt < CHOMP:
            hold = REV2 < tt; N.pose(tuple(NOOBP), 20 if tt < T[5] else -10, armL=(-170 if hold and tt < T[4] else (-90 if hold else -10), 0, 10), armR=(-170 if hold and tt < T[4] else (-90 if hold else -10), 0, -10),
                                     bob=0.05*abs(math.sin(tt*8))*(REV2 < tt < T[4])); N.set_expr("shock" if REV2 < tt < T[4]+0.4 else "happy")
        else:
            k = tt-CHOMP; spicy = tt > T[8]; N.pose(tuple(NOOBP), 10, armL=(-30, 0, -10), armR=(-90 if k < 0.6 else -30, 0, -10), sq=1+0.06*math.sin(k*30)*spicy, lean=-8*spicy); N.set_expr("shock" if spicy else "happy")
        f = min(int(t*FPS), len(AMP["noob"])-1)
        N.mouth(AMP["noob"][f], (t % 3.1) < 0.08); P.mouth(AMP["pro"][f])
        V.pose(tuple(VEND), 90-90*0, armL=(-10, 0, -5), armR=(-10, 0, 5)); V.root.rotation_euler.z = R(-90); V.set_expr("happy")
        bpy.context.view_layer.update()
        # ---- FRUITS ----
        ph_hand = (P.hand["L"].matrix_world.translation+P.hand["R"].matrix_world.translation)/2; nh_hand = (N.hand["L"].matrix_world.translation+N.hand["R"].matrix_world.translation)/2
        rocket.hide_render = not (REV1 <= tt < T[3]); rocket.location = P.hand["R"].matrix_world.translation+Vector((0, 0, 0.1)); rocket.scale = (1.2,)*3
        dfruit.hide_render = not (REV2 <= tt < CHOMP+0.05); dfruit.location = nh_hand+Vector((0, 0, 0.1)); dfruit.rotation_euler = (0, 0, R(180+20*math.sin(tt*2))); dfruit.scale = (1.3*(1 if tt < CHOMP-0.1 else 0.5),)*3
        if tt >= T[6]: dfruit.location = N.head.matrix_world.translation+Vector((0.1, -0.5, -0.15))
        spin.hide_render = not (T[5] <= tt < CHOMP); spin.location = P.hand["L"].matrix_world.translation+Vector((0, 0, 0.1)); spin.scale = (1.2,)*3
        for o in [rocket, spin, dfruit]:
            for c in o.children_recursive: c.hide_render = o.hide_render
        for i, r_ in enumerate(rockets):
            u = ramp(tt, DROP+i*0.12, DROP+i*0.12+0.35); vis = DROP+i*0.12 <= tt < T[3]+1.0
            hp = P.head.matrix_world.translation+Vector((0, 0, 0.5))
            r_.location = Vector((hp.x+0.2*math.sin(i), hp.y+0.2*math.cos(i), hp.z+6*(1-u)))+Vector((0.5*math.sin(i*2)*(u >= 1)*(tt-DROP), 0.5*math.cos(i*2)*(u >= 1)*(tt-DROP), -min(hp.z-0.3, 1.5*(tt-DROP-i*0.12-0.35))*(u >= 1)))
            r_.rotation_euler = (tt*6+i, tt*4, 0); r_.scale = (1.2,)*3
            for c in [r_]+list(r_.children_recursive): c.hide_render = not vis
        goldl.location = nh_hand+Vector((0, -1, 1)); gl.energy = 400*math.exp(-max(0, tt-REV2)*1.2) if tt >= REV2 else 0
        # ---- DRAGON ----
        dv = tt >= TRANS
        for o in [dragon]+list(dragon.children_recursive): o.hide_render = not dv
        if dv:
            k = tt-TRANS; s_ = min(1.0, eout(k*2.5))*(1+0.04*math.sin(k*3)); dragon.scale = (s_*0.95,)*3
            DP["neck"].rotation_euler = (R(8*math.sin(k*2)), 0, 0); DP["head"].rotation_euler = (R(-25+(15 if FIRE <= tt < FIRE+1.6 else 0)), 0, R(6*math.sin(k*1.5))); DP["tail"].rotation_euler = (0, 0, R(12*math.sin(k*2.5)))
            DP["jaw"].rotation_euler = (R(-35 if FIRE-0.1 <= tt < FIRE+1.6 else (-12*AMP["noob"][f])), 0, 0)
            for wp, sd in DP["wings"]: wp.rotation_euler = (R(-25), R(sd*(10+18*math.sin(k*4))), 0)
        for i, p in enumerate(puff):
            k = tt-TRANS; p.hide_render = not (0 <= k < 1.2); a = i/10*6.28; d_ = eout(k*1.5)*3.5
            p.location = NOOBP+Vector((d_*math.cos(a), d_*math.sin(a), 0.6+0.8*eout(k))); p.scale = ((0.9*(1-k/1.2))+0.05,)*3
        firing = FIRE <= tt < FIRE+1.6
        bpy.context.view_layer.update(); mouth = DP["head"].matrix_world.translation if dv else Vector(); tgt = P.torso.matrix_world.translation+Vector((0, 0, 0.6))
        mo = mouth+(DP["head"].matrix_world.to_3x3() @ Vector((0, -1.5, -0.1))) if dv else mouth; end = tgt+Vector((1.2, 0, -0.2)); dvec = mo-end
        grow = eout(ramp(tt, FIRE, FIRE+0.25))*(1-ramp(tt, FIRE+1.4, FIRE+1.6))
        for j, fo in enumerate(flames):
            fo.hide_render = not firing
            if firing:
                fo.location = end.lerp(mo, 0.5+0.5*(1-grow)); fo.rotation_euler = dvec.to_track_quat("Z", "Y").to_euler()
                fl_ = 1+0.08*math.sin(tt*40+j*2); fo.scale = (fl_*(0.9+0.1*j), fl_*(0.9+0.1*j), max(0.01, dvec.length*grow))
        for i, fb in enumerate(fire):
            fb.hide_render = not firing
            if firing:
                ph_ = ((tt-FIRE)*1.8+i/10) % 1; fb.location = mo.lerp(end, ph_)+Vector((0, 0.8*math.sin(i*2.3+tt*9)*ph_, 0.8*math.cos(i*1.7+tt*7)*ph_))
        firel.location = tgt; fl.energy = 900 if firing else 0
        for i, sm in enumerate(smoke):
            k = tt-(FIRE+0.9); sm.hide_render = not (k >= 0); ph_ = (k*0.5+i/8) % 1
            sm.location = P.head.matrix_world.translation+Vector((0.3*math.sin(i), 0.3*math.cos(i), 0.5+2.0*ph_)); sm.scale = ((0.12+0.35*ph_),)*3
        for o in junk:
            for c in [o]+list(o.children_recursive): c.hide_render = False
        # ---- CAMERA ----
        ph = P.head.matrix_world.translation; nh = N.head.matrix_world.translation; dh = DP["head"].matrix_world.translation if dv else nh
        if t < COLD:  # HOOK: dragon roasting the pro, wide low angle, slow push
            u = t/COLD; loc = Vector((lerp(-0.4, -1.0, u), lerp(-8.0, -6.6, u), lerp(1.6, 2.1, u))); tgt_ = Vector((-1.4, 1.3, 2.3)); lens = 20
        elif t < ROLL1-0.3:  # pro at the cart, push in, day 47
            u = ease(ramp(t, COLD, ROLL1)); loc = Vector((lerp(2.4, 1.6, u), lerp(-3.6, -2.2, u), 2.3)); tgt_ = ph.lerp(VEND+Vector((0, 0, 2)), 0.25)+Vector((0, 0, -0.4)); lens = 28
        elif t < DROP-0.2:  # reel / reveal on his face
            u = ramp(t, ROLL1-0.3, DROP); loc = ph+Vector((lerp(-0.6, -0.9, u), -2.5, 0.0)); tgt_ = ph+Vector((0, 0, -0.35)); lens = 32
        elif t < T[3]+0.5:  # rockets raining on his head: wider, tilt down as they land
            u = ramp(t, DROP-0.2, T[3]+0.5); loc = ph+Vector((-1.4, -4.4, 1.0)); tgt_ = ph+Vector((0, 0, 1.6-1.6*ease(u))); lens = 24
        elif t < ROLL2-0.3:  # noob walks in
            u = ease(ramp(t, T[3]-0.4, ROLL2)); loc = nh+Vector((lerp(-2.5, -1.0, u), -4.2, -0.4)); tgt_ = nh+Vector((0.8*u, 0, -0.6)); lens = 26
        elif t < T[4]-0.1:  # DRAGON reveal: hero shot from low, golden
            u = ramp(t, ROLL2-0.3, T[4]); loc = nh+Vector((lerp(1.0, 0.7, u), lerp(-5.2, -4.4, u), lerp(-0.2, 0.0, u))); tgt_ = nh+Vector((0, 0, 0.6)); lens = lerp(24, 27, u)
        elif t < T[5]-0.1:  # "is dragon good?" two-shot, pro's shades crack
            loc = (nh+ph)/2+Vector((0.2, -4.6, -0.2)); tgt_ = (nh+ph)/2+Vector((0, 0, -0.3)); lens = 28
        elif t < T[6]-0.1:  # pro begging close-up
            loc = ph+Vector((-1.2, -2.4, -0.1)); tgt_ = ph+Vector((0, 0, -0.4)); lens = 32
        elif t < T[7]-0.05:  # chomp close on noob
            u = ramp(t, T[6]-0.1, T[7]); loc = nh+Vector((0.9, -2.2, -0.2)); tgt_ = nh+Vector((0, 0, -0.3)); lens = 34+6*(t > CHOMP)
        elif t < T[8]-0.05:  # pro screaming: shaky close
            loc = ph+Vector((-0.8, -2.1, 0.1))+Vector((wob(t, 40, .05), 0, wob(t, 37, .05))); tgt_ = ph+Vector((0, 0, -0.2)); lens = 30
        elif t < TRANS:  # uh oh... spicy: slow push in
            u = ramp(t, T[8], TRANS); loc = nh+Vector((0.3, lerp(-3.0, -1.8, u), -0.2)); tgt_ = nh+Vector((0, 0, -0.35)); lens = 32
        elif t < FIRE:  # transformation: pull back fast to reveal the dragon
            u = eout(ramp(t, TRANS, FIRE+0.2)); loc = Vector((lerp(-2.0, -1.6, u), lerp(-3.0, -9.8, u), lerp(1.8, 2.6, u))); tgt_ = Vector((-2.5, 1.2, lerp(1.6, 2.4, u))); lens = 22
        elif t < T[9]-0.1:  # FIRE: side wide
            loc = Vector((-0.8, -7.4, 2.0)); tgt_ = Vector((-1.4, 1.3, 2.3)); lens = 20
        elif t < T[10]-0.1:  # crispy pro close-up
            loc = ph+Vector((-0.6, -2.5, -0.1)); tgt_ = ph+Vector((0, 0, -0.15)); lens = 30
        else:  # dragon smug close-up, orbit -> end card
            u = ease(ramp(t, T[10]-0.1, END)); a = R(lerp(-20, 25, u)); loc = dh+Vector((2.5+3.5*math.sin(a), -3.8*math.cos(a), -0.2)); tgt_ = dh+Vector((0, 0, -0.1)); lens = 30
        for t0, p_ in ((DROP+0.2, .08), (CHOMP, .05), (TRANS, .25), (FIRE, .3)):
            if t0 <= t < t0+0.5: a_ = p_*(1-(t-t0)/0.5)**2; loc = loc+Vector((math.sin(t*97)*a_, math.sin(t*71)*a_, math.sin(t*83)*a_))
        cam.location = loc; cam.rotation_euler = (Vector(tgt_)-Vector(loc)).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = lens
        bpy.context.view_layer.update()
        pts = {"pro": ph+Vector((0, 0, 0.75)), "proface": ph+Vector((0, -0.35, 0.05)), "noob": nh+Vector((0, 0, 0.75)), "vend": V.head.matrix_world.translation+Vector((0, 0, 0.9)), "dragon": dh+Vector((0, 0, 1.2)), "fruit": nh_hand+Vector((0, 0, 0.8))}
        A = {}
        for k_, p in pts.items():
            v = world_to_camera_view(sc, cam, p); A[k_] = [round(v.x, 4), round(1-v.y, 4), round(v.z, 3), round(cam.data.lens/max(0.5, (p-cam.location).length)/30, 4)]
        return A
    if mode == "dragontest":
        for o in list(bpy.data.objects):
            if o.name.startswith(("house", "roof", "win", "wfr", "trimb", "tr", "tl")) : pass
        dragon.scale = (1, 1, 1); dragon.location = (-4.8, 1.2, 0)
        for o in [dragon]+list(dragon.children_recursive): o.hide_render = False
        for o in [N.root, P.root, V.root]+list(N.root.children_recursive)+list(P.root.children_recursive)+list(V.root.children_recursive): o.hide_render = True
        for o in fire+puff+smoke+rockets+[rocket, spin, dfruit]: o.hide_render = True
        for o in rockets+[rocket, spin, dfruit]:
            for c in o.children_recursive: c.hide_render = True
        bpy.context.view_layer.update(); c = Vector((-3.5, 1.2, 2.6))
        for i, (dx, dy, dz, lens) in enumerate(((4.5, -7.5, 0.5, 24), (1.0, -5.0, 1.2, 28))):
            cam.location = c+Vector((dx, dy, dz)); cam.rotation_euler = (c-cam.location).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = lens
            sc.render.filepath = os.path.join(HERE, "st", f"dragon{i}.png"); bpy.ops.render.render(write_still=True)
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
def BS_INK():
    import base; return base.INK
main()
