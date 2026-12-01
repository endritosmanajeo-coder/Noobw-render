"""NOOB W Ep6 — 99 Nights in the Forest: the pro vs the Deer. python3 scene6.py stills t1,t2 | frames a b"""
import bpy, math, sys, os, json, random
from mathutils import Vector, Euler
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from base import *
from world import text3d
from blocky import mat, rbox
TL = json.load(open(os.path.join(HERE, "timeline.json"))); L = {int(k): v for k, v in TL["lines"].items()}; D = {int(k): v for k, v in TL["dur"].items()}; EV = TL["ev"]; END = TL["end"]
AMP = json.load(open(os.path.join(HERE, "amp.json")))
COLD, LEAVE, DEER, TURN, DIVE, FOUT, ENTER, FLASH = (EV[k] for k in ("cold_end", "leave", "deer", "turn", "dive", "fireout", "enter", "flash"))
T = [L[i] for i in range(0, 11)]
R = math.radians
FIRE = Vector((0, 0, 0)); NOOBP = Vector((-2.0, -1.4, 0)); PRO0 = Vector((1.6, -1.8, 0)); FAR = Vector((4.5, -7.5, 0)); DEER0 = Vector((15.0, -9.5, 0)); CHOP = FAR+Vector((-1.4, -1.0, 0)); DSPOT = FAR+Vector((2.1, -1.1, 0)); DSTOP = Vector((2.9, -4.7, 0)); DIN = Vector((2.1, -3.0, 0)); DIVEP = Vector((1.3, -1.2, 0))
def wob(t, f, a, ph=0): return a*math.sin(t*f+ph)
def cube(name, size, loc, m, parent=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.name = name; o.scale = size; o.data.materials.append(m)
    if parent: o.parent = parent
    return o
def cyl(name, r, depth, loc, m, parent=None, rot=(0, 0, 0), v=16):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, vertices=v, location=(0, 0, 0)); o = bpy.context.object; o.name = name; o.data.materials.append(m)
    if parent: o.parent = parent
    o.location = loc; o.rotation_euler = rot; return o
