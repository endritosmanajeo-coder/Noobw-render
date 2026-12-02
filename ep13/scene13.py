"""NOOB W Ep13 — DOORS: just hide in a closet... python3 scene13.py stills t1,t2 | frames a b"""
import bpy, math, sys, os, json, random
from mathutils import Vector, Euler
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from base import *
from world import text3d
from blocky import mat, rbox
TL = json.load(open(os.path.join(HERE, "timeline.json"))); L = {int(k): v for k, v in TL["lines"].items()}; D = {int(k): v for k, v in TL["dur"].items()}; EV = TL["ev"]; END = TL["end"]
AMP = json.load(open(os.path.join(HERE, "amp.json")))
COLD, FLICK, OPEN1, SHUT1, OPEN2, SLAM2, RUSH, DEATH = (EV[k] for k in ("cold_end", "flick", "open1", "shut1", "open2", "slam2", "rush", "death"))
T = [L[i] for i in range(7)]
R = math.radians
W1 = Vector((-4.3, 8.0, 0)); W2 = Vector((-4.3, 14.0, 0)); W3 = Vector((4.3, 20.0, 0)); PRO0 = Vector((0.2, 12.0, 0)); ENDDOOR = Vector((0, 30.0, 0))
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
def planks(name, c1, c2, scale=3.0, axis="X"):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.45
    tc = nt.nodes.new("ShaderNodeTexCoord"); w = nt.nodes.new("ShaderNodeTexWave"); w.bands_direction = axis; w.inputs["Scale"].default_value = scale; w.inputs["Distortion"].default_value = 1.5; w.inputs["Detail"].default_value = 3
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (*c1, 1); cr.color_ramp.elements[1].color = (*c2, 1)
    nt.links.new(tc.outputs["Object"], w.inputs["Vector"]); nt.links.new(w.outputs["Fac"], cr.inputs[0]); nt.links.new(cr.outputs[0], b.inputs["Base Color"]); return m

def wardrobe(name, pos, facing):
    """DOORS wardrobe: tall red-brown double-door closet with hexagon gold knobs. facing: +1 doors toward +x, -1 toward -x."""
    root = empty(name, tuple(pos)); root.rotation_euler = (0, 0, R(90 if facing > 0 else -90))  # local -y = front
    wood = planks(name+"w", (0.36, 0.12, 0.07), (0.48, 0.18, 0.1), 6.0, "Z"); dark = mat(name+"d", (0.22, 0.07, 0.04), 0.5); gold = mat("knob", (0.95, 0.7, 0.25), 0.25); gold.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.9
    rbox(name+"back", (1.8, 0.08, 2.9), (0, 0.56, 1.5), wood, 0.02, root)
    for sx in (-1, 1): rbox(name+"side", (0.08, 1.0, 2.9), (sx*0.86, 0.1, 1.5), wood, 0.02, root)
    rbox(name+"top", (1.8, 1.0, 0.1), (0, 0.1, 2.9), wood, 0.02, root); rbox(name+"bot", (1.8, 1.0, 0.12), (0, 0.1, 0.2), wood, 0.02, root); rbox(name+"crown", (2.0, 1.15, 0.25), (0, 0.1, 3.05), dark, 0.05, root); rbox(name+"base", (1.95, 1.1, 0.18), (0, 0.1, 0.09), dark, 0.03, root)
    rbox(name+"in", (1.6, 0.05, 2.6), (0, 0.52, 1.5), mat(name+"inm", (0.05, 0.02, 0.015), 0.8), 0.01, root)
    doors = []
    for s in (-1, 1):
        hinge = empty(name+"hinge", (s*0.9, -0.42, 0), root); d = rbox(name+"door", (0.88, 0.07, 2.6), (-s*0.44, 0, 1.5), wood, 0.02, hinge)
        for z in (0.9, 2.1): rbox(name+"panel", (0.6, 0.02, 0.9), (-s*0.44, -0.045, z), dark, 0.03, hinge)
        cyl(name+"knob", 0.05, 0.06, (-s*0.8, -0.07, 1.5), gold, hinge, (R(90), 0, 0), 6); doors.append(hinge)
    return root, doors

