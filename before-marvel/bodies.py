# bodies.py - real human bodies (MakeHuman, CC0) for the living comic: B = Body('male', muscle=1.0); V = B.pose(dirs, ...); costume by region
import sys, math; sys.path[:0] = ['/home/claude/p44']; sys.path.append('/home/claude/noobw-render/blender')
import numpy as np, human as HU, bpy
from ink import *
HU.FILES.update(male='caucasian-male-young', oldman='caucasian-male-old', muscle='universal-male-young-maxmuscle-averageweight', heavy='universal-male-young-maxmuscle-maxweight', lean='universal-male-young-maxmuscle-minweight', female='caucasian-female-young', fmuscle='universal-female-young-maxmuscle-averageweight', flean='universal-female-young-averagemuscle-minweight', ideal='male-young-maxmuscle-averageweight-idealproportions', tall='male-young-maxmuscle-averageweight-maxheight')
for n in ('eyebrows-left-down', 'eyebrows-right-down', 'eyebrows-left-inner-up', 'eyebrows-right-inner-up', 'eye-left-closure', 'eye-right-closure', 'eye-left-slit', 'eye-right-slit', 'eye-left-opened-up', 'eye-right-opened-up', 'mouth-open', 'mouth-corner-puller', 'mouth-retraction', 'mouth-depression', 'mouth-elevation', 'mouth-parling', 'nose-left-elevation', 'nose-right-elevation', 'neck-platysma'): HU.FILES[n.replace('-', '_')] = 'expression_units_caucasian_' + n
T2 = {}
for n in ('upperarm-muscle-incr', 'upperarm-shoulder-muscle-incr', 'lowerarm-muscle-incr', 'upperleg-muscle-incr', 'lowerleg-muscle-incr', 'upperleg-fat-decr', 'lowerleg-fat-decr', 'hand-scale-incr', 'hand-fingers-diameter-incr'): T2[n[:-5].replace('-', '_')] = ['l-' + n, 'r-' + n]
for n in ('torso-muscle-dorsi-incr', 'torso-muscle-pectoral-incr', 'torso-vshape-incr', 'torso-scale-horiz-incr', 'torso-scale-depth-incr', 'stomach-tone-incr', 'hip-scale-horiz-decr', 'hip-scale-depth-decr', 'neck-scale-horiz-incr', 'neck-scale-depth-incr', 'neck-back-scale-depth-incr', 'chin-width-incr', 'chin-prominent-incr', 'chin-jaw-drop-incr', 'chin-bones-incr', 'head-square', 'head-rectangular', 'eyebrows-trans-down', 'eyebrows-trans-forward', 'forehead-trans-forward', 'buttocks-volume-decr', 'nose-hump-incr', 'nose-scale-vert-incr', 'mouth-scale-horiz-incr'): T2[n.replace('-incr', '').replace('-decr', '_less').replace('-', '_')] = [n]
T2['cheek_bones'] = ['l-cheek-bones-incr', 'r-cheek-bones-incr']
for k_, l_ in T2.items():
    for i_, n_ in enumerate(l_): HU.FILES[k_ + (str(i_) if len(l_) > 1 else '')] = n_
def shape(**k):
    """names of details -> names of files (both sides)"""
    o = {}
    for n, w in k.items():
        if n in T2 and len(T2[n]) > 1:
            for i in range(len(T2[n])): o[n + str(i)] = w
        else: o[n] = w
    return o
