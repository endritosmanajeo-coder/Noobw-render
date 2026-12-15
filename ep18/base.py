"""NOOB W — 'Noob vs Pro in Steal an Egg'. Whole Short: world, cast, procedural animation, cameras.
python3 noobw.py frames <start> <end>   |   python3 noobw.py stills t1,t2,...  (50% res preview)"""
import bpy, math, sys, json, os, random
import numpy as np
from mathutils import Vector, Euler
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, "/home/claude/blocky")
ARGS = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else sys.argv[1:]
import blocky as B
from world import text3d, sky_world
FPS = 30; 
mat = B.mat; rbox = B.rbox; R = math.radians
def clamp(x, a=0, b=1): return max(a, min(b, x))
def ease(x): x = clamp(x); return x*x*(3-2*x)
def eout(x): x = clamp(x); return 1-(1-x)**3
def lerp(a, b, u): return a+(b-a)*u
def vl(a, b, u): return Vector(a).lerp(Vector(b), u)
def ramp(t, a, b): return clamp((t-a)/(b-a)) if b > a else float(t >= a)


def setup(pct):
    sc = B.setup(pct, 10); sky_world(); sc.render.resolution_x, sc.render.resolution_y = 720, 1280
    sc.render.fps = FPS; sc.cycles.use_denoising = True
    sc.render.resolution_percentage = int(os.environ.get("PCT", "100")); sc.cycles.samples = int(os.environ.get("SPP", "10"))
    if os.environ.get("FAST"):
        sc.cycles.max_bounces = 2; sc.cycles.diffuse_bounces = 1; sc.cycles.glossy_bounces = 1; sc.cycles.transmission_bounces = 1; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
        sc.cycles.use_fast_gi = True; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.05
    try: sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception: pass
    sc.render.use_persistent_data = True; sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.transparent_max_bounces = 4
    sc.view_settings.exposure = -0.35
    if os.environ.get("FAST"):
        sc.cycles.max_bounces = 3; sc.cycles.diffuse_bounces = 1; sc.cycles.glossy_bounces = 1; sc.cycles.transparent_max_bounces = 3; sc.cycles.transmission_bounces = 1
        sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.08
    if os.environ.get("GPU"):
        pr = bpy.context.preferences.addons["cycles"].preferences
        for dt in ("OPTIX", "CUDA"):
            try: pr.compute_device_type = dt; pr.get_devices(); break
            except Exception: pass
        for d in pr.devices: d.use = d.type != "CPU"
        sc.cycles.device = "GPU"; sc.cycles.samples = 24
        try: sc.cycles.denoiser = "OPTIX"
        except Exception: pass
    s = bpy.data.objects["sun"]; s.data.energy = 4.0; s.rotation_euler = (R(48), R(8), R(-35))
    return sc

def sph(name, loc, sc, m, parent=None, seg=20):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=seg, ring_count=seg//2, location=(0, 0, 0)); o = bpy.context.object; o.name = name
    o.scale = sc; bpy.ops.object.shade_smooth(); o.data.materials.append(m)
    if parent: o.parent = parent
    o.location = loc; return o
def empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(e); e.parent = parent; e.location = loc; return e
def show(objs, on):
    for o in objs: o.hide_render = not on

