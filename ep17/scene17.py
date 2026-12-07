"""NOOB W 'In this town' Ep2 — Floor 13.  python3 scene17.py stills t1,t2 | frames a b"""
import bpy, math, json, os, sys
from mathutils import Vector, Euler
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
from rbx import RChar, noob_full, pro_full, cloth, wood, bacon2
from world import text3d
import env
TL = json.load(open(os.path.join(HERE, "timeline.json"))); AMP = json.load(open(os.path.join(HERE, "amp.json")))
L = {int(k): v for k, v in TL["lines"].items()}; D = {int(k): v for k, v in TL["dur"].items()}; EV = TL["ev"]; END = TL["end"]
COLD, IN, PRESS, OPEN, OUT, TURN, COUNT, DRIP, RUN, DIVE, SAFE, OOF, B14 = (EV[k] for k in ("cold_end", "inside", "press", "open", "out", "turn", "count", "drip", "run", "dive", "safe", "oof", "b14"))
STUCK, GRAB, HAND = EV["stuck"], EV["grab"], EV["hand"]
def yaw_to(a, b): v = b-a; return math.degrees(math.atan2(v.x, -v.y))
C = Vector((200.0, 0.0, 0.0))  # elevator centre (it sits on the edge of floor 13)

def box(name, a, b, m, bevel=0.03, parent=None):
    a, b = Vector(a), Vector(b); return rbox(name, tuple(b-a), tuple((a+b)/2), m, bevel, parent)

def stud_mat(name, col, rough=0.45):
    """classic Roblox studded plastic"""
    m = mat(name, col, rough); nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs[0])
    def fr(sock):
        mu = nt.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = 2.0; nt.links.new(sock, mu.inputs[0])
        f = nt.nodes.new("ShaderNodeMath"); f.operation = "FRACT"; nt.links.new(mu.outputs[0], f.inputs[0])
        s = nt.nodes.new("ShaderNodeMath"); s.operation = "SUBTRACT"; s.inputs[1].default_value = 0.5; nt.links.new(f.outputs[0], s.inputs[0]); return s
    cx, cy = fr(sep.outputs["X"]), fr(sep.outputs["Y"])
    cm = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(cx.outputs[0], cm.inputs[0]); nt.links.new(cy.outputs[0], cm.inputs[1])
    ln = nt.nodes.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"; nt.links.new(cm.outputs[0], ln.inputs[0])
    st = nt.nodes.new("ShaderNodeMapRange"); st.clamp = True; nt.links.new(ln.outputs["Value"], st.inputs[0]); st.inputs[1].default_value = 0.30; st.inputs[2].default_value = 0.26
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.55; bp.inputs["Distance"].default_value = 0.02
    nt.links.new(st.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], b.inputs["Normal"]); return m

