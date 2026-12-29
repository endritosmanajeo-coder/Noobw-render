# props51.py - New Year's Eve: party hats, confetti, an alarm clock with real red numbers, kiss marks
from PIL import Image, ImageDraw, ImageFont
import townsfolk as TF
def _img(name, im, k=0.0, rough=.5):
    f = f'{P}/build/{name}.png'; im.save(f); m = D.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; t = nt.nodes.new('ShaderNodeTexImage'); t.image = D.images.load(f, check_existing=False); nt.links.new(t.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough
    if k: nt.links.new(t.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = k
    return m, t
def _cone(name, r, h, m, parent, n=40, k=8):
    V = [(r * (1 - j / k) * math.cos(2 * PI * i / n) + 0, r * (1 - j / k) * math.sin(2 * PI * i / n), h * j / k) for j in range(k + 1) for i in range(n)]; F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(k) for i in range(n)]; me = D.meshes.new(name); me.from_pydata(V, [], F); uv = me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        i0 = p.index % n; j0 = p.index // n
        for q, li in enumerate(p.loop_indices): uv.data[li].uv = ((i0 + (1 if q in (1, 2) else 0)) / n, (j0 + (1 if q in (2, 3) else 0)) / k)
        p.use_smooth = True
    me.materials.append(m); o = D.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.parent = parent; add_ink(o, .016); return o
PI = math.pi
def _wrap(c1, c2, seed):
    im = Image.new('RGB', (512, 256), c1); d = ImageDraw.Draw(im)
    if seed % 2: [d.polygon([(x, 0), (x + 32, 0), (x + 96, 256), (x + 64, 256)], fill=c2) for x in range(-128, 512, 64)]
    else: [d.ellipse((x + (32 if (y // 48) % 2 else 0) - 11, y - 11, x + (32 if (y // 48) % 2 else 0) + 11, y + 11), fill=c2) for x in range(0, 512, 64) for y in range(16, 256, 48)]
    return im
class Hat:
    def __init__(s, c1, c2, seed, r=.42, h=.98):
        s.r = empty('hat', (0, -900, 0)); m, _ = _img(f'hat{seed}', _wrap(c1, c2, seed)); s.c = _cone('hat_c', r, h, m, s.r); g = mat('#ffd23a', .4)
        for i in range(12): a = 2 * PI * i / 12; o = obj('hat_f', sphere_mesh(.075, 12), (r * math.cos(a), r * math.sin(a), .02), (0, 0, 0), s.r, g); add_ink(o, .008)
        rr = np.random.default_rng(seed)
        for i in range(16): v = Vector(rr.normal(0, 1, 3)).normalized() * .10; o = obj('hat_p', sphere_mesh(.075, 10), (v.x, v.y, h + .04 + v.z), (0, 0, 0), s.r, g)
    def on(s, M): s.r.matrix_world = M
    def park(s): s.r.matrix_world = Matrix.Translation((0, -900, 0))
HT = dict(w=Hat('#ff4d5e', '#ffe06b', 1), mom=Hat('#2aa7d8', '#fff3df', 2), dad=Hat('#58c26a', '#ffe06b', 3), tm=Hat('#b06be0', '#ffe06b', 5), gh=Hat('#ff7ab8', '#fff3df', 4))
# ---- confetti: every piece has its own way through the air
_rc = np.random.default_rng(21); NC = 230; _cm = [mat(c, .45) for c in ('#ff4d5e', '#ffd23a', '#2aa7d8', '#58c26a', '#b06be0', '#ff8fb0')]; CF = []
for i in range(NC):
    me = D.meshes.new('conf'); a, b_ = _rc.uniform(.05, .085), _rc.uniform(.09, .16); me.from_pydata([(-a, 0, -b_), (a, 0, -b_), (a, 0, b_), (-a, 0, b_)], [], [(0, 1, 2, 3)]); me.materials.append(_cm[i % 6]); o = D.objects.new('conf', me); bpy.context.scene.collection.objects.link(o); CF.append(o)
_cv = _rc.normal(0, 1, (NC, 3)); _cu = _rc.random((NC, 6))
def confetti(T, t0, src, v0=9.0, spread=.6, box=None, floor=.03):
    """from t0: shot up out of the points src, then they flutter down; box = (x0, x1, y0, y1, z1): a quiet rain of them"""
    for i, o in enumerate(CF):
        q = _cu[i]
        if box: x0, x1, y0, y1, z1 = box; per = 3.2 + q[3] * 1.6; z = z1 - ((T * (.9 + .5 * q[4]) * 1.15 + q[2] * z1 * 2) % (z1 + .5)); o.location = (x0 + (x1 - x0) * q[0] + .25 * math.sin(T * 2.4 + 9 * q[5]), y0 + (y1 - y0) * q[1] + .2 * math.cos(T * 2.0 + 7 * q[2]), max(floor, z))
        else:
            t = T - t0
            if t < 0: o.location = (0, -900, 0); continue
            s_ = src[i % len(src)]; d = Vector((s_[3] + spread * _cv[i][0], s_[4] + spread * _cv[i][1], s_[5] + .45 * abs(_cv[i][2]))); v = v0 * (.55 + .7 * q[0]); dr = 2.3; g = 2.1 + 1.2 * q[1]; f = (1 - math.exp(-dr * t)) / dr; z = s_[2] + d.z * v * f - g * (t - f) ; o.location = (s_[0] + d.x * v * f + .22 * math.sin(T * 3 + 9 * q[5]) * min(1, t), s_[1] + d.y * v * f, max(floor, z))
        if (o.location - cam.location).length < 2.6: o.location = (0, -900, 0)
        w = 5 + 7 * q[4]; o.rotation_euler = (T * w + 6 * q[5], T * w * .6 + 6 * q[2], 6 * q[3])
# ---- the alarm clock: a red digital one, the numbers glow
_SEG = {'0': 'abcdef', '1': 'bc', '2': 'abged', '3': 'abgcd', '4': 'fgbc', '5': 'afgcd', '6': 'afgecd', '7': 'abc', '8': 'abcdefg', '9': 'abcdfg'}
def _digits(s):
    im = Image.new('RGB', (960, 300), '#16060a'); d = ImageDraw.Draw(im); x = 40
    for ch in s:
        if ch == ':': [d.rounded_rectangle((x + 6, y, x + 30, y + 24), 6, fill='#ff3a2e') for y in (105, 175)]; x += 48; continue
        w, h, t = 104, 220, 24; y = 40; R = dict(a=(x + t, y, x + w - t, y + t), b=(x + w - t, y + t * .6, x + w, y + h / 2 - 4), c=(x + w - t, y + h / 2 + 4, x + w, y + h - t * .6), d=(x + t, y + h - t, x + w - t, y + h), e=(x, y + h / 2 + 4, x + t, y + h - t * .6), f=(x, y + t * .6, x + t, y + h / 2 - 4), g=(x + t, y + h / 2 - t / 2, x + w - t, y + h / 2 + t / 2))
        for k, q in R.items(): d.rounded_rectangle(q, 9, fill='#ff3a2e' if k in _SEG[ch] else '#2c0b10')
        x += w + 26
    return im
CLK = empty('clk', (0, -900, 0)); rbox('clk_b', 1.02, .30, -.40, .40, .12, mat('#2b2433', .4), CLK, e=9, ink=.022); rbox('clk_f', .93, .02, -.31, .31, .03, mat('#0f0a12', .3), CLK, loc=(0, -.30, 0), e=9, ink=.008); _dm, _dt = _img('dig', _digits('11:59:50'), 2.6, .3); _di = {}
for s_ in ['11:59:%02d' % k for k in range(50, 60)] + ['12:00:0%d' % k for k in range(0, 10)]: f = f'{P}/build/dig_{s_.replace(":", "")}.png'; _digits(s_).save(f); _di[s_] = D.images.load(f, check_existing=False)
_me = D.meshes.new('clk_d'); _me.from_pydata([(-.86, -.335, -.27), (.86, -.335, -.27), (.86, -.335, .27), (-.86, -.335, .27)], [], [(0, 1, 2, 3)]); _uv = _me.uv_layers.new(name='UVMap'); [setattr(_uv.data[i], 'uv', q) for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; _me.materials.append(_dm); _o = D.objects.new('clk_d', _me); bpy.context.scene.collection.objects.link(_o); _o.parent = CLK
for x_ in (-.62, .62): add_ink(obj('clk_l', cyl_mesh(.09, .22, 14, .02), (x_, 0, -.48), (0, 0, 0), CLK, mat('#ffd23a', .4)), .012)
def clock(s, loc, rot=(0, 0, 0), k=1.0): _dt.image = _di[s]; CLK.location = loc; CLK.rotation_euler = rot; CLK.scale = (k,) * 3
CKR = light('AREA', (0, -900, 0), 0, (1.0, .16, .10), 1.2, name='clk_r'); CKR.visible_camera = False
# ---- a big lipstick kiss
def _inside(p, poly):
    x, z = p; c = False; n = len(poly)
    for i in range(n):
        (x1, z1), (x2, z2) = poly[i], poly[(i + 1) % n]
        if (z1 > z) != (z2 > z) and x < (x2 - x1) * (z - z1) / (z2 - z1 + 1e-12) + x1: c = not c
    return c
def _lips():
    """two lips as a fine net that lies down on his skull (projected onto the real shape)"""
    up = [(-1, .02), (-.72, .26), (-.36, .46), (-.13, .40), (0, .30), (.13, .40), (.36, .46), (.72, .26), (1, .02), (.6, .08), (.25, .07), (0, .03), (-.25, .07), (-.6, .08)]; lo = [(-.94, -.03), (-.6, .0), (-.25, -.01), (0, -.05), (.25, -.01), (.6, .0), (.94, -.03), (.66, -.32), (.34, -.50), (0, -.56), (-.34, -.50), (-.66, -.32)]; h = .035; V, F, ix = [], [], {}
    def v(i, j):
        if (i, j) not in ix: ix[(i, j)] = len(V); V.append((i * h * .5, 0, j * h * .5))
        return ix[(i, j)]
    for i in range(-30, 30):
        for j in range(-18, 16):
            if any(_inside(((i + .5) * h, (j + .5) * h), q) for q in (up, lo)): F.append((v(i, j), v(i + 1, j), v(i + 1, j + 1), v(i, j + 1)))
    me = D.meshes.new('kiss'); me.from_pydata(V, [], F); me.materials.append(mat('#e0245e', .5)); o = D.objects.new('kiss', me); bpy.context.scene.collection.objects.link(o); [setattr(p_, 'use_smooth', True) for p_ in me.polygons]
    m = o.modifiers.new('w', 'SHRINKWRAP'); m.target = TM.o['head']; m.wrap_method = 'PROJECT'; m.use_project_y = True; m.use_negative_direction = True; m.use_positive_direction = True; m.offset = .016; return o
KS = [_lips() for _ in range(3)]
def park51():
    for h_ in HT.values(): h_.park()
    for o in CF + [CLK] + KS: o.matrix_world = Matrix.Translation((0, -900, 0)); o.hide_render = False
    for o in KS: o.hide_render = True
    CKR.data.energy = 0
