# walkers.py: houses with legs. A house of bigtown (H['house'][k]) stands up, walks, runs, jumps; big shoes, dust, footfall times for sound and camera shake.
import math, random; import numpy as np; from mathutils import Vector, Matrix, Quaternion, Euler
import bpy, toon as TN; from bedroom import Kit, on_, rbox, cbox, lathe, ball, tube, curve, T, mk, place, grid, prism; from studio import empty
from toon import Tube, add_ink
D = bpy.data
def lerp(a, b, u): return a + (b - a) * u
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(u): u = clamp(u); return u * u * (3 - 2 * u)
def yaw_to(dx, dy): return math.atan2(dx, -dy)
def ik(h, f, l1, l2, d):
    v = f - h; L = max(1e-3, v.length); m = min(L, (l1 + l2) * .999); u = v / L; a = (l1 * l1 - l2 * l2 + m * m) / (2 * m); e = math.sqrt(max(0.0, l1 * l1 - a * a)); q = d - u * d.dot(u); q = q.normalized() if q.length > 1e-4 else Vector((0, -1, 0)); return h + u * a + q * e, h + u * m
def shoe_mesh(kind, m, c1, c2):
    """toe to -y, ankle at the origin, sole at z = -1.7"""
    K = Kit(f'shoe_{kind}_{c1}'); A = on_(K, T(0, 0, 0))
    if kind == 'sneaker':
        A(rbox(3.3, 6.2, .75, .3, 3), m['white'], 0, -1.3, -1.35); A(rbox(3.0, 5.6, 1.7, .75, 5), m[c1], 0, -1.35, -.45); A(rbox(2.7, 2.7, 1.7, .6, 4), m[c1], 0, .15, .45); A(rbox(3.05, 1.6, .9, .4, 3), m['white'], 0, -3.6, -.75)
        for i in range(3): A(rbox(1.5, .22, .22, .08, 1), m['white'], 0, -1.2 - .62 * i, .52 - .16 * i, rx=.25)
        A(rbox(3.06, 1.9, .34, .1, 1), m[c2], 0, -.4, -.5, rx=-.5)
    elif kind == 'boot': A(rbox(3.2, 5.8, .8, .25, 3), m['black'], 0, -1.1, -1.32); A(rbox(3.0, 5.4, 1.8, .85, 5), m[c1], 0, -1.15, -.4); A(rbox(2.9, 2.9, 3.2, .7, 5), m[c1], 0, .15, 1.2); A(rbox(3.2, 3.2, .7, .3, 3), m[c2], 0, .15, 2.7)
    elif kind == 'slipper': A(rbox(3.3, 6.0, .7, .3, 3), m[c2], 0, -1.2, -1.35); A(rbox(3.2, 3.6, 2.1, 1.0, 6), m[c1], 0, -2.2, -.35); [A(ball(14), m[c2], -.9 + .9 * i, -3.6, .75, s=.62) for i in range(3)]
    else: A(rbox(2.7, 5.6, 2.2, .95, 6), m[c1], 0, -1.2, -.65); A(rbox(2.75, 1.5, 2.25, .9, 5), m[c2], 0, -3.3, -.65)                                    # just a sock
    return K.mesh()
class Legs:
    def __init__(s, name, m, leg='navy', kind='sneaker', c1='red', c2='yellow', w=1.05, L=7.4):
        s.L, s.w = L, w; me = shoe_mesh(kind, m, c1, c2); s.t = [Tube(f'{name}_leg{q}', None, m[leg], lambda u: (w * (1.18 - .18 * u), w * (1.18 - .18 * u)), n=24, rings=18, e=5, end='block', bev=.2, cut=.5, cmax=.42, ink=.055) for q in 'LR']; s.f = [place(f'{name}_shoe{q}', me) for q in 'LR']
        for o in s.f: o.rotation_mode = 'QUATERNION'
        s.all = [t.o for t in s.t] + [c for t in s.t for c in t.o.children] + s.f
        for t in s.t:
            for c in t.o.children: c.parent = t.o
    def show(s, on):
        for o in s.all: o.hide_render = not on
    def set(s, hips, feet, yaw, knee=None):
        """hips, feet: two world points each (ankle height 1.7 above the sole); feet = (point, pitch, yaw or None)"""
        f = Vector((math.sin(yaw), -math.cos(yaw), 0)); r = Vector((math.cos(yaw), math.sin(yaw), 0))
        for t, o, h, (p, pitch, fy) in zip(s.t, s.f, hips, feet):
            k, an = ik(Vector(h), Vector(p), s.L, s.L, knee or f); X = np.array(r); t.follow([tuple(h), tuple(k), tuple(an)], X, X); o.location = an; o.rotation_quaternion = Quaternion((0, 0, 1), yaw if fy is None else fy) @ Quaternion((1, 0, 0), pitch)
