"""NOOB W — 'Noob vs Pro in Steal an Egg'. Whole Short: world, cast, procedural animation, cameras.
python3 noobw.py frames <start> <end>   |   python3 noobw.py stills t1,t2,...  (50% res preview)"""
import bpy, math, sys, json, os, random
import numpy as np
from mathutils import Vector, Euler
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, "/home/claude/blocky")
ARGS = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else sys.argv[1:]
import blocky as B
from world import text3d, sky_world
FPS = 30; TL = json.load(open(os.path.join(HERE, "timeline.json"))); L = {int(k): v for k, v in TL["lines"].items()}; D = {int(k): v for k, v in TL["dur"].items()}; EV = TL["ev"]; END = TL["end"]
mat = B.mat; rbox = B.rbox; R = math.radians
def clamp(x, a=0, b=1): return max(a, min(b, x))
def ease(x): x = clamp(x); return x*x*(3-2*x)
def eout(x): x = clamp(x); return 1-(1-x)**3
def lerp(a, b, u): return a+(b-a)*u
def vl(a, b, u): return Vector(a).lerp(Vector(b), u)
def ramp(t, a, b): return clamp((t-a)/(b-a)) if b > a else float(t >= a)

# ---------------- lip-sync envelopes ----------------
AMPF = os.path.join(HERE, "amp.json")
SPK = {1: "pro", 2: "noob", 3: "noob", 4: "noob", 5: "pro", 6: "noob", 7: "pro", 8: "noob", 9: "noob", 10: "pro", 11: "noob"}
AMP = {"noob": np.zeros(int(END*FPS)+10), "pro": np.zeros(int(END*FPS)+10)}
for i, who in ([] if os.path.exists(AMPF) else SPK.items()):
    import soundfile as sf
    x, sr = sf.read(f"/home/claude/rbx/lines/{i:02d}.wav", dtype="float32"); x = x if x.ndim == 1 else x.mean(1)
    th = 0.02*np.abs(x).max(); idx = np.where(np.abs(x) > th)[0]; x = x[max(0, idx[0]-int(.03*sr)):]
    hop = sr//FPS
    for k in range(int(D[i]*FPS)):
        seg = x[k*hop:(k+1)*hop]; f = int(L[i]*FPS)+k
        if len(seg) and f < len(AMP[who]): AMP[who][f] = max(AMP[who][f], float(np.sqrt((seg**2).mean())))
if os.path.exists(AMPF): AMP = {k: np.array(v) for k, v in json.load(open(AMPF)).items()}
else:
    for k in AMP: AMP[k] = np.clip(AMP[k]/(np.percentile(AMP[k][AMP[k] > 0], 90)+1e-6), 0, 1.2)
    json.dump({k: [round(float(a), 3) for a in v] for k, v in AMP.items()}, open(AMPF, "w"))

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
        if blink and self.kind == "noob":
            for o in self.ex[self.cur]:
                if o.name.startswith(self.name+self.cur[:2]+"e") or o.name.startswith(self.name+self.cur[:2]+"h"): o.scale.z *= 0.12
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

# ---------------- STORY / ANIMATION ----------------
T1, T2, T3, T4, T5, T6, T7, T8, T9, T10, T11 = [L[i] for i in range(1, 12)]
SNAP, GRAB, BONK, CRACK = EV["trap_snap"], EV["grab_pop"], EV["bat_bonk"], EV["egg_crack"]
TRAP = Vector((0.0, 7.0, 0)); PEN = Vector((6.0, -7.8, 0.25)); NEST = Vector((-3.4, 20.0, 0.3)); FREE = SNAP+7.0; EGS = 0.85
def walk(t, speed=7.0, amp=32):
    s = math.sin(t*speed); return dict(legL=amp*s, legR=-amp*s, armL=(-amp*s*0.8, 0, 0), armR=(amp*s*0.8, 0, 0)), abs(math.cos(t*speed))*0.12

