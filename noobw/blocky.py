"""Blocky (R6-style) characters in Blender — our own design, no Roblox assets. Test still: obby over lava.
python3 blocky.py <out.png> [pct] [samples]"""
import bpy, math, sys
from mathutils import Vector, Euler

def mat(name, col, rough=0.32, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = emit
    return m

def rbox(name, size, loc, m, bevel=0.06, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.object; o.name = name; o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bv = o.modifiers.new("bv", "BEVEL"); bv.width = bevel; bv.segments = 4; bv.limit_method = "NONE"
    o.data.materials.append(m); bpy.ops.object.shade_smooth()
    if parent: o.parent = parent
    return o

def face_tex(name, expr):
    """Our own simple face drawn into an image: big oval eyes + mouth per expression."""
    W, H = 256, 256; img = bpy.data.images.new(name, W, H, alpha=True); px = [0.0] * (W * H * 4)
    def dot(cx, cy, rx, ry, c):
        for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
            for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
                if 0 <= x < W and 0 <= y < H and ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                    i = (y * W + x) * 4; px[i:i + 4] = c
    K = [0.05, 0.04, 0.05, 1]; Wt = [1, 1, 1, 1]
    if expr == "shock":
        dot(85, 150, 22, 30, K); dot(171, 150, 22, 30, K); dot(91, 160, 7, 9, Wt); dot(177, 160, 7, 9, Wt); dot(128, 75, 20, 26, K)
    elif expr == "smug":
        dot(85, 145, 22, 12, K); dot(171, 145, 22, 12, K)
        for x in range(90, 170): y = int(85 - 0.004 * (x - 150) ** 2 + 0.12 * (x - 90)); dot(x, y, 4, 4, K)
    else:  # happy
        dot(85, 150, 16, 24, K); dot(171, 150, 16, 24, K); dot(90, 160, 5, 7, Wt); dot(176, 160, 5, 7, Wt)
        for x in range(90, 167): y = int(90 - 22 * math.sin(math.pi * (x - 90) / 77)); dot(x, y, 5, 5, K)
    img.pixels = px; img.pack(); return img

def face_mat(name, skin, expr):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.4
    tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = face_tex(name + "_img", expr); tex.extension = "CLIP"
    tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sp.inputs[0])
    def mr(inp, a, b):
        m_ = nt.nodes.new("ShaderNodeMapRange"); m_.inputs[1].default_value = a; m_.inputs[2].default_value = b; nt.links.new(inp, m_.inputs[0]); return m_.outputs[0]
    cb = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(mr(sp.outputs["X"], -0.31, 0.31), cb.inputs[0]); nt.links.new(mr(sp.outputs["Z"], -0.31, 0.31), cb.inputs[1])
    nt.links.new(cb.outputs[0], tex.inputs["Vector"])
    front = nt.nodes.new("ShaderNodeMath"); front.operation = "LESS_THAN"; front.inputs[1].default_value = -0.2; nt.links.new(sp.outputs["Y"], front.inputs[0])
    am = nt.nodes.new("ShaderNodeMath"); am.operation = "MULTIPLY"; nt.links.new(tex.outputs["Alpha"], am.inputs[0]); nt.links.new(front.outputs[0], am.inputs[1])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.inputs[6].default_value = (*skin, 1)
    nt.links.new(am.outputs[0], mix.inputs[0]); nt.links.new(tex.outputs["Color"], mix.inputs[7]); nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    return m

class Blocky:
    """6-part blocky avatar. root at the feet. Parts: head, torso, armL/R, legL/R (pivot at the joints)."""
    def __init__(self, name, loc, shirt, pants, skin=(1.0, 0.72, 0.02), expr="happy", hair=None, yaw=0.0):
        self.root = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(self.root); self.root.location = loc; self.root.rotation_euler = (0, 0, yaw)
        sk, sh, pa = mat(name + "skin", skin), mat(name + "shirt", shirt), mat(name + "pants", pants)
        self.torso = rbox(name + "torso", (1.0, 0.5, 1.0), (0, 0, 1.5), sh, 0.05, self.root)
        bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.36, depth=0.62, location=(0, 0, 2.36)); hd = bpy.context.object; hd.name = name + "head"
        bv = hd.modifiers.new("bv", "BEVEL"); bv.width = 0.12; bv.segments = 8; bv.limit_method = "ANGLE"
        hd.data.materials.append(sk); bpy.ops.object.shade_smooth(); hd.parent = self.root; self.head = hd
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.13, depth=0.12, location=(0, 0, 2.03)); nk = bpy.context.object; nk.data.materials.append(sk); nk.parent = self.root
        self.face = []; self.make_face(name, expr)
        self.parts = {}
        for side, x in (("L", -0.75), ("R", 0.75)):
            piv = bpy.data.objects.new(name + "arm" + side, None); bpy.context.collection.objects.link(piv); piv.parent = self.root; piv.location = (x, 0, 1.95)
            rbox(name + "armmesh" + side, (0.48, 0.48, 1.0), (0, 0, -0.45), sk if side == "L" else sk, 0.05, piv)
            rbox(name + "sleeve" + side, (0.5, 0.5, 0.35), (0, 0, -0.12), sh, 0.05, piv)
            self.parts["arm" + side] = piv
            lp = bpy.data.objects.new(name + "leg" + side, None); bpy.context.collection.objects.link(lp); lp.parent = self.root; lp.location = (x * 0.33, 0, 1.0)
            rbox(name + "legmesh" + side, (0.48, 0.5, 1.0), (0, 0, -0.5), pa, 0.05, lp); self.parts["leg" + side] = lp
        if hair:
            rbox(name + "hair", (0.68, 0.68, 0.22), (0, 0.03, 2.68), mat(name + "hairm", hair, 0.6), 0.08, self.root)
    def make_face(self, name, expr):
        for o in self.face: bpy.data.objects.remove(o)
        self.face = []; K = mat(name + "ink" + expr, (0.02, 0.02, 0.025), 0.15); Wt = mat(name + "wt" + expr, (1, 1, 1), 0.2, 0.5)
        def blob(loc, sc, m):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=24, ring_count=12, location=loc); o = bpy.context.object
            o.scale = sc; bpy.ops.object.shade_smooth(); o.data.materials.append(m); o.parent = self.head; o.location = loc; self.face.append(o); return o
        fy = -0.355
        if expr == "shock":
            for x in (-0.12, 0.12): blob((x, fy, 0.06), (0.06, 0.02, 0.085), K); blob((x + 0.02, fy - 0.012, 0.09), (0.018, 0.01, 0.022), Wt)
            blob((0, fy, -0.13), (0.06, 0.02, 0.075), K)
        elif expr == "smug":
            for x in (-0.12, 0.12): blob((x, fy, 0.05), (0.07, 0.02, 0.025), K)
            for i in range(7): u = i / 6; blob((-0.05 + 0.18 * u, fy, -0.12 + 0.06 * u * u), (0.025, 0.018, 0.022), K)
        elif expr == "sad":
            for x in (-0.12, 0.12): blob((x, fy, 0.05), (0.05, 0.02, 0.07), K); blob((x + 0.015, fy - 0.012, 0.08), (0.015, 0.01, 0.018), Wt)
            for i in range(7): u = i / 6 - 0.5; blob((0.26 * u, fy, -0.15 + 0.12 * (0.25 - u * u)), (0.025, 0.018, 0.022), K)
            blob((-0.15, fy - 0.005, -0.04), (0.025, 0.015, 0.05), mat(name + "tear", (0.4, 0.7, 1.0), 0.05, 0.4))
        else:
            for x in (-0.12, 0.12): blob((x, fy, 0.06), (0.05, 0.02, 0.075), K); blob((x + 0.015, fy - 0.012, 0.09), (0.016, 0.01, 0.02), Wt)
            for i in range(9): u = i / 8 - 0.5; blob((0.28 * u, fy, -0.11 - 0.14 * (0.25 - u * u)), (0.025, 0.018, 0.022), K)
    def pose(self, armL=0, armR=0, legL=0, legR=0, headYaw=0, lean=0):
        self.parts["armL"].rotation_euler = (math.radians(armL), 0, 0); self.parts["armR"].rotation_euler = (math.radians(armR), 0, 0)
        self.parts["legL"].rotation_euler = (math.radians(legL), 0, 0); self.parts["legR"].rotation_euler = (math.radians(legR), 0, 0)
        self.head.rotation_euler = (0, 0, math.radians(headYaw)); self.root.rotation_euler.x = math.radians(lean)

