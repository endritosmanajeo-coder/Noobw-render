# props.py - the small things of this story: the box with the ?, rain, stars, a street clock, the sun behind the giant, running shoes, the light in the sunglasses
from cast import obj, sphere_mesh, cyl_mesh, rbox
BX = empty('box', (0, -900, 0)); rbox('bx', .42, .42, -.42, .42, .05, mat('#f2a541', .5), BX, e=9, ink=.018); _bm = MC.glow_mat('bx_q', MC.t_box(4), .35)
for a_ in (0, PI / 2, PI, -PI / 2): o_ = MC.panel('bx_p', .80, .80, _bm, BX, (.425 * math.sin(a_), -.425 * math.cos(a_), 0)); o_.rotation_euler = (0, 0, a_)
rbox('bx_l', .445, .445, .36, .45, .03, mat('#fff1d0', .5), BX, e=9, ink=.012)
RN = []; _rm = mat('#d6efff', .05, .9); _rs = sphere_mesh(1, 10)
for i in range(110): o_ = D.objects.new('drop', _rs); bpy.context.scene.collection.objects.link(o_); o_.data.materials.append(_rm) if i == 0 else None; RN.append(o_)
_rr = np.random.default_rng(4); RQ = _rr.random((110, 4))
def rain(T, t0, c, top):
    """from t0 on: a bucket of rain; the umbrella (centre c, height top) stops it"""
    for o_, q in zip(RN, RQ):
        if T < t0 - .16: o_.location = (0, -900, 0); continue
        x, y = c[0] - 5 + 11 * q[0], c[1] - 2.6 + 7 * q[1]; per = .42; ph = (T - t0 + .16) / per + q[2]; n = int(ph); f = ph - n; z = 15 * (1 - f)
        if n == 0 and f < q[2]: z = 15 * (1 - (f - 0) / 1.0)
        r = math.hypot(x - c[0], y - c[1])
        if r < 2.5 and z < top + 1.2 * (1 - (r / 2.5) ** 2): u = f * 1.0; a = q[3] * 6.28; g = (1 - z / 6); o_.location = (c[0] + (2.45 + .8 * g) * math.cos(a), c[1] + (2.45 + .8 * g) * math.sin(a), max(.05, top - 5.5 * g * g)); o_.scale = (.05, .05, .11); continue
        o_.location = (x, y, max(.05, z)); o_.scale = (.032, .032, .55) if z > .3 else (.16, .16, .03)
ST = []; _sm = MC.glow_mat('star', Image.new('RGB', (8, 8), '#ffd83a'), 1.6) if 'Image' in globals() else None
if _sm is None:
    from PIL import Image; _sm = MC.glow_mat('star', Image.new('RGB', (8, 8), '#ffd83a'), 1.6)
for i in range(5): e_ = empty('st', (0, -900, 0)); TF.plate('st_p', [((.20 if j % 2 == 0 else .085) * math.sin(j * PI / 5), (.20 if j % 2 == 0 else .085) * math.cos(j * PI / 5)) for j in range(10)], 0, _sm, e_, ink=.012, th=.05); ST.append(e_)
def stars(T, a, ch, n=5):
    if a < 0: return
    bpy.context.view_layer.update(); c = ch.neck.matrix_world @ Vector((0, 0, 1.75))
    for i, e_ in enumerate(ST[:n]): w = T * 6 + i * 2 * PI / n; r = .95 * min(1, a / .12); e_.location = c + Vector((r * math.cos(w), r * math.sin(w) * .7, .10 * math.sin(w * 2))); e_.scale = (min(1.2, a / .08),) * 3; e_.rotation_euler = (0, T * 3 + i, 1.0)
