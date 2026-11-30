"""Obby world + our cast (Noob with orange headphones + W shirt, Pro). Builds on /home/claude/blocky/blocky.py."""
import bpy, math, sys
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blocky as B
from mathutils import Vector

def text3d(body, loc, size, m, rot=(math.radians(90), 0, 0), extrude=0.05, parent=None, align="CENTER"):
    bpy.ops.object.text_add(location=loc, rotation=rot); t = bpy.context.object; t.data.body = body; t.data.size = size; t.data.extrude = extrude
    t.data.align_x = align; t.data.align_y = "CENTER"
    try: t.data.font = bpy.data.fonts.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "Anton-Regular.ttf"), check_existing=True)
    except Exception:
        try: t.data.font = bpy.data.fonts.load("/home/claude/tv/public/Anton-Regular.ttf", check_existing=True)
        except Exception: pass
    t.data.materials.append(m)
    if parent: t.parent = parent
    return t

def make_noob(name="noob", loc=(0, 0, 0), yaw=0.0, expr="happy"):
    n = B.Blocky(name, loc, shirt=(0.08, 0.45, 1.0), pants=(0.15, 0.7, 0.2), skin=(1.0, 0.72, 0.02), expr=expr, yaw=yaw)
    orange = B.mat(name + "hp", (1.0, 0.35, 0.02), 0.35); dark = B.mat(name + "hpd", (0.05, 0.05, 0.06), 0.4)
    # headphones: band over the head + two cups
    B.rbox(name + "band", (0.72, 0.12, 0.08), (0, 0, 0.36), dark, 0.03, n.head)
    for x in (-0.36, 0.36): B.rbox(name + "cup", (0.1, 0.26, 0.3), (x, 0, 0.02), orange, 0.04, n.head)
    # W on the shirt
    text3d("W", (0, -0.27, 0.05), 0.55, B.mat(name + "wtxt", (1, 1, 1), 0.3), parent=n.torso)
    return n

def make_pro(name="pro", loc=(0, 0, 0), yaw=0.0, expr="smug"):
    p = B.Blocky(name, loc, shirt=(0.08, 0.08, 0.1), pants=(0.1, 0.1, 0.12), skin=(1.0, 0.86, 0.7), expr=expr, hair=(0.1, 0.08, 0.06), yaw=yaw)
    gold = B.mat(name + "chain", (1.0, 0.75, 0.1), 0.2)
    B.rbox(name + "chain", (0.5, 0.06, 0.06), (0, -0.27, 0.3), gold, 0.02, p.torso)
    B.rbox(name + "shades", (0.5, 0.04, 0.1), (0, -0.33, 0.08), B.mat(name + "sh", (0.02, 0.02, 0.02), 0.05), 0.02, p.head)
    return p