# ---------------- CAST ----------------
INK = None
class Char:
    """Blocky R6-style avatar, rounded-square head like the Noob W logo. root at feet."""
    def __init__(self, name, skin, shirt, pants, kind):
        global INK
        INK = INK or mat("ink", (0.02, 0.02, 0.03), 0.12)
        self.name, self.kind = name, kind
        self.root = empty(name); self.body = empty(name+"body", (0, 0, 0), self.root)
        sk, sh, pa = mat(name+"sk", skin, 0.38), mat(name+"sh", shirt, 0.5), mat(name+"pa", pants, 0.55)
        self.torso = rbox(name+"torso", (1.0, 0.52, 1.0), (0, 0, 1.5), sh, 0.06, self.body)
        self.neck = empty(name+"neck", (0, 0, 2.02), self.body)
        self.head = rbox(name+"head", (0.78, 0.7, 0.68), (0, 0, 0.36), sk, 0.2, self.neck)
        self.head.modifiers["bv"].segments = 6
        self.arm, self.leg, self.hand = {}, {}, {}
        for s, x in (("L", -0.76), ("R", 0.76)):
            p = empty(name+"arm"+s, (x, 0, 1.95), self.body); rbox(name+"armm"+s, (0.48, 0.48, 1.0), (0, 0, -0.47), sk, 0.06, p)
            rbox(name+"slv"+s, (0.52, 0.52, 0.38), (0, 0, -0.14), sh, 0.06, p); self.arm[s] = p; self.hand[s] = empty(name+"hand"+s, (0, 0, -1.0), p)
            q = empty(name+"leg"+s, (x*0.34, 0, 1.0), self.body); rbox(name+"legm"+s, (0.48, 0.52, 1.0), (0, 0, -0.5), pa, 0.06, q); self.leg[s] = q
        self.ex = {}; fy = -0.352
        W = mat(name+"wt", (1, 1, 1), 0.1, 1.0)
        def eyes(tag, sy=1.0, hi=True, brow=None, sx=1.0):
            objs = []
            for x in (-0.15, 0.15):
                objs.append(sph(name+tag+"e", (x, fy, 0.06), (0.075*sx, 0.03, 0.1*sy), INK, self.head))
                if hi: objs += [sph(name+tag+"h", (x+0.025, fy-0.02, 0.06+0.04*sy), (0.026, 0.012, 0.03*min(1, sy*1.4)), W, self.head),
                                sph(name+tag+"h2", (x-0.025, fy-0.02, 0.06-0.04*sy), (0.012, 0.01, 0.014), W, self.head)]
                if brow is not None:
                    b = rbox(name+tag+"br", (0.15, 0.03, 0.035), (x, fy-0.005, 0.2), INK, 0.012, self.head); b.rotation_euler = (0, R(brow if x > 0 else -brow), 0); objs.append(b)
            return objs
        def curve(tag, w, h, z, n=9, r=0.022):
            return [sph(name+tag+"m", (w*(i/(n-1)-0.5), fy, z+h*(4*(i/(n-1)-0.5)**2-1)*-1 if False else z-h*(1-4*(i/(n-1)-0.5)**2)), (r, 0.015, r), INK, self.head, 10) for i in range(n)]
        self.ex["happy"] = eyes("ha") + curve("ha", 0.26, 0.07, -0.13)
        self.ex["shock"] = eyes("sh", 1.25, sx=1.15) + [sph(name+"shm", (0, fy, -0.17), (0.07, 0.025, 0.08), INK, self.head)]
        self.ex["lock"] = eyes("lo", 0.55, brow=-18) + curve("lo", 0.18, -0.0, -0.16, 7)
        self.ex["smug"] = eyes("sm", 0.45, brow=8) + [sph(name+"smm"+str(i), (-0.04+0.2*(i/7), fy, -0.15+0.07*(i/7)**2), (0.02, 0.015, 0.02), INK, self.head, 10) for i in range(8)]
        self.ex["sad"] = eyes("sa", 0.9, brow=14) + curve("sa", 0.2, -0.05, -0.2, 7) + [sph(name+"tear", (-0.17, fy-0.01, -0.06), (0.025, 0.015, 0.05), mat(name+"tr", (0.4, 0.75, 1), 0.05, 0.6), self.head)]
        self.ex["angry"] = eyes("an", 0.8, brow=-25) + curve("an", 0.2, -0.05, -0.18, 7)
        self.talk = sph(name+"talk", (0, fy+0.004, -0.15), (0.09, 0.02, 0.06), INK, self.head)
        self.tongue = sph(name+"tng", (0, fy-0.004, -0.18), (0.05, 0.012, 0.025), mat(name+"tg", (0.95, 0.3, 0.35), 0.3), self.talk); self.tongue.location = (0, -0.3, -0.45); self.tongue.scale = (0.55, 0.5, 0.4)
        if kind == "noob":
            pink = mat(name+"blush", (1.0, 0.45, 0.5), 0.6, 0.2)
            self.blush = [sph(name+"bl", (x, fy+0.005, -0.06), (0.06, 0.012, 0.03), pink, self.head) for x in (-0.25, 0.25)]
            org, dk = mat(name+"hp", (1.0, 0.42, 0.03), 0.3), mat(name+"hpd", (0.08, 0.08, 0.1), 0.4)
            rbox(name+"band", (0.9, 0.14, 0.1), (0, 0, 0.38), dk, 0.04, self.head)
            for x in (-0.43, 0.43): rbox(name+"cup", (0.12, 0.32, 0.36), (x, 0, 0.02), org, 0.05, self.head)
            mic = rbox(name+"mic", (0.04, 0.32, 0.04), (0.4, -0.25, -0.12), dk, 0.015, self.head); mic.rotation_euler = (0, 0, R(-28))
            sph(name+"micb", (0.33, -0.4, -0.13), (0.05, 0.05, 0.05), org, self.head)
            w = text3d("W", (0, -0.275, 0.02), 0.62, mat(name+"wtx", (1, 1, 1), 0.3), parent=self.torso); w.data.extrude = 0.04
        else:
            sh_m = mat(name+"shade", (0.01, 0.01, 0.015), 0.04)
            for x in (-0.15, 0.15): rbox(name+"lens", (0.25, 0.05, 0.15), (x, fy-0.01, 0.07), sh_m, 0.035, self.head)
            rbox(name+"bridge", (0.7, 0.04, 0.04), (0, fy-0.01, 0.12), sh_m, 0.01, self.head)
            for x in (-0.15, 0.15): rbox(name+"lhi", (0.07, 0.01, 0.03), (x-0.06, fy-0.04, 0.11), mat(name+"lh", (1, 1, 1), 0.1, 0.6), 0.005, self.head)
            rbox(name+"hair", (0.82, 0.74, 0.16), (0, 0.02, 0.33), mat(name+"hr", (0.06, 0.06, 0.07), 0.6), 0.07, self.head)
            gold = mat(name+"gold", (1.0, 0.72, 0.12), 0.12); gold.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 1.0
            bpy.ops.mesh.primitive_torus_add(major_radius=0.3, minor_radius=0.035, location=(0, 0, 0)); ch = bpy.context.object; ch.data.materials.append(gold); bpy.ops.object.shade_smooth()
            ch.parent = self.torso; ch.location = (0, -0.12, 0.42); ch.rotation_euler = (R(60), 0, 0); ch.scale = (1, 1.25, 1)
            rbox(name+"pend", (0.14, 0.04, 0.16), (0, -0.29, 0.18), gold, 0.03, self.torso)
            for x in (-0.15, 0.15): sph(name+"eyeh", (x, fy+0.01, 0.07), (0.01, 0.01, 0.01), INK, self.head)
        self.allex = [o for v in self.ex.values() for o in v]
        self.cur = None; self.set_expr("happy" if kind == "noob" else "smug")
    def set_expr(self, e):
        if e == self.cur: return
        for k, v in self.ex.items(): show(v, k == e)
        self.cur = e
    def mouth(self, amp, blink=False):
        talking = bool(amp > 0.12); self.talk.hide_render = not talking; self.tongue.hide_render = not talking
        if talking: self.talk.scale = (0.08+0.02*amp, 0.02, 0.03+0.055*min(1, amp))
        for o in self.ex[self.cur]:
            if o.name[len(self.name)+2:len(self.name)+3] == "m": o.hide_render = talking
        if self.kind == "noob":
            for o in self.ex[self.cur]:
                if o.name.startswith(self.name+self.cur[:2]+"e") or o.name.startswith(self.name+self.cur[:2]+"h"):
                    if "bz" not in o: o["bz"] = o.scale.z
                    o.scale.z = o["bz"]*(0.12 if blink else 1.0)
    def pose(self, loc, yaw=0, armL=(0, 0, 0), armR=(0, 0, 0), legL=0, legR=0, lean=0, head=(0, 0, 0), sq=1.0, bob=0, roll=0):
        self.root.location = loc; self.root.rotation_euler = (0, 0, R(yaw))
        self.body.location = (0, 0, bob); self.body.rotation_euler = (R(lean), R(roll), 0)
        self.body.scale = (1/math.sqrt(sq), 1/math.sqrt(sq), sq)
        self.arm["L"].rotation_euler = Euler([R(a) for a in armL]); self.arm["R"].rotation_euler = Euler([R(a) for a in armR])
        self.leg["L"].rotation_euler = (R(legL), 0, 0); self.leg["R"].rotation_euler = (R(legR), 0, 0)
        self.neck.rotation_euler = Euler([R(a) for a in head])

