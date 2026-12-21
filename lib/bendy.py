# bendy.py - the new jointed body (GPT body set, version A rigid parts: elbows, knees, ankles, waist) driven by our CMU motion capture.
# Same proportions as the old Char (shoulders 3.75, elbows 2.9, hips 2.0, knees 1.0, head 4.02-5.22), plus GPT hands on the wrists.
import bpy, math
from mathutils import Vector, Quaternion, Matrix
import mocap as MC
from studio import mat, empty
BODY = '/home/claude/assets/gpt3d/bodies/Rigid/{}_rigid.glb'; HANDS = '/home/claude/assets/gpt3d/hands/hand_{}_{}.glb'

def _import(path):
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=path); return [o for o in bpy.data.objects if o not in before]

class Bendy:
    def __init__(s, name, kind='kid', skin='#f5cd30', shirt='#0d69ac', pants='#4b974b', shoes='#2b2b30', hands='open', head_mat=None):
        objs = _import(BODY.format(kind)); s.name = name; s.o = {}
        for o in objs:
            base = o.name.split('.0')[0] if o.name[-4:-3] == '.' and o.name[-3:].isdigit() else o.name
            s.o[base] = o; o.name = f'{name}_{base}'
        cols = {'skin': mat(skin, 0.42), 'shirt': mat(shirt, 0.6, 0.2), 'pants': mat(pants, 0.62, 0.2), 'shoes': mat(shoes, 0.5)}
        for o in objs:
            if o.type == 'MESH':
                for sl in o.material_slots:
                    n = (sl.material.name if sl.material else 'skin').split('.')[0].lower(); sl.link = 'OBJECT'; sl.material = cols.get(n, cols['skin'])
        if head_mat is not None: s.o['head'].material_slots[0].material = head_mat
        from studio import add_ink
        for o in objs:
            if o.type == 'MESH' and not o.name.split('_', 1)[1].startswith('cap'): add_ink(o)
        s.root = s.o['root']; s.hand = {}
        for side, tag in (('L', 'left'), ('R', 'right')):
            if hands:
                hs = _import(HANDS.format(tag, hands)); top = [h for h in hs if h.parent is None or h.parent not in hs]
                for h in hs:
                    if h.type == 'MESH':
                        for sl in h.material_slots: sl.link = 'OBJECT'; sl.material = cols['skin']
                for h in hs:
                    if h.type == 'MESH': add_ink(h)
                for h in top: h.parent = s.o[f'hand.{side}']; h.location = (0, 0, 0); h.rotation_euler = (0, 0, math.pi / 2 * (1 if side == 'L' else -1))
                s.hand[side] = top
        s.rest = {k: (o.location.copy(), o.rotation_quaternion.copy() if o.rotation_mode == 'QUATERNION' else o.rotation_euler.to_quaternion()) for k, o in s.o.items()}
        for o in s.o.values(): o.rotation_mode = 'QUATERNION'
    def place(s, x, y, z, yaw, scale=1.0):
        s.root.location = (x, y, z); s.root.rotation_mode = 'XYZ'; s.root.rotation_euler = (0, 0, yaw); s.root.scale = (scale,) * 3
    def rot(s, k, q): s.o[k].rotation_quaternion = s.rest[k][1] @ q

def _two_bone(Cinv, a, b, c, rest=(0, 0, -1)):
    """upper segment a->b and lower segment b->c, as (upper rotation, lower LOCAL rotation) in the parent space Cinv"""
    du = (Cinv @ (b - a)).normalized(); dl = (Cinv @ (c - b)).normalized()
    qu = Vector(rest).rotation_difference(du); ql_world = Vector(rest).rotation_difference(dl)
    return qu, qu.inverted() @ ql_world

