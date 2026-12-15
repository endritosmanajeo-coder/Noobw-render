"""NOOB W 'In this town' series: R6-accurate blocky avatars (1 stud = 0.5 m). Own textures, no Roblox assets.
Same API as base.Char: root/body/torso/neck/head/arm/leg/hand, pose(), set_expr(), mouth(amp, blink)."""
import bpy, bmesh, math, os
from mathutils import Vector, Euler
from PIL import Image, ImageDraw
from base import mat, rbox, sph, empty, R
from world import text3d
HERE = os.path.dirname(os.path.abspath(__file__)); FACEDIR = os.path.join(HERE, "faces"); os.makedirs(FACEDIR, exist_ok=True)
HR, HH, HC = 0.3125, 0.6, 0.1          # head radius, height, corner radius
TW = 2048; TH = round(TW*HH/(2*math.pi*HR))
EXPRS = ("happy", "smug", "shock", "sad", "angry", "lock", "cool", "neutral", "scared", "creepy", "tender", "cry", "oldsmile", "sleep")
MOUTHS = ("c", "h", "o")                # closed, half open, open

def head_mesh(name):
    bm = bmesh.new(); nseg, nz = 64, 28; uvl = bm.loops.layers.uv.new()
    zs = [-HH/2+HH*i/(nz-1) for i in range(nz)]
    def rad(z):
        a = abs(z)-(HH/2-HC); return HR if a <= 0 else HR-HC+math.sqrt(max(0, HC*HC-a*a))
    rings = []
    for z in zs:
        r = rad(z); rings.append([bm.verts.new((r*math.sin(2*math.pi*k/nseg), -r*math.cos(2*math.pi*k/nseg), z)) for k in range(nseg)])
    bot = bm.verts.new((0, 0, -HH/2)); top = bm.verts.new((0, 0, HH/2))
    def U(k): return (k/nseg+0.5) % 1.0
    for i in range(nz-1):
        for k in range(nseg):
            k2 = (k+1) % nseg; f = bm.faces.new((rings[i][k], rings[i][k2], rings[i+1][k2], rings[i+1][k]))
            u0, u1 = U(k), U(k)+1/nseg
            for lp, uv in zip(f.loops, ((u0, i/(nz-1)), (u1, i/(nz-1)), (u1, (i+1)/(nz-1)), (u0, (i+1)/(nz-1)))): lp[uvl].uv = uv
    for k in range(nseg):
        k2 = (k+1) % nseg
        f = bm.faces.new((rings[0][k2], rings[0][k], bot))
        for lp in f.loops: lp[uvl].uv = (U(k), 0.0)
        f = bm.faces.new((rings[-1][k], rings[-1][k2], top))
        for lp in f.loops: lp[uvl].uv = (U(k), 1.0)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o

