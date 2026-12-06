"""NOOB W 'In this town' Ep1 — Colors Are Disappearing.  python3 scene16.py stills t1,t2 | frames a b"""
import bpy, math, json, os, sys
from mathutils import Vector, Euler
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
from rbx import RChar, noob_full, pro_full, cloth, wood, bacon, bacon2
from world import text3d
TL = json.load(open(os.path.join(HERE, "timeline.json"))); AMP = json.load(open(os.path.join(HERE, "amp.json")))
L = {int(k): v for k, v in TL["lines"].items()}; D = {int(k): v for k, v in TL["dur"].items()}; EV = TL["ev"]; END = TL["end"]
COLD, RED, BLUE, GREEN, NEWS, YEL, GLOW, BURST, PINK = (EV[k] for k in ("cold_end", "red", "blue", "green", "news", "yellow", "glow", "burst", "pink"))
DRAIN = {"red": [], "blue": [], "green": [], "yellow": []}

def drainable(m, fam):
    """insert a world-space grey wave into a material: drained inside wave 1, restored inside wave 2"""
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]; inp = b.inputs["Base Color"]
    if inp.is_linked: src = inp.links[0].from_socket
    else: rgb = nt.nodes.new("ShaderNodeRGB"); rgb.outputs[0].default_value = inp.default_value[:]; src = rgb.outputs[0]
    geo = nt.nodes.new("ShaderNodeNewGeometry"); hsv = nt.nodes.new("ShaderNodeHueSaturation"); nt.links.new(src, hsv.inputs["Color"])
    def wave():
        vm = nt.nodes.new("ShaderNodeVectorMath"); vm.operation = "DISTANCE"; nt.links.new(geo.outputs["Position"], vm.inputs[0])
        mr = nt.nodes.new("ShaderNodeMapRange"); nt.links.new(vm.outputs["Value"], mr.inputs[0]); mr.inputs[3].default_value = 1.0; mr.inputs[4].default_value = 0.0; mr.clamp = True
        return vm, mr
    v1, m1 = wave(); v2, m2 = wave()
    inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0; nt.links.new(m2.outputs[0], inv.inputs[1])
    g = nt.nodes.new("ShaderNodeMath"); g.operation = "MULTIPLY"; nt.links.new(m1.outputs[0], g.inputs[0]); nt.links.new(inv.outputs[0], g.inputs[1])
    sat = nt.nodes.new("ShaderNodeMath"); sat.operation = "SUBTRACT"; sat.inputs[0].default_value = 1.0; nt.links.new(g.outputs[0], sat.inputs[1])
    nt.links.new(sat.outputs[0], hsv.inputs["Saturation"]); nt.links.new(hsv.outputs[0], inp)
    # the grey edge glows a little as it passes
    edge = nt.nodes.new("ShaderNodeMapRange"); nt.links.new(v1.outputs["Value"], edge.inputs[0]); edge.clamp = True
    DRAIN[fam].append((v1, m1, v2, m2, edge)); return m

def set_waves(fam, o1, r1, o2, r2, soft=2.5):
    for v1, m1, v2, m2, e in DRAIN[fam]:
        v1.inputs[1].default_value = o1; m1.inputs[1].default_value = r1-soft; m1.inputs[2].default_value = r1
        v2.inputs[1].default_value = o2; m2.inputs[1].default_value = r2-soft; m2.inputs[2].default_value = r2

def M(name, col, fam=None, rough=0.5, emit=0.0):
    m = mat(name, col, rough, emit)
    return drainable(m, fam) if fam else m

def box(name, a, b, m, bevel=0.04, parent=None):
    a, b = Vector(a), Vector(b); return rbox(name, tuple(b-a), tuple((a+b)/2), m, bevel, parent)

def cyl(name, r, h, loc, m, rot=(0, 0, 0), v=24):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=h, location=loc, rotation=rot); o = bpy.context.object; o.name = name; o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o

def tree(x, y, s=1.0):
    box("trunk", (x-0.25*s, y-0.25*s, 0), (x+0.25*s, y+0.25*s, 2.6*s), M("bark", (0.36, 0.22, 0.12), None, 0.8))
    rbox("leaf", (2.6*s, 2.6*s, 2.2*s), (x, y, 3.5*s), LEAF, 0.45); rbox("leaf2", (1.7*s, 1.7*s, 1.4*s), (x+0.2*s, y-0.1*s, 4.9*s), LEAF, 0.35)