def cone(name, r, depth, loc, m, parent=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cone_add(radius1=r, depth=depth, vertices=12, location=(0, 0, 0)); o = bpy.context.object; o.name = name; o.data.materials.append(m)
    if parent: o.parent = parent
    o.location = loc; o.rotation_euler = rot; return o

def the_deer():
    """Our blocky take on the Deer: bipedal, dark red-brown, giant googly eyes, pink snout, gaping mouth, big antlers, long spindly black clawed arms."""
    root = empty("deer"); fur = mat("dfur", (0.3, 0.11, 0.08), 0.8); fur2 = mat("dfur2", (0.24, 0.08, 0.06), 0.8); pink = mat("dpink", (0.95, 0.55, 0.5), 0.6)
    blk = mat("dblk", (0.03, 0.02, 0.02), 0.5); wht = mat("dwht", (0.98, 0.98, 0.98), 0.3); ant = mat("dant", (0.16, 0.08, 0.05), 0.7)
    legs = {}
    for s in (-1, 1):
        lp_ = empty("dleg", (s*0.45, 0, 2.2), root); legs[s] = lp_
        rbox("dthigh", (0.55, 0.6, 1.2), (0, 0.1, -0.5), fur2, 0.15, lp_); rbox("dshin", (0.32, 0.32, 1.1), (0, 0.35, -1.5), fur2, 0.08, lp_); rbox("dhoof", (0.4, 0.5, 0.18), (0, 0.2, -2.1), blk, 0.05, lp_)
    body = empty("dbody", (0, 0, 2.2), root)
    rbox("dtorso", (1.4, 1.0, 1.9), (0, 0.1, 0.95), fur, 0.35, body); rbox("dchest", (1.1, 0.3, 1.2), (0, -0.4, 1.1), fur2, 0.15, body)
    neck = empty("dneck", (0, -0.2, 1.95), body); rbox("dnk", (0.55, 0.55, 0.7), (0, -0.1, 0.25), fur, 0.15, neck)
    head = empty("dhead", (0, -0.2, 0.75), neck); P = {"root": root, "body": body, "head": head, "legs": legs}
    rbox("dskull", (1.05, 0.95, 0.95), (0, 0, 0.2), fur, 0.3, head); rbox("dsnout", (0.7, 0.75, 0.6), (0, -0.62, -0.08), pink, 0.22, head)
    mouth = sph("dmouth", (0, -1.0, -0.22), (0.16, 0.05, 0.17), blk, head); P["mouth"] = mouth
    sph("dnose", (0, -1.0, 0.13), (0.11, 0.05, 0.07), blk, head)
    P["eyes"] = []
    for s in (-1, 1):
        e = sph("deye", (s*0.3, -0.42, 0.42), (0.28, 0.12, 0.28), wht, head); pu = sph("dpupil", (s*0.3, -0.53, 0.42), (0.13, 0.04, 0.13), blk, head); P["eyes"].append((e, pu))
        ear = rbox("dear", (0.12, 0.45, 0.5), (s*0.62, 0.05, 0.6), fur, 0.06, head); ear.rotation_euler = (R(-10), R(s*-35), 0); rbox("dearin", (0.05, 0.32, 0.36), (s*0.66, 0.0, 0.6), pink, 0.03, head).rotation_euler = (R(-10), R(s*-35), 0)
        a0 = Vector((s*0.3, 0.1, 0.65))
        cyl("dant", 0.07, 1.4, a0+Vector((s*0.35, 0.05, 0.6)), ant, head, (0, R(s*35), 0), 8)
        for k, (dx, dz, a) in enumerate(((0.55, 0.9, 70), (0.85, 1.15, 25), (0.35, 1.25, -10))): cyl("dtine", 0.045, 0.7, a0+Vector((s*dx, 0.05, dz)), ant, head, (0, R(s*a), 0), 8)
    P["arms"] = {}
    for s in (-1, 1):
        ap = empty("darm", (s*0.75, -0.1, 1.7), body); P["arms"][s] = ap
        rbox("dupper", (0.22, 0.22, 1.5), (0, 0, -0.75), blk, 0.05, ap); fo = empty("dfore", (0, 0, -1.5), ap); P["arms"][(s, "f")] = fo
        rbox("dlower", (0.18, 0.18, 1.5), (0, 0, -0.75), blk, 0.05, fo)
        for k in range(4): cone("dclaw", 0.05, 0.75, ((k-1.5)*0.09, -0.05, -1.75), blk, fo, (R(180+8*(k-1.5)), R(10*(k-1.5)), 0))
    return P

def build_camp():
    random.seed(13)
    bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, 0)); g = bpy.context.object; g.data.materials.append(ground_mat("forestg", (0.12, 0.3, 0.1), (0.14, 0.33, 0.11), 0.4))
    bark = mat("bark", (0.22, 0.14, 0.09), 0.8); leaf = [mat(f"cl{i}", c, 0.8) for i, c in enumerate(((0.07, 0.22, 0.08), (0.09, 0.27, 0.09), (0.06, 0.18, 0.07)))]
    for i in range(110):
        a = random.uniform(0, 6.283); r = random.uniform(11, 60); x, y = r*math.cos(a), r*math.sin(a)
        def dseg(p, a, b): ab = b-a; u = max(0, min(1, (p-a).dot(ab)/ab.length_squared)); return (p-(a+ab*u)).length
        q = Vector((x, y)); A_, B_, C_ = Vector((0, 0)), Vector((4.5, -7.5)), Vector((16, -9.5))
        if min(dseg(q, A_, B_), dseg(q, B_, C_)) < 4.0: continue
        h = random.uniform(7, 13); cube("trunk", (0.9, 0.9, h), (x, y, h/2), bark); cube("canopy", (4.2, 4.2, 3.2), (x, y, h+0.6), leaf[i % 3]); cube("canopy2", (3.0, 3.0, 2.2), (x, y, h+2.8), leaf[(i+1) % 3])
    log = mat("log", (0.55, 0.32, 0.17), 0.8); logend = mat("logend", (0.82, 0.62, 0.4), 0.7)
    for k in range(4): cyl("flog", 0.22, 1.9, (0, 0, 0.25), log, None, (R(90), 0, R(45*k+20)))
    stone = mat("stone", (0.4, 0.4, 0.42), 0.9)
    for k in range(14): a = k/14*6.283; sph("ring", (0.95*math.cos(a), 0.95*math.sin(a), 0.12), (0.22, 0.22, 0.16), stone, None, 10)
    bpy.ops.mesh.primitive_torus_add(major_radius=4.6, minor_radius=0.05, major_segments=96, location=(0, 0, 0.03)); circ = bpy.context.object; circ.data.materials.append(mat("circle", (1.0, 0.55, 0.2), 0.3, 1.5)); circ.scale = (1, 1, 0.2)
    tents = mat("tg", (0.15, 0.45, 0.2), 0.8), mat("tb", (0.12, 0.25, 0.6), 0.8), mat("tr", (0.6, 0.15, 0.12), 0.8)
    for k, (x, y, rot) in enumerate(((-4.0, 3.2, 20), (3.4, 3.8, -30), (-5.2, -2.2, 70))):
        tp = empty("tent", (x, y, 0)); tp.rotation_euler = (0, 0, R(rot))
        for s in (-1, 1): cube("tside", (1.6, 2.6, 0.06), (s*0.62, 0, 0.75), tents[k], tp, (0, R(s*40), 0))
    cube("choptrunk", (0.9, 0.9, 9), (CHOP.x, CHOP.y, 4.5), bark); cube("chopcan", (4.0, 4.0, 3.0), (CHOP.x, CHOP.y, 9.6), leaf[1])
    for p, rz in (((-2.0, -1.0, 0.3), 70), ((2.3, 1.6, 0.3), -20)): cyl("seatlog", 0.3, 1.8, p, log, None, (R(90), 0, R(rz)))
    for k in range(5): cyl("pile", 0.18, 1.2, (2.6+0.1*k, -2.9+0.3*(k % 2), 0.2+0.3*(k//2)), log, None, (R(90), 0, R(80)))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=3, location=(-40, 70, 45)); bpy.context.object.data.materials.append(mat("moon", (0.9, 0.92, 1.0), 0.5, 5.0))
    for i in range(50):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.25, segments=6, ring_count=4, location=(random.uniform(-90, 90), random.uniform(60, 95), random.uniform(20, 70))); bpy.context.object.data.materials.append(mat("star", (1, 1, 1), 0.5, 8.0) if i == 0 else bpy.data.materials["star"])
    return circ

def story_time(t):
    if t < COLD: return TURN-0.75+0.5*(t/COLD)
    return t

def main():
    from bpy_extras.object_utils import world_to_camera_view
    mode = ARGS[0]; sc = setup(50 if mode == "stills" else 100)
    for n in sc.world.node_tree.nodes:
        if n.type == "BACKGROUND": n.inputs[1].default_value = 0.12
    s = bpy.data.objects["sun"]; s.data.energy = 0.7; s.data.color = (0.55, 0.65, 1.0); s.rotation_euler = (R(55), R(10), R(160))
    circ = build_camp()
    P = Char("pro", (0.62, 0.64, 0.68), (0.06, 0.06, 0.08), (0.08, 0.08, 0.1), "pro")
    N = Char("noob", (1.0, 0.78, 0.05), (0.1, 0.45, 1.0), (0.2, 0.72, 0.25), "noob")
    Dr = the_deer()
    flames = []
    fm = [mat("fl0", (1.0, 0.25, 0.02), 0.3, 3.5), mat("fl1", (1.0, 0.5, 0.05), 0.3, 4.5), mat("fl2", (1.0, 0.85, 0.35), 0.3, 6.0)]
    for j, (dx, dy, r, h, c) in enumerate(((0, 0, 0.42, 1.25, 0), (0.25, 0.1, 0.25, 0.85, 0), (-0.22, 0.15, 0.26, 0.9, 0), (0.05, -0.25, 0.24, 0.8, 0), (0.08, 0.05, 0.28, 0.95, 1), (-0.1, -0.08, 0.2, 0.7, 1), (0, 0, 0.14, 0.55, 2))):
        fo = cone(f"flame{j}", r, h, (dx, dy, 0.35+h/2), fm[c]); fo["h"] = h; flames.append(fo)
    fl = bpy.data.lights.new("fire", "POINT"); fl.color = (1.0, 0.55, 0.22); fl.shadow_soft_size = 0.5; firel = bpy.data.objects.new("firel", fl); sc.collection.objects.link(firel); firel.location = (0, 0, 1.4)
    torch = cyl("flash", 0.09, 0.5, (0, 0, 0), mat("flashy", (1.0, 0.82, 0.1), 0.4)); cyl("fband", 0.095, 0.12, (0, 0, 0.05), mat("fband", (0.05, 0.05, 0.05), 0.5), torch); cyl("flens", 0.1, 0.03, (0, 0, 0.26), mat("flens", (1, 1, 0.95), 0.1, 6.0), torch)
    beam = cone("beam", 1.2, 6.0, (0, 0, 0), mat("beamm", (1.0, 0.97, 0.8), 0.2, 1.2)); beam.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.12
    spl = bpy.data.lights.new("spot", "SPOT"); spl.spot_size = R(40); spl.energy = 0; spot = bpy.data.objects.new("spot", spl); sc.collection.objects.link(spot)
    axe = empty("axe"); cyl("axh", 0.05, 1.1, (0, 0, -0.1), mat("axhm", (0.45, 0.28, 0.14), 0.7), axe); cube("axb", (0.06, 0.38, 0.3), (0, -0.16, -0.55), mat("axbm", (0.7, 0.72, 0.75), 0.25), axe)
    Dr["root"].scale = (1.15,)*3
    nlog = cyl("lastlog", 0.2, 1.1, (0, 0, 0), bpy.data.materials["log"])
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24
    def faceshot(head, yaw, d=2.4, side=0.7, z=0.1):
        f_ = Vector((math.sin(R(yaw)), -math.cos(R(yaw)), 0)); sd = Vector((-f_.y, f_.x, 0)); return head+f_*d+sd*side+Vector((0, 0, z))
    def yaw_to(a, b): v = b-a; return math.degrees(math.atan2(v.x, -v.y))
    def frame(t):
        tt = story_time(t)
        # ---- fire ----
        out = ramp(tt, FOUT, FOUT+0.8)
        for j, fo in enumerate(flames):
            fk = (1-out)*(1+0.12*math.sin(tt*23+j*2)+0.08*math.sin(tt*37+j)); fo.scale = (fk, fk, max(0.01, fk*(1+0.22*math.sin(tt*15+j*1.7)))); fo.location.z = 0.35+fo["h"]*fo.scale.z/2; fo.rotation_euler = (R(6*math.sin(tt*9+j)), R(6*math.cos(tt*11+j)), 0); fo.hide_render = out >= 1
        fl.energy = (700*(1+0.15*math.sin(tt*20)+0.1*math.sin(tt*33)))*(1-out)+30
        circ.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 1.5*(1-out)
        # ---- PRO ----
        holding_log = tt >= T[7]
        HOOKDIR = (FAR-DSPOT).normalized()
        if t < COLD:  # hook: smug flex, the Deer right behind him
            P.pose(tuple(FAR), yaw_to(FAR, FAR+HOOKDIR), armL=(-15, 0, -70), armR=(-15, 0, 70), lean=-5); P.set_expr("smug")
        elif tt < LEAVE:
            P.pose(tuple(PRO0), yaw_to(PRO0, NOOBP)+20, armL=(-20, 0, -10), armR=(-30 if tt < T[2] else -10, 0, 10), lean=-4); P.set_expr("smug")
        elif tt < TURN:
            u = ramp(tt, LEAVE, DEER-1.0); pos = PRO0.lerp(FAR, ease(u)); s_ = tt*7*(u < 1)
            if u < 1: P.pose(tuple(pos), yaw_to(PRO0, FAR), armL=(30*math.sin(s_), 0, -8), armR=(-30*math.sin(s_), 0, 8), legL=30*math.sin(s_), legR=-30*math.sin(s_))
            else: ch = (tt*1.6) % 1; sw = -150+140*ease(min(1, ch*3)) if ch < 0.5 else -10-140*ease((ch-0.5)*2); P.pose(tuple(FAR), yaw_to(FAR, CHOP), armL=(sw, 0, 12), armR=(sw, 0, -12), lean=8*(sw > -60))
            P.set_expr("smug")
        elif tt < DIVE:
            k = tt-TURN; RUN0 = T[5]+0.5; u = ramp(tt, RUN0, DIVE); pos = FAR.lerp(DIVEP, ease(u)); s_ = tt*16
            if tt < RUN0: P.pose(tuple(FAR), lerp(yaw_to(FAR, CHOP), yaw_to(FAR, DSPOT)-360, ease(min(1, k/0.15))), armL=(-150, 0, -40), armR=(-150, 0, 40), sq=1-0.15*math.exp(-k*8), bob=0.4*math.sin(min(math.pi, k*7))+0.05*math.sin(tt*40))
            else: P.pose(tuple(pos), yaw_to(FAR, DIVEP), armL=(-160+wob(k, 18, 30), 0, -40), armR=(-160-wob(k, 18, 30), 0, 40), legL=55*math.sin(s_), legR=-55*math.sin(s_), lean=20, bob=0.15*abs(math.sin(s_)))
            P.set_expr("shock")
        elif tt < ENTER+0.6:  # flat on the ground, cocky, then the fire goes out
            k = tt-DIVE; P.pose(tuple(DIVEP), yaw_to(DIVEP, FAR), armL=(-30, 0, -60), armR=(-150 if T[6] <= tt < T[6]+D[6] else -30, 0, 60), legL=-30, legR=10, lean=-88, bob=0.32)
            P.set_expr("happy" if tt < FOUT else "shock")
        else:  # sits up holding the last log
            P.pose(tuple(DIVEP), yaw_to(DIVEP, NOOBP)-20, armL=(-80, 0, -15), armR=(-80, 0, 15), legL=-80, legR=-80, head=(0, 0, 0), lean=-10); P.root.location.z = -0.75
            P.set_expr("sad" if tt < FLASH else ("shock" if tt < T[10] else "angry"))
        # ---- NOOB ----
        if tt < FOUT:
            N.pose(tuple(NOOBP), yaw_to(NOOBP, PRO0 if tt < TURN else FAR), armL=(-60, 0, -10), armR=(-60, 0, 10), legL=-85, legR=-85); N.root.location.z = -0.75
            N.set_expr("happy" if tt < T[2] else ("lock" if tt < TURN else "shock"))
        else:
            stand = ramp(tt, ENTER+0.2, ENTER+0.6); flash_on = tt >= FLASH-0.15
            N.pose(tuple(NOOBP), yaw_to(NOOBP, Dr["root"].location) if flash_on else yaw_to(NOOBP, DIVEP), armL=(-20, 0, -10), armR=(-95 if flash_on else -40, 0, 0), legL=-85*(1-stand), legR=-85*(1-stand))
            N.root.location.z = -0.75*(1-stand); N.set_expr("lock" if tt < T[10]-0.2 else "smug")
        f = min(int(t*FPS), len(AMP["noob"])-1); N.mouth(AMP["noob"][f], (t % 3.1) < 0.08); P.mouth(AMP["pro"][f])
        # ---- DEER ----
        dv = tt >= DEER-0.8
        for o in [Dr["root"]]+list(Dr["root"].children_recursive): o.hide_render = not dv
        if dv:
            if tt < T[5]+0.5: u_ = ramp(tt, DEER-0.8, TURN-1.0); pos = DEER0.lerp(DSPOT, ease(u_)); sway = 1 if u_ < 1 else 0.3
            elif tt < DIVE+0.3: pos = DSPOT.lerp(DSTOP, ease(ramp(tt, T[5]+0.5, DIVE+0.3))); sway = 1.5
            elif tt < FOUT+0.3: pos = DSTOP; sway = 0.3
            elif tt < FLASH+0.1: pos = DSTOP.lerp(DIN, ease(ramp(tt, FOUT+0.3, ENTER+0.3))); sway = 0.5 if tt < ENTER+0.3 else 0.3
            else: pos = DIN.lerp(DEER0, ease(ramp(tt, FLASH+0.7, FLASH+2.6))); sway = 1.4
            Dr["root"].location = pos; Dr["root"].rotation_euler = (0, 0, R(yaw_to(pos, P.root.location) if tt < FLASH+0.6 else yaw_to(pos, DEER0)))
            hunch = 18+wob(tt, 2, 4); Dr["body"].rotation_euler = (R(hunch), 0, R(wob(tt, 3*sway, 5)))
            flinch = FLASH <= tt < FLASH+0.9
            for s in (-1, 1):
                ap = Dr["arms"][s]; fo = Dr["arms"][(s, "f")]
                if flinch: ap.rotation_euler = (R(-150), 0, R(s*-35)); fo.rotation_euler = (R(-60), 0, 0)  # shields its eyes
                elif TURN <= tt < DIVE+0.3 or ENTER <= tt < FLASH: ap.rotation_euler = (R(-75+wob(tt, 6, 15, s)), 0, R(s*15)); fo.rotation_euler = (R(-15), 0, 0)  # reaching
                else: ap.rotation_euler = (R(-25+wob(tt, 4, 12, s)), 0, R(s*(25+wob(tt, 3, 8)))); fo.rotation_euler = (R(-20+wob(tt, 5, 10, s)), 0, 0)
                Dr["legs"][s].rotation_euler = (R(25*math.sin(tt*6*sway+s)*(sway > 0.6)), 0, 0)
            Dr["head"].rotation_euler = (R(-10 if not flinch else 25), 0, R(wob(tt, 1.7, 15)))
            Dr["mouth"].scale = (0.16, 0.05, 0.17*(1.4 if (TURN <= tt < TURN+0.6 or flinch) else 1.0))
            if flinch: Dr["root"].location = Dr["root"].location+Vector((0.0, 0.0, 0))
        bpy.context.view_layer.update()
        # ---- props ----
        axe.hide_render = not (LEAVE <= tt < TURN); axe.matrix_world = P.hand["R"].matrix_world.copy(); axe.scale = (1, 1, 1)
        nlog.hide_render = not holding_log; nlog.location = (P.hand["L"].matrix_world.translation+P.hand["R"].matrix_world.translation)/2+Vector((0, 0, 0.1)); nlog.rotation_euler = (0, R(90), R(yaw_to(DIVEP, NOOBP)))
        hand = N.hand["R"].matrix_world.translation
        for o_ in [torch]+list(torch.children): o_.hide_render = tt < FOUT
        torch.location = hand
        dirv = (Dr["head"].matrix_world.translation-hand).normalized() if dv else Vector((0, -1, 0)); torch.rotation_euler = dirv.to_track_quat("Z", "Y").to_euler()
        on = tt >= FLASH; beam.hide_render = not on; spot.location = hand; spot.rotation_euler = (-dirv).to_track_quat("Z", "Y").to_euler(); spl.energy = 2500 if on else 0
        if on: beam.location = hand+dirv*3.0; beam.rotation_euler = (-dirv).to_track_quat("Z", "Y").to_euler()
        # ---- CAMERA ----
        ph = P.head.matrix_world.translation; nh = N.head.matrix_world.translation; dh = Dr["head"].matrix_world.translation
        if t < COLD:  # HOOK: the Deer's face right behind the pro
            u = ease(t/COLD); loc = ph+HOOKDIR*lerp(3.6, 2.8, u)+Vector((0.25, 0, -0.5)); tgt_ = ph.lerp(dh, 0.5); lens = 22
        elif t < T[2]-0.05:  # campfire two-shot, slow orbit
            u = ease(ramp(t, COLD, T[2])); loc = faceshot(ph, yaw_to(PRO0, NOOBP)+20, lerp(3.4, 2.5, u), lerp(1.1, 0.7, u), 0.15); tgt_ = ph+Vector((0, 0, -0.45)); lens = 26
        elif t < T[3]-0.05:  # noob close by the fire
            loc = faceshot(nh, yaw_to(NOOBP, PRO0), 2.2, -0.5, 0.0); tgt_ = nh+Vector((0, 0, -0.3)); lens = 30
        elif t < DEER-0.5:  # pro walks off into the dark
            loc = Vector((-1.6, 1.6, 2.0)); tgt_ = ph+Vector((0, 0, -0.5)); lens = lerp(24, 34, ramp(t, T[3], DEER))
        elif t < T[4]-0.05:  # the Deer emerges behind him (wide, dread)
            u = ramp(t, DEER-0.5, T[4]); loc = FAR+Vector((-7.0, 4.6, 2.6)); tgt_ = FAR.lerp(DSPOT, 0.75)+Vector((0, 0, 2.3)); lens = lerp(24, 31, ease(u))
        elif t < TURN:  # noob whisper
            loc = faceshot(nh, yaw_to(NOOBP, FAR), 2.0, 0.4, 0.0); tgt_ = nh+Vector((0, 0, -0.3)); lens = 32
        elif t < T[5]+0.5:  # turn: face close, Deer looming, zoom punch
            k = t-TURN; loc = ph+Vector((1.0, -2.6, 0.1)); tgt_ = ph+Vector((0.3, -0.3, -0.1)); lens = 22+12*math.exp(-k*5)
        elif t < DIVE:  # chase: tracking from the side
            loc = ph+Vector((-6.2, -3.1, 1.2)); tgt_ = ph.lerp(dh, 0.35)+Vector((0, 0, 0.3)); lens = 20
        elif t < FOUT-0.1:  # pro on the ground, cocky
            loc = ph+Vector((0.5, -0.9, 2.6)); tgt_ = ph; lens = 26
        elif t < T[7]-0.1:  # fire dies -> deer steps in (low angle)
            u = ramp(t, FOUT, T[7]); loc = Vector((-2.2, 2.6, 0.7)); tgt_ = Vector((1.9, -3.2, lerp(1.6, 4.0, ease(u)))); lens = 19
        elif t < T[8]-0.1:  # noob deadpan
            loc = faceshot(nh, yaw_to(NOOBP, DIVEP), 2.2, 0.4, 0.0); tgt_ = nh+Vector((0, 0, -0.3)); lens = 32
        elif t < FLASH-0.1:  # pro holding the log
            loc = faceshot(ph, yaw_to(DIVEP, NOOBP)-20, 2.4, 0.5, 0.2); tgt_ = ph+Vector((0, 0, -0.4)); lens = 30
        elif t < T[9]-0.1:  # FLASH: wide, beam hits the Deer, it shields its eyes and bolts
            u = ramp(t, FLASH, T[9]); loc = Vector((0.2, 5.8, 3.4)); tgt_ = Vector((0.2, -2.2, lerp(2.8, 2.2, u))); lens = 19
        elif t < T[10]-0.1:  # pro outraged
            loc = faceshot(ph, yaw_to(DIVEP, NOOBP)-20, 2.2, 0.4, 0.1); tgt_ = ph+Vector((0, 0, -0.3)); lens = 32
        else:  # noob smug with the flashlight
            u = ease(ramp(t, T[10]-0.1, END)); loc = faceshot(nh, yaw_to(NOOBP, DIVEP), lerp(2.0, 2.6, u), 0.6, 0.0); tgt_ = nh+Vector((0, 0, -0.3)); lens = 30
        for t0, p_ in ((TURN, .2), (DIVE, .25), (ENTER, .15), (FLASH, .12)):
            if t0 <= tt < t0+0.5 and t >= COLD: a_ = p_*(1-(tt-t0)/0.5)**2; loc = loc+Vector((math.sin(t*97)*a_, math.sin(t*71)*a_, math.sin(t*83)*a_))
        cam.location = loc; cam.rotation_euler = (Vector(tgt_)-Vector(loc)).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = lens
        bpy.context.view_layer.update()
        pts = {"pro": ph+Vector((0, 0, 0.75)), "noob": nh+Vector((0, 0, 0.75)), "deer": dh+Vector((0, 0, 1.6)), "fire": Vector((0, 0, 2.6))}
        A = {}
        for k_, p in pts.items():
            v = world_to_camera_view(sc, cam, p); A[k_] = [round(v.x, 4), round(1-v.y, 4), round(v.z, 3), round(cam.data.lens/max(0.5, (p-cam.location).length)/30, 4)]
        return A
    if mode == "stills":
        os.makedirs(os.path.join(HERE, "st"), exist_ok=True)
        for t in [float(x) for x in ARGS[1].split(",")]:
            A = frame(t); sc.render.filepath = os.path.join(HERE, "st", f"t{t:05.2f}.png"); bpy.ops.render.render(write_still=True); json.dump(A, open(os.path.join(HERE, "st", f"t{t:05.2f}.json"), "w"))
    else:
        a, b = int(ARGS[1]), int(ARGS[2]); FR = os.environ.get("OUT", os.path.join(HERE, "fr")); os.makedirs(FR, exist_ok=True)
        for f in range(a, b, int(os.environ.get("STEP", "1"))):
            out = os.path.join(FR, f"{f:04d}.png")
            if os.path.exists(out) and not os.environ.get("FORCE"): continue
            A = frame(f/FPS); json.dump(A, open(os.path.join(FR, f"{f:04d}.json"), "w")); sc.render.filepath = out; bpy.ops.render.render(write_still=True)
main()