def pro_state(t, P, egg, bat):
    egg_held = t < SNAP
    if t < SNAP:  # walking home, egg above head (light work)
        y = lerp(22.0, TRAP.y+0.05, t/SNAP); w, bob = walk(t, 4.5, 18)
        P.pose((0.15, y, 0), 0, armL=(-170, 0, -8), armR=(-170, 0, 8), legL=w["legL"], legR=w["legR"], bob=bob*0.6, roll=6*math.sin(t*4.5), sq=1-0.05*abs(math.sin(t*4.5)), head=(0, 0, 0))
        P.set_expr("smug")
    elif t < FREE:  # stuck in trap (7 s, like the game), flailing
        k = t-SNAP; jolt = math.exp(-k*4)
        P.pose((0.15, TRAP.y+0.05, 0.35*jolt*abs(math.sin(k*20))), 0, armL=(-120+40*math.sin(k*14), 0, -40), armR=(-120-40*math.sin(k*14), 0, 40),
               legL=0, legR=-30*math.sin(k*10), lean=-8*math.sin(k*9), sq=1-0.25*jolt, head=(0, 0, 15*math.sin(k*7)))
        P.set_expr("shock" if t < T6+1.2 else "angry")
    elif t < BONK+0.1:  # chase with bat
        u = ramp(t, FREE, BONK); y = lerp(TRAP.y, 0.55, u); w, bob = walk(t, 14, 45)
        swing = ramp(t, BONK-0.35, BONK)
        P.pose((lerp(0.15, 0.9, u), y, 0), 0, armL=w["armL"], armR=(-60-120*eout(swing)+60*(1-swing) if swing > 0 else -100, 0, 0), legL=w["legL"], legR=w["legR"], bob=bob*1.5, lean=12)
        P.set_expr("angry")
    elif t < EV["pro_thud"]:  # face squished on the safe-zone wall, sliding down
        k = t-BONK; sl = ramp(t, BONK+1.5, EV["pro_thud"])
        P.pose((0.9, 0.42, -0.0), 0, armL=(-150, 0, -30), armR=(-150, 0, 30), legL=0, legR=0, sq=lerp(0.82+0.18*(1-math.exp(-k*6)), 1, 0), lean=lerp(-6, -20, sl), bob=-0.6*sl)
        P.set_expr("shock" if k < 1.2 else "angry")
    else:  # sitting defeated
        k = t-EV["pro_thud"]
        P.pose((0.9, 1.4, -0.5*ease(k*4)), 180, armL=(-20, 0, -10), armR=(-20, 0, 10), legL=-80*ease(k*4), legR=-80*ease(k*4), lean=10, head=(18, 0, 0), sq=1-0.15*math.exp(-k*8))
        P.set_expr("sad")
    bat.hide_render = t < FREE-0.2
    return egg_held

def noob_state(t, N):
    if t < 9.6:  # at base beside pen holding the chicken
        bounce = abs(math.sin(t*3))*0.06 if t < T3 else 0
        lockp = ramp(t, T3, T3+0.4)
        N.pose((4.9, -7.0, 0.22), 25, armL=(-75, 0, 25), armR=(-75, 0, -25), bob=bounce, lean=-6*lockp, head=(0, 0, -10+10*lockp), sq=1+0.08*math.sin(t*6)*(1-lockp))
        N.set_expr("happy" if t < T2+1.0 else ("sad" if t < T3 else "lock"))
    elif t < SNAP:  # crouched in the bushes next to the trap
        k = t-9.6; place = ramp(t, EV["trap_place"]-0.4, EV["trap_place"])
        N.pose((1.6, TRAP.y-1.1, 0), -135, armL=(-60-30*place, 0, 0), armR=(-20, 0, 0), legL=-60, legR=-60, bob=-0.45, lean=25, head=(0, 0, 0 if t < T4+1.9 else 55))
        N.set_expr("smug")
    elif t < GRAB:  # dive to the egg
        u = ease(ramp(t, T6-0.1, GRAB)); jump = math.sin(math.pi*u)*0.9
        N.pose(tuple(vl((1.6, TRAP.y-1.1, 0), (0.7, 4.8, 0), u)), lerp(-135, -20, u), armL=(-160, 0, 0), armR=(-160, 0, 0), legL=20*u, legR=-20*u, bob=jump, lean=40*u)
        N.set_expr("smug" if t < SNAP+0.6 else "shock")
    elif t < T8-0.3:  # sprint to the safe zone holding the egg
        u = ramp(t, GRAB+0.25, T8-0.4); w, bob = walk(t, 16, 50)
        y = lerp(4.8, -1.6, ease(u)*0.2+u*0.8); x = lerp(0.7, 1.4, u)
        N.pose((x, y, 0), 0, armL=(-170, 0, -8), armR=(-170, 0, 8), legL=w["legL"], legR=w["legR"], bob=bob*1.6, lean=18)
        N.set_expr("shock")
    elif t < 22.3:  # "I'm safe?" -> celebration jumps
        k = t-T8; cel = ramp(t, T8+1.4, T8+1.6)
        hop = abs(math.sin((t-T8-1.4)*7))*0.9*cel
        N.pose((1.4, -1.6, hop), 0, armL=(-170, 0, -8), armR=(-170, 0, 8), bob=0, sq=1+0.12*math.sin((t-T8)*14)*cel,
               head=(0, 0, 25*math.sin(t*5)*(1-cel)))
        N.set_expr("shock" if t < T8+1.4 else "happy")
    else:  # at the pen: hatch + flex
        k = t-22.3; N.pose((4.9, -6.8, 0.22), 35, armL=(-20, 0, 10), armR=(-20, 0, -10), bob=abs(math.sin(k*4))*0.05)
        if t > T9+1.4: N.pose((4.9, -6.8, 0.22), 35, armL=(-40, 0, 60), armR=(-150, 0, -10), bob=0.0, head=(0, 0, -15), sq=1)
        if t > T11-0.3: N.pose((4.9, -6.8, 0.22), 20, armL=(-90, 0, 50), armR=(-90, 0, -50), lean=-8, head=(-8, 0, -20))
        N.set_expr("shock" if t < T9+1.5 else ("happy" if t < T11-0.3 else "smug"))