class Dust:
    """cartoon dust: soft balls that swell and shrink. events = [(time, x, y, size)]"""
    def __init__(s, n=90, col='#e6d2b0', seed=3):
        m = mk('dust', col, .95, .05, emit=.10); K = Kit('dustball'); [K.add(ball(22), m, T(x, y, z, s=k)) for x, y, z, k in ((0, 0, 0, .80), (.52, .10, .06, .54), (-.50, .18, .08, .58), (.12, -.52, .12, .54), (.02, .46, .22, .50), (-.16, -.08, .50, .54), (.40, -.30, .34, .40))]; q = K.mesh(); s.o = [place('dust', q) for _ in range(n)]; s.r = np.random.default_rng(seed).random((400, 5)); s.off()
    def off(s):
        for o in s.o: o.location = (0, -900, 0); o.scale = (.01,) * 3
    def near(s, p, r=5.0):
        """no dust ball in front of the lens"""
        for o in s.o:
            if (o.location - Vector(p)).length < r + o.scale[0] * 1.6: o.location = (0, -900, 0)
    def set(s, events, t, life=.62, k=11):
        i = 0
        for j, (t0, x, y, sz) in enumerate(events):
            u = (t - t0) / life
            if not 0 <= u < 1: continue
            for q in range(k):
                if i >= len(s.o): return
                a, b, c, d, _ = s.r[(j * 17 + q * 7) % 400]; an = 2 * math.pi * (q + a) / k; R = sz * (1.0 + 1.7 * (1 - (1 - u) ** 2.4) * (.6 + .8 * b)); g = sz * (.22 + .30 * c) * (math.sin(math.pi * min(1, u * 1.25 + .12)) if u < .72 else max(0, (1 - u) / .28) * .95); o = s.o[i]; o.location = (x + math.cos(an) * R, y + math.sin(an) * R, g * .55 + sz * .8 * u * d); o.scale = (max(.01, g),) * 3; i += 1
        for o in s.o[i:]: o.location = (0, -900, 0); o.scale = (.01,) * 3
