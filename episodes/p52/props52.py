# props52.py - the sleeping cap, the flashlight, the place under the bed, dust from the ceiling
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

def _stars():
    im = Image.new('RGB', (1024, 1024), '#3a5cc0'); d = ImageDraw.Draw(im); rr = np.random.default_rng(4)
    for j in range(8):
        for i in range(8):
            x, y = i * 128 + (64 if j % 2 else 0), j * 128 + 64; R = 34 if (i + j) % 2 else 22; q0 = rr.uniform(0, 6)
            for dx in (0, -1024): d.polygon([(x + dx + (R if k % 2 == 0 else R * .45) * math.sin(q0 + k * PI / 5), y + (R if k % 2 == 0 else R * .45) * math.cos(q0 + k * PI / 5)) for k in range(10)], fill='#ffe06b')
    return im
import furry as FU
class NightCap:
    """a long sleeping cap: soft tube that falls over to one side, fluffy rim, pompom; the tip swings"""
    K, NN = 22, 30
    def __init__(s, r=.47, L=1.95):
        s.R, s.L = r, L; s.r = empty('ncap', (0, -900, 0)); m, _ = _img('nightcap', _stars(), rough=.85); K, n = s.K, s.NN; F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(K - 1) for i in range(n)] + [tuple((K - 1) * n + i for i in range(n))]
        me = D.meshes.new('ncap'); me.from_pydata(s.verts(0, 0, 0)[0], [], F); uv = me.uv_layers.new(name='UVMap')
        for p in me.polygons:
            p.use_smooth = True
            if len(p.loop_indices) > 4: continue
            i0 = p.index % n; j0 = p.index // n
            for q, li in enumerate(p.loop_indices): uv.data[li].uv = ((i0 + (1 if q in (1, 2) else 0)) / n * 2, (j0 + (1 if q in (2, 3) else 0)) / K * 1.6)
        me.materials.append(m); s.me = me; s.c = D.objects.new('ncap', me); bpy.context.scene.collection.objects.link(s.c); s.c.parent = s.r; add_ink(s.c, .018)
        w = mat('#fff6e2', .9); V, G = [], []; na, nb = 40, 12
        for i in range(na):
            for j in range(nb): a_, b_ = 2 * PI * i / na, 2 * PI * j / nb; q = r + .02 + .085 * math.cos(b_); V.append((q * math.cos(a_), q * math.sin(a_), .02 + .105 * math.sin(b_))); G.append((i * nb + j, ((i + 1) % na) * nb + j, ((i + 1) % na) * nb + (j + 1) % nb, i * nb + (j + 1) % nb))
        t = D.meshes.new('ncap_rim'); t.from_pydata(V, [], G); [setattr(p, 'use_smooth', True) for p in t.polygons]; s.rim = obj('ncap_rim', t, (0, 0, 0), (0, 0, 0), s.r, w); s.pom = obj('ncap_pom', sphere_mesh(.17, 20), (0, 0, 0), (0, 0, 0), s.r, w)
        s.f = [FU.Fur(s.rim, 5200, .085, c1='#fffaf0', c2='#e9dcc4', rad=.011, seg=3, droop=.25, name='rimfur'), FU.Fur(s.pom, 3000, .13, c1='#fffaf0', c2='#e9dcc4', rad=.012, seg=4, droop=.35, name='pomfur')]
    def verts(s, az, sw, up):
        """az = to which side it falls, sw = swing of the tip, up = 1: the tip flies up (falling cap)"""
        K, n = s.K, s.NN; p = np.array([0., 0., 0.]); side = np.array([math.cos(az), math.sin(az), 0.]); z = np.array([0., 0., 1.]); out = []; fr = None; ds = s.L / (K - 1); cen = []
        for j in range(K):
            u = j / (K - 1); th = (1 - up) * 2.75 * float(np.clip((u - .16) / .50, 0, 1)) ** 1.15 + sw * u ** 1.6; d_ = side * math.sin(th) + z * math.cos(th); e2 = np.cross(z, side); e1 = np.cross(e2, d_); r_ = s.R * (1 - u) ** .80 * (1 - .10 * math.sin(u * 9)) + .055; r_ *= 1 - .13 * math.exp(-((u - .42) / .12) ** 2)
            for i in range(n): a_ = 2 * PI * i / n + az; q = 1 + .035 * math.sin(5 * a_ + 9 * u) * min(1, 3 * u); out.append(tuple(p + r_ * q * (e1 * math.cos(a_ - az) + e2 * math.sin(a_ - az))))
            cen.append(p.copy()); p = p + d_ * ds
        return out, p
    def on(s, M, T=0.0, az=.35, sw=None, up=0.0):
        s.r.matrix_world = M; sw = (.10 * math.sin(T * 5.2) + .05 * math.sin(T * 23)) if sw is None else sw; V, tip = s.verts(az, sw, up); s.me.vertices.foreach_set('co', np.asarray(V, np.float32).ravel()); s.me.update(); s.pom.location = tuple(tip); bpy.context.view_layer.update(); [f.comb(T) for f in s.f]
    def park(s): s.r.matrix_world = Matrix.Translation((0, -900, 0))
