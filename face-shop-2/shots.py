# THE FACE SHOP 2 — "Whose face am I wearing?"  (Blender studio, reuses Part 1 sets/cast). 2026-12-14
import sys, math, time
exec(open('/home/claude/p8/base.py').read())
N2 = Char('noobw2', dict(shirt='#0d69ac', pants='#4b974b', logo='W', phones=True, face='smile'))
# props
def tex_class():
    s, c = surf(640, 460); c.set_source_rgb(0.86, 0.78, 0.62); c.paint(); txt(c, 'CLASS OF 1966', 320, 52, 40, (0.35, 0.25, 0.15))
    ks = ['grin', 'kid1', 'smug', 'kid2', 'sad', 'kid3', 'worried', 'smile', 'grin', 'kid1', 'happy', 'kid2', 'smug', 'kid3', 'grin']
    for i, k in enumerate(ks):
        r, cc = divmod(i, 5); x, y = 40 + cc * 118, 80 + r * 122
        c.set_source_rgb(0.80, 0.66, 0.40); rr(c, x + 14, y + 8, x + 90, y + 84, 16); c.fill()
        c.save(); c.translate(x + 14, y + 4); c.scale(76 / 512, 76 / 512); studio.draw_face(c, k); c.restore()
        c.set_source_rgb(0.45, 0.38, 0.30); c.rectangle(x + 22, y + 86, 60, 28); c.fill()
    c.set_source_rgb(0.85, 0.1, 0.1); c.set_line_width(5); c.arc(40 + 2 * 118 + 52, 80 + 122 + 48, 52, 0, 6.3); c.stroke()
    return bimg('class66', to_rgba(s))
CLASS = img_plane('class', tex_class(), 3.2, 2.3, (0, 0, -900), (-math.pi / 2, 0, 0))[0]
MIR = empty('mirror', (0, 0, -900)); MM = mat('#b8bcc4', 0.25, 0.6, metal=0.8)
for (sx, sz, x, z) in ((3.6, 0.35, 0, 5.6), (3.6, 0.35, 0, 0.2), (0.35, 5.7, -1.8, 2.9), (0.35, 5.7, 1.8, 2.9)): part('mf', (sx, 0.35, sz), (x, 0, z), MM, MIR, bev=0.08)
EYES = img_plane('eyes', face_img('stare'), 5.2, 5.2, (0, 0, -900), (0, 0, math.pi), None, 0.5, 2.5)[0]
KEY = D.objects['kitchen_key'].data; WINL = D.objects['kitchen_win'].data
WINM = D.objects['win'].material_slots[0].material
GPATCH = [o for o in D.objects if o.name.startswith('patch') and o.parent is not None and not o.parent.name.startswith('hand')]
for o in GPATCH:
    o['l0'] = tuple(o.location); q = o.rotation_quaternion.copy(); o['q0'] = tuple(q); o['out'] = tuple(q @ Vector((0, -1, 0)))
def patches_fly(k):
    for i, o in enumerate(GPATCH):
        kk = clamp(k * 1.6 - (i % 37) / 37 * 0.6); l0 = Vector(o['l0']); out = Vector(o['out'])
        o.location = l0 + out * (kk * 40) + Vector((0, 0, kk * kk * 25)); o.scale = (1 + kk,) * 3
def patches_home():
    for o in GPATCH: o.location = o['l0']; o.scale = (1, 1, 1)
TOWER = (-48, 70)
def kitchen_lights(k=1.0):
    KEY.energy = 2600 * k; WINL.energy = 900 * k; WINM.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 1.6 * k
def reset2():
    kitchen_lights(1); patches_home(); GI.ftex.image = face_img('stare'); GI.root.scale = (1, 1, 1)
    for o in (CLASS, MIR, EYES): o.location = (0, 0, -900)