def rush_entity():
    root = empty("rush"); smoke = mat("rushsm", (0.06, 0.06, 0.07), 0.9); face = mat("rushf", (0.05, 0.05, 0.06), 0.85); eyew = emis("rushe", (1, 1, 1), 8.0); mouth = mat("rushm", (0.0, 0.0, 0.0), 0.5)
    sph("rhead", (0, 0, 0), (1.3, 1.0, 1.3), face, root, 24)
    for s in (-1, 1): sph("reye", (s*0.45, -0.95, 0.3), (0.26, 0.08, 0.36), eyew, root, 12)
    sph("rmouth", (0, -0.92, -0.45), (0.75, 0.1, 0.55), mouth, root, 16)
    puffs = []
    random.seed(5)
    for k in range(26):
        p = sph("rpuff", (random.uniform(-1.3, 1.3), random.uniform(0.2, 3.5), random.uniform(-1.2, 1.2)), (1, 1, 1), smoke, root, 10); s_ = random.uniform(0.35, 0.8); p.scale = (s_, s_, s_); puffs.append((p, Vector(p.location), s_))
    li = bpy.data.lights.new("rushl", "POINT"); li.color = (0.85, 0.9, 1.0); li.energy = 0; li.shadow_soft_size = 1.5; lo = bpy.data.objects.new("rushl", li); bpy.context.scene.collection.objects.link(lo); lo.parent = root; lo.location = (0, 3.0, 0.4)
    return root, puffs, li

def screech():
    root = empty("screech"); goo = mat("goo", (0.02, 0.02, 0.025), 0.15); goo.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.9
    eyew = emis("screye", (1, 1, 1), 6.0); gum = mat("gum", (0.95, 0.45, 0.6), 0.4); tooth = mat("tooth", (0.98, 0.97, 0.92), 0.3)
    sph("sbody", (0, 0, 0), (0.55, 0.5, 0.55), goo, root, 20)
    for s in (-1, 1): sph("seye", (s*0.22, -0.43, 0.2), (0.1, 0.05, 0.1), eyew, root, 10)
    sph("sgum", (0, -0.42, -0.12), (0.36, 0.1, 0.22), gum, root, 14)
    for k in range(9): cube("steeth", (0.06, 0.04, 0.12), (-0.24+k*0.06, -0.5, -0.06), tooth, root); cube("steethb", (0.06, 0.04, 0.1), (-0.24+k*0.06, -0.5, -0.2), tooth, root)
    tents = []
    for k in range(6):
        a = k/6*6.283; t_ = empty("stent", (0.4*math.cos(a), 0.1, 0.4*math.sin(a)), root); t_.rotation_euler = (0, -a, 0)
        cyl("stc", 0.07, 0.9, (0.45, 0, 0), goo, t_, (0, R(90), 0), 8); cone("stt", 0.07, 0.4, (1.05, 0, 0), goo, t_, (0, R(90), 0)); tents.append(t_)
    return root, tents

def chips():
    root = empty("chips"); rbox("cbag", (0.35, 0.12, 0.45), (0, 0, 0), mat("cbagm", (0.95, 0.2, 0.15), 0.4), 0.05, root); rbox("cbagl", (0.25, 0.13, 0.12), (0, 0, 0.02), mat("cbagl", (1, 0.85, 0.1), 0.4), 0.02, root)
    return root

