"""NOOB W Ep2 — Noob vs Pro in Ragdoll Soccer. Stadium, cast, procedural ragdoll animation, moving cameras, screen anchors.
python3 soccer.py stills t1,t2   |   python3 soccer.py frames a b   (env: OUT, PCT, SPP, FAST, STEP, FORCE, GPU)"""
import bpy, math, sys, os, json, random
from mathutils import Vector, Euler, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from base import *
import base as BS
from world import text3d
TL = json.load(open(os.path.join(HERE, "timeline.json"))); L = {int(k): v for k, v in TL["lines"].items()}; D = {int(k): v for k, v in TL["dur"].items()}; EV = TL["ev"]; END = TL["end"]
AMP = json.load(open(os.path.join(HERE, "amp.json")))
K = EV["kick"]; LAND = EV["flip_land"]; BONK = EV["face_bonk"]; POST = EV["post"]; HEAD = EV["head"]; GOAL = EV["goal"]; R0 = EV["replay0"]; R1 = EV["replay1"]; PONY = EV["pony"]; COLD = EV["cold_end"]
T1, T2, T3, T4, T5, T6, T7, T8, T9, T10 = [L[i] for i in range(1, 11)]
PRO0 = Vector((0.0, -38.0, 0)); BALL0 = Vector((0.0, -37.3, 0.33)); NOOBP = Vector((4.3, -48.9, 0)); NET = Vector((2.0, -51.6, 0.38))
GW, GH, GD, GY = 5.0, 3.7, 2.4, -50.0     # goal half-width, height, depth, goal line
def wob(t, f, a, ph=0): return a*math.sin(t*f+ph)