def s01(t, d, T):   # hook: his face flickers to the freckles face
    N.place(503, 0, 0, -0.3); f = 'freckles' if (0.9 < t < 1.05 or 1.6 < t < 1.7) else ('worried' if t > 1.7 else 'smile'); N.face(f); idle(N, T, up=0.05)
    k = eout(t / d); cam_set(cam, lerp((505.2, -6.5, 4.9), (504.0, -3.1, 4.75), k), (503, 0, 4.62), lerp(34, 46, k), shake=0.004, t=T, fstop=2.4)
def s02(t, d, T):   # the reflection blinks late
    MIR.location = (497, -2, 0); N.place(497, -5.6, 0, math.pi); N2.place(497, 1.6, 0, 0); idle(N, T); idle(N2, T)
    N.face('sleep' if 0.5 < t < 0.62 else 'worried'); N2.face('sleep' if 0.95 < t < 1.07 else ('smile' if t > 1.6 else 'worried'))
    k = eio(t / d); cam_set(cam, lerp((499.8, -7.0, 5.2), (499.3, -6.0, 5.0), k), (497, 1.6, 4.6), 36, fstop=2.8, focus=(497, 1.0, 4.6))
def s03(t, d, T):   # the class photo on the table
    CLASS.location = (505, -5.8, 3.67); k = eio(t / d); cam_set(cam, lerp((505.1, -8.4, 8.0), (505.05, -7.2, 7.0), k), (505, -5.8, 3.67), 40)
def s04(t, d, T):   # zoom on the boy in the middle
    CLASS.location = (505, -5.8, 3.67); k = eout(t / d); cam_set(cam, lerp((505.0, -6.6, 6.2), (505.0, -6.15, 4.8), k), (505.0, -5.9, 3.67), 45, fstop=4)
def s05(t, d, T):   # grandpa confesses
    GP.place(501, 4, 0, 0.88); talk(GP, 'grandpa', 'grandpa_worried', T); idle(GP, T, up=-0.1); N.place(504, 1.5, 0, -2.2); N.face('shocked'); idle(N, T)
    k = eio(t / d); cam_set(cam, lerp((503.8, -1.6, 5.0), (503.4, -1.0, 4.9), k), (501, 4, 4.6), 40, fstop=2.4)
def s06(t, d, T):   # grandpa gave me his face
    GP.place(501, 4, 0, 0.88); GP.face('grandpa_worried'); idle(GP, T, up=-0.2)
    k = eio(t / d); cam_set(cam, lerp((503.2, 1.9, 4.8), (502.7, 2.5, 4.75), k), (501, 4, 4.6), 46, fstop=2.4)
def s07(t, d, T):   # his face is a sticker... it peels
    GP.place(501, 4, 0, 0.88); idle(GP, T, up=-0.2); k = seg(t, 0.9, d)
    if k <= 0: GP.face('grandpa_worried')
    else:
        GP.face('blank'); P_OLD_T.image = patch_img('grandpa_worried'); f = Vector((501, 4, 4.62)) + Vector((math.sin(0.88), -math.cos(0.88), 0)) * 0.66
        P_OLD.location = f + Vector((0, 0, -4.2 * ein(k))) + Vector((math.sin(0.88), -math.cos(0.88), 0)) * 0.6 * k; P_OLD.rotation_euler = (math.pi / 2 * 0 + 1.4 * k, 0, 0.88 + 2 * k); P_OLD.scale = (0.95,) * 3
    N.place(504, 1.5, 0, -2.2); N.face('shocked')
    cam_set(cam, (503.6, 0.4, 5.0), (501.2, 3.6, 3.9), 34, shake=0.004, t=T)
def s08(t, d, T):   # "I don't need a face to love you"
    GP.place(501.6, 3.0, 0, 0.88); GP.face('blank'); h = eio(seg(t, 0.4, 1.4)); GP.pose(aL=1.3 * h, aR=1.3 * h, sL=0.3 * h, sR=0.3 * h, up=-0.1, bob=0.03 * math.sin(T * 3))
    N.place(503.4, 1.6, 0, -2.2 - 0.2); N.face('sad'); N.pose(aL=1.2 * h, aR=1.2 * h, up=0.15)
    k = eio(t / d); cam_set(cam, lerp((507, -2.6, 5.4), (506.0, -1.6, 5.2), k), (502.5, 2.3, 4.2), 32, fstop=2.8)