class Walker:
    """k-th house on legs. hL = height of its floor when it stands. S = length of one step"""
    def __init__(s, H, k, legs, hL=12.6, S=13.0):
        s.h = H['house'][k]; s.e = s.h['e']; s.M = s.h['M']; s.k, s.legs, s.hL, s.S = k, legs, hL, S; s.w = min(4.2, s.h['W'] * .27); s.home(); legs.show(False)
    def home(s): s.e.matrix_world = s.M; s.legs.show(False)
    def body(s, x, y, z, yaw, pitch=0.0, roll=0.0, sq=0.0, lift=0.0):
        """sq > 0 = squashed; turns around the middle of its floor"""
        k = 1 - sq; j = 1 / math.sqrt(max(.2, k)); s.Mx = Matrix.Translation((x, y, z)) @ Euler((pitch, roll, yaw), 'XYZ').to_matrix().to_4x4() if False else Matrix.Translation((x, y, z)) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(pitch, 4, 'X') @ Matrix.Rotation(roll, 4, 'Y'); s.e.matrix_world = s.Mx @ Matrix.Diagonal((j, j, k, 1)); return s.Mx
    def hips(s): return [s.Mx @ Vector((q * s.w, 0, .3)) for q in (-1, 1)]
    def rise(s, u, x=None, y=None, yaw=None, jig=0.0, T_=0.0):
        """u 0..1 (more = overshoot): out of the ground onto its feet, on the spot"""
        c = s.M.translation; ya = s.M.to_euler().z if yaw is None else yaw; x = c.x if x is None else x; y = c.y if y is None else y; z = s.hL * u; s.body(x, y, z, ya, .05 * math.sin(T_ * 21) * jig, .04 * math.sin(T_ * 27 + 1) * jig, -.10 * max(0, u - 1) * 3 + .12 * jig * abs(math.sin(T_ * 24)) * .3); on = u > .03; s.legs.show(on)
        if on: f = Vector((math.sin(ya), -math.cos(ya), 0)); r = Vector((math.cos(ya), math.sin(ya), 0)); s.legs.set(s.hips(), [(Vector((x, y, 1.7)) + r * q * (s.w + .7) + f * 1.0, 0.0, ya + q * .16) for q in (-1, 1)], ya)
    def feet(s, d, path, st, lift, g=None):
        out = []
        for q in (0, 1):
            c = d / s.S - q; n = math.floor(c / 2); p = c / 2 - n; D0 = (2 * n + q + st) * s.S; sd = -1 if q == 0 else 1
            if p < st: F, z, pt = D0, 0.0, 0.0
            else: u = (p - st) / (1 - st); F = D0 + 2 * s.S * ease(u); z = lift * math.sin(math.pi * min(1, u * 1.02)) ** .8; pt = lerp(.75, -.45, ease(u * 1.15)) * math.sin(math.pi * clamp(u)) ** .6
            x, y, ya = path(F); gx = g(x, y) if g else 0.0; out.append((Vector((x + math.cos(ya) * sd * (s.w + .3), y + math.sin(ya) * sd * (s.w + .3), 1.7 + z + gx)), pt, ya + sd * .08))
        return out
    def walk(s, d, path, run=0.0, T_=0.0, g=None, amp=1.0, look=0.0):
        """d = way so far, path(d) -> x, y, yaw. run 0 = heavy walk, 1 = full gallop"""
        x, y, ya = path(d); st = lerp(.58, .40, run); c = d / s.S; bob = math.cos(2 * math.pi * (c - st * .5)) * lerp(.75, 1.5, run) * amp; z = s.hL * lerp(.93, .88, run) + bob + (g(x, y) if g else 0.0); roll = math.sin(math.pi * (c - st * .5 + .5)) * lerp(.075, .055, run) * amp
        pitch = lerp(.03, .16, run) + .035 * math.sin(2 * math.pi * (c - .1)) * amp; s.body(x, y, z, ya + look + .05 * math.sin(math.pi * c), pitch, roll, -.035 * math.sin(2 * math.pi * (c - st * .5) + .8) * amp); s.legs.show(True); s.legs.set(s.hips(), s.feet(d, path, st, lerp(4.4, 6.2, run), g), ya)
    def steps(s, path, v, t0=0.0, t1=10.0, d0=0.0, sz=1.6):
        """when and where the feet land, for a steady speed v: [(time, x, y, size)]"""
        out = []; n = math.floor(d0 / s.S) + 1
        while True:
            t = t0 + (n * s.S - d0) / v
            if t > t1: return out
            q = n % 2; st = .5; x, y, ya = path((n + st) * s.S); sd = -1 if q == 0 else 1; out.append((t, x + math.cos(ya) * sd * s.w, y + math.sin(ya) * sd * s.w, sz)); n += 1
KINDS = [('navy', 'sneaker', 'red', 'yellow'), ('green', 'boot', 'orange', 'white'), ('black', 'sneaker', 'blue', 'orange'), ('purple', 'slipper', 'pink', 'white'), ('red', 'sock', 'white', 'red'), ('teal', 'sneaker', 'yellow', 'blue'), ('grey', 'boot', 'red', 'yellow'), ('blue', 'sock', 'yellow', 'orange')]