def cube(name, size, loc, m, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.object; o.name = name; o.scale = size
    o.data.materials.append(m)
    if parent: o.parent = parent
    return o

def stripes_mat():
    m = bpy.data.materials.new("pitch"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sp.inputs[0])
    ck = nt.nodes.new("ShaderNodeTexChecker"); ck.inputs["Scale"].default_value = 1.0; sc_ = nt.nodes.new("ShaderNodeVectorMath"); sc_.operation = "SCALE"; sc_.inputs[3].default_value = 1/11.0
    nt.links.new(tc.outputs["Object"], sc_.inputs[0]); nt.links.new(sc_.outputs[0], ck.inputs["Vector"]); gt = ck
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = (0.09, 0.36, 0.08, 1); mx.inputs[7].default_value = (0.14, 0.47, 0.11, 1)
    nt.links.new(gt.outputs["Fac"], mx.inputs[0]); nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 60
    mm = nt.nodes.new("ShaderNodeMix"); mm.data_type = "RGBA"; mm.blend_type = "MULTIPLY"; mm.inputs[0].default_value = 0.12
    nt.links.new(mx.outputs[2], mm.inputs[6]); nt.links.new(nz.outputs["Color"], mm.inputs[7]); nt.links.new(mm.outputs[2], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.85
    return m

def ball_mat():
    m = bpy.data.materials.new("ball"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 3.2; vo.feature = "F1"
    r = nt.nodes.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position = 0.28; r.color_ramp.elements[0].color = (0.02, 0.02, 0.02, 1); r.color_ramp.elements[1].position = 0.3; r.color_ramp.elements[1].color = (0.97, 0.97, 0.97, 1)
    nt.links.new(vo.outputs["Distance"], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.35; return m

def build_stadium():
    random.seed(5)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); g = bpy.context.object; g.scale = (110, 150, 1); g.data.materials.append(stripes_mat())
    W = mat("line", (0.97, 0.97, 0.97), 0.5)
    def line(x, y, sx, sy): cube("ln", (sx, sy, 0.02), (x, y, 0.012), W)
    line(0, 0, 64, 0.22); line(-32, 0, 0.22, 100); line(32, 0, 0.22, 100); line(0, 50, 64, 0.22); line(0, -50, 64, 0.22)
    for sy in (-1, 1):
        y0 = sy*50; line(0, y0-sy*16, 32, 0.22); line(-16, y0-sy*8, 0.22, 16); line(16, y0-sy*8, 0.22, 16)
        line(0, y0-sy*6, 16, 0.22); line(-8, y0-sy*3, 0.22, 6); line(8, y0-sy*3, 0.22, 6)
        cube("spot", (0.35, 0.35, 0.02), (0, y0-sy*11, 0.012), W)
    bpy.ops.mesh.primitive_torus_add(major_radius=9, minor_radius=0.11, major_segments=96, location=(0, 0, 0.012)); c = bpy.context.object; c.scale = (1, 1, 0.05); c.data.materials.append(W)
    # goals: posts, crossbar, net (wireframe)
    post = mat("post", (0.98, 0.98, 0.98), 0.2)
    for sy in (-1, 1):
        y0 = sy*abs(GY)
        for x in (-GW, GW):
            bpy.ops.mesh.primitive_cylinder_add(radius=0.12, depth=GH, location=(x, y0, GH/2)); bpy.context.object.data.materials.append(post)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.12, depth=2*GW, location=(0, y0, GH), rotation=(0, math.pi/2, 0)); bpy.context.object.data.materials.append(post)
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, y0+sy*GD/2, GH/2)); n = bpy.context.object; n.scale = (2*GW, GD, GH)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        sub = n.modifiers.new("sub", "SUBDIVIDE") if hasattr(bpy.types, "SubdivideModifier") else None
        bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.subdivide(number_cuts=14); bpy.ops.object.mode_set(mode="OBJECT")
        wf = n.modifiers.new("wf", "WIREFRAME"); wf.thickness = 0.03; n.data.materials.append(mat("net", (0.95, 0.95, 0.95), 0.6))
    # ad boards + stands with crowd + floodlights
    ad = mat("ad", (0.1, 0.35, 0.95), 0.4, 0.4); adw = mat("adw", (1, 1, 1), 0.4, 0.8)
    for sy in (-1, 1):
        cube("adb", (70, 0.2, 1.0), (0, sy*56, 0.5), ad)
        for k in range(-3, 4): text3d("NOOB W", (k*10, sy*55.85, 0.5), 0.75, adw, rot=(math.radians(90), 0, math.pi if sy < 0 else 0), extrude=0.01)
    for sx in (-1, 1): cube("adb", (0.2, 112, 1.0), (sx*36, 0, 0.5), ad)
    grey = mat("stand", (0.62, 0.64, 0.68), 0.7); seat = mat("seat", (0.8, 0.12, 0.12), 0.6)
    fans = [mat(f"fan{i}", c, 0.7) for i, c in enumerate([(0.9, 0.2, 0.2), (0.15, 0.35, 0.95), (0.95, 0.85, 0.2), (0.95, 0.95, 0.95), (0.2, 0.75, 0.3), (0.95, 0.5, 0.15)])]
    for side in ("E", "W", "S", "N"):
        for row in range(10):
            d = 3.0+row*1.6; h = 0.9+row*1.05
            if side in ("E", "W"):
                sx = 1 if side == "E" else -1; cube("st", (1.6, 120, 0.5), (sx*(36+d), 0, h), grey); cube("se", (0.6, 120, 0.6), (sx*(36+d-0.3), 0, h+0.55), seat)
            else:
                sy = 1 if side == "N" else -1; cube("st", (80, 1.6, 0.5), (0, sy*(56+d), h), grey); cube("se", (80, 0.6, 0.6), (0, sy*(56+d-0.3), h+0.55), seat)
        n_ = 160 if side in ("E", "W") else 120
        for i in range(n_):
            row = random.randint(0, 9); d = 3.0+row*1.6; h = 0.9+row*1.05+1.1
            if side in ("E", "W"):
                sx = 1 if side == "E" else -1; p = (sx*(36+d-0.2), random.uniform(-58, 58), h)
            else:
                sy = 1 if side == "N" else -1; p = (random.uniform(-38, 38), sy*(56+d-0.2), h)
            cube("fan", (0.45, 0.45, 0.8), p, fans[i % 6])
    roof = mat("roof", (0.85, 0.87, 0.9), 0.4); dark = mat("steel", (0.3, 0.32, 0.36), 0.5)
    for sx in (-1, 1):
        r_ = cube("roof", (14, 124, 0.35), (sx*48, 0, 15.5), roof); r_.rotation_euler = (0, math.radians(sx*-10), 0)
        for y in range(-60, 61, 15): cube("col", (0.5, 0.5, 15), (sx*55, y, 7.5), dark)
    for sy in (-1, 1):
        r_ = cube("roof", (84, 12, 0.35), (0, sy*67, 15.5), roof); r_.rotation_euler = (math.radians(sy*10), 0, 0)
    cube("jumbo_f", (16, 0.6, 8.6), (0, 72, 22), mat("jf", (0.1, 0.25, 0.85), 0.4)); cube("jumbo", (15, 0.7, 7.6), (0, 71.9, 22), mat("js", (0.02, 0.03, 0.06), 0.2, 0.3))
    text3d("NOOB W", (0, 71.5, 22), 2.6, mat("jt", (1, 1, 1), 0.3, 3.0), rot=(math.radians(90), 0, math.pi), extrude=0.02)
    lightm = mat("flood", (1, 1, 0.95), 0.1, 12.0)
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx*44, sy*64
            bpy.ops.mesh.primitive_cylinder_add(radius=0.45, depth=34, location=(x, y, 17)); bpy.context.object.data.materials.append(grey)
            p = cube("panel", (5, 0.6, 3), (x, y, 34), lightm); p.rotation_euler = (math.radians(70), 0, math.atan2(-y, -x)+math.pi/2)
    sc = bpy.context.scene; sc.world.node_tree.nodes["Background"].inputs[1].default_value = 1.0

