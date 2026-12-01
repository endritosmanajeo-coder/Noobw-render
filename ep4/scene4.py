"""NOOB W Ep4 — Steal an Egg: the Pro's 3 AM revenge (3 bear traps = the max). python3 scene4.py stills t1,t2 | frames a b"""
import bpy, math, sys, os, json, random
from mathutils import Vector, Euler
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from base import *
import base as BS
from world import text3d
TL = json.load(open(os.path.join(HERE, "timeline.json"))); L = {int(k): v for k, v in TL["lines"].items()}; D = {int(k): v for k, v in TL["dur"].items()}; EV = TL["ev"]; END = TL["end"]
AMP = json.load(open(os.path.join(HERE, "amp.json")))
COLD, GRAB, S1, C1, S2, C2, S3, WAKE = (EV[k] for k in ("cold_end", "grab", "snap1", "card1", "snap2", "card2", "snap3", "wake"))
T = [L[i] for i in range(0, 11)]
R = math.radians
BS.NEST = Vector((-3.4, 20.0, 0.3))
PEN = Vector((6.0, -7.8, 0.25)); EGGP = Vector((6.4, -7.4, 0.25)); NOOBP = Vector((8.9, -5.6, 0.22))
TP = [Vector((4.7, -5.4, 0.22)), Vector((3.4, -4.3, 0.22)), Vector((2.1, -3.2, 0.22))]
START = Vector((1.2, -1.6, 0.22))
def wob(t, f, a, ph=0): return a*math.sin(t*f+ph)

def royal_egg():
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=32, ring_count=16); egg = bpy.context.object; egg.name = "egg"
    egg.data.materials.append(spot_mat("eggcore", (0.2, 0.42, 0.18), (0.42, 0.27, 0.12))); voxel(egg, 4, False); egg.scale = (0.6, 0.6, 0.69)
    lav = mat("lav", (0.38, 0.4, 0.95), 0.4); lav2 = mat("lav2", (0.5, 0.52, 1.0), 0.4); cry = mat("crys", (0.35, 0.9, 1.0), 0.05, 3.0); lf = mat("eleaf", (0.15, 0.4, 0.15), 0.7)
    for i in range(18):
        a = i/18*2*math.pi; st = rbox("strand", (0.24, 0.1, 1.5), (1.0*math.cos(a), 1.0*math.sin(a), 0.05), lav if i % 2 else lav2, 0.04, egg); st.rotation_euler = (0, R(-18), a)
    for i in range(10): rbox("cap", (0.6, 0.6, 0.3), (0.45*math.cos(i), 0.45*math.sin(i), 0.95), lav, 0.12, egg)
    rbox("crysc", (0.22, 0.22, 0.7), (0, 0, 1.3), cry, 0.03, egg).rotation_euler = (0, 0, R(45))
    for i in range(5):
        a = i/5*2*math.pi; c_ = rbox("crys", (0.16, 0.16, 0.45), (0.3*math.cos(a), 0.3*math.sin(a), 1.12), cry, 0.03, egg); c_.rotation_euler = (R(-30)*math.sin(a), R(30)*math.cos(a), R(45))
    for i in range(8):
        a = i/8*2*math.pi; l_ = rbox("eleaf", (0.35, 0.12, 0.05), (0.78*math.cos(a), 0.78*math.sin(a), -0.8), lf, 0.02, egg); l_.rotation_euler = (0, R(-30), a)
    return egg

def night():
    sc = bpy.context.scene; w = sc.world.node_tree
    for n in w.nodes:
        if n.type == "BACKGROUND": n.inputs[1].default_value = 0.18
    s = bpy.data.objects["sun"]; s.data.energy = 0.9; s.data.color = (0.55, 0.65, 1.0); s.rotation_euler = (R(50), R(10), R(150))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=3, location=(-30, 60, 40)); m = bpy.context.object; m.data.materials.append(mat("moon", (0.95, 0.95, 1.0), 0.5, 6.0))
    for (x, y, e, c) in ((7.6, -6.0, 120, (1.0, 0.75, 0.4)), (4.0, -10.5, 80, (1.0, 0.75, 0.4)), (1.0, -1.0, 60, (0.5, 0.7, 1.0))):
        l = bpy.data.lights.new("lamp", "POINT"); l.energy = e; l.color = c; l.shadow_soft_size = 0.5; o = bpy.data.objects.new("lamp", l); sc.collection.objects.link(o); o.location = (x, y, 3.0)
    cube_ = lambda loc: (bpy.ops.mesh.primitive_cube_add(size=1, location=loc), bpy.context.object)[1]
    p = cube_((7.6, -6.0, 1.4)); p.scale = (0.12, 0.12, 2.8); p.data.materials.append(mat("pole", (0.1, 0.1, 0.12), 0.4))
    lt = cube_((7.6, -6.0, 2.9)); lt.scale = (0.35, 0.35, 0.4); lt.data.materials.append(mat("lantern", (1.0, 0.8, 0.45), 0.2, 6.0))
    random.seed(2)
    for i in range(60):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.25, location=(random.uniform(-80, 80), random.uniform(70, 90), random.uniform(15, 60)), segments=6, ring_count=4); bpy.context.object.data.materials.append(mat(f"star{i%3}", (1, 1, 1), 0.5, 8.0) if i < 3 else bpy.data.materials["star0"] if i % 3 == 0 else bpy.data.materials["star1"] if i % 3 == 1 else bpy.data.materials["star2"])

