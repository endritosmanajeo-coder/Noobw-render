# mocap.py — real motion capture (CMU Graphics Lab database, BVH conversions by B. Hahne/cgspeed; free for all uses) retargeted
# onto our blocky R6-style rig (2026-12-20). Rigid limbs, so each limb points from its joint to its END (shoulder->wrist, hip->ankle):
# that is how blocky characters read naturally (hands to the face when crying, arms up when cheering).
#   clip = Clip('/home/claude/assets/mocap/79_72.bvh')       # crying
#   apply(ch, clip, t, x, y, z, yaw, scale, blend=1.0)        # sets root, body, shoulders, hips, neck for time t (seconds)
# Library (see /home/claude/assets/mocap/INDEX.txt): 79_69 very happy, 79_70 laughing, 79_71 sad, 79_72 crying, 79_73 scared,
# 80_45/80_46 crying, 82_10 sad walk, 91_13 sad walk, 91_14 depressed walk, 91_32 scared walk, 104_11 happy walk, 104_12 excited walk,
# 137_30..33 old man (coffee mug, pick up, wait, walk), 142_07 elderly man, 142_01 childish, 142_05 depressed, 142_08 happy, 142_09 joy,
# 142_15 sad, 142_16/17 scared, 22_03+23_03 A sits face in hands / B kneels and comforts, 22_10+23_10 A shelters a younger child,
# 22_08+23_08 hold hands swing arms walk, 22_04+23_04 hand on shoulder, 13_14 laugh, 141_16 wave hello, 111_02 bow, 120_15 surprised,
# 17_01 angry walk, 56_02 vignettes (yawn, stretch...), 07_01 walk, 09_01 run, 16_08 run + sudden stop, 02_06 bend over, pick up, 13_06 sit.
import math, re, numpy as np
import bpy  # noqa: F401  (provides mathutils)
from mathutils import Vector, Quaternion, Matrix

def _rot(axis, ang):
    c, s = np.cos(ang), np.sin(ang); n = len(ang); R = np.zeros((n, 3, 3)); R[:, 0, 0] = R[:, 1, 1] = R[:, 2, 2] = 1
    i, j = {'X': (1, 2), 'Y': (2, 0), 'Z': (0, 1)}[axis]
    R[:, i, i] = c; R[:, j, j] = c; R[:, i, j] = -s; R[:, j, i] = s; return R

class Clip:
    _cache = {}
    def __new__(cls, path):
        if path not in cls._cache: o = super().__new__(cls); o._load(path); cls._cache[path] = o
        return cls._cache[path]
    def __init__(self, path): pass
    def _load(self, path):
        txt = open(path).read(); head, motion = txt.split('MOTION'); toks = head.split()
        names, parents, offsets, chans = [], [], [], []; stack = []; i = 0
        while i < len(toks):
            t = toks[i]
            if t in ('ROOT', 'JOINT'):
                names.append(toks[i + 1]); parents.append(stack[-1] if stack else -1); stack.append(len(names) - 1); i += 2; continue
            if t == 'End':
                names.append(names[stack[-1]] + '_end'); parents.append(stack[-1]); stack.append(len(names) - 1); chans.append([]); i += 2; continue
            if t == 'OFFSET': offsets.append([float(toks[i + 1]), float(toks[i + 2]), float(toks[i + 3])]); i += 4; continue
            if t == 'CHANNELS':
                n = int(toks[i + 1]); chans.append(toks[i + 2:i + 2 + n]) if len(chans) < len(names) else None; i += 2 + n; continue
            if t == '}': stack.pop()
            i += 1
        while len(chans) < len(names): chans.append([])
        ml = motion.strip().split('\n'); nf = int(ml[0].split()[1]); self.dt = float(ml[1].split()[2])
        data = np.array([[float(v) for v in l.split()] for l in ml[2:2 + nf]]); self.nf = len(data)
        J = len(names); R = np.zeros((J, self.nf, 3, 3)); P = np.zeros((J, self.nf, 3)); col = 0
        for j in range(J):
            loc = np.zeros((self.nf, 3)); rl = np.tile(np.eye(3), (self.nf, 1, 1)); off = np.array(offsets[j])
            for c in chans[j]:
                v = data[:, col]; col += 1
                if c.endswith('position'): loc[:, 'XYZ'.index(c[0])] = v
                else: rl = rl @ _rot(c[0], np.radians(v))
            p = parents[j]
            if p < 0: R[j] = rl; P[j] = loc + off
            else: R[j] = R[p] @ rl; P[j] = P[p] + np.einsum('fij,fj->fi', R[p], off[None, :] + loc)
        conv = lambda v: np.stack([v[..., 0], -v[..., 2], v[..., 1]], -1)          # BVH Y-up -> Blender Z-up (right-handed)
        self.P = {n: conv(P[k]) for k, n in enumerate(names)}
        g = lambda *ks: next(self.P[k] for k in ks if k in self.P)
        self.hips = g('Hips'); self.sh = {'L': g('LeftArm'), 'R': g('RightArm')}; self.wr = {'L': g('LeftHand'), 'R': g('RightHand')}
        self.up = {'L': g('LeftUpLeg'), 'R': g('RightUpLeg')}; self.an = {'L': g('LeftFoot'), 'R': g('RightFoot')}
        self.neck = g('Neck1', 'Neck'); self.head = g('Head_end', 'Head'); self.dur = self.nf * self.dt
        self.h0 = float(np.median(self.hips[:min(30, self.nf), 2] - np.minimum(self.an['L'][:min(30, self.nf), 2], self.an['R'][:min(30, self.nf), 2])))
    def frame(self, t, loop=True):
        f = t / self.dt
        if loop: f = f % (self.nf - 1)
        f = min(max(f, 0), self.nf - 1.001); i = int(f); return i, f - i
    def get(self, arr, t, loop=True):
        i, a = self.frame(t, loop); return Vector(arr[i] * (1 - a) + arr[min(i + 1, self.nf - 1)] * a)

