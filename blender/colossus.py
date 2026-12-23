# colossus.py - 23 Dec 2026: THE HANGER, a monster whose head is above the clouds. Built out of bones, tendons and skin with sculpt.py.
# One unit of the sculpture = a tenth of its head. In the town it is 8 times bigger (head 95 units, Noob W 4).
#   head(), hand(side) -> sculptures (V, F, bones ...);  load(name, maker) keeps them on the disk;  Skin object = put(name, me, mat)
import os, math, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sculpt as SC
from sculpt import Sculpt, v3, nrm, frame
V = lambda x, y, z: np.array((x, y, z), float)
CACHE = '/home/claude/p37/build'; os.makedirs(CACHE, exist_ok=True)
def load(name, maker, new=False):
    f = f'{CACHE}/{name}.npz'
    if os.path.exists(f) and not new: q = np.load(f, allow_pickle=True); me = {k: q[k] for k in q.files}; me['bones'] = [(b[0], np.array(b[1], float), np.array(b[2], float)) for b in me['bones']]; me['bi'] = {b[0]: i for i, b in enumerate(me['bones'])}; return me
    me = maker(); bo = np.empty(len(me['bones']), object); bo[:] = [(b[0], tuple(b[1]), tuple(b[2])) for b in me['bones']]; np.savez(f, **{k: v for k, v in me.items() if k not in ('bones', 'bi')}, bones=bo); return me
def both(f): f(-1); f(1)
# ---------------------------------------------------------------- head: middle of the skull at 0, it looks to -y, up is +z, chin at about -7
EYE = [V(-1.52, -2.62, -.18), V(1.52, -2.62, -.18)]; ER = 1.10
MOUTH = lambda q: V(2.55 * q, -4.62 + 1.75 * abs(q) ** 2.3, -4.05 + .42 * abs(q) ** 2)                       # q -1..1 along the mouth, the corners go up a little
JAW = V(0, .1, -1.7)                                                                                              # the jaw turns here
def head_shapes(S, neck=True):
    S.bone('head', (0, 0, 0), (0, 0, 4)); S.bone('jaw', JAW, (0, -4.0, -6.5)); H, J = 'head', 'jaw'
    S.egg((0, .75, 2.0), (3.35, 4.15, 3.45), 1.2, H); S.egg((0, -1.55, 2.35), (2.85, 2.35, 2.75), 1.4, H); S.egg((0, 2.2, .2), (2.7, 2.6, 2.6), 1.4, H)
    S.egg((0, -.9, -1.4), (2.3, 2.9, 2.6), 1.4, H); S.egg((0, -2.75, -2.35), (1.65, 1.55, 1.75), 1.2, H)
    def side(q):
        S.cone((q * 2.75, -3.15, .95), (q * .62, -4.02, .62), .46, .40, 1.0, H); S.egg((q * 2.55, -2.95, -1.45), (1.05, .85, .50), 1.1, H, R=SC.frame((q * .25, .35, 1), (q * .8, .75, -.1)))
        S.cone((q * 2.75, -2.55, -1.35), (q * 3.15, .15, -.75), .36, .34, .9, H); S.cone((q * 2.95, -2.75, .9), (q * 2.75, -2.95, -1.25), .30, .34, .8, H)
        S.chain([(q * 2.95, .25, -1.5), (q * 2.85, .05, -3.0), (q * 2.62, -.55, -4.55), (q * 2.05, -2.0, -5.65), (q * 1.1, -3.35, -6.25), (0, -3.85, -6.45)], [.48, .46, .60, .52, .60, .62], 1.0, J)
        S.cone((q * 2.75, -1.75, -1.7), (q * 2.65, -.75, -4.3), .42, .36, .9, J, waist=.2)                             # the chewing muscle, a thin cord
        S.egg((q * .42, -4.72, -1.95), (.36, .52, .32), .45, H)
    both(side)
    S.chain([(0, -3.85, .55), (0, -4.35, -.35), (0, -5.02, -1.55), (0, -5.12, -1.95)], [.34, .33, .40, .36], .7, H)              # a long thin nose
    S.egg((0, -3.9, -6.35), (.92, .72, .66), .8, J); S.egg((0, -1.7, -4.75), (2.0, 2.2, 1.25), 1.2, J); S.egg((0, -3.3, -5.15), (1.5, 1.05, .8), 1.0, J)
    # hollows
    def cut(q):
        e = EYE[0 if q < 0 else 1]; S.egg((e[0], e[1] - 1.55, e[2] + .02), (1.34, 1.45, 1.08), .9, H, cut=True); S.egg((q * 3.55, -1.75, 1.0), (.75, 1.5, 1.45), 1.6, H, cut=True); S.egg((q * 3.0, -2.75, -3.15), (.85, 1.55, 1.35), 1.7, H, cut=True)
        S.chain([(q * .85, -4.75, -1.75), (q * 1.75, -4.45, -2.6), (q * 2.35, -3.9, -3.6), (q * 2.3, -3.4, -4.7)], [.10, .13, .14, .05], .55, H, cut=True)
        S.egg((q * .27, -4.98, -2.32), (.15, .34, .20), .18, H, cut=True)
        for i, (dz, r) in enumerate(((-1.12, .07), (-1.42, .07), (-1.72, .05))): S.chain([(e[0] + a * (1.05 + .12 * i), e[1] - 1.55 + .55 * a * a, e[2] + dz * (1 - .35 * a * a)) for a in np.linspace(-1, 1, 7)], [r * .4, r, r, r * .4], .32, H, cut=True)
    both(cut)
    # lips and the mouth: two rolls, a deep slit between them
    q = np.linspace(-1, 1, 17); S.chain([MOUTH(a) + V(0, -.02, .20 - .05 * abs(a)) for a in q], [.10, .24, .30, .24, .10], .55, H); S.chain([MOUTH(a) + V(0, .04, -.24 + .06 * abs(a)) for a in q], [.10, .27, .34, .27, .10], .55, J)
    for y, r in ((0, .075), (.45, .10), (1.0, .14), (1.6, .2)): S.chain([MOUTH(a) * V(1.03 - .12 * y, 1, 1) + V(0, y, 0) for a in q], [r * .6, r, r, r, r * .6], .06, H, cut=True)
    S.egg((0, -2.3, -4.05), (1.75, 1.6, .55), .2, H, cut=True)
    if neck:
        N0, N1, N2, N3 = V(0, 2.0, -2.6), V(0, 2.9, -7.0), V(0, 4.6, -11.5), V(0, 7.4, -15.5); names = [S.bone(f'n{i}', a, b) for i, (a, b) in enumerate(((N0, N1), (N1, N2), (N2, N3)))]
        S.chain([N0, N1, N2, N3], [1.7, 1.45, 1.6, 2.1], 1.6, names); sp = lambda t: np.array([np.interp(t, (0, 1, 2, 3), [p[i] for p in (N0, N1, N2, N3)]) for i in range(3)]); bn = lambda t: names[min(2, int(t))]
        for i in range(11): t = i * .285 + .1; p = sp(t); S.egg(p + V(0, 1.55 + .12 * i, .1), (.36, .62, .42), .55, bn(t))                 # neck bones
        for i in range(12): t = i * .19 + .35; p = sp(t); a = np.linspace(-1.05, 1.05, 7); S.chain([p + V(.78 * math.sin(w), -1.20 * math.cos(w) - .15, 0) for w in a], [.17], .30, bn(t))   # the windpipe, ring by ring
        both(lambda q: [S.chain([(q * 2.6, 1.0, -2.6), (q * 2.0, .6, -6.5), (q * 1.25, 1.4, -11.2), (q * .75, 3.2, -15.4)], [.38, .34, .36, .30], .7, [names[0], names[1], names[2]]), S.chain([(q * 1.9, 3.4, -2.6), (q * 2.1, 4.0, -7.0), (q * 2.9, 5.6, -11.5), (q * 5.2, 7.4, -15.2)], [.42, .36, .42, .5], .8, [names[0], names[1], names[2]])])
def head(h=.062):
    S = Sculpt(); head_shapes(S); return SC.largest(S.build(h, soft=.42, fq=(2.6, 3.1, 1.15, .13), pad=.6))
# ---------------------------------------------------------------- hand: wrist at 0, the back of the hand is up (+z), fingers to -y; side 1 = thumb on -x
MCP = [V(-1.30, -4.25, .35), V(-.42, -4.60, .52), V(.50, -4.40, .42), V(1.32, -3.85, .12)]; LEN = [(3.2, 2.7, 2.2, 1.75), (3.5, 3.0, 2.45, 1.85), (3.3, 2.8, 2.3, 1.75), (2.5, 2.1, 1.8, 1.45)]; RAD = [.50, .53, .50, .43]
SPIDER = dict(curl=[(-34, 50, 38, 26)] * 4, spread=(-13, -3, 7, 18), thumb=(-10, 26, 24), tspread=46)
def finger_joints(p=SPIDER, side=1):
    """joint positions of all fingers: list of 5 lists (thumb last)"""
    out = []
    for i in range(4):
        a = math.radians(p['spread'][i]); d = V(math.sin(a), -math.cos(a), 0); q = MCP[i].copy(); J = [q]; ang = 0
        for l, c in zip(LEN[i], p['curl'][i]): ang += math.radians(c); q = q + l * (d * math.cos(ang) + V(0, 0, -math.sin(ang))); J.append(q)
        out.append(J)
    a = math.radians(-p['tspread']); d = V(math.sin(a), -math.cos(a), 0); q = V(-1.05, -.75, -.15); J = [q]; ang = 0
    for l, c in zip((2.6, 2.5, 2.1), p['thumb']): ang += math.radians(c); q = q + l * (d * math.cos(ang) + V(0, 0, -math.sin(ang))); J.append(q)
    out.append(J); return [[v * V(side, 1, 1) for v in J] for J in out]