# ---------- face textures (drawn at 4x, downsampled) ----------
def draw_face(path, expr, mouth, blink, blush):
    S = 4; W_, H_ = TW*S, TH*S; im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    ppm = W_/(2*math.pi*HR)
    def P(x, z): return (W_/2+x*ppm, H_/2-z*ppm)
    K = (12, 12, 16, 255); WH = (255, 255, 255, 255)
    def ell(x, z, rx, rz, c=K): a, b = P(x-rx, z+rz), P(x+rx, z-rz); d.ellipse((a[0], a[1], b[0], b[1]), fill=c)
    def arc(x0, x1, z, depth, th, up=False, c=K):
        n = 40; pts = []
        for i in range(n+1):
            u = i/n; x = x0+(x1-x0)*u; zz = z-depth*(1-(2*u-1)**2) if not up else z+depth*(1-(2*u-1)**2); pts.append(P(x, zz))
        d.line(pts, fill=c, width=int(th*ppm), joint="curve")
        for q in (pts[0], pts[-1]): r = th*ppm/2; d.ellipse((q[0]-r, q[1]-r, q[0]+r, q[1]+r), fill=c)
    def brow(x, z, ang, ln=0.09, th=0.022):
        dx, dz = math.cos(R(ang))*ln/2, math.sin(R(ang))*ln/2; d.line((P(x-dx, z-dz), P(x+dx, z+dz)), fill=K, width=int(th*ppm))
    ex = 0.105; ez = 0.06
    if blink:
        for s in (-1, 1): arc(s*ex-0.04, s*ex+0.04, ez, 0.012, 0.018, up=True)
    elif expr in ("happy", "lock", "sad", "angry", "neutral"):
        for s in (-1, 1):
            ell(s*ex, ez, 0.034, 0.062); ell(s*ex+0.012, ez+0.025, 0.012, 0.017, WH)
    elif expr == "shock":
        for s in (-1, 1): ell(s*ex, ez+0.01, 0.05, 0.065, WH); ell(s*ex, ez+0.005, 0.03, 0.04); ell(s*ex+0.01, ez+0.02, 0.009, 0.011, WH)
        for s in (-1, 1): brow(s*ex, ez+0.115, -s*10)
    elif expr in ("smug", "cool"):
        for s in (-1, 1):
            ell(s*ex, ez-0.01, 0.036, 0.045); d.rectangle((*P(s*ex-0.05, ez+0.08), *P(s*ex+0.05, ez+0.0)), fill=(0, 0, 0, 0))
            d.line((P(s*ex-0.05, ez+0.0), P(s*ex+0.05, ez+0.0)), fill=K, width=int(0.02*ppm))
    TEAR = (120, 200, 255, 255)
    def tears(n=4):
        for sg in (-1, 1):
            for k in range(n): ell(sg*(ex+0.01), ez-0.06-0.035*k, 0.012-0.0015*k, 0.02, TEAR)
    if expr == "tender" and not blink:
        for s_ in (-1, 1): ell(s_*ex, ez, 0.034, 0.058); ell(s_*ex+0.012, ez+0.022, 0.013, 0.018, WH); ell(s_*ex-0.01, ez-0.02, 0.006, 0.008, WH); brow(s_*ex, ez+0.095, -s_*16)
        ell(ex+0.005, ez-0.075, 0.011, 0.018, TEAR)
    if expr == "cry":
        for s_ in (-1, 1): arc(s_*ex-0.045, s_*ex+0.045, ez-0.005, 0.025, 0.02, up=True); brow(s_*ex, ez+0.085, -s_*22)
        tears(4)
    if expr == "oldsmile" and not blink:
        for s_ in (-1, 1):
            ell(s_*ex, ez-0.005, 0.032, 0.045); d.rectangle((*P(s_*ex-0.05, ez+0.08), *P(s_*ex+0.05, ez+0.012)), fill=(0, 0, 0, 0))
            arc(s_*ex-0.045, s_*ex+0.045, ez+0.02, 0.012, 0.014, up=True); brow(s_*ex, ez+0.09, -s_*14)
        ell(-ex-0.01, ez-0.07, 0.011, 0.018, TEAR); ell(ex+0.01, ez-0.08, 0.009, 0.015, TEAR)
    if expr == "sleep":
        for s_ in (-1, 1): arc(s_*ex-0.04, s_*ex+0.04, ez, 0.015, 0.018)
    if os.path.basename(path).startswith("old_"):  # wrinkles + age spots for the old son
        LW = (120, 90, 20, 200)
        for k in range(3): arc(-0.09+0.01*k, 0.09-0.01*k, ez+0.16+0.025*k, -0.008, 0.008, c=LW)
        for s_ in (-1, 1):
            arc(s_*ex-0.04, s_*ex+0.04, ez-0.055, 0.012, 0.008, c=LW)
            for k in range(2): d.line((P(s_*(ex+0.06), ez+0.01-0.02*k), P(s_*(ex+0.09), ez+0.02-0.03*k)), fill=LW, width=int(0.007*ppm))
            arc(s_*0.12-0.02, s_*0.12+0.02, mz_ := -0.07, 0.03, 0.008, c=LW) if False else d.line((P(s_*0.09, -0.02), P(s_*0.12, -0.1)), fill=LW, width=int(0.008*ppm))
    if expr == "scared" and not blink:
        for sg in (-1, 1): ell(sg*ex, ez+0.01, 0.048, 0.062, WH); ell(sg*ex, ez, 0.018, 0.024); brow(sg*ex, ez+0.105, -sg*25)
        ell(-0.2, 0.12, 0.012, 0.022, (120, 200, 255, 255))
    if expr == "creepy" and not blink:
        for sg in (-1, 1): ell(sg*ex, ez+0.01, 0.045, 0.06, WH); ell(sg*ex, ez+0.005, 0.011, 0.013)
    if expr == "angry":
        for s in (-1, 1): brow(s*ex, ez+0.09, s*22)
    if expr == "sad":
        for s in (-1, 1): brow(s*ex, ez+0.09, -s*18)
        ell(-ex-0.02, ez-0.1, 0.014, 0.024, (120, 200, 255, 255))
    if expr == "lock":
        for s in (-1, 1): brow(s*ex, ez+0.085, s*12)
    if blush:
        for s in (-1, 1): ell(s*0.18, -0.03, 0.042, 0.02, (255, 120, 140, 150))
    mz = -0.085
    if mouth == "c":
        if expr in ("happy", "lock"): arc(-0.1, 0.1, mz+0.01, 0.045, 0.02)
        elif expr in ("smug", "cool"): arc(-0.02, 0.1, mz+0.005, 0.03, 0.018)
        elif expr == "shock": ell(0, mz-0.005, 0.03, 0.038)
        elif expr in ("sad", "angry"): arc(-0.07, 0.07, mz-0.025, 0.03, 0.02, up=True)
        elif expr == "neutral": d.line((P(-0.05, mz), P(0.05, mz)), fill=K, width=int(0.02*ppm))
        elif expr in ("tender", "oldsmile", "sleep"): arc(-0.07, 0.07, mz+0.005, 0.03, 0.018)
        elif expr == "cry":
            pts = [P(-0.08+0.16*i/10, mz-0.03+0.025*(1-(2*i/10-1)**2)+(0.006 if i % 2 else -0.006)) for i in range(11)]; d.line(pts, fill=K, width=int(0.018*ppm), joint="curve")
        elif expr == "creepy":
            arc(-0.2, 0.2, mz+0.035, 0.085, 0.024)
            for k in range(7): x = -0.15+k*0.05; d.line((P(x, mz+0.03-0.07*(1-(x/0.2)**2)), P(x, mz+0.03-0.02*(1-(x/0.2)**2))), fill=K, width=int(0.008*ppm))
        elif expr == "scared":
            pts = [P(-0.07+0.14*i/8, mz-0.01+(0.012 if i % 2 else -0.012)) for i in range(9)]; d.line(pts, fill=K, width=int(0.016*ppm), joint="curve")
    elif expr in ("scared", "shock", "sad", "angry", "cry"):  # open fright mouth: an "O", not a smile
        o = 0.5 if mouth == "h" else 1.0; ell(0, mz-0.015, 0.03+0.012*o, 0.022+0.03*o); ell(0, mz-0.03-0.012*o, 0.018*o+0.004, 0.008*o+0.002, (235, 90, 110, 255))
    else:
        o = 0.5 if mouth == "h" else 1.0; w_ = 0.075 if expr not in ("shock",) else 0.05
        top = mz+0.012; bot = mz-0.02-0.05*o
        pts = [P(-w_, top)]+[P(w_*math.cos(math.pi*i/20)*-1, top-(top-bot)*math.sin(math.pi*i/20)) for i in range(21)]+[P(w_, top)]
        d.polygon(pts, fill=K); tz = bot+0.022*o; ell(0, tz, w_*0.5, 0.016*o+0.004, (235, 90, 110, 255))
        d.rectangle((*P(-w_*0.8, top), *P(w_*0.8, top-0.012)), fill=WH) if o > 0.6 else None
    im = im.resize((TW, TH), Image.LANCZOS); im.save(path)