def body_pivot(C, lean, roll=0.0, pivot=1.2, bob=0.0):
    """Rotate the body about the hips (not the feet) for flips and falls."""
    C.body.rotation_euler = (math.radians(lean), math.radians(roll), 0)
    P = Vector((0, 0, pivot)); v = Euler((math.radians(lean), math.radians(roll), 0)).to_matrix() @ P
    C.body.location = P - v + Vector((0, 0, bob))

def ragdoll_limbs(t, a=1.0):
    return dict(armL=(-90+wob(t, 17, 70*a), wob(t, 13, 25*a), -40+wob(t, 11, 40*a)), armR=(-90+wob(t, 15, 70*a, 1), wob(t, 12, 25*a, 2), 40+wob(t, 9, 40*a, 1)),
                legL=wob(t, 19, 55*a), legR=wob(t, 16, 55*a, 2))

# ---------------- PRO (blue kit) ----------------
def pro_state(tt, P):
    if tt < T3:  # aura farming: skill moves around the ball
        s = tt*9; P.pose(tuple(PRO0+Vector((0.4*math.sin(tt*2.2), 0, 0))), 180+20*math.sin(tt*3), armL=(-20+15*math.sin(s), 0, -35), armR=(-20-15*math.sin(s), 0, 35),
                         legL=35*math.sin(s), legR=-35*math.sin(s), bob=abs(math.sin(s))*0.1, head=(10, 0, 0)); P.set_expr("smug")
    elif tt < K-0.38:  # charging POWER / HEIGHT
        u = ramp(tt, T3, K-0.4); P.pose(tuple(PRO0), 180, armL=(-30, 0, -50-20*u), armR=(-30, 0, 50+20*u), legL=10, legR=-10, lean=12*u, bob=-0.15*u, sq=1-0.08*u+0.02*math.sin(tt*30)*u, head=(15, 0, 0))
        P.set_expr("lock" if u > 0.3 else "smug")
    elif tt < K:  # wind-up
        u = ease(ramp(tt, K-0.38, K)); P.pose(tuple(PRO0), 180, armL=(-60*u, 0, -60), armR=(40*u, 0, 60), legL=0, legR=70*u, lean=-8*u, head=(10, 0, 0)); P.set_expr("lock")
    elif tt < LAND:  # slips on the ball -> 1.25 backflip, ragdoll limbs
        u = ramp(tt, K, LAND); z = lerp(0, -0.9, u)+1.9*math.sin(math.pi*u)
        rg = ragdoll_limbs(tt, 1.0); P.pose((PRO0.x, PRO0.y-1.4*u, 0), 180, armL=rg["armL"], armR=rg["armR"], legL=-110+rg["legL"]*0.5, legR=-140+rg["legR"]*0.4, head=(wob(tt, 20, 25), 0, wob(tt, 14, 30)))
        P.root.location.z = z; body_pivot(P, -450*eout(u)); P.set_expr("shock")
    elif tt < T7-0.2:  # flat on his back; ball smacks his face
        k = tt-LAND; bonk = math.exp(-max(0, tt-BONK)*7)*(tt > BONK)
        P.pose((PRO0.x, PRO0.y-1.4, 0), 180, armL=(-90, 0, -80+10*math.sin(k*3)), armR=(-90, 0, 80), legL=-20+8*math.exp(-k*6)*math.sin(k*30), legR=10, head=(-25*bonk, 0, 0), sq=1-0.25*bonk)
        P.root.location.z = -0.9+0.15*math.exp(-k*9)*abs(math.sin(k*25)); body_pivot(P, -90); P.set_expr("shock" if tt < BONK+1.2 else "angry")
    elif tt < R0:  # sits up, furious
        u = ease(ramp(tt, T7-0.2, T7+0.2)); k = tt-T7
        P.pose((PRO0.x, PRO0.y-1.4, 0), 180, armL=(-40, 0, -30), armR=(-160+25*math.sin(k*14), 0, 20), legL=-90, legR=-90, head=(0, 0, 10*math.sin(k*6)))
        P.root.location.z = lerp(-0.9, -0.75, u); body_pivot(P, lerp(-90, -10, u)); P.set_expr("angry")
    else:  # face down, crashing out (tantrum)
        k = tt-R1; a = 1.0 if tt > T9 else 0.35
        P.pose((PRO0.x, PRO0.y-1.4, 0), 180, armL=(-170+wob(k, 18, 35*a), 0, -40+wob(k, 9, 30*a)), armR=(-170+wob(k, 16, 35*a, 1), 0, 40+wob(k, 10, 30*a)),
               legL=70+wob(k, 20, 45*a), legR=70+wob(k, 20, 45*a, math.pi), head=(0, 0, wob(k, 7, 20*a)))
        P.root.location.z = -0.9; body_pivot(P, 90); P.set_expr("sad")