def apply(B, clip, t, x, y, z, yaw, scale, loop=True, travel=True, absolute=False):
    """drive the jointed body with the same root motion as mocap.apply, plus real elbows and knees from the BVH"""
    p = MC.pose_at(clip, t, loop); P = clip.P
    W = ((-0.083, 0.1), (-0.042, 0.2), (0.0, 0.4), (0.042, 0.2), (0.083, 0.1))     # 5-tap smoothing over ~0.17 s: removes capture jitter
    G = lambda arr: sum((clip.get(arr, t + o, loop) * w for o, w in W), Vector())
    g = lambda *ks: next(P[k] for k in ks if k in P)
    hip, neck = G(clip.hips), G(clip.neck)
    sh = {'R': G(clip.sh['L']), 'L': G(clip.sh['R'])}; el = {'R': G(g('LeftForeArm')), 'L': G(g('RightForeArm'))}; wr = {'R': G(clip.wr['L']), 'L': G(clip.wr['R'])}
    up = {'R': G(clip.up['L']), 'L': G(clip.up['R'])}; kn = {'R': G(g('LeftLeg')), 'L': G(g('RightLeg'))}; an = {'R': G(clip.an['L']), 'L': G(clip.an['R'])}
    chest = MC._frame_from(sh['R'] - sh['L'], neck - hip); Cinv = chest.transposed()
    if absolute:
        dp = Matrix.Rotation(yaw, 3, 'Z') @ p['abs_pos'] * scale; ry = yaw + p['abs_yaw']
    else:
        dp = Matrix.Rotation(yaw, 3, 'Z') @ p['dpos'] * scale if travel else Vector(); ry = yaw + (p['dyaw'] if travel else 0)
    B.place(x + dp.x, y + dp.y, z, ry, scale)
    B.rot('belly', p['body']); B.rot('chest', Quaternion())
    for s_ in ('L', 'R'):
        qu, ql = _two_bone(Cinv, sh[s_], el[s_], wr[s_]); B.rot(f'upperarm.{s_}', qu); B.rot(f'forearm.{s_}', ql)
        tu, tl = _two_bone(Cinv, up[s_], kn[s_], an[s_]); B.rot(f'thigh.{s_}', tu); B.rot(f'shin.{s_}', tl); B.rot(f'foot.{s_}', (tu @ tl).inverted())
    B.rot('neck', p['neck']); B.rot('head', Quaternion())
    # feet on the ground: lift/lower the body so the lower ankle sits at its rest height
    bpy.context.view_layer.update(); B.o['belly'].location = B.rest['belly'][0]; bpy.context.view_layer.update()
    lowest = min((B.o[f'foot.{s_}'].matrix_world.translation.z for s_ in 'LR')); want = z + 0.25 * scale
    B.o['belly'].location.z += (want - lowest) / scale
    return p

# ---------------------------------------------------------------- version B: one smooth skinned mesh with an 18-bone armature
SKIN = '/home/claude/assets/gpt3d/bodies/Skinned/{}_skinned.glb'
ORDER = ['root', 'hips', 'spine', 'chest', 'neck', 'head', 'upperarm.L', 'forearm.L', 'hand.L', 'upperarm.R', 'forearm.R', 'hand.R',
         'thigh.L', 'shin.L', 'foot.L', 'thigh.R', 'shin.R', 'foot.R']