def hand_shapes(S, p=SPIDER, side=1, arm=13.0, pre=''):
    """nails have mat 1"""
    sx = V(side, 1, 1); FJ = finger_joints(p, side); b = lambda n: pre + n; S.bone(b('palm'), (0, 0, 0), (0, -4.4, .4)); S.bone(b('fore'), (0, arm, .3), (0, 0, 0)); W = b('palm'); A_ = b('fore')
    for x, r0, r1 in ((-.62, .62, .78), (.62, .60, .62)): S.cone(V(x, 0, .02) * sx, V(x * .85, arm, .3) * sx, r0, r1, .65, A_, waist=.16)                         # two bones side by side
    S.egg(V(-.95, .15, .15) * sx, (.52, .62, .50), .6, A_); S.egg(V(.98, .25, .28) * sx, (.50, .60, .55), .6, A_)
    for x, y0, r in ((-.25, 9, .20), (.15, 11, .19), (.55, 10, .16)): S.cone(V(x, 0, .62) * sx, V(x * .5, y0, .95) * sx, r, r * 1.8, .45, A_)
    for x in (-.3, .12): S.cone(V(x, -.3, -.62) * sx, V(x * .8, 9, -.85) * sx, .17, .34, .5, A_)
    S.egg(V(.05, -2.15, -.12) * sx, (1.62, 2.35, .50), .8, W); S.egg(V(-1.05, -1.5, -.55) * sx, (.72, 1.45, .55), .9, W, R=SC.frame((0, 0, 1), (.9, .4, 0))); S.egg(V(1.05, -1.7, -.48) * sx, (.55, 1.6, .48), .8, W)
    for i in range(4):
        J = FJ[i]; r = RAD[i]; S.cone(V(MCP[i][0] * .42, -.35, .18) * sx, J[0], .40, r * .92, .55, W, waist=.12); S.cone(V(MCP[i][0] * .30, .2, .60) * sx, J[0] + V(0, .25, r * .92), .115, .13, .34, W); S.egg(J[0] + V(0, 0, .10), (r * .98, r * 1.1, r), .45, W)
        _finger(S, J, r, b(f'f{i}'), side)
    J = FJ[4]; S.cone(V(-.5, -.3, 0) * sx, J[1], .52, .52, .6, W); S.bone(b('t0'), J[0], J[1]); _finger(S, J, .52, b('t'), side, thumb=True)
def _finger(S, J, r, nm, side, thumb=False):
    n = len(J) - 1; rr = np.linspace(1, .60, n + 1) * r; first = 1 if thumb else 0
    for k in range(n):
        name = f'{nm}{k}'
        if name not in S.bi: S.bone(name, J[k], J[k + 1])
        d = nrm(J[k + 1] - J[k]); x = nrm(np.cross(d, (0, 0, 1))) if abs(d[2]) < .98 else V(1, 0, 0); up = np.cross(x, d); up = up if up[2] > -.2 else -up; R = np.stack([x, d, up])
        S.cone(J[k], J[k + 1], rr[k] * .90, rr[k + 1] * .92, .34, name, waist=.26); S.cone(J[k] - up * rr[k] * .32, J[k + 1] - up * rr[k + 1] * .30, rr[k] * .55, rr[k + 1] * .55, .5, name, waist=-.10)
        if k >= first: S.egg(J[k], (rr[k] * 1.12, rr[k] * 1.02, rr[k] * 1.12), .30, name, R=R); [S.cone(J[k] + up * rr[k] * 1.10 + d * a * rr[k] - x * rr[k] * .62, J[k] + up * rr[k] * 1.10 + d * a * rr[k] + x * rr[k] * .62, .035, .035, .13, name, cut=True) for a in (-.42, -.14, .14, .42)]
        if k == n - 1:
            t = rr[-1]; e = J[-1]; S.egg(e - up * t * .12, (t * .98, t * 1.25, t * .86), .3, name, R=R); L = 1.5 * r / .5
            Nn = frame(up, x); a = e + up * t * .62 - d * t * 1.55; S.cone(a, a + d * (t * 2.4 + L * .55) - up * .10, t * .80, t * .62, .10, name, u=up, f=.20, mat=1); S.cone(a + d * (t * 2.2 + L * .40) - up * .10, a + d * (t * 2.4 + L * 1.25) - up * (.32 + .1 * L), t * .64, t * .16, .12, name, u=up, f=.26, mat=1)
def hand(side=1, p=SPIDER, h=.05, arm=13.0):
    S = Sculpt(); hand_shapes(S, p, side, arm); return SC.largest(S.build(h, soft=.16, fq=(3.4, 4.2, 1.35, .10), pad=.4))
if __name__ == '__main__':
    for n, f in (('head', head), ('hand', hand)):
        if len(sys.argv) < 2 or n in sys.argv[1:]: me = load(n, f, new=True); print(n, len(me['V']), len(me['F']), 'loose parts', me['parts'], me['V'].min(0), me['V'].max(0))
# ---------------------------------------------------------------- Blender side
def lin(h): h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]; return [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c]
def shape(me, amp=1.0, V_=None):
    """skin details as real relief: fibres, wrinkles at the joints, veins"""
    A, N = me['A'], me['N']; f, w, v, ao, j = A[:, 0], A[:, 1], A[:, 2], A[:, 3], A[:, 4]; nail = np.clip(A[:, 5], 0, 1); d = (.055 * f + (.045 + .06 * j) * w * (.35 + .65 * j) + .030 * v + .03 * A[:, 7]) * (1 - .75 * nail); return ((me['V'] if V_ is None else V_) + N * (d * amp)[:, None]).astype(np.float32)
def skin_mat(name='giantskin', a='#a3a698', b='#5f655f', vein='#39465a', deep='#120d0b', joint='#6e4b44', nail=('#6b5a3a', '#1c150d'), wet=.45, s=1.0):
    import bpy
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes['Principled BSDF']; L = nt.links.new
    def at(n, t='Fac'): q = nt.nodes.new('ShaderNodeAttribute'); q.attribute_name = n; return q.outputs[t]
    def mix(f, x, y, mode='MIX'):
        q = nt.nodes.new('ShaderNodeMix'); q.data_type = 'RGBA'; q.blend_type = mode; q.clamp_factor = True
        for i, z in ((6, x), (7, y)):
            if isinstance(z, str): q.inputs[i].default_value = (*lin(z), 1)
            else: L(z, q.inputs[i])
        if isinstance(f, (int, float)): q.inputs[0].default_value = f
        else: L(f, q.inputs[0])
        return q.outputs[2]
    def mr(x, a0, a1, b0=0.0, b1=1.0): q = nt.nodes.new('ShaderNodeMapRange'); L(x, q.inputs[0]); q.inputs[1].default_value = a0; q.inputs[2].default_value = a1; q.inputs[3].default_value = b0; q.inputs[4].default_value = b1; return q.outputs[0]
    def noise(sc, det=4, rough=.6): q = nt.nodes.new('ShaderNodeTexNoise'); L(at('rest', 'Vector'), q.inputs['Vector']); q.inputs['Scale'].default_value = sc; q.inputs['Detail'].default_value = det; q.inputs['Roughness'].default_value = rough; return q.outputs['Fac']
    c = mix(mr(at('big'), -.35, .35), a, b); n1 = noise(1.7 * s, 5, .65); c = mix(mr(n1, .42, .70, 0, .55), c, '#4a4f4c'); c = mix(mr(at('fib'), -.25, .25, 0, .35), c, '#c4bfa8'); c = mix(mr(at('joint'), .3, 1.0, 0, .38), c, joint); c = mix(mr(at('vein'), .15, .9, 0, .62), c, vein); c = mix(mr(at('ao'), .10, .62, 0, .93), c, deep)
    nn = noise(6 * s, 4, .7); nc = mix(mr(nn, .35, .7), nail[0], nail[1]); c = mix(at('mat'), c, nc); L(c, bs.inputs['Base Color']); bs.inputs['Specular IOR Level'].default_value = .55; L(mr(n1, .35, .7, .34, .62), bs.inputs['Roughness']); bs.inputs['Coat Weight'].default_value = wet; bs.inputs['Coat Roughness'].default_value = .16
    def warp(sc_, k): n_ = nt.nodes.new('ShaderNodeTexNoise'); L(at('rest', 'Vector'), n_.inputs['Vector']); n_.inputs['Scale'].default_value = sc_; q = nt.nodes.new('ShaderNodeVectorMath'); q.operation = 'MULTIPLY_ADD'; L(n_.outputs['Color'], q.inputs[0]); q.inputs[1].default_value = (k, k, k); L(at('rest', 'Vector'), q.inputs[2]); return q.outputs[0]
    def cells(sc_, w_, k, lo=.10): vo = nt.nodes.new('ShaderNodeTexVoronoi'); L(warp(w_, k), vo.inputs['Vector']); vo.inputs['Scale'].default_value = sc_; vo.feature = 'DISTANCE_TO_EDGE'; return mr(vo.outputs['Distance'], 0, lo)
    def mul(x, y): q = nt.nodes.new('ShaderNodeMath'); q.operation = 'MULTIPLY'; L(x, q.inputs[0]); (setattr(q.inputs[1], 'default_value', y) if isinstance(y, float) else L(y, q.inputs[1])); return q.outputs[0]
    def add(x, y): q = nt.nodes.new('ShaderNodeMath'); q.operation = 'ADD'; L(x, q.inputs[0]); L(y, q.inputs[1]); return q.outputs[0]
    h_ = add(mul(cells(5.2 * s, 2.2 * s, .35, .07), mr(at('joint'), 0, .6, .22, .75)), add(mul(cells(15.0 * s, 6.0 * s, .10, .11), .24), mul(noise(24 * s, 5, .75), .55))); bu = nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = .55; bu.inputs['Distance'].default_value = .05; L(h_, bu.inputs['Height']); L(bu.outputs[0], bs.inputs['Normal']); L(bu.outputs[0], bs.inputs['Coat Normal']); return m