def face_images(kind):
    imgs = {}
    for e in EXPRS:
        for m in MOUTHS:
            for b in (0, 1):
                p = os.path.join(FACEDIR, f"{kind}_{e}_{m}_{b}.png")
                if not os.path.exists(p): draw_face(p, e, m, b, kind == "noob")
                imgs[(e, m, b)] = bpy.data.images.load(p, check_existing=True)
    return imgs

def head_mat(name, skin, kind):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.42
    tex = nt.nodes.new("ShaderNodeTexImage"); tex.extension = "EXTEND"; mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs[6].default_value = (*skin, 1); nt.links.new(tex.outputs["Alpha"], mix.inputs[0]); nt.links.new(tex.outputs["Color"], mix.inputs[7]); nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    return m, tex

class RChar:
    def __init__(self, name, skin, shirt, pants, kind="npc", hair=None, hat=None, shades=False, chain=False, logo=None, face_kind=None):
        self.name, self.kind = name, kind; fk = face_kind or ("noob" if kind == "noob" else "std")
        self.root = empty(name); self.body = empty(name+"body", (0, 0, 0), self.root)
        sk, sh, pa = mat(name+"sk", skin, 0.45), mat(name+"sh", shirt, 0.6), mat(name+"pa", pants, 0.62)
        self.torso = rbox(name+"torso", (1.0, 0.5, 1.0), (0, 0, 1.5), sh, 0.035, self.body)
        self.neck = empty(name+"neck", (0, 0, 2.0), self.body)
        self.head = head_mesh(name+"head"); self.head.parent = self.neck; self.head.location = (0, 0, HH/2)
        hm, self.ftex = head_mat(name+"hm", skin, kind); self.head.data.materials.append(hm); self.imgs = face_images(fk)
        self.arm, self.leg, self.hand = {}, {}, {}
        for s, x in (("L", -0.75), ("R", 0.75)):
            p = empty(name+"arm"+s, (x, 0, 1.95), self.body); rbox(name+"armm"+s, (0.5, 0.5, 1.0), (0, 0, -0.45), sk, 0.035, p)
            rbox(name+"slv"+s, (0.52, 0.52, 0.42), (0, 0, -0.16), sh, 0.035, p); self.arm[s] = p; self.hand[s] = empty(name+"hand"+s, (0, 0, -0.95), p)
            q = empty(name+"leg"+s, (x/3, 0, 1.0), self.body); rbox(name+"legm"+s, (0.5, 0.5, 1.0), (0, 0, -0.5), pa, 0.035, q)
            rbox(name+"shoe"+s, (0.52, 0.54, 0.16), (0, -0.01, -0.92), mat(name+"shoe", tuple(c*0.45 for c in pants), 0.5), 0.03, q); self.leg[s] = q
        rbox(name+"belt", (1.02, 0.52, 0.1), (0, 0, 1.03), mat(name+"blt", tuple(c*0.6 for c in pants), 0.5), 0.02, self.body)
        dk = mat("rbxdark", (0.04, 0.04, 0.05), 0.45)
        if kind == "noob":
            org = mat(name+"hp", (1.0, 0.42, 0.03), 0.3)
            band = rbox(name+"band", (0.72, 0.1, 0.09), (0, 0, HH/2+0.03), dk, 0.03, self.head)
            for x in (-1, 1): c = sph(name+"cup", (x*(HR+0.03), 0, 0.02), (0.07, 0.15, 0.17), org, self.head, 20); rbox(name+"bandv", (0.06, 0.08, 0.3), (x*(HR+0.01), 0, 0.2), dk, 0.02, self.head)
            w = text3d("W", (0, -0.2515, 0.04), 0.62, mat(name+"wtx", (0.97, 0.97, 0.97), 0.6), parent=self.torso); w.data.extrude = 0.0015
        if hair:  # blocky layered hair accessory
            hmc = mat(name+"hair", hair, 0.7)
            sph(name+"hairtop", (0, 0.02, HH/2-0.02), (HR+0.035, HR+0.04, 0.12), hmc, self.head, 24)
            rbox(name+"hairback", (0.66, 0.2, 0.42), (0, 0.22, 0.08), hmc, 0.08, self.head)
            import random as _r; rr = _r.Random(len(name))
            for k in range(22):
                a_ = rr.uniform(-2.6, 2.6); el = rr.uniform(0.0, 0.18); r_ = HR+0.02
                t = rbox(name+"tuft", (0.17, 0.12, rr.uniform(0.18, 0.28)), (r_*math.sin(a_), -r_*math.cos(a_)*0.98, HH/2-0.04+el*0.3), hmc, 0.05, self.head)
                t.rotation_euler = (R(-35*math.cos(a_)+rr.uniform(-10, 10)), R(35*math.sin(a_)), a_)
            for k in range(6): f = rbox(name+"fringe", (0.15, 0.08, 0.2), (-0.26+k*0.105, -HR+0.02, HH/2-0.09-abs(k-2.5)*0.02), hmc, 0.04, self.head); f.rotation_euler = (R(-28), R(rr.uniform(-8, 8)), R((k-2.5)*9))
        if hat == "cap":
            cm = mat(name+"cap", (0.06, 0.06, 0.08), 0.5); sph(name+"capd", (0, 0.0, HH/2-0.01), (HR+0.03, HR+0.03, 0.15), cm, self.head, 24); rbox(name+"capb", (0.55, 0.36, 0.04), (0, -HR-0.1, HH/2-0.02), cm, 0.02, self.head)
        if shades:
            sm = mat(name+"shade", (0.01, 0.01, 0.015), 0.05); sm.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 1.0
            for x in (-0.105, 0.105):
                l = rbox(name+"lens", (0.2, 0.05, 0.13), (x, -math.sqrt(HR*HR-x*x)-0.025, 0.06), sm, 0.03, self.head); l.rotation_euler = (0, 0, R(math.degrees(math.asin(x/HR))))
            rbox(name+"bridge", (0.62, 0.035, 0.03), (0, -HR-0.03, 0.105), sm, 0.01, self.head)
            for x in (-1, 1): rbox(name+"arm", (0.03, 0.28, 0.03), (x*(HR-0.005), -0.12, 0.1), sm, 0.01, self.head)
        if chain:
            gold = mat(name+"gold", (1.0, 0.72, 0.12), 0.12); gold.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 1.0
            bpy.ops.mesh.primitive_torus_add(major_radius=0.27, minor_radius=0.03, location=(0, 0, 0)); ch = bpy.context.object; ch.data.materials.append(gold); bpy.ops.object.shade_smooth()
            ch.parent = self.torso; ch.location = (0, -0.1, 0.42); ch.rotation_euler = (R(62), 0, 0); ch.scale = (1, 1.3, 1)
            rbox(name+"pend", (0.13, 0.04, 0.15), (0, -0.27, 0.16), gold, 0.03, self.torso)
        if logo: t = text3d(logo, (0, -0.26, 0.05), 0.3, mat(name+"lg", (1, 1, 1), 0.4), parent=self.torso); t.data.extrude = 0.015
        self.cur = None; self.blink = 0; self.mstate = "c"; self.set_expr("happy" if kind == "noob" else "smug")
    def _apply(self): self.ftex.image = self.imgs[(self.cur, self.mstate, self.blink)]
    def set_expr(self, e):
        self.cur = "cool" if e == "lock" and False else e; self._apply()
    def mouth(self, amp, blink=False):
        self.mstate = "c" if amp < 0.12 else ("h" if amp < 0.5 else "o"); self.blink = int(bool(blink)); self._apply()
    def pose(self, loc, yaw=0, armL=(0, 0, 0), armR=(0, 0, 0), legL=0, legR=0, lean=0, head=(0, 0, 0), sq=1.0, bob=0, roll=0):
        self.root.location = loc; self.root.rotation_euler = (0, 0, R(yaw))
        self.body.location = (0, 0, bob); self.body.rotation_euler = (R(lean), R(roll), 0); self.body.scale = (1/math.sqrt(sq), 1/math.sqrt(sq), sq)
        self.arm["L"].rotation_euler = Euler([R(a) for a in armL]); self.arm["R"].rotation_euler = Euler([R(a) for a in armR])
        self.leg["L"].rotation_euler = (R(legL), 0, 0); self.leg["R"].rotation_euler = (R(legR), 0, 0)
        self.neck.rotation_euler = Euler([R(a) for a in head])