def egg_state(t, egg, eglow, P, N):
    if t < SNAP:
        m = P.root.matrix_world.copy(); bpy.context.view_layer.update(); p = (P.hand["L"].matrix_world.translation+P.hand["R"].matrix_world.translation)/2; egg.location = p+Vector((0, 0, 1.25))
        egg.rotation_euler = (0, 0, t*2)
    elif t < GRAB:  # flies off in an arc, lands, wobbles
        u = ramp(t, SNAP, SNAP+0.9); a = Vector((0.15, TRAP.y, 3.2)); b = Vector((0.75, 4.6, 0.45))
        egg.location = a.lerp(b, u)+Vector((0, 0, 2.2*math.sin(math.pi*u)+0.25*u)); egg.rotation_euler = (t*9*(1-u), t*4*(1-u), 0)
    elif t < 22.3:
        bpy.context.view_layer.update(); p = (N.hand["L"].matrix_world.translation+N.hand["R"].matrix_world.translation)/2; egg.location = p+Vector((0, 0, 1.25)); egg.rotation_euler = (0, 0, 0)
    else:  # in the pen: shaking faster until the crack
        sh = ramp(t, 22.6, CRACK); egg.location = PEN+Vector((0.4, 0.6, 1.1)); egg.rotation_euler = (0, R(18*sh*math.sin(t*(10+40*sh))), 0)
        s = 1+0.15*sh*abs(math.sin(t*30)); egg.scale = (EGS, EGS, EGS*1.3*s)
    egg.hide_render = t > CRACK+0.02
    eglow.location = egg.location; eglow.data.energy = 60 if not egg.hide_render else 0

# ---------------- CAMERA ----------------
def shake(t, t0, power, dur=0.5):
    if t < t0 or t > t0+dur: return Vector()
    k = (t-t0)/dur; a = power*(1-k)**2; return Vector((math.sin(t*93)*a, math.sin(t*71+1)*a, math.sin(t*87+2)*a))