NC_ = NightCap(); import machine as MC; MC.OUT = P + '/build/'; TOR = MC.Torch('#ffcf3a', L=9., spot=True); LGT = light('AREA', (0, -900, 0), 0, (1.0, .86, .62), .7, name='lgt'); LGT.visible_camera = False; MR.recolour(BL.o)
# ---- under the bed: a low dark place with boards above, socks, bones and dust that looks back
UBX, UBY = 60.0, 0.0; UBR = empty('ub', (UBX, UBY, 0)); _fm = D.materials.get('floor') or D.materials.get('bd_floor') or mat('#5a3a26', .5); _dk = mat('#33263f', .8); _wd = mat('#54405f', .7)
rbox('ub_f', 9, 8, -.3, 0, .02, mat('#5b4668', .55), UBR, e=12, ink=0)
for i in range(9): rbox('ub_s', .46, 6.2, 0, .22, .05, _wd if i % 2 else _dk, UBR, loc=(-4.6 + 1.15 * i, .2, 3.02), e=8, ink=.02)
for x_ in (-4.3, 4.6): rbox('ub_l', .30, .30, 0, 3.05, .06, _wd, UBR, loc=(x_, 3.4, 0), e=6, ink=.025)
rbox('ub_b', 9, .14, 2.55, 3.3, .05, _dk, UBR, loc=(0, 3.55, 0), e=10, ink=.025); rbox('ub_w', 14, .1, -.2, 12, .02, mat('#6f5d9c', .8), UBR, loc=(0, 13, 0), e=10, ink=0)
for i, (x_, y_, c_) in enumerate(((1.75, .5, '#e4572e'), (-2.6, 2.2, '#3aa59b'))):
    o_ = loft('ub_k', [(-.02, .20, .34, 0), (.12, .24, .40, 0), (.26, .20, .30, .02), (.55, .15, .15, .10), (.86, .16, .16, .10), (.90, .10, .10, .10)], cloth(c_, 'kn', folds=.3), UBR, n=26, e=2.2, ink=.014); o_.location = (x_, y_, .0); o_.rotation_euler = (0, .25 * (-1) ** i, .8 + i)
_bm = mat('#efe6d0', .5)
for x_, y_, r_ in ((.7, 1.9, .5), (2.6, 2.3, -.7)):
    e_ = empty('ub_bone', (x_, y_, .16), UBR); e_.rotation_euler = (0, 0, r_); add_ink(obj('bn', cyl_mesh(.075, .72, 16, .02), (0, 0, 0), (0, PI / 2, 0), e_, _bm), .012); [add_ink(obj('bk', sphere_mesh(.13, 14), (s_ * .38, q_ * .09, 0), (0, 0, 0), e_, _bm), .012) for s_ in (-1, 1) for q_ in (-1, 1)]
def _dustie(x, y, r, c):
    e_ = empty('ub_d', (x, y, r * .9), UBR); b_ = obj('ub_db', sphere_mesh(r, 20), (0, 0, 0), (0, 0, 0), e_, mat(c, .9)); FU.Fur(b_, 1500, r * .55, c1=c, c2='#c9bfe0', rad=.012, seg=3, droop=.3, name='ub_fur')
    for s_ in (-1, 1): add_ink(obj('de', sphere_mesh(r * .30, 14), (s_ * r * .36, -r * .92, r * .18), (0, 0, 0), e_, mat('#ffffff', .2)), .008); obj('dp', sphere_mesh(r * .15, 10), (s_ * r * .36, -r * 1.18, r * .16), (0, 0, 0), e_, mat('#120d18', .3))
_dustie(1.15, -.55, .23, '#8d80a8'); _dustie(1.72, -.85, .15, '#a99cc4'); _dustie(-2.75, .4, .19, '#8d80a8')
UBA = [UBR] + list(UBR.children_recursive)
def UB(on): [setattr(o_, 'hide_render', not on) for o_ in UBA if o_.type != 'EMPTY']
_ds = np.random.default_rng(8); DST = []; _dm2 = mat('#cfc6e6', .9)
for i in range(46): o_ = obj('dst', sphere_mesh(float(_ds.uniform(.02, .06)), 8), (0, -900, 0), (0, 0, 0), None, _dm2); DST.append((o_, _ds.uniform(-1.5, 1.5), _ds.uniform(-1.0, 1.0), _ds.uniform(0, .25), _ds.uniform(.7, 1.2)))
def dust(t, c):
    for o_, x_, y_, t_, g_ in DST: u = t - t_; o_.location = (c[0] + x_ + .1 * math.sin(u * 5 + x_ * 9), c[1] + y_, c[2] - 5.5 * g_ * u * u) if u > 0 else (0, -900, 0)
def park52():
    NC_.park(); TOR.park(); LGT.data.energy = 0; UB(False); [setattr(q_[0], 'location', (0, -900, 0)) for q_ in DST]
