# winter.py: Christmas in the big town (22 Dec 2026). Snow on everything that looks up, falling snow, strings of bulbs, gifts, snowman, Santa (our own), slime, and a stovepipe that is really a nose.
import math, random; import numpy as np, bpy
from mathutils import Vector, Matrix, Euler, Quaternion
import bedroom as B; from bedroom import Kit, on_, rbox, cbox, lathe, ball, tube, curve, T, mk, place, grid, prism, torus
import toon as TN, townsfolk as TF; from toon import Kid, loft, cloth, add_ink; from studio import mat, lin, empty; from cast import grid_mesh
D = bpy.data; PI = math.pi
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(u): u = clamp(u); return u * u * (3 - 2 * u)
SKIP = ('glass', 'lamp', 'eye', 'tongue', 'gum', 'tooth', 'throat', 'hall', 'dust', 'bulb', 'sun', 'cloud', 'sky', 'pupil', 'wdoor', 'gift', 'pipe', 'slime', 'snow', 'awn', 'white_', 'star')
def snow_on(amount=1.0, col=(.80, .87, 1.0)):
    """every surface of the town that looks up turns white; steep walls stay as they are. World space, so it also works on houses that walk"""
    n = 0
    for x in D.materials:
        if not x.name.startswith(('bd_', 'bt_')) or any(k in x.name for k in SKIP) or not x.use_nodes or x.get('snowed'): continue
        nt = x.node_tree; b = nt.nodes.get('Principled BSDF')
        if b is None: continue
        N = nt.nodes.new; L = nt.links.new; I = b.inputs['Base Color']; src = I.links[0].from_socket if I.links else None; flat = tuple(I.default_value)
        ge = N('ShaderNodeNewGeometry'); se = N('ShaderNodeSeparateXYZ'); L(ge.outputs['Normal'], se.inputs[0]); no = N('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = .55; no.inputs['Detail'].default_value = 1.0; L(ge.outputs['Position'], no.inputs['Vector'])
        ma = N('ShaderNodeMath'); ma.operation = 'MULTIPLY_ADD'; ma.inputs[1].default_value = .55; L(no.outputs['Fac' if 'Fac' in no.outputs else 0], ma.inputs[0]); L(se.outputs['Z'], ma.inputs[2])
        mr = N('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; mr.inputs['From Min'].default_value = .74; mr.inputs['From Max'].default_value = .92; road = any(k in x.name for k in ('asphalt', 'line')); mr.inputs['To Max'].default_value = amount * (.86 if road else 1.0); L(ma.outputs[0], mr.inputs['Value'])
        mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; L(mr.outputs['Result'], mx.inputs['Factor']); mx.inputs['B'].default_value = (*col, 1)
        if src: L(src, mx.inputs['A'])
        else: mx.inputs['A'].default_value = flat
        L(mx.outputs['Result'], I); x['snowed'] = 1; n += 1
    return n
BC = dict(red='#ff3b30', gold='#ffc629', green='#34d058', blue='#3aa0ff', pink='#ff5fb0')
def _bm():
    out = {}
    for g in (0, 1):
        for k, c in BC.items():
            nm = f'bd_bulb_{k}{g}'; out[k, g] = D.materials.get(nm) or mk(f'bulb_{k}{g}', c, .3, .4, emit=6.0)
    return out
def bulbs(name, pts, step=.95, r=.19, parent=None, M=None, wire=True, hang=0.0):
    """a string of coloured bulbs along points (they sag a little between the points if hang > 0)"""
    m = _bm(); P = []
    for a, b in zip(pts[:-1], pts[1:]):
        a, b = Vector(a), Vector(b); n = max(2, int((b - a).length / .35)); P += [a.lerp(b, i / n) - Vector((0, 0, hang * 4 * (i / n) * (1 - i / n))) for i in range(n)]
    P.append(Vector(pts[-1])); L = [0.0]
    for a, b in zip(P[:-1], P[1:]): L.append(L[-1] + (b - a).length)
    K = Kit(name); ks = list(BC); n = max(1, int(L[-1] / step))
    for i in range(n + 1):
        s = L[-1] * i / n; j = max(0, min(len(P) - 2, int(np.searchsorted(L, s)) - 1)); f = (s - L[j]) / max(1e-6, L[j + 1] - L[j]); q = P[j].lerp(P[j + 1], f); K.add(ball(10), m[ks[i % len(ks)], (i // 1) % 2], T(q.x, q.y, q.z - .10, s=r))
    if wire: K.add(tube([tuple(q) for q in P], .035, 5), D.materials.get('bd_bt_green') or mk('bt_wire', '#1f5a35'))
    return K.make(parent) if parent is not None else K.make()
def twinkle(T_, on=1.0):
    for (k, g), x in _bm().items(): x.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = (7.5 if int(T_ * 2.4 + g) % 2 == 0 else 1.0) * on
class Snow:
    """falling snow in a box that travels with the camera; suck = part of the flakes that a mouth draws in"""
    def __init__(s, n=420, box=(44, 44, 30), seed=5):
        m = mk('snowflake', '#ffffff', .9, .1, emit=.55); K = Kit('snowflake'); K.add(ball(8), m); me = K.mesh(); s.o = [place('snowflake', me) for _ in range(n)]; s.r = np.random.default_rng(seed).random((n, 6)); s.box = np.array(box, float); s.off()
        for o in s.o: o.rotation_mode = 'QUATERNION'
    def off(s):
        for o in s.o: o.location = (0, -900, 0)
    def set(s, T_, c, fall=4.6, wind=(1.0, .3), suck=0.0, mouth=None, away=(1, 0, 0), blow=0.0):
        c = np.array(c, float); L = s.box; n = len(s.o); ns = int(n * min(.75, suck * .8)); P = s.r[:, :3] * L; P = P + np.array([wind[0] * T_, wind[1] * T_, -fall * T_])[None] * (.75 + .5 * s.r[:, 3:4]); P[:, 0] += .5 * np.sin(T_ * 1.3 + s.r[:, 4] * 20); P = np.mod(P - (c - L / 2), L) + (c - L / 2)
        sz = .045 + .075 * s.r[:, 5]; aw = Vector(away).normalized()
        for i, o in enumerate(s.o):
            if i < ns and mouth is not None:                               # streaks that fly into the mouth
                q = (T_ * (1.3 + .9 * s.r[i, 3]) + s.r[i, 4]) % 1.0; an = 2 * PI * s.r[i, 0]; ra = 3 + 17 * s.r[i, 1]; side = aw.cross(Vector((0, 0, 1))).normalized(); st = Vector(mouth) + aw * (14 + 22 * s.r[i, 2]) + side * ra * math.cos(an) + Vector((0, 0, 1)) * ra * .55 * math.sin(an)
                p = st.lerp(Vector(mouth), q ** 1.7); d = (Vector(mouth) - p); o.location = p if p.z > .1 else (0, -900, 0); o.rotation_quaternion = d.to_track_quat('X', 'Z') if d.length > .1 else Quaternion(); k = float(sz[i]) * (1 + suck); o.scale = (k * (4 + 9 * q), k * .5, k * .5)
            else: o.location = P[i]; o.scale = (float(sz[i]),) * 3
    def clear(s, p, r=9.0):
        """flakes close to the lens would be big white blobs: they get smaller the closer they are"""
        p = Vector(p)
        for o in s.o:
            d = (o.location - p).length
            if d < r: o.scale = tuple(q * max(0.0, (d - 2.0) / (r - 2.0)) for q in o.scale)
GC = (('red', '#e0282f', '#fff3d6'), ('green', '#1f9d55', '#ffd23f'), ('blue', '#2d6fd6', '#ffffff'), ('gold', '#ffc02e', '#d3202c'), ('pink', '#ff6fb5', '#6a3fb0'), ('purple', '#7a48c9', '#ffd23f'))
def gift_mesh(k):
    nm, a, b = GC[k % len(GC)]; me = D.meshes.get(f'gift_{nm}')
    if me: return me
    m1, m2 = mk(f'gift_{nm}', a, .42, .45), mk(f'gift_{nm}_r', b, .35, .5); K = Kit(f'gift_{nm}'); h = (1.5, 1.1, 1.9)[k % 3]; A = on_(K, T(0, 0, 0)); A(rbox(1.7, 1.7, h, .10, 2), m1, 0, 0, h / 2); A(rbox(1.80, 1.80, .32, .06, 1), m1, 0, 0, h - .12)
    A(rbox(.34, 1.84, h + .06, .04, 1), m2, 0, 0, h / 2); A(rbox(1.84, .34, h + .06, .04, 1), m2, 0, 0, h / 2)
    for q in (-1, 1): A(ball(14), m2, q * .36, 0, h + .26, s=(.40, .20, .26))
    A(ball(12), m2, 0, 0, h + .20, s=.17); me = K.mesh(); me.name = f'gift_{nm}'; return me
def gifts(n): return [place(f'giftbox{i}', gift_mesh(i)) for i in range(n)]
def snowman(name='snowman'):
    """returns (root, head): the head can fly away"""
    sn = mk('snowball', '#f4f8ff', .9, .1); co = mk('snowcoal', '#1d1b22', .6); ca = mk('snowcarrot', '#ff8a24', .6); sc = mk('snowscarf', '#d3202c', .85); R = empty(name, (0, 0, 0)); H_ = empty(name + '_h', (0, 0, 3.05), R); K = Kit(name); A = on_(K, T(0, 0, 0)); A(ball(30), sn, 0, 0, .95, s=(1.35, 1.35, 1.15)); A(ball(28), sn, 0, 0, 2.35, s=(.98, .98, .88)); [A(ball(10), co, 0, -.93 + .05 * i, 2.1 + .32 * i, s=.09) for i in range(3)]
    A(lathe([(.0, -.12), (.80, -.12), (.86, 0), (.80, .14), (.0, .14)], 26), sc, 0, 0, 2.98); K.make(R); K = Kit(name + 'h'); A = on_(K, T(0, 0, 0)); A(ball(28), sn, 0, 0, .52, s=(.74, .74, .68)); [A(ball(12), co, q * .25, -.62, .72, s=.105) for q in (-1, 1)]; A(lathe([(0, 0), (.13, 0), (.0, .95)], 12), ca, 0, -.60, .50, rx=PI / 2 + .05)
    for i in range(6): a = -.55 + 1.1 * i / 5; A(ball(8), co, .62 * math.sin(a) * .7, -.66 + .06 * abs(a), .22 + .10 * a * a * 2, s=.055)
    K.make(H_); return R, H_
class Pipe:
    """a stovepipe that bends like a trunk: open at the end, rings along it, and a bulge that can travel inside"""
    def __init__(s, r=1.12, n=30, rings=46, col='#6b4a86', col2='#4b3263'):
        s.r, s.n, s.R = r, n, rings; I = 6; RR = rings + I; F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(RR - 1) for j in range(n)] + [tuple((RR - 1) * n + j for j in range(n))]; me = D.meshes.new('pipe'); me.from_pydata([(0, 0, -k * .01) for k in range(RR * n)], [], F)
        m1, m2, m3 = mk('pipe', col, .42, .45), mk('pipe2', col2, .42, .45), mk('pipein', '#120a18', .9, .1); [me.materials.append(x) for x in (m1, m2, m3)]; s.I = I
        for k, p in enumerate(me.polygons): p.use_smooth = True; i = min(RR - 1, k // n); p.material_index = 2 if i >= rings else (1 if i % 9 in (0, 1) or i >= rings - 4 else 0)
        s.me = me; s.o = D.objects.new('pipe', me); bpy.context.scene.collection.objects.link(s.o); add_ink(s.o, .05)
    def show(s, on):
        for o in [s.o] + list(s.o.children): o.hide_render = not on
    def set(s, pts, side, bulge=None, amp=.75, wob=0.0, T_=0.0):
        """pts = world points of the path, side = a direction across it; bulge = place 0..1 of the lump"""
        P = [Vector(p) for p in pts]; m = len(P) - 1; g = lambda j: P[max(0, min(m, j))]; C = []
        for k in range(s.R): x = m * k / (s.R - 1); i = min(m - 1, int(x)); f = x - i; a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2); C.append(.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3))
        C = np.array(C); tg = np.gradient(C, axis=0); tg /= np.linalg.norm(tg, axis=1)[:, None]; X = np.array(Vector(side).normalized())[None] - tg * (tg @ np.array(Vector(side).normalized()))[:, None]; X /= np.linalg.norm(X, axis=1)[:, None]; Y = np.cross(tg, X); u = np.linspace(0, 1, s.R); r = s.r * np.ones(s.R); k = np.arange(s.R); r *= 1 + .10 * np.isin(k % 9, (0, 1)); r[-4:] *= 1.22; r *= 1 + wob * np.sin(u * 14 - T_ * 18)
        if bulge is not None: r *= 1 + amp * np.exp(-((u - bulge) / .085) ** 2)
        a = np.linspace(0, 2 * PI, s.n, endpoint=False); V = C[:, None] + r[:, None, None] * (np.cos(a)[None, :, None] * X[:, None] + np.sin(a)[None, :, None] * Y[:, None]); inner = [C[-1 - 0] + (r[-1] * f_) * (np.cos(a)[:, None] * X[-1] + np.sin(a)[:, None] * Y[-1]) + tg[-1] * h_ for f_, h_ in ((.86, .02), (.80, -.15), (.79, -.7), (.79, -1.3), (.78, -2.0), (.4, -2.1))]
        s.me.vertices.foreach_set('co', np.concatenate([V, np.array(inner)]).astype(np.float32).ravel()); s.me.update(); s.tip, s.dir, s.C = Vector(C[-1]), Vector(tg[-1]), C; return s.tip
def _hat(parent, red, fur):
    e = empty('santa_hat', (0, 0, 0), parent); K = Kit('santahat'); C = [(0, 0, 1.12), (0, .02, 1.45), (.05, .10, 1.80), (.18, .24, 2.08), (.42, .34, 2.22), (.70, .38, 2.16), (.90, .36, 1.94)]; R = [.70, .68, .56, .40, .28, .19, .12]; n = 28; rows = []
    for k, (c, r) in enumerate(zip(C, R)):
        t = (Vector(C[min(k + 1, 6)]) - Vector(C[max(k - 1, 0)])).normalized(); x = Vector((1, 0, 0)) - t * t.x; x = x.normalized() if x.length > .1 else Vector((0, 0, -1)); y = t.cross(x); rows.append([tuple(Vector(c) + x * r * math.cos(a) + y * r * math.sin(a)) for a in np.linspace(0, 2 * PI, n, endpoint=False)])
    P = [[rows[k][j] for k in range(7)] for j in range(n)]; K.add(grid(P, True), red); [K.add(ball(14), fur, T(.68 * math.sin(a), -.68 * math.cos(a), 1.12, s=(.20, .20, .19))) for a in np.linspace(0, 2 * PI, 17, endpoint=False)]; K.add(ball(20), fur, T(.96, .36, 1.78, s=.25)); o = K.make(e); return e
def santa():
    red = cloth('#cf1f2b', 'santa_red', folds=0.4); fur = cloth('#fbfaf4', 'santa_fur', folds=0.7, scale=12.0); blk = mat('#1b1a20', .32, .5); gold = mat('#f3b62b', .25, metal=.7); wh = mat('#fdfcf8', .75)
    slv = TF.two_tone('santa_slv', '#cf1f2b', '#fbfaf4', split=.84, rough=.86); pan = TF.two_tone('santa_pants', '#cf1f2b', '#1b1a20', split=.60, rough=.5); bly = .34
    k = Kid('santa', dict(skin='#f3b08c', shirt='#cf1f2b', pants='#cf1f2b', shirt_m=red, sleeve_m=slv, pants_m=pan, sleeve=.90, belly=bly, arm_w=.52, shoes='#1b1a20', brow='#f3f1ea', head=1.16), 1.06); B_ = k.body; N = k.neck
    f = lambda z: float(np.interp(z, (0, .35, .7, 1.05, 1.4, 1.7, 2.0), (0, .7, 1.0, .8, .3, 0, 0))); fy = lambda z: -(.5 + 1.8 * bly * f(z))
    loft('santa_belt', [(z, x, .5 + bly * f(z) + d, -bly * f(z) * .8) for z, x, d in ((.46, 1.0, -.01), (.48, 1.045, .045), (.76, 1.045, .045), (.78, 1.0, -.01))], blk, B_, n=52, e=9, ink=.016); TF.plate('santa_buckle', [(-.26, .44), (.26, .44), (.26, .82), (-.26, .82)], fy(.62) - .05, gold, B_, ink=.014, th=.05); TF.plate('santa_buckle2', [(-.15, .53), (.15, .53), (.15, .73), (-.15, .73)], fy(.62) - .09, blk, B_, ink=0, th=.03)
    loft('santa_hem', [(-.16, 1.0, .52, 0), (-.14, 1.07, .585, 0), (.08, 1.07, .60, -.02), (.10, 1.0, .54, -.02)], fur, B_, n=52, e=8, ink=.018)
    nz = 20; V = [(x, fy(z) - .045 + .03 * abs(x), z) for z in np.linspace(.10, 1.98, nz) for x in (-.17, -.09, 0, .09, .17)]; st = grid_mesh('santa_strip', V, 5, nz, fur, B_); md = st.modifiers.new('th', 'SOLIDIFY'); md.thickness = .05
    for sx in (-1, 1):                                                     # beard round the mouth, never over it
        for a, z, r in ((1.30, .62, .17), (1.16, .42, .21), (.98, .22, .24), (.76, .05, .25), (.50, -.08, .25), (.24, -.16, .25), (1.05, .02, .21), (.70, -.20, .24), (.34, -.38, .25)): TF.ball('santa_beard', r, TF.on_head(sx * a, z, .60), wh, N, (1, .8, 1.05), ink=.012)
        TF.tube('santa_mu', [TF.on_head(sx * a, z, TF.HR + .075) for a, z in ((.02, .505), (.18, .485), (.36, .455), (.54, .44), (.70, .46))], .085, wh, N, ink=.012, taper=(.9, 1.15, 1.1, .8, .35))
    TF.ball('santa_beard', .27, TF.on_head(0, -.22, .58), wh, N, (1, .8, 1.05), ink=.012); TF.ball('santa_beard', .22, TF.on_head(0, -.50, .60), wh, N, (1, .8, 1.1), ink=.012); k.fc.mdy = 40.0
    k.hat = _hat(N, red, fur); gm = mk('slime', '#6fdc2f', .12, .8, emit=.12); k.slime = []
    for i, (p, s_) in enumerate((((0, -.05, 1.20), (.72, .72, .20)), ((-.35, -.52, 1.02), (.20, .12, .34)), ((.42, -.46, .98), (.16, .12, .46)), ((.60, -.10, .85), (.12, .18, .42)), ((-.62, .02, .8), (.12, .2, .5)))): o = place(f'slime{i}', _slime(gm), N, T(*p, s=s_)); k.slime.append(o)
    for i, (p, s_) in enumerate((((-.62, -.30, 2.02), (.46, .40, .16)), ((.66, -.2, 2.02), (.42, .42, .15)), ((-.45, -.72, 1.45), (.20, .14, .52)), ((.30, -1.02, 1.0), (.26, .14, .42)), ((.62, -.86, .72), (.14, .12, .44)))): o = place(f'slimeb{i}', _slime(gm), B_, T(*p, s=s_)); k.slime.append(o)
    k.goo = lambda on: [setattr(o, 'hide_render', not on) for o in k.slime]; k.goo(False); k.fc.last = None; k.fc.draw(dict(mc=.6)); return k
_SL = {}
def _slime(gm):
    if 'm' not in _SL or _SL['m'].name not in D.meshes: K = Kit('slimeblob'); K.add(ball(18), gm); _SL['m'] = K.mesh()
    return _SL['m']