# ---------------- NOOB (red kit) ----------------
def noob_state(t, tt, N):
    pick = math.sin(tt*6)*8
    if tt < HEAD:  # AFK by the post, picking nose; whispers to camera on "Chat"
        whisper = ramp(tt, T4-0.1, T4+0.15)*(1-ramp(tt, K-0.1, K+0.2))
        N.pose(tuple(NOOBP), 180+25*whisper, armL=(-110*whisper, 0, -40*whisper), armR=(-150+pick, 0, 35), lean=-4, head=(0, 0, 35*whisper), bob=0.03*math.sin(tt*2))
        N.set_expr("smug")
    elif tt < GOAL+0.9:  # ball bonks his head
        k = tt-HEAD; j = math.exp(-k*6)
        N.pose(tuple(NOOBP), 180+20*math.sin(k*8)*j, armL=(-40*j, 0, -30), armR=(-60, 0, 40), head=(30*j, 0, 20*math.sin(k*10)*j), sq=1-0.2*j, lean=8*j)
        N.set_expr("shock")
    elif tt < T7:  # "six... seven?!" alternating palms
        k = tt-T6; on = ramp(tt, T6+0.1, T6+0.25)
        N.pose(tuple(NOOBP), 180, armL=(-95-30*math.sin(k*11)*on, 0, -28), armR=(-95+30*math.sin(k*11)*on, 0, 28), bob=abs(math.sin(k*11))*0.08*on, head=(0, 0, 10*math.sin(k*5.5)*on))
        N.set_expr("shock" if tt < T6+0.6 else "happy")
    elif tt < PONY:  # laughing
        k = tt-T7; N.pose(tuple(NOOBP), 180, armL=(-30, 0, -20), armR=(-150+10*math.sin(k*20), 0, 30), bob=abs(math.sin(k*14))*0.06, lean=-10+5*math.sin(k*14)); N.set_expr("happy")
    else:  # ride the pony + skill issue
        k = tt-PONY; s = k*13; stop = ramp(tt, T10-0.15, T10+0.2)
        N.pose(tuple(NOOBP+Vector((0, 1.2, 0))), 180+30*math.sin(k*1.5)*(1-stop), armL=(-80, 0, -10), armR=(lerp(-165, -80, stop), 0, 0),
               legL=lerp(35*math.sin(s), 0, stop), legR=lerp(-35*math.sin(s), 0, stop), bob=abs(math.sin(s))*0.3*(1-stop), head=(0, 0, -10*stop))
        N.arm["R"].rotation_euler.z = math.radians(30+40*math.sin(s*0.5)*(1-stop))
        N.set_expr("happy" if tt < T10-0.2 else "smug")