def noob(name="noob"): return RChar(name, (0.98, 0.79, 0.12), (0.05, 0.42, 0.85), (0.38, 0.72, 0.2), "noob")
def pro(name="pro"): return RChar(name, (0.47, 0.49, 0.53), (0.07, 0.07, 0.09), (0.1, 0.1, 0.12), "pro", hair=(0.05, 0.05, 0.06), shades=True, chain=True)

# ---------- fabric + set materials ----------
def _nodes(m):
    m.use_nodes = True; nt = m.node_tree; return nt, nt.nodes["Principled BSDF"]
def cloth(name, col, kind="knit", scale=1.0):
    m = bpy.data.materials.new(name); nt, b = _nodes(m); b.inputs["Roughness"].default_value = 0.85
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); nt.links.new(tc.outputs["Object"], mp.inputs[0])
    wv = nt.nodes.new("ShaderNodeTexWave"); nz = nt.nodes.new("ShaderNodeTexNoise"); nt.links.new(mp.outputs[0], wv.inputs["Vector"]); nt.links.new(mp.outputs[0], nz.inputs["Vector"])
    if kind == "knit":
        wv.wave_type = "BANDS"; wv.bands_direction = "X"; wv.inputs["Scale"].default_value = 22*scale; wv.inputs["Distortion"].default_value = 1.5; wv.inputs["Detail"].default_value = 3
        nz.inputs["Scale"].default_value = 90*scale; nz.inputs["Detail"].default_value = 4
    else:  # denim twill
        wv.wave_type = "BANDS"; wv.bands_direction = "DIAGONAL"; wv.inputs["Scale"].default_value = 60*scale; wv.inputs["Distortion"].default_value = 3.0
        nz.inputs["Scale"].default_value = 30*scale; nz.inputs["Detail"].default_value = 8
    mx = nt.nodes.new("ShaderNodeMath"); mx.operation = "MULTIPLY"; nt.links.new(wv.outputs["Fac"], mx.inputs[0]); nt.links.new(nz.outputs["Fac"], mx.inputs[1])
    cr = nt.nodes.new("ShaderNodeValToRGB"); dark = tuple(c*0.55 for c in col); light = tuple(min(1, c*1.12+0.02) for c in col)
    cr.color_ramp.elements[0].color = (*dark, 1); cr.color_ramp.elements[1].color = (*light, 1); cr.color_ramp.elements[0].position = 0.15; cr.color_ramp.elements[1].position = 0.75
    nt.links.new(mx.outputs[0], cr.inputs[0]); nt.links.new(cr.outputs[0], b.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.45 if kind == "knit" else 0.25; bp.inputs["Distance"].default_value = 0.02
    nt.links.new(mx.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], b.inputs["Normal"])
    if kind == "knit": b.inputs["Sheen Weight"].default_value = 0.6
    return m