def put(name, me, m, amp=1.0, parent=None):
    """sculpture -> Blender object with all skin data; object.data keeps its points in the same order for moving"""
    import bpy
    d = bpy.data.meshes.new(name); X = shape(me, amp); F = me['F']; d.vertices.add(len(X)); d.vertices.foreach_set('co', X.ravel()); d.loops.add(F.size); d.loops.foreach_set('vertex_index', F.ravel().astype(np.int32)); d.polygons.add(len(F)); d.polygons.foreach_set('loop_start', np.arange(0, F.size, 3, dtype=np.int32)); d.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); d.update(calc_edges=True); d.materials.append(m)
    for i, n in enumerate(('fib', 'wri', 'vein', 'ao', 'joint', 'mat', 'big', 'fine')): d.attributes.new(n, 'FLOAT', 'POINT').data.foreach_set('value', me['A'][:, i].astype(np.float32))
    d.attributes.new('rest', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', me['V'].astype(np.float32).ravel()); o = bpy.data.objects.new(name, d); bpy.context.scene.collection.objects.link(o); o.parent = parent; return o
def eye_tex(path, size=1024, iris=.21, pup=.030, seed=3, col=('#b9c4bd', '#5d6f70')):
    """a dead, pale eye: seen from the front, the middle of the picture looks forward (radius .5 = a quarter turn)"""
    import cv2
    r = np.random.default_rng(seed); n = size; y, x = np.mgrid[0:n, 0:n].astype(np.float32); x = (x + .5) / n - .5; y = (y + .5) / n - .5; R = np.hypot(x, y); A = np.arctan2(y, x); f = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
    im = np.empty((n, n, 3), np.float32); im[:] = f('#cfc6ad'); im = im * (1 - .55 * np.clip((R - .25) / .25, 0, 1)[..., None]) + f('#7c3b30') * (.55 * np.clip((R - .25) / .25, 0, 1)[..., None])
    ve = np.zeros((n, n), np.uint8)
    for i in range(150):                                                    # blood vessels grow from the edge to the middle
        a = r.uniform(0, 2 * np.pi); q = r.uniform(.40, .52); P = []; w = r.uniform(1, 3.4)
        for k in range(60):
            P.append((int((.5 + q * math.cos(a)) * n * 8), int((.5 + q * math.sin(a)) * n * 8))); q -= r.uniform(.001, .0052); a += r.normal(0, .035)
            if q < iris * 1.08: break
        for k in range(len(P) - 1): cv2.line(ve, P[k], P[k + 1], int(230 * (1 - k / 66)), max(1, int(w * (1 - k / 70))), cv2.LINE_AA, 3)
    v_ = cv2.GaussianBlur(ve, (0, 0), 1.0).astype(np.float32)[..., None] / 255; im = im * (1 - .8 * v_) + f('#7a1a14') * .8 * v_
    fib = np.zeros((1, 1024), np.float32); fib[0] = r.normal(0, 1, 1024); fib = cv2.GaussianBlur(np.tile(fib, (1, 3)), (0, 0), 1.4)[:, 1024:2048][0]; fib = (fib - fib.min()) / np.ptp(fib); fb = fib[((A / (2 * np.pi) + .5) * 1023).astype(int)]; rr = np.clip(R / iris, 0, 2)
    ic = f(col[0]) * (fb[..., None] * .75 + .25) + f(col[1]) * (1 - fb[..., None]) * .75; ic = ic * (1 - .72 * np.clip((rr - .72) / .28, 0, 1)[..., None]) ; ic = ic * (.62 + .5 * np.clip(rr * 1.6, 0, 1))[..., None]; k = np.clip((1.03 - rr) / .06, 0, 1)[..., None]; im = im * (1 - k) + ic * k
    wob = pup * (1 + .035 * np.sin(A * 5 + 1) + .025 * np.sin(A * 9)); k = np.clip((wob * 1.15 - R) / (pup * .22), 0, 1)[..., None]; im = im * (1 - k) + 4 * k; cv2.imwrite(path, np.clip(im, 0, 255).astype(np.uint8)[..., ::-1]); return path
def eyeball(name, r, tex, parent=None, loc=(0, 0, 0), n=64):
    """ball that looks to -y, picture painted from the front"""
    import bpy
    th = np.linspace(0, math.pi, n + 1); ph = np.linspace(0, 2 * math.pi, 2 * n, endpoint=False); V_ = [(r * (1 + .055 * math.exp(-(t / .40) ** 4)) * math.sin(t) * math.cos(p), -r * (1 + .055 * math.exp(-(t / .40) ** 4)) * math.cos(t), r * math.sin(t) * math.sin(p)) for t in th for p in ph]; m = 2 * n; F = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(n) for j in range(m)]; d = bpy.data.meshes.new(name); d.from_pydata(V_, [], F); uv = d.uv_layers.new(name='uv')
    for p in d.polygons:
        for li, vi in zip(p.loop_indices, p.vertices): t = th[vi // m]; a = ph[vi % m]; q = min(.5, t / math.pi); uv.data[li].uv = (.5 + q * math.cos(a), .5 + q * math.sin(a))
    d.polygons.foreach_set('use_smooth', [True] * len(F)); d.update(); x = bpy.data.materials.new(name); x.use_nodes = True; nt = x.node_tree; b = nt.nodes['Principled BSDF']; ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = bpy.data.images.load(tex); uvn = nt.nodes.new('ShaderNodeUVMap'); L_ = nt.links.new
    def vm(op, a, bb=None): q = nt.nodes.new('ShaderNodeVectorMath'); q.operation = op; L_(a, q.inputs[0]); (None if bb is None else (setattr(q.inputs[1], 'default_value', bb) if isinstance(bb, tuple) else L_(bb, q.inputs[1]))); return q
    ce = vm('SUBTRACT', uvn.outputs[0], (.5, .5, 0)).outputs[0]; ln = vm('LENGTH', ce).outputs['Value']; mr_ = nt.nodes.new('ShaderNodeMapRange'); mr_.name = 'pup'; L_(ln, mr_.inputs[0]); mr_.inputs[1].default_value = .030; mr_.inputs[2].default_value = .21; mr_.inputs[3].default_value = .030; mr_.inputs[4].default_value = .21; mr_.clamp = False; mx = nt.nodes.new('ShaderNodeMath'); mx.operation = 'MAXIMUM'; L_(mr_.outputs[0], mx.inputs[0]); mx.inputs[1].default_value = 0; big_ = nt.nodes.new('ShaderNodeMath'); big_.operation = 'GREATER_THAN'; L_(ln, big_.inputs[0]); big_.inputs[1].default_value = .21; sel = nt.nodes.new('ShaderNodeMix'); L_(big_.outputs[0], sel.inputs[0]); L_(mx.outputs[0], sel.inputs[2]); L_(ln, sel.inputs[3]); nr = vm('NORMALIZE', ce).outputs[0]; sc_ = nt.nodes.new('ShaderNodeVectorMath'); sc_.operation = 'SCALE'; L_(nr, sc_.inputs[0]); L_(sel.outputs[0], sc_.inputs['Scale']); L_(vm('ADD', sc_.outputs[0], (.5, .5, 0)).outputs[0], ti.inputs['Vector']); nt.links.new(ti.outputs['Color'], b.inputs['Base Color']); nt.links.new(ti.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .0; b.inputs['Roughness'].default_value = .22; b.inputs['Coat Weight'].default_value = 1; b.inputs['Coat Roughness'].default_value = .02; d.materials.append(x); o = bpy.data.objects.new(name, d); bpy.context.scene.collection.objects.link(o); o.parent = parent; o.location = loc; return o
# ---------------------------------------------------------------- a REAL human face (MakeHuman, CC0) stretched until it is wrong; same place and size as head(): skull middle 0, chin about -7, looks to -y
def smooth01(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def bump(d2): return np.exp(-d2)
HMID, HS = np.array((0, -.80, 6.95)), 4.35                                        # where the skull middle sits in the human, and how much bigger the sculpture is
def monster_shape(v, k):
    """bends the points of a human head (already in sculpture size). k: long, hollow, wide, sink, skull, neck"""
    v = v.copy(); x, y, z = v[:, 0], v[:, 1], v[:, 2]; ax = np.abs(x); sg = np.sign(x)
    f = smooth01((-1.6 - z) / 4.0); z2 = z - k['long'] * f * (np.clip(-1.6 - z, 0, 6)) * .55                          # everything under the eyes gets longer
    x2 = x * (1 - k['thin'] * smooth01((-.2 - z) / 3.5) * smooth01((6.5 + z) / 3)); v[:, 0], v[:, 2] = x2, z2; x, z, ax = x2, z2, np.abs(x2); front = smooth01((-y - .2) / 1.6)
    d = k['hollow'] * bump(((ax - 1.95) / .85) ** 2 + ((z + 3.6) / 1.5) ** 2 + ((y + 2.0) / 1.9) ** 2); v[:, 0] -= sg * d * .95; v[:, 1] += d * .75                              # hollow cheeks
    d = k['temple'] * bump(((ax - 2.75) / .8) ** 2 + ((z - .75) / 1.0) ** 2 + ((y + 1.5) / 1.2) ** 2); v[:, 0] -= sg * d * .55
    d = k['sink'] * bump(((ax - 1.28) / 1.15) ** 2 + ((z + .15) / .85) ** 2) * front; v[:, 1] += d * .62                                                                            # deep eyes
    return v
def neck_shape(v, L=1.35, thin=.24):
    """everything under the jaw goes down by L (human units), the neck gets thin; works on the points of the base mesh"""
    v = v.copy(); q = v[:, 2] - (5.62 + (v[:, 1] + 1.55) * .30); a = smooth01(-q / 1.0); mid_ = np.exp(-((v[:, 2] - 5.25) / .42) ** 2) * (np.abs(v[:, 0]) < 1.1); cy = -.55; v[:, 0] *= 1 - thin * mid_ * (q < .1); v[:, 1] = cy + (v[:, 1] - cy) * (1 - thin * .8 * mid_ * (q < .1)); v[:, 2] -= L * a; return v
def widen(B, a=1.0):
    """difference that pulls the corners of the mouth far out and up (sculpture space)"""
    x, y, z = B.T; ax = np.abs(x); c = .98; g = np.where(ax < c, (ax / c) ** 1.6, np.exp(-((ax - c) / .62) ** 2)); w = g * np.exp(-((z + 4.62 - .25 * ax) / .62) ** 2) * smooth01((-y - .6) / 1.2); d = np.zeros_like(B); d[:, 0] = np.sign(x) * .92 * w * a; d[:, 1] = .42 * w * a; d[:, 2] = .62 * w * a; return d
KEYS = dict(open=dict(mouth_open=1.0), smile=dict(smile=1.0, retract=.45), wide=dict(eyeL=1.0, eyeR=1.0, browL=.6, browR=.6), shut=dict(shutL=1.0, shutR=1.0), grin=dict(grin=1.0))
FACE = dict(old=.80, thin=1.0, age=.75, nofat=1.0, cheekL=1.0, cheekR=1.0, boneL=.9, boneR=.9, long=.55, oval=.4, platysma=.35)
MON = dict(long=1.15, thin=.16, hollow=.85, temple=.8, sink=.75)
def real_head(levels=3, zcut=4.0):
    """V, F(quads), KEYS as shape keys (differences), eyes and teeth in the same space"""
    import human as HU
    M = HU.Human(**FACE); shp = {n: HU.Human(**{**FACE, **{a: FACE.get(a, 0) + b for a, b in k.items()}}).v - M.v for n, k in KEYS.items()}; M.v = neck_shape(M.v); f = M.faces('body', lambda c: c[:, 2] > zcut); u, fc = HU.compact(M.v, f); to = lambda p: (p - HMID) * HS
    st = np.stack([to(M.v[u])] + [d[u] * HS for d in shp.values()], -1); st, F = HU.subdivide(st, fc, levels); base_ = st[..., 0]; B = monster_shape(base_, MON); K = {n: monster_shape(base_ + st[..., i + 1], MON) - B for i, n in enumerate(shp)}
    ex = {g: to(M.v[M.part(g)]) for g in ('helper-l-eye', 'helper-r-eye')}; T = {}
    for g in ('helper-upper-teeth', 'helper-lower-teeth', 'helper-tongue'): fq = M.f[M.g == g]; u2, f2 = HU.compact(M.v, fq); a = to(M.v[u2]); b = a + shp['open'][u2] * HS; q, f3 = HU.subdivide(np.stack([monster_shape(a, MON), monster_shape(b, MON)], -1), f2, 2); T[g] = (q[..., 0], q[..., 1] - q[..., 0], f3)
    sm = SC.Smooth(F, len(B)); low = smooth01((-6.6 - B[:, 2]) / 1.4)[:, None]; o_ = K['open']; K['open'] = o_ * (1 - low) + sm(sm(o_, 60) * (1 - .55 * low), 40) * low
    K['wide_mouth'] = widen(B); return dict(V=B, F=F, keys=K, eyes=ex, teeth=T, human=M)
class Face:
    """the giant's head as one moving Blender object: .set(open=0..1.5, smile=, wide=, shut=, grin=) and .look(x, z) for the eyes"""
    def __init__(s, levels=3, m=None, parent=None, tex=None, zcut=4.0):
        import bpy
        h = s.h = real_head(levels, zcut); s.V = h['V'].astype(np.float32); s.F = h['F'].astype(np.int32); s.K = {k: d.astype(np.float32) for k, d in h['keys'].items()}; s.T3 = SC.tris(s.F); s.N0 = SC.normals(s.V, s.T3); V_, N = s.V, s.N0; x, y, z = V_.T; ax = np.abs(x); n = len(V_); s.sm = SC.Smooth(s.F, n)
        # ---- skin: where are lines, veins, hollows
        eye = np.minimum(np.hypot(x - 1.27, z + .67), np.hypot(x + 1.27, z + .67)); side = np.where(x > 0, 1.27, -1.27); er = np.stack([x - side, 0 * x, z + .67], 1); er /= np.linalg.norm(er, axis=1)[:, None] + 1e-6; mo = np.stack([x * .55, 0 * x, z + 4.0], 1); mr_ = np.hypot(x * .55, z + 4.0); mo /= mr_[:, None] + 1e-6
        ring = np.cross(er, (0, 1.0, 0)); radial_m = mo; hor = np.tile(np.float32([1, 0, 0]), (n, 1)); we = np.exp(-(eye / 1.5) ** 2)[:, None]; wm = np.exp(-((mr_ - .2) / .95) ** 2)[:, None]; wf = smooth01((z - .3) / .8)[:, None]; D = ring * we * 1.4 + radial_m * wm * 1.6 + hor * wf + np.cross(mo, (0, 1.0, 0)) * .5; D -= N * (D * N).sum(1)[:, None]; D /= np.linalg.norm(D, axis=1)[:, None] + 1e-6
        front = smooth01((-y + .4) / 1.4); l1 = SC.lines(V_, D, 3.9, .08, 8); l2 = SC.lines(V_, D, 8.5, .045, 8); ve = SC.ridge(V_, .62, 1.3) * smooth01(SC.noise(V_, .35, 2) * 2 + .55); po = SC.noise(V_, 9.0, 3); big = SC.noise(V_, .30, 3); lipz = np.exp(-((z + 4.05) / .42) ** 2 - (ax / 1.6) ** 4) * front
        wr = l1 * (.07 + 1.0 * we[:, 0] + .9 * wm[:, 0] + .5 * wf[:, 0]) * .115 + l2 * .030; s.dis = (wr + .035 * ve + .012 * po).astype(np.float32) * (.35 + .65 * front + .3 * (z < -4)); s.dis *= np.clip((eye - .42) / .35, 0, 1)                                                      # the edge of the lids stays clean
        Vs = s.sm(V_ + N * s.dis[:, None], 14); Vb = s.sm(Vs, 60); ao = np.clip(((Vs - V_) * N).sum(1) * 9, 0, 1) * .45 + np.clip(((Vb - V_) * N).sum(1) * 4.2, 0, 1) * .75; ao = np.clip(ao + .85 * np.exp(-((eye - .55) / .42) ** 2) * front + np.clip(-l1 * 1.3, 0, .26) * front * np.clip(we[:, 0] + wm[:, 0] + .4 * wf[:, 0], 0, 1), 0, 1)
        s.A = np.stack([l1 * .35 * np.clip(we[:, 0] + wm[:, 0] + .3, 0, 1) + l2 * .5, l2, ve, ao, .45 * lipz + .6 * np.exp(-((eye - .8) / .5) ** 2) * front, 0 * x, big, po], 1).astype(np.float32); s.m = m or skin_mat(); X = s.V + N * s.dis[:, None]
        d = bpy.data.meshes.new('giantface'); d.vertices.add(n); d.vertices.foreach_set('co', X.ravel()); d.loops.add(s.F.size); d.loops.foreach_set('vertex_index', s.F.ravel()); d.polygons.add(len(s.F)); d.polygons.foreach_set('loop_start', np.arange(0, s.F.size, 4, dtype=np.int32)); d.polygons.foreach_set('use_smooth', np.ones(len(s.F), bool)); d.update(calc_edges=True); d.materials.append(s.m)
        for i, nm in enumerate(('fib', 'wri', 'vein', 'ao', 'joint', 'mat', 'big', 'fine')): d.attributes.new(nm, 'FLOAT', 'POINT').data.foreach_set('value', s.A[:, i])
        d.attributes.new('rest', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', s.V.ravel()); s.d = d; s.o = bpy.data.objects.new('giantface', d); bpy.context.scene.collection.objects.link(s.o); s.o.parent = parent
        s.eyes = []; tex = tex or eye_tex(CACHE + '/eye.png')
        for g in ('helper-r-eye', 'helper-l-eye'): p = h['eyes'][g]; c = p.mean(0); q = c.copy(); q[1] += MON['sink'] * .62 * .93; s.eyes.append(eyeball('giant' + g[-5:], float(np.ptp(p, axis=0)[0] / 2) * 1.0, tex, s.o, tuple(q)))
        tm = bpy.data.materials.new('giantteeth'); tm.use_nodes = True; b = tm.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*lin('#a89a72'), 1); b.inputs['Roughness'].default_value = .28; b.inputs['Coat Weight'].default_value = .8; b.inputs['Coat Roughness'].default_value = .1; gm = tm.copy(); gm.name = 'gianttongue'; gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*lin('#3a2024'), 1); s.teeth = []
        for g, (p, dp, f) in h['teeth'].items(): q = bpy.data.meshes.new(g); q.from_pydata([tuple(a) for a in p], [], [tuple(int(i) for i in a) for a in f]); q.polygons.foreach_set('use_smooth', [True] * len(f)); q.update(); q.materials.append(gm if 'tongue' in g else tm); o = bpy.data.objects.new(g, q); bpy.context.scene.collection.objects.link(o); o.parent = s.o; s.teeth.append((o, p.astype(np.float32), dp.astype(np.float32)))
        s.val = {}
    def set(s, **k):
        for o, p, dp in s.teeth: o.data.vertices.foreach_set('co', (p + dp * k.get('open', 0)).astype(np.float32).ravel()); o.data.update()
        X = s.V.copy()
        for n, w in k.items():
            if abs(w) > 1e-4: X += s.K[n] * w
        N = SC.normals(X, s.T3); X += N * s.dis[:, None]; s.d.vertices.foreach_set('co', X.ravel()); s.d.update(); s.val = k; return X
    def pupil(s, p=.030):
        """radius of the pupil: .03 = pinprick, .12 = wide open"""
        for e in s.eyes: e.data.materials[0].node_tree.nodes['pup'].inputs[1].default_value = p
    def look(s, x=0.0, z=0.0, roll=0.0):
        for e in s.eyes: e.rotation_euler = (z, roll, x)
# ---------------------------------------------------------------- the whole giant (for far shots): the same human, long arms, bent back, the monster's head
STRETCH = {**{f'{b}.{s}': (1.22, .72) for s in 'LR' for b in ('upperarm01', 'upperarm02')}, **{f'{b}.{s}': (1.75, .74) for s in 'LR' for b in ('lowerarm01', 'lowerarm02')}, **{f'finger{i}-{j}.{s}': (1.95, .82) for s in 'LR' for i in range(1, 6) for j in (1, 2, 3)}, **{f'metacarpal{i}.{s}': (1.25, .9) for s in 'LR' for i in range(1, 5)}, 'neck01': (1.5, .72), 'neck02': (1.5, .70), 'neck03': (1.35, .74), 'spine01': (1.1, 1), 'spine02': (1.1, .96), 'spine03': (1.12, .88), 'spine04': (1.15, .80), 'spine05': (1.1, .84)}
def sym(**k): return {f'{a}.{s}': (v if s == 'L' else (v[0], -v[1], -v[2])) for a, v in k.items() for s in 'LR'}
HUNCH = {'spine05': (14, 0, 0), 'spine04': (16, 0, 0), 'spine03': (18, 0, 0), 'spine02': (18, 0, 0), 'spine01': (12, 0, 0), 'neck01': (8, 0, 0), 'neck02': (-4, 0, 0), 'neck03': (-14, 0, 0), 'head': (-24, 0, 0), **sym(clavicle=(0, -14, 0), upperarm01=(-46, -18, 0), lowerarm01=(-34, 0, 0), wrist=(26, 0, 0))}
class Body:
    def __init__(s, levels=2, m=None, parent=None):
        import human as HU
        s.HU = HU; M = s.M = HU.Human(**FACE); base_ = M.v.copy(); to = lambda p: (p - HMID) * HS; hd = smooth01((base_[:, 2] - (5.35 + (base_[:, 1] + 1.55) * .30)) / .5); G = to(base_); M.v = base_ + ((monster_shape(G, MON) - G) / HS) * hd[:, None]; s.rig = HU.Rig(M); f = M.faces('body'); s.u, s.f = HU.compact(M.v, f); s.lv = levels; s.o = None; s.m = m; s.parent = parent
    def pose(s, P=HUNCH, stretch=STRETCH, scale=None):
        """points in sculpture size, the skull middle is not moved to 0 (see s.head for its place)"""
        X = s.rig.pose(P, stretch); i = s.rig.i['head']; s.headM = np.eye(4); s.headM[:3, :3] = s.rig.Rw[i]; s.headM[:3, 3] = (s.rig.A[i, :, :3] @ HMID + s.rig.A[i, :, 3]); v, F = s.HU.subdivide(X[s.u], s.f, s.lv); return v, F
    def make(s, P=HUNCH, stretch=STRETCH, name='giantbody'):
        import bpy
        v, F = s.pose(P, stretch); V_ = ((v - s.headM[:3, 3]) * HS).astype(np.float32); r0 = s.HU.subdivide(s.M.v[s.u], s.f, s.lv)[0].astype(np.float32); T3 = SC.tris(F); N = SC.normals(V_, T3); N0 = SC.normals(r0, T3); x, y, z = r0.T; n = len(V_); ax = np.abs(x); sm = SC.Smooth(F, n)
        # bones under the skin, painted as relief in the resting body (units of the human, 1 = 10 cm)
        back = smooth01((N0[:, 1] - .15) / .5); sp = np.exp(-(ax / .16) ** 2) * back * smooth01((z + 1.0) / .8) * smooth01((5.6 - z) / .4); d = .20 * sp * (.35 + .65 * np.sin((z - .08) * 2 * np.pi / .40) ** 2 * 1.0)
        ribz = z + .30 * np.abs(y + .4) - .10 * ax; rb = np.clip(np.sin(ribz * 2 * np.pi / .36), 0, 1) ** .8; tor = smooth01((z - 1.75) / .5) * smooth01((4.55 - z) / .5) * (ax < 1.75) * smooth01((1.80 - ax) / .25) * smooth01((ax - .12) / .3); d += .085 * rb * tor; belly = np.exp(-((z - 1.2) / .75) ** 2 - (x / 1.1) ** 2) * smooth01((-N0[:, 1] - .1) / .5); d -= .38 * belly
        sc_ = np.exp(-((ax - 1.0) / .42) ** 2 - ((z - 3.75) / .75) ** 2) * back; d += .16 * sc_; cl = np.exp(-((z - 4.62 - .10 * ax) / .13) ** 2) * smooth01((-N0[:, 1]) / .4) * smooth01((ax - .15) / .2) * smooth01((1.75 - ax) / .2); d += .13 * cl
        up = np.zeros_like(r0); up[:, 2] = 1; D = up - N0 * (up * N0).sum(1)[:, None]; D /= np.linalg.norm(D, axis=1)[:, None] + 1e-6; l1 = SC.lines(r0 * HS, D, 2.2, .14, 8); ve = SC.ridge(r0 * HS, .55, 1.3); big = SC.noise(r0 * HS, .22, 3); X = V_ + N * ((d + .018 * l1) * HS)[:, None]; Vs = sm(X, 12); Vb = sm(Vs, 40); N1 = SC.normals(X, T3); ao = np.clip(((Vs - X) * N1).sum(1) * 5.5, 0, 1) * .5 + np.clip(((Vb - X) * N1).sum(1) * 2.2, 0, 1) * .7
        eye = np.minimum(np.hypot(x - .292, z - 6.80), np.hypot(x + .292, z - 6.80)); ao = np.clip(ao + .9 * np.exp(-(eye / .20) ** 2) * (y < -1.1), 0, 1); A = [l1 * .5, l1, ve * .7, ao, 0 * x, 0 * x, big, SC.noise(r0 * HS, 6., 2)]; m = s.m or skin_mat('giantbodyskin'); s.m = m
        if s.o: old = s.o.data
        d_ = bpy.data.meshes.new(name); d_.vertices.add(n); d_.vertices.foreach_set('co', X.astype(np.float32).ravel()); d_.loops.add(F.size); d_.loops.foreach_set('vertex_index', F.astype(np.int32).ravel()); d_.polygons.add(len(F)); d_.polygons.foreach_set('loop_start', np.arange(0, F.size, 4, dtype=np.int32)); d_.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); d_.update(calc_edges=True); d_.materials.append(m)
        for i, nm in enumerate(('fib', 'wri', 'vein', 'ao', 'joint', 'mat', 'big', 'fine')): d_.attributes.new(nm, 'FLOAT', 'POINT').data.foreach_set('value', np.asarray(A[i], np.float32))
        d_.attributes.new('rest', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', (r0 * HS).astype(np.float32).ravel())
        if s.o: s.o.data = d_; bpy.data.meshes.remove(old)
        else: s.o = bpy.data.objects.new(name, d_); bpy.context.scene.collection.objects.link(s.o); s.o.parent = s.parent
        s.J = {k: ((a - s.headM[:3, 3]) * HS, (b - s.headM[:3, 3]) * HS) for k, (a, b) in s.rig.J.items()}; return s.o

# ---------------------------------------------------------------- the moving hand
class Hand:
    """H = Hand(side): .pose(wrist=4x4 (sculpture -> world, scale inside), curl=4 lists of 4 degrees, spread=4 degrees, thumb=3, fore=(up, side) degrees of the forearm) ; .tip(i) = world place of a finger tip ; .reach({i: world point}) finds the curls"""
    def __init__(s, side=1, m=None, name=None):
        s.side = side; s.me = load('hand' + ('R' if side > 0 else 'L'), lambda: hand(side)); s.o = put(name or f'gianthand{side}', s.me, m or skin_mat('giantskin_hand')); s.X0 = shape(s.me); s.FJ = finger_joints(SPIDER, side); s.bi = s.me['bi']; s.c0 = [np.array(q, float) for q in SPIDER['curl']]; s.sp0 = np.array(SPIDER['spread'], float); s.t0 = np.array(SPIDER['thumb'], float); s.nb = len(s.me['bones']); s.T3 = s.me['F']; s.cur = None; s.W = np.eye(4)
    @staticmethod
    def _R(ax, a, p):
        ax = nrm(ax); K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); R = np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K; M = np.eye(4); M[:3, :3] = R; M[:3, 3] = p - R @ p; return M
    def fk(s, curl=None, spread=None, thumb=None, fore=(0, 0)):
        B = {}; curl = s.c0 if curl is None else curl; spread = s.sp0 if spread is None else spread; thumb = s.t0 if thumb is None else thumb; B['palm'] = np.eye(4)
        for i in range(4):
            a = math.radians(s.sp0[i]); lat = np.array([math.cos(a) * s.side, math.sin(a), 0.]) * s.side; M = s._R((0, 0, 1), math.radians(spread[i] - s.sp0[i]) * s.side, s.FJ[i][0])
            for k in range(4): M = M @ s._R(lat, math.radians(curl[i][k] - s.c0[i][k]), s.FJ[i][k]); B[f'f{i}{k}'] = M
        a = math.radians(-SPIDER['tspread']); lat = np.array([math.cos(a) * s.side, math.sin(a), 0.]) * s.side; M = np.eye(4)
        for k in range(3): M = M @ s._R(lat, math.radians(thumb[k] - s.t0[k]), s.FJ[4][k]); B[f't{k}'] = M
        B['fore'] = s._R((1, 0, 0), math.radians(fore[0]), np.zeros(3)) @ s._R((0, 0, 1), math.radians(fore[1]), np.zeros(3)); return B
    def tips(s, B, W=None):
        W = s.W if W is None else W; L = [B[f'f{i}3'] @ np.r_[s.FJ[i][4], 1] for i in range(4)] + [B['t2'] @ np.r_[s.FJ[4][3], 1]]; return [(W @ q)[:3] for q in L]
    def pose(s, wrist, curl=None, spread=None, thumb=None, fore=(0, 0)):
        s.W = np.asarray(wrist, float); s.B = s.fk(curl, spread, thumb, fore); X = SC.move(s.me, {k: v for k, v in s.B.items()}, V=s.X0); s.o.data.vertices.foreach_set('co', X.astype(np.float32).ravel()); s.o.data.update()
        from mathutils import Matrix; s.o.matrix_world = Matrix(s.W.tolist()); return s.tips(s.B)
    def reach(s, wrist, goals, guess=None, keep=.02):
        """curls and spreads that put the tips of the fingers i on the points goals[i]"""
        from scipy.optimize import least_squares
        W = np.asarray(wrist, float); sc_ = np.linalg.norm(W[:3, 0]); c = [q.copy() for q in (guess[0] if guess else s.c0)]; sp = (guess[1] if guess else s.sp0).copy()
        for i, g in goals.items():
            x0 = np.r_[c[i], sp[i]]; r0 = np.r_[s.c0[i], s.sp0[i]]
            def f(x): cc = [q for q in c]; cc[i] = x[:4]; ss = sp.copy(); ss[i] = x[4]; t = s.tips(s.fk(cc, ss), W)[i]; return np.r_[(t - g) / sc_, (x - r0) * keep * np.array([.25, .25, .3, .4, .5])]
            q = least_squares(f, x0, bounds=([-75, -5, -5, -5, -40], [70, 105, 90, 70, 40]), max_nfev=40).x; c[i] = q[:4]; sp[i] = q[4]
        return c, sp
def world(p, rx=0.0, ry=0.0, rz=0.0, k=8.0):
    """4x4: sculpture -> world"""
    import human as HU; M = np.eye(4); M[:3, :3] = HU.rot(rx, ry, rz) * k; M[:3, 3] = p; return M
# ---------------------------------------------------------------- second hand: a REAL human hand, starved and pulled long. Same use as Hand (3 joints per finger instead of 4)
class Hand2:
    """h = Hand2(side): space = wrist at 0, fingers to -y, back of the hand +z, thumb on -x for side 1. .pose(W, curl=[(mcp, pip, dip)]*4, spread=4, thumb=3, fore=(up, side)) -> finger tips (index..little, thumb); .reach(W, {finger: point})"""
    LONG = (2.9, 3.0, 2.5); REST = [(-26, 58, 34)] * 4
    def __init__(s, side=1, levels=4, m=None, nail=True, name=None):
        import bpy, human as HU
        s.side = side; M = HU.Human(**FACE); R = HU.Rig(M); nm = R.names; J = {n: (R.h[i].copy(), R.t[i].copy()) for i, n in enumerate(nm)}; f = M.faces('body'); hb = [i for i, n in enumerate(nm) if n.endswith('.L') and n.startswith(('finger', 'metacarpal', 'wrist', 'lowerarm'))]; f = f[(R.W[:, hb].sum(1)[f] > .5).all(1)]; u, fc = HU.compact(M.v, f)
        W0 = J['wrist.L'][0]; d = nrm(J['finger3-1.L'][0] - W0); up = nrm(np.cross(d, J['finger2-1.L'][0] - J['finger5-1.L'][0])); lx = np.cross(up, -d) * -1; A = np.stack([lx, -d, np.cross(lx, -d)], 1)                                  # columns: thumb side, back to the elbow, back of the hand
        if (np.cross(lx, -d) @ up) < 0: A[:, 0] *= -1; A[:, 2] = np.cross(A[:, 0], A[:, 1])
        to = lambda p: ((p - W0) @ A) * HS; V0 = to(M.v[u]); JJ = {n: (to(a), to(b)) for n, (a, b) in J.items() if n.endswith('.L')}; flip = np.array([1., 1, 1]); fin = [2, 3, 4, 5]
        if JJ['finger1-3.L'][0][0] * side > 0: flip = np.array([-1., 1, 1])
        V0 = V0 * flip; JJ = {n: (a * flip, b * flip) for n, (a, b) in JJ.items()}
        if (flip[0] < 0): fc = fc[:, ::-1]
        # joints of every finger in the resting hand, and the groups of the skin
        s.J0 = [[JJ[f'finger{i}-1.L'][0], JJ[f'finger{i}-2.L'][0], JJ[f'finger{i}-3.L'][0], JJ[f'finger{i}-3.L'][1]] for i in fin + [1]]; grp = [f'f{i}{k}' for i in range(5) for k in range(3)] + ['palm', 'fore']; G = np.zeros((len(u), len(grp)), np.float32)
        for i, n in enumerate(nm):
            w = R.W[u, i]
            if w.max() < 1e-4: continue
            g = f'f{fin.index(int(n[6]))}{int(n[8]) - 1}' if n.startswith('finger') and n[6] != '1' and n.endswith('.L') else f'f4{int(n[8]) - 1}' if n.startswith('finger1') and n.endswith('.L') else 'fore' if n.startswith(('lowerarm', 'upperarm')) else 'palm'; G[:, grp.index(g)] += w
        G /= G.sum(1)[:, None]; s.g = grp
        # pull the fingers long: every bone is stretched, the next one moves along
        L = s.LONG; s.J1 = []; T = {}
        for i in range(5):
            P = s.J0[i]; Q = [P[0]]; k_ = L if i < 4 else (1.5, 2.2, 2.1)
            for k in range(3): dd = P[k + 1] - P[k]; dn = nrm(dd); Q.append(Q[-1] + dd * k_[k]); S_ = np.eye(3) + (k_[k] - 1) * np.outer(dn, dn); T[f'f{i}{k}'] = (S_, Q[k] - S_ @ P[k])
            s.J1.append(Q)
        for g in ('palm', 'fore'): T[g] = (np.eye(3), np.zeros(3))
        X = np.zeros_like(V0)
        for j, g in enumerate(grp): S_, o = T[g]; X += G[:, j:j + 1] * (V0 @ S_.T + o)
        st = np.concatenate([X[:, :, None], np.zeros_like(X)[:, :, None]], 2); Y, F = HU.subdivide(X, fc, levels); Gs = np.stack([HU.subdivide(np.repeat(G[:, j:j + 1], 3, 1), fc, levels)[0][:, 0] for j in range(len(grp))], 1); Gs = np.clip(Gs, 0, 1); Gs /= Gs.sum(1)[:, None]; n = len(Y); T3 = SC.tris(F.astype(np.int32)); N = SC.normals(Y.astype(np.float32), T3)
        # starve it: thin between the joints, thick at the joints
        s.lat = []; dis = np.zeros(n); near = np.zeros(n); D = np.zeros((n, 3)); D[:, 1] = 1; dors = np.clip(N[:, 2], -1, 1).astype(float); fing = np.zeros(n); nailm = np.zeros(n)
        for i in range(5):
            Q = s.J1[i]; ax0 = nrm(Q[1] - Q[0]); upv = nrm(np.array([0, 0, 1.]) - ax0 * ax0[2]) if i < 4 else nrm(np.array([-side * .55, -.25, .80])); upv = nrm(upv - ax0 * (upv @ ax0)); s.lat.append(np.cross(ax0, upv)); w_ = Gs[:, [grp.index(f'f{i}{k}') for k in range(3)]].sum(1); q = w_ > .02
            if not q.any(): continue
            P = Y[q]; best = np.full(len(P), 1e9); C_ = np.zeros_like(P); S_ = np.zeros(len(P)); acc = 0; ln = [np.linalg.norm(Q[k + 1] - Q[k]) for k in range(3)]; Dn = np.zeros_like(P)
            for k in range(3):
                b = Q[k + 1] - Q[k]; t = ((P - Q[k]) @ b) / (b @ b); t = np.clip(t, -.3 if k == 0 else 0, 1.2 if k == 2 else 1); c = Q[k] + t[:, None] * b; dd = np.linalg.norm(P - c, axis=1); z_ = dd < best; best[z_] = dd[z_]; C_[z_] = c[z_]; S_[z_] = acc + t[z_] * ln[k]; Dn[z_] = nrm(b); acc += ln[k]
            js = np.array([0, ln[0], ln[0] + ln[1]]); jb = np.exp(-((S_[:, None] - js) / np.array([.75, .55, .42])) ** 2); joint_ = jb.max(1); pr = .56 + .30 * joint_ + .10 * np.exp(-((S_ - sum(ln)) / .7) ** 2); pr = 1 + (pr - 1) * smooth01(w_[q] * 1.3) * smooth01((S_ + .3) / .8); Y[q] = C_ + (P - C_) * pr[:, None]; near[q] = np.maximum(near[q], joint_ * smooth01(w_[q] * 1.5)); fing[q] = np.maximum(fing[q], w_[q]); Dn -= N[q] * (Dn * N[q]).sum(1)[:, None]; D[q] = Dn / (np.linalg.norm(Dn, axis=1)[:, None] + 1e-6); dv = (P - C_) @ upv; dors[q] = np.where(w_[q] > .5, dv / (np.linalg.norm(P - C_, axis=1) + 1e-6), dors[q])
        N = SC.normals(Y.astype(np.float32), T3); back = smooth01((dors + .1) / .6); pal = 1 - back
        for i in range(4):                                                  # tendons on the back of the hand
            a, b = np.array([s.J1[i][0][0] * .30, .5, 0]), s.J1[i][0]; t = np.clip(((Y - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1.02); c = a + t[:, None] * (b - a); dx = np.abs((Y - c)[:, 0]); dis += .13 * np.exp(-(dx / .13) ** 2) * back * smooth01((t - .02) / .2) * smooth01((1.04 - t) / .1) * (1 - smooth01(fing * 1.6)); gap = np.abs((Y - c)[:, 0]); dis -= .07 * np.exp(-((gap - .42) / .16) ** 2) * back * smooth01((t - .25) / .3) * (1 - smooth01(fing * 1.6)) * smooth01((1.0 - t) / .1)
        C = np.cross(N, D); C /= np.linalg.norm(C, axis=1)[:, None] + 1e-6; ring = SC.lines(Y, C, 3.6, .055, 7); ring2 = SC.lines(Y, C, 8.0, .03, 7); fib = SC.lines(Y, D, 5.5, .07, 8); ve = SC.ridge(Y, .85, 1.0) * back * smooth01(SC.noise(Y, .4, 2) * 2.5 + .55); big = SC.noise(Y, .35, 3); fore_ = Gs[:, grp.index('fore')]
        dis += ring * (.020 + .085 * near * (.45 + .55 * back)) + ring2 * (.008 + .030 * near) + fib * (.022 + .02 * fore_) + .045 * ve * (1 - .6 * near); s.X0 = (Y + N * dis[:, None]).astype(np.float32); sm = SC.Smooth(F, n); Vs = sm(s.X0, 14); Vb = sm(Vs, 60); N1 = SC.normals(s.X0, T3); ao = np.clip(((Vs - s.X0) * N1).sum(1) * 14, 0, 1) * .5 + np.clip(((Vb - s.X0) * N1).sum(1) * 4.5, 0, 1) * .6; ao = np.clip(ao + np.clip(-ring * near * 1.2, 0, .35), 0, 1); s.G = Gs.astype(np.float32); s.F = F
        d_ = bpy.data.meshes.new('gianthand2'); d_.vertices.add(n); d_.vertices.foreach_set('co', s.X0.ravel()); d_.loops.add(F.size); d_.loops.foreach_set('vertex_index', F.astype(np.int32).ravel()); d_.polygons.add(len(F)); d_.polygons.foreach_set('loop_start', np.arange(0, F.size, 4, dtype=np.int32)); d_.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); d_.update(calc_edges=True); d_.materials.append(m or skin_mat('giantskin_hand', s=1.5))
        tipd = np.min([np.linalg.norm(Y - s.J1[i][3], axis=1) for i in range(5)], axis=0); Aa = [fib * .6 + ring * .3, ring, ve, ao, .75 * near * back + .55 * np.exp(-(tipd / .9) ** 2), 0 * big, big, SC.noise(Y, 9., 2)]
        for i, q in enumerate(('fib', 'wri', 'vein', 'ao', 'joint', 'mat', 'big', 'fine')): d_.attributes.new(q, 'FLOAT', 'POINT').data.foreach_set('value', np.asarray(Aa[i], np.float32))
        d_.attributes.new('rest', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', Y.astype(np.float32).ravel()); s.o = bpy.data.objects.new(name or f'gianthand2_{side}', d_); bpy.context.scene.collection.objects.link(s.o); s.W = np.eye(4); s.all = [s.o]; s.nail = []
        # nails: long, ridged, broken
        if nail:
            nm_ = nail_mat(); r = np.random.default_rng(4)
            for i in range(5):
                a, b = s.J1[i][2], s.J1[i][3]; ax_ = nrm(b - a); upv = np.cross(s.lat[i], ax_); q = (Gs[:, grp.index(f'f{i}2')] > .9); rad = np.percentile(np.linalg.norm(np.cross(Y[q] - a, ax_), axis=1), 70) if q.any() else .3; ob = nail_obj(f'nail{i}', rad * 1.02, rad * (2.1 if i < 4 else 2.0), rad * (2.7 + .9 * r.random()), 20 + i, nm_); s.nail.append((ob, np.array(np.r_[np.c_[np.cross(ax_, upv), ax_, upv, b - ax_ * rad * 1.35 + upv * rad * .10], [[0, 0, 0, 1]]]))); s.all.append(ob)
        s.c0 = [np.zeros(3) for _ in range(4)]; s.sp0 = np.zeros(4); s.t0 = np.zeros(3)
    def fk(s, curl=None, spread=None, thumb=None, fore=(0, 0)):
        R_ = Hand._R; B = {'palm': np.eye(4)}; curl = s.REST if curl is None else curl; spread = np.zeros(4) if spread is None else spread; thumb = (34, 30, 26) if thumb is None else thumb
        for i in range(5):
            c = curl[i] if i < 4 else thumb; M = R_((0, 0, 1), -math.radians(spread[i]) * s.side, s.J1[i][0]) if i < 4 else np.eye(4)
            for k in range(3): M = M @ R_(s.lat[i], -math.radians(c[k]), s.J1[i][k]); B[f'f{i}{k}'] = M
        B['fore'] = R_((1, 0, 0), math.radians(fore[0]), np.zeros(3)) @ R_((0, 0, 1), math.radians(fore[1]), np.zeros(3)); return B
    def tips(s, B, W=None): W = s.W if W is None else W; return [(W @ (B[f'f{i}2'] @ np.r_[s.J1[i][3], 1]))[:3] for i in range(5)]
    def pose(s, wrist, curl=None, spread=None, thumb=None, fore=(0, 0)):
        from mathutils import Matrix
        s.W = np.asarray(wrist, float); s.B = s.fk(curl, spread, thumb, fore); X = np.zeros_like(s.X0)
        for j, g in enumerate(s.g):
            w = s.G[:, j]; q = w > .003; M = s.B[g].astype(np.float32); X[q] += w[q, None] * (s.X0[q] @ M[:3, :3].T + M[:3, 3])
        s.o.data.vertices.foreach_set('co', X.ravel()); s.o.data.update(); s.o.matrix_world = Matrix(s.W.tolist())
        for i, (o, M0) in enumerate(s.nail): o.matrix_world = Matrix((s.W @ s.B[f'f{i}2'] @ M0).tolist())
        return s.tips(s.B)
    def reach(s, wrist, goals, guess=None, keep=.02):
        from scipy.optimize import least_squares
        W = np.asarray(wrist, float); sc_ = np.linalg.norm(W[:3, 0]); c = [np.array(q, float) for q in (guess[0] if guess else s.REST)]; sp = np.array(guess[1] if guess else np.zeros(4), float)
        for i, g in goals.items():
            r0 = np.r_[s.REST[i], 0]; x0 = np.r_[c[i], sp[i]]
            def f(x): cc = list(c); cc[i] = x[:3]; ss = sp.copy(); ss[i] = x[3]; return np.r_[(s.tips(s.fk(cc, ss), W)[i] - g) / sc_, (x - r0) * keep * np.array([.25, .25, .35, .5])]
            q = least_squares(f, x0, bounds=([-85, -5, -5, -38], [80, 115, 85, 38]), max_nfev=50).x; c[i] = q[:3]; sp[i] = q[3]
        return c, sp
    def show(s, on):
        for o in s.all: o.hide_render = not on
def nail_mat():
    import bpy
    m = bpy.data.materials.new('giantnail'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; L = nt.links.new; tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (9, .8, 1); L(tc.outputs['Object'], mp.inputs[0]); n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 2.2; n.inputs['Detail'].default_value = 6; L(mp.outputs[0], n.inputs[0]); n2 = nt.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 1.6; n2.inputs['Detail'].default_value = 5; L(tc.outputs['Object'], n2.inputs[0]); r = nt.nodes.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position = .32; e[0].color = (*lin('#2a2013'), 1); e[1].position = .72; e[1].color = (*lin('#8d7c58'), 1); mx = nt.nodes.new('ShaderNodeMath'); mx.operation = 'ADD'; ml = nt.nodes.new('ShaderNodeMath'); ml.operation = 'MULTIPLY'; ml.inputs[1].default_value = .5; L(n.outputs['Fac'], mx.inputs[0]); L(n2.outputs['Fac'], mx.inputs[1]); L(mx.outputs[0], ml.inputs[0]); L(ml.outputs[0], r.inputs[0]); L(r.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .34; b.inputs['Coat Weight'].default_value = .5; bu = nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = .5; bu.inputs['Distance'].default_value = .05; L(n.outputs['Fac'], bu.inputs['Height']); L(bu.outputs[0], b.inputs['Normal']); return m
def nail_obj(name, w, back, over, seed, m, nu=26, nv=44):
    """plate over the finger tip: x = across, y = along to the tip and beyond, z = up"""
    import bpy
    r = np.random.default_rng(seed); u = np.linspace(-1, 1, nu); v = np.linspace(0, 1, nv); U, V_ = np.meshgrid(u, v, indexing='ij'); L = back + over; edge = 1 - .10 * np.abs(np.interp(u, np.linspace(-1, 1, 9), r.random(9)))[:, None] - .16 * np.abs(u)[:, None] ** 3; ln = V_ * L * edge; A = 1.25; free = np.clip((ln - back) / over, 0, 1); ww = w * (1 - .42 * free ** 1.4); X = ww * np.sin(U * A) / math.sin(A); Z = w * .92 * (np.cos(U * A) - .0) - w * .10 - .55 * over * free ** 2 * .55; ridge_ = .012 * np.interp(u, np.linspace(-1, 1, 23), r.normal(0, 1, 23))[:, None]; Z = Z + ridge_ * w / .3; Z[:, 0] -= w * .16; Y = ln - back * .62
    P = np.stack([X, Y, Z], -1); Q = P.copy(); Q[..., 2] -= w * .13; V3 = np.concatenate([P.reshape(-1, 3), Q.reshape(-1, 3)]); n = nu * nv; F = []
    for i in range(nu - 1):
        for j in range(nv - 1): a = i * nv + j; F += [(a, a + nv, a + nv + 1, a + 1), (n + a, n + a + 1, n + a + nv + 1, n + a + nv)]
    for i in range(nu - 1): a = i * nv + nv - 1; F.append((a, a + nv, n + a + nv, n + a)); a = i * nv; F.append((a, n + a, n + a + nv, a + nv))
    for j in range(nv - 1): F.append((j, j + 1, n + j + 1, n + j)); a = (nu - 1) * nv + j; F.append((a, n + a, n + a + 1, a + 1))
    d = bpy.data.meshes.new(name); d.from_pydata(V3.tolist(), [], F); d.polygons.foreach_set('use_smooth', [True] * len(F)); d.validate(); d.update(); d.materials.append(m); o = bpy.data.objects.new(name, d); bpy.context.scene.collection.objects.link(o); return o
def scalp(n=9000, seed=1):
    """points and normals where hair grows on the real head (sculpture space), plus the head as V, F (triangles) for collisions"""
    h = real_head(2); V_ = h['V'].astype(np.float32); F3 = SC.tris(h['F'].astype(np.int32)); N = SC.normals(V_, F3); line = np.interp(V_[:, 1], [-4.6, -3.4, -2.6, -1.4, -.2, .9, 2.2, 3.4, 4.9], [3.3, 2.95, 2.0, .9, .1, -1.6, -3.4, -4.3, -4.6]); ok = (V_[:, 2] > line - .15 * (np.abs(V_[:, 0]) < .5)) & (V_[:, 2] > -5); a, b, c = V_[F3[:, 0]], V_[F3[:, 1]], V_[F3[:, 2]]; ar = np.linalg.norm(np.cross(b - a, c - a), axis=1) * ok[F3].all(1); r = np.random.default_rng(seed); k = r.choice(len(F3), n, p=ar / ar.sum()); u, v = np.sqrt(r.random(n)), r.random(n); w = np.stack([1 - u, u * (1 - v), u * v], 1)[:, :, None]; P = (V_[F3[k]] * w).sum(1); Q = (N[F3[k]] * w).sum(1); return P, Q / np.linalg.norm(Q, axis=1)[:, None], V_, F3

def splat(res=.05):
    """outline of the whole giant with its arms up, as if it ran into something: (mask 0..1, x0, z0, res) in human units (1 = 10 cm)"""
    import cv2
    B = Body(1, m=1); P = {**sym(upperarm01=(0, -78, 0), lowerarm01=(0, -26, 0), upperleg01=(0, -9, 0), wrist=(0, 10, 0)), 'head': (0, 6, 0)}; v, F = B.pose(P, {**STRETCH, **{k: (1.0, 1.0) for k in ('neck01', 'neck02')}}); x, z = v[:, 0], v[:, 2]; x0, z0 = x.min() - .6, z.min() - .6; n = (int((np.ptp(x) + 1.2) / res), int((np.ptp(z) + 1.2) / res)); im = np.zeros((n[1], n[0]), np.uint8); q = np.stack([(x - x0) / res, (z - z0) / res], 1); [cv2.fillConvexPoly(im, np.int32(q[f]), 255) for f in F]; return (cv2.GaussianBlur(im, (0, 0), 1.2) / 255.0).T, x0, z0, res
