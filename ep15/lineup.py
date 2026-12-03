import bpy, math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
from rbx import RChar, noob, pro, cloth, dress
H_ = os.path.dirname(os.path.abspath(__file__))
sc = setup(100); sc.render.resolution_x, sc.render.resolution_y = 1920, 1080; sc.render.resolution_percentage = 100; sc.cycles.samples = 32
bp = mat("bp", (0.42, 0.45, 0.5), 0.6); bpy.ops.mesh.primitive_plane_add(size=120); bpy.context.object.data.materials.append(bp)
def musc(ch, skin):
    m = mat(ch.name+"mus", skin, 0.4); d = mat(ch.name+"musd", tuple(c*0.8 for c in skin), 0.4)
    for s in ("L", "R"):
        a = ch.arm[s]; sg = -1 if s == "L" else 1
        rbox("delt", (0.85, 0.8, 0.55), (sg*0.12, 0, -0.05), m, 0.18, a); rbox("bicep", (0.75, 0.7, 0.55), (sg*0.08, -0.03, -0.45), m, 0.16, a); rbox("fore", (0.62, 0.62, 0.45), (sg*0.04, 0, -0.85), m, 0.14, a)
    ch.torso.scale = (1.55, 1.35, 1.0); ch.arm["L"].location.x -= 0.45; ch.arm["R"].location.x += 0.45
    for x in (-0.24, 0.24): rbox("pec", (0.46, 0.12, 0.34), (x, -0.27, 0.24), m, 0.08, ch.torso)
    for x in (-0.11, 0.11):
        for z in (0.0, -0.17, -0.34): rbox("ab", (0.17, 0.08, 0.13), (x, -0.27, z), d, 0.04, ch.torso)
    rbox("trap", (0.7, 0.4, 0.25), (0, 0.02, 0.52), m, 0.1, ch.torso)
def spiky(ch, col, n=14, up=0.0):
    m = mat(ch.name+"spk", col, 0.55); import random; r = random.Random(3)
    for o in [o for o in ch.head.children if "hair" in o.name or "tuft" in o.name or "fringe" in o.name]: o.hide_render = True
    sph("hb", (0, 0.03, 0.27), (0.35, 0.36, 0.13), m, ch.head, 20)
    for k in range(n):
        a = -2.7+5.4*k/(n-1); r_ = 0.25; c = cone("spike", 0.13, 0.42+r.uniform(-0.06, 0.1), (r_*math.sin(a), -r_*math.cos(a)*0.9+0.04, 0.33), m, ch.head)
        c.rotation_euler = Euler((R(-55*math.cos(a)+up), R(55*math.sin(a)), 0), "XYZ")
    for k in range(4): c = cone("bang", 0.1, 0.3, (-0.18+k*0.12, -0.27, 0.27), m, ch.head); c.rotation_euler = (R(150), 0, R((k-1.5)*12))
def prints(ch, kind):
    t = ch.torso; w = mat(ch.name+"prw", (0.95, 0.95, 0.95), 0.5); dk = mat(ch.name+"prd", (0.05, 0.05, 0.06), 0.5)
    if kind == "hoodie":
        rbox("zip", (0.035, 0.02, 0.85), (0, -0.262, -0.02), mat("zipm", (0.75, 0.75, 0.78), 0.2), 0.01, t)
        rbox("pocket", (0.62, 0.03, 0.22), (0, -0.262, -0.3), t.data.materials[0], 0.04, t)
        for x in (-0.1, 0.1): rbox("string", (0.025, 0.02, 0.25), (x, -0.265, 0.25), w, 0.01, t)
    if kind == "chef":
        for z in (0.2, -0.05, -0.3):
            for x in (-0.12, 0.12): sph("btn", (x, -0.262, z), (0.035, 0.01, 0.035), dk, t, 8)
def cone(n, r, h, loc, m, parent):
    bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=r, depth=h, location=(0, 0, 0)); o = bpy.context.object; o.name = n
    for v in o.data.vertices: v.co.z += h/2
    o.data.materials.append(m); o.parent = parent; o.location = loc; return o