def dress(ch, shirt_m=None, pants_m=None):
    for o in ch.root.children_recursive:
        if o.type != "MESH" or not o.data.materials: continue
        n = o.data.materials[0].name
        if shirt_m and (n == ch.name+"sh" or n.startswith(ch.name+"sh.")): o.data.materials[0] = shirt_m
        if pants_m and (n == ch.name+"pa" or n.startswith(ch.name+"pa.")): o.data.materials[0] = pants_m
def wood(name):
    m = bpy.data.materials.new(name); nt, b = _nodes(m); b.inputs["Roughness"].default_value = 0.35
    tc = nt.nodes.new("ShaderNodeTexCoord"); br = nt.nodes.new("ShaderNodeTexBrick"); nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
    br.inputs["Scale"].default_value = 0.9; br.inputs["Brick Width"].default_value = 2.4; br.inputs["Row Height"].default_value = 0.22; br.inputs["Mortar Size"].default_value = 0.004
    br.inputs["Color1"].default_value = (0.42, 0.24, 0.12, 1); br.inputs["Color2"].default_value = (0.55, 0.33, 0.16, 1); br.inputs["Mortar"].default_value = (0.12, 0.06, 0.03, 1)
    wv = nt.nodes.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 3; wv.inputs["Distortion"].default_value = 8; wv.bands_direction = "X"; nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"; mix.inputs[0].default_value = 0.35
    nt.links.new(br.outputs["Color"], mix.inputs[6]); nt.links.new(wv.outputs["Color"], mix.inputs[7]); nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    return m