class BendySkin:
    def __init__(s, name, kind='kid', skin='#f5cd30', shirt='#0d69ac', pants='#4b974b', shoes='#2b2b30'):
        before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=SKIN.format(kind), disable_bone_shape=True); objs = [o for o in bpy.data.objects if o not in before]
        s.arm = [o for o in objs if o.type == 'ARMATURE'][0]; s.mesh = [o for o in objs if o.type == 'MESH'][0]; s.arm.name = name + '_rig'; s.mesh.name = name + '_body'
        cols = {'skin': mat(skin, 0.42), 'shirt': mat(shirt, 0.6, 0.2), 'pants': mat(pants, 0.62, 0.2), 'shoes': mat(shoes, 0.5)}
        dn = [m.name.split('.')[0].lower() for m in s.mesh.data.materials]; idx = {k: dn.index(k) for k in cols}
        for k, i in idx.items(): s.mesh.data.materials[i] = cols[k]
        for p_ in s.mesh.data.polygons:                  # the delivered skinned mesh had its colour zones shifted: re-assign by body zone
            c = p_.center
            if abs(c.x) > 1.0 or c.z > 4.0: continue           # arms and head keep their own material
            p_.material_index = idx['shoes'] if c.z < 0.26 else idx['pants'] if c.z < 2.0 else idx['shirt']
        from studio import add_ink
        add_ink(s.mesh)
        s.root = s.arm; s.rest = {b.name: b.matrix_local.copy() for b in s.arm.data.bones}
        for pb in s.arm.pose.bones: pb.rotation_mode = 'QUATERNION'
    def place(s, x, y, z, yaw, scale=1.0):
        s.arm.location = (x, y, z); s.arm.rotation_mode = 'XYZ'; s.arm.rotation_euler = (0, 0, yaw); s.arm.scale = (scale,) * 3
    def attach(s, ob, bone, world_rest):
        """parent an object to a bone so it sits at world_rest (armature space, rest pose)"""
        for pb in s.arm.pose.bones: pb.matrix_basis = Matrix()
        bpy.context.view_layer.update(); ob.parent = s.arm; ob.parent_type = 'BONE'; ob.parent_bone = bone; bpy.context.view_layer.update()
        ob.matrix_world = s.arm.matrix_world @ world_rest
    def pose(s, R, lift=0.0):
        """R: bone name -> rotation (armature space, relative to rest)"""
        pbs = s.arm.pose.bones
        for n in ORDER:
            pb = pbs[n]; bpy.context.view_layer.update(); head = pb.matrix.translation.copy()
            if n in ('root',): head = head + Vector((0, 0, lift))
            rot = R.get(n, Quaternion()).to_matrix().to_4x4() @ s.rest[n].to_3x3().to_4x4()
            pb.matrix = Matrix.Translation(head) @ rot
        bpy.context.view_layer.update()

def apply_skin(B, clip, t, x, y, z, yaw, scale, loop=True, travel=True, absolute=False):
    p = MC.pose_at(clip, t, loop); P = clip.P
    W = ((-0.083, 0.1), (-0.042, 0.2), (0.0, 0.4), (0.042, 0.2), (0.083, 0.1))
    G = lambda arr: sum((clip.get(arr, t + o, loop) * w for o, w in W), Vector()); g = lambda *ks: next(P[k] for k in ks if k in P)
    hip, neck = G(clip.hips), G(clip.neck)
    sh = {'R': G(clip.sh['L']), 'L': G(clip.sh['R'])}; el = {'R': G(g('LeftForeArm')), 'L': G(g('RightForeArm'))}; wr = {'R': G(clip.wr['L']), 'L': G(clip.wr['R'])}
    up = {'R': G(clip.up['L']), 'L': G(clip.up['R'])}; kn = {'R': G(g('LeftLeg')), 'L': G(g('RightLeg'))}; an = {'R': G(clip.an['L']), 'L': G(clip.an['R'])}
    chest = MC._frame_from(sh['R'] - sh['L'], neck - hip); Cinv = chest.transposed()
    if absolute: dp = Matrix.Rotation(yaw, 3, 'Z') @ p['abs_pos'] * scale; ry = yaw + p['abs_yaw']
    else: dp = Matrix.Rotation(yaw, 3, 'Z') @ p['dpos'] * scale if travel else Vector(); ry = yaw + (p['dyaw'] if travel else 0)
    B.place(x + dp.x, y + dp.y, z, ry, scale); qb = p['body']; R = {'hips': qb, 'spine': qb, 'chest': qb, 'neck': qb @ p['neck'], 'head': qb @ p['neck']}
    for s_ in ('L', 'R'):
        qu, ql = _two_bone(Cinv, sh[s_], el[s_], wr[s_]); R[f'upperarm.{s_}'] = qb @ qu; R[f'forearm.{s_}'] = R[f'hand.{s_}'] = qb @ qu @ ql
        tu, tl = _two_bone(Cinv, up[s_], kn[s_], an[s_]); R[f'thigh.{s_}'] = qb @ tu; R[f'shin.{s_}'] = qb @ tu @ tl; R[f'foot.{s_}'] = qb @ tu @ tl
    B.pose(R)
    low = min((B.arm.matrix_world @ B.arm.pose.bones[f'foot.{s_}'].matrix.translation).z for s_ in 'LR'); B.pose(R, lift=((z + 0.25 * scale) - low) / scale)
    return p