def pro_pos(tt):
    """Where the pro is (story time)."""
    if tt < GRAB-0.9: return START.lerp(Vector((4.0, -6.6, 0.22)), ease(ramp(tt, COLD+0.2, GRAB-0.9)))
    if tt < GRAB: return Vector((4.0, -6.6, 0.22)).lerp(EGGP+Vector((-0.6, 0.6, 0)), ease(ramp(tt, GRAB-0.9, GRAB)))
    if tt < S1: return (EGGP+Vector((-0.6, 0.6, 0))).lerp(TP[0], ease(ramp(tt, GRAB+0.4, S1)))
    if tt < C1+0.5: return TP[0]
    if tt < S2: return TP[0].lerp(TP[1], ease(ramp(tt, C1+0.5, S2)))
    if tt < C2+0.5: return TP[1]
    if tt < S3: return TP[1].lerp(TP[2], ease(ramp(tt, C2+0.5, S3)))
    return TP[2]

def story_time(t):
    if t < COLD: return S3+1.0+0.8*t/COLD
    return t

def main():
    from bpy_extras.object_utils import world_to_camera_view
    mode = ARGS[0]; sc = setup(50 if mode == "stills" else 100)
    build(); night()
    P = Char("pro", (0.62, 0.64, 0.68), (0.06, 0.06, 0.08), (0.08, 0.08, 0.1), "pro")
    N = Char("noob", (1.0, 0.78, 0.05), (0.1, 0.45, 1.0), (0.2, 0.72, 0.25), "noob")
    egg = royal_egg(); el = bpy.data.lights.new("eggl", "POINT"); el.color = (0.6, 0.7, 1.0); el.energy = 60; eggl = bpy.data.objects.new("eggl", el); sc.collection.objects.link(eggl)
    pet = skywhale("pet", rainbow_mat()); pet.scale = (0.55,)*3; pl = bpy.data.lights.new("petl", "POINT"); pl.energy = 150; pl.color = (1, 0.85, 0.9); petl = bpy.data.objects.new("petl", pl); sc.collection.objects.link(petl)
    traps = []
    for i, p in enumerate(TP):
        tr, jaws = bear_trap(); tr.location = p+Vector((0, 0, -0.2)); traps.append((tr, jaws))
    zz = [text3d("z", (0, 0, 0), 0.45-0.1*i, mat(f"zz{i}", (0.8, 0.85, 1.0), 0.3, 2.0)) for i in range(3)]
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24
    SN = [S1, S2, S3]
    def frame(t):
        tt = story_time(t); pp = pro_pos(tt)
        # ---- PRO ----
        stuck = [s for s in SN if s <= tt < s+(C1+0.5-S1 if s == S1 else (C2+0.5-S2 if s == S2 else 99))]
        carrying = GRAB <= tt and not stuck
        if tt < GRAB:  # sneaking on tiptoes
            s = tt*7; P.pose(tuple(pp), 29, armL=(-60, 0, -20), armR=(-60, 0, 20), legL=25*math.sin(s), legR=-25*math.sin(s), bob=-0.25+0.05*abs(math.sin(s)), lean=18, head=(0, 0, 25*math.sin(tt*1.3)))
            P.set_expr("smug")
        elif stuck:
            k = tt-stuck[-1]; j = math.exp(-k*4)
            P.pose(tuple(pp), 214, armL=(-150+wob(k, 14, 35), 0, -40), armR=(-150-wob(k, 14, 35), 0, 40), legL=0, legR=-30*math.sin(k*10)*(tt < S3+0.6 or tt < END), lean=-8*math.sin(k*9),
                   sq=1-0.25*j, bob=0.35*j*abs(math.sin(k*20)), head=(0, 0, 15*math.sin(k*7)))
            P.set_expr("shock" if k < 1.2 else ("sad" if tt > T[9]-0.2 else "angry"))
        else:  # carrying the egg above his head (like the game), hurrying out
            s = tt*11; P.pose(tuple(pp), 214, armL=(-170, 0, -8), armR=(-170, 0, 8), legL=35*math.sin(s), legR=-35*math.sin(s), bob=0.08*abs(math.sin(s)), lean=10); P.set_expr("smug" if tt < S1 else "angry")
        # ---- NOOB (asleep -> sits up -> stands) ----
        if tt < WAKE:
            br = math.sin(tt*2.2)
            N.pose(tuple(NOOBP), 200, armL=(-10, 0, -60), armR=(-10, 0, 60), legL=0, legR=0); N.root.location.z = -0.9; N.body.rotation_euler = (R(-90), 0, 0)
            N.body.location = Vector((0, 0, 1.2))-Euler((R(-90), 0, 0)).to_matrix() @ Vector((0, 0, 1.2)); N.body.scale = (1+0.02*br, 1+0.02*br, 1); N.set_expr("happy")
            for o in N.ex["happy"]:
                if o.name.startswith("noobhae") or o.name.startswith("noobhah"): o.scale.z = 0.015  # eyes shut
        elif tt < T[10]-0.3:
            u = ease(ramp(tt, WAKE, WAKE+0.6)); N.pose(tuple(NOOBP), 200, armL=(-150 if T[8] < tt < T[8]+1.0 else -20, 0, -20), armR=(-20, 0, 20), legL=-80, legR=-80)
            N.root.location.z = lerp(-0.9, -0.75, u); lean = lerp(-90, -10, u); N.body.rotation_euler = (R(lean), 0, 0); N.body.location = Vector((0, 0, 1.2))-Euler((R(lean), 0, 0)).to_matrix() @ Vector((0, 0, 1.2))
            N.set_expr("lock" if tt < T[8]+1.2 else "smug")
        else:
            N.pose(tuple(NOOBP+Vector((-0.6, 0.3, 0))), 210, armL=(-20, 0, 40), armR=(-20, 0, -40), lean=-6, head=(-5, 0, -10)); N.set_expr("smug")
        f = min(int(t*FPS), len(AMP["noob"])-1)
        N.mouth(AMP["noob"][f] if tt >= WAKE or T[2] <= tt < T[2]+D[2] else 0); P.mouth(AMP["pro"][f])
        bpy.context.view_layer.update()
        # ---- EGG ----
        if tt < GRAB: egg.location = EGGP+Vector((0, 0, 0.7)); egg.rotation_euler = (0, 0, 0)
        elif carrying:
            hp = (P.hand["L"].matrix_world.translation+P.hand["R"].matrix_world.translation)/2; egg.location = hp+Vector((0, 0, 0.75))
        else:
            s0 = stuck[-1]; k = tt-s0; drop = pp+Vector((0.9, 0.3, 0.7)); hp = (P.hand["L"].matrix_world.translation+P.hand["R"].matrix_world.translation)/2+Vector((0, 0, 0.75))
            egg.location = hp.lerp(drop, eout(k*3))+Vector((0, 0, 0.8*math.sin(min(math.pi, k*9))*math.exp(-k*3))); egg.rotation_euler = (0, R(15*math.exp(-k*3)*math.sin(k*20)), 0)
        eggl.location = egg.location+Vector((0, -0.8, 0.6))
        # ---- TRAPS ----
        for i, (tr, jaws) in enumerate(traps):
            k = tt-SN[i]; ang = 80 if k < 0 else 80*math.exp(-k*25)*abs(math.cos(k*40))
            for h, s in jaws: h.rotation_euler = (R(-s*ang), 0, 0)
        # ---- PET + Zzz ----
        pet.location = Vector((9.6, -10.6, 2.9+0.2*math.sin(t*1.3))); pet.rotation_euler = (R(4*math.sin(t)), 0, R(200+10*math.sin(t*0.5))); petl.location = pet.location+Vector((0, -1, 1))
        nh = N.head.matrix_world.translation
        for i, z in enumerate(zz):
            ph = (t*0.6+i/3) % 1; z.hide_render = tt >= WAKE; z.location = nh+Vector((0.3+0.4*ph, 0, 0.5+1.2*ph)); z.rotation_euler = (R(90), 0, R(200)); z.scale = ((0.6+0.8*ph),)*3
        # ---- CAMERA ----
        ph_ = P.head.matrix_world.translation; eg = egg.location
        def fr(yaw): return Vector((math.sin(R(yaw)), -math.cos(R(yaw)), 0))
        def faceshot(head, yaw, d=2.4, side=0.7, z=0.1, lens=30):
            f_ = fr(yaw); sd = Vector((-f_.y, f_.x, 0)); return head+f_*d+sd*side+Vector((0, 0, z)), head+Vector((0, 0, -0.25)), lens
        if t < COLD:  # hook: pro stuck in trap #3, two sprung traps + pen + sleeping noob behind
            u = t/COLD; loc = Vector((lerp(-0.4, 0.0, u), lerp(-0.3, -0.7, u), lerp(3.6, 3.2, u))); tgt_ = Vector((4.2, -5.0, 0.6)); lens = 20
        elif t < T[2]-0.05:  # sneaking toward the pen, front 3/4 tracking
            loc, tgt_, lens = faceshot(ph_, 29, 3.4, 1.2, 0.3, 26)
        elif t < T[3]-0.05:  # sleeping noob close-up, mumbling
            loc = nh+Vector((-0.9, -1.6, 1.4)); tgt_ = nh; lens = 30
        elif t < GRAB-0.3:  # pro whisper, front
            loc, tgt_, lens = faceshot(ph_, 29-70, 2.3, 0.0, 0.0, 32)
        elif t < S1-0.1:  # grab + run with the egg above his head
            loc, tgt_, lens = faceshot(ph_, 214, 4.2, 1.2, 0.6, 26); tgt_ = ph_+Vector((0, 0, 0.6))
        elif t < C1:  # SNAP 1: trap close-up then his face
            u = ease(ramp(t, S1, S1+0.9)); l1 = TP[0]+fr(214)*1.8+Vector((0.5, 0, 0.5)); l2, t2, _ = faceshot(ph_, 214, 2.3, 0.5, 0.0)
            loc = l1.lerp(l2, u); tgt_ = (TP[0]+Vector((0, 0, 0.2))).lerp(t2, u); lens = lerp(26, 32, u)
        elif t < C2:  # free... walks... SNAP 2 (zoom punch)
            loc, tgt_, lens = faceshot(ph_, 214, 3.4, 1.0, 0.3, 26); lens += 10*math.exp(-max(0, t-S2)*6)*(t > S2)
        elif t < WAKE-0.1:  # SNAP 3: high wide, all three sprung traps in a row
            u = ramp(t, C2, WAKE); loc = Vector((lerp(-0.6, 0.0, u), lerp(-0.4, -0.9, u), lerp(4.6, 4.0, u))); tgt_ = TP[1]+Vector((0, 0, 0.4)); lens = 22
        elif t < T[9]-0.1:  # noob wakes: "three. the max is three."
            loc = nh+Vector((-1.4, -1.9, 0.3)); tgt_ = nh+Vector((0, 0, -0.2)); lens = 30
        elif t < T[10]-0.1:  # pro: cooked
            loc, tgt_, lens = faceshot(ph_, 214, 2.4, 0.6, 0.0, 32)
        else:  # noob + glowing whale above, slow orbit
            u = ease(ramp(t, T[10]-0.1, END)); a = R(lerp(170, 210, u)); c = nh+Vector((0, 0, 0.6)); loc = c+Vector((4.0*math.sin(a), -4.0*math.cos(a)*-1, 0.4)); tgt_ = c+Vector((0, 0, 0.3)); lens = 26
            loc, tgt_, lens = faceshot(nh, 210, 3.6, 0.8, 0.5, 26); tgt_ = nh+Vector((0, 0, 0.5))
        for t0, p_ in ((S1, .2), (S2, .25), (S3, .3)):
            if t0 <= t < t0+0.5: a_ = p_*(1-(t-t0)/0.5)**2; loc = loc+Vector((math.sin(t*97)*a_, math.sin(t*71)*a_, math.sin(t*83)*a_))
        cam.location = loc; cam.rotation_euler = (Vector(tgt_)-Vector(loc)).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = lens
        bpy.context.view_layer.update()
        pts = {"pro": ph_+Vector((0, 0, 0.75)), "noob": nh+Vector((0, 0, 0.75)), "egg": eg+Vector((0, 0, 1.4)), "pet": pet.location+Vector((0, 0, 1.2)),
               "t1": TP[0]+Vector((0, 0, 0.3)), "t2": TP[1]+Vector((0, 0, 0.3)), "t3": TP[2]+Vector((0, 0, 0.3))}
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