def chicken(name, m_body, scale=1.0, rainbow=False):
    root = empty(name); ob = mat(name+"bk", (1.0, 0.6, 0.05), 0.4); red = mat(name+"cm", (0.95, 0.12, 0.1), 0.4)
    rbox(name+"b", (0.6, 0.7, 0.55), (0, 0, 0.45), m_body, 0.12, root)
    h = rbox(name+"h", (0.42, 0.4, 0.42), (0, -0.3, 0.85), m_body, 0.1, root)
    rbox(name+"beak", (0.14, 0.14, 0.1), (0, -0.53, 0.82), ob, 0.03, root); rbox(name+"comb", (0.08, 0.22, 0.14), (0, -0.3, 1.1), red, 0.03, root)
    for x in (-0.12, 0.12): sph(name+"ey", (x, -0.505, 0.92), (0.04, 0.02, 0.05), INK, root)
    for x in (-0.12, 0.12): rbox(name+"lg", (0.06, 0.06, 0.2), (x, 0, 0.1), ob, 0.02, root)
    rbox(name+"wing", (0.68, 0.4, 0.3), (0, 0.05, 0.5), m_body, 0.1, root)
    if rainbow:
        halo = mat(name+"halo", (1.0, 0.85, 0.3), 0.2, 4.0)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.22, minor_radius=0.03); t = bpy.context.object; t.data.materials.append(halo); t.parent = root; t.location = (0, -0.3, 1.35)
    root.scale = (scale,)*3; return root