def _cone(n, r, h, loc, m, parent):
    bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=r, depth=h, location=(0, 0, 0)); o = bpy.context.object; o.name = n
    for v in o.data.vertices: v.co.z += h/2
    bpy.ops.object.shade_smooth(); o.data.materials.append(m); o.parent = parent; o.location = loc; return o
def spiky(ch, col, n=14):
    import random; m = mat(ch.name+"spk", col, 0.55); r = random.Random(3)
    for o in [o for o in ch.head.children if any(k in o.name for k in ("hair", "tuft", "fringe"))]: o.hide_render = True
    sph(ch.name+"hb", (0, 0.03, 0.27), (0.35, 0.36, 0.13), m, ch.head, 20)
    for k in range(n):
        a = -2.7+5.4*k/(n-1); c = _cone(ch.name+"spike", 0.13, 0.42+r.uniform(-0.06, 0.1), (0.25*math.sin(a), -0.25*math.cos(a)*0.9+0.04, 0.33), m, ch.head)
        c.rotation_euler = Euler((R(-55*math.cos(a)), R(55*math.sin(a)), 0), "XYZ")
    for k in range(4): c = _cone(ch.name+"bang", 0.09, 0.26, (-0.18+k*0.12, -0.24, 0.31), m, ch.head); c.rotation_euler = (R(-115), 0, R((k-1.5)*12))