def build():
    floor = planks("floor", (0.22, 0.08, 0.04), (0.32, 0.12, 0.06), 4.0, "X"); paper = planks("paper", (0.12, 0.2, 0.12), (0.17, 0.27, 0.16), 25.0, "X"); panel = planks("panel", (0.25, 0.09, 0.05), (0.33, 0.13, 0.07), 10.0, "Z")
    trim = mat("trim", (0.18, 0.06, 0.03), 0.5); ceil = mat("ceil", (0.3, 0.2, 0.14), 0.8)
    box("floor", (-5, -12, -0.1), (5, 31, 0), floor); box("ceil", (-5, -12, 4.5), (5, 31, 4.7), ceil)
    for s in (-1, 1):
        x0 = s*5.0
        box("wlow", (x0, -12, 0), (x0+s*0.2, 31, 1.2), panel); box("wtrim", (x0-s*0.05, -12, 1.2), (x0+s*0.2, 31, 1.32), trim); box("wup", (x0, -12, 1.32), (x0+s*0.2, 31, 4.5), paper)
        box("crown", (x0-s*0.12, -12, 4.3), (x0+s*0.2, 31, 4.5), trim); box("skirt", (x0-s*0.08, -12, 0), (x0+s*0.2, 31, 0.2), trim)
    box("wend", (-5, 31, 0), (5, 31.2, 4.5), paper)
    box("doorframe", (-1.2, 30.85, 0), (1.2, 31.0, 3.3), trim); box("door50", (-1.0, 30.8, 0), (1.0, 30.9, 3.1), planks("doorw", (0.3, 0.1, 0.05), (0.42, 0.16, 0.09), 8.0, "Z"))
    box("plaque", (-0.38, 30.75, 2.35), (0.38, 30.8, 2.75), mat("plaq", (0.85, 0.65, 0.25), 0.3)); text3d("0050", (0, 30.74, 2.55), 0.28, mat("plaqt", (0.15, 0.08, 0.02), 0.4), rot=(R(90), 0, R(180)))
    lamps = []
    for y in (2, 11, 17, 26):
        for s in (-1, 1):
            cone("sconce", 0.18, 0.3, (s*4.75, y, 2.9), mat("sconm", (0.75, 0.55, 0.3), 0.4), None, (R(180), 0, 0)); bulb = sph("bulb", (s*4.7, y, 2.75), (0.12, 0.12, 0.15), emis("bulbm", (1, 0.75, 0.45), 6.0), None, 10)
            ld = bpy.data.lights.new("lamp", "POINT"); ld.color = (1, 0.7, 0.4); ld.energy = 120; lo = bpy.data.objects.new("lamp", ld); bpy.context.scene.collection.objects.link(lo); lo.location = (s*4.4, y, 2.75); lamps.append((ld, 120, bulb))
    for y in (6, 20):
        ch = empty("chand", (0, y, 4.0)); cyl("chr", 0.6, 0.06, (0, 0, 0), mat("chm", (0.8, 0.6, 0.25), 0.3), ch, v=20)
        for k in range(6): a = k/6*6.283; sph("chb", (0.6*math.cos(a), 0.6*math.sin(a), 0.12), (0.08, 0.08, 0.1), bpy.data.materials["bulbm"], ch, 8)
        ld = bpy.data.lights.new("chl", "POINT"); ld.color = (1, 0.75, 0.45); ld.energy = 260; lo = bpy.data.objects.new("chl", ld); bpy.context.scene.collection.objects.link(lo); lo.location = (0, y, 3.6); lamps.append((ld, 260, None))
    for y in (24.0,): box("table", (2.6, y-0.6, 0), (4.2, y+0.6, 0.9), trim); box("ttop", (2.5, y-0.7, 0.9), (4.3, y+0.7, 1.0), panel)
    box("rug", (-1.4, 4, 0.0), (1.4, 26, 0.02), mat("rug", (0.35, 0.05, 0.06), 0.9))
    return lamps

