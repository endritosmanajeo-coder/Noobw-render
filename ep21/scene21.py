"""NOOB W 'In this town' Ep6 — The 3 AM knock.  python3 scene21.py stills t1,t2 | frames a b"""
import bpy, math, json, os, sys, random
from mathutils import Vector, Euler
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
from rbx import RChar, noob_full, cloth, dress, wood, HR, HH
from world import text3d
import env
TL = json.load(open(os.path.join(HERE, "timeline.json"))); AMP = json.load(open(os.path.join(HERE, "amp.json")))
L = {int(k): v for k, v in TL["lines"].items()}; D = {int(k): v for k, v in TL["dur"].items()}; EV = TL["ev"]; END = TL["end"]
HC = json.load(open(os.path.join(HERE, "hairs", "colors.json")))
FAR = Vector((0, 0, -900))
H = Vector((100.0, 0.0, 0.0))      # the house: hall + stairs + front door
B = Vector((200.0, 0.0, 0.0))      # the Noob's bedroom

def box(name, a, b, m, bevel=0.03, parent=None):
    a, b = Vector(a), Vector(b); return rbox(name, tuple(b-a), tuple((a+b)/2), m, bevel, parent)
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
def add_hair(ch, key):
    for o in [o for o in ch.head.children if any(k in o.name for k in ("hair", "tuft", "fringe"))]: o.hide_render = True
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(HERE, "hairs", key+".glb"))
    h = [o for o in bpy.data.objects if o not in before and o.type == "MESH"][0]
    mw = h.matrix_world.copy(); h.parent = None; h.matrix_world = mw
    bpy.context.view_layer.objects.active = h; h.select_set(True); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); h.select_set(False)
    m = bpy.data.materials.new("hair_"+key); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*[c**2.2 for c in HC[key]], 1); b.inputs["Roughness"].default_value = 0.32; b.inputs["Coat Weight"].default_value = 0.25; b.inputs["Coat Roughness"].default_value = 0.15
    h.data.materials.clear(); h.data.materials.append(m)
    for p in h.data.polygons: p.use_smooth = True
    h.parent = ch.head; h.location = (0, 0, 0); return h