def main():
    mode = ARGS[0]; sc = setup(50 if mode == "stills" else 100)
    sun = bpy.data.objects["sun"]; sun.rotation_euler = (math.radians(50), math.radians(8), math.radians(-35)); sun.data.energy = 3.2
    whsv, bg, bn, wmix = env.hdri_world(sc)
    for l in list(bn.inputs[0].links): sc.world.node_tree.links.remove(l)
    bn.inputs[0].default_value = (0.35, 0.62, 1.0, 1); bn.inputs[1].default_value = 1.0   # 'night' slot = flat classic blue sky
    WHITE = mat("white", (0.93, 0.93, 0.92), 0.5); GLASS = mat("glass", (0.1, 0.16, 0.22), 0.06)
    # ===== A) the apartment building in the real town =====
    box("ground", (-120, -120, -0.05), (120, 120, 0.0), env.pbr("grass", "leafy_grass", (0.75, 1.2, 0.55), 0.35, bump=0.8), 0.0)
    box("road", (-120, 14, 0), (120, 22, 0.05), env.pbr("asph", "asphalt_02", (0.75, 0.75, 0.78), 0.3), 0.0)
    box("plaza", (-12, 22, 0), (12, 34, 0.08), mat("plaza", (0.7, 0.7, 0.68), 0.8), 0.0)
    wall = env.pbr("bwall", "painted_plaster_wall", (0.86, 0.8, 0.7), 0.4)
    box("bldg", (-8, 34, 0), (8, 44, 36.6), wall, 0.05)
    box("roof", (-8.3, 33.7, 36.6), (8.3, 44.3, 37.2), mat("rooftop", (0.3, 0.3, 0.32), 0.6), 0.03)
    for fl in range(12):
        for k in range(6):
            x = -6.25+k*2.5; z = 1.4+fl*3.0
            if fl == 0 and k in (2, 3): continue
            box("win", (x-0.6, 33.94, z), (x+0.6, 34.0, z+1.5), GLASS, 0.01); box("sill", (x-0.7, 33.8, z-0.12), (x+0.7, 34.0, z), WHITE, 0.01)
    box("entr", (-1.6, 33.9, 0), (1.6, 34.02, 2.6), mat("entglass", (0.15, 0.2, 0.26), 0.05), 0.02)
    box("canopy", (-2.4, 32.6, 2.8), (2.4, 34.0, 3.0), mat("canopy", (0.25, 0.25, 0.28), 0.4), 0.03)
    text3d("12", (6.5, 33.9, 3.2), 0.8, mat("num", (0.9, 0.9, 0.9), 0.4), extrude=0.02)
    for x in (-22, -14, 14, 22): env.place("tree_small_02", (x, 27, 0), yaw=x*0.3, s=1.0)
    for x in (-30, -18, 18, 30): box("nb", (x-5, 46, 0), (x+5, 54, 10+abs(x) % 7), env.pbr(f"nbw{x}", "brick_4", (1, 1, 1), 0.4), 0.05)
    # ===== B) elevator (sized for R6 avatars: 4 x 4 x 4.2) =====
    steel = mat("steel", (0.5, 0.51, 0.54), 0.4); steel.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.85
    dark = mat("elfloor", (0.12, 0.12, 0.13), 0.6); W_, H_ = 2.0, 4.2
    box("elfl", C+Vector((-W_, -W_, -0.1)), C+Vector((W_, W_, 0.0)), dark, 0.0)
    box("elback", C+Vector((-W_, W_-0.05, 0)), C+Vector((W_, W_, H_)), steel, 0.0)
    box("elL", C+Vector((-W_, -W_, 0)), C+Vector((-W_+0.05, W_, H_)), steel, 0.0)
    box("elR", C+Vector((W_-0.05, -W_, 0)), C+Vector((W_, W_, H_)), steel, 0.0)
    box("elceil", C+Vector((-W_, -W_, H_)), C+Vector((W_, W_, H_+0.08)), steel, 0.0)
    box("frontL", C+Vector((-W_, -W_-0.05, 0)), C+Vector((-1.2, -W_+0.03, H_)), steel, 0.0); box("frontR", C+Vector((1.2, -W_-0.05, 0)), C+Vector((W_, -W_+0.03, H_)), steel, 0.0)
    box("frontT", C+Vector((-W_, -W_-0.05, 3.5)), C+Vector((W_, -W_+0.03, H_)), steel, 0.0)
    for x in (-1.2, 1.2): box("rail", C+Vector((x-0.6, W_-0.15, 1.0)), C+Vector((x+0.6, W_-0.08, 1.06)), steel, 0.01)
    lamp = box("ellamp", C+Vector((-1.2, -1.2, H_-0.04)), C+Vector((1.2, 1.2, H_)), mat("ellampm", (1, 0.97, 0.9), 0.3, 1.2), 0.0)
    al = bpy.data.lights.new("elal", "AREA"); al.energy = 160; al.size = 2.4; al.color = (1, 0.96, 0.88); alo = bpy.data.objects.new("elal", al); sc.collection.objects.link(alo); alo.location = C+Vector((0, 0, H_-0.1))
    doorL = box("doorL", Vector((-1.2, -W_-0.01, 0)), Vector((0.0, -W_+0.02, 3.5)), steel, 0.0); doorR = box("doorR", Vector((0.0, -W_-0.01, 0)), Vector((1.2, -W_+0.02, 3.5)), steel, 0.0)
    for d_ in (doorL, doorR): d_.location += C
    PX = W_-0.06; pnl = box("panel", C+Vector((PX, -1.7, 1.2)), C+Vector((PX+0.04, -1.25, 2.55)), mat("pnlm", (0.2, 0.2, 0.22), 0.3), 0.01)
    BTN = {}; bglow = {}
    for k in range(1, 15):
        r_, c_ = (k-1) // 2, (k-1) % 2; z = 1.32+r_*0.17; y = -1.6+c_*0.22
        m_ = mat(f"btn{k}", (0.85, 0.85, 0.8), 0.3, 0.0); m_.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1, 0.15, 0.1, 1) if k >= 13 else (1, 0.85, 0.4, 1)
        bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.06, depth=0.03, location=C+Vector((PX-0.01, y, z)), rotation=(0, math.radians(90), 0)); bo = bpy.context.object; bo.data.materials.append(m_)
        t_ = text3d(str(k), C+Vector((PX-0.028, y, z)), 0.06, mat(f"bt{k}", (0.05, 0.05, 0.05), 0.4), rot=(math.radians(90), 0, math.radians(-90)), extrude=0.002)
        BTN[k] = (bo, t_); bglow[k] = m_
    BTN14 = C+Vector((PX-0.01, -1.38, 1.32+6*0.17))
    ind = text3d("1", C+Vector((0, -W_+0.06, 3.82)), 0.3, mat("indm", (1, 0.2, 0.1), 0.3, 6.0), rot=(math.radians(90), 0, math.radians(180)), extrude=0.005)
    # ===== C) floor 13: the town from a long time ago (classic studded world) =====
    grey = stud_mat("baseplate", (0.42, 0.44, 0.45), 0.55)
    box("bp", C+Vector((-80, -100, -0.2)), C+Vector((80, -2.06, 0.0)), grey, 0.0)
    cols = {"r": (0.85, 0.15, 0.12), "b": (0.1, 0.35, 0.9), "y": (1.0, 0.82, 0.1), "g": (0.15, 0.6, 0.2), "w": (0.95, 0.95, 0.95)}
    SM = {k: stud_mat("st"+k, v) for k, v in cols.items()}
    def brick(a, b, c): box("brk", C+Vector(a), C+Vector(b), SM[c], 0.02)
    brick((-14, -28, 0), (-8, -22, 6), "r"); brick((-14, -28, 6), (-8, -22, 7), "w"); brick((-16, -40, 0), (-6, -38, 3), "b")
    brick((9, -26, 0), (15, -20, 4), "y"); brick((9, -26, 4), (15, -20, 4.6), "r"); brick((6, -45, 0), (20, -43, 2), "g")
    for k in range(5): brick((-3+k*1.4, -34, 0), (-2+k*1.4, -33, 1+k), "b")
    brick((-1.5, -16, 0), (1.5, -13, 0.3), "w")  # spawn pad
    for (tx, ty) in ((-22, -18), (22, -30), (-25, -45)):  # blocky classic trees
        brick((tx-0.4, ty-0.4, 0), (tx+0.4, ty+0.4, 3), "y" if False else "r") if False else box("trk", C+Vector((tx-0.4, ty-0.4, 0)), C+Vector((tx+0.4, ty+0.4, 3)), stud_mat("trunkm", (0.45, 0.28, 0.12)), 0.02)
        box("tl", C+Vector((tx-2, ty-2, 3)), C+Vector((tx+2, ty+2, 6)), SM["g"], 0.05)
    # classic noobs (all the same old look)
    NPCS = []
    spots = [(-4, -7), (4, -7.5), (-7.5, -10), (0, -10.5), (7.5, -10), (-10.5, -14), (-4.5, -14.5), (4.5, -14.5), (10.5, -14), (-7, -19), (0, -19.5), (7, -19)]
    for k, (x, y) in enumerate(spots):
        ch = RChar(f"cl{k}", (0.98, 0.79, 0.12), (0.1, 0.38, 0.85), (0.3, 0.62, 0.2), "npc"); ch.set_expr("happy"); NPCS.append((ch, C+Vector((x, y, 0))))
    # ===== characters =====
    N = noob_full(); P = pro_full()
    phone = rbox("phone", (0.09, 0.02, 0.17), (0, 0, 0), mat("phm", (0.03, 0.03, 0.04), 0.2), 0.01)
    # classic-ification of the pro: old blocky hair + grey plastic chain, shades vanish
    oldhair = rbox("oldhair", (0.68, 0.68, 0.22), (0, 0.02, HH_ := 0.32), mat("oldhairm", (0.25, 0.15, 0.08), 0.6), 0.02, P.head)
    oldhair.hide_render = True
    spikes = [o for o in P.head.children if "spike" in o.name or "bang" in o.name or o.name.startswith("prohb")]
    shades = [o for o in P.head.children if "lens" in o.name or "bridge" in o.name or o.name.startswith("proarm")]
    legm = [m_ for m_ in bpy.data.materials if m_.name.startswith("projeans") or m_.name.startswith("proshoe")]
    legset = []
    for m_ in legm:
        nt_ = m_.node_tree; bs_ = nt_.nodes["Principled BSDF"]; src_ = bs_.inputs["Base Color"].links[0].from_socket if bs_.inputs["Base Color"].is_linked else None
        mx_ = nt_.nodes.new("ShaderNodeMix"); mx_.data_type = "RGBA"; mx_.inputs[7].default_value = (0.42, 0.44, 0.45, 1)
        if src_: nt_.links.new(src_, mx_.inputs[6])
        else: mx_.inputs[6].default_value = bs_.inputs["Base Color"].default_value[:]
        nt_.links.new(mx_.outputs[2], bs_.inputs["Base Color"]); legset.append(mx_)
    gold = [m_ for m_ in bpy.data.materials if m_.name.startswith("progold")]
    gold0 = [m_.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value[:] for m_ in gold]
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24
    def walk(ph, amp=28): s_ = math.sin(ph); return (amp*s_, 0, -6), (-amp*s_, 0, 6), -amp*1.1*s_, amp*1.1*s_
    def frame(t):
        hook = t < COLD; tt = DRIP+0.9 if hook else t
        f = min(int(t*FPS), len(AMP["noob"])-1); A = AMP
        exterior = (not hook) and tt < IN
        floor13 = hook or (OPEN-0.2 <= tt < SAFE)
        # world: real HDRI sky outside, flat classic blue on floor 13
        wmix.inputs[0].default_value = 1.0 if floor13 else 0.0; sun.data.energy = 3.6 if floor13 else 3.0
        danger = ease(ramp(tt, COUNT, DIVE)) if not hook else 0.6
        bn.inputs[0].default_value = (lerp(0.35, 0.32, danger), lerp(0.62, 0.06, danger), lerp(1.0, 0.05, danger), 1); bn.inputs[1].default_value = lerp(1.0, 0.7, danger)
        if floor13: sun.data.energy = lerp(3.6, 1.6, danger); sun.data.color = (1.0, lerp(1.0, 0.45, danger), lerp(1.0, 0.4, danger))
        else: sun.data.color = (1.0, 1.0, 1.0)
        # --- doors ---
        op = ease(ramp(tt, OPEN, OPEN+0.9))*(1-ease(ramp(tt, DIVE+0.15, DIVE+0.55)))
        doorL.location.x = C.x-1.15*op; doorR.location.x = C.x+1.15*op
        # --- indicator + buttons ---
        if tt < PRESS: num = str(1+min(11, int(max(0, tt-IN)*3)))
        elif tt < OPEN: num = "13" if int(tt*14) % 2 else "12"
        elif tt < SAFE: num = "13"
        else: num = "1"
        ind.data.body = num
        for k, m_ in bglow.items():
            on = (k == 13 and PRESS <= tt < SAFE+0.3) or (k == 14 and tt >= B14+0.2)
            pulse = 0.6+0.4*math.sin(tt*9)
            m_.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = (6.0*pulse if on else 0.0)
        BTN[14][0].hide_render = BTN[14][1].hide_render = tt < B14
        flick = 1.0
        if PRESS <= tt < OPEN: flick = 0.25 if (math.sin(tt*41)*math.sin(tt*17) > 0.2) else 1.0
        al.energy = 160*flick; lamp.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 1.2*flick
        shake = (0.03 if PRESS <= tt < OPEN else 0.0)+(0.05 if DIVE <= tt < DIVE+0.4 else 0.0)
        # --- PRO ---
        classic = ease(ramp(tt, DRIP-0.6, DRIP+0.9)) if not hook else 0.75
        if tt >= SAFE and not hook: classic = 1.0  # the twist: he stays a bit 'old'
        glitch = (int(tt*20) % 3 == 0) and (DRIP-0.6 <= tt < RUN or hook)
        oldhair.hide_render = not (classic > 0.5 or glitch)
        for o in spikes: o.hide_render = classic > 0.5 and not glitch
        for o in shades: o.hide_render = classic > 0.7 and tt < SAFE
        if tt >= SAFE:
            for o in shades: o.hide_render = False
            oldhair.hide_render = True
            for o in spikes: o.hide_render = False
        stk = ease(ramp(tt, STUCK, STUCK+1.4))*(1-ease(ramp(tt, RUN, RUN+0.3))) if not hook else 0.6
        if tt >= SAFE and not hook: stk = 0.0
        for mx_ in legset: mx_.inputs[0].default_value = stk
        for m_, g0 in zip(gold, gold0):
            u = classic if tt < SAFE else 0.0
            m_.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (lerp(g0[0], 0.55, u), lerp(g0[1], 0.55, u), lerp(g0[2], 0.57, u), 1)
            m_.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 1.0-0.9*u
        inside = C+Vector((0.85, 0.5, 0.0)); outspot = C+Vector((0.8, -5.6, 0.0)); runback = C+Vector((0.6, 0.3, 0.0))
        pAL, pAR, pex, pyaw, pl, pr, pbob, plean = (-75, 0, -20), (-10, 0, 10), "smug", 160, 0, 0, 0, 0
        if exterior: ppos = C+Vector((0, 0, -40))
        elif tt < PRESS:
            ppos = inside.copy(); pyaw = -15; pAL = (-110, 0, -10)   # filming himself
            if tt >= PRESS-0.6: pAR = (-90, 0, 10); pyaw = 80
        elif tt < OUT: ppos = inside.copy(); pyaw = 0
        elif tt < RUN:
            u = ramp(tt, OUT, OUT+1.4); ppos = inside.lerp(outspot, ease(u)); pyaw = 0
            if u < 1: a1, a2, pl, pr = walk(tt*7); pAR = a2
            if tt >= TURN: pyaw = 25*math.sin(tt*2)
            if tt >= DRIP-0.4: pex = "scared"; pAL, pAR = (-150+20*math.sin(tt*10), 0, -20), (-150-20*math.sin(tt*10), 0, 20)
            if tt >= STUCK:  # feet stuck: looks down, struggles
                pex = "scared"; phd_ = -30; pl, pr = 0, 0; pbob = 0.02*math.sin(tt*25); pAL, pAR = (-60+30*math.sin(tt*9), 0, -40), (-60-30*math.sin(tt*9), 0, 40)
            if tt >= GRAB:  # classic noobs hold his arms out to the sides; the noob pulls his hand
                pAL, pAR = (-90, 0, -80), (-95, 0, 70); pyaw = 15*math.sin(tt*7); plean = -12+8*math.sin(tt*6)
        elif tt < DIVE+0.3:  # yanked free: both fly back into the elevator
            u = ramp(tt, RUN, DIVE); ppos = outspot.lerp(runback, ease(u)); ppos.z += 2.2*math.sin(math.pi*u); pyaw = 180; pex = "scared"
            pAL, pAR = (-170, 0, -30), (-170, 0, 30); plean = 40*math.sin(math.pi*u); pl, pr = 30, -30
            if tt >= DIVE: ppos = runback+Vector((0, 0.3, 0)); plean = 60*ramp(tt, DIVE, DIVE+0.3)
        else:  # sitting against the back wall
            ppos = C+Vector((0.85, 1.1, -0.55)); pyaw = -10; pl = pr = -85; pAL, pAR = (-15, 0, -25), (-15, 0, 25); pex = "neutral" if tt >= OOF else "scared"
        if hook: ppos = outspot.copy(); pyaw = 20; pex = "scared"; pAL, pAR = (-150+25*math.sin(t*12), 0, -20), (-150-25*math.sin(t*12), 0, 20)
        if HAND <= tt < RUN and not hook: pyaw = lerp(pyaw, yaw_to(outspot, C+Vector((-0.6, -4.4, 0))), ease(ramp(tt, HAND, HAND+0.5)))
        P.pose(tuple(ppos), pyaw, armL=pAL, armR=pAR, legL=pl, legR=pr, bob=pbob, lean=plean, head=(0, 0, 8*math.sin(tt*1.3))); P.set_expr(pex); P.mouth(A["pro"][f])
        if classic > 0.5 and tt < STUCK and not hook: P.set_expr("happy") if not glitch else None
        bpy.context.view_layer.update(); hR = P.hand["L"].matrix_world
        phone.matrix_world = hR.copy(); phone.location = hR.translation+Vector((0, -0.05, -0.08)); phone.hide_render = not (IN <= tt < OUT)
        # --- NOOB ---
        nin = C+Vector((-0.9, 0.5, 0)); ndoor = C+Vector((-0.6, -2.9, 0))
        nAL, nAR, nex, nyaw, nl, nr, nbob, nlean = (-8+4*math.sin(tt*2), 0, -6), (-8-4*math.sin(tt*2), 0, 6), "happy", 200, 0, 0, 0.02*math.sin(tt*3), 0
        if exterior: npos = C+Vector((0, 0, -40))
        elif tt < OPEN:
            npos = nin.copy(); nyaw = 15
            if L[3]-0.2 <= tt < OPEN: nex = "shock"; nAR = (-100, 0, 30); nlean = 10; npos = nin+Vector((0.25, 0, 0))*ease(ramp(tt, L[3]-0.2, L[3]+0.3))
            if PRESS <= tt < OPEN: nbob = 0.03*math.sin(tt*30); nex = "scared"
        elif tt < RUN:
            u = ramp(tt, OUT+0.3, OUT+1.6); npos = nin.lerp(ndoor, ease(u)); nyaw = 0; nex = "scared"
            if u < 1 and u > 0: a1, a2, nl, nr = walk(tt*7); nAL, nAR = a1, a2
            if tt >= TURN: nAL, nAR = (-40, 0, -30), (-40, 0, 30); nyaw = 15*math.sin(tt*3)
            if tt >= L[8]-0.1: nAR = (-100, 0, 10)
            if tt >= HAND-0.6:  # runs out to him and grabs his hand, leaning back to pull
                u2 = ease(ramp(tt, HAND-0.6, HAND+0.2)); npos = ndoor.lerp(C+Vector((-0.6, -4.4, 0)), u2); nyaw = lerp(165, yaw_to(C+Vector((-0.6, -4.4, 0)), outspot), u2); nex = "angry"
                nAR, nAL = (-95, 0, -10), (-70, 0, -20); nlean = -18+6*math.sin(tt*6); nl, nr = 25, -15
        elif tt < DIVE+0.3:  # flying back with him
            u = ramp(tt, RUN, DIVE); a0 = C+Vector((-0.6, -4.4, 0)); npos = a0.lerp(C+Vector((-0.7, 0.3, 0)), ease(u)); npos.z += 2.0*math.sin(math.pi*u)
            nyaw = 180; nex = "scared"; nAL, nAR = (-170, 0, -30), (-120, 0, 30); nlean = 40*math.sin(math.pi*u); nl, nr = 30, -30
            if tt >= DIVE: npos = C+Vector((-0.7, 0.6, 0)); nlean = 60*ramp(tt, DIVE, DIVE+0.3)
        else:
            npos = C+Vector((-0.9, 1.1, -0.55)); nyaw = 10; nl = nr = -85; nAL, nAR = (-15, 0, -25), (-15, 0, 25); nex = "scared" if tt < L[12] else ("shock" if tt >= OOF+0.2 else "happy")
            if L[12] <= tt < OOF: nyaw = -18
        if hook: npos = C+Vector((-1.9, -2.7, 0)); nyaw = -30; nex = "shock"; nAL, nAR = (-160, 0, -30), (-160, 0, 30); nbob = 0.05*abs(math.sin(t*14))
        N.pose(tuple(npos), nyaw, armL=nAL, armR=nAR, legL=nl, legR=nr, bob=nbob, lean=nlean, head=(0, 0, 6*math.sin(tt*1.1))); N.set_expr(nex); N.mouth(A["noob"][f], (t % 3.3) < 0.08)
        # --- classic noobs: idle, then turn at once, then chase in perfect sync ---
        for k, (ch, sp) in enumerate(NPCS):
            if not floor13 or (hook and k in (1, 4)): ch.root.location = (0, 0, -60); continue
            target = C+Vector((0, -2.6, 0))
            if tt < TURN: yaw = 90*math.sin(k*1.7)+20*math.sin(tt*0.8+k); pos = sp.copy(); aL, aR, l1, l2 = (-10, 0, -8), (-10, 0, 8), 0, 0
            else:
                yaw = yaw_to(sp, target)
                pos = sp.copy(); aL, aR, l1, l2 = (-10, 0, -8), (-10, 0, 8), 0, 0
                if tt >= COUNT+0.6 or hook:  # all walk forward, perfectly in step
                    pr_ = ease(ramp(tt, COUNT+0.6, GRAB)) if not hook else 0.12; pos = sp.lerp(sp.lerp(outspot, 0.5), pr_)
                    aL, aR, l1, l2 = walk(tt*6, 22) if not hook and tt < GRAB else ((-10, 0, -8), (-10, 0, 8), 0, 0)
                    if tt >= GRAB-0.8 and k in (0, 1) and not hook:  # the two grabbers take his arms
                        side = -1 if k == 0 else 1; gp_ = outspot+Vector((side*1.75, -0.35, 0)); pos = pos.lerp(gp_, ease(ramp(tt, GRAB-0.8, GRAB))); yaw = yaw_to(pos, outspot)
                        aL, aR = (-90, 0, 0), (-90, 0, 0); l1 = l2 = 0
                    if tt >= GRAB and k not in (0, 1): aL, aR = (-90, 0, -5), (-90, 0, 5)  # everyone reaches toward him
                    if tt >= RUN: pos = pos+(pos-outspot).normalized()*1.5*ease(ramp(tt, RUN, RUN+0.4))  # knocked back by the pull
            creepy = tt >= TURN or hook; tilt = 22*ease(ramp(tt, TURN+0.3, TURN+0.9)) if not hook else 22
            ch.pose(tuple(pos), yaw, armL=aL, armR=aR, legL=l1, legR=l2, head=(0, tilt, 0)); ch.set_expr("creepy" if creepy else "happy"); ch.mouth(0)
        gl = (STUCK <= tt < RUN or hook) and (int(tt*24) % 7 in (0, 3))
        if gl:
            j_ = Vector((0.18*math.sin(tt*137), 0.1*math.sin(tt*91), 0)); P.root.location += j_
            for ch, sp in NPCS[2::3]: ch.root.location += Vector((0.4*math.sin(tt*53+sp.x), 0, 0))
            sun.data.energy *= 0.35
        bpy.context.view_layer.update()
        nh = N.head.matrix_world.translation; ph = P.head.matrix_world.translation; fstop = 0
        def push(a, b, u): return Vector(a).lerp(Vector(b), ease(u))
        def orbit(c, r, a0, a1, u, z): a = math.radians(lerp(a0, a1, ease(u))); return Vector((c.x+r*math.sin(a), c.y-r*math.cos(a), z))
        dz = None  # dolly-zoom: (subject, start dist, end dist, start lens)
        # --- CAMERA (never still) ---
        if hook:  # 360 spin around the glitching pro
            u = t/COLD; c_ = ph-Vector((0, 0, 0.3)); loc = orbit(c_, 3.6, 15, 105, u, c_.z+0.2); tgt = ph+Vector((0, 0, -0.25)); lens = 26; fstop = 3.5
        elif tt < L[1]-0.3:  # FPV drone dive down to the building
            u = ramp(tt, COLD, L[1]-0.3); a_ = Vector((34, -30, 58)); b_ = Vector((10, 6, 30)); c2 = Vector((1.5, 27, 2.2))
            loc = a_.lerp(b_, u).lerp(b_.lerp(c2, u), u); tgt = Vector((0, 34, 30*(1-u)**1.5+2.0)); lens = 16
        elif tt < IN:  # push through the entrance, dolly into the building
            u = ramp(tt, L[1]-0.3, IN); loc = push((0, 29, 2.0), (0, 33.3, 1.8), u); tgt = Vector((0, 40, 1.7)); lens = 20
        elif tt < L[2]:  # inside: slow push on the 13 button
            u = ramp(tt, IN, L[2]); loc = push(C+Vector((0.2, -1.2, 2.2)), C+Vector((1.1, -1.35, 2.05)), u); tgt = C+Vector((PX, -1.38, 1.95)); lens = 24+14*u; fstop = 2.8
        elif tt < PRESS:  # selfie angle on the pro filming
            u = ramp(tt, L[2], PRESS); loc = push(C+Vector((-0.2, -1.8, 2.4)), C+Vector((0.0, -1.6, 2.3)), u); tgt = C+Vector((0, 0.6, 1.9)); lens = 15
        elif tt < OPEN:  # extreme close on the button press -> whip to the indicator
            u = ramp(tt, PRESS, OPEN)
            if u < 0.45: loc = C+Vector((0.9, -1.75, 2.42)); tgt = C+Vector((PX, -1.55, 2.34)); lens = 30
            else: loc = C+Vector((0, -0.4, 3.0)); tgt = C+Vector((0, -W_+0.06, 3.82)); lens = lerp(18, 34, ease(ramp(u, 0.45, 1)))
        elif tt < OUT:  # POV: doors slide open onto floor 13, slow push out
            u = ramp(tt, OPEN, OUT); loc = push(C+Vector((0, 1.6, 2.9)), C+Vector((0, -0.4, 2.7)), u); tgt = C+Vector((0, -14, 1.5)); lens = 20
        elif tt < TURN:  # crane up from behind the pair, reveal the classic world
            u = ramp(tt, OUT, TURN); loc = push(C+Vector((1.2, 1.5, 3.0)), C+Vector((3.5, -3.0, 6.5)), u); tgt = C+Vector((0, -12, 1.0)); lens = 16
        elif tt < L[6]+D[6]:  # every npc turns: whip pan across them, then dolly zoom on the noob
            u = ramp(tt, TURN, L[6]+D[6])
            if u < 0.35: loc = C+Vector((-6, -3.5, 1.8)); tgt = C+Vector((lerp(-10, 10, ease(u/0.35)), -14, 1.6)); lens = 24
            else: dz = (nh, 2.2, 5.2, 34, ramp(u, 0.35, 1))
        elif tt < DRIP-0.4:  # countdown: low wide, npcs start marching
            u = ramp(tt, L[7], DRIP-0.4); loc = push(C+Vector((2.5, -1.5, 6.5)), C+Vector((1.5, -2.5, 5.5)), u); tgt = C+Vector((0, -9, 0.8)); lens = 16
        elif STUCK <= tt < GRAB:  # stuck: low push on his feet turning to baseplate, tilt up to his face
            u = ramp(tt, STUCK, GRAB); loc = push(outspot+Vector((0.3, -1.5, 0.45)), outspot+Vector((0.2, -1.25, 0.9)), u); tgt = outspot+Vector((0, 0, lerp(0.3, 2.2, ease(u)))); lens = 16; fstop = 3.2
        elif GRAB <= tt < HAND:  # high wide: the ring of classic noobs closing in, two holding his arms
            u = ramp(tt, GRAB, HAND); loc = orbit(outspot, 6.0, -20, 25, u, 3.9); tgt = outspot+Vector((0, 0, 1.5)); lens = 18
        elif HAND <= tt < RUN:  # tug of war: low orbit between them, dutch angle feel
            u = ramp(tt, HAND, RUN); Np_ = C+Vector((-0.6, -4.4, 0)); Pp_ = P.root.location.copy(); dv = (Pp_-Np_); dv.z = 0; dv.normalize(); pv = Vector((-dv.y, dv.x, 0))
            if u < 0.5: loc = push(Np_-dv*2.3-pv*1.1+Vector((0, 0, 2.75)), Np_-dv*1.9-pv*1.0+Vector((0, 0, 2.6)), u*2); tgt = ph+Vector((0, 0, -0.1)); lens = 24  # over the noob's shoulder onto the pro's face
            else: loc = push(Pp_+dv*2.3-pv*1.1+Vector((0, 0, 2.75)), Pp_+dv*1.9-pv*1.0+Vector((0, 0, 2.6)), u*2-1); tgt = nh+Vector((0, 0, -0.1)); lens = 24  # reverse: onto the noob's face
        elif tt < RUN:  # the drip turns old: 360 spin around the pro
            u = ramp(min(tt, 37.5), DRIP-0.4, RUN); rr_ = 3.0-0.9*ease(ramp(tt, 37.5, STUCK)); loc = orbit(ph-Vector((0, 0, 0.6)), rr_, -40, 70, u, ph.z-0.4); tgt = ph+Vector((0, 0, -0.55)); lens = 24; fstop = 3.2
        elif tt < DIVE:  # chase: handheld tracking from the side, npcs behind
            mid = (N.root.location+P.root.location)/2; loc = C+Vector((0.0, 1.5, 3.0)); tgt = mid+Vector((0, 0, 1.6)); lens = 16
        elif tt < SAFE:  # inside looking out: doors slam shut on the marching npcs
            u = ramp(tt, DIVE, SAFE); loc = push(C+Vector((1.6, -1.7, 3.1)), C+Vector((1.5, -1.4, 2.9)), u); tgt = C+Vector((-0.4, 1.0, 0.5)); lens = 14
        elif tt < OOF:  # catching breath: slow push on both
            u = ramp(tt, SAFE, OOF); loc = push(C+Vector((0.2, -1.8, 2.1)), C+Vector((0.15, -1.4, 1.95)), u); tgt = C+Vector((0.0, 1.1, 1.05)); lens = 15
        elif tt < B14:  # 'oof': snap to the pro's face
            u = ramp(tt, OOF, B14); loc = push(ph+Vector((-0.6, -1.5, 0.05)), ph+Vector((-0.4, -1.1, 0.03)), u); tgt = ph; lens = 30; fstop = 2.8
        else:  # dolly zoom on the new button 14
            dz = (BTN14, 0.6, 1.6, 30, ramp(tt, B14, END-2.4))
        if dz:
            subj, d0, d1, l0, u = dz; d_ = lerp(d0, d1, ease(u)); dirv = Vector((-0.75, -0.66, 0.0)).normalized() if subj is not nh else Vector((0.15, -1, 0.05)).normalized()
            if subj is not nh: dirv = Vector((-1, -0.2, 0.05)).normalized()
            loc = subj+dirv*d_; tgt = subj; lens = l0*d_/d0
        loc = loc+Vector((0.03*math.sin(t*1.3), 0.03*math.sin(t*1.7), 0.03*math.sin(t*1.1)))
        if shake: loc = loc+Vector((math.sin(t*91)*shake, math.sin(t*73)*shake, math.sin(t*83)*shake))
        if RUN <= tt < DIVE: loc = loc+Vector((0.06*math.sin(t*17), 0, 0.05*math.sin(t*23)))
        if GRAB <= tt < RUN or hook:  # never let a classic noob block the noob's or the pro's face
            for ch, sp in NPCS:
                hp_ = ch.root.location+Vector((0, 0, 1.6))
                for fc_ in (nh, ph):
                    seg = Vector(fc_)-Vector(loc); L_ = seg.length; d_ = hp_-Vector(loc); pj = d_.dot(seg)/L_
                    if 0 < pj < L_-0.3 and (d_-seg*(pj/L_)).length < 1.0: ch.root.location = (0, 0, -60); break
        cam.location = loc; cam.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = lens
        cam.data.dof.use_dof = fstop > 0; cam.data.dof.focus_distance = (Vector(tgt)-loc).length; cam.data.dof.aperture_fstop = fstop or 8
        return {}
    if mode == "stills":
        os.makedirs(os.path.join(HERE, "st"), exist_ok=True)
        for t in [float(x) for x in ARGS[1].split(",")]:
            frame(t)
            if os.environ.get("DBG"): print("DBG", t, "N", tuple(round(v, 2) for v in N.root.location-C), "P", tuple(round(v, 2) for v in P.root.location-C), "cam", tuple(round(v, 2) for v in cam.location-C)); continue
            sc.render.filepath = os.path.join(HERE, "st", f"t{t:05.2f}.png"); bpy.ops.render.render(write_still=True)
    else:
        a, b = int(ARGS[1]), int(ARGS[2]); FR = os.environ.get("OUT", os.path.join(HERE, "fr")); os.makedirs(FR, exist_ok=True)
        for fr in range(a, b):
            out = os.path.join(FR, f"{fr:04d}.png")
            if os.path.exists(out) and not os.environ.get("FORCE"): continue
            frame(fr/FPS); sc.render.filepath = out; bpy.ops.render.render(write_still=True)
HH = 0.6
main()
