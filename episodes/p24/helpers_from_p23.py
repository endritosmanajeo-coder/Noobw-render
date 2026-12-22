# ---------------------------------------------------------------- helpers
FZ = 0.743                                   # dance floor surface
NS, OS_, GS, YS = 0.8, 0.85, 0.95, 0.6       # Noob kid, Noob old, Grandma, little Grandma
OLD = [False]
def yaw_to(dx, dy): return math.atan2(dx, -dy)
def head(ch): bpy.context.view_layer.update(); return ch.head.matrix_world.translation.copy()
def shoot(pos, look, lens, **kw): cam_set(cam, pos, look, lens, **kw)
def key(pos, look, e=300, col=(1.0, 0.85, 0.7)):
    KEY.location = pos; KEY.data.energy = e; KEY.data.color = col; KEY.rotation_euler = (Vector(look) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
def backdrop():
    bpy.context.view_layer.update(); cp = cam.matrix_world.translation; d = cam.matrix_world.to_quaternion() @ Vector((0, 0, -1)); d.z = 0
    if d.length < 1e-3: d = Vector((0, 1, 0))
    d.normalize(); yaw = math.atan2(-d.x, d.y)
    SKY.location = cp + d * 290 + Vector((0, 0, 55)); SKY.rotation_euler = (0, 0, yaw)
    FAR.location = cp + d * 190 + Vector((0, 0, 22)); FAR.rotation_euler = (0, 0, yaw)
def face(ch, T, eyes='happy', who=None, rest='smile', style='kid', brows='brow_neutral', extras=(), look=(0, 0), seed=0, blink=True):
    m = FK.talk_mouth(mouth(who, T), style, rest) if who else rest
    kw = dict(eyes=eyes, mouth=m, brows=brows, extras=tuple(extras), look=look, t=T)
    if blink and blinking(T, seed): kw['blink'] = True
    FK.set_face(ch, **kw)
def noob_face(T, eyes='happy', who=None, rest='smile', extras=(), look=(0, 0), brows='brow_neutral'):
    if OLD[0]: face(N, T, 'eyes_old' if eyes not in ('eyes_old_teary', 'eyes_old_smile') else eyes, who, rest if rest.startswith('mouth_old') else 'mouth_old_smile', 'kid', 'brow_old', ('wrinkles', 'moustache', 'crows_feet') + tuple(extras), look, 1, False)
    else: face(N, T, eyes, who, rest, 'kid', brows, extras, look, 1)
def gran_face(T, eyes='eyes_old_smile', who=None, rest='mouth_old_smile', extras=()):
    face(GM, T, eyes, who, rest, 'lips', None, ('wrinkles', 'cheeks') + tuple(extras), seed=2, blink=False)
def girl_face(T, eyes='lash_happy', who=None, rest='grin', extras=()):
    face(YG, T, eyes, who, rest, 'kid', None, ('freckles', 'cheeks') + tuple(extras), seed=3)
BPK = [o for o in D.objects if o.name.startswith('noobw_backpack')]
def old_noob(on):
    for o in BPK: o.hide_render = on
    OLD[0] = on; PHP.rotation_euler = (-0.38, 0.0, 0.0) if on else (0, 0, 0); PHP.location = (0, 0, 0.67) if on else (0, 0, 0.62)
def cane(ch, on=True, side='R'):
    """the W walking stick, standing on the ground with its handle in the hand"""
    if not on: CANE.location = (0, -900, 0); return
    bpy.context.view_layer.update(); hand = ch.sh[side].matrix_world @ Vector((0, 0, -1.8)); gz = ch.root.location.z; h = max(0.6, hand.z - gz)
    s_ = h / CANE_H; CANE.scale = (s_, s_, s_); CANE.location = (hand.x, hand.y, gz - CANE_MIN * s_); CANE.rotation_euler = (0, 0, ch.root.rotation_euler.z)
def cane_top():
    bpy.context.view_layer.update(); return CANE.location + Vector((0, 0, (CANE_MIN + CANE_H * 0.92) * CANE.scale.z))
def gold(center, k, T, r0=2.2, h=7.0, n=110):
    if k <= 0:
        for s in SPARK: s.location = (0, -900, 0)
        return
    for i, s in enumerate(SPARK[:n]):
        u = (i / n + T * 0.35) % 1.0; a = i * 2.39996 + T * 3.2; r = r0 * (0.4 + 0.6 * math.sin(math.pi * u)) * (0.6 + 0.4 * k)
        s.location = center + Vector((r * math.cos(a), r * math.sin(a), u * h * k)); sc = 0.6 + 0.8 * math.sin(math.pi * u); s.scale = (sc, sc, sc)
def knitter(pos, k, T, yaw=0.0):
    if k <= 0: KN.location = (0, -900, 0); return
    KN.location = pos + Vector((0.25 * wob(T, 0.5, 1), 0, 0.3 * wob(T, 0.4, 2))); s_ = 0.2 + 0.8 * eout(k); KN.scale = (s_, s_, s_); KN.rotation_euler = (0.05 * wob(T, 0.6, 3), 0.12 * math.sin(T * 1.3), yaw)
def hug(a, b, ka=1.0, kb=1.0):
    a.pose(aL=1.3 * ka, aR=1.3 * ka, sL=0.15 * ka, sR=0.15 * ka, up=-0.05, lean=0.1 * ka, tilt=0.15 * ka)
    b.pose(aL=1.45 * kb, aR=1.45 * kb, sL=0.1 * kb, sR=0.1 * kb, up=0.25 * kb, lean=0.06 * kb, tilt=-0.12 * kb)
def pair(a, sa, b, sb, cx, cy, z, yaw):
    """two characters facing each other along the yaw axis, touching chests (a at -, b at +)"""
    d = 0.5 * sa + 0.5 * sb + 0.12; fx, fy = math.sin(yaw), -math.cos(yaw)
    a.place(cx - fx * d / 2, cy - fy * d / 2, z, yaw, sa); b.place(cx + fx * d / 2, cy + fy * d / 2, z, yaw + math.pi, sb)
def skirt_swing(o, clip, t, gain=1.0):
    """follow-through on a skirt: the hem lags behind the body's lean and bounce (driver = lean + bob only, never travel)"""
    def st(tt):
        p = MC.pose_at(clip, max(0.0, tt)); e = p['body'].to_euler(); return (e.x, e.y, p['dz'])
    import bounce as BO
    r = BO.lag_rotation(st, t, freq=2.4, damping=0.32, gain=1.0)
    o.rotation_euler = (max(-0.35, min(0.35, gain * (0.8 * r[0] + 0.25 * r[2]))), max(-0.35, min(0.35, gain * 0.8 * r[1])), 0)
def mocap(ch, k, t, x, y, z, yaw, s, **kw): MC.apply(ch, CL[k], t, x, y, z, yaw, s, **kw)
def park():
    park_all(); KEY.data.energy = 0; gold(None, 0, 0); knitter(None, 0, 0); cane(None, False); old_noob(False)
    for o in BPK: o.hide_render = False
    PF.location, PF.rotation_euler, PF.scale = PF0[0].copy(), PF0[1].copy(), PF0[2].copy(); YG_SKIRT.rotation_euler = (0, 0, 0); GM_SKIRT.rotation_euler = (0, 0, 0)
    BP.location = (0, 0, 0); BP.rotation_euler = (0, 0, 0)
    for o in D.objects:
        if o.name.startswith('noobw_backpack'): o.hide_render = False
def flames(T, on=1.0):
    b_ = M['flame'].node_tree.nodes['Principled BSDF']; b_.inputs['Emission Strength'].default_value = on * 5.0 * (0.8 + 0.2 * math.sin(T * 23) * math.sin(T * 7.7))