def _frame_from(xv, up):
    z = up.normalized(); x = (xv - z * xv.dot(z)).normalized(); y = z.cross(x); return Matrix((x, y, z)).transposed()
def _yaw(M): x = M.col[0]; return math.atan2(x.y, x.x)

def pose_at(clip, t, loop=True):
    """returns joint rotations in OUR rig's spaces + root motion, relative to the clip's first frame"""
    G = lambda a: clip.get(a, t, loop); hip = G(clip.hips); neck = G(clip.neck); head = G(clip.head)
    # mocap LEFT side sits at our +X (our 'R' empty) when the character faces -Y
    # our 'R' empty sits at +X; with the character facing -Y that is the performer's LEFT side (left = up x forward)
    shR, shL = G(clip.sh['L']), G(clip.sh['R']); wrR, wrL = G(clip.wr['L']), G(clip.wr['R'])
    upR, upL = G(clip.up['L']), G(clip.up['R']); anR, anL = G(clip.an['L']), G(clip.an['R'])
    chest = _frame_from(shR - shL, neck - hip); pelvis = _frame_from(upR - upL, neck - hip)
    p0 = _frame_from(Vector(clip.up['L'][0]) - Vector(clip.up['R'][0]), Vector(clip.neck[0]) - Vector(clip.hips[0])); y0 = _yaw(p0)
    dyaw = _yaw(pelvis) - y0; dyaw = (dyaw + math.pi) % (2 * math.pi) - math.pi
    Ry = Matrix.Rotation(y0 + dyaw, 3, 'Z'); body = (Ry.transposed() @ chest).to_quaternion()
    Cinv = chest.transposed(); s = 2.0 / max(1e-6, clip.h0)
    q = lambda d, rest: Vector(rest).rotation_difference(d)
    def arm(d, side):                                   # side -1 = our L (at -X), +1 = our R (at +X)
        d = (Cinv @ d).normalized(); fwd = max(0.0, -d.y); lim = 0.12 + 0.9 * fwd
        if -side * d.x > lim: d.x = -side * lim; d = d.normalized()
        return d
    legd = lambda d: (Cinv @ d).normalized()
    dL, dR = legd(anL - upL), legd(anR - upR)
    out = dict(body=body, armL=q(arm(wrL - shL, -1), (0, 0, -1)), armR=q(arm(wrR - shR, 1), (0, 0, -1)), legL=q(dL, (0, 0, -1)), legR=q(dR, (0, 0, -1)),
               neck=q((Cinv @ (head - neck)).normalized(), (0, 0, 1)), dyaw=dyaw)
    # rigid legs: put the body at the height where the lower foot just touches the ground (+ the performer's own jump height)
    upW = Vector(chest.col[2]); cL = max(0.0, -(chest @ dL).z); cR = max(0.0, -(chest @ dR).z)
    a0 = min(Vector(clip.an['L'][0]).z, Vector(clip.an['R'][0]).z); lift = max(0.0, (min(anL.z, anR.z) - a0) * s)
    out['dz'] = 2.0 * max(cL, cR) - 2.0 + lift
    d = hip - Vector(clip.hips[0]); d.z = 0; out['dpos'] = Matrix.Rotation(-y0, 3, 'Z') @ d * s
    out['abs_pos'] = Vector((hip.x, hip.y, 0)) * s; out['abs_yaw'] = y0 + dyaw
    return out

def _slerp(q, k): return Quaternion().slerp(q, k)
def apply(ch, clip, t, x, y, z, yaw, scale, blend=1.0, loop=True, travel=True, legs=True, arms=True, head=True, absolute=False):
    p = pose_at(clip, t, loop); k = blend
    if absolute:                                         # shared capture space (two-person clips): real positions and facing
        dp = Matrix.Rotation(yaw, 3, 'Z') @ p['abs_pos'] * scale; ry = yaw + p['abs_yaw']
    else:
        dp = Matrix.Rotation(yaw, 3, 'Z') @ p['dpos'] * scale if travel else Vector(); ry = yaw + (p['dyaw'] if travel else 0)
    ch.root.location = (x + dp.x, y + dp.y, z); ch.root.rotation_euler = (0, 0, ry); ch.root.scale = (scale,) * 3
    ch.body.location = (0, 0, 2 + k * p['dz']); ch.body.rotation_euler = _slerp(p['body'], k).to_euler()
    if arms: ch.sh['L'].rotation_euler = _slerp(p['armL'], k).to_euler(); ch.sh['R'].rotation_euler = _slerp(p['armR'], k).to_euler()
    if legs: ch.hip['L'].rotation_euler = _slerp(p['legL'], k).to_euler(); ch.hip['R'].rotation_euler = _slerp(p['legR'], k).to_euler()
    if head: ch.neck.rotation_euler = _slerp(p['neck'], k).to_euler()
    return p