def camera(t, P, N, egg):
    bpy.context.view_layer.update()
    ph = P.head.matrix_world.translation; nh = N.head.matrix_world.translation; eg = egg.location
    if t < T2-0.1:  # A: high over the snoring guardian + nest, glide down in front of the pro waddling with the huge divine egg
        u = ease(ramp(t, 0, 2.4)); g = NEST+Vector((-1.5, 0.6, 1.5))
        loc = Vector((1.2, NEST.y-6.5, 8.5)).lerp(ph+Vector((1.6, -4.8, 0.9)), u); tgt = g.lerp(ph+Vector((0, 0, 0.7)), u); lens = lerp(24, 30, u)
    elif t < T3-0.05:  # B: noob at his base with... a chicken. slow push, snap-zoom to chicken
        u = ramp(t, T2, T3); snap = ramp(t, EV["chicken_bloop"]-0.15, EV["chicken_bloop"])
        loc = Vector((4.2, -11.5+1.2*u, 2.3)); tgt = nh.lerp(Vector((6.0, -7.8, 0.8)), 0.35)
        if snap > 0: loc = loc.lerp(Vector((5.6, -10.0, 1.0)), eout(snap)); tgt = tgt.lerp(Vector((6.3, -7.6, 0.8)), eout(snap))
        lens = lerp(32, 50, eout(snap))
    elif t < T4-0.2:  # C: LOCK IN — dramatic low dolly into the face, dutch angle
        u = ease(ramp(t, T3, T4-0.2)); loc = nh+Vector((lerp(1.6, 0.35, u), lerp(-3.6, -1.35, u), lerp(-1.2, -0.25, u))); tgt = nh+Vector((0, 0, 0.05)); lens = lerp(28, 45, u)
    elif t < SNAP-0.02:  # D: ground-level behind the trap, pro walking into it; sly look to camera on "trust"
        u = ramp(t, T4, SNAP); loc = Vector((-1.6, TRAP.y-3.4, 0.55)); tgt = Vector((0.3, TRAP.y+2.5, 1.1)); lens = 30
        if t > T4+1.9: loc = loc.lerp(Vector((2.3, TRAP.y-2.0, 1.0)), ease(ramp(t, T4+1.9, T4+2.3))); tgt = tgt.lerp(nh, ease(ramp(t, T4+1.9, T4+2.3))); lens = lerp(30, 40, ease(ramp(t, T4+1.9, T4+2.3)))
        if t > T4+2.75: loc = Vector((-1.6, TRAP.y-3.4, 0.55)); tgt = Vector((0.3, TRAP.y+1.5, 0.9)); lens = 28
    elif t < T6-0.1:  # E: SNAP! low tight on the trap, then pull up to pro's shocked face + egg flying
        k = t-SNAP; u = ease(ramp(t, SNAP+0.25, T5))
        loc = Vector((-2.8, TRAP.y-3.6, 0.8)).lerp(ph+Vector((-1.2, -2.6, 0.3)), u); tgt = Vector((0.2, TRAP.y, 0.4)).lerp(ph+Vector((0, 0, 0.2)), u); lens = lerp(26, 40, u)
        if t > T5+D[5]+0.1: tgt = tgt.lerp(eg, ease(ramp(t, T5+D[5]+0.1, T6-0.1))); lens = lerp(lens, 26, ease(ramp(t, T5+D[5]+0.1, T6-0.1)))
    elif t < T7-0.05:  # F: grab — orbit around the dive, whip to follow
        u = ramp(t, T6, T7); a = R(lerp(-40, 40, ease(u)))
        c = vl(N.root.location, eg, 0.5)+Vector((0, 0, 1.0)); loc = c+Vector((4.0*math.sin(a), -4.0*math.cos(a), 0.6+0.8*u)); tgt = c; lens = 26
    elif t < T8-0.2:  # G: escape — camera flying backwards in front of noob, pro behind
        u = ramp(t, T7, BONK); c = N.root.location
        loc = Vector((c.x+lerp(3.0, 2.0, u), c.y-lerp(6.5, 5.5, u), 3.2)); tgt = Vector((c.x-0.2, c.y+1.5, 2.6)); lens = 24
    elif t < FREE-0.1:  # H: "I'm safe?" — front close, then pull back wide w/ pro squished on wall
        u = ease(ramp(t, T8+1.2, 22.2)); loc = nh+Vector((lerp(0.4, 1.5, u), lerp(-2.6, -6.5, u), lerp(-0.1, 1.2, u))); tgt = nh.lerp(Vector((1.1, 0, 1.6)), u*0.6); lens = lerp(38, 26, u)
    elif t < 22.3:  # H2: pro breaks free, charges with the bat, BONK on the safe-zone wall
        u = ease(ramp(t, FREE, 22.3)); loc = Vector((lerp(7.5, 6.5, u), lerp(4.0, 1.2, u), lerp(2.6, 1.8, u))); tgt = Vector((0.9, lerp(3.0, 0.4, ease(ramp(t, FREE, BONK))), 1.5)); lens = 26
    elif t < T10-0.15:  # I: hatch — push into the pen, rise for the rainbow reveal
        u = ease(ramp(t, 22.3, CRACK)); r = ease(ramp(t, CRACK, T9+1.6)); e = PEN+Vector((0.6, 0.5, 0.8))
        loc = e+Vector((lerp(-3.8, -2.8, u), lerp(-8.0, -6.0, u), lerp(1.8, 1.0, u))); loc = loc.lerp(e+Vector((-5.0, -10.5, 3.4)), r); tgt = e+Vector((0.4, 0, 0.3+1.6*r)); lens = 28
    elif t < T11-0.1:  # J: pro sad close-up
        u = ramp(t, T10, T11); loc = ph+Vector((0.9-0.2*u, 2.4-0.3*u, 0.4)); tgt = ph+Vector((0, 0, 0.0)); lens = 40
    else:  # K: skill issue — fast orbit around noob + rainbow pet, then hold for end card
        u = ease(ramp(t, T11-0.1, T11+2.2)); a = R(lerp(-70, 20, u)); c = nh+Vector((0, 0, 0.1))
        loc = c+Vector((2.6*math.sin(a), -2.6*math.cos(a), lerp(-0.6, 0.2, u))); tgt = c+Vector((0, 0, 0.15)); lens = lerp(26, 34, u)
    loc = loc+shake(t, SNAP, 0.25)+shake(t, BONK, 0.3)+shake(t, CRACK, 0.15, 0.8)+shake(t, GRAB, 0.08, 0.3)
    return loc, tgt, lens