# ---------------------------------------------------------------- make ANY existing Char bendy (the standard since 21 Dec): GPT rigid limb parts
# (upper arm / forearm / thigh / shin / foot + rounded joint caps) replace the stiff arm and leg boxes; the Char keeps its torso, head, face,
# hair, clothes and every API (place, pose, walk, run). New pose keys: eL/eR elbow bend, kL/kR knee bend (radians, positive = natural bend).
def bendify(ch, kind='kid', shoes='#2b2b30'):
    import studio
    nm = ch.name; arm_m = [o for o in bpy.data.objects if o.name == f'{nm}_armL'][0].material_slots[0].material
    leg_m = [o for o in bpy.data.objects if o.name == f'{nm}_legL'][0].material_slots[0].material; sh_m = mat(shoes, 0.5)
    objs = _import(BODY.format(kind)); O = {}
    for o in objs:
        base = o.name.split('.0')[0] if o.name[-4:-3] == '.' and o.name[-3:].isdigit() else o.name
        O[base] = o
    ch.el, ch.kn, ch.an = {}, {}, {}
    for s_ in ('L', 'R'):
        ch.el[s_] = empty(f'{nm}_el{s_}', (0, 0, -0.85), ch.sh[s_]); ch.kn[s_] = empty(f'{nm}_kn{s_}', (0, 0, -1.0), ch.hip[s_]); ch.an[s_] = empty(f'{nm}_an{s_}', (0, 0, -0.75), ch.kn[s_])
        for part_, par, m_ in ((f'upperarm.{s_}', ch.sh[s_], arm_m), (f'cap_upperarm.{s_}', ch.sh[s_], arm_m), (f'forearm.{s_}', ch.el[s_], arm_m), (f'cap_forearm.{s_}', ch.el[s_], arm_m),
                               (f'thigh.{s_}', ch.hip[s_], leg_m), (f'cap_thigh.{s_}', ch.hip[s_], leg_m), (f'shin.{s_}', ch.kn[s_], leg_m), (f'cap_shin.{s_}', ch.kn[s_], leg_m),
                               (f'foot.{s_}', ch.an[s_], sh_m), (f'cap_foot.{s_}', ch.an[s_], sh_m)):
            o = O[part_]; o.parent = par; o.location = (0, 0, 0); o.rotation_mode = 'XYZ'; o.rotation_euler = (0, 0, 0); o.scale = (1, 1, 1); o.name = f'{nm}_{part_}'
            for sl in o.material_slots: sl.link = 'OBJECT'; sl.material = m_
            if studio.INK_ON[0] and not part_.startswith('cap'): studio.add_ink(o)
    for k, o in O.items():
        if not o.name.startswith(nm + '_'): bpy.data.objects.remove(o, do_unlink=True)      # torso, head, neck, chest cap, sockets: the Char keeps its own
    for o in list(bpy.data.objects):
        if o.name in (f'{nm}_armL', f'{nm}_armR', f'{nm}_legL', f'{nm}_legR'): bpy.data.objects.remove(o, do_unlink=True)
    ch.bendy = True; return ch

def _pose_bendy(s, eL=None, eR=None, kL=None, kR=None, **kw):
    _POSE0(s, **kw)
    if getattr(s, 'bendy', False):
        e0 = 0.12                                                     # a soft natural elbow even at rest
        s.el['L'].rotation_euler = (-(e0 if eL is None else eL), 0, 0); s.el['R'].rotation_euler = (-(e0 if eR is None else eR), 0, 0)
        kl = 0.0 if kL is None else kL; kr = 0.0 if kR is None else kR
        s.kn['L'].rotation_euler = (kl, 0, 0); s.kn['R'].rotation_euler = (kr, 0, 0)
        lL = kw.get('lL', 0.0); lR = kw.get('lR', 0.0); lean = kw.get('lean', 0.0)
        s.an['L'].rotation_euler = (lL - kl - lean, 0, 0); s.an['R'].rotation_euler = (lR - kr - lean, 0, 0)       # feet stay flat