def rainbow_mat():
    m = bpy.data.materials.new("rainbow"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    geo = nt.nodes.new("ShaderNodeNewGeometry"); dp = nt.nodes.new("ShaderNodeVectorMath"); dp.operation = "DOT_PRODUCT"; dp.inputs[1].default_value = (0.9, 0.6, 1.4)
    nt.links.new(geo.outputs["Position"], dp.inputs[0]); mr = nt.nodes.new("ShaderNodeMath"); mr.operation = "FRACT"; nt.links.new(dp.outputs["Value"], mr.inputs[0])
    r = nt.nodes.new("ShaderNodeValToRGB"); cols = [(1, .1, .1), (1, .55, 0), (1, .95, .1), (.15, .9, .25), (.15, .5, 1), (.6, .2, 1)]
    r.color_ramp.elements[0].color = (*cols[0], 1); r.color_ramp.elements[1].color = (*cols[-1], 1); r.color_ramp.elements[1].position = 1
    for i, c in enumerate(cols[1:-1]): e = r.color_ramp.elements.new((i+1)/5); e.color = (*c, 1)
    nt.links.new(mr.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs["Base Color"]); nt.links.new(r.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 0.35
    return m

def egg_mat():
    m = bpy.data.materials.new("divine"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    nz = nt.nodes.new("ShaderNodeTexVoronoi"); nz.inputs["Scale"].default_value = 6
    r = nt.nodes.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].color = (1.0, 0.7, 0.05, 1); r.color_ramp.elements[1].color = (0.55, 0.1, 1.0, 1); r.color_ramp.elements[0].position = 0.25; r.color_ramp.elements[1].position = 0.3
    nt.links.new(nz.outputs["Distance"], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs["Base Color"]); nt.links.new(r.outputs[0], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 0.45; b.inputs["Roughness"].default_value = 0.15; return m

def voxel(o, depth=4, apply_scale=True):
    """Steal-an-Egg eggs are built from blocks: remesh to cubes."""
    if apply_scale:
        bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    m = o.modifiers.new("vox", "REMESH"); m.mode = "BLOCKS"; m.octree_depth = depth; m.scale = 0.95; m.use_remove_disconnected = False
    o.data.polygons.foreach_set("use_smooth", [False]*len(o.data.polygons)); return o

def royal_egg_mat():
    m = bpy.data.materials.new("royalegg"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sp.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value = -1.1; mr.inputs[2].default_value = 1.1; nt.links.new(sp.outputs["Z"], mr.inputs[0])
    r = nt.nodes.new("ShaderNodeValToRGB"); r.color_ramp.interpolation = "CONSTANT"; E = r.color_ramp.elements
    E[0].position = 0.0; E[0].color = (1.0, 0.72, 0.1, 1); E[1].position = 0.86; E[1].color = (1.0, 0.72, 0.1, 1)
    for p, c in ((0.3, (0.12, 0.35, 1.0)), (0.42, (0.95, 0.95, 1.0)), (0.62, (1.0, 0.72, 0.1)), (0.68, (0.12, 0.35, 1.0)), (0.8, (0.95, 0.95, 1.0))):
        e = r.color_ramp.elements.new(p); e.color = (*c, 1)
    nt.links.new(mr.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs["Base Color"]); nt.links.new(r.outputs[0], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 0.55; b.inputs["Roughness"].default_value = 0.25; b.inputs["Metallic"].default_value = 0.3; return m

def skywhale(name, body_m):
    """Our blocky take on the Royal Skywhale (purple whale, lavender belly, gold vine ornaments, gems, mossy island + tree on its back)."""
    root = empty(name); belly = mat(name+"bel", (0.72, 0.66, 0.95), 0.45)
    gold = mat(name+"gold", (0.85, 0.55, 0.2), 0.3, 0.3); pink = mat(name+"pink", (1.0, 0.3, 0.85), 0.1, 5.0); cyan = mat(name+"cyan", (0.3, 0.95, 1.0), 0.1, 5.0)
    moss = mat(name+"moss", (0.25, 0.62, 0.2), 0.8); leaf = mat(name+"leaf", (0.22, 0.55, 0.16), 0.7); leaf2 = mat(name+"leaf2", (0.3, 0.68, 0.22), 0.7); bark = mat(name+"bark", (0.45, 0.28, 0.14), 0.8)
    rbox(name+"body", (1.7, 3.2, 1.35), (0, 0, 0), body_m, 0.45, root); rbox(name+"nose", (1.4, 0.8, 1.05), (0, -1.75, -0.05), body_m, 0.4, root)
    rbox(name+"belly", (1.45, 3.4, 0.55), (0, -0.35, -0.48), belly, 0.25, root)
    rbox(name+"tail", (0.75, 1.6, 0.6), (0, 2.1, 0.35), body_m, 0.25, root)
    for sd in (-1, 1):
        fl = rbox(name+"fluke", (1.1, 0.7, 0.16), (sd*0.6, 3.0, 0.75), body_m, 0.08, root); fl.rotation_euler = (R(-15), R(sd*20), R(sd*25))
        fn = rbox(name+"fin", (1.2, 0.65, 0.15), (sd*1.2, -0.7, -0.35), body_m, 0.07, root); fn.rotation_euler = (R(15), R(-sd*30), R(sd*15))
        for k in range(4):  # gold vine ornament along the side
            g = rbox(name+"orn", (0.06, 0.7, 0.07), (sd*0.86, -1.2+0.75*k, -0.05+0.18*math.sin(k*1.7)), gold, 0.02, root); g.rotation_euler = (R(25*math.sin(k*2.1)), 0, 0)
        rbox(name+"gemp", (0.06, 0.28, 0.28), (sd*0.87, -1.15, 0.12), pink, 0.03, root).rotation_euler = (R(45), 0, 0)
        for k in range(3): rbox(name+"gemc", (0.05, 0.14, 0.14), (sd*0.87, -0.2+0.7*k, 0.28-0.1*k), cyan, 0.02, root).rotation_euler = (R(45), 0, 0)
        sph(name+"eye", (sd*0.7, -1.85, 0.08), (0.06, 0.1, 0.09), INK, root)
    rbox(name+"mossb", (1.55, 2.4, 0.3), (0, -0.2, 0.72), moss, 0.12, root)
    for k in range(7): rbox(name+"mossc", (0.5, 0.5, 0.35), (random.uniform(-0.6, 0.6), random.uniform(-1.2, 0.9), 0.85), moss, 0.12, root)
    rbox(name+"trunk", (0.35, 0.35, 1.5), (0, -0.2, 1.5), bark, 0.06, root)
    for k in range(3): r_ = rbox(name+"root", (0.12, 0.9, 0.12), (0.3*math.cos(k*2.1), -0.2+0.3*math.sin(k*2.1), 0.9), bark, 0.03, root); r_.rotation_euler = (R(60), 0, k*2.1)
    for k, (dx, dy, dz, sz) in enumerate([(0, -0.2, 2.5, 1.3), (-0.6, 0.1, 2.25, 0.9), (0.6, -0.5, 2.3, 0.9), (0.2, 0.4, 2.85, 0.85), (-0.3, -0.7, 2.8, 0.8), (0.1, -0.2, 3.2, 0.7)]):
        rbox(name+"canopy", (sz, sz, sz*0.8), (dx, dy, dz), leaf if k % 2 else leaf2, 0.25*sz, root)
    return root

def spot_mat(name, base, spot, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 5.0
    r = nt.nodes.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].color = (*spot, 1); r.color_ramp.elements[1].color = (*base, 1); r.color_ramp.elements[0].position = 0.16; r.color_ramp.elements[1].position = 0.19
    nt.links.new(vo.outputs["Distance"], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.3
    if emit: nt.links.new(r.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    return m

def sabertooth(name, m):
    """Our blocky take on a skeletal sabertooth: skull with two long fangs, spine, ribs, bony legs, tail. root at feet, faces -y."""
    root = empty(name); dark = mat(name+"sock", (0.03, 0.02, 0.05), 0.3); glow = mat(name+"eyeg", (0.4, 1.0, 1.0), 0.2, 6.0)
    rbox(name+"spine", (0.22, 1.5, 0.2), (0, 0.15, 1.05), m, 0.06, root)
    for i in range(5):
        y = -0.35+0.25*i
        for s in (-1, 1):
            rb = rbox(name+"rib", (0.09, 0.09, 0.55), (s*0.26, y, 0.85), m, 0.03, root); rb.rotation_euler = (0, R(-s*18), 0)
        rbox(name+"ribb", (0.5, 0.09, 0.08), (0, y, 0.6), m, 0.03, root)
    rbox(name+"hip", (0.55, 0.35, 0.3), (0, 0.85, 0.95), m, 0.08, root)
    for x in (-0.25, 0.25):
        for y in (-0.45, 0.8): rbox(name+"leg", (0.16, 0.16, 0.85), (x, y, 0.45), m, 0.05, root); rbox(name+"paw", (0.24, 0.3, 0.12), (x, y-0.05, 0.06), m, 0.04, root)
    for i in range(5): tl = rbox(name+"tail", (0.1, 0.24, 0.1), (0, 1.05+0.2*i, 1.0+0.12*i), m, 0.03, root)
    sk = rbox(name+"skull", (0.62, 0.62, 0.52), (0, -0.85, 1.35), m, 0.14, root)
    rbox(name+"jaw", (0.5, 0.45, 0.16), (0, -0.95, 1.06), m, 0.06, root)
    for x in (-0.15, 0.15):
        rbox(name+"sock", (0.17, 0.06, 0.15), (x, -1.15, 1.42), dark, 0.05, root); sph(name+"eg", (x, -1.17, 1.42), (0.045, 0.02, 0.045), glow, root)
        bpy.ops.mesh.primitive_cone_add(radius1=0.065, depth=0.55, location=(0, 0, 0)); f = bpy.context.object; f.data.materials.append(m); f.parent = root
        f.location = (x*0.9, -1.12, 0.98); f.rotation_euler = (R(180), 0, 0)
    rbox(name+"nose", (0.12, 0.05, 0.08), (0, -1.16, 1.28), dark, 0.03, root)
    for x in (-0.2, 0.2): rbox(name+"ear", (0.14, 0.1, 0.18), (x, -0.8, 1.66), m, 0.04, root)
    halo = mat(name+"halo", (1.0, 0.85, 0.3), 0.2, 4.0)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.3, minor_radius=0.035); t = bpy.context.object; t.data.materials.append(halo); t.parent = root; t.location = (0, -0.85, 1.95)
    return root

# ---------------- WORLD ----------------
def ground_mat(name, c1, c2, scale=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); ck = nt.nodes.new("ShaderNodeTexChecker"); ck.inputs["Scale"].default_value = scale
    ck.inputs["Color1"].default_value = (*c1, 1); ck.inputs["Color2"].default_value = (*c2, 1); nt.links.new(tc.outputs["Object"], ck.inputs["Vector"])
    nt.links.new(ck.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.8; return m
def tree(x, y, s=1.0, k=0):
    trunk = mat("trunk", (0.42, 0.25, 0.12), 0.8) if not bpy.data.materials.get("trunk") else bpy.data.materials["trunk"]
    lc = [(0.12, 0.6, 0.18), (0.18, 0.7, 0.2), (0.1, 0.5, 0.15)][k % 3]; lm = bpy.data.materials.get(f"leaf{k%3}") or mat(f"leaf{k%3}", lc, 0.7)
    rbox("tr", (0.6*s, 0.6*s, 3*s), (x, y, 1.5*s), trunk, 0.05); rbox("lf", (2.6*s, 2.6*s, 1.6*s), (x, y, 3.6*s), lm, 0.12); rbox("lf2", (1.6*s, 1.6*s, 1.0*s), (x, y, 4.8*s), lm, 0.12)

def build():
    random.seed(3)
    bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, 0)); g = bpy.context.object; g.data.materials.append(ground_mat("grass", (0.24, 0.66, 0.22), (0.27, 0.72, 0.25), 0.5))
    rbox("path", (2.6, 60, 0.04), (0, 12, 0.02), ground_mat("dirt", (0.78, 0.6, 0.38), (0.74, 0.56, 0.35), 0.8), 0.01)
    # safe zone: glowing line + faint wall + painted words
    rbox("safeline", (40, 0.25, 0.05), (0, 0, 0.04), mat("safel", (0.2, 1.0, 0.45), 0.3, 3.0), 0.01)
    wm = mat("wall", (0.3, 1.0, 0.5), 0.2, 0.12); wm.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.12; wm.blend_method = "BLEND" if hasattr(wm, "blend_method") else None
    rbox("safewall", (40, 0.05, 6), (0, 0, 3), wm, 0.01)
    text3d("SAFE ZONE", (0, -1.4, 0.06), 1.0, mat("safetx", (1, 1, 1), 0.4, 0.4), rot=(0, 0, 0), extrude=0.01)
    # forest + far nest
    for i in range(46):
        side = random.choice((-1, 1)); x = side*random.uniform(3.2, 18); y = random.uniform(3, 42)
        if (x+5)**2+(y-21)**2 < 30: continue
        tree(x, y, random.uniform(0.8, 1.3), i)
    nest = ground_mat("nest", (0.45, 0.28, 0.12), (0.55, 0.36, 0.16), 6.0)
    stick = mat("stick", (0.45, 0.24, 0.1), 0.8); stick2 = mat("stick2", (0.6, 0.33, 0.14), 0.8)
    for i in range(34):
        a = i/34*2*math.pi+random.uniform(-.1, .1); r_ = random.uniform(1.0, 1.4); z = NEST.z-0.2+random.uniform(0, 0.35)
        st = rbox("stick", (random.uniform(0.9, 1.4), 0.14, 0.14), NEST+Vector((r_*math.cos(a), r_*math.sin(a), z-NEST.z)), stick if i % 2 else stick2, 0.02)
        st.rotation_euler = (random.uniform(-.3, .3), random.uniform(-.2, .2), a+math.pi/2+random.uniform(-.4, .4))
    for i, (dx, dy, sz, base, spot) in enumerate([(-0.45, 0.2, 0.32, (0.98, 0.97, 0.92), (0.6, 0.4, 0.2)), (0.35, 0.35, 0.42, (0.55, 0.8, 1.0), (0.15, 0.35, 0.8)),
                                                 (0.1, -0.45, 0.28, (0.98, 0.97, 0.92), (0.6, 0.4, 0.2)), (0.6, -0.3, 0.36, (1.0, 0.6, 0.75), (0.85, 0.2, 0.45)), (-0.5, -0.35, 0.3, (0.75, 1.0, 0.6), (0.2, 0.6, 0.15))]):
        e = sph(f"nestegg{i}", NEST+Vector((dx, dy, sz*0.9)), (sz*0.78, sz*0.78, sz), spot_mat(f"ne{i}", base, spot)); voxel(e, 3)
    # two bases behind the safe zone
    for nm, x, col in (("probase", -6.5, (0.25, 0.25, 0.3)), ("noobbase", 6.5, (0.25, 0.55, 1.0))):
        rbox(nm, (9, 10, 0.2), (x, -9, 0.1), mat(nm+"m", col, 0.5), 0.05)
    # noob's pen with the chicken + $1/s sign, treadmill
    fm = mat("fence", (0.95, 0.95, 0.9), 0.5)
    for i in range(7):
        for (px, py) in ((4.2+i*0.6, -6.0), (4.2+i*0.6, -9.6)): rbox("fn", (0.12, 0.12, 0.8), (px, py, 0.6), fm, 0.02)
        for (px, py) in ((4.2, -6.0-i*0.6), (7.8, -6.0-i*0.6)): rbox("fn", (0.12, 0.12, 0.8), (px, py, 0.6), fm, 0.02)
    for (a, b_, c) in (((6.0, -6.0, 0.85), (3.7, 0.08, 0.1), 0), ((6.0, -9.6, 0.85), (3.7, 0.08, 0.1), 0), ((4.2, -7.8, 0.85), (0.08, 3.7, 0.1), 0), ((7.8, -7.8, 0.85), (0.08, 3.7, 0.1), 0)):
        rbox("rail", b_, a, fm, 0.02)
    rbox("penfloor", (3.5, 3.5, 0.06), (6.0, -7.8, 0.22), mat("hay", (0.95, 0.8, 0.35), 0.9), 0.02)
    tm = rbox("treadmill", (1.4, 3.0, 0.3), (9.6, -10.5, 0.35), mat("tm", (0.1, 0.1, 0.12), 0.4), 0.05)
    rbox("tmbar", (1.4, 0.12, 1.3), (9.6, -11.9, 1.1), mat("tmb", (0.85, 0.2, 0.2), 0.4), 0.04)
    text3d("SPEED +1", (9.6, -12.05, 2.0), 0.35, mat("spt", (1, 1, 1), 0.4, 0.8))
    return None

def bear_trap():
    root = empty("trap"); steel = mat("steel", (0.55, 0.57, 0.6), 0.25); steel.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 1.0
    bpy.ops.mesh.primitive_cylinder_add(radius=0.45, depth=0.06, location=(0, 0, 0.04)); base = bpy.context.object; base.data.materials.append(steel); base.parent = root
    jaws = []
    for s in (-1, 1):
        h = empty("jawp", (0.0, s*0.45, 0.06), root)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.45, minor_radius=0.035, location=(0, 0, 0)); t = bpy.context.object; t.data.materials.append(steel); t.parent = h
        t.location = (0, -s*0.45, 0); t.rotation_euler = (R(90), 0, 0); t.scale = (1, 1, 1)
        for i in range(7):
            a = math.pi*(i+0.5)/7; bpy.ops.mesh.primitive_cone_add(radius1=0.05, depth=0.16, location=(0, 0, 0)); c = bpy.context.object; c.data.materials.append(steel); c.parent = h
            c.location = (0.45*math.cos(a), -s*0.45, 0.45*math.sin(a)*0.25+0.1); c.rotation_euler = (0, 0, 0)
        jaws.append((h, s))
    return root, jaws