def main():
    mode = ARGS[0]; sc = setup(50 if mode == "stills" else 100)
    sun = bpy.data.objects["sun"]; sun.data.energy = 0.15; sun.data.color = (0.5, 0.6, 1.0); sun.rotation_euler = (R(55), 0, R(150))
    # ---------------- WORLD: deep night with stars ----------------
    w = sc.world; nt = w.node_tree; nt.nodes.clear(); Nn = nt.nodes; Lk = nt.links.new
    out = Nn.new("ShaderNodeOutputWorld"); tc = Nn.new("ShaderNodeTexCoord"); sep = Nn.new("ShaderNodeSeparateXYZ"); Lk(tc.outputs["Generated"], sep.inputs[0])
    dr = Nn.new("ShaderNodeValToRGB"); dr.color_ramp.elements[0].color = (0.04, 0.06, 0.16, 1); dr.color_ramp.elements[1].color = (0.005, 0.008, 0.03, 1); dr.color_ramp.elements[0].position = 0.45; dr.color_ramp.elements[1].position = 0.85; Lk(sep.outputs["Z"], dr.inputs[0])
    vo = Nn.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 380; Lk(tc.outputs["Generated"], vo.inputs["Vector"])
    stv = Nn.new("ShaderNodeMapRange"); stv.clamp = True; Lk(vo.outputs["Distance"], stv.inputs[0]); stv.inputs[1].default_value = 0.07; stv.inputs[2].default_value = 0.0; stv.inputs[4].default_value = 4.0
    add = Nn.new("ShaderNodeMix"); add.data_type = "RGBA"; add.blend_type = "ADD"; add.inputs[0].default_value = 1.0; Lk(dr.outputs[0], add.inputs[6]); Lk(stv.outputs[0], add.inputs[7])
    bs = Nn.new("ShaderNodeBackground"); Lk(add.outputs[2], bs.inputs[0]); Lk(bs.outputs[0], out.inputs[0])
    WHITE = mat("white", (0.93, 0.93, 0.92), 0.5)
    GRASS = env.pbr("grass", "leafy_grass", (0.55, 0.9, 0.45), 0.35, bump=0.8); asph = env.pbr("asphalt", "asphalt_02", (0.75, 0.75, 0.78), 0.3); side = mat("sidewalk", (0.6, 0.6, 0.58), 0.8)
    # ================= SET A: the sleeping street =================
    box("grassfar", (-160, -90, -0.05), (160, 160, 0.0), GRASS, 0.0); box("road", (-160, -3.2, 0), (160, 3.2, 0.05), asph, 0.0)
    for x in range(-150, 150, 6): box("dash", (x, -0.12, 0.05), (x+3, 0.12, 0.06), WHITE, 0.0)
    for sy in (1, -1): box("walk", (-160, 3.2 if sy > 0 else -5.2, 0), (160, 5.2 if sy > 0 else -3.2, 0.18), side, 0.0)
    cols = [(0.9, 0.35, 0.3), (0.35, 0.55, 0.95), (0.98, 0.85, 0.45), (0.45, 0.75, 0.45), (0.95, 0.6, 0.4), (0.6, 0.5, 0.9), (0.9, 0.9, 0.85), (0.5, 0.8, 0.85)]
    roof1 = env.pbr("roofA", "clay_roof_tiles_02", (1, 1, 1), 0.6); roof2 = env.pbr("roofB", "grey_roof_tiles", (1, 1, 1), 0.6); DARKWIN = mat("darkwin", (0.03, 0.04, 0.07), 0.1)
    PORCH = emit_mat("porchm", (1.0, 0.75, 0.42), 0.0)
    def house(x, wall, roof, door, y0=10.0, hero=False):
        box("wall", (x-3.2, y0, 0), (x+3.2, y0+6, 7.6), wall, 0.05)
        for s in (-1, 1):
            r = rbox("roof", (7.4, 3.9, 0.35), (x, y0+3+s*1.55, 8.5), roof, 0.05); r.rotation_euler = (math.radians(-s*35), 0, 0)
        box("door", (x-0.6, y0-0.06, 0), (x+0.6, y0+0.02, 2.4), door, 0.03)
        for wx in (-2.0, 2.0):
            for wz in (2.1, 5.1): box("win", (wx+x-0.75, y0-0.05, wz), (wx+x+0.75, y0+0.02, wz+1.4), DARKWIN, 0.02)
        box("lawn", (x-4, 5.2, 0), (x+4, y0, 0.06), GRASS, 0.02)
        for k in range(9): box("fence", (x-4+k, 5.25, 0), (x-3.9+k, 5.35, 0.9), WHITE, 0.01)
        if hero: sph("porchbulb", (x+0.95, y0-0.12, 2.75), (0.1, 0.07, 0.13), PORCH, None, 12)
    for i, x in enumerate((-30, -20, -10, 0, 10, 20, 30)):
        wl = env.pbr(f"wall{i}", "painted_plaster_wall", tuple(0.3+0.6*v for v in cols[i]), 0.5); house(x, wl, roof1 if i % 2 else roof2, mat(f"door{i}", (0.3, 0.4, 0.9) if i % 2 else (0.55, 0.25, 0.15), 0.5), hero=(x == 0))
    for k, x in enumerate((-25, -15, -5.5, 5.5, 15, 25)): env.place("tree_small_02", (x, 7.4, 0.0), yaw=k*1.3, s=0.9+0.15*(k % 3))
    lamps = []
    for lx in (-14, -4, 8):
        cyl("lp", 0.08, 5.0, (lx, -4.7, 2.5), mat("lpm", (0.2, 0.2, 0.22), 0.4)); box("arm", (lx, -4.75, 4.9), (lx+1.0, -4.65, 5.0), mat("lpm2", (0.2, 0.2, 0.22), 0.4))
        bm_ = emit_mat("bulbm", (1, 0.82, 0.5), 6.0); sph("bulb", (lx+1.0, -4.7, 4.82), (0.22, 0.22, 0.12), bm_, None, 12)
        lamps.append((light("pl", "POINT", (1, 0.78, 0.5), 160, (lx+1.0, -4.7, 4.5), 0.4).data, bm_))
    PORCHL = light("porchl", "POINT", (1.0, 0.72, 0.4), 0, (0.95, 9.4, 2.6), 0.2)
    moon = sph("moon", (-40, 140, 60), (5, 5, 5), emit_mat("moonm", (0.95, 0.95, 1.0), 5.0), None, 32)
    # ================= SET B: the Noob's bedroom =================
    O = B; floor = env.pbr("floorw", "wood_planks_grey", (0.8, 0.66, 0.5), 0.6); wallb = env.pbr("bwall", "painted_plaster_wall", (0.45, 0.52, 0.85), 0.5)
    box("bfloor", O+Vector((-3, -3, -0.1)), O+Vector((3, 3, 0)), floor, 0.0); box("bback", O+Vector((-3, 3, 0)), O+Vector((3, 3.2, 3.6)), wallb, 0.0)
    box("bleft", O+Vector((-3.2, -3, 0)), O+Vector((-3, 3.2, 3.6)), wallb, 0.0); box("bright", O+Vector((3, -3, 0)), O+Vector((3.2, 3.2, 3.6)), wallb, 0.0); box("bceil", O+Vector((-3.2, -3, 3.6)), O+Vector((3.2, 3.2, 3.8)), WHITE, 0.0)
    bw = wood("bedw"); quilt = cloth("quilt", (0.1, 0.35, 0.8), "knit", 0.8); sheet = mat("sheet", (0.95, 0.95, 0.97), 0.7)
    BP = O+Vector((-0.8, 1.2, 0))
    box("bframe", BP+Vector((-0.85, -1.6, 0)), BP+Vector((0.85, 1.6, 0.45)), bw, 0.04); box("bhead", BP+Vector((-0.9, 1.6, 0)), BP+Vector((0.9, 1.78, 1.3)), bw, 0.06)
    box("bmatt", BP+Vector((-0.8, -1.55, 0.45)), BP+Vector((0.8, 1.55, 0.7)), sheet, 0.08); box("bpil", BP+Vector((-0.55, 0.85, 0.68)), BP+Vector((0.55, 1.5, 0.76)), sheet, 0.04)
    BLANK = box("blanket", BP+Vector((-0.86, -1.62, 0.55)), BP+Vector((0.86, 0.62, 0.72+0.55*0.72)), quilt, 0.1)
    NS = BP+Vector((1.35, 1.2, 0)); box("nstand", NS+Vector((-0.35, -0.3, 0)), NS+Vector((0.35, 0.3, 0.7)), wood("nsw"), 0.03)
    CLK = box("clock", NS+Vector((-0.22, -0.12, 0.7)), NS+Vector((0.22, 0.1, 0.92)), mat("clockb", (0.05, 0.05, 0.06), 0.4), 0.03)
    CLKT = text3d("2:59", NS+Vector((0, -0.125, 0.81)), 0.16, emit_mat("clockt", (1.0, 0.15, 0.1), 8.0)); CLKT.data.extrude = 0.002
    CLKL = light("clockl", "POINT", (1.0, 0.2, 0.15), 3, NS+Vector((0, -0.4, 0.85)), 0.05)
    LAMPM = emit_mat("lampm", (1.0, 0.72, 0.4), 2.0); LAMPB = sph("lampb", NS+Vector((0.2, 0.15, 0.95)), (0.12, 0.12, 0.15), LAMPM, None, 16); LAMPL = light("lampl", "POINT", (1.0, 0.68, 0.38), 40, NS+Vector((0.2, 0.0, 1.2)), 0.2)
    def winbd(im, d, F):
        import random as r0; rr = r0.Random(5); d.rectangle((0, 0, 600, 600), fill=(10, 16, 40))
        for k in range(120): x, y = rr.randint(0, 600), rr.randint(0, 350); d.ellipse((x, y, x+3, y+3), fill=(210, 220, 255))
        d.ellipse((380, 60, 470, 150), fill=(235, 238, 255))
        for k in range(7): x0 = k*90-20; h = rr.randint(150, 240); d.rectangle((x0, 600-h, x0+76, 600), fill=(24, 28, 50)); d.polygon([(x0-8, 600-h), (x0+38, 600-h-44), (x0+84, 600-h)], fill=(32, 26, 44))
    from PIL import Image as _I
    def plane_img(name, path, w_, h_, loc, rot, emit=0.0):
        bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.name = name; o.scale = (w_, h_, 1)
        m = bpy.data.materials.new(name+"m"); m.use_nodes = True; nt_ = m.node_tree; b = nt_.nodes["Principled BSDF"]
        t = nt_.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(path); nt_.links.new(t.outputs["Color"], b.inputs["Base Color"])
        if emit: nt_.links.new(t.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
        o.data.materials.append(m); return o
    from PIL import Image, ImageDraw
    def tex(path, size, draw): im = Image.new("RGB", size, (0, 0, 0)); draw(im, ImageDraw.Draw(im), None); im.save(path); return path
    WX = O+Vector((1.4, 3.0, 2.0))
    box("bwl", O+Vector((-3, 3.0, 0)), WX+Vector((-0.75, 0.2, 1.6)), wallb, 0.0); bpy.data.objects["bback"].hide_render = True
    box("bwr", WX+Vector((0.75, 0.0, -2.0)), O+Vector((3, 3.2, 3.6)), wallb, 0.0); box("bwb", WX+Vector((-0.75, 0, -2.0)), WX+Vector((0.75, 0.2, -0.75)), wallb, 0.0); box("bwt", WX+Vector((-0.75, 0, 0.75)), WX+Vector((0.75, 0.2, 1.6)), wallb, 0.0)
    plane_img("bbd", tex(os.path.join(HERE, "winbd.png"), (600, 600), winbd), 3.0, 3.0, WX+Vector((0, 1.5, 0)), (R(90), 0, 0), 0.9)
    for k in (-1, 1): box("wfr", WX+Vector((k*0.75-0.05, -0.05, -0.75)), WX+Vector((k*0.75+0.05, 0.2, 0.75)), WHITE, 0.01)
    box("wfm", WX+Vector((-0.03, -0.03, -0.75)), WX+Vector((0.03, 0.2, 0.75)), WHITE, 0.01); box("wft", WX+Vector((-0.8, -0.05, 0.72)), WX+Vector((0.8, 0.2, 0.8)), WHITE, 0.01); box("wfb", WX+Vector((-0.85, -0.12, -0.8)), WX+Vector((0.85, 0.2, -0.72)), WHITE, 0.01)
    BMOON = light("bmoon", "AREA", (0.5, 0.65, 1.0), 90, WX+Vector((0, 0.5, 0.2)), 1.4); BMOON.rotation_euler = (R(-65), 0, 0)
    box("bdoor", O+Vector((2.0, -3.05, 0)), O+Vector((2.95, -2.95, 2.2)), wood("bdoorw"), 0.03)
    # ================= SET C: the hall — front door, stairs, landing =================
    O2 = H; hfloor = env.pbr("hfloor", "wood_planks_grey", (0.75, 0.6, 0.45), 0.6); hwall = env.pbr("hwall", "painted_plaster_wall", (0.72, 0.68, 0.6), 0.5)
    box("hf", O2+Vector((-3, -5, -0.1)), O2+Vector((4, 6, 0)), hfloor, 0.0); box("hfo", O2+Vector((-6, -12, -0.1)), O2+Vector((7, -5.2, 0.0)), mat("porchfl", (0.35, 0.32, 0.3), 0.8), 0.0)
    box("hl", O2+Vector((-3.2, -5, 0)), O2+Vector((-3, 6, 6.4)), hwall, 0.0); box("hr", O2+Vector((4, -5, 0)), O2+Vector((4.2, 6, 6.4)), hwall, 0.0); box("hb", O2+Vector((-3.2, 6, 0)), O2+Vector((4.2, 6.2, 6.4)), hwall, 0.0)
    box("hc", O2+Vector((-3.2, -5.2, 6.4)), O2+Vector((4.2, 6.2, 6.6)), WHITE, 0.0); box("hupfl", O2+Vector((-3, 2.0, 3.1)), O2+Vector((4, 6, 3.3)), hfloor, 0.0)
    # front wall with door opening (x in [-0.55, 0.55], z < 2.3)
    FW = -5.0
    box("fwl", O2+Vector((-3.2, FW-0.2, 0)), O2+Vector((-0.6, FW, 6.4)), hwall, 0.0); box("fwr", O2+Vector((0.6, FW-0.2, 0)), O2+Vector((4.2, FW, 6.4)), hwall, 0.0); box("fwt", O2+Vector((-0.6, FW-0.2, 2.35)), O2+Vector((0.6, FW, 6.4)), hwall, 0.0)
    trim = mat("trim", (0.92, 0.9, 0.86), 0.4)
    for x in (-0.65, 0.6): box("dtrim", O2+Vector((x, FW+0.0, 0)), O2+Vector((x+0.05, FW+0.06, 2.4)), trim, 0.01)
    box("dtrimt", O2+Vector((-0.65, FW, 2.35)), O2+Vector((0.65, FW+0.06, 2.45)), trim, 0.01)
    DOOR = empty("door", O2+Vector((-0.55, FW-0.1, 0)))     # hinge on the left
    dm = mat("doorm", (0.45, 0.16, 0.1), 0.45); box("doorp", (0, -0.05, 0.02), (1.1, 0.05, 2.3), dm, 0.02, DOOR)
    for z0 in (0.3, 1.25): box("panel", (0.15, -0.08, z0), (0.95, -0.05, z0+0.8), mat("doorp2", (0.38, 0.13, 0.08), 0.5), 0.02, DOOR)
    cyl("knob", 0.05, 0.12, (0.95, 0.06, 1.05), mat("brass", (0.85, 0.65, 0.25), 0.25), rot=(R(90), 0, 0), v=16, parent=DOOR)
    cyl("peep", 0.025, 0.12, (0.55, 0.0, 1.55), mat("peepm", (0.75, 0.6, 0.3), 0.2), rot=(R(90), 0, 0), v=12, parent=DOOR)
    DOORLINE = emit_mat("doorline", (1.0, 0.75, 0.42), 0.0); box("gap", O2+Vector((-0.5, FW-0.05, 0.0)), O2+Vector((0.5, FW+0.02, 0.025)), DOORLINE, 0.0)
    # stairs on the right wall, going up toward +y to the landing at z=3.2
    stw = wood("stairw")
    for k in range(14):
        y0 = -2.2+k*0.3; z0 = k*0.229; box("step", O2+Vector((2.5, y0, 0)), O2+Vector((4, y0+0.3, z0+0.229)), stw, 0.01)
    for k in range(8): box("bal", O2+Vector((2.45, -2.0+k*0.56, 0.229*(k*1.87)+0.1)), O2+Vector((2.52, -1.95+k*0.56, 0.229*(k*1.87)+1.0)), trim, 0.005)
    rail = box("rail", O2+Vector((2.42, -2.2, 0.9)), O2+Vector((2.55, 2.0, 1.0)), stw, 0.02); rail.rotation_euler = (math.atan2(3.2, 4.2), 0, 0); rail.location = O2+Vector((2.48, -0.1, 2.5))
    for k in range(10): box("lbal", O2+Vector((-3+k*0.55, 1.95, 3.3)), O2+Vector((-2.95+k*0.55, 2.0, 4.2)), trim, 0.005)
    box("lrail", O2+Vector((-3, 1.92, 4.2)), O2+Vector((2.5, 2.05, 4.28)), stw, 0.01)
    # hall props: a little table, picture frames, a coat rack, a small window
    box("htable", O2+Vector((-2.9, -2.0, 0)), O2+Vector((-2.3, -0.8, 0.85)), wood("htw"), 0.03)
    HL = emit_mat("hlampm", (1.0, 0.7, 0.4), 0.0); sph("hlamp", O2+Vector((-2.6, -1.4, 1.1)), (0.14, 0.14, 0.18), HL, None, 16)
    for k, (y, c) in enumerate(((0.5, (0.8, 0.5, 0.4)), (2.2, (0.4, 0.6, 0.8)))):
        box("frame", O2+Vector((-2.99, y-0.35, 1.5)), O2+Vector((-2.95, y+0.35, 2.2)), mat(f"pic{k}", c, 0.5), 0.02)
    MOONH = light("moonh", "AREA", (0.45, 0.6, 1.0), 0, O2+Vector((3.0, 5.6, 5.0)), 1.6); MOONH.rotation_euler = (R(50), 0, R(160))
    HALL = light("hall", "POINT", (1.0, 0.7, 0.42), 0, O2+Vector((-2.4, -1.4, 1.6)), 0.3)
    OUTL = light("outl", "POINT", (1.0, 0.7, 0.4), 0, O2+Vector((0.9, FW-1.6, 2.6)), 0.3)
    OPENL = light("openl", "AREA", (0.6, 0.75, 1.0), 0, O2+Vector((0, FW-1.5, 1.8)), 1.5); OPENL.rotation_euler = (R(-90), 0, 0)
    UNDER = light("under", "POINT", (0.55, 0.7, 1.0), 0, FAR, 0.15)   # cold light from below on the mom's face
    FILL = light("fill", "AREA", (0.75, 0.8, 1.0), 0, (0, 0, 0), 1.2)
    # ================= CAST =================
    KID = noob_full("kid"); KID.root.scale = (0.72, 0.72, 0.72)
    for o in KID.torso.children:
        if o.type == "FONT": o.data.body = "M"     # ours is the copy — the W is upside down, all episode long
    TWIN = noob_full("twin"); TWIN.root.scale = (0.72, 0.72, 0.72)
    MOM = RChar("mom", (0.86, 0.64, 0.47), (0.55, 0.75, 0.95), (0.85, 0.85, 0.9), "npc"); dress(MOM, cloth("momr", (0.55, 0.75, 0.95), "knit", 0.8), cloth("momp", (0.85, 0.85, 0.9), "knit", 0.8)); add_hair(MOM, "long")
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24
    def walk(ph, amp=28): s_ = math.sin(ph); return (amp*s_, 0, -6), (-amp*s_, 0, 6), -amp*1.1*s_, amp*1.1*s_
    def push(a, b, u): return Vector(a).lerp(Vector(b), ease(u))
    def mouth(ch, who, t):
        f = min(int(t*FPS), len(AMP[who])-1); ch.mouth(AMP[who][f], (t % 3.7) < 0.09)
    def yaw_to(a, b): v = Vector(tuple(b)[:2])-Vector(tuple(a)[:2]); return math.degrees(math.atan2(v.x, -v.y))
    def orbit(c, r, a0, a1, u, z, tz=None):  # camera on a circle around c (angle in degrees, 0 = in front / -y)
        a = R(lerp(a0, a1, ease(u))); return c+Vector((r*math.sin(a), -r*math.cos(a), z)), c+Vector((0, 0, tz if tz is not None else z))
    def stair_pos(u):  # u 0 = top landing, 1 = bottom of the stairs, then toward the door
        top = O2+Vector((3.25, 2.6, 3.2)); bot = O2+Vector((3.25, -2.4, 0.0))
        return top.lerp(bot, u)
    DOORP = O2+Vector((0.0, FW+0.75, 0.0))   # where the Noob stands at the door
    MOMP = O2+Vector((-0.6, FW+2.6, 0.0))    # where the "mom" appears behind him
    TWINP = O2+Vector((0.0, FW-1.3, 0.0))    # on the porch

    def frame(t):
        e = EV
        for ch in (KID, TWIN, MOM): ch.root.location = FAR
        KID.root.scale = (0.72, 0.72, 0.72); DOOR.rotation_euler = (0, 0, 0)
        for o in (MOONH, HALL, OUTL, OPENL, UNDER, PORCHL): o.data.energy = 0
        estr(PORCH, 0.0); estr(HL, 0.0); estr(DOORLINE, 0.0); FILL.data.energy = 0
        for l_, m_ in lamps: l_.energy = 160; estr(m_, 6.0)
        HALL.data.energy = 30; estr(HL, 1.5)
        CLKT.data.body = "3:00" if t >= e["knock"]-0.05 else "2:59"
        fstop = 0; fill = 0.0; shake = 0.02; lens = 30
        knocking = any(e["knock"] <= t < e["knock"]+0.12+k*0.0 for k in range(1))
        if t < e["tuck"]:  # ---- S1: the sleeping street, push toward the one house with the porch light
            estr(PORCH, 6.0); PORCHL.data.energy = 120
            u = ramp(t, 0, e["tuck"]); loc = push((7, -10, 6.5), (1.5, 1.0, 2.2), u); tgt = push((0, 10, 4.5), (0.0, 9.8, 1.8), u); lens = lerp(18, 26, u)
        elif t < e["knock"]+0.6:  # ---- S2: bedroom — mom tucks him in; then 2:59 -> 3:00
            fill = 0.9
            lp = BP+Vector((0, 1.25-2.65*0.72, 0.7+0.25*0.72)); KID.pose(tuple(lp), 0, armL=(0, 0, -4), armR=(0, 0, 4), lean=-90)
            KID.set_expr("tender" if t < e["sleep"] else ("sleep" if t < e["knock"] else "shock")); mouth(KID, "kid", t)
            if t < e["sleep"]:
                mp = BP+Vector((1.05, 0.25, 0)); MOM.pose(tuple(mp), 90, armL=(-55, 0, 8), armR=(-35+15*math.sin(t*2), 0, -8), head=(12, 0, 0)); MOM.set_expr("tender"); mouth(MOM, "mom", t)
                u = ramp(t, e["tuck"], e["sleep"]); loc = push(BP+Vector((3.5, -2.3, 2.3)), BP+Vector((3.1, -2.0, 2.2)), u); tgt = BP+Vector((0.6, 0.7, 1.15)); lens = 22
            elif t < e["knock"]-0.3:  # the room, quiet; slow creep in to the clock 2:59
                u = ramp(t, e["sleep"], e["knock"]-0.3); loc = push(NS+Vector((-0.6, -1.6, 1.4)), NS+Vector((-0.25, -0.75, 0.95)), u); tgt = NS+Vector((0, 0, 0.82)); lens = 34; fstop = 2.0
            else:  # KNOCK. his eyes snap open
                hp = BP+Vector((0, 0.95, 0.9)); u = ramp(t, e["knock"]-0.3, e["knock"]+0.6); loc = push(hp+Vector((0.25, -0.5, 1.3)), hp+Vector((0.12, -0.3, 0.75)), u); tgt = hp; lens = 30; fstop = 2.8; shake = 0.05
        elif t < L[3]-0.3:  # ---- S3: down the stairs, step by step (we see him from behind, then from the front)
            estr(DOORLINE, 4.0); MOONH.data.energy = 220; fill = 0.7
            u = ramp(t, e["knock"]+0.6, L[3]-0.8); p = stair_pos(u) if u < 1 else stair_pos(1).lerp(DOORP, ramp(t, L[3]-0.8, L[3]-0.3))
            aL, aR, l1, l2 = walk(t*5, 16); KID.pose(tuple(p), 0, aL, aR, legL=l1, legR=l2, head=(10, 0, 0)); KID.set_expr("scared"); KID.mouth(0)
            if u < 0.5: loc = p+Vector((0.4, 2.2, 2.1)); tgt = p+Vector((0, -1.5, 0.8)); lens = 22   # behind & above him, looking down the dark stairs at the door
            else: loc = push(O2+Vector((2.4, -4.6, 1.5)), O2+Vector((2.7, -4.4, 1.8)), ramp(t, e["knock"]+0.6+(L[3]-1.4-e["knock"])*0.5, L[3]-0.3)); tgt = p+Vector((0, 0, 1.4)); lens = 26
        elif t < e["peep"]:  # ---- S4: at the door. "let me in" / "who's there?" / "it's me. it's you!"
            estr(DOORLINE, 4.0); MOONH.data.energy = 220; fill = 1.0
            KID.pose(tuple(DOORP), 8*math.sin(t*0.7), armL=(-12, 0, -6), armR=(-35, 0, 6) if t < L[4] else (-70, 0, 10), head=(0, 0, 0)); KID.set_expr("scared"); mouth(KID, "kid", t)
            if t < L[4]-0.3:  # his face, the door behind... the voice comes through it
                u = ramp(t, L[3]-0.3, L[4]-0.3); loc, tgt = orbit(DOORP, 1.45, 82, 66, u, 1.6, 1.55); lens = 26; fstop = 2.8; shake = 0.04
            elif t < L[5]-0.3:  # over his shoulder at the door — "Who's there?"
                u = ramp(t, L[4]-0.3, L[5]-0.3); loc = push(DOORP+Vector((0.7, 1.9, 1.85)), DOORP+Vector((0.55, 1.5, 1.8)), u); tgt = DOORP+Vector((0, -0.75, 1.35)); lens = 26
            else:  # he leans to the peephole
                u = ramp(t, L[5]-0.3, e["peep"]); loc, tgt = orbit(DOORP+Vector((0, -0.3, 0)), 2.1, 100, 80, u, 1.65, 1.5); lens = 26; fstop = 2.8; shake = 0.04
                KID.pose(tuple(DOORP+Vector((0, -0.2*ease(u), 0))), 0, armL=(-12, 0, -6), armR=(-45, 0, 10), lean=12*ease(u)); KID.set_expr("shock")
        elif t < L[6]-0.2:  # ---- S5: PEEPHOLE POV — it's him. crying, outside, in the porch light
            estr(PORCH, 6.0); OUTL.data.energy = 260
            TWIN.pose(tuple(TWINP), 180, armL=(-60, 0, 10), armR=(-20, 0, -6), head=(-4, 0, 0)); TWIN.set_expr("cry"); TWIN.mouth(0.3*abs(math.sin(t*9)), False)
            u = ramp(t, e["peep"], L[6]-0.2); loc = O2+Vector((0.0, FW-0.22, 1.12)); tgt = TWINP+Vector((0, 0, 1.25+0.05*math.sin(t))); lens = 13; shake = 0.03
            cam.data.type = "PANO"
        elif t < e["turn"]:  # ---- S6: mom's voice from upstairs — he looks up the dark stairs
            estr(DOORLINE, 4.0); MOONH.data.energy = 220; fill = 0.8
            KID.pose(tuple(DOORP), lerp(0, 150, ease(ramp(t, L[6], L[6]+0.8))), armL=(-12, 0, -6), armR=(-12, 0, 6), head=(25, 0, 0)); KID.set_expr("scared"); KID.mouth(0)
            u = ramp(t, L[6]-0.2, e["turn"]); loc = push(DOORP+Vector((-1.7, -0.3, 1.0)), DOORP+Vector((-1.6, -0.15, 1.2)), u); tgt = O2+Vector((2.5, 3.4, 3.6)); lens = 18; shake = 0.03; fill = 1.0
        elif t < L[8]-0.3:  # ---- S7: he turns — "mom" is right behind him, in the hall, smiling. too still.
            estr(DOORLINE, 4.0); MOONH.data.energy = 220; UNDER.location = MOMP+Vector((0.1, -0.6, 0.15)); UNDER.data.energy = 90
            tr = ease(ramp(t, e["turn"], e["turn"]+0.4)); KID.pose(tuple(DOORP), lerp(150, yaw_to(DOORP, MOMP) % 360, tr), armL=(-12, 0, -6), armR=(-12, 0, 6), head=(5, 0, 0)); KID.set_expr("shock"); KID.mouth(0)
            MOM.pose(tuple(MOMP), yaw_to(MOMP, DOORP), armL=(-5, 0, -4), armR=(-5, 0, 4), head=(0, 0, 4*math.sin(t*0.6))); MOM.set_expr("creepy"); mouth(MOM, "mom", t)
            if t < e["turn"]+0.45:  # whip pan with him
                u = ramp(t, e["turn"], e["turn"]+0.45); loc = DOORP+Vector((1.35, -0.6, 1.6)); fill = 1.0; tgt = (DOORP+Vector((0, -1, 1.5))).lerp(MOMP+Vector((0, 0, 2.2)), ease(u)); lens = 22; shake = 0.06
            else:  # slow push into her smile
                u = ramp(t, e["turn"]+0.45, L[8]-0.3); loc = push(MOMP+Vector((0.9, -1.6, 1.7)), MOMP+Vector((0.4, -1.15, 2.0)), u); tgt = MOMP+Vector((0, 0, 2.25)); lens = 30; fstop = 2.4; fill = 0.25; UNDER.data.energy = 45
        elif t < e["open"]:  # ---- S8: the twin screams through the door; he looks between them; "Okay..."
            estr(DOORLINE, 5.0); MOONH.data.energy = 220; UNDER.location = MOMP+Vector((0.1, -0.6, 0.15)); UNDER.data.energy = 60; fill = 0.8
            MOM.pose(tuple(MOMP), yaw_to(MOMP, DOORP), armL=(-5, 0, -4), armR=(-5, 0, 4)); MOM.set_expr("creepy"); MOM.mouth(0)
            look = (95+95*math.sin(t*2.2)) if t < L[9]-0.2 else 0; KID.pose(tuple(DOORP), look, armL=(-12, 0, -6), armR=(-70 if t > L[9] else -20, 0, 10), head=(0, 0, 0)); KID.set_expr("cry" if t < L[9] else "scared"); mouth(KID, "kid", t)
            u = ramp(t, L[8]-0.3, e["open"]); loc, tgt = orbit(DOORP+Vector((0, 0.6, 0)), 1.9, 70, 105, u, 1.6, 1.45); lens = 20; shake = 0.04
        elif t < e["hug"]:  # ---- S9: he opens the door — cold light floods in; the twin is there
            OPENL.data.energy = 600; estr(PORCH, 6.0); OUTL.data.energy = 140; fill = 0.7
            op = ease(ramp(t, e["open"], e["open"]+1.0)); DOOR.rotation_euler = (0, 0, R(-95*op))
            KID.pose(tuple(DOORP+Vector((-0.55, 0.2, 0))), lerp(0, 180, ease(ramp(t, e["open"]+1.0, e["hug"]))), armL=(-12, 0, -6), armR=(-60+40*op, 0, 10)); KID.set_expr("scared"); KID.mouth(0)
            TWIN.pose(tuple(TWINP.lerp(DOORP+Vector((0.55, 0.2, 0)), ease(ramp(t, e["open"]+0.6, e["hug"])))), 180, *walk(t*7, 22)[:2], legL=walk(t*7, 22)[2], legR=walk(t*7, 22)[3]); TWIN.set_expr("cry"); TWIN.mouth(0)
            loc = push(O2+Vector((1.9, -1.4, 1.5)), O2+Vector((1.5, -2.2, 1.4)), ramp(t, e["open"], e["hug"])); tgt = O2+Vector((0, FW+0.3, 1.2)); lens = 20
        elif t < L[11]-0.3:  # ---- S10: the hug. reveal: HIS shirt says W ... and OURS says M. the hall behind is empty.
            OPENL.data.energy = 500; estr(PORCH, 6.0); OUTL.data.energy = 140; DOOR.rotation_euler = (0, 0, R(-95)); fill = 0.8
            kp = DOORP+Vector((-0.55, 0.2, 0)); tp = DOORP+Vector((0.55, 0.2, 0))
            KID.pose(tuple(kp), 180, armL=(-12, 0, -6), armR=(-12, 0, 6), head=(-5, 0, 0)); KID.set_expr("neutral"); KID.mouth(0)
            TWIN.pose(tuple(tp), 180+15*math.sin(t*0.8), armL=(-15, 0, -6), armR=(-40, 0, 6), head=(-4, 0, 0)); TWIN.set_expr("sad"); TWIN.mouth(0)
            if t < e["reveal"]:  # slow orbit to the twin's chest: W
                u = ramp(t, e["hug"], e["reveal"]); loc = push(tp+Vector((0.3, 2.2, 1.3)), tp+Vector((0.15, 1.5, 1.2)), u); tgt = tp+Vector((0, 0, 1.1)); lens = 28; fstop = 2.8
            else:  # then around to OUR Noob: M. he lifts his eyes to the lens
                u = ramp(t, e["reveal"], L[11]-0.3); loc = push(kp+Vector((0.5, 1.9, 1.2)), kp+Vector((0.05, 1.0, 1.4)), u); tgt = kp+Vector((0, 0, lerp(1.05, 1.6, ease(ramp(u, 0.45, 1))))); lens = 30; fstop = 2.8
                KID.pose(tuple(kp), 180, armL=(-12, 0, -6), armR=(-12, 0, 6), head=(-5+15*ease(ramp(u, 0.5, 1)), 0, 0)); KID.set_expr("smug" if u > 0.7 else "neutral")
        else:  # ---- S11: "Your turn to knock." — straight into the lens
            OPENL.data.energy = 400; DOOR.rotation_euler = (0, 0, R(-95)); fill = 0.6
            kp = DOORP+Vector((-0.55, 0.2, 0)); KID.pose(tuple(kp), 180, armL=(-12, 0, -6), armR=(-12, 0, 6), head=(5, 0, 0)); KID.set_expr("smug"); mouth(KID, "kid", t)
            u = ramp(t, L[11]-0.3, END); loc = push(kp+Vector((0, 1.1, 1.62)), kp+Vector((0, 0.62, 1.6)), u); tgt = kp+Vector((0, 0, 1.6)); lens = 32; shake = 0.01
        if mode != "pano_keep" and not (e["peep"] <= t < L[6]-0.2): cam.data.type = "PERSP"
        if cam.data.type == "PANO":
            cam.data.panorama_type = "FISHEYE_EQUISOLID"; cam.data.fisheye_lens = 7.0; cam.data.fisheye_fov = R(170)
        loc = Vector(loc)+Vector((shake*math.sin(t*1.9)+0.5*shake*math.sin(t*5.3), shake*math.sin(t*1.7), shake*math.sin(t*2.3)+0.4*shake*math.sin(t*6.1)))
        cam.location = loc; cam.rotation_euler = (Vector(tgt)-loc).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = lens; cam.data.clip_end = 600
        cam.data.dof.use_dof = fstop > 0; cam.data.dof.focus_distance = (Vector(tgt)-loc).length; cam.data.dof.aperture_fstop = fstop or 8
        FILL.location = loc+(Vector(tgt)-loc).normalized()*0.6+Vector((0, 0, 0.4)); FILL.rotation_euler = cam.rotation_euler; FILL.data.energy = 18*fill
    if mode == "stills":
        os.makedirs(os.path.join(HERE, "st"), exist_ok=True)
        for t in [float(x) for x in ARGS[1].split(",")]:
            frame(t); sc.render.filepath = os.path.join(HERE, "st", f"t{t:05.2f}.png"); bpy.ops.render.render(write_still=True)
    else:
        a, b = int(ARGS[1]), int(ARGS[2]); FR = os.environ.get("OUT", os.path.join(HERE, "fr")); os.makedirs(FR, exist_ok=True)
        for fr in range(a, b):
            out_ = os.path.join(FR, f"{fr:04d}.png")
            if os.path.exists(out_) and not os.environ.get("FORCE"): continue
            frame(fr/FPS); sc.render.filepath = out_; bpy.ops.render.render(write_still=True)
main()