def _walk_bendy(s, phase, amp=0.55, arms=0.85, lean=0.03, bob=0.1, **kw):
    w = math.sin(phase)
    if getattr(s, 'bendy', False):
        kw.setdefault('kL', 0.9 * amp * max(0.0, math.sin(phase + 1.2))); kw.setdefault('kR', 0.9 * amp * max(0.0, math.sin(phase + 1.2 + math.pi)))
        kw.setdefault('eL', 0.35 + 0.25 * max(0.0, -w)); kw.setdefault('eR', 0.35 + 0.25 * max(0.0, w))
    s.pose(aL=-w * amp * arms, aR=w * amp * arms, lL=w * amp, lR=-w * amp, lean=lean, bob=abs(math.cos(phase)) * bob, **kw)

def apply_char(ch, clip, t, x, y, z, yaw, scale, blend=1.0, loop=True, travel=True, legs=True, arms=True, head=True, absolute=False):
    """mocap on a bendified Char: real elbows and knees, smoothed, feet kept on the ground"""
    if not getattr(ch, 'bendy', False): return _MC_APPLY0(ch, clip, t, x, y, z, yaw, scale, blend, loop, travel, legs, arms, head, absolute)
    p = _MC_APPLY0(ch, clip, t, x, y, z, yaw, scale, blend, loop, travel, legs=False, arms=False, head=head, absolute=absolute)
    P = clip.P; W = ((-0.083, 0.1), (-0.042, 0.2), (0.0, 0.4), (0.042, 0.2), (0.083, 0.1))
    G = lambda arr: sum((clip.get(arr, t + o, loop) * w for o, w in W), Vector()); g = lambda *ks: next(P[k] for k in ks if k in P)
    hip, neck = G(clip.hips), G(clip.neck)
    sh = {'R': G(clip.sh['L']), 'L': G(clip.sh['R'])}; el = {'R': G(g('LeftForeArm')), 'L': G(g('RightForeArm'))}; wr = {'R': G(clip.wr['L']), 'L': G(clip.wr['R'])}
    up = {'R': G(clip.up['L']), 'L': G(clip.up['R'])}; kn = {'R': G(g('LeftLeg')), 'L': G(g('RightLeg'))}; an = {'R': G(clip.an['L']), 'L': G(clip.an['R'])}
    Cinv = MC._frame_from(sh['R'] - sh['L'], neck - hip).transposed(); Q = Quaternion(); sl = lambda q: Q.slerp(q, blend).to_euler()
    for s_ in ('L', 'R'):
        if arms: qu, ql = _two_bone(Cinv, sh[s_], el[s_], wr[s_]); ch.sh[s_].rotation_euler = sl(qu); ch.el[s_].rotation_euler = sl(ql)
        if legs:
            tu, tl = _two_bone(Cinv, up[s_], kn[s_], an[s_]); ch.hip[s_].rotation_euler = sl(tu); ch.kn[s_].rotation_euler = sl(tl); ch.an[s_].rotation_euler = sl((tu @ tl).inverted())
    if legs:                                                              # ground the lower foot
        ch.body.location.z = 2.0; bpy.context.view_layer.update()
        low = min(ch.an[s_].matrix_world.translation.z for s_ in 'LR'); ch.body.location.z += ((z + 0.25 * scale) - low) / scale
    return p

import studio as _st
_POSE0 = _st.Char.pose
if not getattr(_st.Char, '_bendy_patched', False):
    _st.Char.pose = _pose_bendy; _st.Char.walk = _walk_bendy; _st.Char._bendy_patched = True
    _MC_APPLY0 = MC.apply; MC.apply = apply_char