def setup(pct=50, samples=24):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
    sc.render.engine = "CYCLES"; sc.cycles.samples = samples; sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, pct
    sc.view_settings.view_transform = "Standard"; sc.view_settings.exposure = -0.3
    try: sc.view_settings.look = "Medium High Contrast"
    except Exception: pass
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes["Background"]
    sky = nt.nodes.new("ShaderNodeTexGradient"); tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (0, math.radians(-90), 0); nt.links.new(tc.outputs["Generated"], mp.inputs[0]); nt.links.new(mp.outputs[0], sky.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].color = (0.55, 0.8, 1.0, 1); ramp.color_ramp.elements[1].color = (0.18, 0.45, 0.95, 1)
    nt.links.new(sky.outputs[0], ramp.inputs[0]); nt.links.new(ramp.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1.2
    sun = bpy.data.lights.new("sun", "SUN"); sun.energy = 3.5; sun.angle = math.radians(3); so = bpy.data.objects.new("sun", sun); sc.collection.objects.link(so)
    so.rotation_euler = (math.radians(50), math.radians(10), math.radians(30))
    return sc

if __name__ == "__main__":
    out = sys.argv[1]; pct = int(sys.argv[2]) if len(sys.argv) > 2 else 50; spp = int(sys.argv[3]) if len(sys.argv) > 3 else 24
    sc = setup(pct, spp)
    # lava sea + floating obby platforms
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, -6)); lava = bpy.context.object; lava.data.materials.append(mat("lava", (1.0, 0.25, 0.02), 0.3, 1.2))
    cols = [(0.2, 0.85, 0.3), (0.95, 0.85, 0.2), (0.25, 0.55, 1.0), (0.95, 0.3, 0.5), (0.6, 0.35, 0.95)]
    for i, (x, y, z) in enumerate([(0, 0, 0), (-1.2, 6, 0.8), (2.5, 11, 1.8), (-1.5, 16, 3.0), (1.5, 21, 4.4)]):
        rbox(f"plat{i}", (4.0 if i == 0 else 2.4, 4.0 if i == 0 else 2.4, 0.6), (x, y, z - 0.3), mat(f"p{i}", cols[i], 0.35), 0.08)
    a = Blocky("noob", (-1.0, 0.3, 0), shirt=(0.15, 0.55, 1.0), pants=(0.25, 0.75, 0.3), expr="shock", yaw=math.radians(-20))
    a.pose(armL=-160, armR=-40, legL=10, legR=-10)
    b = Blocky("pro", (1.1, -0.4, 0), shirt=(0.1, 0.1, 0.12), pants=(0.12, 0.12, 0.14), skin=(1.0, 0.86, 0.7), expr="smug", hair=(0.1, 0.08, 0.06), yaw=math.radians(25))
    b.pose(armL=0, armR=-90, legL=0, legR=0, headYaw=-15)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 30
    cam.location = (1.2, -6.2, 2.4); cam.rotation_euler = (Vector((0, 2, 1.7)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = out; bpy.ops.render.render(write_still=True); print("OK")