# ---------------- BALL ----------------
def arc(a, b, u, h): return a.lerp(b, u)+Vector((0, 0, h*math.sin(math.pi*u)))
def ball_state(tt, ball, P, N):
    bpy.context.view_layer.update()
    if tt < T3:
        a = tt*7.5; ball.location = PRO0+Vector((0.75*math.cos(a), 0.75*math.sin(a)+0.6, 0.33+0.9*abs(math.sin(tt*4.5))))
    elif tt < K:
        ball.location = BALL0
    elif tt < BONK:
        face = P.head.matrix_world.translation+Vector((0, 0, 0.5)); u = ramp(tt, K, BONK)
        ball.location = BALL0.lerp(face, u)+Vector((0, 0, 7.5*math.sin(math.pi*u)))
    elif tt < POST:
        face = P.head.matrix_world.translation+Vector((0, 0, 0.5)); ball.location = arc(face, Vector((GW-0.25, GY+0.15, 2.9)), ramp(tt, BONK, POST), 2.2)
    elif tt < HEAD:
        top = N.head.matrix_world.translation+Vector((0, 0, 0.62)); ball.location = arc(Vector((GW-0.25, GY+0.15, 2.9)), top, ramp(tt, POST, HEAD), 0.6)
    elif tt < GOAL:
        top = N.head.matrix_world.translation+Vector((0, 0, 0.62)); ball.location = arc(top, NET, ramp(tt, HEAD, GOAL), 0.8)
    else:
        k = tt-GOAL; ball.location = NET+Vector((0, -0.3*eout(k*2), 0.35*math.exp(-k*5)*abs(math.sin(k*18))))
    ball.rotation_euler = (tt*9, tt*5, 0)

# ---------------- CAMERA ----------------
def shake(t, t0, p, d=0.45):
    if not (t0 <= t < t0+d): return Vector()
    a = p*(1-(t-t0)/d)**2; return Vector((math.sin(t*97)*a, math.sin(t*71+1)*a, math.sin(t*83+2)*a))
