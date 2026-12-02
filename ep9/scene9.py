"""NOOB W Ep9 — 99 Nights: THE OWL. Stay still... the pro can't. python3 scene9.py stills t1,t2 | frames a b"""
import bpy, math, sys, os, json, random
from mathutils import Vector, Euler
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from base import *
from world import text3d
from blocky import mat, rbox
TL = json.load(open(os.path.join(HERE, "timeline.json"))); L = {int(k): v for k, v in TL["lines"].items()}; D = {int(k): v for k, v in TL["dur"].items()}; EV = TL["ev"]; END = TL["end"]
AMP = json.load(open(os.path.join(HERE, "amp.json")))
COLD, LAND, TWITCH, RED, GRAB = (EV[k] for k in ("cold_end", "land", "twitch", "red", "grab"))
T = [L[i] for i in range(8)]
R = math.radians
PRO0 = Vector((1.5, -1.7, 0)); NOOBP = Vector((-2.0, -1.4, 0)); OWLP = Vector((3.3, 3.4, 0)); OWL_SKY = Vector((9.0, 14.0, 16.0)); SKY = Vector((-14.0, 40.0, 0)); CHOP = Vector((-7.0, 8.0, 0))
def yaw_to(a, b): v = b-a; return math.degrees(math.atan2(v.x, -v.y))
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


def the_owl():
    """99 Nights Owl: pale lilac humanoid owl, round skull-like head with two huge black eyes + dark smile, huge wings with dark tips, long skinny legs with talons."""
    root = empty("owl"); pale = mat("owlp", (0.66, 0.56, 1.0), 0.7); pale2 = mat("owlp2", (0.56, 0.46, 0.92), 0.7); dark = mat("owld", (0.22, 0.16, 0.35), 0.7)
    blk = mat("owlb", (0.02, 0.02, 0.03), 0.3); leg = mat("owll", (0.6, 0.62, 0.82), 0.6); tal = mat("owlt", (0.25, 0.2, 0.4), 0.5)
    P = {"root": root, "legs": {}, "wings": {}}
    for s in (-1, 1):
        lg = empty("owlleg", (s*0.3, 0, 2.4), root); P["legs"][s] = lg
        cyl("owlth", 0.11, 1.3, (0, 0, -0.6), leg, lg, v=10); cyl("owlsh", 0.08, 1.2, (0, 0.05, -1.75), leg, lg, v=10)
        for k in (-1, 0, 1): cone("owltal", 0.06, 0.45, (k*0.12, -0.22, -2.36), tal, lg, (R(90), 0, R(k*25)))
    body = empty("owlbody", (0, 0, 2.4), root); P["body"] = body
    sph("owltorso", (0, 0, 0.85), (0.62, 0.48, 1.0), pale, body); sph("owlbelly", (0, -0.2, 0.75), (0.48, 0.32, 0.8), pale2, body)
    for k in range(4): cube("owlstripe", (0.5-0.06*k, 0.04, 0.05), (0, -0.5, 1.15-0.25*k), dark, body, (0, 0, 0))
    head = empty("owlhead", (0, 0, 1.85), body); P["head"] = head
    sph("owlskull", (0, 0, 0.45), (0.72, 0.62, 0.66), pale, head)
    for s in (-1, 1): cone("owltuft", 0.14, 0.4, (s*0.42, 0.05, 1.0), pale2, head, (0, R(s*-25), 0))
    P["eyes"] = []
    red = mat("owlred", (0.9, 0.02, 0.01), 0.3, 0.0); red.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1.0, 0.03, 0.02, 1)
    for s in (-1, 1):
        e = sph("owleye", (s*0.26, -0.58, 0.55), (0.2, 0.08, 0.27), blk, head); g = sph("owlglint", (s*0.22, -0.66, 0.66), (0.05, 0.02, 0.06), mat("owlgl", (1, 1, 1), 0.2, 2.0), head)
        r_ = sph("owlred", (s*0.26, -0.64, 0.55), (0.12, 0.03, 0.16), red, head); P["eyes"].append((e, g, r_))
    sph("owlmouth", (0, -0.57, 0.15), (0.22, 0.06, 0.12), blk, head); cone("owlbeak", 0.07, 0.22, (0, -0.68, 0.36), mat("owlbk", (0.95, 0.8, 0.45), 0.5), head, (R(110), 0, 0))
    for s in (-1, 1):
        w = empty("owlwing", (s*0.5, 0.05, 1.5), body); P["wings"][s] = w
        cube("owlarm", (3.3, 0.16, 0.32), (s*1.65, 0, 0.0), pale, w)
        for k in range(10):
            x = s*(0.3+k*0.34); ln = 1.3+k*0.16; a = R(-90+k*7.5)
            dx, dz = math.cos(a)*ln/2, math.sin(a)*ln/2
            cube("owlfeather", (0.36, 0.05, ln), (x+s*dx, 0.03+0.01*k, -0.1+dz+ln/2*0), pale if k % 2 else pale2, w, (0, -s*(R(90)+a)*-1 if False else R(s*(-k*7.5)), 0))
            tz = -0.1-ln+0.1
            cube("owltip", (0.38, 0.06, 0.45), (x+s*dx*2*0, 0.04+0.01*k, -0.1-ln), dark, w, (0, R(s*(-k*7.5)), 0))
    return P

