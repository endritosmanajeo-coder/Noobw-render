"""NOOB W 'In this town' Ep1 — Colors Are Disappearing.  python3 scene16.py stills t1,t2 | frames a b"""
import bpy, math, json, os, sys
from mathutils import Vector, Euler
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
from rbx import RChar, noob_full, pro_full, cloth, wood, bacon, bacon2
from world import text3d
import env
TL = json.load(open(os.path.join(HERE, "timeline.json"))); AMP = json.load(open(os.path.join(HERE, "amp.json")))
L = {int(k): v for k, v in TL["lines"].items()}; D = {int(k): v for k, v in TL["dur"].items()}; EV = TL["ev"]; END = TL["end"]
COLD, RED, BLUE, GREEN, NEWS, YEL, GLOW, BURST, PINK = (EV[k] for k in ("cold_end", "red", "blue", "green", "news", "yellow", "glow", "burst", "pink"))
KIDCUT, PROL, PROCL, NONO, BANANA, DRIP, CATCH, TMRW, WAIT, T15 = (EV[k] for k in ("kidcut", "pro", "procl", "nono", "banana", "drip", "catch", "tomorrow", "wait", "orange"))
DRAIN = {"red": [], "blue": [], "green": [], "yellow": []}; GLOWG = 0.8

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
    dk = nt.nodes.new("ShaderNodeMath"); dk.operation = "MULTIPLY_ADD"; nt.links.new(g.outputs[0], dk.inputs[0]); dk.inputs[1].default_value = -0.42; dk.inputs[2].default_value = 1.0
    nt.links.new(dk.outputs[0], hsv.inputs["Value"])  # drained colours go mid-grey, not white
    # the grey edge glows a little as it passes
    sub = nt.nodes.new("ShaderNodeMath"); sub.operation = "SUBTRACT"; nt.links.new(v1.outputs["Value"], sub.inputs[0])
    ab = nt.nodes.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"; nt.links.new(sub.outputs[0], ab.inputs[0])
    band = nt.nodes.new("ShaderNodeMapRange"); band.clamp = True; nt.links.new(ab.outputs[0], band.inputs[0]); band.inputs[1].default_value = 0.0; band.inputs[2].default_value = 0.3; band.inputs[3].default_value = 1.0; band.inputs[4].default_value = 0.0
    gain = nt.nodes.new("ShaderNodeMath"); gain.operation = "MULTIPLY"; nt.links.new(band.outputs[0], gain.inputs[0]); gain.inputs[1].default_value = 0.0
    nt.links.new(gain.outputs[0], b.inputs["Emission Strength"]); b.inputs["Emission Color"].default_value = (0.75, 0.9, 1.0, 1)
    DRAIN[fam].append((v1, m1, v2, m2, (sub, gain))); return m