def main():
    from bpy_extras.object_utils import world_to_camera_view
    mode = ARGS[0]
    sc = setup(50 if mode == "stills" else 100)
    build()
    P = Char("pro", (0.62, 0.64, 0.68), (0.06, 0.06, 0.08), (0.08, 0.08, 0.1), "pro")
    N = Char("noob", (1.0, 0.78, 0.05), (0.1, 0.45, 1.0), (0.2, 0.72, 0.25), "noob")
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=32, ring_count=16); egg = bpy.context.object; egg.name = "egg"
    egg.data.materials.append(spot_mat("eggcore", (0.2, 0.42, 0.18), (0.42, 0.27, 0.12))); voxel(egg, 4, False); egg.scale = (EGS, EGS, EGS*1.15)
    lav = mat("lav", (0.38, 0.4, 0.95), 0.4); lav2 = mat("lav2", (0.5, 0.52, 1.0), 0.4); cry = mat("crys", (0.35, 0.9, 1.0), 0.05, 3.0); lf = mat("eleaf", (0.15, 0.4, 0.15), 0.7)
    for i in range(18):  # willow-like strands draping from the top
        a = i/18*2*math.pi; st = rbox("strand", (0.24, 0.1, 1.5), (1.0*math.cos(a), 1.0*math.sin(a), 0.05), lav if i % 2 else lav2, 0.04, egg)
        st.rotation_euler = (0, R(-18), a)
    for i in range(10): rbox("cap", (0.6, 0.6, 0.3), (0.45*math.cos(i), 0.45*math.sin(i), 0.95), lav, 0.12, egg)
    rbox("crysc", (0.22, 0.22, 0.7), (0, 0, 1.3), cry, 0.03, egg).rotation_euler = (0, 0, R(45))
    for i in range(5):
        a = i/5*2*math.pi; c_ = rbox("crys", (0.16, 0.16, 0.45), (0.3*math.cos(a), 0.3*math.sin(a), 1.12), cry, 0.03, egg); c_.rotation_euler = (R(-30)*math.sin(a), R(30)*math.cos(a), R(45))
    for i in range(8):
        a = i/8*2*math.pi; l_ = rbox("eleaf", (0.35, 0.12, 0.05), (0.78*math.cos(a), 0.78*math.sin(a), -0.8), lf, 0.02, egg); l_.rotation_euler = (0, R(-30), a)
    trail = rbox("trail", (0.35, 6.0, 0.04), (0, 0, 0.06), mat("trailm", (0.3, 0.95, 1.0), 0.2, 6.0), 0.01)
    gl = bpy.data.lights.new("eglow", "POINT"); gl.color = (1.0, 0.75, 1.0); gl.shadow_soft_size = 0.4; eglow = bpy.data.objects.new("eglow", gl); sc.collection.objects.link(eglow)
    spark_m = mat("spark", (1.0, 0.9, 0.5), 0.2, 8.0); sparks = [sph(f"spk{i}", (0, 0, 0), (0.05, 0.05, 0.05), spark_m, None, 8) for i in range(6)]
    cegg = sph("cegg", (0, 0, 0), (0.24, 0.24, 0.31), mat("cem", (0.98, 0.97, 0.92), 0.5)); voxel(cegg, 3)
    bat = rbox("bat", (0.14, 0.14, 1.2), (0, 0, -0.6), mat("batm", (0.6, 0.38, 0.18), 0.6), 0.06, P.hand["R"]); bat.rotation_euler = (R(90), 0, 0); bat.location = (0, -0.55, 0)
    trap, jaws = bear_trap(); trap.location = TRAP+Vector((0.15, 0, 0))
    white = mat("white", (0.97, 0.97, 0.95), 0.6)
    hen = chicken("hen", white, 0.9); hen.location = PEN+Vector((-0.6, -0.4, 0)); hen.rotation_euler = (0, 0, R(200))
    guard = chicken("guard", white, 3.0); guard.location = NEST+Vector((-2.6, 1.2, -0.3)); guard.rotation_euler = (0, 0, R(-60))
    for o in guard.children:
        if o.name.startswith("guardey"): o.scale = (0.045, 0.02, 0.008)  # eyes shut: sleeping
    pet = skywhale("pet", rainbow_mat())
    pl = bpy.data.lights.new("petl", "POINT"); pl.color = (1, 0.9, 0.7); petl = bpy.data.objects.new("petl", pl); sc.collection.objects.link(petl)
    shell = [sph(f"shell{i}", (0, 0, 0), (0.26, 0.06, 0.2), egg.data.materials[0]) for i in range(6)]
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24
    def frame(t):
        pro_state(t, P, egg, bat); noob_state(t, N)
        f = min(int(t*FPS), len(AMP["noob"])-1)
        N.mouth(AMP["noob"][f], (t % 3.1) < 0.09); P.mouth(AMP["pro"][f])
        egg_state(t, egg, eglow, P, N)
        for o in egg.children: o.hide_render = egg.hide_render
        carrier = P if t < SNAP else (N if GRAB <= t < T8-0.3 else None)
        trail.hide_render = carrier is None
        if carrier: c = carrier.root.location; trail.location = (c.x, c.y+3.3, 0.06)
        for i, sp in enumerate(sparks):  # rare-egg sparkles orbiting the divine egg
            a = t*2.2+i*1.047; sp.hide_render = egg.hide_render; sp.location = egg.location+Vector((0.85*math.cos(a), 0.85*math.sin(a), 0.4*math.sin(a*2+i)))
        # noob's small chicken egg (traps can only be placed while holding an egg); tossed away on the dive
        bpy.context.view_layer.update()
        if 9.0 < t < T6:
            cegg.hide_render = False; cegg.location = (N.hand["L"].matrix_world.translation+N.hand["R"].matrix_world.translation)/2+Vector((0, 0, 0.05))
        elif T6 <= t < T6+1.0:
            u = ramp(t, T6, T6+0.8); cegg.hide_render = False; cegg.location = Vector((1.2, 5.6, 1.0)).lerp(Vector((3.2, 6.5, 0.2)), u)+Vector((0, 0, 1.5*math.sin(math.pi*u))); cegg.rotation_euler = (t*12, 0, 0)
        else: cegg.hide_render = True
        k = t-SNAP; ang = 80 if k < 0 else 80*math.exp(-k*25)*abs(math.cos(k*40))
        for h, s in jaws: h.rotation_euler = (R(-s*ang), 0, 0)
        trap.hide_render = t < EV["trap_place"]-0.15
        trap.scale = (1,)*3 if t > EV["trap_place"] else (max(0.01, eout(ramp(t, EV["trap_place"]-0.15, EV["trap_place"]))),)*3
        hop = math.exp(-max(0, t-EV["chicken_bloop"])*6)*0.4*abs(math.sin((t-EV["chicken_bloop"])*14)) if t > EV["chicken_bloop"] else 0
        hen.location = PEN+Vector((-0.6, -0.4, hop)); hen.rotation_euler = (R(8*math.sin(t*5)), 0, R(200))
        br = 1+0.04*math.sin(t*2.2); guard.scale = (3.0*br, 3.0*br, 3.0/br)  # snoring guardian breathing
        pk = t-CRACK; pet.hide_render = pk < 0
        for o in pet.children_recursive: o.hide_render = pk < 0
        if pk >= 0:
            if t < T11-0.3:
                s = 1.05*min(1.1, eout(pk*3))*(1+0.06*math.sin(pk*8)); pet.scale = (s,)*3; pet.location = PEN+Vector((1.0, 0.8, 1.8+0.25*math.sin(pk*2.5))); pet.rotation_euler = (R(4*math.sin(pk*2)), 0, R(200+min(pk, 1.5)*100))
            else:
                hp = N.head.matrix_world.translation; u = ease(ramp(t, T11-0.3, T11+0.1))
                pet.location = (PEN+Vector((1.0, 0.8, 1.8))).lerp(hp+Vector((0, 0, 0.62)), u)+Vector((0, 0, 0.8*math.sin(math.pi*u))); pet.scale = (lerp(1.05, 0.17, u),)*3; pet.rotation_euler = (0, 0, R(20))
        petl.location = pet.location+Vector((0, -1, 1.6)); pl.energy = 0 if pk < 0 else 150*(1+2*math.exp(-pk*3))
        for i, s_ in enumerate(shell):
            s_.hide_render = not (0 <= pk < 2.5)
            a = i/6*2*math.pi; d = eout(pk*2)*1.3; s_.location = PEN+Vector((0.6+d*math.cos(a), 0.5+d*math.sin(a), 0.5+1.2*math.sin(min(math.pi, pk*4))*(1-pk/2.5))); s_.rotation_euler = (pk*6+i, pk*4, 0)
        loc, tgt, lens = camera(t, P, N, egg)
        cam.location = loc; cam.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = lens
        bpy.context.view_layer.update()
        # screen anchors for the Roblox-style billboards (drawn in post)
        pts = {"egg": egg.location+Vector((0, 0, 1.9)), "pro": P.head.matrix_world.translation+Vector((0, 0, 0.75)), "noob": N.head.matrix_world.translation+Vector((0, 0, 0.75)),
               "guard": guard.location+Vector((0, -0.6, 4.2)), "hen": hen.location+Vector((0, 0, 1.5)), "pet": pet.location+Vector((0, 0, 1.6 if t < T11-0.3 else 0.8)), "trap": trap.location+Vector((0, 0, 0.3))}
        A = {}
        for k_, p in pts.items():
            v = world_to_camera_view(sc, cam, p); dist = (p-cam.location).length
            A[k_] = [round(v.x, 4), round(1-v.y, 4), round(v.z, 3), round(cam.data.lens/max(0.5, dist)/30, 4)]
        return A
    if mode == "stills":
        os.makedirs(os.path.join(HERE, "st"), exist_ok=True)
        for t in [float(x) for x in ARGS[1].split(",")]:
            A = frame(t); sc.render.filepath = os.path.join(HERE, "st", f"t{t:05.2f}.png"); bpy.ops.render.render(write_still=True)
            json.dump(A, open(os.path.join(HERE, "st", f"t{t:05.2f}.json"), "w"))
    else:
        a, b = int(ARGS[1]), int(ARGS[2]); FR = os.environ.get("OUT", os.path.join(HERE, "fr")); os.makedirs(FR, exist_ok=True)
        for f in range(a, b, int(os.environ.get("STEP", "1"))):
            out = os.path.join(FR, f"{f:04d}.png")
            if os.path.exists(out) and not os.environ.get("FORCE"): continue
            A = frame(f/FPS); json.dump(A, open(os.path.join(FR, f"{f:04d}.json"), "w")); sc.render.filepath = out; bpy.ops.render.render(write_still=True)
main()