def main():
    from bpy_extras.object_utils import world_to_camera_view
    mode = ARGS[0]; sc = setup(50 if mode == "stills" else 100)
    for n in sc.world.node_tree.nodes:
        if n.type == "BACKGROUND": n.inputs[1].default_value = 0.14
    s = bpy.data.objects["sun"]; s.data.energy = 0.8; s.data.color = (0.55, 0.65, 1.0); s.rotation_euler = (R(55), R(10), R(160))
    circ = build_camp()
    P = Char("pro", (0.62, 0.64, 0.68), (0.06, 0.06, 0.08), (0.08, 0.08, 0.1), "pro")
    N = Char("noob", (1.0, 0.78, 0.05), (0.1, 0.45, 1.0), (0.2, 0.72, 0.25), "noob")
    O = the_owl()
    # 50 flashlights strapped on the pro (bandolier + belt)
    fy = mat("flashy", (1.0, 0.82, 0.1), 0.4); fb = mat("fband", (0.05, 0.05, 0.05), 0.5); lens_ = mat("flens", (1, 1, 0.9), 0.1, 0.6)
    for k in range(9):
        a = -0.45+k*0.11; o = cyl("bfl", 0.07, 0.34, (math.sin(a*3)*0.42, -0.3, 1.45+a*0.9), fy, P.body, (R(90), 0, 0), 10); cyl("bfll", 0.072, 0.02, (math.sin(a*3)*0.42, -0.48, 1.45+a*0.9), lens_, P.body, (R(90), 0, 0), 10)
    for k in range(8): a = k/8*6.283; cyl("belt", 0.07, 0.3, (0.55*math.cos(a), 0.32*math.sin(a), 1.02), fy, P.body, (0, 0, 0), 10)
    for s_ in ("L", "R"):
        for k in range(3): cyl("armfl", 0.06, 0.26, (0, -0.3, -0.25-0.22*k), fy, P.arm[s_], (R(90), 0, 0), 10)
    flames = []
    fm = [mat("fl0", (1.0, 0.25, 0.02), 0.3, 3.5), mat("fl1", (1.0, 0.5, 0.05), 0.3, 4.5), mat("fl2", (1.0, 0.85, 0.35), 0.3, 6.0)]
    for j, (dx, dy, r, h, c) in enumerate(((0, 0, 0.42, 1.25, 0), (0.25, 0.1, 0.25, 0.85, 0), (-0.22, 0.15, 0.26, 0.9, 0), (0.05, -0.25, 0.24, 0.8, 0), (0.08, 0.05, 0.28, 0.95, 1), (-0.1, -0.08, 0.2, 0.7, 1), (0, 0, 0.14, 0.55, 2))):
        fo = cone(f"flame{j}", r, h, (dx, dy, 0.35+h/2), fm[c]); fo["h"] = h; flames.append(fo)
    fl = bpy.data.lights.new("fire", "POINT"); fl.color = (1.0, 0.55, 0.22); fl.shadow_soft_size = 0.5; firel = bpy.data.objects.new("firel", fl); sc.collection.objects.link(firel); firel.location = (0, 0, 1.4)
    rim = bpy.data.lights.new("rim", "AREA"); rim.size = 6; rim.energy = 900; rim.color = (0.6, 0.6, 1.0); rlo = bpy.data.objects.new("rim", rim); sc.collection.objects.link(rlo); rlo.location = (6, 9, 7); rlo.rotation_euler = (R(-55), R(20), R(150))
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24

    def griddy(tt, legs_only):
        b = tt*2.3*math.pi; s_ = math.sin(b); hop = abs(math.sin(b))
        legs = dict(legL=-35*max(0, s_), legR=-35*max(0, -s_), bob=0.12*hop)
        arms = {} if legs_only else dict(armL=(-90-60*max(0, s_), 0, -10), armR=(-90-60*max(0, -s_), 0, 10))
        return legs, arms
    def frame(t):
        tt = t if t >= COLD else T[5]+0.6*D[5]*(t/COLD)+0.2  # hook = the griddy moment, owl right behind him
        hook = t < COLD
        for j, fo in enumerate(flames):
            fk = 1+0.12*math.sin(tt*23+j*2)+0.08*math.sin(tt*37+j); fo.scale = (fk, fk, fk*(1+0.22*math.sin(tt*15+j*1.7))); fo.location.z = 0.35+fo["h"]*fo.scale.z/2
        fl.energy = 700*(1+0.15*math.sin(tt*20)+0.1*math.sin(tt*33))
        redk = 1.0 if hook else ramp(tt, RED, RED+0.25)
        # ---- PRO ----
        if tt < GRAB:
            yaw = yaw_to(PRO0, Vector((0.6, -7, 0))); ex = "smug"; aL, aR = (-20, 0, -15), (-20, 0, 15); legs = {}; lean = 0; head = (0, 0, 0)
            if T[1] <= tt < LAND: aR = (-150+wob(tt, 6, 10), 0, 30); aL = (-60, 0, -35); ex = "happy"
            if LAND <= tt < TWITCH: ex = "shock" if tt < T[4] else "lock"; aL, aR = (-5, 0, -6), (-5, 0, 6)
            if T[4] <= tt < TWITCH: head = (wob(tt, 40, 1.5), 0, wob(tt, 37, 1.5))  # trembling
            if tt >= TWITCH:
                lg, ar = griddy(tt, legs_only=tt < T[5]+0.55*D[5]); legs = lg; ex = "shock"
                if ar: aL, aR = ar["armL"], ar["armR"]
                else: aL, aR = (-5, 0, -6), (-5, 0, 6)
            P.pose(tuple(PRO0), yaw, armL=aL, armR=aR, head=head, **legs); P.set_expr(ex)
        else:  # carried off into the sky by the owl
            u = clamp((tt-GRAB)/3.2); pos = PRO0.lerp(SKY, ease(u)); pos.z = 0.4+28*ease(u)**1.4
            P.pose((pos.x, pos.y, 0), yaw_to(PRO0, SKY), armL=(-170, 0, -40+wob(tt, 15, 20)), armR=(-170, 0, 40-wob(tt, 15, 20)), legL=30*math.sin(tt*14), legR=-30*math.sin(tt*14)); P.root.location.z = pos.z; P.set_expr("shock")
        # ---- NOOB: sits, then freezes like a statue the whole time ----
        frozen = tt >= LAND+0.3
        N.pose(tuple(NOOBP), yaw_to(NOOBP, PRO0) if not frozen else yaw_to(NOOBP, Vector((0.4, -7, 0))), armL=(-60, 0, -10) if not frozen else (-5, 0, -4), armR=(-60, 0, 10) if not frozen else (-5, 0, 4), legL=-85 if not frozen else 0, legR=-85 if not frozen else 0)
        if not frozen: N.root.location.z = -0.75
        N.set_expr("happy" if tt < LAND else ("shock" if tt < T[7] else "lock"))
        f = min(int(t*FPS), len(AMP["noob"])-1); N.mouth(AMP["noob"][f], (t % 3.2) < 0.08 and not frozen); P.mouth(AMP["pro"][f])
        # ---- OWL ----
        if tt < LAND-1.0: opos = OWL_SKY; air = True
        elif tt < LAND: u = ease(ramp(tt, LAND-1.0, LAND)); opos = OWL_SKY.lerp(OWLP, u); opos.z = OWL_SKY.z*(1-u)**2; air = True
        elif tt < GRAB-0.35: opos = OWLP.copy(); air = False
        elif tt < GRAB: u = ease(ramp(tt, GRAB-0.35, GRAB)); opos = OWLP.lerp(PRO0+Vector((0, 0.7, 0)), u); opos.z = 1.2*math.sin(math.pi*u); air = True
        else: u = clamp((tt-GRAB)/3.2); opos = (PRO0+Vector((0, 0.7, 0))).lerp(SKY+Vector((0, 0.7, 0)), ease(u)); opos.z = 2.4+28*ease(u)**1.4; air = True
        if hook: opos = PRO0+Vector((0.5, 2.2, 0)); air = False
        O["root"].location = opos; O["root"].rotation_euler = (0, 0, R(yaw_to(opos, PRO0) if tt < GRAB else yaw_to(PRO0, SKY)))
        flap = math.sin(tt*(9 if air else 1.2))
        for s_ in (-1, 1):
            spread = 1.0 if air else (0.75 if tt >= RED-0.2 or hook else 0.15)
            O["wings"][s_].rotation_euler = (0, R(s_*(-70*(1-spread)+25*flap*(1 if air else 0.15))), R(s_*-10))
            O["legs"][s_].rotation_euler = (R(-40 if air else 0), 0, 0)
        O["body"].rotation_euler = (R(25 if air else 6+wob(tt, 1.1, 2)), 0, 0)
        tilt = 0 if tt < T[4] else 18*math.sin(min(1, (tt-T[4])*2)*math.pi/2)
        O["head"].rotation_euler = (R(-12), R(tilt+wob(tt, 0.7, 3)), 0)
        for (e, g, r_) in O["eyes"]: r_.hide_render = redk <= 0; e.hide_render = redk >= 1
        bpy.data.materials["owlred"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 2.2*redk
        bpy.context.view_layer.update()
        # ---- CAMERA ----
        ph = P.head.matrix_world.translation; nh = N.head.matrix_world.translation; oh = O["head"].matrix_world.translation
        def push(a, b, u): return Vector(a).lerp(Vector(b), ease(u))
        if hook:
            u = t/COLD; loc = push((1.2, -6.8, 1.5), (1.4, -6.0, 1.6), u); tgt = Vector((1.8, 0.0, 3.1)); lens = 20
        elif t < LAND-1.0:  # pro shows off the 50 flashlights
            u = ramp(t, COLD, LAND); loc = push((0.2, -6.6, 2.3), (0.5, -5.6, 2.3), u); tgt = ph+Vector((0, 0, -0.8)); lens = 22
        elif t < T[2]-0.05:  # wide low: the owl swoops in and lands behind him
            u = ramp(t, LAND-1.0, T[2]); loc = push((-1.8, -8.6, 1.3), (-1.5, -8.0, 1.4), u); tgt = Vector((2.2, 1.6, lerp(5.5, 3.3, u))); lens = 18
        elif t < T[4]-0.05:  # noob frozen, whispering
            u = ramp(t, T[2], T[4]); loc = push((-1.0, -5.6, 2.2), (-1.3, -4.9, 2.1), u); tgt = nh+Vector((0.3, 0, -0.6)); lens = 24
        elif t < TWITCH-0.05:  # pro trembling, the owl's face over his shoulder
            u = ramp(t, T[4], TWITCH); loc = push((0.6, -5.4, 2.2), (0.8, -4.6, 2.3), u); tgt = ph.lerp(oh, 0.35)+Vector((0, 0, -0.3)); lens = 24
        elif t < T[5]+0.55*D[5]:  # legs griddy on their own
            u = ramp(t, TWITCH, T[5]+0.55*D[5]); loc = push((3.4, -7.4, 1.4), (3.1, -6.7, 1.45), u); tgt = PRO0+Vector((0, 0, 1.6)); lens = 22
        elif t < RED-0.1:  # full body griddy, wide with owl
            loc = Vector((1.2, -7.0, 1.7)); tgt = Vector((1.8, 0.2, 2.8)); lens = 20
        elif t < GRAB-0.1:  # the owl's eyes turn red (zoom punch)
            k = t-RED; loc = oh+Vector((-0.6, -3.6, -0.2)); tgt = oh+Vector((0, 0, 0.3)); lens = 26+14*math.exp(-k*5)
        elif t < T[7]-0.1:  # yoinked into the sky
            u = ramp(t, GRAB, T[7]); loc = Vector((-2.0, -8.5, 1.4)); tgt = ph.lerp(Vector((1.0, 0, 3.0)), 0.35*(1-u)); lens = 18
        else:  # the noob never moved
            u = ramp(t, T[7], END); loc = push((-1.4, -5.6, 2.0), (-1.7, -4.8, 2.0), u); tgt = nh+Vector((0.35, 0, -0.45)); lens = 24
        for t0, a0 in ((LAND, .12), (RED, .1), (GRAB, .15)):
            if t0 <= t < t0+0.45 and not hook: a_ = a0*(1-(t-t0)/0.45)**2; loc = loc+Vector((math.sin(t*97)*a_, math.sin(t*71)*a_, math.sin(t*83)*a_))
        cam.location = loc; cam.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = lens
        bpy.context.view_layer.update()
        pts = {"pro": ph+Vector((0, 0, 0.55)), "noob": nh+Vector((0, 0, 0.55)), "owl": oh+Vector((0, 0, 0.5))}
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