def set_waves(fam, o1, r1, o2, r2, soft=2.5):
    for v1, m1, v2, m2, e in DRAIN[fam]:
        v1.inputs[1].default_value = o1; m1.inputs[1].default_value = r1-soft; m1.inputs[2].default_value = r1
        v2.inputs[1].default_value = o2; m2.inputs[1].default_value = r2-soft; m2.inputs[2].default_value = r2
        e[0].inputs[1].default_value = r1-soft*0.5; e[1].inputs[1].default_value = GLOWG if 0.5 < r1 < 140 else 0.0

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
    LEAF = M("leaf", (0.2, 0.62, 0.18), "green", 0.7); GRASS = drainable(env.pbr("grass", "leafy_grass", (0.75, 1.2, 0.55), 0.35, bump=0.8), "green"); GLASS = mat("glass", (0.12, 0.2, 0.28), 0.08); WHITE = mat("white", (0.93, 0.93, 0.92), 0.5)
    sun = bpy.data.objects["sun"]; sun.rotation_euler = (math.radians(55), math.radians(6), math.radians(-30))
    # sky drains through an HSV node on the world
    whsv, bg, bgn, wmix = env.hdri_world(sc)
    # --- ground / street ---
    box("grassfar", (-90, -60, -0.05), (90, 60, 0.0), GRASS, 0.0)
    asph = env.pbr("asphalt", "asphalt_02", (0.75, 0.75, 0.78), 0.3); side = mat("sidewalk", (0.7, 0.7, 0.68), 0.8)
    box("road", (-90, -3.2, 0), (90, 3.2, 0.05), asph, 0.0)
    for x in range(-88, 90, 6): box("dash", (x, -0.12, 0.05), (x+3, 0.12, 0.06), WHITE, 0.0)
    for sy in (1, -1):
        box("walk", (-90, sy*3.2 if sy > 0 else -5.2, 0), (90, 5.2 if sy > 0 else -3.2, 0.18), side, 0.0)
        box("curb", (-90, sy*3.2-0.12, 0), (90, sy*3.2+0.12, 0.22), mat("curb", (0.6, 0.6, 0.58), 0.7), 0.02)
    # --- houses (each owns a color family) ---
    cols = [((0.9, 0.22, 0.18), "red"), ((0.25, 0.5, 0.95), "blue"), ((0.98, 0.82, 0.2), "yellow"), ((0.35, 0.72, 0.35), "green"), ((0.9, 0.22, 0.18), "red"), ((0.25, 0.5, 0.95), "blue")]
    for i, x in enumerate((-30, -20, -10, 10, 20, 30)):
        c, f = cols[i]; wl = drainable(env.pbr(f"wall{i}", "painted_plaster_wall", tuple(0.35+0.65*v for v in c), 0.5), f)
        rf = drainable(env.pbr(f"roof{i}", "clay_roof_tiles_02", (1, 1, 1), 0.6), "red") if f != "red" else env.pbr(f"roof{i}", "grey_roof_tiles", (1, 1, 1), 0.6)
        house(x, wl, rf, M(f"door{i}", (0.3, 0.4, 0.9) if i % 2 else (0.15, 0.55, 0.2), "blue" if i % 2 else "green", 0.5))
    for k, x in enumerate((-35, -25, -15, -5, 5, 15, 25, 35)): env.place("tree_small_02", (x, 7.4, 0.0), yaw=k*1.3, s=0.9+0.15*(k % 3))
    for k, x in enumerate(range(-33, 36, 4)):
        if abs(x) > 4: env.place("shrub_01" if k % 2 else "shrub_03", (x+0.5, 9.4, 0.0), yaw=k*0.9, s=0.9)
    env.place("fire_hydrant", (-9.6, -4.5, 0.18), yaw=0.3); env.place("painted_wooden_bench", (-9.0, 4.75, 0.18), yaw=math.pi); env.place("painted_wooden_bench", (12.0, -4.8, 0.18), yaw=0.0)
    for x in (-13.5, 7.5): env.place("metal_trash_can", (x, -4.75, 0.18))
    for x in (-24, -14, 14, 24): env.place("planter_box_01", (x, 4.8, 0.18))
    for nm_, fam_ in (("tree_small_02", "green"), ("shrub_01", "green"), ("shrub_03", "green"), ("fire_hydrant", "red")):
        for o in env.model(nm_)[0]:
            if o.type == "MESH":
                for m_ in o.data.materials:
                    if m_ and "_dr" not in m_ and m_.node_tree and "Principled BSDF" in m_.node_tree.nodes: drainable(m_, fam_); m_["_dr"] = 1
    # TV shop at x=0
    shop = env.pbr("shopwall", "brick_4", (1, 1, 1), 0.45); box("shop", (-3.6, 10, 0), (3.6, 16, 5.2), shop, 0.05)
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
    for lx in (-12, -5.4, 18):
        cyl("lp", 0.08, 5.0, (lx, -4.7, 2.5), mat("lpm", (0.2, 0.2, 0.22), 0.4)); box("arm", (lx, -4.75, 4.9), (lx+1.0, -4.65, 5.0), mat("lpm2", (0.2, 0.2, 0.22), 0.4))
        bulb = sph("bulb", (lx+1.0, -4.7, 4.82), (0.22, 0.22, 0.12), mat("bulb", (1, 0.85, 0.55), 0.3, 0.0), None, 12)
        pl = bpy.data.lights.new("pl", "POINT"); pl.energy = 0; pl.shadow_soft_size = 0.4; po = bpy.data.objects.new("pl", pl); sc.collection.objects.link(po); po.location = (lx+1.0, -4.7, 4.5); lamps.append((pl, bulb))
    # --- characters ---
    N = noob_full(); P = pro_full()
    fam_of = {"noobsk": "yellow", "noobknit": "blue", "noobjeans": "green", "noobhm": "yellow", "noobblt": "green", "noobshoe": "green"}
    for o in N.root.children_recursive:
        if o.type == "MESH":
            for i, m_ in enumerate(o.data.materials):
                base_ = m_.name.split(".")[0] if m_ else ""
                if m_ and base_ in fam_of and "_dr" not in m_:
                    drainable(m_, fam_of[base_]); m_["_dr"] = 1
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
    drain_named([m_.name for m_ in bpy.data.materials if m_.name.startswith("progold")], "yellow")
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
    WALK = []
    for k, (sk, sh, pa, fam, y0, x0, spd, hair) in enumerate((((0.95, 0.8, 0.65), (0.2, 0.55, 0.95), (0.25, 0.25, 0.3), "blue", 4.6, -14, 1.3, (0.2, 0.12, 0.06)),
                                                     ((0.6, 0.42, 0.3), (0.9, 0.2, 0.2), (0.15, 0.2, 0.45), "red", 5.0, 12, 1.1, (0.05, 0.05, 0.05)),
                                                     ((0.98, 0.85, 0.75), (0.3, 0.75, 0.35), (0.85, 0.82, 0.7), "green", 4.6, 18, 0.9, (0.95, 0.75, 0.3)))):
        ch = RChar(f"walker{k}", sk, sh, pa, "npc", hair=hair); drain_named([f"walker{k}sh"], fam); WALK.append((ch, y0, x0, spd))
    import random as _rd; cr = _rd.Random(21); CROWD = []
    skins = [(0.95, 0.8, 0.65), (0.6, 0.42, 0.3), (0.85, 0.62, 0.45), (0.98, 0.85, 0.75), (0.45, 0.3, 0.2), (0.95, 0.93, 0.9)]
    fams = [("red", (0.9, 0.18, 0.15)), ("blue", (0.15, 0.4, 0.92)), ("green", (0.2, 0.68, 0.28)), ("yellow", (1.0, 0.82, 0.12))]
    spots = [(-16, 6.6), (-14.6, 7.6), (-12.2, 6.4), (-8.4, 7.9), (-7.0, 6.5), (6.6, 6.7), (8.2, 7.7), (11.4, 6.4), (13.0, 7.8), (16.4, 6.6), (18.0, 7.6), (-19.5, 7.0), (21.0, 6.8), (-2.5, 6.9)]
    for k, (x, y) in enumerate(spots):
        fam, col = fams[k % 4]; hair = cr.choice([(0.08, 0.06, 0.05), (0.45, 0.25, 0.1), (0.9, 0.75, 0.35), (0.2, 0.12, 0.06), (0.6, 0.2, 0.08)])
        ch = RChar(f"crowd{k}", cr.choice(skins), col, cr.choice([(0.12, 0.14, 0.2), (0.25, 0.25, 0.28), (0.3, 0.22, 0.15), (0.15, 0.2, 0.4)]), "npc", hair=hair, hat="cap" if k % 5 == 2 else None)
        drain_named([f"crowd{k}sh"], fam)
        if k in (3, 9): bacon2(ch)
        CROWD.append((ch, Vector((x, y, 0.18)), fam, cr.uniform(0, 6.28)))
    def dance(ch, pos, yaw, tt, k):
        st = k % 3
        if st == 0: ch.pose(tuple(pos), yaw+20*math.sin(tt*4), armL=(-160+40*math.sin(tt*8), 0, -20), armR=(-160-40*math.sin(tt*8), 0, 20), legL=15*math.sin(tt*8), legR=-15*math.sin(tt*8), bob=0.15*abs(math.sin(tt*8)))
        elif st == 1: ch.pose(tuple(pos), yaw+tt*240, armL=(-90, 0, -70), armR=(-90, 0, 70), bob=0.3*abs(math.sin(tt*6)))
        else: ch.pose(tuple(pos), yaw, armL=(-20, 0, -30-40*abs(math.sin(tt*7))), armR=(-170, 0, 20), roll=12*math.sin(tt*7), bob=0.08*abs(math.sin(tt*7)))
        ch.set_expr("happy"); ch.mouth(0.6 if int(tt*3) % 2 else 0)
    # ---- extra life: a moving car, birds, confetti ----
    mcar = empty("mcar"); mc = M("mcarm", (0.95, 0.3, 0.6), None, 0.25)
    rbox("mcb", (4.0, 1.9, 1.0), (0, 0, 0.85), M("mcarr", (0.9, 0.15, 0.12), "red", 0.25), 0.2, mcar); rbox("mct", (2.2, 1.7, 0.75), (-0.2, 0, 1.65), GLASS, 0.15, mcar)
    mwh = []
    for wx in (-1.2, 1.2):
        for wy in (-0.95, 0.95): w_ = cyl("mw", 0.4, 0.3, (0, 0, 0), blk, (math.radians(90), 0, 0)); w_.parent = mcar; w_.location = (wx, wy, 0.4); mwh.append(w_)
    birds = []
    for k in range(4):
        bd = empty("bird"); bm = mat("birdm", (0.15, 0.15, 0.18), 0.6)
        rbox("bb", (0.25, 0.5, 0.2), (0, 0, 0), bm, 0.05, bd); wl = empty("bwl", (-0.12, 0, 0), bd); rbox("bw", (0.5, 0.25, 0.04), (-0.25, 0, 0), bm, 0.02, wl)
        wr = empty("bwr", (0.12, 0, 0), bd); rbox("bw", (0.5, 0.25, 0.04), (0.25, 0, 0), bm, 0.02, wr); birds.append((bd, wl, wr))
    import random; rnd = random.Random(5); CONF = []
    ccols = [(0.95, 0.15, 0.12), (0.15, 0.4, 0.95), (0.2, 0.75, 0.25), (1.0, 0.82, 0.1), (1.0, 0.45, 0.05), (1.0, 0.4, 0.75)]
    cms = [mat(f"conf{i}", c, 0.4, 0.6) for i, c in enumerate(ccols)]
    for k in range(110):
        o = rbox("cf", (0.12, 0.12, 0.02), (0, 0, -50), cms[k % 6], 0.0)
        CONF.append((o, Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0)).normalized()*rnd.uniform(2.0, 6.0), rnd.uniform(5, 10), rnd.uniform(0, 6.28)))
    def walk(ph, amp=28): s_ = math.sin(ph); return (amp*s_, 0, -6), (-amp*s_, 0, 6), -amp*1.1*s_, amp*1.1*s_
    def frame(t):
        hook = t < COLD; tt = CATCH-0.9 if hook else t
        f = min(int(t*FPS), len(AMP["noob"])-1); A = AMP
        # --- where the noob is: walks in on Monday, runs from the wave at midnight ---
        RUN0, RUN1 = Vector((1.8, -4.0, 0.18)), Vector((-1.5, -4.35, 0.18))
        if tt < COLD+1.8: npos = Vector((-2.2, -4.0, 0.18)).lerp(Vector((1.8, -4.0, 0.18)), ease(ramp(tt, COLD, COLD+1.8)) if not hook else 1)
        elif tt < YEL+0.4: npos = Vector((1.8, -4.0, 0.18))
        else: npos = RUN0.lerp(RUN1, ease(ramp(tt, YEL+0.4, CATCH)))
        if hook: npos = Vector((1.8, -4.0, 0.18))
        rr = 260*ease(ramp(tt, BURST, BURST+2.6)); orr = RUN1+Vector((0, 0, 1.2))
        set_waves("red", Vector((70, 0, 0)), 150*ease(ramp(tt, RED, RED+2.4)), orr, rr)
        set_waves("blue", Vector((0, 0, 70)), 40+60*ease(ramp(tt, BLUE, BLUE+2.2)) if tt >= BLUE else 0, orr, rr)
        set_waves("green", Vector((-70, 0, 0)), 150*ease(ramp(tt, GREEN, GREEN+2.4)), orr, rr)
        yr = 43.5*ease(ramp(tt, YEL+0.3, CATCH+0.35))
        set_waves("yellow", Vector((40, -4, 1)), yr, orr, rr, 1.2)
        if hook: set_waves("yellow", npos+Vector((0, 0, -0.6)), lerp(1.1, 2.45, ease(t/COLD)), FAR, 0, 0.25)
        skyg = ease(ramp(tt, BLUE+0.3, BLUE+1.6))*(1-ease(ramp(tt, BURST+0.4, BURST+1.8)))
        whsv.inputs["Saturation"].default_value = 1-skyg
        night = ease(ramp(tt, YEL-0.6, YEL))*(1-ease(ramp(tt, BURST+0.2, BURST+1.6)))
        wmix.inputs[0].default_value = night; whsv.inputs["Value"].default_value = lerp(1.0, 0.78, skyg); bg.inputs[1].default_value = 1.0
        sun.data.energy = lerp(3.0, 0.25, night); sun.data.color = (lerp(1, 0.6, night), lerp(0.96, 0.7, night), lerp(0.9, 1.0, night))
        lampwarm = 1-ease(ramp(tt, CATCH-1.2, CATCH-0.4))*(1-ease(ramp(tt, BURST, BURST+1)))
        flick = 1.0 if not (YEL+0.5 <= tt < CATCH) else (0.55+0.45*(math.sin(tt*37)*math.sin(tt*13) > -0.6))
        for pl, bulb in lamps:
            pl.energy = 1500*night*flick; pl.color = (1.0, lerp(1.0, 0.82, lampwarm), lerp(1.0, 0.55, lampwarm))
            bb = bulb.data.materials[0].node_tree.nodes["Principled BSDF"]; bb.inputs["Emission Strength"].default_value = 6*night*flick; bb.inputs["Emission Color"].default_value = (1.0, lerp(1, 0.85, lampwarm), lerp(1, 0.55, lampwarm), 1)
        hpb.inputs["Emission Strength"].default_value = 4.0*ease(ramp(tt, GLOW, GLOW+0.5))*(1-0.75*ease(ramp(tt, BURST+0.8, BURST+1.8)))+(2.0*abs(math.sin(tt*6)) if GLOW <= tt < BURST else 0)
        tvon = 1.0 if NEWS-0.3 <= tt < YEL-0.6 else 0.0; bsd.inputs["Emission Strength"].default_value = 2.5*tvon
        pink = ease(ramp(tt, BURST+0.9, BURST+1.2))
        if tt >= WAIT: pink *= 0.0 if (int(tt*14) % 2 == 0 and tt < WAIT+0.6) else (1-ease(ramp(tt, WAIT+0.2, WAIT+0.9)))
        for fn, c in PINKS: fn(c, pink)
        # --- noob acting (always moving) ---
        br = 0.025*math.sin(tt*3.1); sway = 3*math.sin(tt*1.7)
        ex = "happy"; aL, aR, hd, lean, yaw, lL, lR, bob = (-8+4*math.sin(tt*2), 0, -6), (-8-4*math.sin(tt*2), 0, 6), (4*math.sin(tt*1.3), 0, 8*math.sin(tt*0.9)), 0, 0, 0, 0, br
        talking = A["noob"][f] > 0.05
        if hook:
            aL, aR, hd, ex = (-42+8*math.sin(t*9), 0, 18), (-42-8*math.sin(t*9), 0, -18), (-20, 0, 6*math.sin(t*5)), "scared"; bob = 0.03*abs(math.sin(t*11))
        elif tt < COLD+1.8:  # walking in, happy
            aL, aR, lL, lR = walk(tt*7.5); yaw = 90-90*ramp(tt, COLD+1.4, COLD+1.8); bob = 0.06*abs(math.sin(tt*7.5)); ex = "happy"
        elif tt < BLUE:  # red vanishes: jump back, point at the fire truck
            hit = ramp(tt, RED+0.9, RED+1.3); ex = "shock" if tt >= RED+0.8 else "happy"
            bob = 0.35*math.sin(math.pi*hit) if hit < 1 else br; yaw = 55*ease(ramp(tt, RED+0.6, RED+1.2)); lean = -10*math.sin(math.pi*hit)
            if tt >= RED+1.3: aR = (-100, 0, 10); hd = (0, 0, 0)
        elif tt < KIDCUT:  # blue: looks up, then grabs his shirt
            u = ramp(tt, BLUE+0.3, BLUE+1.3); hd = (20*(1-u)-30*u, 0, 0); ex = "shock"
            if u >= 1: aL, aR = (-60, 0, 38+8*math.sin(tt*14)), (-60, 0, -38-8*math.sin(tt*14))
        elif tt < GREEN:  # listening to the pro, annoyed
            ex = "angry" if tt >= PROCL else "sad"; yaw = 35; hd = (0, 0, 12)
            if tt >= PROCL: aL, aR = (-20, 0, -60), (-20, 0, 60)
        elif tt < NEWS:  # green: shakes his legs in panic
            ex = "scared"; hd = (-24, 0, 0); lL, lR = 25*math.sin(tt*16), -25*math.sin(tt*16); aL, aR = (-30, 0, -40), (-30, 0, 40); bob = 0.05*abs(math.sin(tt*16))
        elif tt < NONO:  # watching the TV
            ex = "scared"; yaw = 180
        elif tt < YEL:  # "no no no" + banana roast
            ex = "scared"; yaw = 0; hd = (0, 0, 22*math.sin(tt*14)) if tt < BANANA else (0, 0, 40); aL, aR = (-150, 0, -20), (-150, 0, 20)
        elif tt < CATCH:  # RUN from the wave, looking back
            aL, aR, lL, lR = walk(tt*12, 55); yaw = -90; lean = 14; bob = 0.12*abs(math.sin(tt*12)); hd = (0, 0, 60 if int(tt*2) % 2 else 0); ex = "scared"
        elif tt < GLOW:  # caught: frozen grey, slowly looking at his hands
            aL, aR, hd, ex = (-42, 0, 18), (-42, 0, -18), (-20, 0, 0), "scared"; yaw = 20
        elif tt < BURST:  # touches the glowing headphones
            ex = "shock" if tt < T15 else "happy"; aL, aR = (-10, 0, -10), (-150, 0, 22); hd = (0, 0, 25); yaw = 20
        else:  # party
            ex = "happy"; aL, aR = (-170+20*math.sin(tt*9), 0, -25), (-170-20*math.sin(tt*9), 0, 25); bob = 0.3*abs(math.sin(tt*8)); yaw = 20+15*math.sin(tt*3)
        N.pose(tuple(npos), yaw, armL=aL, armR=aR, legL=lL, legR=lR, head=hd, lean=lean, bob=bob, roll=sway*0.3); N.set_expr(ex); N.mouth(A["noob"][f], (t % 3.3) < 0.08)
        # --- pro: chill lean, gestures when talking ---
        pt = A["pro"][f] > 0.05; pe = "smug"; pAL, pAR = (-90, 0, -45), (-90, 0, 45); pb = 0.02*math.sin(tt*2.3); phd = (0, 0, 6*math.sin(tt*0.8))
        if pt: pAR = (-70+25*math.sin(tt*6), 0, 25); pb += 0.03*abs(math.sin(tt*6))
        if BANANA <= tt < YEL: pe = "happy"; pb = 0.05*abs(math.sin(tt*12)); pAL, pAR = (-120, 0, -30), (-60, 0, 50)
        if DRIP-0.4 <= tt < GLOW: pe = "scared"; pAL, pAR = (-165+15*math.sin(tt*12), 0, -25), (-165-15*math.sin(tt*12), 0, 25); phd = (-25, 0, 0)
        if tt >= BURST+1.0: pe = "shock"; pAL, pAR = (-45, 0, -25), (-45, 0, 25)
        if tt >= TMRW+0.5: pe = "smug"
        if tt >= WAIT: pe = "scared"
        P.pose(tuple(PP), -25, armL=pAL, armR=pAR, lean=-4, roll=-5, bob=pb, head=phd); P.set_expr(pe); P.mouth(A["pro"][f])
        # --- townsfolk ---
        party = tt >= BURST+0.5; jump = 0.25*abs(math.sin(tt*8)) if party else 0
        GP = Vector((-3.6, -4.3, 0.18)); ge = "sad" if RED+1.0 <= tt < BURST+0.5 else "happy"
        gj = 0.15*abs(math.sin(tt*6)) if tt < RED+1.0 else (0.02*abs(math.sin(tt*20)) if ge == "sad" else jump)
        GI.pose(tuple(GP), 15+10*math.sin(tt), armL=(-10, 0, -8), armR=(-150 if not party else -170, 0, 15), bob=gj, head=(10 if ge == "sad" else 0, 0, 0)); GI.set_expr(ge); GI.mouth(0)
        bpy.context.view_layer.update(); hand = GI.hand["R"].matrix_world.translation
        droop = ease(ramp(tt, RED+1.1, RED+2.2))*(1-ease(ramp(tt, BURST+0.3, BURST+1.0)))  # grey balloon loses its float
        bal.location = hand+Vector((0.15*math.sin(tt*1.3), 0.05, lerp(1.7+0.1*math.sin(tt*2), 0.25+0.05*math.sin(tt*9), droop))); strg.location = (hand+bal.location)/2
        ke = "shock" if BLUE+0.4 <= tt < BURST+0.5 else "happy"
        KI.pose((-4.5, 4.3, 0.18), 20+20*math.sin(tt*0.7), armL=(-10, 0, -8) if ke != "shock" else (-60, 0, 38), armR=(-10, 0, 8) if ke != "shock" else (-60, 0, -38), head=(-25 if BLUE+0.6 <= tt < GREEN else 0, 0, 0), bob=jump+0.02*math.sin(tt*3)); KI.set_expr(ke); KI.mouth(0)
        gx = lerp(10.5, 2.5, ramp(tt, 0, BURST)); wk = tt*4.5 if tt < BURST else 0
        a1, a2, l1, l2 = walk(wk, 25); GR.pose((gx, 4.45, 0.18), 270, armL=a1, armR=a2, legL=l1, legR=l2, lean=6, bob=jump+0.03*abs(math.sin(wk)))
        GR.set_expr("sad" if GREEN+0.5 <= tt < BURST+0.5 else "happy"); GR.mouth(0)
        dog.location = (gx-1.6, 4.0, 0.18+0.05*abs(math.sin(wk*1.6))); dog.rotation_euler = (0, 0, math.radians(270))
        for k, lg in enumerate(dlegs): lg.rotation_euler = (math.radians(35*math.sin(wk*1.6+k*1.7)) if tt < BURST else 0, 0, 0)
        we = "shock" if YEL+0.3 <= tt < BURST+0.5 else "happy"
        WO.pose((13.0, 4.3, 0.18), 160, armL=(-10, 0, -8), armR=(-140+30*math.sin(tt*5), 0, 10) if not we == "shock" else (-150, 0, 20), bob=jump); WO.set_expr(we); WO.mouth(0)
        for k, (ch, y0, x0, spd) in enumerate(WALK):
            if party: dance(ch, Vector((-9+k*7.5, 4.7, 0.18)), 180, tt, k+1); continue
            span = 36.0; d_ = (x0+18+tt*spd) % (2*span); x_ = -18+(d_ if d_ < span else 2*span-d_); fwd = d_ < span
            a1, a2, l1, l2 = walk(tt*spd*5, 26); sc_ = "shock" if ((k == 0 and BLUE+0.5 <= tt) or (k == 1 and RED+1.0 <= tt) or (k == 2 and GREEN+0.6 <= tt)) and tt < BURST+0.5 else "happy"
            ch.pose((x_, y0, 0.18), 90 if fwd else 270, armL=a1, armR=a2, legL=l1, legR=l2, bob=0.05*abs(math.sin(tt*spd*5))); ch.set_expr(sc_); ch.mouth(0)
        drain_t = {"red": RED+1.0, "blue": BLUE+0.6, "green": GREEN+0.8, "yellow": CATCH-1.0}
        for k, (ch, cp, fam, ph0) in enumerate(CROWD):
            if party: dance(ch, cp, 190, tt, k); continue
            hit = drain_t[fam] <= tt < BURST+0.5; look = math.sin(tt*0.6+ph0)
            if hit: ch.pose(tuple(cp), 180+25*look, armL=(-160, 0, -20), armR=(-160, 0, 20), head=(-15, 0, 0), bob=0.03*abs(math.sin(tt*14+ph0))); ch.set_expr("shock")
            else: ch.pose(tuple(cp), 180+30*look, armL=(-10+6*math.sin(tt*2+ph0), 0, -8), armR=(-10-6*math.sin(tt*2+ph0), 0, 8), head=(0, 0, 15*math.sin(tt*0.9+ph0)), bob=0.02*math.sin(tt*3+ph0)); ch.set_expr("happy")
            ch.mouth(0)
        if party:
            dance(GI, GP, 15, tt, 0); dance(KI, Vector((-4.5, 4.3, 0.18)), 20, tt, 1); dance(WO, Vector((13.0, 4.3, 0.18)), 160, tt, 2)
            bpy.context.view_layer.update(); hand = GI.hand["R"].matrix_world.translation; bal.location = hand+Vector((0.15*math.sin(tt*1.3), 0.05, 1.7)); strg.location = (hand+bal.location)/2
        # car drives through on Monday, back again after the burst
        if COLD <= tt < BLUE: cx = lerp(-30, 35, ramp(tt, COLD+0.3, BLUE)); mcar.location = (cx, 1.5, 0); mcar.rotation_euler = (0, 0, 0)
        elif tt >= BURST+0.8: cx = lerp(30, -30, ramp(tt, BURST+0.8, BURST+5)); mcar.location = (cx, -1.5, 0); mcar.rotation_euler = (0, 0, math.pi)
        else: mcar.location = (0, 0, -30)
        for w_ in mwh: w_.rotation_euler = (math.radians(90), tt*12, 0)
        for k, (bd, wl, wr) in enumerate(birds):
            on = (COLD <= tt < GREEN) or tt >= BURST
            u = ((tt*0.12+k*0.21) % 1.0); bd.location = (lerp(-30, 30, u), 16+k*2.5, 9+k*0.8+0.4*math.sin(tt*2+k)) if on else (0, 0, -40); bd.rotation_euler = (0, 0, math.radians(-90))
            fl = 40*math.sin(tt*14+k); wl.rotation_euler = (0, math.radians(fl), 0); wr.rotation_euler = (0, math.radians(-fl), 0)
        for o, v, vz, sp in CONF:
            a_ = tt-BURST
            if 0 <= a_ < 3.5: p = orr+Vector((v.x*a_*1.3+0.6*v.x, v.y*a_*1.3+abs(v.y)*0.8+1.0, 1.6+vz*a_-4.9*a_*a_*0.6)); o.location = p if p.z > 0.1 else (0, 0, -50); o.rotation_euler = (a_*sp, a_*sp*0.7, a_*sp*0.3)
            else: o.location = (0, 0, -50)
        bpy.context.view_layer.update()
        nh = N.head.matrix_world.translation; ph = P.head.matrix_world.translation; fstop = 0
        def push(a, b, u): return Vector(a).lerp(Vector(b), ease(u))
        def orbit(c, r, h, a0, a1, u, z): a = math.radians(lerp(a0, a1, ease(u))); return Vector((c.x+r*math.sin(a), c.y-r*math.cos(a), z))
        # --- CAMERA: always moving, 1.5-3 s shots ---
        if hook:  # orbiting low around the half-grey noob
            u = t/COLD; loc = push(npos+Vector((2.3, -5.2, 1.5)), npos+Vector((1.5, -4.0, 1.6)), u); tgt = npos+Vector((0, 0, 1.45)); lens = 24; fstop = 4
        elif tt < COLD+1.8:  # tracking the walk-in
            loc = Vector((npos.x+0.6, -9.0, 2.1)); tgt = npos+Vector((0.4, 0, 1.5)); lens = 22
        elif tt < RED+1.4:  # wide street, red wave sweeps in from the right, slow dolly
            u = ramp(tt, COLD+1.8, RED+1.4); loc = push((2.0, -11.5, 2.6), (4.0, -10.0, 2.4), u); tgt = Vector((5.0, 0.2, 1.9)); lens = 15
        elif tt < BLUE:  # push on the noob pointing
            u = ramp(tt, RED+1.4, BLUE); loc = push(npos+Vector((2.2, -5.0, 1.9)), npos+Vector((1.4, -3.6, 2.0)), u); tgt = npos+Vector((0.3, 0, 1.8)); lens = 24
        elif tt < KIDCUT:  # low angle crane up as the sky drains
            u = ramp(tt, BLUE, KIDCUT); loc = push(npos+Vector((1.4, -3.4, 0.4)), npos+Vector((0.8, -3.0, 1.2)), u); tgt = npos+Vector((0, 0, 2.4-0.6*u)); lens = 22
        elif tt < PROL:  # bacon-hair kid
            kp = Vector((-4.5, 4.3, 0.18)); u = ramp(tt, KIDCUT, PROL); loc = push(kp+Vector((1.6, -4.6, 2.5)), kp+Vector((1.0, -3.6, 2.4)), u); tgt = kp+Vector((0, 0, 1.95)); lens = 28; fstop = 2.8
        elif tt < PROCL:  # two-shot, slow orbit
            u = ramp(tt, PROL, PROCL); c_ = Vector((2.85, -4.1, 0)); loc = orbit(c_, 6.4, 0, -12, 4, u, 2.1); tgt = c_+Vector((0, 0, 1.9)); lens = 22
        elif tt < GREEN:  # close-up on the pro for "can't touch me"
            u = ramp(tt, PROCL, GREEN); loc = push(ph+Vector((-0.8, -3.2, 0.1)), ph+Vector((-0.6, -2.4, 0.05)), u); tgt = ph; lens = 34; fstop = 2.8
        elif tt < NEWS:  # crane over the lawns as green drains, then down to the noob
            u = ramp(tt, GREEN, NEWS); loc = push((-2, -13, 7.5), (0.5, -9.5, 3.0), u); tgt = Vector((1.5, 1.5-3*u, 1.2+0.4*u)); lens = 15
        elif tt < NONO:  # over the shoulder to the TV, slow push
            u = ramp(tt, NEWS, NONO); loc = push(npos+Vector((-1.3, -2.4, 2.5)), npos+Vector((-1.0, -1.6, 2.45)), u); tgt = Vector((0, 9.4, 2.1)); lens = 28
        elif tt < BANANA:  # snap to his face: no no no
            u = ramp(tt, NONO, BANANA); loc = push(nh+Vector((0.3, -2.8, 0.1)), nh+Vector((0.2, -1.9, 0.05)), u); tgt = nh; lens = 34; fstop = 2.8
        elif tt < YEL:  # the pro laughing
            loc = ph+Vector((-0.9, -2.9, 0.0)); tgt = ph+Vector((0, 0, -0.1)); lens = 32; fstop = 2.8
        elif tt < DRIP-0.3:  # tracking the run, wave glowing behind
            loc = Vector((npos.x-2.0, -8.4, 1.6)); tgt = Vector((npos.x-0.3, npos.y, 1.35)); lens = 24
        elif tt < CATCH:  # the pro's chain goes grey
            loc = ph+Vector((-0.4, -3.3, -0.25)); tgt = ph+Vector((0, 0, -0.35)); lens = 30
        elif tt < GLOW:  # caught: slow orbit around the grey noob
            u = ramp(tt, CATCH, GLOW); loc = orbit(npos, 3.6, 0, 40, 15, u, 1.6); tgt = npos+Vector((0, 0, 1.5)); lens = 24
        elif tt < BURST:  # extreme close: orange headphones glowing
            u = ramp(tt, GLOW, BURST); loc = push(nh+Vector((1.3, -1.6, 0.15)), nh+Vector((0.85, -1.05, 0.1)), u); tgt = nh+Vector((0.2, 0, 0)); lens = 40; fstop = 2.0
        elif tt < PINK:  # burst: crane pull-out with confetti
            u = ramp(tt, BURST, PINK); loc = push(npos+Vector((0.6, -3.4, 1.9)), npos+Vector((-2, -15, 8.5)), u); tgt = npos+Vector((0, 2*u, 1.4)); lens = 22
        elif tt < TMRW:  # pink pro two-shot
            u = ramp(tt, PINK, TMRW); loc = push(ph+Vector((-1.2, -5.0, -0.5)), ph+Vector((-0.8, -3.9, -0.45)), u); tgt = ph+Vector((0, 0, -0.55)); lens = 26
        else:  # slow ominous push on the pro: "tomorrow, grey" ... wait
            u = ramp(tt, TMRW, END-2.4); loc = push(ph+Vector((-0.5, -3.6, 0.2)), ph+Vector((-0.3, -1.9, 0.05)), u); tgt = ph; lens = 32; fstop = 2.8
        loc = loc+Vector((0.04*math.sin(t*1.3), 0.03*math.sin(t*1.7), 0.03*math.sin(t*1.1)))
        for t0, a0 in ((RED+1.0, .05), (BURST, .14), (CATCH, .08)):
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