def main():
    from bpy_extras.object_utils import world_to_camera_view
    mode = ARGS[0]; sc = setup(50 if mode == "stills" else 100)
    sun = bpy.data.objects["sun"]; sun.data.energy = 0.0
    for n in sc.world.node_tree.nodes:
        if n.type == "BACKGROUND": n.inputs[1].default_value = 0.02
    lamps = build()
    fill = bpy.data.lights.new("fill", "AREA"); fill.size = 5; fill.energy = 140; fill.color = (1, 0.8, 0.6); fo = bpy.data.objects.new("fill", fill); sc.collection.objects.link(fo); fo.location = (0, 3, 3.6); fo.rotation_euler = (R(-70), 0, 0)
    w1, d1 = wardrobe("w1", W1, 1); w2, d2 = wardrobe("w2", W2, 1); w3, d3 = wardrobe("w3", W3, -1)
    P = Char("pro", (0.62, 0.64, 0.68), (0.06, 0.06, 0.08), (0.08, 0.08, 0.1), "pro")
    N = Char("noob", (1.0, 0.78, 0.05), (0.1, 0.45, 1.0), (0.2, 0.72, 0.25), "noob")
    RU, puffs, rli = rush_entity(); SC, tents = screech(); CH = chips()
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24; cam.data.clip_start = 0.05
    def door_angle(tt, t_open, t_shut, crack=None):
        if tt < t_open-0.3: a = 0
        elif tt < t_open: a = 100*ease((tt-t_open+0.3)/0.3)
        elif t_shut is None or tt < t_shut-0.15: a = 100
        elif tt < t_shut: a = 100*(1-ease((tt-t_shut+0.15)/0.15))
        else: a = 0
        return a
    def frame(t):
        tt = t if t >= COLD else RUSH-0.2+0.55*(t/COLD); hook = t < COLD
        # ---- lights flicker ----
        fl = 1.0
        if FLICK <= tt < FLICK+1.0: fl = 0.15 if int(tt*14) % 3 == 0 else 1.0
        if T[3] <= tt < DEATH: fl = 0.55+0.45*(int(tt*9) % 2)
        if RUSH-0.3 <= tt < DEATH: fl = 0.45 if int(tt*20) % 2 else 1.0
        for ld, e, bulb in lamps:
            ld.energy = e*fl
            if bulb: bulb.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 6.0*fl
        # ---- wardrobe doors ----
        a1 = door_angle(tt, OPEN1, SHUT1)
        if tt >= T[6]-0.6: a1 = 75*ease(ramp(tt, T[6]-0.6, T[6]-0.2))  # noob peeks out at the end
        a2 = door_angle(tt, OPEN2, SLAM2)
        for s_, h in zip((-1, 1), d1): h.rotation_euler = (0, 0, R(-s_*a1))
        for s_, h in zip((-1, 1), d2): h.rotation_euler = (0, 0, R(-s_*a2))
        # ---- NOOB in wardrobe 1, crouched with chips ----
        nseat = W1+Vector((0.15, 0, 0.18)); N.pose(tuple(nseat), -90+90, armL=(-70, 0, -15), armR=(-120 if (int(tt*1.6) % 2 == 0) else -70, 0, 10), legL=-85, legR=-85)
        N.root.rotation_euler = (0, 0, R(90)); N.root.location.z = -0.78
        set_vis(every(N.root), tt >= OPEN1-0.4); N.cur = None; N.set_expr("lock" if tt < T[6] else "smug")
        # ---- PRO ----
        mid = W1+Vector((1.5, 1.4, 0))
        if tt < OPEN1-0.6:
            yaw = yaw_to(PRO0, Vector((1.4, 18.0, 0))); aL, aR = (-20, 0, -15), (-110+wob(tt, 5, 8), 0, 30) if T[1] <= tt else (-20, 0, 15); ex = "smug"
            if FLICK <= tt < FLICK+1.0: ex = "happy"
            P.pose(tuple(PRO0), yaw, armL=aL, armR=aR); P.set_expr(ex)
        elif tt < OPEN1:
            u = ramp(tt, OPEN1-0.6, OPEN1); pos = PRO0.lerp(mid, ease(u)); s_ = tt*12
            P.pose(tuple(pos), yaw_to(PRO0, mid), armL=(30*math.sin(s_), 0, -8), armR=(-30*math.sin(s_), 0, 8), legL=30*math.sin(s_), legR=-30*math.sin(s_)); P.set_expr("smug")
        elif tt < T[3]:
            P.pose(tuple(mid), yaw_to(mid, W1), armL=(-90, 0, -20), armR=(-90, 0, 20) if tt < SHUT1 else (-20, 0, 15)); P.set_expr("smug" if tt < T[2] else "shock")
        elif tt < OPEN2:
            u = ramp(tt, T[3], OPEN2-0.1); b_ = W2+Vector((1.4, -1.1, 0)); pos = mid.lerp(b_, ease(u)); s_ = tt*15
            P.pose(tuple(pos), yaw_to(mid, b_), armL=(45*math.sin(s_), 0, -8), armR=(-45*math.sin(s_), 0, 8), legL=45*math.sin(s_), legR=-45*math.sin(s_), lean=14); P.set_expr("angry")
        elif tt < RUSH+0.55:
            b_ = W2+Vector((1.4, -1.1, 0)); scared = tt >= T[4]+D[4]
            P.pose(tuple(b_+Vector((0.4*ease(ramp(tt, T[5], T[5]+0.3)), 0, 0))), yaw_to(b_, W2+Vector((0.4, 0, 0))) if tt < RUSH else yaw_to(b_, Vector((0, 30, 0))), armL=(-170, 0, -30) if scared else (-25, 0, -15), armR=(-170, 0, 30) if scared else (-25, 0, 15),
                   bob=0.3*math.sin(min(math.pi, (tt-T[5])*8)) if T[5] <= tt < T[5]+0.4 else 0); P.set_expr("shock" if scared else "smug")
        else:  # gone (taken by Rush): only his cap left spinning on the floor
            P.pose((0, -50, 0), 0)
        f = min(int(t*FPS), len(AMP["noob"])-1); N.mouth(AMP["noob"][f], False); P.mouth(AMP["pro"][f])
        bpy.context.view_layer.update()
        CH.matrix_world = N.hand["L"].matrix_world.copy(); CH.location = N.hand["L"].matrix_world @ Vector((0, 0, -0.2)); CH.scale = (1, 1, 1); set_vis(every(CH), tt >= OPEN1-0.4)
        # ---- SCREECH inside wardrobe 2 ----
        SC.location = W2+Vector((0.3, 0, 1.85)); SC.rotation_euler = (0, 0, R(90)); SC.scale = (1.3, 1.3, 1.3)
        for k, t_ in enumerate(tents): t_.rotation_euler = (0, -k/6*6.283, R(wob(tt, 4, 15, k)))
        set_vis(every(SC), OPEN2-0.3 <= tt < SLAM2+0.1)
        # ---- RUSH: blasts down the hall ----
        ry = lerp(-14, 34, ramp(tt, RUSH-0.6, DEATH)) if tt >= RUSH-0.6 else -40
        RU.scale = (1.5, 1.5, 1.5); RU.location = (wob(tt, 13, 0.25), ry, 2.2+wob(tt, 17, 0.2)); RU.rotation_euler = (0, R(wob(tt, 9, 8)), R(180)); rli.energy = 2500 if RU.location.y > -12 else 0
        for k, (p, base, s_) in enumerate(puffs): p.location = base+Vector((wob(tt, 7+k, 0.25), wob(tt, 5+k, 0.4), wob(tt, 9+k, 0.25))); sc_ = s_*(1+0.25*math.sin(tt*11+k)); p.scale = (sc_, sc_, sc_)
        set_vis(every(RU), RUSH-0.7 <= tt < DEATH+0.1)
        bpy.context.view_layer.update()
        # ---- CAMERA ----
        ph = P.head.matrix_world.translation; nh = N.head.matrix_world.translation
        def push(a, b, u): return Vector(a).lerp(Vector(b), ease(u))
        if hook or RUSH-0.3 <= t < DEATH:  # Rush charging at us, the pro in its way
            loc = Vector((1.2, 25.5, 1.6)); tgt = Vector((-1.0, 13.0, 2.1)); lens = 20
        elif t < OPEN1-0.6:  # the pro's speech; lights flicker
            u = ramp(t, COLD, OPEN1); loc = push((1.6, 18.8, 2.4), (1.3, 17.8, 2.35), u); tgt = ph+Vector((-0.6, 0, -0.8)); lens = 22
        elif t < T[3]-0.05:  # wardrobe 1: occupied (noob + chips)
            u = ramp(t, OPEN1-0.6, T[3]); loc = push(tuple(W1+Vector((4.2, -1.6, 2.1))), tuple(W1+Vector((3.8, -1.2, 2.0))), u); tgt = W1+Vector((0.3, 0.2, 1.4)); lens = 22
        elif t < OPEN2-0.1:  # runs to the next one
            u = ramp(t, T[3], OPEN2); loc = push((2.6, 4.4, 2.8), (2.4, 5.4, 2.7), u); tgt = Vector((-2.6, 13.2, 1.6)); lens = 20
        elif t < RUSH-0.3:  # Screech: psst
            k = t-T[4]; loc = W2+Vector((3.7, 0.9, 2.0)); tgt = W2+Vector((0.2, 0.0, 1.8)); lens = 22+(8*math.exp(-k*6) if k > 0 else 0)
        elif t < T[6]+0.2 and t >= DEATH:  # guiding light (covered in post) - keep a dark hall
            loc = Vector((0, 20, 2.0)); tgt = Vector((0, 30, 2.0)); lens = 24
        else:  # the noob peeks out, munching
            u = ramp(t, T[6], END); loc = push(tuple(W1+Vector((3.4, 0.4, 1.5))), tuple(W1+Vector((3.0, 0.3, 1.5))), u); tgt = W1+Vector((0.4, 0.1, 1.8)); lens = 24
        for t0, a0 in ((FLICK, .05), (SHUT1, .08), (SLAM2, .1), (RUSH, .25)):
            if t0 <= t < t0+0.5 and not hook: a_ = a0*(1-(t-t0)/0.5)**2; loc = loc+Vector((math.sin(t*97)*a_, math.sin(t*71)*a_, math.sin(t*83)*a_))
        if hook: a_ = 0.06; loc = loc+Vector((math.sin(t*97)*a_, 0, math.sin(t*83)*a_))
        cam.location = loc; cam.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = lens
        bpy.context.view_layer.update()
        pts = {"pro": ph+Vector((0, 0, 0.55)), "noob": nh+Vector((0, 0, 0.55)), "rush": RU.location+Vector((0, 0, 1.5)), "screech": SC.location+Vector((0, 0, 0.8))}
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