def grid_mat():
    m = bpy.data.materials.new("grid"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); bk = nt.nodes.new("ShaderNodeTexBrick"); bk.inputs["Scale"].default_value = 60
    bk.inputs["Color1"].default_value = (0.42, 0.44, 0.46, 1); bk.inputs["Color2"].default_value = (0.4, 0.42, 0.44, 1); bk.inputs["Mortar"].default_value = (0.3, 0.31, 0.33, 1)
    bk.offset = 0.0; nt.links.new(tc.outputs["Object"], bk.inputs["Vector"]); nt.links.new(bk.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.6; return m

def sky_world():
    sc = bpy.context.scene; w = sc.world; nt = w.node_tree; nt.nodes.clear(); N = nt.nodes; L = nt.links.new
    out = N.new("ShaderNodeOutputWorld"); bg = N.new("ShaderNodeBackground"); bg.inputs[1].default_value = 1.15
    tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Generated"], sep.inputs[0])
    ramp = N.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].color = (0.62, 0.8, 1.0, 1); ramp.color_ramp.elements[1].color = (0.12, 0.42, 1.0, 1)
    ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[1].position = 0.6
    L(sep.outputs["Z"], ramp.inputs[0])
    # puffy white clouds
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0; nz.inputs["Detail"].default_value = 3; L(tc.outputs["Generated"], nz.inputs["Vector"])
    cm = N.new("ShaderNodeMapRange"); cm.inputs[1].default_value = 0.56; cm.inputs[2].default_value = 0.66; L(nz.outputs["Fac"], cm.inputs[0])
    band = N.new("ShaderNodeMapRange"); band.inputs[1].default_value = 0.02; band.inputs[2].default_value = 0.12; L(sep.outputs["Z"], band.inputs[0])
    mk = N.new("ShaderNodeMath"); mk.operation = "MULTIPLY"; L(cm.outputs[0], mk.inputs[0]); L(band.outputs[0], mk.inputs[1])
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; L(mk.outputs[0], mx.inputs[0]); L(ramp.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (1, 1, 1, 1)
    L(mx.outputs[2], bg.inputs[0]); L(bg.outputs[0], out.inputs[0])

def checkpoint(loc, num):
    pad = B.rbox(f"cp{num}", (1.4, 1.4, 0.16), (loc[0], loc[1], loc[2] + 0.08), B.mat(f"cpm{num}", (0.55, 0.57, 0.6), 0.4), 0.03)
    text3d(str(num), (loc[0], loc[1], loc[2] + 0.17), 0.7, B.mat(f"cpt{num}", (1, 1, 1), 0.3), rot=(0, 0, 0))
    return pad

def lava_mat():
    m = bpy.data.materials.new("lava"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.35; nz.inputs["Detail"].default_value = 4
    r = nt.nodes.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].color = (0.35, 0.01, 0.0, 1); r.color_ramp.elements[1].color = (1.0, 0.32, 0.0, 1); r.color_ramp.elements[0].position = 0.35; r.color_ramp.elements[1].position = 0.7
    nt.links.new(nz.outputs["Fac"], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs["Base Color"]); nt.links.new(r.outputs[0], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 0.9; nz.inputs["Scale"].default_value = 0.9; return m

PLAT_COLS = [(0.2, 0.85, 0.3), (0.95, 0.8, 0.15), (0.25, 0.55, 1.0), (0.95, 0.3, 0.5), (0.6, 0.35, 0.95), (0.1, 0.8, 0.8)]
def build_obby():
    # classic obby: floating in the sky, neon kill bricks between stages, grey grid baseplate far below
    bpy.ops.mesh.primitive_plane_add(size=600, location=(0, 0, -40)); bp = bpy.context.object; bp.data.materials.append(grid_mat())
    neon = B.mat("killbrick", (1.0, 0.05, 0.03), 0.3, 3.0)
    for i, (x, y, z, sx) in enumerate([(0.2, 2.8, 0.15, 1.2), (-0.3, 7.8, 0.9, 1.0), (0.2, 12.3, 1.7, 1.0), (-0.5, 17.0, 2.5, 1.1)]):
        B.rbox(f"kill{i}", (sx, 1.0, 0.25), (x, y, z), neon, 0.03)
    plats = []
    path = [(0, 0, 0, 3.0), (0.8, 5.5, 0.6, 1.6), (-1.0, 10, 1.4, 1.4), (1.2, 14.5, 2.2, 1.2), (0, 19.5, 3.0, 3.2)]
    for i, (x, y, z, s) in enumerate(path):
        plats.append(B.rbox(f"plat{i}", (s, s, 0.5), (x, y, z - 0.25), B.mat(f"p{i}", PLAT_COLS[i % 6], 0.35), 0.08))
    for i, (x, y, z, s) in enumerate(path[:-1]): checkpoint((x, y, z), [98, 99, 99, 99][i] if i else 99)
    # WIN pad on the last platform
    win = B.rbox("winpad", (2.2, 2.2, 0.12), (0, 19.5, 3.06), B.mat("win", (0.2, 1.0, 0.35), 0.3, 2.5), 0.04)
    text3d("WIN", (0, 19.5 + 1.2, 4.6), 1.3, B.mat("wintxt", (1, 1, 1), 0.3, 1.5))
    # stage sign board behind the start platform
    board = B.rbox("board", (2.6, 0.2, 1.4), (-1.2, 2.2, 2.6), B.mat("boardm", (0.12, 0.12, 0.16), 0.5), 0.05)
    sign = text3d("STAGE 99", (-1.2, 2.08, 2.6), 0.62, B.mat("signtxt", (1.0, 0.85, 0.1), 0.3, 1.2))
    return dict(plats=plats, sign=sign, win=win)

def cam(loc, target, lens=32):
    c = bpy.data.objects.get("cam")
    if not c:
        c = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); bpy.context.scene.collection.objects.link(c); bpy.context.scene.camera = c
    c.data.lens = lens; c.location = loc; c.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return c

def sweat(h, n=3):
    m = B.mat("sweat", (0.45, 0.75, 1.0), 0.05, 0.3)
    for i, (x, z) in enumerate([(0.38, 0.25), (-0.4, 0.15), (0.42, -0.05)][:n]):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(x, -0.1, z)); s = bpy.context.object; s.scale = (0.05, 0.05, 0.08); s.data.materials.append(m); s.parent = h; s.location = (x, -0.1, z)