CK = empty('clock', (0, -900, 0))
def _clock():
    from PIL import ImageDraw; im = Image.new('RGB', (700, 700), '#fff6df'); d = ImageDraw.Draw(im); d.ellipse((12, 12, 688, 688), fill='#fff6df', outline='#2b2433', width=22)
    for h in range(1, 13): a = h * PI / 6; d.text((350 + 262 * math.sin(a), 350 - 262 * math.cos(a)), str(h), font=MC.fnt(84), fill='#2b2433' if h != 8 else '#d8382e', anchor='mm')
    a = 8 * PI / 6; d.line((350, 350, 350 + 165 * math.sin(a), 350 - 165 * math.cos(a)), fill='#d8382e', width=30); d.line((350, 350, 350, 120), fill='#2b2433', width=20); d.ellipse((322, 322, 378, 378), fill='#2b2433'); return im
_im = _clock(); _cm = MC.glow_mat('ck_f', _im, 1.5); _gk = mat('#23303f', .4, .5); rbox('ck_p', .16, .16, 0, 6.2, .05, _gk, CK, e=6, ink=.018); rbox('ck_b', .42, .42, 0, .7, .08, _gk, CK, e=6, ink=.018); o_ = obj('ck_r', cyl_mesh(1.45, .42, 44, .08), (0, 0, 7.45), (PI / 2, 0, 0), CK, _gk); add_ink(o_, .024); MC.panel('ck_t', 1, 1, _cm, CK, (0, -.235, 7.45)).scale = (2.5, 1, 2.5)
_t = D.objects[[o.name for o in CK.children if o.name.startswith('ck_t')][0]]; _me = D.meshes.new('ck_disc'); _n = 48; _me.from_pydata([(.5 * math.cos(2 * PI * i / _n), 0, .5 * math.sin(2 * PI * i / _n)) for i in range(_n)], [], [tuple(range(_n))]); _uv = _me.uv_layers.new(name='UVMap'); [setattr(_uv.data[i], 'uv', (.5 + .5 * math.cos(2 * PI * i / _n), .5 + .5 * math.sin(2 * PI * i / _n))) for i in range(_n)]; _me.materials.append(_cm); _t.data = _me
CKL = light('POINT', (0, 0, 0), 0, (1.0, .86, .62), .8, name='ck_l'); CKL.parent = CK; CKL.location = (0, -1.6, 7.0); CKL.visible_camera = False
def _sun():
    m = D.materials.new('sunp'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N_, L = nt.nodes.new, nt.links.new; o = N_('ShaderNodeOutputMaterial'); mx = N_('ShaderNodeMixShader'); tr = N_('ShaderNodeBsdfTransparent'); em = N_('ShaderNodeEmission'); tc = N_('ShaderNodeTexCoord'); g = N_('ShaderNodeTexGradient'); g.gradient_type = 'SPHERICAL'; L(tc.outputs['Object'], g.inputs['Vector']); r = N_('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position = 0; e[0].color = (.9, .22, .05, 1); e[1].position = .75; e[1].color = (1, .86, .52, 1); q = e.new(.35); q.color = (1, .50, .12, 1); L(g.outputs['Fac'], r.inputs[0]); L(r.outputs[0], em.inputs['Color']); at = N_('ShaderNodeAttribute'); at.attribute_type = 'OBJECT'; at.attribute_name = 'k'; L(at.outputs['Fac'], em.inputs['Strength']); pw = N_('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 1.15; L(g.outputs['Fac'], pw.inputs[0]); L(pw.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); L(mx.outputs[0], o.inputs[0]); return m
_me = D.meshes.new('sunp'); _me.from_pydata([(-1, 0, -1), (1, 0, -1), (1, 0, 1), (-1, 0, 1)], [], [(0, 1, 2, 3)]); _me.materials.append(_sun()); SUNP = D.objects.new('sunp', _me); bpy.context.scene.collection.objects.link(SUNP); SUNP.scale = (170, 1, 150); SUNP.location = (0, 260, 74); SUNP['k'] = 4.0; SUNP.visible_shadow = False
SHO = []
def _shoe(col):
    e_ = empty('shoe', (0, -900, 0)); c = mat(col, .45); w = mat('#fff6ea', .5); k = mat('#1d1826', .5)
    loft('sh_s', [(-.02, .17, .43, .0), (.02, .20, .47, .0), (.09, .20, .47, .0), (.12, .17, .44, .0)], w, e_, n=30, e=2.6, ink=.012); loft('sh_u', [(.10, .165, .42, .0), (.20, .165, .37, .04), (.32, .145, .25, .12), (.42, .135, .19, .18), (.44, .10, .15, .18)], c, e_, n=30, e=2.4, ink=.012)
    for q in (-1, 1): z_ = TF.plate('sh_z', [(-.17, .13), (-.05, .13), (.10, .29), (.00, .29)], 0, w, e_, ink=0, th=.012); z_.rotation_euler = (z_.rotation_euler[0], 0, PI / 2); z_.location = (q * .163, .02, 0)
    for j in range(3): rbox('sh_l', .10, .022, -.016, .016, .01, w, e_, loc=(0, -.20 + .09 * j, .25 + .055 * j), e=5, ink=0, rot=(.5, 0, 0))
    return e_
for i, c_ in enumerate(('#ff5a3c', '#ff8fb0', '#4aa3e0', '#b48ae0', '#ffd23a', '#f4f0e6', '#58c26a')): SHO.append((_shoe(c_), _shoe(c_)))
def shoes(i, c, s=1.0, ry=0.0):
    for q, e_ in zip((-1, 1), SHO[i]): e_.location = c + Vector((.21 * q * s, -.10, .06)); e_.scale = (s * 1.05,) * 3; e_.rotation_euler = (.35, 0, .10 * q)
GLE = []; _gm = MC.glow_mat('gl', Image.new('RGB', (8, 8), '#fff2c0'), 6.0)
for i in range(4): _me = D.meshes.new('gl'); _me.from_pydata([(math.cos(2 * PI * j / 28), 0, math.sin(2 * PI * j / 28)) for j in range(28)], [], [tuple(range(28))]); _me.materials.append(_gm); o_ = D.objects.new('gl', _me); bpy.context.scene.collection.objects.link(o_); o_.parent = SG.r; o_.location = (0, -900, 0); GLE.append(o_)
def GLR(T, on):
    """the two big eyes in both glasses"""
    for i, o_ in enumerate(GLE): lens = -1 if i < 2 else 1; e = -1 if i % 2 == 0 else 1; o_.location = (lens * .27 + e * .085, -.082, .01 + .01 * math.sin(T * 3)); s_ = .052 * on; o_.scale = (max(.001, s_), 1, max(.001, s_))
def props_park():
    for o_ in [BX, CK] + ST + [q for p_ in SHO for q in p_]: o_.location = (0, -900, 0)
    for o_ in RN: o_.location = (0, -900, 0)
    for o_ in GLE: o_.scale = (.001,) * 3
    CKL.data.energy = 0

# stars on a big dome; none where the giant stands (that is how you can know)
def _stars(n=420):
    r = np.random.default_rng(12); V, F = [], []; k = 0
    while k < n:
        a = r.uniform(-1.35, 1.35); e = r.uniform(.06, 1.25); 
        if abs(a) < .36 and e < .92: continue
        R_ = 420; c = Vector((R_ * math.sin(a) * math.cos(e), R_ * math.cos(a) * math.cos(e), R_ * math.sin(e))); s_ = r.choice([.5, .7, .95, 1.5], p=[.45, .33, .17, .05]); d = -c.normalized(); x = d.cross(Vector((0, 0, 1))).normalized(); y = x.cross(d); i = len(V); V += [c + x * s_, c + y * s_, c - x * s_, c - y * s_]; F.append((i, i + 1, i + 2, i + 3)); k += 1
    me = D.meshes.new('stars'); me.from_pydata([tuple(v) for v in V], [], F); me.materials.append(MC.glow_mat('stm', Image.new('RGB', (8, 8), '#fff3d6'), 1.5)); o = D.objects.new('stars', me); bpy.context.scene.collection.objects.link(o); o.visible_shadow = False; o.visible_diffuse = False; return o
STARS = _stars()
UPL = light('POINT', (0, -900, 0), 0, (.55, .46, 1.0), 6, name='upl'); UPL.visible_camera = False
