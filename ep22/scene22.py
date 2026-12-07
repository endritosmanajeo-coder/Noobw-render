"""NOOB W 'In this town' Ep6 (kit style) — The copies.  blender -b -P scene22.py -- stills t1,t2 | frames a b | gates"""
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
H = Vector((100.0, 0.0, 0.0))      # hall interior
B = Vector((200.0, 0.0, 0.0))      # bedroom
K = Vector((300.0, 0.0, 0.0))      # Maya's kitchen
END = 69.0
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
    # ---------------- WORLDS: night with stars / bright day ----------------
    night = sc.world; nt = night.node_tree; nt.nodes.clear(); Nn = nt.nodes; Lk = nt.links.new
    out = Nn.new("ShaderNodeOutputWorld"); tc = Nn.new("ShaderNodeTexCoord"); sep = Nn.new("ShaderNodeSeparateXYZ"); Lk(tc.outputs["Generated"], sep.inputs[0])
    dr = Nn.new("ShaderNodeValToRGB"); dr.color_ramp.elements[0].color = (0.04, 0.06, 0.16, 1); dr.color_ramp.elements[1].color = (0.005, 0.008, 0.03, 1); dr.color_ramp.elements[0].position = 0.45; dr.color_ramp.elements[1].position = 0.85; Lk(sep.outputs["Z"], dr.inputs[0])
    vo = Nn.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 380; Lk(tc.outputs["Generated"], vo.inputs["Vector"])
    stv = Nn.new("ShaderNodeMapRange"); stv.clamp = True; Lk(vo.outputs["Distance"], stv.inputs[0]); stv.inputs[1].default_value = 0.07; stv.inputs[2].default_value = 0.0; stv.inputs[4].default_value = 4.0
    add = Nn.new("ShaderNodeMix"); add.data_type = "RGBA"; add.blend_type = "ADD"; add.inputs[0].default_value = 1.0; Lk(dr.outputs[0], add.inputs[6]); Lk(stv.outputs[0], add.inputs[7])
    bs = Nn.new("ShaderNodeBackground"); Lk(add.outputs[2], bs.inputs[0]); Lk(bs.outputs[0], out.inputs[0])
    day = bpy.data.worlds.new("day"); day.use_nodes = True; nt2 = day.node_tree; nt2.nodes.clear(); N2 = nt2.nodes; L2 = nt2.links.new
    o2 = N2.new("ShaderNodeOutputWorld"); tc2 = N2.new("ShaderNodeTexCoord"); sp2 = N2.new("ShaderNodeSeparateXYZ"); L2(tc2.outputs["Generated"], sp2.inputs[0])
    dr2 = N2.new("ShaderNodeValToRGB"); dr2.color_ramp.elements[0].color = (0.75, 0.88, 1.0, 1); dr2.color_ramp.elements[1].color = (0.2, 0.45, 0.95, 1); dr2.color_ramp.elements[0].position = 0.5; dr2.color_ramp.elements[1].position = 0.9; L2(sp2.outputs["Z"], dr2.inputs[0])
    bs2 = N2.new("ShaderNodeBackground"); bs2.inputs["Strength"].default_value = 0.9; L2(dr2.outputs[0], bs2.inputs[0]); L2(bs2.outputs[0], o2.inputs[0])
    WHITE = mat("white", (0.93, 0.93, 0.92), 0.5)
    GRASS = env.pbr("grass", "leafy_grass", (0.55, 0.9, 0.45), 0.35, bump=0.8); asph = env.pbr("asphalt", "asphalt_02", (0.75, 0.75, 0.78), 0.3); side = mat("sidewalk", (0.6, 0.6, 0.58), 0.8)
    # ================= SET A: the street (night and day) =================
    box("grassfar", (-160, -90, -0.05), (160, 160, 0.0), GRASS, 0.0, solid=False); box("road", (-160, -3.2, 0), (160, 3.2, 0.05), asph, 0.0, solid=False)
    for x in range(-150, 150, 6): box("dash", (x, -0.12, 0.05), (x+3, 0.12, 0.06), WHITE, 0.0, solid=False)
    for sy in (1, -1): box("walk", (-160, 3.2 if sy > 0 else -5.2, 0), (160, 5.2 if sy > 0 else -3.2, 0.18), side, 0.0, solid=False)
    cols = [(0.9, 0.35, 0.3), (0.35, 0.55, 0.95), (0.98, 0.85, 0.45), (0.45, 0.75, 0.45), (0.95, 0.6, 0.4), (0.6, 0.5, 0.9), (0.9, 0.9, 0.85), (0.5, 0.8, 0.85)]
    roof1 = env.pbr("roofA", "clay_roof_tiles_02", (1, 1, 1), 0.6); roof2 = env.pbr("roofB", "grey_roof_tiles", (1, 1, 1), 0.6); DARKWIN = mat("darkwin", (0.03, 0.04, 0.07), 0.1)
    PORCH = emit_mat("porchm", (1.0, 0.75, 0.42), 0.0)
    def house(x, wall, roof, door, y0=10.0, hero=False):
        box("wall", (x-3.2, y0, 0), (x+3.2, y0+6, 7.6), wall, 0.05)
        for s in (-1, 1):
            r = rbox("roof", (7.4, 3.9, 0.35), (x, y0+3+s*1.55, 8.5), roof, 0.05); r.rotation_euler = (math.radians(-s*35), 0, 0)
        box("door", (x-0.6, y0-0.06, 0), (x+0.6, y0+0.02, 2.4), door, 0.03)
        box("step", (x-1.0, y0-0.9, 0), (x+1.0, y0, 0.2), side, 0.02, solid=False)
        for wx in (-2.0, 2.0):
            for wz in (2.1, 5.1): box("win", (wx+x-0.75, y0-0.05, wz), (wx+x+0.75, y0+0.02, wz+1.4), DARKWIN, 0.02)
        box("lawn", (x-4, 5.2, 0), (x+4, y0, 0.06), GRASS, 0.02, solid=False)
        for k in range(9): box("fence", (x-4+k, 5.25, 0), (x-3.9+k, 5.35, 0.9), WHITE, 0.01, solid=False)
        sph("porchbulb", (x+0.95, y0-0.12, 2.75), (0.1, 0.07, 0.13), PORCH if hero else mat("bulboff", (0.9, 0.9, 0.85), 0.3), None, 12)
    for i, x in enumerate((-30, -20, -10, 0, 10, 20, 30)):
        wl = env.pbr(f"wall{i}", "painted_plaster_wall", tuple(0.3+0.6*v for v in cols[i]), 0.5); house(x, wl, roof1 if i % 2 else roof2, mat(f"door{i}", (0.3, 0.4, 0.9) if i % 2 else (0.55, 0.25, 0.15), 0.5), hero=(x == 0))
    for k, x in enumerate((-25, -15, -5.5, 5.5, 15, 25)): env.place("tree_small_02", (x, 7.4, 0.0), yaw=k*1.3, s=0.9+0.15*(k % 3))
    lamps = []
    for lx in (-14, -4, 8):
        cyl("lp", 0.08, 5.0, (lx, -4.7, 2.5), mat("lpm", (0.2, 0.2, 0.22), 0.4)); box("arm", (lx, -4.75, 4.9), (lx+1.0, -4.65, 5.0), mat("lpm2", (0.2, 0.2, 0.22), 0.4), solid=False)
        bm_ = emit_mat("bulbm", (1, 0.82, 0.5), 6.0); sph("bulb", (lx+1.0, -4.7, 4.82), (0.22, 0.22, 0.12), bm_, None, 12)
        lamps.append((light("pl", "POINT", (1, 0.78, 0.5), 160, (lx+1.0, -4.7, 4.5), 0.4).data, bm_))
    PORCHL = light("porchl", "POINT", (1.0, 0.72, 0.4), 0, (0.95, 9.4, 2.6), 0.2)
    moon = sph("moon", (-40, 140, 60), (5, 5, 5), emit_mat("moonm", (0.95, 0.95, 1.0), 5.0), None, 32)
    # Mr Green's rocking-free porch chair for grandma's house (x=10)
    # ================= SET B: the bedroom =================
    O = B; floor = env.pbr("floorw", "wood_planks_grey", (0.8, 0.66, 0.5), 0.6); wallb = env.pbr("bwall", "painted_plaster_wall", (0.45, 0.52, 0.85), 0.5)
    box("bfloor", O+Vector((-3, -3, -0.1)), O+Vector((3, 3, 0)), floor, 0.0, solid=False)
    box("bleft", O+Vector((-3.2, -3, 0)), O+Vector((-3, 3.2, 3.6)), wallb, 0.0); box("bright", O+Vector((3, -3, 0)), O+Vector((3.2, 3.2, 3.6)), wallb, 0.0); box("bceil", O+Vector((-3.2, -3, 3.6)), O+Vector((3.2, 3.2, 3.8)), WHITE, 0.0)
    bw = wood("bedw"); quilt = cloth("quilt", (0.1, 0.35, 0.8), "knit", 0.8); sheet = mat("sheet", (0.95, 0.95, 0.97), 0.7)
    BP = O+Vector((-0.8, 1.2, 0))
    box("bframe", BP+Vector((-0.85, -1.6, 0)), BP+Vector((0.85, 1.6, 0.45)), bw, 0.04); box("bhead", BP+Vector((-0.9, 1.6, 0)), BP+Vector((0.9, 1.78, 1.3)), bw, 0.06)
    box("bmatt", BP+Vector((-0.8, -1.55, 0.45)), BP+Vector((0.8, 1.55, 0.7)), sheet, 0.08, solid=False); box("bpil", BP+Vector((-0.55, 0.85, 0.68)), BP+Vector((0.55, 1.5, 0.76)), sheet, 0.04, solid=False)
    box("blanket", BP+Vector((-0.86, -1.62, 0.55)), BP+Vector((0.86, 0.62, 0.72+0.55*0.72)), quilt, 0.1, solid=False)
    NS = BP+Vector((1.35, 1.2, 0)); box("nstand", NS+Vector((-0.35, -0.3, 0)), NS+Vector((0.35, 0.3, 0.7)), wood("nsw"), 0.03)
    box("clock", NS+Vector((-0.22, -0.12, 0.7)), NS+Vector((0.22, 0.1, 0.92)), mat("clockb", (0.05, 0.05, 0.06), 0.4), 0.03, solid=False)
    CLKT = text3d("2:59", NS+Vector((0, -0.125, 0.81)), 0.16, emit_mat("clockt", (1.0, 0.15, 0.1), 8.0)); CLKT.data.extrude = 0.002
    CLKL = light("clockl", "POINT", (1.0, 0.2, 0.15), 6, NS+Vector((0, -0.4, 0.85)), 0.05)
    from PIL import Image, ImageDraw
    def plane_img(name, path, w_, h_, loc, rot, emit=0.0):
        bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.name = name; o.scale = (w_, h_, 1)
        m = bpy.data.materials.new(name+"m"); m.use_nodes = True; nt_ = m.node_tree; b = nt_.nodes["Principled BSDF"]
        t = nt_.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(path); nt_.links.new(t.outputs["Color"], b.inputs["Base Color"])
        if emit: nt_.links.new(t.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
        o.data.materials.append(m); return o
    def tex(path, size, draw): im = Image.new("RGB", size, (0, 0, 0)); draw(im, ImageDraw.Draw(im)); im.save(path); return path
    def winbd(im, d):
        rr = random.Random(5); d.rectangle((0, 0, 600, 600), fill=(10, 16, 40))
        for k in range(120): x, y = rr.randint(0, 600), rr.randint(0, 350); d.ellipse((x, y, x+3, y+3), fill=(210, 220, 255))
        d.ellipse((380, 60, 470, 150), fill=(235, 238, 255))
        for k in range(7): x0 = k*90-20; h = rr.randint(150, 240); d.rectangle((x0, 600-h, x0+76, 600), fill=(24, 28, 50)); d.polygon([(x0-8, 600-h), (x0+38, 600-h-44), (x0+84, 600-h)], fill=(32, 26, 44))
    WX = O+Vector((1.4, 3.0, 2.0))
    box("bwl", O+Vector((-3, 3.0, 0)), WX+Vector((-0.75, 0.2, 1.6)), wallb, 0.0)
    box("bwr", WX+Vector((0.75, 0.0, -2.0)), O+Vector((3, 3.2, 3.6)), wallb, 0.0); box("bwb", WX+Vector((-0.75, 0, -2.0)), WX+Vector((0.75, 0.2, -0.75)), wallb, 0.0); box("bwt", WX+Vector((-0.75, 0, 0.75)), WX+Vector((0.75, 0.2, 1.6)), wallb, 0.0)
    plane_img("bbd", tex(os.path.join(HERE, "winbd.png"), (600, 600), winbd), 3.0, 3.0, WX+Vector((0, 1.5, 0)), (R(90), 0, 0), 0.9)
    for k in (-1, 1): box("wfr", WX+Vector((k*0.75-0.05, -0.05, -0.75)), WX+Vector((k*0.75+0.05, 0.2, 0.75)), WHITE, 0.01, solid=False)
    box("wft", WX+Vector((-0.8, -0.05, 0.72)), WX+Vector((0.8, 0.2, 0.8)), WHITE, 0.01, solid=False); box("wfb", WX+Vector((-0.85, -0.12, -0.8)), WX+Vector((0.85, 0.2, -0.72)), WHITE, 0.01, solid=False)
    BMOON = light("bmoon", "AREA", (0.5, 0.65, 1.0), 90, WX+Vector((0, 0.5, 0.2)), 1.4); BMOON.rotation_euler = (R(-65), 0, 0)
    box("bdoor", O+Vector((2.0, -3.05, 0)), O+Vector((2.95, -2.95, 2.2)), wood("bdoorw"), 0.03)
    # ================= SET C: the hall — front door + sidelight window, stairs, landing =================
    O2 = H; hfloor = env.pbr("hfloor", "wood_planks_grey", (0.75, 0.6, 0.45), 0.6); hwall = env.pbr("hwall", "painted_plaster_wall", (0.72, 0.68, 0.6), 0.5)
    box("hf", O2+Vector((-3, -5, -0.1)), O2+Vector((4, 6, 0)), hfloor, 0.0, solid=False); box("hfo", O2+Vector((-6, -12, -0.1)), O2+Vector((7, -5.2, 0.0)), mat("porchfl", (0.35, 0.32, 0.3), 0.8), 0.0, solid=False)
    box("hl", O2+Vector((-3.2, -5, 0)), O2+Vector((-3, 6, 6.4)), hwall, 0.0); box("hr", O2+Vector((4, -5, 0)), O2+Vector((4.2, 6, 6.4)), hwall, 0.0); box("hb", O2+Vector((-3.2, 6, 0)), O2+Vector((4.2, 6.2, 6.4)), hwall, 0.0)
    box("hc", O2+Vector((-3.2, -5.2, 6.4)), O2+Vector((4.2, 6.2, 6.6)), WHITE, 0.0); box("hupfl", O2+Vector((-3, 2.0, 3.1)), O2+Vector((4, 6, 3.3)), hfloor, 0.0)
    FW = -5.0
    box("fwl", O2+Vector((-3.2, FW-0.2, 0)), O2+Vector((-0.6, FW, 6.4)), hwall, 0.0)
    box("fwt", O2+Vector((-0.6, FW-0.2, 2.35)), O2+Vector((0.6, FW, 6.4)), hwall, 0.0)
    # sidelight window right of the door: x 0.95..1.65, z 0.75..2.15
    box("fwr1", O2+Vector((0.6, FW-0.2, 0)), O2+Vector((0.95, FW, 6.4)), hwall, 0.0); box("fwr2", O2+Vector((1.65, FW-0.2, 0)), O2+Vector((4.2, FW, 6.4)), hwall, 0.0)
    box("fwr3", O2+Vector((0.95, FW-0.2, 0)), O2+Vector((1.65, FW, 0.75)), hwall, 0.0); box("fwr4", O2+Vector((0.95, FW-0.2, 2.15)), O2+Vector((1.65, FW, 6.4)), hwall, 0.0)
    trim = mat("trim", (0.92, 0.9, 0.86), 0.4)
    for x in (0.93, 1.62): box("wtrim", O2+Vector((x, FW-0.02, 0.72)), O2+Vector((x+0.05, FW+0.05, 2.18)), trim, 0.01, solid=False)
    for z in (0.7, 2.13): box("wtrimh", O2+Vector((0.93, FW-0.02, z)), O2+Vector((1.67, FW+0.05, z+0.05)), trim, 0.01, solid=False)
    for x in (-0.65, 0.6): box("dtrim", O2+Vector((x, FW+0.0, 0)), O2+Vector((x+0.05, FW+0.06, 2.4)), trim, 0.01, solid=False)
    box("dtrimt", O2+Vector((-0.65, FW, 2.35)), O2+Vector((0.65, FW+0.06, 2.45)), trim, 0.01, solid=False)
    DOOR = empty("door", O2+Vector((-0.55, FW-0.1, 0)))
    dm = mat("doorm", (0.45, 0.16, 0.1), 0.45); rbox("doorp", (1.1, 0.1, 2.28), (0.55, 0, 1.16), dm, 0.02, DOOR)
    for z0 in (0.3, 1.25): rbox("panel", (0.8, 0.03, 0.8), (0.55, 0.065, z0+0.4), mat("doorp2", (0.38, 0.13, 0.08), 0.5), 0.02, DOOR)
    cyl("knob", 0.05, 0.14, (0.95, 0.09, 1.05), mat("brass", (0.85, 0.65, 0.25), 0.25), rot=(R(90), 0, 0), v=16, parent=DOOR)
    cyl("peep", 0.05, 0.24, (0.55, 0.0, 1.55), mat("peepm", (0.75, 0.6, 0.3), 0.2), rot=(R(90), 0, 0), v=16, parent=DOOR); cyl("peepg", 0.028, 0.25, (0.55, 0.0, 1.55), mat("peepglass", (0.02, 0.02, 0.03), 0.05), rot=(R(90), 0, 0), v=16, parent=DOOR)
    cyl("lock", 0.06, 0.08, (0.95, 0.09, 1.35), mat("brass2", (0.85, 0.65, 0.25), 0.25), rot=(R(90), 0, 0), v=16, parent=DOOR)
    REDLINE = emit_mat("redline", (1.0, 0.08, 0.05), 0.0); box("gap", O2+Vector((-0.5, FW-0.05, 0.0)), O2+Vector((0.5, FW+0.02, 0.025)), REDLINE, 0.0, solid=False)
    stw = wood("stairw")
    for k in range(14):
        y0 = -2.2+k*0.3; z0 = k*0.229; box("step", O2+Vector((2.5, y0, 0)), O2+Vector((4, y0+0.3, z0+0.229)), stw, 0.01)
    for k in range(8): box("bal", O2+Vector((2.45, -2.0+k*0.56, 0.229*(k*1.87)+0.1)), O2+Vector((2.52, -1.95+k*0.56, 0.229*(k*1.87)+1.0)), trim, 0.005, solid=False)
    rail = box("rail", O2+Vector((2.42, -2.2, 0.9)), O2+Vector((2.55, 2.0, 1.0)), stw, 0.02, solid=False); rail.rotation_euler = (math.atan2(3.2, 4.2), 0, 0); rail.location = O2+Vector((2.48, -0.1, 2.5))
    for k in range(10): box("lbal", O2+Vector((-3+k*0.55, 1.95, 3.3)), O2+Vector((-2.95+k*0.55, 2.0, 4.2)), trim, 0.005, solid=False)
    box("lrail", O2+Vector((-3, 1.92, 4.2)), O2+Vector((2.5, 2.05, 4.28)), stw, 0.01, solid=False)
    box("htable", O2+Vector((-2.9, -2.0, 0)), O2+Vector((-2.3, -0.8, 0.85)), wood("htw"), 0.03)
    HL = emit_mat("hlampm", (1.0, 0.7, 0.4), 0.0); sph("hlamp", O2+Vector((-2.6, -1.4, 1.1)), (0.14, 0.14, 0.18), HL, None, 16)
    for k, (y, c) in enumerate(((0.5, (0.8, 0.5, 0.4)), (2.2, (0.4, 0.6, 0.8)))):
        box("frame", O2+Vector((-2.99, y-0.35, 1.5)), O2+Vector((-2.95, y+0.35, 2.2)), mat(f"pic{k}", c, 0.5), 0.02, solid=False)
    UPL = light("upl", "POINT", (1.0, 0.72, 0.45), 0, O2+Vector((0.3, 1.2, 5.0)), 0.4)      # warm light on the landing (mom #1)
    MOONH = light("moonh", "AREA", (0.45, 0.6, 1.0), 0, O2+Vector((3.0, 5.6, 5.0)), 1.6); MOONH.rotation_euler = (R(50), 0, R(160))
    HALL = light("hall", "POINT", (1.0, 0.7, 0.42), 0, O2+Vector((-2.4, -1.4, 1.6)), 0.3)
    OUTL = light("outl", "POINT", (1.0, 0.7, 0.4), 0, O2+Vector((0.9, FW-1.6, 2.6)), 0.3)
    REDL = light("redl", "POINT", (1.0, 0.1, 0.06), 0, O2+Vector((1.3, FW-1.4, 0.6)), 0.3)     # the danger colour, outside
    OPENL = light("openl", "AREA", (0.6, 0.75, 1.0), 0, O2+Vector((0, FW-1.5, 1.8)), 1.5); OPENL.rotation_euler = (R(-90), 0, 0)
    UNDER = light("under", "POINT", (0.55, 0.7, 1.0), 0, FAR, 0.15)
    FILL = light("fill", "AREA", (0.75, 0.8, 1.0), 0, (0, 0, 0), 1.2)
    # ================= SET D: Maya's kitchen (day) =================
    kfl = env.pbr("kfloor", "wood_planks_grey", (0.95, 0.85, 0.7), 0.6); kwall = env.pbr("kwall", "painted_plaster_wall", (0.98, 0.9, 0.62), 0.5)
    box("kf", K+Vector((-4, -5, -0.1)), K+Vector((4, 4, 0)), kfl, 0.0, solid=False)
    box("kb", K+Vector((-4, 4, 0)), K+Vector((-0.9, 4.2, 4)), kwall, 0.0); box("kb2", K+Vector((0.9, 4, 0)), K+Vector((4, 4.2, 4)), kwall, 0.0)
    box("kb3", K+Vector((-0.9, 4, 0)), K+Vector((0.9, 4.2, 1.4)), kwall, 0.0); box("kb4", K+Vector((-0.9, 4, 2.9)), K+Vector((0.9, 4.2, 4)), kwall, 0.0)
    box("kl", K+Vector((-4.2, -5, 0)), K+Vector((-4, 4.2, 4)), kwall, 0.0); box("kr", K+Vector((4, -5, 0)), K+Vector((4.2, 4.2, 4)), kwall, 0.0)
    box("kwin", K+Vector((-0.9, 4.3, 1.4)), K+Vector((0.9, 4.35, 2.9)), emit_mat("kwinm", (0.75, 0.9, 1.0), 2.5), 0.0, solid=False)
    KSUN = light("ksun", "AREA", (1.0, 0.93, 0.8), 0, K+Vector((0, 3.6, 2.4)), 2.0); KSUN.rotation_euler = (R(-70), 0, 0)
    KFILL = light("kfill", "AREA", (1.0, 0.95, 0.9), 0, K+Vector((0, -3, 3.5)), 4.0); KFILL.rotation_euler = (R(30), 0, 0)
    cab = mat("cab", (0.35, 0.6, 0.55), 0.5)
    box("counter", K+Vector((1.5, 3.2, 0)), K+Vector((4, 4, 1.35)), cab, 0.03); box("ctop", K+Vector((1.45, 3.15, 1.35)), K+Vector((4, 4, 1.45)), WHITE, 0.02, solid=False)
    tw = wood("ktable"); TB = K+Vector((0, 1.0, 0))
    box("ktop", TB+Vector((-1.3, -0.75, 1.17)), TB+Vector((1.3, 0.75, 1.27)), tw, 0.03, solid=False)
    for x in (-1.2, 1.1):
        for y in (-0.65, 0.55): box("kleg", TB+Vector((x, y, 0)), TB+Vector((x+0.1, y+0.1, 1.17)), tw, 0.01, solid=False)
    cw = wood("kchair")
    def chair(c, yaw, seat):
        e = empty("chair", c); e.rotation_euler = (0, 0, R(yaw)); rbox("cseat", (0.9, 0.9, 0.1), (0, 0, seat-0.05), cw, 0.02, e); rbox("cback", (0.9, 0.1, 1.1), (0, 0.45, seat+0.5), cw, 0.02, e)
        for x in (-0.38, 0.38):
            for y in (-0.38, 0.38): rbox("cleg", (0.08, 0.08, seat-0.1), (x, y, (seat-0.1)/2), cw, 0.01, e)
    DADP = TB+Vector((0, 1.25, 0)); MAYAP = TB+Vector((-1.75, 0.0, 0))
    chair(DADP, 0, 0.75); chair(MAYAP, 90, 0.56)
    bowl = sph("bowl", TB+Vector((0, 0.4, 1.33)), (0.22, 0.22, 0.1), mat("bowlm", (0.9, 0.3, 0.25), 0.3), None, 24)
    sph("milk", TB+Vector((0, 0.4, 1.38)), (0.19, 0.19, 0.02), mat("milkm", (0.97, 0.95, 0.9), 0.3), None, 24)
    cer = mat("cereal", (0.95, 0.65, 0.2), 0.6)
    for k in range(10): sph("o", TB+Vector((0.12*math.cos(k*2.1), 0.4+0.12*math.sin(k*2.1), 1.4)), (0.035, 0.035, 0.02), cer, None, 8)
    sph("o2", TB+Vector((-0.9, 0.1, 1.33)), (0.15, 0.15, 0.06), mat("plate2", (0.95, 0.95, 0.95), 0.3), None, 20)
    box("cbox", TB+Vector((-1.15, 0.45, 1.27)), TB+Vector((-0.85, 0.6, 1.85)), mat("cboxm", (0.95, 0.75, 0.15), 0.5), 0.01, solid=False)
    # ================= CAST =================
    KID = noob_full("kid"); KID.root.scale = (0.72,)*3
    for o in KID.torso.children:
        if o.type == "FONT": o.data.body = "M"; o.data.size = 0.56     # the real one wears it upside down
    odd = mat("oddshoe", (0.85, 0.12, 0.1), 0.4); bpy.data.objects["kidshoeL"].data.materials[0] = odd  # mismatched shoes, always
    TWIN = noob_full("twin"); TWIN.root.scale = (0.72,)*3
    WGLOW = emit_mat("wglow", (1.0, 0.95, 0.85), 0.0)
    for o in TWIN.torso.children:
        if o.type == "FONT": o.data.materials[0] = WGLOW; TWINW = o
    MOM = RChar("mom", (0.86, 0.64, 0.47), (0.55, 0.75, 0.95), (0.85, 0.85, 0.9), "npc"); dress(MOM, cloth("momr", (0.55, 0.75, 0.95), "knit", 0.8), cloth("momp", (0.85, 0.85, 0.9), "knit", 0.8)); add_hair(MOM, "long")
    MOM2 = RChar("mom2", (0.86, 0.64, 0.47), (0.55, 0.75, 0.95), (0.85, 0.85, 0.9), "npc"); dress(MOM2, cloth("mom2r", (0.55, 0.75, 0.95), "knit", 0.8), cloth("mom2p", (0.85, 0.85, 0.9), "knit", 0.8)); add_hair(MOM2, "long")
    GREEN = RChar("green", (0.92, 0.72, 0.56), (0.25, 0.6, 0.3), (0.45, 0.4, 0.35), "npc"); dress(GREEN, cloth("grs", (0.25, 0.6, 0.3), "knit", 0.8), cloth("grp", (0.45, 0.4, 0.35), "denim")); add_hair(GREEN, "gpa", z=0.1, s=(0.9, 0.9, 0.62))
    DAD = RChar("dad", (0.62, 0.42, 0.3), (0.85, 0.3, 0.25), (0.2, 0.25, 0.4), "npc"); dress(DAD, cloth("dds", (0.85, 0.3, 0.25), "knit", 0.8), cloth("ddp", (0.2, 0.25, 0.4), "denim")); add_hair(DAD, "slick")
    MAYA = RChar("maya", (0.62, 0.42, 0.3), (0.95, 0.55, 0.75), (0.3, 0.3, 0.55), "npc"); dress(MAYA, cloth("mys", (0.95, 0.55, 0.75), "knit", 0.8), cloth("myp", (0.3, 0.3, 0.55), "denim")); add_hair(MAYA, "pony", col=(0.12, 0.08, 0.06)); MAYA.root.scale = (0.72,)*3
    GMA = RChar("gma", (0.95, 0.8, 0.68), (0.7, 0.55, 0.85), (0.55, 0.5, 0.6), "npc"); dress(GMA, cloth("gms", (0.7, 0.55, 0.85), "knit", 0.8), cloth("gmp", (0.55, 0.5, 0.6), "knit")); add_hair(GMA, "bob", col=(0.85, 0.85, 0.88))
    # fork in the dad's right hand; homework sheet in the kid's hand
    steel = mat("steel", (0.8, 0.8, 0.82), 0.2); steel.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 1.0
    FORK = empty("fork", (0, 0, 0), DAD.hand["R"]); FORK.location = (0, -0.05, -0.05); FORK.rotation_euler = (R(-90), 0, 0); FORK.scale = (1.5, 1.5, 1.5)
    rbox("fh", (0.05, 0.03, 0.7), (0, 0, -0.3), steel, 0.01, FORK)
    for k in range(4): rbox("ft", (0.018, 0.02, 0.2), (-0.045+k*0.03, 0, -0.72), steel, 0.005, FORK)
    for k in range(3): sph("fo", (-0.03+k*0.03, -0.03, -0.72), (0.03, 0.03, 0.018), cer, FORK, 8)
    def hwk(im, d):
        d.rectangle((0, 0, 400, 520), fill=(250, 250, 245))
        for k in range(9): d.line((30, 70+k*48, 370, 70+k*48), fill=(150, 180, 230), width=3)
        F_ = ImageFont = None
        d.text((40, 90), "2 + 2 = 5", fill=(40, 40, 60)); d.text((40, 186), "cat = c-a-r", fill=(40, 40, 60))
        d.line((240, 60, 380, 230), fill=(220, 30, 30), width=18); d.line((380, 60, 240, 230), fill=(220, 30, 30), width=18)
        d.ellipse((90, 290, 310, 500), outline=(220, 30, 30), width=14); d.ellipse((150, 350, 175, 380), fill=(220, 30, 30)); d.ellipse((225, 350, 250, 380), fill=(220, 30, 30)); d.arc((140, 420, 260, 500), 200, 340, fill=(220, 30, 30), width=12)
    HW = plane_img("hwk", tex(os.path.join(HERE, "hwk.png"), (400, 520), hwk), 0.55, 0.72, (0, 0, 0), (R(90), 0, 0), 0.0)
    HW.parent = KID.hand["R"]; HW.location = (0.15, -0.35, -0.05); HW.rotation_euler = (R(0), 0, 0)
    # the dog: blocky, local front = -y
    DOG = empty("dog", FAR); dgm = mat("dogm", (0.72, 0.45, 0.22), 0.6); dgw = mat("dogw", (0.95, 0.9, 0.82), 0.6); dk = mat("dogk", (0.05, 0.05, 0.05), 0.3)
    dbody = empty("dbody", (0, 0, 0), DOG)
    rbox("dtorso", (0.55, 1.15, 0.5), (0, 0, 0.75), dgm, 0.08, dbody)
    DHEAD = empty("dhead", (0, -0.6, 1.0), dbody); rbox("dskull", (0.5, 0.5, 0.45), (0, -0.1, 0.12), dgm, 0.08, DHEAD); rbox("dsnout", (0.3, 0.3, 0.18), (0, -0.42, 0.06), dgw, 0.05, DHEAD)
    sph("dnose", (0, -0.58, 0.13), (0.06, 0.04, 0.05), dk, DHEAD, 10)
    for x in (-0.13, 0.13): sph("deye", (x, -0.355, 0.2), (0.045, 0.02, 0.055), dk, DHEAD, 10); e_ = rbox("dear", (0.13, 0.08, 0.3), (x*1.7, 0.0, 0.3), mat("dear", (0.45, 0.25, 0.12), 0.6), 0.04, DHEAD); e_.rotation_euler = (0, R(-25 if x < 0 else 25), 0)
    DJAW = empty("djaw", (0, -0.25, -0.03), DHEAD); rbox("djawm", (0.28, 0.32, 0.08), (0, -0.16, -0.05), dgw, 0.03, DJAW); rbox("dtongue", (0.14, 0.2, 0.03), (0, -0.2, 0.0), mat("tong", (0.95, 0.4, 0.45), 0.4), 0.01, DJAW)
    DTAIL = empty("dtail", (0, 0.55, 0.95), dbody); t_ = rbox("dtailm", (0.09, 0.09, 0.45), (0, 0, 0.2), dgm, 0.03, DTAIL)
    DLEG = []
    for x in (-0.18, 0.18):
        for y in (-0.38, 0.38): p = empty("dlegp", (x, y, 0.55), dbody); rbox("dleg", (0.15, 0.15, 0.55), (0, 0, -0.27), dgm, 0.03, p); rbox("dpaw", (0.17, 0.2, 0.08), (0, -0.03, -0.52), dgw, 0.02, p); DLEG.append(p)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24
    CAST = (KID, TWIN, MOM, MOM2, GREEN, DAD, MAYA, GMA)
    for ch in (MOM, MOM2, GREEN, DAD, GMA): ch.root.scale = (0.85,)*3

    def amp(t): f = min(int(t*FPS), len(AMP)-1); return AMP[f] if f >= 0 else 0.0
    def push(a, b, u): return Vector(a).lerp(Vector(b), ease(u))
    def yaw_to(a, b): v = Vector(tuple(b)[:2])-Vector(tuple(a)[:2]); return math.degrees(math.atan2(v.x, -v.y))
    def orbit(c, r, a0, a1, u, z, tz=None):
        a = R(lerp(a0, a1, ease(u))); c = Vector(c); return c+Vector((r*math.sin(a), -r*math.cos(a), z)), c+Vector((0, 0, tz if tz is not None else z))
    def face(ch, expr, t, seed, talk=0.0):
        ch.set_expr(expr); ch.mouth(talk if talk > 0.12 else 0.0, blink(t, seed) and expr not in ("sleep", "creepy"))
    def dog_pose(loc, yaw, t, back=0.0, bark=0.0):
        DOG.location = loc; DOG.rotation_euler = (0, 0, R(yaw))
        s = math.sin(t*9); dbody.location = (0, 0, 0.03*abs(s)*min(1, back))
        for k, p in enumerate(DLEG): p.rotation_euler = (R(28*s*min(1, back)*(1 if k in (0, 3) else -1)), 0, 0)
        DTAIL.rotation_euler = (R(-30), R(35*math.sin(t*14)), 0); DJAW.rotation_euler = (R(-40*bark), 0, 0); DHEAD.rotation_euler = (R(-12*bark), 0, R(5*math.sin(t*3)))
    SID = Vector((0, 4.2, 0.18))        # the kid's spot on the sidewalk in front of his house
    DOORP = O2+Vector((-0.1, FW+0.8, 0.0)); TWINP = O2+Vector((0.0, FW-1.2, 0.0)); WINP = O2+Vector((1.3, FW-0.55, 0.0))
    MOM1P = O2+Vector((0.2, 3.0, 3.3)); MOM2P = O2+Vector((-0.75, FW+2.5, 0.0))

    def frame(t):
        for ch in CAST: ch.root.location = FAR
        TWINW.hide_render = t < 49.82; HW.hide_render = not (24.22 <= t < 24.98); DOG.location = FAR; DOOR.rotation_euler = (0, 0, 0); DOOR.location = O2+Vector((-0.55, FW-0.1, 0))
        OUTL.location = O2+Vector((0.9, FW-1.6, 2.6)) if not (37.89 <= t < 40.45 or 46.43 <= t < 61.33) else O2+Vector((0.8, FW-0.35, 2.5))
        for o in (MOONH, HALL, OUTL, OPENL, UNDER, PORCHL, REDL, UPL, KSUN, KFILL, CLKL, BMOON): o.data.energy = 0
        estr(PORCH, 0.0); estr(HL, 0.0); estr(REDLINE, 0.0); estr(WGLOW, 0.0); FILL.data.energy = 0
        isday = (6.9 <= t < 17.5) or (21.25 <= t < 28.2) or (61.3 <= t < 64.4)
        sc.world = day if isday else night
        sun.data.energy = 3.2 if isday else 0.15; sun.data.color = (1.0, 0.95, 0.85) if isday else (0.5, 0.6, 1.0); sun.rotation_euler = (R(50), 0, R(200)) if isday else (R(55), 0, R(150))
        for l_, m_ in lamps: l_.energy = 0 if isday else 160; estr(m_, 0.3 if isday else 6.0)
        estr(bpy.data.materials["moonm"], 0 if isday else 5.0)
        CLKT.data.body = "3:00" if t >= 35.2 else "2:59"
        fstop = 0; fill = 0.0; shake = 0.015; lens = 30; tk = amp(t)
        # ======== HOOK (night street) ========
        if t < 2.0:   # the sleeping street; push to the only porch light on
            estr(PORCH, 6.0); PORCHL.data.energy = 120
            u = ramp(t, 0, 2.0); loc = push((6, -9, 7.0), (1.6, 2.5, 2.6), u); tgt = push((0, 10, 4.5), (0.0, 9.6, 1.9), u); lens = lerp(18, 28, u)
        elif t < 5.0:  # someone at the door, from behind — knocking. "sounds like someone you love"
            estr(PORCH, 6.0); PORCHL.data.energy = 140; fill = 0.3
            kn = [2.16, 2.45, 2.74]; hit = max([math.exp(-((t-k)/0.06)**2) for k in kn])
            act(MOM, t, (0.15, 9.15, 0.2), 180, base={"armR": (-95+25*hit, 0, 8)}, seed=3, energy=0.3); face(MOM, "neutral", t, 3)
            u = ramp(t, 2.0, 5.0); loc = push((2.6, 5.0, 1.5), (1.6, 6.3, 1.8), u); tgt = Vector((0.1, 9.4, 1.6)); lens = 24; fstop = 2.8; shake = 0.02+0.04*hit
        elif t < 6.9:  # "Open the door..." — from inside: the door swings, cold light, a silhouette
            OPENL.data.energy = 900; estr(PORCH, 6.0); fill = 0.4; HALL.data.energy = 10
            op = ease(ramp(t, 5.15, 6.2)); DOOR.rotation_euler = (0, 0, R(-100*op))
            act(MOM2, t, tuple(TWINP+Vector((0, 0.3, 0))), 0, seed=4, energy=0.2, still=True); face(MOM2, "neutral", t, 4)
            u = ramp(t, 5.0, 6.9); loc = push(O2+Vector((0.6, FW+3.2, 1.0)), O2+Vector((0.3, FW+2.2, 1.25)), u); tgt = O2+Vector((0, FW-1, 1.5)); lens = 22
        # ======== WORLD EXAMPLES (bright day) ========
        elif t < 8.95:  # "they're back. Almost the same." — dad waves on his lawn... the wave doesn't stop, head ticks
            fill = 0.4; x0 = -20
            tick = 18*(1 if math.sin(t*1.3) > 0.6 else 0)
            act(DAD, t, (x0+0.5, 7.4, 0.06), 0, base={"armR": (-165, 0, 20+18*math.sin(t*7))}, head=(0, tick, 0), seed=5, energy=0.2); face(DAD, "creepy" if t > 8.0 else "happy", t, 5)
            act(MAYA, t, (x0-1.2, 7.0, 0.06), 20, react="cheer" if t < 7.8 else "scared", react_t0=6.95 if t < 7.8 else 7.8, seed=6); face(MAYA, "happy" if t < 7.8 else "scared", t, 6)
            u = ramp(t, 6.9, 8.95); loc = push((x0+3.0, 2.2, 2.0), (x0+1.2, 4.4, 2.4), u); tgt = Vector((x0-0.2, 7.3, 1.8)); lens = 24
        elif t < 10.45:  # Mr Green's dog came back...
            fill = 0.4; x0 = -10
            act(GREEN, t, (x0-1.2, 7.9, 0.06), 30, base={"armR": (-30, 0, 10)}, react="scared" if t > 9.9 else None, react_t0=9.9, seed=7); face(GREEN, "shock" if t > 9.9 else "happy", t, 7)
            dx = -0.6*(t-9.0); dog_pose((x0+2.6+dx, 6.2, 0.06), 90, t, back=1.0, bark=0.0)
            u = ramp(t, 9.0, 10.45); loc = push((x0+4.5, 1.6, 1.5), (x0+3.2, 2.6, 1.4), u); tgt = Vector((x0+0.3, 7.0, 1.0)); lens = 24
        elif t < 11.9:  # ...barking backwards: low close, the jaw snaps SHUT on each bark
            fill = 0.5; x0 = -10
            dx = -0.6*(t-9.0); dp = Vector((x0+2.6+dx, 6.2, 0.06))
            bark = 1-abs(math.sin((t-10.45)*7.5)); dog_pose(dp, 90, t, back=0.6, bark=bark); lens = 26
            act(GREEN, t, (x0-1.2, 7.9, 0.06), 30, react="scared", react_t0=9.9, seed=7); face(GREEN, "shock", t, 7)
            u = ramp(t, 10.45, 11.9); loc = push(dp+Vector((2.3, -1.0, 1.0)), dp+Vector((1.9, -0.65, 1.05)), u); tgt = dp+Vector((0.8, 0, 1.0)); lens = 30; fstop = 3.2
        elif t < 12.95:  # Maya's dad came back... — kitchen wide, Maya staring
            KSUN.data.energy = 260; KFILL.data.energy = 120; fill = 0.3
            act(DAD, t, tuple(DADP+Vector((0, 0, 0.11))), 0, base={"armR": (-40, 0, 10)}, legs=(-90, -90), seed=5, energy=0.4); face(DAD, "happy", t, 5)
            act(MAYA, t, tuple(MAYAP), 90, legs=(-90, -90), base={"armL": (-30, 0, -6), "armR": (-30, 0, 6)}, seed=6, energy=0.3); face(MAYA, "neutral", t, 6)
            u = ramp(t, 11.9, 12.95); loc = push(K+Vector((2.6, -2.6, 2.4)), K+Vector((2.1, -2.0, 2.2)), u); tgt = TB+Vector((-0.4, 0.6, 1.5)); lens = 22
        elif t < 14.75:  # ...eating cereal with a FORK. close: fork up, milk drips, he smiles
            KSUN.data.energy = 260; KFILL.data.energy = 120; fill = 0.4
            c = 0.5-0.5*math.cos((t-12.95)*3.4); act(DAD, t, tuple(DADP+Vector((0, 0, 0.11))), 0, base={"armR": (lerp(-40, -95, c), 0, lerp(10, -15, c))}, legs=(-90, -90), seed=5, energy=0.3); face(DAD, "creepy", t, 5, talk=0.3*c)
            act(MAYA, t, tuple(MAYAP), 90, legs=(-90, -90), react="hands_face", react_t0=13.6, seed=6); face(MAYA, "shock", t, 6)
            u = ramp(t, 12.95, 14.75); loc = push(TB+Vector((0.9, -1.6, 1.95)), TB+Vector((0.6, -1.0, 2.0)), u); tgt = DADP+Vector((0.1, -0.2, 1.6)); lens = 22; fstop = 2.8
        elif t < 15.9:  # Sam's grandma came back... — on her porch, her back to us
            fill = 0.4; x0 = 10
            act(GMA, t, (x0, 9.05, 0.2), 180, seed=8, energy=0.3); face(GMA, "oldsmile", t, 8)
            u = ramp(t, 14.75, 15.9); loc = push((x0-2.6, 3.6, 1.7), (x0-1.8, 5.2, 1.9), u); tgt = Vector((x0, 9.0, 1.7)); lens = 24
        elif t < 17.5:  # ...and she can't stop smiling. she turns. slow, too slow. snap push into the smile
            fill = 0.6; x0 = 10
            tr = ease(ramp(t, 15.9, 16.5)); act(GMA, t, (x0, 9.05, 0.2), lerp(180, 360, tr), head=(0, 0, 8*math.sin(t*1.5)), seed=8, energy=0.0, still=True); face(GMA, "creepy", t, 8)
            u = ramp(t, 16.2, 17.5); loc = push((x0+0.4, 6.4, 2.1), (x0+0.15, 7.6, 2.2), u); tgt = Vector((x0, 9.05, 2.15)); lens = lerp(26, 40, ease(u))
        # ======== THE RULE (night, the front door) ========
        elif t < 19.1:  # "There's only one rule." — the hall, the door, red line under it
            estr(REDLINE, 5.0); MOONH.data.energy = 200; HALL.data.energy = 12; fill = 0.3
            u = ramp(t, 17.5, 19.1); loc = push(O2+Vector((1.2, 2.5, 2.2)), O2+Vector((0.6, 0.5, 1.7)), u); tgt = O2+Vector((0, FW, 1.2)); lens = 22
        elif t < 19.84:  # "Never."
            estr(REDLINE, 6.0); MOONH.data.energy = 200; fill = 0.5
            loc = push(O2+Vector((0.25, FW+2.2, 1.4)), O2+Vector((0.2, FW+1.8, 1.4)), ramp(t, 19.1, 19.84)); tgt = O2+Vector((0, FW, 1.2)); lens = 28
        elif t < 20.45:  # "Open." — the knob
            estr(REDLINE, 6.0); MOONH.data.energy = 200; fill = 0.6
            loc = push(O2+Vector((0.9, FW+1.3, 1.3)), O2+Vector((0.75, FW+1.0, 1.2)), ramp(t, 19.84, 20.45)); tgt = O2+Vector((0.4, FW-0.1, 1.05)); lens = 30; fstop = 2.6
        elif t < 21.25:  # "The door." — the peephole, extreme
            estr(REDLINE, 6.0); MOONH.data.energy = 200; fill = 0.6
            loc = push(O2+Vector((0.15, FW+1.1, 1.62)), O2+Vector((0.1, FW+0.75, 1.58)), ramp(t, 20.45, 21.25)); tgt = O2+Vector((0.0, FW-0.1, 1.55)); lens = 34; fstop = 2.4; fill = 0.6
        # ======== THE WEAK HERO (day) ========
        elif t < 21.79:  # "Me?" — whip-in to the kid pointing at himself
            fill = 0.7
            act(KID, t, tuple(SID), 0, base={"armR": (-70, 0, -40)}, react="shrug", react_t0=21.3, seed=1); face(KID, "happy", t, 1)
            u = eout(ramp(t, 21.25, 21.6)); loc = push(SID+Vector((1.5, -5.0, 1.6)), SID+Vector((0.3, -2.3, 1.45)), u); tgt = SID+Vector((0, 0, 1.4)); lens = 28
        elif t < 23.1:  # "I'm the kid who gets everything wrong." — slow orbit, he shrugs, trips
            fill = 0.6
            act(KID, t, tuple(SID), 0, react="shrug", react_t0=21.9, talk=0.0, seed=1); face(KID, "smug", t, 1)
            u = ramp(t, 21.79, 23.1); loc, tgt = orbit(SID, 2.4, -25, 15, u, 1.4, 1.25); lens = 26
        elif t < 24.22:  # "My shoes." — low, at his feet: one red, one green
            fill = 0.7
            act(KID, t, tuple(SID), 0, seed=1, energy=0.5, legs=(8*math.sin(t*4), -8*math.sin(t*4))); face(KID, "happy", t, 1)
            u = ramp(t, 23.1, 24.22); loc = push(SID+Vector((1.0, -2.3, 0.55)), SID+Vector((0.6, -1.7, 0.45)), u); tgt = SID+Vector((0, 0, 0.3)); lens = 24; fstop = 2.8
        elif t < 24.98:  # "My homework." — he proudly shows a big red F
            fill = 0.7
            act(KID, t, tuple(SID), 0, base={"armR": (-80, 0, -18)}, seed=1, energy=0.6); face(KID, "happy", t, 1)
            u = ramp(t, 24.22, 24.98); loc = push(SID+Vector((-0.4, -2.7, 1.4)), SID+Vector((-0.2, -2.2, 1.35)), u); tgt = SID+Vector((0.15, -0.3, 1.25)); lens = 24
        elif t < 26.66:  # "I even wear my shirt upside down." — tilt from the M up to his grin
            fill = 0.7
            act(KID, t, tuple(SID), 0, base={"armL": (-40, 0, -30), "armR": (-40, 0, 30)}, seed=1, energy=0.5); face(KID, "smug", t, 1)
            u = ramp(t, 24.98, 26.66); loc = push(SID+Vector((0.15, -1.35, 0.95)), SID+Vector((0.1, -1.2, 1.5)), u); tgt = SID+Vector((0, 0, lerp(1.08, 1.7, ease(ramp(u, 0.4, 1))))); lens = 28; fstop = 3.0
        elif t < 28.2:  # "Every single day." — tracking beside him as he walks to school
            fill = 0.6
            p = SID+Vector((-1.2*(t-26.66), 0, 0)); act(KID, t, tuple(p), -90, walk=3.0, seed=1); face(KID, "happy", t, 1)
            loc = p+Vector((0.4, -3.2, 1.25)); tgt = p+Vector((-0.6, 0, 1.15)); lens = 26
        # ======== MOM'S LINE (night, his bedroom) ========
        elif t < 30.7:  # "Mom always says: the copies are perfect, sweetie..."
            BMOON.data.energy = 90; CLKL.data.energy = 3; fill = 1.3
            lp = BP+Vector((0, 1.25-2.65*0.72, 0.7+0.25*0.72)); KID.pose(tuple(lp), 0, armL=(0, 0, -4), armR=(0, 0, 4), lean=-90); face(KID, "tender", t, 1)
            mp = BP+Vector((1.05, 0.25, 0)); act(MOM, t, tuple(mp), -90, base={"armL": (-55, 0, 8), "armR": (-35, 0, -8)}, head=(12, 0, 0), talk=tk if t > 29.0 else 0, seed=3); face(MOM, "tender", t, 3, talk=tk if t > 29.0 else 0)
            u = ramp(t, 28.2, 30.7); loc = push(BP+Vector((-1.9, -2.6, 2.4)), BP+Vector((-1.6, -2.1, 2.2)), u); tgt = BP+Vector((0.6, 0.4, 1.3)); lens = 22
        elif t < 33.95:  # "...except one thing. They always get one thing backwards." — her face drops, close
            BMOON.data.energy = 90; CLKL.data.energy = 3; fill = 0.5
            lp = BP+Vector((0, 1.25-2.65*0.72, 0.7+0.25*0.72)); KID.pose(tuple(lp), 0, armL=(0, 0, -4), armR=(0, 0, 4), lean=-90); face(KID, "neutral", t, 1)
            mp = BP+Vector((1.05, 0.25, 0)); act(MOM, t, tuple(mp), -90, base={"armL": (-55, 0, 8), "armR": (-35, 0, -8)}, head=(18, 0, 0), talk=tk, seed=3, energy=0.4); face(MOM, "neutral" if t < 32.3 else "sad", t, 3, talk=tk)
            u = ramp(t, 30.7, 33.95); loc = push(mp+Vector((-2.1, -1.4, 1.55)), mp+Vector((-1.6, -1.0, 1.6)), u); tgt = mp+Vector((0, 0, 1.8)); lens = 30; fstop = 2.6
        # ======== THEN ONE NIGHT ========
        elif t < 35.3:  # the clock: 2:59
            BMOON.data.energy = 60; CLKL.data.energy = 6; fill = 0.2
            lp = BP+Vector((0, 1.25-2.65*0.72, 0.7+0.25*0.72)); KID.pose(tuple(lp), 0, armL=(0, 0, -4), armR=(0, 0, 4), lean=-90); face(KID, "sleep", t, 1)
            u = ramp(t, 33.95, 35.3); loc = push(NS+Vector((-0.6, -1.6, 1.4)), NS+Vector((-0.2, -0.7, 0.95)), u); tgt = NS+Vector((0, 0, 0.82)); lens = 34; fstop = 2.0
        elif t < 36.55:  # KNOCK KNOCK KNOCK — 3:00, his eyes snap open, the frame jolts on each knock
            BMOON.data.energy = 60; CLKL.data.energy = 10; fill = 0.5
            kn = [35.34, 35.76, 36.02]; hit = max([math.exp(-((t-k)/0.05)**2) for k in kn])
            lp = BP+Vector((0, 1.25-2.65*0.72, 0.7+0.25*0.72)); KID.pose(tuple(lp), 0, armL=(0, 0, -4), armR=(0, 0, 4), lean=-90); face(KID, "shock", t, 1)
            hp = lp+Vector((0, 1.95*0.72, 0.1)); loc = push(hp+Vector((0.2, -0.5, 1.35)), hp+Vector((0.1, -0.25, 0.85)), ramp(t, 35.3, 36.55)); tgt = hp; lens = 28; shake = 0.02+0.08*hit
        # ======== AT THE DOOR ========
        elif t < 37.89:  # "It was my voice." — him at the door, profile, red line at his feet
            estr(REDLINE, 6.0); MOONH.data.energy = 200; HALL.data.energy = 8; fill = 0.7
            act(KID, t, tuple(DOORP), 0, base={"armL": (-10, 0, -8), "armR": (-10, 0, 8)}, seed=1); face(KID, "scared", t, 1)
            u = ramp(t, 36.55, 37.89); loc, tgt = orbit(DOORP, 2.3, -100, -84, u, 1.7, 1.55); lens = 26; fstop = 2.8; shake = 0.03
        elif t < 40.45:  # "Let me in, please... before it sees you." — peephole POV: HIS OWN face, crying, too close
            estr(PORCH, 6.0); OUTL.data.energy = 260; REDL.data.energy = 80; fill = 0.0
            act(TWIN, t, tuple(TWINP+Vector((0, 0.25, 0))), 180, base={"armL": (-55, 0, 15), "armR": (-55, 0, -15)}, lean=6, seed=2, energy=0.6, talk=tk); face(TWIN, "cry", t, 2, talk=tk)
            loc = O2+Vector((0.0, FW-0.22, 1.56)); tgt = TWINP+Vector((0, 0.25, 1.65)); lens = 13; shake = 0.03
            cam.data.type = "PANO"
        elif t < 43.28:  # "Then Mom called from upstairs. Honey, come up here." — over his shoulder, up the stairs: mom in warm light
            estr(REDLINE, 6.0); MOONH.data.energy = 200; UPL.data.energy = 120; fill = 0.5
            tr = ease(ramp(t, 40.5, 41.2)); act(KID, t, tuple(DOORP), lerp(0, 150, tr), head=(20*tr, 0, 0), seed=1, energy=0.5); face(KID, "scared", t, 1)
            act(MOM, t, tuple(MOM1P), yaw_to(MOM1P, DOORP), base={"armR": (-60 if t > 42.1 else -10, 0, 20)}, talk=tk if t > 42.1 else 0, seed=3); face(MOM, "tender", t, 3, talk=tk if t > 42.1 else 0)
            u = ramp(t, 40.45, 43.28); loc = push(DOORP+Vector((-1.3, -0.4, 1.0)), DOORP+Vector((-1.1, -0.1, 1.15)), u); tgt = MOM1P+Vector((0, 0, 1.6)); lens = lerp(20, 26, u)
        elif t < 45.26:  # "But Mom... was standing right behind me." — he turns: she's RIGHT there. whip, then push in
            estr(REDLINE, 6.0); MOONH.data.energy = 200; UNDER.location = MOM2P+Vector((0.1, -0.6, 0.15)); UNDER.data.energy = 90
            tr = ease(ramp(t, 43.3, 43.65)); act(KID, t, tuple(DOORP), lerp(150, yaw_to(DOORP, MOM2P) % 360, tr), react="flinch", react_t0=43.6, seed=1); face(KID, "shock", t, 1)
            act(MOM2, t, tuple(MOM2P), yaw_to(MOM2P, DOORP), seed=4, still=True); face(MOM2, "creepy", t, 4)
            if t < 43.75:
                u = ramp(t, 43.28, 43.75); loc = DOORP+Vector((1.2, -0.7, 1.45)); tgt = (DOORP+Vector((0, -1, 1.4))).lerp(MOM2P+Vector((0, 0, 1.95)), ease(u)); lens = 22; shake = 0.06; fill = 0.8
            else:
                u = ramp(t, 43.75, 45.26); loc = push(MOM2P+Vector((0.9, -1.7, 1.6)), MOM2P+Vector((0.4, -1.15, 1.85)), u); tgt = MOM2P+Vector((0, 0, 1.95)); lens = 30; fstop = 2.4; fill = 0.2
        elif t < 46.43:  # "Two moms." — the wide: one mom on the landing in warm light, one in the hall in cold light. he's between.
            estr(REDLINE, 6.0); MOONH.data.energy = 200; UPL.data.energy = 120; UNDER.location = MOM2P+Vector((0.1, -0.6, 0.15)); UNDER.data.energy = 70; fill = 0.4
            act(KID, t, tuple(DOORP), yaw_to(DOORP, MOM2P), react="scared", react_t0=43.6, seed=1); face(KID, "scared", t, 1)
            act(MOM, t, tuple(MOM1P), yaw_to(MOM1P, DOORP), base={"armR": (-60, 0, 20)}, seed=3); face(MOM, "tender", t, 3)
            act(MOM2, t, tuple(MOM2P), yaw_to(MOM2P, DOORP), seed=4, still=True); face(MOM2, "creepy", t, 4)
            u = ramp(t, 45.26, 46.43); loc = push(O2+Vector((-2.5, FW+0.3, 2.6)), O2+Vector((-2.3, FW+0.6, 2.8)), u); tgt = O2+Vector((0.4, 0.0, 1.9)); lens = 14
        elif t < 47.28:  # "Two of me." — at the side window: HIS face, pressed to the glass, next to him
            estr(REDLINE, 6.0); MOONH.data.energy = 200; OUTL.data.energy = 180; REDL.data.energy = 80; fill = 0.5
            act(KID, t, tuple(DOORP+Vector((0.3, 0.2, 0))), yaw_to(DOORP, WINP)-10, base={"armL": (-5, 0, -5), "armR": (-5, 0, 5)}, seed=1); face(KID, "shock", t, 1)
            act(TWIN, t, tuple(WINP), 180, base={"armL": (-6, 0, -4), "armR": (-6, 0, 4)}, lean=8, seed=2, energy=0.2); face(TWIN, "neutral", t, 2)
            u = ramp(t, 46.43, 47.28); loc = push(O2+Vector((1.3, FW+3.4, 1.6)), O2+Vector((1.2, FW+3.1, 1.6)), u); tgt = O2+Vector((0.75, FW+0.3, 1.45)); lens = 18
        elif t < 48.59:  # "One of us was fake." — slow push between the two faces, red light
            estr(REDLINE, 6.0); MOONH.data.energy = 160; OUTL.data.energy = 120; REDL.data.energy = 140; fill = 0.3
            act(KID, t, tuple(DOORP+Vector((0.3, 0.2, 0))), yaw_to(DOORP, WINP)-10, base={"armL": (-5, 0, -5), "armR": (-5, 0, 5)}, seed=1); face(KID, "scared", t, 1)
            act(TWIN, t, tuple(WINP), 180, base={"armL": (-6, 0, -4), "armR": (-6, 0, 4)}, lean=8, seed=2, energy=0.2); face(TWIN, "neutral", t, 2)
            u = ramp(t, 47.28, 48.59); loc = push(O2+Vector((1.2, FW+3.1, 1.6)), O2+Vector((1.0, FW+2.2, 1.55)), u); tgt = O2+Vector((0.75, FW+0.2, 1.45)); lens = 22; fstop = 2.8
        # ======== THE TWIST: THE SHIRT ========
        elif t < 49.82:  # "Then I saw it." — his eyes, close
            estr(REDLINE, 6.0); MOONH.data.energy = 200; REDL.data.energy = 140; fill = 0.6
            kp = DOORP+Vector((0.3, 0.2, 0)); act(KID, t, tuple(kp), yaw_to(kp, WINP), seed=1, energy=0.2); face(KID, "shock", t, 1)
            act(TWIN, t, tuple(WINP), 180, base={"armL": (-6, 0, -4), "armR": (-6, 0, 4)}, lean=8, seed=2, energy=0.2); face(TWIN, "neutral", t, 2)
            hp = kp+Vector((0, 0, 1.75)); d = (Vector(WINP)-kp).normalized(); u = ramp(t, 48.59, 49.82)
            loc = push(hp+d*1.1+Vector((0.2, 0, 0.0)), hp+d*0.75+Vector((0.1, 0, 0.0)), u); tgt = hp; lens = 32; fstop = 2.2
        elif t < 51.81:  # "His shirt. A perfect W." — through the window, tilt down to the W, it catches the light
            estr(PORCH, 6.0); OUTL.data.energy = 220; REDL.data.energy = 160; fill = 0.7; estr(WGLOW, 2.0*ease(ramp(t, 50.5, 51.0)))
            act(TWIN, t, tuple(WINP), 180, base={"armL": (-6, 0, -4), "armR": (-6, 0, 4)}, lean=8, seed=2, energy=0.2); face(TWIN, "neutral", t, 2)
            u = ramp(t, 49.82, 51.81); loc = push(WINP+Vector((0.15, 1.45, 1.55)), WINP+Vector((0.05, 1.05, 1.15)), u); tgt = WINP+Vector((0, 0, lerp(1.7, 1.1, ease(ramp(u, 0.1, 0.7))))); lens = 30; fstop = 2.8
        elif t < 53.68:  # "Not upside down. Perfect." — snap zoom on the W
            estr(PORCH, 6.0); OUTL.data.energy = 220; REDL.data.energy = 200; fill = 0.7; estr(WGLOW, 2.5)
            act(TWIN, t, tuple(WINP), 180, base={"armL": (-6, 0, -4), "armR": (-6, 0, 4)}, lean=8, seed=2, energy=0.2); face(TWIN, "neutral", t, 2)
            z = eout(ramp(t, 52.94, 53.15)); loc = WINP+Vector((0.04, 1.0, 1.12)); tgt = WINP+Vector((0, 0, 1.1)); lens = lerp(34, 60, z); fstop = 2.8; shake = 0.01+0.03*z
        elif t < 55.86:  # "The copies always get one thing backwards." — he looks down at his own shirt: M
            estr(REDLINE, 6.0); MOONH.data.energy = 200; REDL.data.energy = 120; fill = 0.8
            kp = DOORP+Vector((0.3, 0.2, 0)); yw = 165; act(KID, t, tuple(kp), yw, head=(25*ease(ramp(t, 53.8, 54.4)), 0, 0), base={"armL": (-30, 0, -20), "armR": (-30, 0, 20)}, seed=1, energy=0.3); face(KID, "neutral", t, 1)
            fw = Vector((math.sin(R(yw)), -math.cos(R(yw)), 0)); u = ramp(t, 53.68, 55.86)
            loc = push(kp+fw*1.6+Vector((0, 0, 1.6)), kp+fw*1.1+Vector((0, 0, 1.35)), u); tgt = kp+Vector((0, 0, lerp(1.3, 1.1, u))); lens = 28; fstop = 2.8
        elif t < 57.76:  # "But not him. He got it right." — the twin's neutral face cracks into a smile
            estr(PORCH, 6.0); OUTL.data.energy = 180; REDL.data.energy = 220; fill = 1.0; estr(WGLOW, 1.5)
            act(TWIN, t, tuple(WINP), 180, base={"armL": (-6, 0, -4), "armR": (-6, 0, 4)}, lean=8, head=(0, 0, 10*ease(ramp(t, 56.3, 57.2))), seed=2, energy=0.0, still=True); face(TWIN, "creepy" if t > 56.2 else "neutral", t, 2)
            u = ramp(t, 55.86, 57.76); loc = push(WINP+Vector((0.1, 1.6, 1.8)), WINP+Vector((0.05, 1.05, 1.78)), u); tgt = WINP+Vector((0, 0, 1.75)); lens = 30; fstop = 2.6
        elif t < 60.06:  # "Because the real me... always gets it wrong." — he looks up, smiles. pull back, the M in frame
            estr(REDLINE, 6.0); MOONH.data.energy = 200; HALL.data.energy = 20; fill = 0.9
            kp = DOORP+Vector((0.3, 0.2, 0)); yw = 165
            act(KID, t, tuple(kp), yw, head=(25*(1-ease(ramp(t, 57.8, 58.4))), 0, 0), react="point" if t > 58.6 else None, react_t0=58.6, seed=1); face(KID, "smug" if t > 58.3 else "neutral", t, 1)
            fw = Vector((math.sin(R(yw)), -math.cos(R(yw)), 0)); u = ramp(t, 57.76, 60.06)
            loc = push(kp+fw*1.0+Vector((0, 0, 1.5)), kp+fw*2.0+Vector((0.0, 0, 1.4)), u); tgt = kp+Vector((0, 0, 1.3)); lens = 28
        elif t < 61.33:  # "I didn't open the door." — he turns the lock. the twin's face sinks back into the dark
            estr(REDLINE, 6.0*(1-ramp(t, 60.6, 61.2))); MOONH.data.energy = 200; HALL.data.energy = 25; REDL.data.energy = 140*(1-ramp(t, 60.3, 61.0)); OUTL.data.energy = 120*(1-ramp(t, 60.3, 61.0)); fill = 0.6
            act(KID, t, tuple(DOORP), 0, base={"armR": (-75, 0, 10)}, seed=1); face(KID, "smug", t, 1)
            act(TWIN, t, tuple(WINP+Vector((0, -0.8*ease(ramp(t, 60.3, 61.2)), 0))), 180, seed=2, still=True); face(TWIN, "creepy", t, 2)
            u = ramp(t, 60.06, 61.33); loc = push(O2+Vector((-1.6, FW+3.0, 1.5)), O2+Vector((-1.3, FW+3.6, 1.7)), u); tgt = O2+Vector((0.4, FW, 1.2)); lens = 20
        elif t < 64.4:  # "Now I wear my shirt upside down... on purpose." — day. thumbs at the M. wink.
            fill = 0.7
            act(KID, t, tuple(SID), 0, base={"armL": (-45, 0, -35), "armR": (-45, 0, 35)}, react="cheer" if t > 63.2 else None, react_t0=63.2, seed=1); face(KID, "smug", t, 1)
            u = ramp(t, 61.33, 64.4); loc, tgt = orbit(SID, lerp(3.0, 1.9, ease(u)), 20, -15, u, 1.35, 1.25); lens = 26
        else:  # Knock. Knock. Knock. — the door, from inside, it's YOUR door now. red line. it jolts. end card on top.
            estr(REDLINE, 7.0); MOONH.data.energy = 120; fill = 0.2
            kn = [64.43, 64.75, 65.09]; hit = max([math.exp(-((t-k)/0.05)**2) for k in kn])
            DOOR.location = O2+Vector((-0.55, FW-0.1+0.02*hit, 0))
            u = ramp(t, 64.4, END); loc = push(O2+Vector((0, FW+3.2, 1.3)), O2+Vector((0, FW+1.9, 1.25)), u); tgt = O2+Vector((0, FW, 1.2)); lens = 24; shake = 0.01+0.05*hit
        if not (37.89 <= t < 40.45): cam.data.type = "PERSP"
        if cam.data.type == "PANO":
            cam.data.panorama_type = "FISHEYE_EQUISOLID"; cam.data.fisheye_lens = 7.0; cam.data.fisheye_fov = R(170)
        loc = Vector(loc)+Vector((shake*math.sin(t*1.9)+0.5*shake*math.sin(t*5.3), shake*math.sin(t*1.7), shake*math.sin(t*2.3)+0.4*shake*math.sin(t*6.1)))
        cam.location = loc; cam.rotation_euler = (Vector(tgt)-loc).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = lens; cam.data.clip_start = 0.05; cam.data.clip_end = 600
        cam.data.dof.use_dof = fstop > 0; cam.data.dof.focus_distance = (Vector(tgt)-loc).length; cam.data.dof.aperture_fstop = fstop or 8
        FILL.location = loc+(Vector(tgt)-loc).normalized()*0.6+Vector((0, 0, 0.4)); FILL.rotation_euler = cam.rotation_euler; FILL.data.energy = 18*fill
        return loc, Vector(tgt)
    if mode == "stills":
        os.makedirs(os.path.join(HERE, "st"), exist_ok=True)
        for t in [float(x) for x in ARGS[1].split(",")]:
            frame(t); sc.render.filepath = os.path.join(HERE, "st", f"t{t:05.2f}.png"); bpy.ops.render.render(write_still=True)
    elif mode == "gates":   # CAMIN: camera inside a solid box; OCCL: something solid between camera and the aim point
        dg = bpy.context.evaluated_depsgraph_get(); bad = 0
        for i in range(int(END*4)):
            t = i/4; loc, tgt = frame(t); bpy.context.view_layer.update()
            for n, a, b in BOXES:
                if a.x-0.05 < loc.x < b.x+0.05 and a.y-0.05 < loc.y < b.y+0.05 and a.z-0.05 < loc.z < b.z+0.05: print(f"GATE CAMIN t={t:.2f} {n}"); bad += 1
            d = tgt-loc; hit, p, nrm, idx, ob, mw = sc.ray_cast(bpy.context.evaluated_depsgraph_get(), loc, d.normalized(), distance=max(0.0, d.length-0.6))
            if hit and cam.data.type != "PANO" and not any(ob.name.startswith(c.name) for c in CAST) and not ob.name.startswith(("d", "fh", "ft", "fo", "hwk")): print(f"GATE OCCL t={t:.2f} {ob.name} at {(p-loc).length:.2f}m"); bad += 1
        print("GATES", "PASS" if bad == 0 else f"FAIL {bad}")
    else:
        a, b = int(ARGS[1]), int(ARGS[2]); FR = os.environ.get("OUT", os.path.join(HERE, "fr")); os.makedirs(FR, exist_ok=True)
        for fr in range(a, b):
            out_ = os.path.join(FR, f"{fr:04d}.png")
            if os.path.exists(out_) and not os.environ.get("FORCE"): continue
            frame(fr/FPS); sc.render.filepath = out_; bpy.ops.render.render(write_still=True)
main()