HERO = dict(male=1, muscle=1, ideal=1, upperarm_muscle=1.5, upperarm_shoulder_muscle=1.5, lowerarm_muscle=1.4, upperleg_muscle=1.2, lowerleg_muscle=1.2, torso_muscle_dorsi=1.3, torso_muscle_pectoral=1.5, torso_vshape=.9, torso_scale_horiz=.7, stomach_tone=1.6, hip_scale_horiz_less=.8, neck_scale_horiz=1.0, neck_scale_depth=.6, chin_width=.7, chin_bones=.5, head_square=.5, hand_scale=.5)
def nrm(v): v = np.asarray(v, float); return v / (np.linalg.norm(v) + 1e-12)
def swing(a, b):
    """smallest rotation that turns direction a into direction b"""
    a, b = nrm(a), nrm(b); v = np.cross(a, b); c = float(a @ b)
    if c < -.9999: q = nrm(np.cross(a, (1, 0, 0)) if abs(a[0]) < .9 else np.cross(a, (0, 1, 0))); return 2 * np.outer(q, q) - np.eye(3)
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c)
def turn(ax, deg): ax = nrm(ax); a = math.radians(deg); K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K
class Body:
    def __init__(s, **k):
        s.M = HU.Human(**shape(**k)); s.R = HU.Rig(s.M); s.V0 = s.M.v; s.f = s.M.faces('body'); s.u, s.F = HU.compact(s.V0, s.f); s.W = s.R.W[s.u]; s.n = s.R.names; s.rest = s.V0[s.u]; s.height = s.rest[:, 2].max() - s.rest[:, 2].min(); s.eye = [np.unique(s.M.f[s.M.g == g]) for g in ('helper-l-eye', 'helper-r-eye')]
        s.d0 = {b: nrm(s.R.t[i] - s.R.h[i]) for i, b in enumerate(s.n)}
        s.ax = {}
        for q in 'LR':
            a, b = s.R.h[s.R.i[f'finger2-1.{q}']], s.R.h[s.R.i[f'finger5-1.{q}']]; s.ax[q] = nrm(b - a); f_ = nrm(s.R.t[s.R.i[f'finger3-3.{q}']] - s.R.h[s.R.i[f'finger3-1.{q}']]); w_ = s.R.h[s.R.i[f'wrist.{q}']]; p_ = np.cross(f_, s.ax[q]); p_ = p_ if p_[2] < 0 else -p_                 # palms look down when the body rests
            s.pal0 = getattr(s, 'pal0', {}); s.pal0[q] = nrm(p_); s.cs = getattr(s, 'cs', {}); s.cs[q] = 1.0 if (turn(s.ax[q], 60) @ f_) @ p_ > 0 else -1.0
    def w(s, *pre): """how much each point belongs to bones whose names start like this"""; i = [j for j, b in enumerate(s.n) if b.startswith(pre)]; return s.W[:, i].sum(1)
    def pose(s, dirs=None, rot=None, curl=(20, 20), thumb=(20, 20), move=(0, 0, 0), root=None, spread=(0, 0), wide=None, head=1.0):
        """dirs {bone: world direction}, rot {bone: extra local 3x3 matrix or degrees}, curl = how closed the left and right hand are (0 flat, 90 fist)"""
        dirs = dirs or {}; rot = rot or {}; P = {}; Rw = {}
        for i, b in enumerate(s.n):
            p = s.R.par[i]; Rp = np.eye(3) if p < 0 else Rw[s.n[p]]; L = np.eye(3)
            if p < 0 and root is not None: L = np.asarray(root, float)
            if b in rot: r = rot[b]; L = r if isinstance(r, np.ndarray) else HU.rot(*r)
            if b in dirs: d = dirs[b]; T = swing(Rp @ L @ s.d0[b], d); L = Rp.T @ T @ Rp @ L
            elif b.startswith('finger'):
                q = b[-1]; sd = 0 if q == 'L' else 1; k = int(b[6]); j = int(b[8])
                if k == 1:                                                                         # the thumb goes over the closed fingers
                    fw, pl, ac = s.d0[f'finger3-1.{q}'], s.pal0[q], s.ax[q]; v = {1: fw * .80 + pl * .42 - ac * .42, 2: fw * .72 + pl * .62 + ac * .30, 3: fw * .22 + pl * .30 + ac * .95}[j]; u_ = min(1.0, thumb[sd] / 60); v = nrm(s.d0[b]) * (1 - u_) + nrm(v) * u_; L = Rp.T @ Rw[f'wrist.{q}'] @ swing(s.d0[b], v)
                else: L = turn(s.ax[q], s.cs[q] * curl[sd] * ((.95 if j == 1 else 1.0 if j == 2 else (.60 if k != 2 else .22)) * (.92 if k == 2 else 1.0))); L = (turn(np.cross(s.ax[q], s.d0[b]), spread[sd] * (3.5 - k) / 1.5) @ L) if j == 1 and spread[sd] else L
            P[b] = L; Rw[b] = Rp @ L
        st = None
        if head != 1.0:
            st = {n: (head, head) for n in s.kids('head')}
        s.X = s.R.pose(P, stretch=st, move=move); s.J = s.R.J; s.Rw = s.R.Rw; return s.X[s.u]
    def kids(s, top):
        """all bones that hang on this one"""
        o = []
        for i, n in enumerate(s.n):
            j = i
            while j >= 0:
                if s.n[j] == top: o.append(n); break
                j = s.R.par[j]
        return o
    def joint(s, b, end=0): return s.J[b][end]
    def frame(s, b): return s.Rw[s.R.i[b]]
    def obj(s, name, col=(.8, .6, .5), emi=None, sub=1):
        o = mesh(name, s.rest, s.F, col=col, emi=emi)
        if sub: m = o.modifiers.new('s', 'SUBSURF'); m.levels = m.render_levels = sub
        return o