def s09(t, d, T):   # lights out, eyes in the window
    kitchen_lights(0.0 if t > 0.25 else 1.0); KEY.energy = 0 if t > 0.25 else 2600; EYES.location = (493.5, -10.25, 7.4) if t > 0.7 else (0, 0, -900)
    N.place(497, -3, 0, 0.3); N.face('scared'); idle(N, T, up=0.15); GP.place(499.5, -1.0, 0, 0.6); GP.face('blank')
    cam_set(cam, (500.5, 4.5, 5.6), (494.5, -9.5, 6.5), 26, shake=0.003, t=T)
def s10(t, d, T):   # the freckles face in his hands
    kitchen_lights(0.15); N.place(497, -3, 0, 0.3); N.face('worried'); N.pose(aL=1.25, aR=1.25, up=-0.45)
    f = Vector((497, -3, 0)) + Vector((math.sin(0.3), -math.cos(0.3), 0)) * 1.9; P_FRK.location = f + Vector((0, 0, 3.0)); P_FRK.rotation_euler = (-1.2, 0, 0.3); P_FRK.scale = (0.9,) * 3
    P_FRK_B.inputs['Emission Strength'].default_value = 0.6 + 0.4 * math.sin(T * 6); P_FRK_T.image = patch_img('freckles')
    k = eio(t / d); cam_set(cam, lerp((498.2, -6.6, 5.6), (497.9, -5.9, 5.0), k), tuple(f + Vector((0, 0, 3.0))), 40, fstop=2.4)
def s11(t, d, T):   # one dumb idea: walking out, determined
    y = 20 - t * 3.2; N.place(0.5, y, 0, 0); N.walk(T * 7, 0.6); N.face('determined'); walkers(T, 3, -40, 140)
    cam_set(cam, (1.4, y - 6.5, 1.6), (0.5, y + 1, 4.6), 24, shake=0.004, t=T)
def s12(t, d, T):   # dash
    DS.place(-2.6, 14.5, 0, 0.4); talk(DS, 'dash', 'cool', T); DS.pose(aR=-0.25, sR=0.6, aL=-0.25, sL=0.6, tilt=0.15)
    N.place(0.8, 15.5, 0, -0.5); N.face('determined'); idle(N, T); cam_set(cam, (-0.2, 8.2, 4.4), (-1.6, 15, 4.5), 32, shake=0.003, t=T, fstop=2.8)
def s13(t, d, T):   # lily is in
    LY.place(2.4, 16.5, 0, -0.3); talk(LY, 'lily', 'sparkle', T); j = abs(math.sin(t * 7)) * 0.4; LY.pose(aR=2.8, sR=0.3, bob=j)
    DS.place(-2.6, 14.5, 0, 0.4); DS.face('cool'); N.place(0.8, 15.5, 0, -0.5); N.face('smile')
    cam_set(cam, (4.6, 11.0, 4.6), (2.4, 16.5, 4.8), 34, shake=0.004, t=T, fstop=2.8)
def giant_tower(T, lean=0.3):
    GI.place(TOWER[0], 50, 0, math.pi); GI.pose(lean=lean, up=-0.35, aL=0.2, aR=0.25, curl=0.35); GI.open_eyes(1); GI.glow(0.25)
def noob_tower(T, **kw):
    N.place(TOWER[0], 63.6, 30.3, math.pi); N.face(kw.pop('face', 'determined')); N.pose(**kw)
def s14(t, d, T):   # rule one; noob on the water tower
    giant_tower(T, lean=lerp(0.0, 0.3, eio(t / d))); noob_tower(T, face='determined', aR=0.3)
    k = eio(t / d); cam_set(cam, lerp((-22, 74, 18), (-24, 72, 21), k), (-46, 58, 30), 24, shake=0.003, t=T)