def hoodie(ch):
    t = ch.torso; w = mat(ch.name+"prw", (0.95, 0.95, 0.95), 0.5)
    rbox(ch.name+"pocket", (0.62, 0.03, 0.22), (0, -0.262, -0.3), t.data.materials[0], 0.04, t)
def pro_full(name="pro"):
    P = pro(name); spiky(P, (0.05, 0.05, 0.06)); dress(P, cloth(name+"hood", (0.08, 0.08, 0.1), "knit"), cloth(name+"jeans", (0.12, 0.16, 0.28), "denim")); hoodie(P); return P
def noob_full(name="noob"):
    N = noob(name); dress(N, cloth(name+"knit", (0.05, 0.42, 0.85), "knit"), cloth(name+"jeans", (0.32, 0.65, 0.2), "denim")); return N

def bacon(ch, col=(0.82, 0.42, 0.12)):
    """iconic swoopy 'bacon' hair: cap + long flared strands + side-swept fringe"""
    hide = [o for o in ch.head.children if any(k in o.name for k in ("hair", "tuft", "fringe"))]
    for o in hide: o.hide_render = True
    m = mat(ch.name+"bacon", col, 0.38); m2 = mat(ch.name+"bacon2", tuple(c*0.7 for c in col), 0.4)
    sph(ch.name+"bcap", (0, 0.02, 0.24), (HR+0.03, HR+0.04, 0.16), m, ch.head, 24)
    for k in range(16):
        a = 2*math.pi*k/16; r_ = HR+0.02
        if abs(math.sin(a/2)) < 0.25: continue  # leave the face open (front = angle 0)
        s = rbox(ch.name+"bstrand", (0.17, 0.05, 0.58), (r_*math.sin(a), -r_*math.cos(a), 0.02), m if k % 2 else m2, 0.025, ch.head)
        s.rotation_euler = Euler((R(-24), 0, a), "XYZ")
    for k in range(5):  # fringe swept to one side across the forehead
        s = rbox(ch.name+"bfringe", (0.12, 0.045, 0.3), (-0.17+k*0.08, -HR+0.005, 0.17-k*0.015), m if k % 2 else m2, 0.02, ch.head)
        s.rotation_euler = (R(-6), R(-38), 0)

