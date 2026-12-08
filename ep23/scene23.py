"""NOOB W 'In this town' Ep7 (kit style) — The shadow that stayed.  python3 scene23.py stills t1,t2 | frames a b | gates"""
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
B = Vector((200.0, 0.0, 0.0))      # the Noob's bedroom
C = Vector((400.0, 0.0, 0.0))      # classroom
END = 57.0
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
def kids(o):
    out = [o]
    for c in o.children: out += kids(c)
    return out
def set_shadow(ch, on):
    for o in kids(ch.root):
        if o.type in ("MESH", "FONT"): o.visible_shadow = on

def main():
    mode = ARGS[0]; sc = setup(50 if mode == "stills" else 100)
    sun = bpy.data.objects["sun"]
    # ---------------- WORLDS ----------------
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
    black = bpy.data.worlds.new("black"); black.use_nodes = True; black.node_tree.nodes["Background"].inputs["Color"].default_value = (0, 0, 0, 1)
    WHITE = mat("white", (0.93, 0.93, 0.92), 0.5)
    GRASS = env.pbr("grass", "leafy_grass", (0.55, 0.9, 0.45), 0.35, bump=0.8); asph = env.pbr("asphalt", "asphalt_02", (0.75, 0.75, 0.78), 0.3); side = mat("sidewalk", (0.6, 0.6, 0.58), 0.8)
    # ================= SET A: the street =================
    box("grassfar", (-160, -90, -0.05), (160, 160, 0.0), GRASS, 0.0, solid=False); box("road", (-160, -3.2, 0), (160, 3.2, 0.05), asph, 0.0, solid=False)
    for x in range(-150, 150, 6): box("dash", (x, -0.12, 0.05), (x+3, 0.12, 0.06), WHITE, 0.0, solid=False)
    for sy in (1, -1): box("walk", (-160, 3.2 if sy > 0 else -5.2, 0), (160, 5.2 if sy > 0 else -3.2, 0.18), side, 0.0, solid=False)
    cols = [(0.9, 0.35, 0.3), (0.35, 0.55, 0.95), (0.98, 0.85, 0.45), (0.45, 0.75, 0.45), (0.95, 0.6, 0.4), (0.6, 0.5, 0.9), (0.9, 0.9, 0.85), (0.5, 0.8, 0.85)]
    roof1 = env.pbr("roofA", "clay_roof_tiles_02", (1, 1, 1), 0.6); roof2 = env.pbr("roofB", "grey_roof_tiles", (1, 1, 1), 0.6)
    DARKWIN = mat("darkwin", (0.03, 0.04, 0.07), 0.1); LITWIN = emit_mat("litwin", (1.0, 0.8, 0.45), 0.0)
    def house(x, wall, roof, door, y0=10.0, hero=False):
        box("wall", (x-3.2, y0, 0), (x+3.2, y0+6, 7.6), wall, 0.05)
        for s in (-1, 1):
            r = rbox("roof", (7.4, 3.9, 0.35), (x, y0+3+s*1.55, 8.5), roof, 0.05); r.rotation_euler = (math.radians(-s*35), 0, 0)
        box("door", (x-0.6, y0-0.06, 0), (x+0.6, y0+0.02, 2.4), door, 0.03)
        box("step", (x-1.0, y0-0.9, 0), (x+1.0, y0, 0.2), side, 0.02, solid=False)
        for wx in (-2.0, 2.0):
            for wz in (2.1, 5.1): box("win", (wx+x-0.75, y0-0.05, wz), (wx+x+0.75, y0+0.02, wz+1.4), LITWIN if hero else DARKWIN, 0.02, solid=False)
        box("lawn", (x-4, 5.2, 0), (x+4, y0, 0.06), GRASS, 0.02, solid=False)
        for k in range(9): box("fence", (x-4+k, 5.25, 0), (x-3.9+k, 5.35, 0.9), WHITE, 0.01, solid=False)
    for i, x in enumerate((-30, -20, -10, 0, 10, 20, 30)):
        wl = env.pbr(f"wall{i}", "painted_plaster_wall", tuple(0.3+0.6*v for v in cols[i]), 0.5); house(x, wl, roof1 if i % 2 else roof2, mat(f"door{i}", (0.3, 0.4, 0.9) if i % 2 else (0.55, 0.25, 0.15), 0.5), hero=(x == 0))
    for k, x in enumerate((-25, -15, -5.5, 5.5, 15, 25)): env.place("tree_small_02", (x, 7.4, 0.0), yaw=k*1.3, s=0.9+0.15*(k % 3))
    lamps = []
    for lx in (-14, -4, 8):
        cyl("lp", 0.08, 5.0, (lx, -4.7, 2.5), mat("lpm", (0.2, 0.2, 0.22), 0.4)); box("arm", (lx, -4.75, 4.9), (lx+1.0, -4.65, 5.0), mat("lpm2", (0.2, 0.2, 0.22), 0.4), solid=False)
        bm_ = emit_mat("bulbm", (1, 0.82, 0.5), 6.0); sph("bulb", (lx+1.0, -4.7, 4.82), (0.22, 0.22, 0.12), bm_, None, 12)
        lamps.append((light("pl", "POINT", (1, 0.78, 0.5), 160, (lx+1.0, -4.7, 4.5), 0.4).data, bm_))
    HOOKL = light("hookl", "SPOT", (1.0, 0.8, 0.5), 0, (1.0, 3.5, 5.0), 0.15); HOOKL.data.spot_size = R(70); HOOKL.rotation_euler = (0, R(40), 0)
    sph("moon", (-40, 140, 60), (5, 5, 5), emit_mat("moonm", (0.95, 0.95, 1.0), 5.0), None, 32)
    # Ben's party on the lawn of x=-20: table, cake, balloons
    PX = -20; pt = wood("ptable"); box("ptop", (PX-1.2, 7.0, 1.0), (PX+1.2, 8.0, 1.08), mat("cloth", (0.95, 0.4, 0.5), 0.6), 0.02, solid=False)
    for x in (-1.1, 1.0):
        for y in (7.05, 7.85): box("pleg", (PX+x, y, 0), (PX+x+0.08, y+0.08, 1.0), pt, 0.01, solid=False)
    cyl("cake", 0.35, 0.35, (PX, 7.5, 1.26), mat("cakem", (0.98, 0.9, 0.95), 0.5)); cyl("icing", 0.36, 0.06, (PX, 7.5, 1.45), mat("icingm", (0.5, 0.75, 1.0), 0.4))
    for k in range(5): cyl("candle", 0.02, 0.16, (PX-0.16+k*0.08, 7.5, 1.55), mat("candlem", (1, 0.9, 0.3), 0.4), v=8); sph("flame", (PX-0.16+k*0.08, 7.5, 1.66), (0.02, 0.02, 0.04), emit_mat("flamem", (1, 0.7, 0.2), 8), None, 8)
    for k, (bx, by, c) in enumerate(((PX-2.2, 8.4, (1, 0.3, 0.3)), (PX-1.8, 8.8, (0.3, 0.6, 1)), (PX+2.0, 8.5, (1, 0.85, 0.2)), (PX+2.4, 8.9, (0.6, 0.9, 0.4)))):
        sph("balloon", (bx, by, 2.6+0.2*k), (0.32, 0.32, 0.4), mat(f"bal{k}", c, 0.2), None, 20); cyl("string", 0.006, 2.4, (bx, by, 1.2+0.2*k), WHITE, v=6)
    # ================= SET B: the bedroom =================
    O = B; floor = env.pbr("floorw", "wood_planks_grey", (0.8, 0.66, 0.5), 0.6); wallb = env.pbr("bwall", "painted_plaster_wall", (0.45, 0.52, 0.85), 0.5)
    box("bfloor", O+Vector((-3, -3, -0.1)), O+Vector((3, 3, 0)), floor, 0.0, solid=False)
    box("bleft", O+Vector((-3.2, -3, 0)), O+Vector((-3, 3.2, 3.6)), wallb, 0.0); box("bright", O+Vector((3, -3, 0)), O+Vector((3.2, 3.2, 3.6)), wallb, 0.0); box("bceil", O+Vector((-3.2, -3, 3.6)), O+Vector((3.2, 3.2, 3.8)), WHITE, 0.0)
    bw = wood("bedw"); quilt = cloth("quilt", (0.1, 0.35, 0.8), "knit", 0.8); sheet = mat("sheet", (0.95, 0.95, 0.97), 0.7)
    BP = O+Vector((-0.8, 1.2, 0))
    box("bframe", BP+Vector((-0.85, -1.6, 0)), BP+Vector((0.85, 1.6, 0.45)), bw, 0.04); box("bhead", BP+Vector((-0.9, 1.6, 0)), BP+Vector((0.9, 1.78, 1.3)), bw, 0.06)
    box("bmatt", BP+Vector((-0.8, -1.55, 0.45)), BP+Vector((0.8, 1.55, 0.7)), sheet, 0.08, solid=False); box("bpil", BP+Vector((-0.55, 0.85, 0.68)), BP+Vector((0.55, 1.5, 0.76)), sheet, 0.04, solid=False)
    BLANK = box("blanket", BP+Vector((-0.86, -1.62, 0.55)), BP+Vector((0.86, 0.62, 0.72+0.55*0.72)), quilt, 0.1, solid=False)
    NS = BP+Vector((1.35, 1.2, 0)); box("nstand", NS+Vector((-0.35, -0.3, 0)), NS+Vector((0.35, 0.3, 0.7)), wood("nsw"), 0.03)
    from PIL import Image, ImageDraw
    def plane_img(name, path, w_, h_, loc, rot, emit=0.0):
        bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.name = name; o.scale = (w_, h_, 1)
        m = bpy.data.materials.new(name+"m"); m.use_nodes = True; nt_ = m.node_tree; b = nt_.nodes["Principled BSDF"]
        t = nt_.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(path); nt_.links.new(t.outputs["Color"], b.inputs["Base Color"])
        if emit: nt_.links.new(t.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
        o.data.materials.append(m); return o, b
    def tex(path, size, draw): im = Image.new("RGB", size, (0, 0, 0)); draw(im, ImageDraw.Draw(im)); im.save(path); return path
    def winbd(im, d):
        rr = random.Random(5); d.rectangle((0, 0, 600, 600), fill=(10, 16, 40))
        for k in range(120): x, y = rr.randint(0, 600), rr.randint(0, 350); d.ellipse((x, y, x+3, y+3), fill=(210, 220, 255))
        d.ellipse((380, 60, 470, 150), fill=(235, 238, 255))
        for k in range(7): x0 = k*90-20; h = rr.randint(150, 240); d.rectangle((x0, 600-h, x0+76, 600), fill=(24, 28, 50)); d.polygon([(x0-8, 600-h), (x0+38, 600-h-44), (x0+84, 600-h)], fill=(32, 26, 44))
    WX = O+Vector((1.4, 3.0, 2.0))
    box("bwl", O+Vector((-3, 3.0, 0)), WX+Vector((-0.75, 0.2, 1.6)), wallb, 0.0)
    box("bwr", WX+Vector((0.75, 0.0, -2.0)), O+Vector((3, 3.2, 3.6)), wallb, 0.0); box("bwb", WX+Vector((-0.75, 0, -2.0)), WX+Vector((0.75, 0.2, -0.75)), wallb, 0.0); box("bwt", WX+Vector((-0.75, 0, 0.75)), WX+Vector((0.75, 0.2, 1.6)), wallb, 0.0)
    BD, BDB = plane_img("bbd", tex(os.path.join(HERE, "winbd.png"), (600, 600), winbd), 3.0, 3.0, WX+Vector((0, 1.5, 0)), (R(90), 0, 0), 0.9)
    for k in (-1, 1): box("wfr", WX+Vector((k*0.75-0.05, -0.05, -0.75)), WX+Vector((k*0.75+0.05, 0.2, 0.75)), WHITE, 0.01, solid=False)
    box("wft", WX+Vector((-0.8, -0.05, 0.72)), WX+Vector((0.8, 0.2, 0.8)), WHITE, 0.01, solid=False); box("wfb", WX+Vector((-0.85, -0.12, -0.8)), WX+Vector((0.85, 0.2, -0.72)), WHITE, 0.01, solid=False)
    BMOON = light("bmoon", "AREA", (0.5, 0.65, 1.0), 0, WX+Vector((0, 0.5, 0.2)), 1.4); BMOON.rotation_euler = (R(-65), 0, 0)
    box("bdoor", O+Vector((2.0, -3.05, 0)), O+Vector((2.95, -2.95, 2.2)), wood("bdoorw"), 0.03, solid=False)
    # the lamps: he has a LOT of lights
    LAMPM = emit_mat("lampm", (1.0, 0.78, 0.45), 0.0); LAMPS = []
    for k, p in enumerate((NS+Vector((0.0, 0.0, 0.7)), O+Vector((2.6, 2.6, 0)), O+Vector((-2.6, -2.4, 0)), O+Vector((2.6, -1.0, 0)))):
        h_ = 0.35 if k == 0 else 1.5; cyl("lpole", 0.03, h_, p+Vector((0, 0, h_/2)), mat("lpolem", (0.2, 0.2, 0.22), 0.4), v=10)
        cyl("lshade", 0.22 if k == 0 else 0.3, 0.3, p+Vector((0, 0, h_+0.1)), LAMPM, v=24); LAMPS.append(light(f"lampl{k}", "POINT", (1.0, 0.75, 0.45), 0, p+Vector((0, 0, h_+0.05)), 0.2))
    CEIL = light("ceil", "AREA", (1.0, 0.9, 0.75), 0, O+Vector((0, 0, 3.5)), 2.5)
    DARKL = light("darkl", "AREA", (0.3, 0.42, 1.0), 0, O+Vector((0, -1.0, 3.4)), 4.0)
    # the night-light with a night-light (on the left wall, low)
    NLP = O+Vector((-2.98, -0.5, 0.45)); box("socket", NLP+Vector((0.0, -0.12, -0.15)), NLP+Vector((0.03, 0.12, 0.15)), WHITE, 0.01, solid=False)
    NLM = emit_mat("nlm", (0.3, 0.75, 1.0), 0.0); NL1 = sph("nl1", NLP+Vector((0.07, 0, 0)), (0.09, 0.11, 0.11), NLM, None, 20); NL2 = sph("nl2", NLP+Vector((0.2, 0.0, 0.0)), (0.04, 0.05, 0.05), emit_mat("nl2m", (1.0, 0.85, 0.5), 0.0), None, 16)
    NLL = light("nll", "POINT", (0.6, 0.85, 1.0), 0, NLP+Vector((0.35, 0, 0.1)), 0.1)
    # the light switch, taped
    SWP = O+Vector((1.6, -2.97, 1.2)); box("swplate", SWP+Vector((-0.1, 0.0, -0.15)), SWP+Vector((0.1, 0.03, 0.15)), WHITE, 0.01, solid=False); box("swtog", SWP+Vector((-0.03, 0.03, -0.01)), SWP+Vector((0.03, 0.08, 0.08)), WHITE, 0.01, solid=False)
    TAPE = box("tape", SWP+Vector((-0.22, 0.085, -0.04)), SWP+Vector((0.22, 0.095, 0.04)), mat("tapem", (0.95, 0.85, 0.45), 0.7), 0.0, solid=False); TAPE.rotation_euler = (0, R(-12), 0)
    tt = text3d("NO!!", SWP+Vector((0, 0.1, 0.0)), 0.07, mat("tapet", (0.8, 0.05, 0.05), 0.5)); tt.data.extrude = 0.002; tt.rotation_euler = (R(90), R(12), R(180))
    # the spider on the wall, the sock on the floor, the "10" balloon
    SPID = empty("spider", O+Vector((-2.97, 1.0, 2.3))); spm = mat("spm", (0.04, 0.04, 0.05), 0.4)
    sph("spb", (0, 0, 0), (0.05, 0.12, 0.1), spm, SPID, 12); sph("sph", (0, 0, 0.12), (0.04, 0.07, 0.07), spm, SPID, 12)
    for k in range(4):
        for s_ in (-1, 1): l_ = rbox("spl", (0.012, 0.2, 0.012), (0.02, s_*0.12, 0.05-k*0.04), spm, 0.004, SPID); l_.rotation_euler = (R(s_*(20-k*15)), 0, 0)
    for k in (-1, 1): sph("spe", (0.045, k*0.025, 0.14), (0.012, 0.012, 0.012), emit_mat("spem", (1, 0.2, 0.2), 3), SPID, 8)
    SOCK = O+Vector((0.9, -1.6, 0.0)); sm_ = cloth("sockm", (0.95, 0.3, 0.3), "knit", 0.5)
    box("sock1", SOCK+Vector((-0.08, -0.25, 0)), SOCK+Vector((0.08, 0.15, 0.06)), sm_, 0.03, solid=False); box("sock2", SOCK+Vector((-0.08, 0.05, 0)), SOCK+Vector((0.2, 0.2, 0.06)), sm_, 0.03, solid=False)
    sph("hole", SOCK+Vector((0.0, -0.1, 0.062)), (0.04, 0.05, 0.005), mat("holem", (0.02, 0.01, 0.01), 0.9), None, 12)
    gold = mat("goldb", (1.0, 0.75, 0.2), 0.15); gold.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 1.0
    t10 = text3d("10", BP+Vector((0.0, 1.85, 2.0)), 0.6, gold); t10.data.extrude = 0.06; t10.data.bevel_depth = 0.03
    # ================= SET C: classroom =================
    cfl = env.pbr("cfloor", "wood_planks_grey", (0.95, 0.85, 0.7), 0.6); cwall = env.pbr("cwall", "painted_plaster_wall", (0.75, 0.9, 0.8), 0.5)
    box("cf", C+Vector((-5, -5, -0.1)), C+Vector((5, 5, 0)), cfl, 0.0, solid=False)
    box("cb", C+Vector((-5, 5, 0)), C+Vector((5, 5.2, 4)), cwall, 0.0); box("cl", C+Vector((-5.2, -5, 0)), C+Vector((-5, 5.2, 4)), cwall, 0.0)
    box("cr1", C+Vector((5, -5, 0)), C+Vector((5.2, 1.0, 4)), cwall, 0.0); box("cr2", C+Vector((5, 2.4, 0)), C+Vector((5.2, 5.2, 4)), cwall, 0.0); box("cr3", C+Vector((5, 1.0, 2.6)), C+Vector((5.2, 2.4, 4)), cwall, 0.0)
    box("cboard", C+Vector((-2.5, 4.9, 1.2)), C+Vector((2.5, 5.0, 3.0)), mat("chalk", (0.1, 0.25, 0.18), 0.8), 0.02, solid=False)
    ct = text3d("2 + 2 = ?", C+Vector((-0.5, 4.88, 2.2)), 0.45, mat("chalkt", (0.95, 0.95, 0.9), 0.9)); ct.data.extrude = 0.003
    for (wx, wz) in ((-3.5, 1.6),):
        box("cwin", C+Vector((-5.05, -3, 1.2)), C+Vector((-5.0, 1, 3.0)), emit_mat("cwinm", (0.8, 0.92, 1.0), 2.0), 0.0, solid=False)
    CSUN = light("csun", "AREA", (1.0, 0.95, 0.85), 0, C+Vector((-4.5, -1, 2.6)), 3.0); CSUN.rotation_euler = (0, R(-70), 0)
    CFILL = light("cfill", "AREA", (1.0, 0.97, 0.92), 0, C+Vector((0, -3, 3.8)), 5.0); CFILL.rotation_euler = (R(25), 0, 0)
    dw = wood("desk")
    DESKS = [C+Vector((x, y, 0)) for x in (-1.8, 0.0, 1.8) for y in (-1.2, 1.0)]
    for d_ in DESKS:
        box("dtop", d_+Vector((-0.6, -0.4, 0.95)), d_+Vector((0.6, 0.4, 1.02)), dw, 0.02, solid=False)
        for x in (-0.55, 0.5):
            for y in (-0.35, 0.3): box("dleg", d_+Vector((x, y, 0)), d_+Vector((x+0.05, y+0.05, 0.95)), dw, 0.01, solid=False)
        box("dseat", d_+Vector((-0.35, -1.1, 0.0)), d_+Vector((0.35, -0.5, 0.54)), mat("seatm", (0.3, 0.5, 0.85), 0.5), 0.02, solid=False)
    box("paper", DESKS[3]+Vector((-0.25, -0.2, 1.02)), DESKS[3]+Vector((0.25, 0.15, 1.025)), WHITE, 0.0, solid=False)
    # ================= CAST =================
    KID = noob_full("kid"); KID.root.scale = (0.72,)*3
    MOM = RChar("mom", (0.86, 0.64, 0.47), (0.55, 0.75, 0.95), (0.85, 0.85, 0.9), "npc"); dress(MOM, cloth("momr", (0.55, 0.75, 0.95), "knit", 0.8), cloth("momp", (0.85, 0.85, 0.9), "knit", 0.8)); add_hair(MOM, "long"); MOM.root.scale = (0.85,)*3
    BEN = RChar("ben", (0.92, 0.72, 0.56), (0.95, 0.55, 0.2), (0.25, 0.3, 0.5), "npc"); dress(BEN, cloth("bens", (0.95, 0.55, 0.2), "knit", 0.8), cloth("benp", (0.25, 0.3, 0.5), "denim")); add_hair(BEN, "messy"); BEN.root.scale = (0.72,)*3
    hat = bpy.data.meshes.new("hat"); import bmesh; bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=20, radius1=0.2, radius2=0.0, depth=0.45); bm.to_mesh(hat); bm.free()
    HAT = bpy.data.objects.new("hat", hat); sc.collection.objects.link(HAT); HAT.data.materials.append(mat("hatm", (0.3, 0.7, 1.0), 0.4)); HAT.parent = BEN.head; HAT.location = (0.05, 0, HH/2+0.25); HAT.rotation_euler = (0, R(12), 0)
    LILY = RChar("lily", (0.62, 0.42, 0.3), (0.98, 0.85, 0.3), (0.85, 0.4, 0.6), "npc"); dress(LILY, cloth("lis", (0.98, 0.85, 0.3), "knit", 0.8), cloth("lip", (0.85, 0.4, 0.6), "knit")); add_hair(LILY, "pig"); LILY.root.scale = (0.72,)*3
    THEO = RChar("theo", (0.95, 0.8, 0.68), (0.4, 0.75, 0.5), (0.3, 0.3, 0.35), "npc"); dress(THEO, cloth("ths", (0.4, 0.75, 0.5), "knit", 0.8), cloth("thp", (0.3, 0.3, 0.35), "denim")); add_hair(THEO, "spiky"); THEO.root.scale = (0.72,)*3
    SAM = RChar("sam", (0.86, 0.64, 0.47), (0.6, 0.4, 0.85), (0.3, 0.35, 0.4), "npc"); dress(SAM, cloth("sas", (0.6, 0.4, 0.85), "knit", 0.8), cloth("sap", (0.3, 0.35, 0.4), "denim")); add_hair(SAM, "afro"); SAM.root.scale = (0.72,)*3
    box("tag", (-0.32, -0.27, -0.05), (0.32, -0.25, 0.3), WHITE, 0.02, parent=SAM.torso, solid=False)
    TAGT = text3d("SAM", (0, -0.285, 0.1), 0.22, mat("tagt", (0.1, 0.1, 0.5), 0.6), parent=SAM.torso); TAGT.data.extrude = 0.002
    text3d("HELLO, I'M", (0, -0.285, 0.24), 0.07, mat("tagr", (0.85, 0.1, 0.1), 0.6), parent=SAM.torso).data.extrude = 0.002
    TEACH = RChar("teach", (0.75, 0.55, 0.42), (0.35, 0.4, 0.7), (0.3, 0.3, 0.3), "npc"); dress(TEACH, cloth("tes", (0.35, 0.4, 0.7), "knit", 0.8), cloth("tep", (0.3, 0.3, 0.3), "denim")); add_hair(TEACH, "bob", col=(0.35, 0.22, 0.12)); TEACH.root.scale = (0.85,)*3
    KID2 = RChar("kid2", (0.86, 0.64, 0.47), (0.9, 0.3, 0.3), (0.3, 0.3, 0.5), "npc"); dress(KID2, cloth("k2s", (0.9, 0.3, 0.3), "knit", 0.8), cloth("k2p", (0.3, 0.3, 0.5), "denim")); add_hair(KID2, "blue"); KID2.root.scale = (0.72,)*3
    # ---- shadows: flat, matte-black cut-outs of their owners (with little white eyes when they stand up) ----
    SHM = mat("shadowm", (0.004, 0.004, 0.006), 1.0); SHM.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.0
    EYEM = emit_mat("sheye", (1, 1, 1), 2.0)
    def make_shadow(name, build):
        ch = build(name)
        for o in kids(ch.root):
            if o.type in ("MESH", "FONT"): o.data.materials.clear(); o.data.materials.append(SHM); o.visible_shadow = False
        eyes = []
        for x in (-0.1, 0.1): e = sph(name+"eye", (x, -HR-0.02, 0.05), (0.045, 0.02, 0.07), EYEM, ch.head, 12); e.visible_shadow = False; eyes.append(e)
        ch.eyes = eyes; return ch
    SHK = make_shadow("shk", lambda n: noob_full(n))
    def _ben(n): c = RChar(n, (0, 0, 0), (0, 0, 0), (0, 0, 0), "npc"); add_hair(c, "messy"); return c
    def _lily(n): c = RChar(n, (0, 0, 0), (0, 0, 0), (0, 0, 0), "npc"); add_hair(c, "pig"); return c
    def _theo(n): c = RChar(n, (0, 0, 0), (0, 0, 0), (0, 0, 0), "npc"); add_hair(c, "spiky"); return c
    def _sam(n): c = RChar(n, (0, 0, 0), (0, 0, 0), (0, 0, 0), "npc"); add_hair(c, "afro"); return c
    SHB = make_shadow("shb", _ben); SHL = make_shadow("shl", _lily); SHT = make_shadow("sht", _theo); SHS = make_shadow("shs", _sam)
    SHADOWS = (SHK, SHB, SHL, SHT, SHS)
    for s_ in SHADOWS: s_.root.scale = (0.72, 0.72, 0.72)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24
    CAST = (KID, MOM, BEN, LILY, THEO, SAM, TEACH, KID2)

    def amp(t): f = min(int(t*FPS), len(AMP)-1); return AMP[f] if f >= 0 else 0.0
    def push(a, b, u): return Vector(a).lerp(Vector(b), ease(u))
    def yaw_to(a, b): v = Vector(tuple(b)[:2])-Vector(tuple(a)[:2]); return math.degrees(math.atan2(v.x, -v.y))
    def orbit(c, r, a0, a1, u, z, tz=None):
        a = R(lerp(a0, a1, ease(u))); c = Vector(c); return c+Vector((r*math.sin(a), -r*math.cos(a), z)), c+Vector((0, 0, tz if tz is not None else z))
    def face(ch, expr, t, seed, talk=0.0):
        ch.set_expr(expr); ch.mouth(talk if talk > 0.12 else 0.0, blink(t, seed) and expr not in ("sleep", "creepy"))
    def shadow(sh, loc, up, lie_yaw, t, seed=0, base=None, walk=0.0, head=None, eyes=True, yaw=None, react=None, react_t0=0.0, mirror=None):
        """up 0 = lying flat on the floor (feet at loc, body toward lie_yaw), 1 = standing. A thin black cut-out."""
        if mirror is not None:   # copy the owner's pose
            sh.root.location = Vector(loc)+Vector((0, 0, 0.012)); sh.body.location = mirror.body.location; sh.body.rotation_euler = mirror.body.rotation_euler
            for s in ("L", "R"): sh.arm[s].rotation_euler = mirror.arm[s].rotation_euler; sh.leg[s].rotation_euler = mirror.leg[s].rotation_euler
            sh.neck.rotation_euler = mirror.neck.rotation_euler
        else:
            act(sh, t, tuple(Vector(loc)+Vector((0, 0, 0.012))), yaw if yaw is not None else lie_yaw, base=base, walk=walk, head=head, seed=seed, energy=0.6, react=react, react_t0=react_t0)
        u = max(0.0, min(1.0, up))
        sh.root.rotation_euler = (R(-90*(1-u)), 0, R(yaw if (yaw is not None and u > 0.99) else lie_yaw))
        sh.root.scale = (0.72, 0.72*lerp(0.04, 0.12, u), 0.72*lerp(1.45, 1.0, u))
        for e in sh.eyes: e.hide_render = not eyes
    def eyes_blink(sh, t, seed):
        b = blink(t, seed); [setattr(e, "scale", (0.045, 0.02, 0.01 if b else 0.07)) for e in sh.eyes]
    SID = Vector((-3.0, 4.0, 0.18))
    TDESK = DESKS[3]; TSEAT = TDESK+Vector((0, -0.8, 0)); CDOOR = C+Vector((5.0, 1.7, 0))

    def frame(t):
        for ch in CAST+SHADOWS: ch.root.location = FAR
        for ch in CAST: set_shadow(ch, True)
        for o in (HOOKL, BMOON, CEIL, DARKL, NLL, CSUN, CFILL, *LAMPS): o.data.energy = 0
        estr(LAMPM, 0); estr(NLM, 0); estr(bpy.data.materials["nl2m"], 0); estr(LITWIN, 0); HOOKL.location = (1.0, 3.5, 5.0)
        SPID.location = O+Vector((-2.97, 1.0, 2.3)); SAM.root.location = FAR
        isday = (4.85 <= t < 17.0)
        sc.world = day if isday else night
        sun.data.energy = 3.2 if isday else 0.12; sun.data.color = (1.0, 0.95, 0.85) if isday else (0.5, 0.6, 1.0); sun.rotation_euler = (R(45), 0, R(160)) if isday else (R(55), 0, R(150))
        for l_, m_ in lamps: l_.energy = 0 if isday else 160; estr(m_, 0.3 if isday else 6.0)
        estr(bpy.data.materials["moonm"], 0 if isday else 5.0)
        fstop = 0; fill = 0.0; shake = 0.012; lens = 30; tk = amp(t)
        def room(on=1.0, moon=0.0):   # bedroom lights
            for l_ in LAMPS: l_.data.energy = 45*on
            DARKL.data.energy = 0 if on > 0 else (90 if moon > 50 else 0); CEIL.data.energy = 220*on; estr(LAMPM, 4.0*on); estr(NLM, 1.2*on); estr(bpy.data.materials["nl2m"], 5.0*on); NLL.data.energy = 8*on; BMOON.data.energy = moon
        # ======== HOOK: the street lamp. his shadow turns its head ========
        if t < 2.1:
            HOOKL.data.energy = 3000; set_shadow(KID, False)
            act(KID, t, tuple(SID), 0, seed=1, energy=0.4); face(KID, "neutral", t, 1)
            shadow(SHK, SID, 0.0, 90, t, mirror=KID, eyes=False)
            u = ramp(t, 0, 2.1); loc = push(SID+Vector((-1.5, -5.0, 4.8)), SID+Vector((-1.0, -2.9, 3.0)), u); tgt = SID+Vector((-0.9, 0, 0.5)); lens = lerp(20, 24, u)
        elif t < 4.85:   # "your shadow decides... if it stays with you." — low on the shadow: its head turns to us, eyes open
            HOOKL.data.energy = 3000; set_shadow(KID, False)
            act(KID, t, tuple(SID), 0, seed=1, energy=0.4); face(KID, "neutral", t, 1)
            shadow(SHK, SID, 0.0, 90, t, mirror=KID, eyes=t > 3.55)
            SHK.neck.rotation_euler = (0, 0, R(-35*ease(ramp(t, 2.3, 3.3))))
            eyes_blink(SHK, t, 4)
            u = ramp(t, 2.1, 4.85); loc = push(SID+Vector((-2.7, -1.8, 1.4)), SID+Vector((-2.5, -1.2, 1.05)), u); tgt = SID+Vector((-2.2, 0, 0.0)); lens = 24; fstop = 2.8
        elif t < 7.45:   # "Kids whose shadow leaves... forget their own name." — Sam's shadow stands up and walks off. his name tag empties.
            set_shadow(SAM, False)
            sp = Vector((6.0, 4.2, 0.18)); act(SAM, t, tuple(sp), 0, seed=9, energy=0.4); face(SAM, "happy" if t < 6.0 else "neutral", t, 9)
            up = ease(ramp(t, 4.9, 5.7)); wk = ramp(t, 5.7, 7.45)
            shadow(SHS, sp+Vector((0.7+3.0*wk, 0.4, 0)), up, 0, t, seed=19, walk=3.0 if wk > 0 else 0, yaw=-90 if wk > 0 else 0, eyes=True)
            n = 3-int(3*ramp(t, 5.8, 7.0)); TAGT.data.body = "SAM"[:n] if n > 0 else " "
            u = ramp(t, 4.85, 7.45); loc = push(sp+Vector((-0.4, -4.4, 1.5)), sp+Vector((0.2, -3.8, 1.4)), u); tgt = sp+Vector((1.1, 0.5, 0.9)); lens = 20
        # ======== THE WORLD (day) ========
        elif t < 8.83:   # "Ben's shadow left at his party." — it walks away across the lawn, past the balloons
            set_shadow(BEN, False); bp = Vector((PX+0.2, 6.4, 0.06))
            act(BEN, t, tuple(bp), 0, react="cheer", react_t0=7.5, seed=3); face(BEN, "happy", t, 3)
            wk = ramp(t, 7.46, 8.83); shadow(SHB, bp+Vector((1.0+2.4*wk, 0.6, 0)), 1.0, 0, t, seed=13, walk=3.0, yaw=-90)
            act(KID2, t, (PX-1.4, 6.6, 0.06), 20, react="cheer", react_t0=7.6, seed=4); face(KID2, "happy", t, 4)
            u = ramp(t, 7.46, 8.83); loc = push(bp+Vector((0.2, -3.8, 1.4)), bp+Vector((0.7, -3.1, 1.3)), u); tgt = bp+Vector((1.4, 0.4, 1.0)); lens = 20
        elif t < 10.9:   # "Now everyone just calls him 'Hey, you.'" — he turns; no shadow under him. he doesn't know his name.
            set_shadow(BEN, False); bp = Vector((PX+0.6, 4.2, 0.18))
            act(BEN, t, tuple(bp), 0, react="shrug" if t > 10.1 else None, react_t0=10.15, seed=3); face(BEN, "neutral" if t < 10.1 else "shock", t, 3)
            act(KID2, t, (PX-1.5, 3.6, 0.18), 60, base={"armR": (-95, 0, 6)}, talk=tk if t > 10.0 else 0, seed=4); face(KID2, "happy", t, 4, talk=tk if t > 10.0 else 0)
            u = ramp(t, 8.83, 10.9); loc = push(bp+Vector((0.4, -3.2, 1.0)), bp+Vector((0.2, -2.5, 1.0)), u); tgt = bp+Vector((-0.4, 0.2, 0.8)); lens = 22
        elif t < 12.3:   # "Lily still waves at hers." — she waves across the street
            set_shadow(LILY, False); lp = Vector((-9.0, -4.2, 0.18))
            act(LILY, t, tuple(lp), 180, react="wave", react_t0=11.0, seed=5); face(LILY, "happy", t, 5)
            shadow(SHL, Vector((-9.6, 6.2, 0.06)), 1.0, 0, t, seed=15, yaw=0)
            u = ramp(t, 10.9, 12.3)
            loc = push(lp+Vector((2.4, 2.8, 1.4)), lp+Vector((2.0, 2.3, 1.35)), u); tgt = lp+Vector((0, 0, 1.1)); lens = 24
        elif t < 13.7:   # "It never waves back." — over her shoulder: it just stands there. it blinks.
            set_shadow(LILY, False); lp = Vector((-9.0, -4.2, 0.18))
            act(LILY, t, tuple(lp), 180, react="wave", react_t0=11.0, seed=5); face(LILY, "happy", t, 5)
            sp = Vector((-9.6, 6.2, 0.06)); shadow(SHL, sp, 1.0, 0, t, seed=15, yaw=0, base={"armL": (-3, 0, -3), "armR": (-3, 0, 3)}); eyes_blink(SHL, t, 7)
            u = ramp(t, 12.3, 13.7); loc = push(lp+Vector((0.9, -2.4, 1.9)), lp+Vector((0.8, -1.8, 1.85)), u); tgt = sp+Vector((0, 0, 1.0)); lens = lerp(30, 40, u)
        elif t < 15.12:  # "Theo's left during math class." — classroom; his shadow peels off the floor
            CSUN.data.energy = 500; CFILL.data.energy = 300; fill = 0.3; set_shadow(THEO, False)
            act(THEO, t, tuple(TSEAT+Vector((0, 0, 0.0))), 180, legs=(-90, -90), base={"armR": (-60+8*math.sin(t*9), 0, -10)}, head=(15, 0, 0), seed=6); face(THEO, "happy", t, 6)
            up = ease(ramp(t, 13.8, 14.9)); shadow(SHT, TSEAT+Vector((-0.9, -0.2, 0)), up, 180, t, seed=16, yaw=0, eyes=True)
            act(TEACH, t, tuple(C+Vector((1.5, 4.2, 0))), 0, base={"armR": (-120, 0, 10)}, seed=7); face(TEACH, "happy", t, 7)
            for k, d_ in enumerate((DESKS[0], DESKS[4])):
                act(KID2 if k == 0 else SAM, t, tuple(d_+Vector((0, -0.8, 0))), 180, legs=(-90, -90), base={"armR": (-55, 0, -8)}, head=(15, 0, 0), seed=20+k); face(KID2 if k == 0 else SAM, "neutral", t, 20+k)
            SAM.root.scale = (0.72,)*3; TAGT.data.body = "SAM"
            u = ramp(t, 13.71, 15.12); loc = push(C+Vector((-3.0, 3.6, 2.5)), C+Vector((-2.4, 3.0, 2.2)), u); tgt = TSEAT+Vector((-0.6, -0.4, 0.8)); lens = 22
        elif t < 16.95:  # "Nobody noticed. Not even Theo." — it strolls out the door behind him; he keeps writing, happy
            CSUN.data.energy = 500; CFILL.data.energy = 300; fill = 0.4; set_shadow(THEO, False)
            act(THEO, t, tuple(TSEAT), 180, legs=(-90, -90), base={"armR": (-60+8*math.sin(t*9), 0, -10)}, head=(15, 0, 0), seed=6); face(THEO, "happy", t, 6)
            wk = ramp(t, 15.12, 16.6); sp = (TSEAT+Vector((-0.9, 0, 0))).lerp(CDOOR+Vector((0.3, 0, 0)), wk)
            shadow(SHT, sp, 1.0, 0, t, seed=16, walk=3.0, yaw=yaw_to(TSEAT, CDOOR)+0 if wk < 1 else -90)
            if t < 16.0:
                loc = push(TSEAT+Vector((-1.2, 2.6, 1.7)), TSEAT+Vector((-0.8, 2.2, 1.6)), ramp(t, 15.12, 16.0)); tgt = TSEAT+Vector((1.6, -0.6, 1.0)); lens = 20
            else:
                loc = push(TSEAT+Vector((-0.2, 1.3, 1.4)), TSEAT+Vector((-0.1, 1.0, 1.45)), ramp(t, 16.0, 16.95)); tgt = TSEAT+Vector((0, 0, 1.5)); lens = 30; fstop = 2.6
        # ======== THE RULE (night) ========
        elif t < 18.37:  # "There's only one rule." — the street at night, one house with EVERY window lit
            estr(LITWIN, 5.0)
            u = ramp(t, 16.95, 18.37); loc = push((5.0, -6.0, 3.0), (3.0, -3.0, 3.4), u); tgt = (0, 10, 4.0); lens = 22
        elif t < 21.1:   # "On your birthday night... never turn off the lights." — the light switch, taped: NO!!
            room(1.0); fill = 0.5
            u = ramp(t, 18.37, 21.1); loc = push(SWP+Vector((-0.5, 1.7, 0.3)), SWP+Vector((-0.25, 1.0, 0.1)), u); tgt = SWP+Vector((0, 0.08, 0)); lens = 38; fstop = 2.4
        # ======== THE WEAK HERO ========
        elif t < 21.6:   # "Me?" — in the bright bedroom, every lamp on
            room(1.0); kp = BP+Vector((0.8, -2.0, 0))
            act(KID, t, tuple(kp), 0, head=(0, 0, 15), seed=1); face(KID, "happy", t, 1)
            u = eout(ramp(t, 21.12, 21.45)); loc = push(kp+Vector((1.2, -3.4, 1.5)), kp+Vector((0.3, -2.0, 1.45)), u); tgt = kp+Vector((0, 0, 1.35)); lens = 26
        elif t < 23.06:  # "I'm scared of everything." — he shivers, eyes darting
            room(1.0); kp = BP+Vector((0.8, -2.0, 0))
            act(KID, t, tuple(kp), 0, base={"armL": (-20, 0, -15), "armR": (-20, 0, 15)}, head=(0, 0, 25*math.sin(t*5)), seed=1); KID.body.rotation_euler[1] += R(2*math.sin(t*40)); face(KID, "scared", t, 1)
            u = ramp(t, 21.6, 23.06); loc, tgt = orbit(kp, 2.2, -20, 15, u, 1.4, 1.25); lens = 26
        elif t < 23.84:  # "Spiders." — the spider on the wall; he jumps
            room(1.0); SPID.location = O+Vector((-2.97, 1.0, 2.3-0.3*ramp(t, 23.06, 23.84)))
            u = ramp(t, 23.06, 23.84); loc = push(O+Vector((-2.0, 1.0, 2.2)), O+Vector((-2.4, 1.0, 2.2)), u); tgt = SPID.location; lens = 34; fstop = 2.4
        elif t < 24.38:  # "Thunder." — a white flash at the window, he flinches
            room(1.0); kp = BP+Vector((0.8, -2.0, 0)); fl = math.exp(-((t-23.95)/0.08)**2)+0.6*math.exp(-((t-24.15)/0.05)**2); BMOON.data.energy = 3000*fl
            act(KID, t, tuple(kp), 0, react="flinch", react_t0=23.9, seed=1); face(KID, "shock", t, 1)
            loc = kp+Vector((0.4, -1.9, 1.35)); tgt = kp+Vector((0, 0, 1.3)); lens = 26; shake = 0.012+0.05*fl
        elif t < 25.39:  # "Socks with holes." — low on the sock. ew.
            room(1.0)
            u = ramp(t, 24.38, 25.39); loc = push(SOCK+Vector((0.4, -0.9, 0.45)), SOCK+Vector((0.2, -0.55, 0.3)), u); tgt = SOCK+Vector((0, -0.05, 0.03)); lens = 30; fstop = 2.2
        elif t < 27.2:   # "But most of all... the dark." — he hugs the lamp. slow push.
            room(1.0); lp = O+Vector((2.6, 2.6, 0)); kp = lp+Vector((-0.55, -0.2, 0))
            act(KID, t, tuple(kp), 0, base={"armL": (-20, 0, -10), "armR": (-60, 0, 35)}, seed=1); face(KID, "scared", t, 1)
            u = ramp(t, 25.39, 27.2); loc = push(kp+Vector((0.1, -2.3, 1.5)), kp+Vector((0.1, -1.6, 1.45)), u); tgt = kp+Vector((0.25, 0, 1.25)); lens = 26
        elif t < 28.7:   # "My night-light has a night-light."
            room(1.0)
            u = ramp(t, 27.2, 28.7); loc = push(NLP+Vector((1.1, -0.6, 0.35)), NLP+Vector((0.75, -0.35, 0.2)), u); tgt = NLP+Vector((0.1, 0, 0)); lens = 32; fstop = 2.4
        # ======== MOM'S LINE ========
        elif t < 31.6:   # "Mom always says: a shadow can only leave you in the dark."
            room(0.6); fill = 0.5
            lp = BP+Vector((0, 1.25-2.65*0.72, 0.7+0.25*0.72)); KID.pose(tuple(lp), 0, armL=(0, 0, -4), armR=(0, 0, 4), lean=-90); face(KID, "tender", t, 1)
            mp = BP+Vector((1.05, 0.25, 0)); act(MOM, t, tuple(mp), -90, base={"armL": (-55, 0, 8), "armR": (-35, 0, -8)}, head=(12, 0, 0), talk=tk if t > 29.5 else 0, seed=3); face(MOM, "tender" if t < 30.9 else "neutral", t, 3, talk=tk if t > 29.5 else 0)
            if t < 30.3: u = ramp(t, 28.7, 30.3); loc = push(BP+Vector((-1.9, -2.6, 2.4)), BP+Vector((-1.6, -2.1, 2.2)), u); tgt = BP+Vector((0.6, 0.4, 1.3)); lens = 22
            else: u = ramp(t, 30.3, 31.6); loc = push(mp+Vector((-2.1, -1.4, 1.55)), mp+Vector((-1.6, -1.0, 1.6)), u); tgt = mp+Vector((0, 0, 1.8)); lens = 30; fstop = 2.6
        # ======== THE NIGHT ========
        elif t < 34.82:  # "Then, on my tenth birthday... the power went out." — party hat, the 10 balloon... CLICK. dark.
            off = t >= 33.94; room(0.0 if off else 0.8, moon=60 if off else 0); fill = 0.0 if off else 0.4
            sp = BP+Vector((0.0, -0.9, 0.7)); act(KID, t, tuple(sp), 0, legs=(-90, -90), base={"armL": (-30, 0, -10), "armR": (-30, 0, 10)}, seed=1); face(KID, "happy" if not off else "shock", t, 1)
            u = ramp(t, 31.6, 34.82); loc = push(BP+Vector((0.6, -3.7, 1.9)), BP+Vector((0.4, -3.1, 1.8)), u); tgt = BP+Vector((0, -0.3, 1.4)); lens = 22; shake = 0.012+(0.04 if 33.94 <= t < 34.1 else 0)
        elif t < 35.82:  # "Total darkness." — almost black; two scared eyes
            room(0.0, moon=8); fill = 0.02
            sp = BP+Vector((0.0, -0.9, 0.7)); act(KID, t, tuple(sp), 0, legs=(-90, -90), base={"armL": (-30, 0, -10), "armR": (-30, 0, 10)}, seed=1); face(KID, "scared", t, 1)
            loc = sp+Vector((0.1, -1.5, 1.75)); tgt = sp+Vector((0, 0, 1.65)); lens = 30
        elif t < 38.14:  # "And I felt it... peeling off my feet." — at floor level: the shadow lifts off, slowly
            room(0.0, moon=150); fill = 0.9; set_shadow(KID, False); DARKL.data.energy = 300
            sp = BP+Vector((0.0, -0.9, 0.7)); act(KID, t, tuple(sp), 0, legs=(-90, -90), base={"armL": (-30, 0, -10), "armR": (-30, 0, 10)}, seed=1); face(KID, "scared", t, 1)
            fp = BP+Vector((0.0, -1.75, 0.0)); up = 0.55*ease(ramp(t, 36.0, 37.9))
            shadow(SHK, fp, up, 180, t, seed=11, eyes=False)
            u = ramp(t, 35.82, 38.14); loc = push(fp+Vector((2.6, -0.5, 1.3)), fp+Vector((2.3, -0.6, 1.15)), u); tgt = fp+Vector((0, -0.7, 0.4)); lens = 22
        elif t < 41.18:  # "I squeezed my eyes shut. I hugged my knees. I waited." — he's a ball, shaking
            room(0.0, moon=70); fill = 0.15; set_shadow(KID, False)
            sp = BP+Vector((0.0, -0.9, 0.7)); KID.pose(tuple(sp), 0, armL=(-70, 0, 25), armR=(-70, 0, -25), legL=-60, legR=-60, lean=22, head=(25, 0, 0), roll=2*math.sin(t*35)); face(KID, "sleep", t, 1)
            fp = BP+Vector((0.0, -1.75, 0.0)); shadow(SHK, fp, 0.4+0.08*math.sin(t*3), 180, t, seed=11, eyes=False)
            u = ramp(t, 38.14, 41.18); loc, tgt = orbit(sp, 2.9, -40, -20, u, 1.0, 0.55); lens = 26
        elif t < 42.94:  # "But it didn't leave. It couldn't." — it stands, turns its head left... right... lost
            room(0.0, moon=90); fill = 0.1; set_shadow(KID, False)
            sp = BP+Vector((0.0, -0.9, 0.7)); KID.pose(tuple(sp), 0, armL=(-70, 0, 25), armR=(-70, 0, -25), legL=-60, legR=-60, lean=22, head=(25, 0, 0)); face(KID, "sleep", t, 1)
            fp = BP+Vector((0.0, -1.75, 0.0)); shadow(SHK, fp+Vector((0, -0.4*ease(ramp(t, 41.2, 41.8)), 0)), ease(ramp(t, 41.18, 41.7))*0.45+0.55, 180, t, seed=11, yaw=75, head=(0, 0, 40*math.sin((t-41.2)*2.5)), eyes=True)
            u = ramp(t, 41.18, 42.94); loc = push(fp+Vector((2.4, -1.2, 1.2)), fp+Vector((2.1, -0.9, 1.2)), u); tgt = fp+Vector((0, -0.4, 1.0)); lens = 22
        elif t < 47.52:  # "...so my shadow had never been in it. It didn't know the way out." — it gropes along the wall, bumps, tries the door the wrong way
            room(0.0, moon=110); fill = 0.1; set_shadow(KID, False)
            sp = BP+Vector((0.0, -0.9, 0.7)); KID.pose(tuple(sp), 0, armL=(-70, 0, 25), armR=(-70, 0, -25), legL=-60, legR=-60, lean=22, head=(25, 0, 0)); face(KID, "sleep", t, 1)
            path = [BP+Vector((0, -2.15, 0)), O+Vector((1.0, -2.4, 0)), O+Vector((2.1, -2.55, 0)), O+Vector((1.2, -2.5, 0))]
            w_ = ramp(t, 42.94, 47.3)*3; i_ = min(2, int(w_)); f_ = w_-i_; p = path[i_].lerp(path[i_+1], ease(f_))
            bump = 1 if (i_ == 1 and f_ > 0.85) else 0
            shadow(SHK, p, 1.0, 180, t, seed=11, walk=2.0 if not bump else 0, yaw=(yaw_to(path[i_], path[i_+1]) if i_ < 2 else 90), base={"armL": (-90, 0, -5), "armR": (-90, 0, 5)}, react="flinch" if bump else None, react_t0=46.0)
            loc = O+Vector((0.6, 0.6, 1.7)); tgt = p+Vector((0, 0, 1.0)); lens = 22
        # ======== THE TWIST ========
        elif t < 50.05:  # "When the lights came back on... it was holding my hand." — light! they're hand in hand
            on = t >= 47.6; room(1.0 if on else 0.0, moon=0 if on else 110); fill = 0.5 if on else 0.1; set_shadow(KID, False)
            sp = BP+Vector((0.55, -1.1, 0.7)); act(KID, t, tuple(sp), 0, legs=(-90, -90), base={"armL": (-30, 0, -10), "armR": (-25, 0, 30)}, seed=1); face(KID, "sleep" if t < 48.4 else ("shock" if t < 49.3 else "happy"), t, 1)
            hp = sp+Vector((0.85, -0.25, -0.7)); shadow(SHK, hp, 1.0, 0, t, seed=11, yaw=-15, base={"armL": (-35, 0, -35), "armR": (-3, 0, 3)}); eyes_blink(SHK, t, 12)
            u = ramp(t, 47.52, 50.05); loc = push(sp+Vector((0.8, -3.4, 1.0)), sp+Vector((0.75, -2.5, 0.9)), u); tgt = sp+Vector((0.5, -0.3, lerp(0.9, 0.6, ease(ramp(u, 0.5, 1))))); lens = lerp(22, 30, u)
        elif t < 52.62:  # "I still sleep with every light on. Not for me." — every lamp on. and on the wall by his bed: his shadow, cozy
            room(1.0); fill = 0.4; set_shadow(KID, False)
            lp = BP+Vector((0, 1.25-2.65*0.72, 0.7+0.25*0.72)); KID.pose(tuple(lp), 0, armL=(0, 0, -4), armR=(0, 0, 4), lean=-90); face(KID, "tender", t, 1)
            wp = O+Vector((-2.15, 2.97, 0.0)); shadow(SHK, wp, 1.0, 0, t, seed=11, yaw=0, base={"armL": (-30, 0, -20), "armR": (-150, 0, 10) if t < 51.6 else (-30, 0, 20)}, head=(0, 12, 0)); eyes_blink(SHK, t, 12)
            u = ramp(t, 50.05, 52.62); loc = push(O+Vector((-0.2, -1.8, 2.3)), O+Vector((-0.5, -1.0, 2.1)), u); tgt = O+Vector((-1.4, 2.4, 1.0)); lens = 22
        else:            # "For him." — on the shadow's face; its eyes close, happy. (end card over this)
            room(1.0); fill = 0.4; set_shadow(KID, False)
            lp = BP+Vector((0, 1.25-2.65*0.72, 0.7+0.25*0.72)); KID.pose(tuple(lp), 0, armL=(0, 0, -4), armR=(0, 0, 4), lean=-90); face(KID, "sleep", t, 1)
            wp = O+Vector((-2.15, 2.97, 0.0)); shadow(SHK, wp, 1.0, 0, t, seed=11, yaw=0, base={"armL": (-30, 0, -20), "armR": (-30, 0, 20)}, head=(0, 18, 0))
            cl = ease(ramp(t, 53.0, 53.4)); [setattr(e, "scale", (0.045, 0.02, lerp(0.07, 0.012, cl))) for e in SHK.eyes]
            u = ramp(t, 52.62, END); loc = push(wp+Vector((0.9, -2.2, 1.5)), wp+Vector((0.6, -1.5, 1.5)), u); tgt = wp+Vector((0.0, 0, 1.4)); lens = 28
        loc = Vector(loc)+Vector((shake*math.sin(t*1.9)+0.5*shake*math.sin(t*5.3), shake*math.sin(t*1.7), shake*math.sin(t*2.3)+0.4*shake*math.sin(t*6.1)))
        cam.location = loc; cam.rotation_euler = (Vector(tgt)-loc).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = lens; cam.data.clip_start = 0.03; cam.data.clip_end = 600
        cam.data.dof.use_dof = fstop > 0; cam.data.dof.focus_distance = (Vector(tgt)-loc).length; cam.data.dof.aperture_fstop = fstop or 8
        FILL.location = loc+(Vector(tgt)-loc).normalized()*0.6+Vector((0, 0, 0.4)); FILL.rotation_euler = cam.rotation_euler; FILL.data.energy = 18*fill
        return loc, Vector(tgt)
    FILL = light("fill", "AREA", (0.75, 0.8, 1.0), 0, (0, 0, 0), 1.2)
    if mode == "stills":
        os.makedirs(os.path.join(HERE, "st"), exist_ok=True)
        for t in [float(x) for x in ARGS[1].split(",")]:
            frame(t); sc.render.filepath = os.path.join(HERE, "st", f"t{t:05.2f}.png"); bpy.ops.render.render(write_still=True)
    elif mode == "gates":
        bad = 0
        for i in range(int(END*4)):
            t = i/4; loc, tgt = frame(t); bpy.context.view_layer.update()
            for n, a, b in BOXES:
                if a.x-0.05 < loc.x < b.x+0.05 and a.y-0.05 < loc.y < b.y+0.05 and a.z-0.05 < loc.z < b.z+0.05: print(f"GATE CAMIN t={t:.2f} {n}"); bad += 1
            d = tgt-loc; hit, p, nrm, idx, ob, mw = sc.ray_cast(bpy.context.evaluated_depsgraph_get(), loc, d.normalized(), distance=max(0.0, d.length-0.6))
            if hit and not any(ob.name.startswith(c.name) for c in CAST+SHADOWS): print(f"GATE OCCL t={t:.2f} {ob.name} at {(p-loc).length:.2f}m"); bad += 1
        print("GATES", "PASS" if bad == 0 else f"FAIL {bad}")
    else:
        a, b = int(ARGS[1]), int(ARGS[2]); FR = os.environ.get("OUT", os.path.join(HERE, "fr")); os.makedirs(FR, exist_ok=True)
        for fr in range(a, b):
            out_ = os.path.join(FR, f"{fr:04d}.png")
            if os.path.exists(out_) and not os.environ.get("FORCE"): continue
            frame(fr/FPS); sc.render.filepath = out_; bpy.ops.render.render(write_still=True)
main()