def s15(t, d, T):   # so I gave him mine
    giant_tower(T); th = seg(t, 0.5, 1.2); noob_tower(T, face='determined', aR=lerp(1.2, 2.8, eio(seg(t, 0.2, 0.5))) - 2.4 * eout(th), lean=0.1)
    head = Vector((TOWER[0], 57.2, 35.5)); hand = Vector((TOWER[0] + 1.2, 62.6, 34.2))
    if th < 1: P_FRK.location = hand.lerp(head, eout(th)) + Vector((0, 0, math.sin(th * math.pi) * 1.5)); P_FRK.rotation_euler = (th * 8, 0, 0); P_FRK.scale = (1.4,) * 3
    else: GI.ftex.image = patch_img('freckles')
    P_FRK_T.image = patch_img('freckles'); cam_set(cam, (TOWER[0] + 8, 70, 31), (TOWER[0], 60, 33), 26, shake=0.003 + 0.02 * (1.2 < t < 1.4), t=T)
def s16(t, d, T):   # every face lets go
    GI.ftex.image = patch_img('freckles'); giant_tower(T, 0.3); GI.glow(0.25 + 1.5 * eio(seg(t, 0, 0.8))); patches_fly(eio(seg(t, 0.4, d))); noob_tower(T, face='shocked')
    k = eio(t / d); cam_set(cam, lerp((-30, 30, 22), (-31, 27, 25), k), (TOWER[0], 52, 26), 22, shake=0.006, t=T)
def s17(t, d, T):   # lily gets her face back
    k = eio(seg(t, 0, 0.45)); LY.place(-16, 118, 0, 0.43)
    if k < 1: LY.face('sparkle'); P_OLD_T.image = patch_img('lily'); P_OLD.location = lerp((-16 - 3, 118 + 6, 14), (-15.74, 117.44, 4.62), k); P_OLD.rotation_euler = (k * 6, 0, 0); P_OLD.scale = (0.95,) * 3
    if t > 0.45: talk(LY, 'lily', 'lily', T); j = abs(math.sin(t * 8)) * 0.45; LY.pose(aL=2.7, aR=2.7, sL=0.4, sR=0.4, bob=j)
    cam_set(cam, (-13.5, 112.5, 4.6), (-16, 118, 4.8), 34, shake=0.004, t=T, fstop=2.8)
def s18(t, d, T):   # everyone got their face back
    crowd(T); [TP[i].face(['kid1', 'kid2', 'kid3', 'smile', 'grin', 'happy', 'kid1', 'kid2'][i]) for i in range(8)]
    for i in range(8): TP[i].place(*TP[i].root.location[:2], 0, math.pi * 0 + 0.2 * math.sin(i)); TP[i].pose(aL=2.6, aR=2.6, sL=0.3, sR=0.3, bob=abs(math.sin(T * 7 + i)) * 0.35)
    k = eio(t / d); cam_set(cam, lerp((-14, 99, 8), (-14.5, 102, 7.5), k), (-14, 118, 5), 18, shake=0.003, t=T)
def s19(t, d, T):   # everyone except grandpa
    crowd(T, wave=False); GP.place(-34, 110, 0, 0.79); GP.face('blank'); idle(GP, T, up=0.1)
    k = eio(t / d); cam_set(cam, lerp((-30.0, 106.0, 4.6), (-30.8, 106.9, 4.7), k), (-34, 110, 4.6), 34, fstop=2.4)
def s20(t, d, T):   # his face is still on me
    N.place(-26.5, 114.5, 0, -0.7); N.face('sad'); N.pose(aR=2.4 * eio(seg(t, 0.2, 0.8)), sR=0.6, up=0.05)
    k = eio(t / d); cam_set(cam, lerp((-29.4, 111.0, 4.7), (-29.0, 111.6, 4.7), k), (-26.5, 114.5, 4.6), 44, fstop=2.4)