cast = []
# 1 buff "gym" guy (sleeveless, skin muscles)
B = RChar("buff", (0.85, 0.6, 0.42), (0.55, 0.1, 0.1), (0.08, 0.08, 0.1), "npc", hair=(0.5, 0.15, 0.05)); musc(B, (0.85, 0.6, 0.42)); spiky(B, (0.55, 0.18, 0.06), 12); B.set_expr("angry"); cast.append((B, 0))
# 2 chunky "chef" (fat)
F = RChar("fat", (0.95, 0.78, 0.6), (0.95, 0.95, 0.95), (0.2, 0.2, 0.25), "npc", hat="cap"); F.torso.scale = (1.75, 1.9, 1.08); rbox("belly", (0.85, 0.3, 0.65), (0, -0.32, -0.12), F.torso.data.materials[0], 0.2, F.torso); prints(F, "chef")
F.arm["L"].location.x -= 0.4; F.arm["R"].location.x += 0.4; F.leg["L"].location.x -= 0.15; F.leg["R"].location.x += 0.15; F.set_expr("happy"); cast.append((F, 0))
# 3 the noob
N = noob(); dress(N, cloth("nk", (0.05, 0.42, 0.85), "knit"), cloth("nj", (0.32, 0.65, 0.2), "denim")); N.set_expr("happy"); cast.append((N, 0))
# 4 the pro
P = pro(); spiky(P, (0.05, 0.05, 0.06)); prints(P, "hoodie"); dress(P, cloth("pk", (0.08, 0.08, 0.1), "knit"), cloth("pj", (0.12, 0.16, 0.28), "denim")); P.set_expr("smug"); cast.append((P, 0))
# 5 giant-head brainrot kid
G = RChar("bighead", (0.98, 0.85, 0.7), (0.6, 0.3, 0.9), (0.2, 0.2, 0.3), "npc", hair=(0.95, 0.75, 0.2)); G.head.scale = (2.0, 2.0, 2.0); spiky(G, (0.95, 0.75, 0.2), 12); G.set_expr("shock"); cast.append((G, 0))
# 6 noodle tall guy
T = RChar("tall", (0.55, 0.38, 0.25), (0.2, 0.7, 0.4), (0.15, 0.15, 0.2), "npc", hat="cap"); prints(T, "hoodie")
for s in ("L", "R"): T.leg[s].scale = (0.7, 0.7, 2.4); T.arm[s].scale = (0.7, 0.7, 2.2)
T.body.location.z = 1.4; T.set_expr("lock"); cast.append((T, 1.4))
# 7 tiny gremlin
S = RChar("tiny", (0.6, 0.9, 0.5), (0.9, 0.5, 0.1), (0.3, 0.2, 0.1), "npc"); S.set_expr("angry")
xs = [-8.0, -4.6, -1.6, 1.2, 4.0, 6.8, 9.0]
for (c, zoff), x in zip(cast+[(S, 0)], xs):
    keepz = c.body.location.z
    c.pose((x, 0, 0), 0, armL=(-12, 0, -10), armR=(-12, 0, 10)); c.body.location.z = keepz; c.mouth(0)
B.pose((xs[0], 0, 0), 0, armL=(-15, 0, -35), armR=(-15, 0, 35)); P.pose((xs[3], 0, 0), 0, armL=(-20, 0, -10), armR=(-160, 0, 20)); N.pose((xs[2], 0, 0), 0, armL=(-10, 0, -10), armR=(-165, 0, 25)); N.mouth(0.9)
S.root.scale = (0.5, 0.5, 0.5); S.head.scale = (1.5, 1.5, 1.5); S.pose((xs[6], 0, 0), 0, armL=(-60, 0, -20), armR=(-60, 0, 20))
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.location = (0.9, -17.5, 2.6); tgt = Vector((0.9, 0, 2.3)); cam.rotation_euler = (tgt-cam.location).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = 30
bpy.data.objects["sun"].rotation_euler = (R(50), R(10), R(-25))
sc.render.filepath = os.path.join(H_, "lineup.png"); bpy.ops.render.render(write_still=True)