# mocap -> directions for pose()
import importlib.util as IU
_s = IU.spec_from_file_location('mocapx', '/home/claude/noobw-render/lib/mocap.py'); MC = IU.module_from_spec(_s); _s.loader.exec_module(MC)
PAIR = [('upperleg01.L', 'LeftUpLeg', 'LeftLeg'), ('upperleg02.L', 'LeftUpLeg', 'LeftLeg'), ('lowerleg01.L', 'LeftLeg', 'LeftFoot'), ('lowerleg02.L', 'LeftLeg', 'LeftFoot'), ('foot.L', 'LeftFoot', 'LeftToeBase'), ('upperarm01.L', 'LeftArm', 'LeftForeArm'), ('upperarm02.L', 'LeftArm', 'LeftForeArm'), ('lowerarm01.L', 'LeftForeArm', 'LeftHand'), ('lowerarm02.L', 'LeftForeArm', 'LeftHand')]
PAIR += [(a.replace('.L', '.R'), b.replace('Left', 'Right'), c.replace('Left', 'Right')) for a, b, c in PAIR]
class Move:
    def __init__(s, f, yaw=0.0):
        c = s.c = MC.Clip(f); s.dur = c.dur; s.R = turn((0, 0, 1), yaw); s.k = 1.0
    def at(s, t, name): P = s.c.P[name]; x = np.clip(t / s.c.dt, 0, len(P) - 1.001); i = int(x); u = x - i; return s.R @ (P[i] * (1 - u) + P[i + 1] * u)
    def dirs(s, t):
        d = {}
        for b, p, q in PAIR:
            v = s.at(t, q) - s.at(t, p)
            if np.linalg.norm(v) > 1e-4: d[b] = v
        return d
    def root(s, t):
        """turn of the hips"""
        l, r = s.at(t, 'LeftUpLeg'), s.at(t, 'RightUpLeg'); x = nrm(l - r); up = nrm(s.at(t, next(n for n in ('Spine1', 'Spine', 'LowerBack') if n in s.c.P)) - (l + r) / 2); y = nrm(np.cross(up, x)); z = np.cross(x, y); return np.stack([x, y, z], 1)
    def chest(s, t):
        l, r = s.at(t, 'LeftArm'), s.at(t, 'RightArm'); x = nrm(l - r); up = nrm((l + r) / 2 - s.at(t, 'Hips')); y = nrm(np.cross(up, x)); z = np.cross(x, y); return np.stack([x, y, z], 1)