def s21(t, d, T):   # the face man finally has a face
    GI.ftex.image = patch_img('freckles'); patches_fly(1.0); GI.place(-30, 170, 0, math.pi * 0); GI.pose(up=0.1, aL=0.1, aR=0.15, curl=0.3); GI.glow(0.0)
    k = eio(t / d); cam_set(cam, lerp((-26, 130, 2), (-27, 134, 3), k), (-30, 170, 34), 22, shake=0.002, t=T)
def s22(t, d, T):   # "Mine."
    GI.ftex.image = patch_img('freckles'); patches_fly(1.0); GI.place(-30, 170, 0, 0); GI.pose(up=0.1, tilt=0.15 * eio(t / d))
    k = eout(t / d); cam_set(cam, lerp((-30, 140, 34), (-30, 152, 37), k), (-30, 166, 37.5), 40, shake=0.002, t=T)
def s23(t, d, T):   # he waves with my smile
    GI.ftex.image = patch_img('freckles'); patches_fly(1.0); GI.place(-30, 170, 0, 0); w = eio(seg(t, 0.2, 0.7))
    GI.pose(aR=0.2 + 2.6 * w, sR=0.3 + 0.25 * math.sin(T * 4) * w, up=0.1, tilt=0.12); N.place(-26.5, 118, 0, math.pi); N.face('worried'); idle(N, T, up=0.6)
    cam_set(cam, (-24, 110, 2.2), (-29, 165, 30), 22, shake=0.002, t=T)
def s24(t, d, T):   # walking away; final CU
    if t < d * 0.55:
        GI.ftex.image = patch_img('freckles'); patches_fly(1.0); tw = t; GI.place(-30, 175 + tw * 7, 0, math.pi * 0); ph = tw * 2.2; w = math.sin(ph)
        GI.pose(lL=-w * 0.35, lR=w * 0.35, aL=w * 0.25, aR=-w * 0.25, up=0.05); cam_set(cam, (-22, 120, 3), (-30, 190, 20), 24, shake=0.002, t=T)
    else:
        k = seg(t, d * 0.55, d); N.place(-26.5, 118, 0, 0.1); N.face('smile' if k < 0.85 else 'freckles'); idle(N, T)
        cam_set(cam, lerp((-25.8, 113.8, 4.7), (-26.2, 115.2, 4.65), eio(k)), (-26.5, 118, 4.62), lerp(44, 60, k), fstop=2.4, focus=(-26.4, 117.4, 4.6))

SHOTS = [(0.0, s01)] + [(L(i) - 0.1, f) for i, f in ((2, s02), (3, s03), (4, s04), (5, s05), (6, s06), (7, s07), (8, s08), (9, s09), (10, s10), (11, s11), (12, s12), (13, s13),
          (14, s14), (15, s15), (16, s16), (17, s17), (18, s18), (19, s19), (20, s20), (21, s21), (22, s22), (23, s23), (24, s24))]
FB = [round(s * FPS) for s, _ in SHOTS] + [round(END * FPS)]
LAST = [-1]
def apply(f):
    i = max(j for j in range(len(SHOTS)) if FB[j] <= f); T = f / FPS; s0 = FB[i] / FPS; d = (FB[i + 1] - FB[i]) / FPS
    if LAST[0] != i: park_all(); park_extra(); reset2(); LAST[0] = i
    SHOTS[i][1](T - s0, d, T)
if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'stills'
    if mode == 'stills':
        sel = [int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else range(len(SHOTS))
        for i in sel:
            f = (FB[i] + FB[i + 1]) // 2; LAST[0] = -1; render_frames(apply, [f], f'/home/claude/p8/out/st/s{i:02d}')
    else:
        a, b = int(sys.argv[2]), int(sys.argv[3]); SC.frame_start = FB[a]; SC.frame_end = FB[b] - 1; studio.APPLY[0] = apply
        SC.render.use_overwrite = False; SC.render.use_placeholder = True; SC.render.filepath = '/home/claude/p8/out/fr/g_'; bpy.ops.render.render(animation=True)
    print('DONE', flush=True)
