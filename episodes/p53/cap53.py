# the sleeping cap of the Tall Man (from p52)
def _img(name, im, k=0.0, rough=.5):
    f = f'{P}/build/{name}.png'; im.save(f); m = D.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; t = nt.nodes.new('ShaderNodeTexImage'); t.image = D.images.load(f, check_existing=False); nt.links.new(t.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough
    if k: nt.links.new(t.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = k
    return m, t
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
NC_ = NightCap()