def hair_ribbon_mat(name, dark=(0.32, 0.13, 0.02), light=(0.98, 0.62, 0.12)):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.22; b.inputs["Specular IOR Level"].default_value = 0.7
    tc = nt.nodes.new("ShaderNodeTexCoord"); wv = nt.nodes.new("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.bands_direction = "X"
    wv.inputs["Scale"].default_value = 1.1; wv.inputs["Distortion"].default_value = 4.0; wv.inputs["Detail"].default_value = 2
    nt.links.new(tc.outputs["Generated"], wv.inputs["Vector"]); cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (*dark, 1); cr.color_ramp.elements[1].color = (*light, 1); cr.color_ramp.elements[0].position = 0.2; cr.color_ramp.elements[1].position = 0.85
    nt.links.new(wv.outputs["Fac"], cr.inputs[0]); nt.links.new(cr.outputs[0], b.inputs["Base Color"]); return m

def bacon2(ch):
    """classic 'bacon hair': short swoop, big volume on top, bangs swept to one side, ends at the ears (our own build)"""
    import random; rr = random.Random(11)
    for o in [o for o in ch.head.children if any(k in o.name for k in ("hair", "tuft", "fringe", "bacon", "bcap", "bstrand"))]: o.hide_render = True
    m = hair_ribbon_mat(ch.name+"ribbon", (0.36, 0.14, 0.03), (0.86, 0.45, 0.12))
    sph(ch.name+"rcap", (0.02, 0.03, HH/2+0.01), (HR+0.07, HR+0.07, 0.18), m, ch.head, 24)
    sph(ch.name+"rvol", (-0.04, -0.06, HH/2+0.08), (0.28, 0.3, 0.12), m, ch.head, 20)
    def ribbon(a, L, z0, flare, sweep=0.0, w=0.2, twist=0.0, r0=HR+0.04):
        pv = empty(ch.name+"rpv", (r0*math.sin(a), -r0*math.cos(a), z0), ch.head)
        pv.rotation_euler = Euler((R(-flare), R(sweep), a), "XYZ")
        r = rbox(ch.name+"rib", (w, 0.045, L), (0, 0, -L/2), m, 0.02, pv); r.rotation_euler = (0, 0, R(twist)); return r
    n = 20
    for k in range(n):
        a = 2*math.pi*k/n + rr.uniform(-0.05, 0.05); c = math.cos(a)
        if c > 0.5:   # bangs: swept across the forehead to the viewer's left, ending above the eyes
            ribbon(a, 0.24+0.06*math.sin(a), HH/2+0.03, 34, sweep=-38, w=0.22, twist=rr.uniform(-8, 8))
        else:         # sides and back: chunky, end around ear level
            ribbon(a, rr.uniform(0.3, 0.37), HH/2+0.02, rr.uniform(14, 22), w=0.21, twist=rr.uniform(-12, 12))
    for k in range(2): ribbon(math.pi*0.85+k*0.5, 0.14, HH/2+0.16, -150, w=0.12, twist=rr.uniform(-20, 20), r0=0.12)