def house(x, wall, roof, door):
    y0 = 10.0; box("wall", (x-3.2, y0, 0), (x+3.2, y0+6, 4.6), wall, 0.05)
    for s in (-1, 1):
        r = rbox("roof", (7.4, 3.9, 0.35), (x, y0+3+s*1.55, 5.5), roof, 0.05); r.rotation_euler = (math.radians(-s*35), 0, 0)
    box("door", (x-0.6, y0-0.06, 0), (x+0.6, y0+0.02, 2.4), door, 0.03)
    for wx in (-2.0, 2.0):
        box("win", (wx+x-0.75, y0-0.05, 2.1), (wx+x+0.75, y0+0.02, 3.5), GLASS, 0.02); box("sill", (wx+x-0.85, y0-0.15, 2.0), (wx+x+0.85, y0+0.02, 2.1), WHITE, 0.01)
    box("lawn", (x-4, 5.2, 0), (x+4, y0, 0.06), GRASS, 0.02)
    for k in range(9): box("fence", (x-4+k, 5.25, 0), (x-3.9+k, 5.35, 0.9), WHITE, 0.01)
    box("rail", (x-4, 5.22, 0.6), (x+4, 5.38, 0.7), WHITE, 0.01)

def main():
    mode = ARGS[0]; sc = setup(50 if mode == "stills" else 100)
    global LEAF, GRASS, GLASS, WHITE
    LEAF = M("leaf", (0.2, 0.62, 0.18), "green", 0.7); GRASS = M("grass", (0.3, 0.7, 0.22), "green", 0.85); GLASS = mat("glass", (0.12, 0.2, 0.28), 0.08); WHITE = mat("white", (0.93, 0.93, 0.92), 0.5)
    sun = bpy.data.objects["sun"]; sun.rotation_euler = (math.radians(55), math.radians(6), math.radians(-30))
    # sky drains through an HSV node on the world
    wnt = sc.world.node_tree; bg = [n for n in wnt.nodes if n.type == "BACKGROUND"][0]; src = bg.inputs[0].links[0].from_socket
    whsv = wnt.nodes.new("ShaderNodeHueSaturation"); wnt.links.new(src, whsv.inputs["Color"]); wnt.links.new(whsv.outputs[0], bg.inputs[0])
    # --- ground / street ---
    box("grassfar", (-90, -60, -0.05), (90, 60, 0.0), GRASS, 0.0)
    asph = mat("asphalt", (0.16, 0.16, 0.18), 0.85); side = mat("sidewalk", (0.72, 0.72, 0.7), 0.8)
    box("road", (-90, -3.2, 0), (90, 3.2, 0.05), asph, 0.0)
    for x in range(-88, 90, 6): box("dash", (x, -0.12, 0.05), (x+3, 0.12, 0.06), WHITE, 0.0)
    for sy in (1, -1):
        box("walk", (-90, sy*3.2 if sy > 0 else -5.2, 0), (90, 5.2 if sy > 0 else -3.2, 0.18), side, 0.0)
        box("curb", (-90, sy*3.2-0.12, 0), (90, sy*3.2+0.12, 0.22), mat("curb", (0.6, 0.6, 0.58), 0.7), 0.02)
    # --- houses (each owns a color family) ---
    cols = [((0.9, 0.22, 0.18), "red"), ((0.25, 0.5, 0.95), "blue"), ((0.98, 0.82, 0.2), "yellow"), ((0.35, 0.72, 0.35), "green"), ((0.9, 0.22, 0.18), "red"), ((0.25, 0.5, 0.95), "blue")]
    for i, x in enumerate((-30, -20, -10, 10, 20, 30)):
        c, f = cols[i]; house(x, M(f"wall{i}", c, f, 0.75), M(f"roof{i}", (0.55, 0.12, 0.1) if f != "red" else (0.3, 0.32, 0.36), "red" if f != "red" else None, 0.6), M(f"door{i}", (0.3, 0.4, 0.9) if i % 2 else (0.15, 0.55, 0.2), "blue" if i % 2 else "green", 0.5))
    for x in (-35, -25, -15, -5, 5, 15, 25, 35): tree(x, 7.2, 0.9)
    # TV shop at x=0
    shop = mat("shopwall", (0.85, 0.85, 0.82), 0.7); box("shop", (-3.6, 10, 0), (3.6, 16, 5.2), shop, 0.05)
    box("awning", (-3.8, 8.9, 3.6), (3.8, 10.1, 3.8), M("awn", (0.9, 0.2, 0.2), "red", 0.6), 0.04)
    box("shopwin", (-3.0, 9.94, 0.7), (3.0, 10.02, 3.3), mat("shopglass", (0.05, 0.07, 0.09), 0.04), 0.02)
    text3d("TV SHOP", (0, 9.85, 4.5), 0.7, mat("shoptxt", (0.1, 0.1, 0.12), 0.5), extrude=0.03)
    box("tvbody", (-2.0, 9.45, 0.9), (2.0, 9.85, 3.2), mat("tvb", (0.03, 0.03, 0.04), 0.3), 0.05)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 9.43, 2.05), rotation=(math.radians(90), 0, 0)); scr = bpy.context.object; scr.scale = (3.7, 2.1, 1); scr.data.materials.append(mat("scr", (0, 0, 0), 0.4))
    from PIL import Image, ImageDraw, ImageFont
    def news(path, l1, l2, c2):
        im = Image.new("RGB", (870, 500), (245, 245, 245)); d = ImageDraw.Draw(im); F = lambda s: ImageFont.truetype(os.path.join(HERE, "Anton-Regular.ttf"), s)
        d.rectangle((0, 0, 870, 500), fill=(40, 70, 130)); d.rectangle((0, 0, 870, 80), fill=(20, 20, 24)); d.text((435, 42), l1, font=F(60), fill=(255, 255, 255), anchor="mm")
        d.rectangle((300, 300, 570, 500), fill=(30, 30, 40)); d.rectangle((420, 300, 450, 380), fill=(200, 40, 40))  # suit + tie
        d.rounded_rectangle((345, 140, 525, 300), 40, fill=(240, 200, 160)); d.ellipse((395, 195, 415, 230), fill=(10, 10, 10)); d.ellipse((455, 195, 475, 230), fill=(10, 10, 10)); d.line((410, 265, 460, 265), fill=(10, 10, 10), width=6)
        d.rectangle((0, 400, 870, 500), fill=(245, 245, 245)); d.text((435, 450), l2, font=F(80), fill=c2, anchor="mm", stroke_width=4, stroke_fill=(20, 20, 20)); im.save(path)
    news(os.path.join(HERE, "news.png"), "BREAKING NEWS", "TOMORROW: YELLOW", (255, 215, 0))
    sm = scr.data.materials[0]; nt = sm.node_tree; tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = bpy.data.images.load(os.path.join(HERE, "news.png"))
    bsd = nt.nodes["Principled BSDF"]; nt.links.new(tex.outputs["Color"], bsd.inputs["Emission Color"]); bsd.inputs["Emission Strength"].default_value = 0.0
    scr.data.uv_layers.active  # cube uv: front face shows image
    # --- props: red / blue / yellow / orange ---
    red = M("red", (0.9, 0.12, 0.1), "red", 0.35); blk = mat("tire", (0.04, 0.04, 0.05), 0.6); chrome = mat("chrome", (0.8, 0.8, 0.82), 0.15)
    ft = empty("firetruck", (10, 1.5, 0))
    rbox("ftb", (7.0, 2.4, 2.2), (0.5, 0, 1.6), red, 0.12, ft); rbox("ftc", (2.2, 2.4, 2.6), (-3.7, 0, 1.8), red, 0.15, ft); rbox("ftw", (0.1, 2.0, 1.0), (-4.85, 0, 2.4), GLASS, 0.03, ft)
    rbox("fts", (7.1, 2.45, 0.25), (0.5, 0, 1.3), WHITE, 0.03, ft); rbox("ftl", (6.0, 0.6, 0.2), (0.6, 0, 2.9), chrome, 0.03, ft)
    for wx in (-3.5, -1.2, 2.6):
        for wy in (-1.25, 1.25): c = cyl("whl", 0.55, 0.4, (10+wx, 1.5+wy, 0.55), blk, (math.radians(90), 0, 0))
    for k, (cx, cy) in enumerate(((15.5, -2.4), (17, -2.6), (4.5, 2.6))):
        bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.35, depth=0.9, location=(cx, cy, 0.5)); co = bpy.context.object; co.data.materials.append(mat("cone", (1.0, 0.42, 0.02), 0.4))
    # stop sign
    cyl("pole", 0.06, 2.8, (-7.5, -4.4, 1.4), chrome); oc = cyl("stop", 0.6, 0.06, (-7.5, -4.48, 2.9), red, (math.radians(90), 0, math.radians(22.5)), 8)
    text3d("STOP", (-7.5, -4.53, 2.9), 0.32, WHITE, extrude=0.005)
    # fruit stand: apples (red) + bananas (yellow)
    box("table", (8.5, -5.0, 0.18), (11.5, -4.0, 1.05), wood("stand"), 0.03)
    for k in range(10): sph("apple", (8.8+0.27*(k % 5), -4.75+0.3*(k // 5), 1.2), (0.13, 0.13, 0.13), red, None, 12)
    ban = M("banana", (1.0, 0.85, 0.15), "yellow", 0.5)
    for k in range(5): b = sph("ban", (10.4+0.18*k, -4.5, 1.15), (0.08, 0.28, 0.08), ban, None, 10); b.rotation_euler = (0, 0, math.radians(20))
    # blue car + yellow taxi + blue mailbox
    car = M("bluecar", (0.15, 0.35, 0.95), "blue", 0.25); tx = M("taxi", (1.0, 0.8, 0.1), "yellow", 0.25)
    for nm, cx, m_ in (("car", -16, car), ("taxi", -2, tx)):
        rbox(nm+"b", (4.2, 2.0, 1.0), (cx, -1.5, 0.85), m_, 0.2); rbox(nm+"t", (2.4, 1.8, 0.8), (cx-0.2, -1.5, 1.7), m_, 0.2); rbox(nm+"g", (2.3, 1.85, 0.5), (cx-0.2, -1.5, 1.75), GLASS, 0.1)
        for wx in (-1.3, 1.3):
            for wy in (-1.0, 1.0): cyl("whl", 0.4, 0.3, (cx+wx, -1.5+wy, 0.4), blk, (math.radians(90), 0, 0))
    rbox("taxisign", (0.8, 0.3, 0.3), (-2.2, -1.5, 2.25), WHITE, 0.05)
    box("mail", (-11.4, -4.6, 0.18), (-10.8, -4.0, 1.4), M("mailb", (0.15, 0.3, 0.8), "blue", 0.4), 0.1)
    # streetlights (warm bulbs)
    lamps = []
    for lx in (-12, 5, 18):
        cyl("lp", 0.08, 5.0, (lx, -4.7, 2.5), mat("lpm", (0.2, 0.2, 0.22), 0.4)); box("arm", (lx, -4.75, 4.9), (lx+1.0, -4.65, 5.0), mat("lpm2", (0.2, 0.2, 0.22), 0.4))
        bulb = sph("bulb", (lx+1.0, -4.7, 4.82), (0.22, 0.22, 0.12), mat("bulb", (1, 0.85, 0.55), 0.3, 0.0), None, 12)
        pl = bpy.data.lights.new("pl", "POINT"); pl.energy = 0; pl.shadow_soft_size = 0.4; po = bpy.data.objects.new("pl", pl); sc.collection.objects.link(po); po.location = (lx+1.0, -4.7, 4.5); lamps.append((pl, bulb))
    # --- characters ---
    N = noob_full(); P = pro_full()
    fam_of = {"noobsk": "yellow", "noobknit": "blue", "noobjeans": "green", "noobhm": "yellow", "noobblt": "green", "noobshoe": "green"}
    for o in N.root.children_recursive:
        if o.type == "MESH":
            for i, m_ in enumerate(o.data.materials):
                if m_ and m_.name in fam_of and "_dr" not in m_:
                    drainable(m_, fam_of[m_.name]); m_["_dr"] = 1
    def drain_named(names, fam):
        for nm in names:
            if nm in bpy.data.materials and "_dr" not in bpy.data.materials[nm]: drainable(bpy.data.materials[nm], fam); bpy.data.materials[nm]["_dr"] = 1
    GI = RChar("girl", (0.95, 0.76, 0.6), (0.97, 0.5, 0.72), (0.22, 0.26, 0.5), "npc", hair=(0.4, 0.22, 0.1))
    KI = RChar("kid", (0.95, 0.93, 0.9), (0.12, 0.42, 0.85), (0.12, 0.15, 0.13), "npc", hair=(0.8, 0.38, 0.1)); drain_named(["kidsh"], "blue"); bacon2(KI)
    jk = mat("kidjacket", (0.05, 0.05, 0.06), 0.55); KI.set_expr("happy")
    for o in KI.root.children_recursive:
        if o.name.startswith("kidslv"): o.data.materials[0] = jk
        if o.name.startswith("kidshoe") or (o.type == "MESH" and o.data.materials and o.data.materials[0].name.startswith("kidshoe")): o.data.materials[0] = mat("kidsneaker", (0.95, 0.95, 0.95), 0.5)
    for x in (-0.37, 0.37): rbox("kidjk", (0.28, 0.04, 0.98), (x, -0.262, 0), jk, 0.02, KI.torso)
    rbox("kidjkb", (1.03, 0.04, 0.98), (0, 0.262, 0), jk, 0.02, KI.torso)
    for x in (-1, 1): rbox("kidjks", (0.04, 0.5, 0.98), (x*0.512, 0, 0), jk, 0.02, KI.torso)
    GR = RChar("grandpa", (0.9, 0.7, 0.55), (0.25, 0.6, 0.3), (0.45, 0.45, 0.48), "npc", hair=(0.88, 0.88, 0.88)); drain_named(["grandpash"], "green")
    WO = RChar("woman", (0.55, 0.36, 0.24), (1.0, 0.82, 0.15), (0.2, 0.2, 0.25), "npc", hair=(0.08, 0.06, 0.05)); drain_named(["womansh"], "yellow")
    bal = sph("balloon", (0, 0, 0), (0.32, 0.32, 0.4), M("balm", (0.95, 0.12, 0.1), "red", 0.25), None, 16)
    strg = cyl("string", 0.008, 1.5, (0, 0, 0), mat("strm", (0.9, 0.9, 0.9), 0.5), v=6)
    dog = empty("dog"); dm = mat("dogm", (0.55, 0.35, 0.18), 0.7)
    rbox("db", (0.4, 0.8, 0.4), (0, 0, 0.45), dm, 0.1, dog); rbox("dh", (0.38, 0.4, 0.36), (0, -0.5, 0.72), dm, 0.1, dog); rbox("dn", (0.2, 0.2, 0.16), (0, -0.75, 0.66), mat("dogn", (0.08, 0.06, 0.05), 0.4), 0.05, dog)
    dlegs = []
    for lx in (-0.13, 0.13):
        for ly in (-0.28, 0.28): e = empty("dl", (lx, ly, 0.3), dog); rbox("dlm", (0.12, 0.12, 0.3), (0, 0, -0.15), dm, 0.03, e); dlegs.append(e)
    rbox("dt", (0.08, 0.35, 0.08), (0, 0.5, 0.7), dm, 0.03, dog)
    hp = bpy.data.materials["noobhp"]; hpb = hp.node_tree.nodes["Principled BSDF"]; hpb.inputs["Emission Color"].default_value = (1.0, 0.45, 0.05, 1)
    PINKC = (1.0, 0.35, 0.7)
    def tint_setter(m_):
        nt_ = m_.node_tree; bs = nt_.nodes["Principled BSDF"]
        mix = [n for n in nt_.nodes if n.type == "MIX"]; cr = [n for n in nt_.nodes if n.type == "VALTORGB"]
        if mix: sock = mix[0].inputs[6]; o = sock.default_value[:]; return lambda c, u: sock.__setattr__("default_value", tuple(lerp(o[i], c[i], u) for i in range(3))+(1,))
        if cr:
            els = cr[0].color_ramp.elements; os_ = [e.color[:] for e in els]
            def f(c, u):
                for e, o in zip(els, os_): e.color = tuple(lerp(o[i], c[i]*(0.6 if e is els[0] else 1.0), u) for i in range(3))+(1,)
            return f
        sock = bs.inputs["Base Color"]; o = sock.default_value[:]; return lambda c, u: sock.__setattr__("default_value", tuple(lerp(o[i], c[i], u) for i in range(3))+(1,))
    PINKS = [(tint_setter(bpy.data.materials[n]), c) for n, c in (("prosk", (1.0, 0.45, 0.75)), ("prohm", (1.0, 0.45, 0.75)), ("prohood", (1.0, 0.3, 0.65)), ("prospk", (1.0, 0.2, 0.6))) if n in bpy.data.materials]
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24
    NP = Vector((1.8, -4.0, 0.18)); PP = Vector((3.9, -4.15, 0.18)); FAR = Vector((300, 0, 0))
    def frame(t):
        hook = t < COLD; tt = YEL+0.5 if hook else t
        f = min(int(t*FPS), len(AMP["noob"])-1); A = AMP
        # wave radii per family (origin, radius); restore wave from the noob at BURST
        rr = 260*ease(ramp(tt, BURST, BURST+2.6)); orr = NP+Vector((0, 0, 1.2))
        set_waves("red", Vector((70, 0, 0)), 150*ease(ramp(tt, RED, RED+2.2)), orr, rr)
        set_waves("blue", Vector((0, 0, 70)), 40+60*ease(ramp(tt, BLUE, BLUE+2.0)) if tt >= BLUE else 0, orr, rr)
        set_waves("green", Vector((-70, 0, 0)), 150*ease(ramp(tt, GREEN, GREEN+2.2)), orr, rr)
        set_waves("yellow", Vector((-40, -4, 1)), 50*ease(ramp(tt, YEL+0.3, YEL+D[6]+0.6)), orr, rr, 1.2)
        if hook:  # flash-forward: grey crawling up his body, from the feet
            set_waves("yellow", NP+Vector((0, 0, -0.6)), lerp(1.1, 2.45, ease(t/COLD)), FAR, 0, 0.25)
        skyg = ease(ramp(tt, BLUE+0.3, BLUE+1.6))*(1-ease(ramp(tt, BURST+0.4, BURST+1.8)))
        whsv.inputs["Saturation"].default_value = 1-skyg
        night = ease(ramp(tt, YEL-0.6, YEL))*(1-ease(ramp(tt, BURST+0.2, BURST+1.6)))
        bg.inputs[1].default_value = lerp(1.15, 0.08, night); whsv.inputs["Value"].default_value = lerp(1.0, 0.72, skyg)*lerp(1.0, 0.35, night)
        sun.data.energy = lerp(4.0, 0.6, night); sun.data.color = (lerp(1, 0.6, night), lerp(0.97, 0.7, night), 1.0)
        lampwarm = 1-ease(ramp(tt, YEL+D[6]*0.6, YEL+D[6]+0.4))*(1-ease(ramp(tt, BURST, BURST+1)))
        for pl, bulb in lamps:
            pl.energy = 2600*night; pl.color = (1.0, lerp(1.0, 0.82, lampwarm), lerp(1.0, 0.55, lampwarm))
            bb = bulb.data.materials[0].node_tree.nodes["Principled BSDF"]; bb.inputs["Emission Strength"].default_value = 6*night; bb.inputs["Emission Color"].default_value = (1.0, lerp(1, 0.85, lampwarm), lerp(1, 0.55, lampwarm), 1)
        hpb.inputs["Emission Strength"].default_value = 3.5*ease(ramp(tt, GLOW, GLOW+0.6))*(1-0.7*ease(ramp(tt, BURST+1.0, BURST+2.0)))
        tvon = 1.0 if NEWS-0.3 <= tt < YEL-0.6 else 0.0; bsd.inputs["Emission Strength"].default_value = 2.5*tvon
        pink = ease(ramp(tt, BURST+0.9, BURST+1.2))
        for fn, c in PINKS: fn(c, pink)
        # --- noob acting ---
        ex = "happy"; aL, aR, hd, lean, yaw = (-8, 0, -6), (-8, 0, 6), (0, 0, 0), 0, 0
        if hook or (YEL <= tt < GLOW):  # looking at his yellow hands
            aL, aR, hd, ex = (-42, 0, 18), (-42, 0, -18), (-20, 0, 0), "scared"
        elif tt < BLUE: ex = "shock" if tt >= RED+0.3 else "happy"; yaw = -40*ease(ramp(tt, RED, RED+0.6)); hd = (0, 0, 0)
        elif tt < L[3]: ex = "shock"; hd = (-25*ease(ramp(tt, BLUE+0.8, BLUE+1.4)), 0, 0)
        elif tt < GREEN: ex = "sad"; yaw = 35; hd = (0, 0, 15)
        elif tt < NEWS: ex = "sad"; hd = (-22, 0, 0)
        elif tt < YEL: ex = "scared"; yaw = 180 if tt < L[5]+D[5]*0.55 else 0
        elif tt < BURST: ex = "shock"; aL, aR = (-10, 0, -10), (-150, 0, 20); hd = (0, 0, 25)  # touches his headphones
        else: ex = "happy"; aL, aR = (-170, 0, -25), (-170, 0, 25); lean = 0
        bob = 0.08*abs(math.sin(tt*7)) if tt >= BURST else 0.0
        N.pose(tuple(NP), yaw, armL=aL, armR=aR, head=hd, lean=lean, bob=bob); N.set_expr(ex); N.mouth(A["noob"][f], (t % 3.3) < 0.08)
        # --- pro: leaning on the lamppost, arms crossed ---
        pe = "smug"; pAL, pAR = (-90, 0, -45), (-90, 0, 45)
        if tt >= BURST+1.0: pe = "shock"; pAL, pAR = (-30, 0, -20), (-30, 0, 20)
        P.pose(tuple(PP), -25, armL=pAL, armR=pAR, lean=-4, roll=-5); P.set_expr(pe); P.mouth(A["pro"][f])
        # --- townsfolk ---
        party = tt >= BURST+0.5; jump = 0.25*abs(math.sin(tt*8)) if party else 0
        GP = Vector((-3.6, -4.3, 0.18))
        ge = "sad" if RED+0.6 <= tt < BURST+0.5 else "happy"
        GI.pose(tuple(GP), 15, armL=(-10, 0, -8), armR=(-150 if not party else -170, 0, 15), bob=jump, head=(10 if ge == "sad" else 0, 0, 0)); GI.set_expr(ge); GI.mouth(0)
        bpy.context.view_layer.update(); hand = GI.hand["R"].matrix_world.translation
        bal.location = hand+Vector((0.1*math.sin(tt*1.3), 0.05, 1.7+0.08*math.sin(tt*2))); strg.location = (hand+bal.location)/2; strg.rotation_euler = (0, 0, 0)
        ke = "shock" if BLUE+0.4 <= tt < BURST+0.5 else "happy"
        KI.pose((-4.5, 4.3, 0.18), 20, armL=(-10, 0, -8), armR=(-10, 0, 8), head=(-25 if BLUE+0.6 <= tt < GREEN else 0, 0, 0), bob=jump); KI.set_expr(ke); KI.mouth(0)
        gx = lerp(10.5, 2.5, ramp(tt, 0, BURST)); wk = tt*4.5 if tt < BURST else 0
        GR.pose((gx, 4.45, 0.18), 270, armL=(25*math.sin(wk), 0, -5), armR=(-25*math.sin(wk), 0, 5), legL=30*math.sin(wk), legR=-30*math.sin(wk), lean=6, bob=jump)
        GR.set_expr("sad" if GREEN+0.5 <= tt < BURST+0.5 else "happy"); GR.mouth(0)
        dog.location = (gx-1.6, 4.0, 0.18); dog.rotation_euler = (0, 0, math.radians(270))
        for k, lg in enumerate(dlegs): lg.rotation_euler = (math.radians(35*math.sin(wk*1.6+k*1.7)) if tt < BURST else 0, 0, 0)
        we = "shock" if tt >= YEL+0.3 and tt < BURST+0.5 else "happy"
        WO.pose((13.0, 4.3, 0.18), 160, armL=(-10, 0, -8), armR=(-40, 0, 10), bob=jump); WO.set_expr(we); WO.mouth(0)
        bpy.context.view_layer.update()
        nh = N.head.matrix_world.translation; ph = P.head.matrix_world.translation; fstop = 0
        def push(a, b, u): return Vector(a).lerp(Vector(b), ease(u))
        if hook:
            u = t/COLD; loc = push(NP+Vector((2.3, -5.2, 1.5)), NP+Vector((1.7, -4.1, 1.6)), u); tgt = NP+Vector((0, 0, 1.45)); lens = 24; fstop = 4
        elif tt < BLUE:  # Monday: wide street, red drains right to left
            u = ramp(tt, COLD, BLUE); loc = push((2.0, -11.5, 2.6), (3.0, -10.8, 2.5), u); tgt = Vector((4.0, 0.2, 1.9)); lens = 15
        elif tt < BLUE+1.5:  # Tuesday: low angle, sky + shirt drain top-down
            loc = NP+Vector((1.2, -3.6, 0.5)); tgt = NP+Vector((0, 0, 2.5)); lens = 22
        elif tt < L[3]:  # the bacon-hair kid watches his blue shirt go grey
            kp = Vector((-4.5, 4.3, 0.18)); u = ramp(tt, BLUE+1.5, L[3]); loc = push(kp+Vector((1.6, -4.6, 2.5)), kp+Vector((1.2, -3.8, 2.45)), u); tgt = kp+Vector((0, 0, 1.95)); lens = 28; fstop = 2.8
        elif tt < GREEN:  # pro two-shot
            loc = Vector((2.85, -10.5, 2.1)); tgt = Vector((2.85, -4.1, 1.9)); lens = 22
        elif tt < NEWS:  # Wednesday: high crane over lawns
            u = ramp(tt, GREEN, NEWS); loc = push((-2, -13, 7.0), (0, -12, 6.2), u); tgt = Vector((1.5, 1.5, 1.2)); lens = 15
        elif tt < L[5]+D[5]*0.55:  # over the shoulder to the TV
            loc = NP+Vector((-1.3, -2.4, 2.5)); tgt = Vector((0, 9.4, 2.1)); lens = 28
        elif tt < YEL:  # push into the scared face
            u = ramp(tt, L[5]+D[5]*0.55, YEL); loc = push(NP+Vector((0.3, -4.0, 2.0)), NP+Vector((0.2, -2.6, 2.15)), u); tgt = nh; lens = 32; fstop = 2.8
        elif tt < GLOW:  # midnight: wave reaches him
            loc = NP+Vector((2.6, -5.0, 1.7)); tgt = NP+Vector((-0.6, 0, 1.4)); lens = 22
        elif tt < BURST:  # extreme close: orange headphones glow
            u = ramp(tt, GLOW, BURST); loc = push(nh+Vector((1.2, -1.6, 0.15)), nh+Vector((0.85, -1.1, 0.1)), u); tgt = nh+Vector((0.2, 0, 0)); lens = 40; fstop = 2.0
        elif tt < PINK:  # burst: crane pull-out as color floods back
            u = ramp(tt, BURST, PINK); loc = push(NP+Vector((0.5, -3.5, 2.0)), NP+Vector((-2, -16, 9)), u); tgt = NP+Vector((0, 2*u, 1.4)); lens = 22
        else:  # pink pro
            loc = Vector((2.85, -10.5, 2.1)); tgt = Vector((2.85, -4.1, 1.9)); lens = 22
        for t0, a0 in ((RED+0.3, .03), (BURST, .12)):
            if t0 <= t < t0+0.5 and not hook: a_ = a0*(1-(t-t0)/0.5)**2; loc = loc+Vector((math.sin(t*97)*a_, 0, math.sin(t*83)*a_))
        cam.location = loc; cam.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = lens
        cam.data.dof.use_dof = fstop > 0; cam.data.dof.focus_distance = (Vector(tgt)-loc).length; cam.data.dof.aperture_fstop = fstop or 8
        return {}
    if mode == "stills":
        os.makedirs(os.path.join(HERE, "st"), exist_ok=True)
        for t in [float(x) for x in ARGS[1].split(",")]:
            frame(t); sc.render.filepath = os.path.join(HERE, "st", f"t{t:05.2f}.png"); bpy.ops.render.render(write_still=True)
    else:
        a, b = int(ARGS[1]), int(ARGS[2]); FR = os.environ.get("OUT", os.path.join(HERE, "fr")); os.makedirs(FR, exist_ok=True)
        for fr in range(a, b):
            out = os.path.join(FR, f"{fr:04d}.png")
            if os.path.exists(out) and not os.environ.get("FORCE"): continue
            frame(fr/FPS); sc.render.filepath = out; bpy.ops.render.render(write_still=True)
main()