def camera(t, tt, P, N, ball):
    bpy.context.view_layer.update(); ph = P.head.matrix_world.translation; nh = N.head.matrix_world.translation; hip = P.torso.matrix_world.translation; b = ball.location
    if t < COLD:  # cold open: frozen mid-flip, slow orbit + push in
        u = t/COLD; a = math.radians(lerp(60, 85, u)); loc = ph+Vector((3.6*math.cos(a), 1.4*math.sin(a), 1.1)); tgt = ph+Vector((0, 0, lerp(1.9, 0.7, u))); lens = lerp(22, 28, u)
    elif t < T2-0.05:  # aura farming orbit
        a = math.radians(lerp(-70, 50, ease(ramp(t, COLD, T2)))); loc = PRO0+Vector((6.2*math.sin(a), 6.2*math.cos(a), 2.0)); tgt = PRO0+Vector((0, 0.3, 1.1)); lens = 26
    elif t < T3-0.1:  # noob AFK at the post
        u = ease(ramp(t, T2, T3)); loc = Vector((lerp(7.5, 5.6, u), lerp(-43.5, -45.8, u), lerp(2.0, 2.7, u))); tgt = nh+Vector((0, 0, -0.2)); lens = lerp(28, 34, u)
    elif t < T4-0.05:  # power charge: low hero angle, push in
        u = ease(ramp(t, T3, T4)); loc = Vector((lerp(1.4, 0.7, u), lerp(-34.4, -35.6, u), lerp(0.4, 0.7, u))); tgt = ph+Vector((0, 0, -0.2)); lens = lerp(22, 30, u)
    elif t < K-0.4:  # "chat..." whisper close-up
        u = ease(ramp(t, T4, K)); loc = nh+Vector((lerp(-0.8, -1.3, u), lerp(3.8, 3.3, u), -0.25)); tgt = nh+Vector((0, 0, -0.3)); lens = 34
    elif t < GOAL+0.65:  # the play: side tracking camera that follows the ball
        u = ramp(t, K-0.4, GOAL+0.6); f = b.lerp(Vector((1.5, -45, 1.5)), 0.35)
        loc = Vector((-11+3*u, f.y+4.5-3*u, 3.2+1.5*math.sin(math.pi*u))); tgt = b.lerp(f, 0.4); lens = 26
        if t > GOAL-0.15: loc = loc.lerp(Vector((-4.5, -44.5, 2.2)), ease(ramp(t, GOAL-0.15, GOAL+0.5))); tgt = tgt.lerp(NET+Vector((0, 0, 0.6)), ease(ramp(t, GOAL-0.15, GOAL+0.5))); lens = lerp(26, 34, ramp(t, GOAL-0.15, GOAL+0.5))
    elif t < T7-0.1:  # six seven: front close, zoom punch
        u = ease(ramp(t, GOAL+0.65, T7)); punch = math.exp(-max(0, t-T6-0.3)*5)*(t > T6+0.3)
        loc = nh+Vector((lerp(-1.4, 0.8, u), lerp(3.6, 3.0, u), -0.3)); tgt = nh+Vector((0, 0, -0.35)); lens = 30+14*punch
    elif t < R0:  # pro sitting, furious
        u = ease(ramp(t, T7-0.1, R0)); loc = ph+Vector((lerp(1.9, 1.3, u), lerp(2.6, 2.0, u), 0.2)); tgt = ph+Vector((0, 0, -0.1)); lens = 36
    elif t < R1:  # REPLAY: slow-mo, ball-level close-up on the slip
        u = ramp(t, R0, R1); loc = Vector((lerp(-4.2, -3.4, u), lerp(-34.6, -35.4, u), lerp(0.7, 1.4, u))); tgt = BALL0.lerp(hip, 0.35+ease(u)*0.5); lens = lerp(32, 26, u)
    elif t < PONY:  # top-down on the crash out
        u = ramp(t, R1, PONY); loc = hip+Vector((0.8*math.sin(u*2), -0.8+0.8*math.cos(u*2), 6.5-1.2*u)); tgt = hip; lens = 28
    else:  # pony dance orbit -> skill issue close-up
        u = ease(ramp(t, PONY, T10)); a = math.radians(lerp(130, 190, u)); c = N.torso.matrix_world.translation
        loc = c+Vector((4.2*math.sin(a), 4.2*math.cos(a)*-1, 0.6)) if t < T10 else nh+Vector((0.3, 2.6, -0.1)); tgt = c+Vector((0, 0, 0.6)) if t < T10 else nh+Vector((0, 0, -0.1))
        if t < T10: loc = c+Vector((4.2*math.sin(a), -4.2*math.cos(a), 0.6))
        lens = 30 if t < T10 else lerp(32, 38, ramp(t, T10, T10+1.5))
    loc = loc+shake(t, K, 0.12)+shake(t, LAND, 0.25)+shake(t, BONK, 0.3)+shake(t, POST, 0.18)+shake(t, HEAD, 0.15)+shake(t, GOAL, 0.25, 0.6)+shake(t, T6+0.3, 0.1)
    return loc, tgt, lens

def story_time(t):
    if t < COLD: return K+1.18+(BONK+0.3-(K+1.18))*(t/COLD)**1.6   # cold open: slow-mo, ball about to smash his face
    if R0 <= t < R1: return K-0.5+(t-R0)*0.55   # slow-mo replay of the slip
    return t

def main():
    from bpy_extras.object_utils import world_to_camera_view
    mode = ARGS[0]
    sc = setup(50 if mode == "stills" else 100)
    s = bpy.data.objects["sun"]; s.data.energy = 4.2; s.rotation_euler = (math.radians(42), math.radians(10), math.radians(150))
    build_stadium()
    N = Char("noob", (1.0, 0.78, 0.05), (0.86, 0.1, 0.12), (0.96, 0.96, 0.96), "noob")
    P = Char("pro", (0.62, 0.64, 0.68), (0.12, 0.32, 0.95), (0.96, 0.96, 0.96), "pro")
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.33, segments=32, ring_count=16); ball = bpy.context.object; ball.name = "ball"; bpy.ops.object.shade_smooth(); ball.data.materials.append(ball_mat())
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24
    def frame(t):
        tt = story_time(t)
        pro_state(tt, P); noob_state(t, tt, N)
        f = min(int(t*FPS), len(AMP["noob"])-1)
        N.mouth(AMP["noob"][f], (t % 2.9) < 0.08); P.mouth(AMP["pro"][f])
        ball_state(tt, ball, P, N)
        loc, tgt, lens = camera(t, tt, P, N, ball)
        cam.location = loc; cam.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = lens
        bpy.context.view_layer.update()
        pts = {"pro": P.head.matrix_world.translation+Vector((0, 0, 0.75)), "noob": N.head.matrix_world.translation+Vector((0, 0, 0.75)), "ball": ball.location}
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
