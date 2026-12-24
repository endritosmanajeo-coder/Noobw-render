# doubletown.py - 24 Dec 2026: two bright, colourful storybook towns face to face. One stands on the ground, the other hangs upside down from the sky.
#   import doubletown as DT
#   W = DT.build()                      W['L'] warm town (red roofs), W['U'] candy town (turquoise roofs, blossoms, giant W on the square)
#   DT.world(W, up=False)               False: warm town on the ground, candy town above. True: the other way round (for scenes up there)
#   DT.haze(rgb, dist, cam)             soft bright air between the towns
# Built in small units and scaled by S = 1.9. In the world: square in the middle (radius 29), garden in the south (0,-46), four rings of houses on a soft hill, clouds, bunting, lamps, trees. Everything toy-like, round, sunny.
import math, random, time; import numpy as np; from mathutils import Vector, Matrix
import bpy, bedroom as B; from bedroom import Kit, on_, rbox, cbox, lathe, ball, tube, curve, prism, card, T, mk, place, bim
from studio import obj, empty, lin, mat, light, box_mesh, sphere_mesh; import sculpt as SC; from PIL import Image, ImageDraw, ImageFont
D = bpy.data; PI = math.pi; S = 1.9; GAP = 92.0 * S; FONT = '/root/.fonts/LuckiestGuy-Regular.ttf'
PAL = dict(L=dict(wall=['#ffd27a', '#ff9f5e', '#ffeecb', '#f5795a', '#ffdf66', '#f7bd92', '#ffc247', '#fbe3b0'], roof=['#d23c22', '#bf2f24', '#e05a26', '#a93524', '#e2742f'], door=['#1f9a8c', '#2a66b8', '#34985a', '#ecb92f', '#b52d2a'], tree=['#62b82f', '#45a035', '#86cc3c', '#6cc04a'], grass='#74bd35', grass2='#a5d64a', trim='#fff6e3', stone='#cdb891', bush='#4a9a30'),
           U=dict(wall=['#ffb9d6', '#bfa6ff', '#a5efd9', '#fff1f8', '#98d2ff', '#ffcdea', '#ccf3b4', '#dcbcff'], roof=['#0e9c9c', '#2a80cc', '#7450cc', '#15ae90', '#4465d8'], door=['#ff4f86', '#ffa634', '#ffe977', '#ff6a49'], tree=['#ff8ac2', '#ffa9d6', '#f48cff', '#ffd3ea'], grass='#5fcf9f', grass2='#a4eec0', trim='#ffffff', stone='#c9c6e6', bush='#33b38a'))
def _nt(name, rough=.75, spec=.25):
    m = D.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = spec; return m, nt, b, nt.links.new
def omat(name, key, rough=.75, spec=.22, var=.10, scale=.9, bump=0.0, bs=9.0):
    """the colour comes from the object (o[key] = colour), so one house mesh has many colours"""
    m, nt, b, L = _nt(name, rough, spec); a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_type = 'OBJECT'; a.attribute_name = key; tc = nt.nodes.new('ShaderNodeTexCoord'); n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 3; L(tc.outputs['Object'], n.inputs[0]); r = nt.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value, r.inputs[2].default_value, r.inputs[3].default_value, r.inputs[4].default_value = .3, .7, 1 - var, 1 + var; L(n.outputs['Fac'], r.inputs[0]); v = nt.nodes.new('ShaderNodeVectorMath'); v.operation = 'SCALE'; L(a.outputs['Color'], v.inputs[0]); L(r.outputs[0], v.inputs['Scale']); L(v.outputs[0], b.inputs['Base Color'])
    if bump: n2 = nt.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = bs; n2.inputs['Detail'].default_value = 3; L(tc.outputs['Object'], n2.inputs[0]); q = nt.nodes.new('ShaderNodeBump'); q.inputs['Strength'].default_value = bump; q.inputs['Distance'].default_value = .05; L(n2.outputs['Fac'], q.inputs['Height']); L(q.outputs[0], b.inputs['Normal'])
    return m
def two(name, c1, c2, scale=.5, rough=.9, bump=.0, bs=6.0, spec=.1):
    m, nt, b, L = _nt(name, rough, spec); tc = nt.nodes.new('ShaderNodeTexCoord'); n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 4; L(tc.outputs['Object'], n.inputs[0]); r = nt.nodes.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position, e[0].color, e[1].position, e[1].color = .36, (*lin(c1), 1), .66, (*lin(c2), 1); L(n.outputs['Fac'], r.inputs[0]); L(r.outputs[0], b.inputs['Base Color'])
    if bump: n2 = nt.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = bs; L(tc.outputs['Object'], n2.inputs[0]); q = nt.nodes.new('ShaderNodeBump'); q.inputs['Strength'].default_value = bump; q.inputs['Distance'].default_value = .15; L(n2.outputs['Fac'], q.inputs['Height']); L(q.outputs[0], b.inputs['Normal'])
    return m
def mats():
    M = dict(wall=omat('dt_wall', 'c1', .82, .15, .07, .5, .35, 7), roof=omat('dt_roof', 'c2', .55, .3, .13, 1.6), door=omat('dt_door', 'c3', .45, .4, .05), trim=omat('dt_trim', 'c4', .6, .3, .03), stone=omat('dt_stone', 'c5', .85, .15, .16, 1.2, .5, 3), leaf=omat('dt_leaf', 'c1', .8, .15, .20, 1.4, .8, 5), wood=mat('#8a5a34', .7, .2), dark=mat('#3a3038', .5, .4), green=mat('#3f9a35', .8, .1), iron=mat('#40454f', .4, .5, metal=.6), gold=mat('#ffc83a', .3, .5, metal=.7), white=mat('#ffffff', .6, .3))
    m, nt, b, L = _nt('dt_glass', .08, .7); b.inputs['Base Color'].default_value = (*lin('#4f86a8'), 1); M['glass'] = m
    for i, c in enumerate(('#ff4d6d', '#ffd23f', '#ffffff', '#ff8c42', '#b86bff')): M[f'f{i}'] = mat(c, .6, .2); q = M[f'f{i}'].node_tree.nodes['Principled BSDF']; q.inputs['Emission Color'].default_value = (*lin(c), 1); q.inputs['Emission Strength'].default_value = .22
    return M
def _window(A, M, x, y, z, w, h, r, box=True, shut=True, arch=False):
    A(rbox(w + .42, .26, h + .42, .07), M['trim'], x, y - .02, z); A(rbox(w, .12, h, .03), M['glass'], x, y - .13, z); A(cbox(.10, .10, h), M['trim'], x, y - .19, z); A(cbox(w, .10, .10), M['trim'], x, y - .19, z + h * .12); A(rbox(w + .72, .46, .17, .06), M['trim'], x, y - .16, z - h / 2 - .24)
    if arch: A(lathe([(0, .1), (w * .62, .1), (w * .62, -.12), (0, -.12)], 24), M['trim'], x, y - .02, z + h / 2 + .1, PI / 2)
    if shut:
        for s in (-1, 1):
            A(rbox(w * .52, .10, h + .22, .04), M['door'], x + s * (w * .5 + w * .30 + .06), y - .10, z)
            for k in range(4): A(cbox(w * .36, .05, .07), M['door'], x + s * (w * .80 + .06), y - .17, z - h * .36 + k * h * .24)
    if box:
        A(rbox(w + .30, .52, .40, .08), M['wood'], x, y - .42, z - h / 2 - .10)
        for k in range(7): u = -w / 2 + w * k / 6; A(ball(8), M['green'], x + u, y - .44 + r.uniform(-.1, .1), z - h / 2 + .16, s=r.uniform(.16, .24)); A(ball(8), M[f'f{r.randrange(5)}'], x + u + r.uniform(-.1, .1), y - .56 + r.uniform(-.12, .12), z - h / 2 + r.uniform(.24, .42), s=r.uniform(.10, .16))
def house_mesh(i, M):
    """one storybook house, front looks to -y, origin in the middle of the front edge on the ground"""
    r = random.Random(40 + i); K = Kit(f'dt_house{i}'); W, De, fl = r.uniform(6.6, 9.4), r.uniform(6.6, 8.4), (2, 3, 2, 3, 4, 2, 3, 3, 2, 4)[i % 10]; fh = 3.7; H0 = fl * fh + .5; kind = ('gable', 'hip', 'side', 'gable', 'bell', 'dome', 'side', 'gable', 'bell', 'hip')[i % 10]
    A = lambda sh, m, *a, **k: K.add(sh, m, Matrix.Translation((0, De / 2, 0)) @ T(*a, **k)); y0 = -De / 2
    A(rbox(W, De, H0, .16), M['wall'], 0, 0, H0 / 2); A(rbox(W + .34, De + .34, .95, .12), M['stone'], 0, 0, .40)
    for k in range(1, fl): A(rbox(W + .22, De + .22, .22, .07), M['trim'], 0, 0, .5 + k * fh)
    for sx in (-1, 1):
        for k in range(int(H0 / .8)): A(rbox(.62 if k % 2 else .42, .34, .52, .08), M['trim'], sx * (W / 2 - .12), y0 + .06, .95 + k * .8)      # corner stones
    n = 2 if W < 8.2 else 3; dx = W / n; dk = r.randrange(n)
    for f in range(fl):
        for k in range(n):
            x = -W / 2 + dx * (k + .5); z = .5 + f * fh + 2.0
            if f == 0 and k == dk: doorx = x
            if f == 0 and k == dk:                                                 # the door with a round window above
                A(rbox(2.15, .30, 3.15, .10), M['trim'], x, y0 - .04, 1.65); A(rbox(1.62, .16, 2.62, .06), M['door'], x, y0 - .18, 1.55); A(ball(14), M['gold'], x + .56, y0 - .33, 1.5, s=.11); A(rbox(1.0, .06, .62, .03), M['glass'], x, y0 - .27, 2.35)
                for q in range(2): A(rbox(2.5 - .3 * q, 1.0 - .35 * q, .22, .05), M['stone'], x, y0 - .55 + .12 * q, .10 + .2 * q)
                if i % 3 == 0: A(prism([(-1.5, 0), (1.5, 0), (1.1, 1.0), (-1.1, 1.0)], .12), M['roof'], x, y0 - .9, 3.55, .9)
            else: _window(A, M, x, y0, z, 1.25, 1.75, r, box=f > 0 and r.random() < .75, shut=dx > 3.0 and i % 2 == 0, arch=i % 4 == 1)
        for sx in (-1, 1):
            for yy in (-De * .2, De * .24): Q = Matrix.Translation((0, De / 2, 0)) @ T(sx * W / 2, yy, .5 + f * fh + 2.0, 0, 0, sx * PI / 2); _window(lambda sh, m, *a, **k: K.add(sh, m, Q @ T(*a, **k)), M, 0, 0, 0, 1.1, 1.6, r, box=False, shut=False)
    o = .75; Rr = r.uniform(.62, .95)
    def slope(w, L, ang, x, y, z, rz):
        """a roof side made of rows of round tiles"""
        rows = max(5, int(L / .62)); S = Matrix.Translation((0, De / 2, 0)) @ T(x, y, z, 0, 0, rz)
        for q in range(rows): K.add(rbox(w + .04 * (q % 2), L / rows * 1.28, .20, .08), M['roof'], S @ T(0, 0, 0, ang) @ T(0, L * (q + .5) / rows, .06, .14))
    if kind in ('gable', 'side'):
        w_, d_ = (W, De) if kind == 'gable' else (De, W); rz = 0 if kind == 'gable' else PI / 2; h = w_ * .5 * Rr * 1.25; ang = math.atan2(h, w_ / 2); L = math.hypot(h, w_ / 2) + o
        K.add(prism([(-w_ / 2, 0), (w_ / 2, 0), (0, h)], d_ - .1), M['wall'], Matrix.Translation((0, De / 2, H0)) @ T(0, 0, 0, 0, 0, rz) @ T(0, d_ / 2 - .05, 0, PI / 2))
        for s in (-1, 1): slope(d_ + 2 * o * .8, L, ang, *( (s * (w_ / 2 + o * math.cos(ang)), 0) if kind == 'gable' else (0, s * (w_ / 2 + o * math.cos(ang)))), H0 - o * math.sin(ang), (s * PI / 2) if kind == 'gable' else (0 if s < 0 else PI))
        A(rbox(.42, d_ + 2 * o * .85, .34, .14), M['roof'], 0, 0, H0 + h + .20, 0, 0, rz); top = H0 + h
        if kind == 'gable': A(lathe([(0, .16), (.95, .16), (.95, -.10), (0, -.10)], 24), M['trim'], 0, y0 - .02, H0 + h * .36, PI / 2); A(lathe([(0, .22), (.68, .22), (.68, 0), (0, 0)], 24), M['glass'], 0, y0 - .02, H0 + h * .36, PI / 2)
    elif kind == 'hip':
        h = De * .62; [slope(w * .5 + .4, math.hypot(h, dd) + o, math.atan2(h, dd), x, y, H0 - .3, rz) for w, dd, x, y, rz in ()]; pr = [(1.0, 0), (.80, .30), (.52, .62), (.20, .92), (.0, 1.0)]; n_ = 9
        for q in range(n_): u = q / n_; s_ = 1 - u * .93; A(rbox((W + 1.5) * s_ + .1, (De + 1.5) * s_ + .1, h / n_ * 1.55, .10), M['roof'], 0, 0, H0 + h * u + .1)
        A(lathe([(0, 1.5), (.10, 1.1), (.22, .75), (.10, .5), (.16, 0), (0, 0)], 12), M['gold'], 0, 0, H0 + h - .1); top = H0 + h
    elif kind == 'bell':
        h = 6.4; S_ = max(W, De) / 2 + .7; prof = [(0, h), (.16, h - .4), (.30, h * .80), (.62, h * .62), (1.35, h * .46), (2.6, h * .32), (S_ - .5, h * .10), (S_, 0), (S_ - .2, -.25), (0, -.25)]
        K.add(lathe(prof, 28), M['roof'], Matrix.Translation((0, De / 2, H0 + .1)) @ Matrix.Diagonal((W / max(W, De), De / max(W, De), 1, 1)))
        for q in range(6): u = q / 6; z_ = h * .44 * u; R_ = np.interp(z_, [0, h * .10, h * .32, h * .46], [S_, S_ - .5, 2.6, 1.35]); K.add(B.torus(R_ + .02, .09, 36, 6), M['roof'], Matrix.Translation((0, De / 2, H0 + .12 + z_)) @ Matrix.Diagonal((W / max(W, De), De / max(W, De), 1, 1)))
        A(ball(12), M['gold'], 0, 0, H0 + h + .3, s=.34); top = H0 + h
    else:
        R_ = min(W, De) / 2 - .3; A(rbox(W + .7, De + .7, .5, .18), M['trim'], 0, 0, H0 + .1); A(lathe([(R_ + .3, 0), (R_ + .3, 1.0), (R_, 1.0), (R_, 1.2)] + [(R_ * math.cos(a), 1.2 + R_ * 1.05 * math.sin(a)) for a in np.linspace(0, PI / 2, 9)], 28), M['roof'], 0, 0, H0 + .2); A(ball(12), M['gold'], 0, 0, H0 + 1.5 + R_ * 1.05, s=.36); top = H0 + R_
    if kind in ('gable', 'side', 'hip'): cx = W * .24 * (1 if i % 2 else -1); A(rbox(1.0, 1.0, 2.6, .10), M['wall'], cx, De * .14, top - .3); A(rbox(1.28, 1.28, .34, .10), M['trim'], cx, De * .14, top + 1.0); A(lathe([(0, .7), (.26, .7), (.34, 0), (0, 0)], 12), M['roof'], cx, De * .14, top + 1.1)
    me = K.mesh(); V = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3); u = np.clip(V[:, 2] / top, 0, 1.3); b1, b2 = r.uniform(-.55, .55), r.uniform(.02, .09); V[:, 0] = V[:, 0] * (1 + b2 * u) + b1 * np.sin(u * PI * .8) * .8; V[:, 1] = (V[:, 1] - De / 2) * (1 + b2 * .7 * u) + De / 2 + .25 * math.sin(i) * u ** 2; me.vertices.foreach_set('co', V.ravel()); me.update(); me['top'] = float(top); me['W'] = float(W); me['D'] = float(De); me['doorx'] = float(doorx); return me
def tree_mesh(i, M):
    r = np.random.default_rng(70 + i); K = Kit(f'dt_tree{i}'); h = r.uniform(2.2, 3.2); K.add(tube(curve([(0, 0, -.4), (.10, .05, h * .5), (r.uniform(-.3, .3), .1, h + .8)], 5), .30, 8), M['wood'], Matrix())
    for k in range(7): a, q = r.uniform(0, 6.28), r.uniform(0, 1.25) if k else 0; s = r.uniform(1.0, 1.55) if k else 1.85; V, F = ball(20); P = V * s; n = SC.noise(P + 9 * k + 31 * i, 1.1, 3); V = V * (1 + .16 * n)[:, None]; K.add((V, F), M['leaf'], T(q * math.cos(a), q * math.sin(a), h + 1.5 + r.uniform(-.5, 1.5) * (k > 0), 0, 0, 0, s))
    for k in range(9): a, e = r.uniform(0, 6.28), r.uniform(-.5, 1.1); K.add(ball(8), M[f'f{(0, 3)[i % 2]}'], T(2.15 * math.cos(a) * math.cos(e), 2.15 * math.sin(a) * math.cos(e), h + 1.8 + 1.7 * math.sin(e), 0, 0, 0, .17))
    return K.mesh()
def cloud_mesh(i, m):
    r = np.random.default_rng(300 + i); K = Kit(f'dt_cloud{i}'); n = 15
    for k in range(n): u = (k + .5) / n * 2 - 1; s = (1.15 - .75 * abs(u) ** 1.5) * r.uniform(.72, 1.15); V, F = ball(26); q = SC.noise(V * s * 1.0 + 11 * k + 5 * i, 1.6, 4); V = V * (1 + .20 * q)[:, None]; V[:, 2] = np.where(V[:, 2] < 0, V[:, 2] * .55, V[:, 2]); K.add((V, F), m, T(u * 3.3, r.uniform(-.7, .7) * (1 - abs(u)), s * .35, 0, 0, 0, s))
    return K.mesh()
def _plaza(kind, N=3072):
    y, x = np.mgrid[0:N, 0:N].astype(np.float32); x = (x / N - .5) * 32; y = -(y / N - .5) * 32; R = np.hypot(x, y); th = np.arctan2(y, x); k = np.floor(R / .95); n = np.maximum(6, np.round(2 * PI * (k + .5) * .95 / 1.35)); u = (th / (2 * PI) + .5) * n + (k % 2) * .5; j = np.floor(u); g = np.random.default_rng(4); tb = g.uniform(-1, 1, 65536); t = tb[((k * 131 + j * 17) % 65536).astype(int)]; fr, fu = R / .95 - k, u - j; edge = np.minimum(np.minimum(fr, 1 - fr) * .95, np.minimum(fu, 1 - fu) * 1.35); mort = np.clip(edge / .07, 0, 1)[..., None]
    a, b, mo = (((236, 200, 146), (214, 160, 108), (168, 128, 92)) if kind == 'L' else ((255, 232, 243), (244, 200, 224), (190, 160, 200))); C = np.array(a, np.float32) + (np.array(b, np.float32) - np.array(a, np.float32)) * ((k % 4 == 3) * .75 + .22 * (t * .5 + .5))[..., None]; C *= (1 + .07 * t)[..., None]
    im = Image.new('L', (N, N), 0); d = ImageDraw.Draw(im)
    if kind == 'U': f = ImageFont.truetype(FONT, int(N * .62)); bb = d.textbbox((0, 0), 'W', font=f); d.text(((N - bb[2] - bb[0]) / 2, (N - bb[3] - bb[1]) / 2), 'W', font=f, fill=255); m_ = np.asarray(im, np.float32)[..., None] / 255; C = C * (1 - m_) + np.array((34, 104, 226), np.float32) * (1 + .10 * t[..., None]) * m_
    else: ring = ((R > 5.2) & (R < 6.1))[..., None]; C = np.where(ring, np.array((206, 84, 52), np.float32) * (1 + .1 * t[..., None]), C)
    C = np.array(mo, np.float32) * (1 - mort) + C * mort; return Image.fromarray(np.clip(C, 0, 255).astype(np.uint8))
def gz(x, y):
    """height of the ground"""
    x, y = np.asarray(x, float), np.asarray(y, float); r = np.hypot(x, y); s = np.clip((r - 24) / 44, 0, 1); south = np.clip((-y - 10) / 10, 0, 1) * np.clip(1 - np.abs(x) / 16, 0, 1) * np.clip((46 - r) / 10, 0, 1); return (s * s * (3 - 2 * s) * 15.0) * (1 - south) - np.clip(r - 74, 0, None) ** 1.5 * 1.1
def town(kind, M, seed, HM, TM):
    p = PAL[kind]; r = random.Random(seed); E = empty('dt_' + kind); obs = []
    def put(me, x, y, z, rz, s, cols):
        o = D.objects.new(f'dt_{kind}_' + me.name[3:9], me); bpy.context.scene.collection.objects.link(o); o.parent = E; o.location = (x, y, z); o.rotation_euler = (0, 0, rz); o.scale = (s,) * 3; [o.__setitem__(k, (*lin(c), 1.0)) for k, c in cols.items()]; obs.append(o); return o
    rad = np.concatenate([np.linspace(0, 24, 9), np.linspace(27, 74, 16), np.linspace(76, 82, 5)]); na = 96; V = [(0, 0, 0)]; F = []
    for a_ in rad[1:]:
        for k in range(na): t = 2 * PI * k / na; x, y = a_ * math.cos(t), a_ * math.sin(t); V.append((x, y, float(gz(x, y)) - .02))
    F += [(0, 1 + k, 1 + (k + 1) % na) for k in range(na)]; q = len(rad) - 1
    for i in range(q - 1): F += [(1 + i * na + k, 1 + (i + 1) * na + k, 1 + (i + 1) * na + (k + 1) % na, 1 + i * na + (k + 1) % na) for k in range(na)]
    b0 = 1 + (q - 1) * na; V += [(V[b0 + k][0] * .55, V[b0 + k][1] * .55, -34 + 5 * math.sin(k * .7)) for k in range(na)]; rk = len(F); F += [(b0 + k, len(V) - na + k, len(V) - na + (k + 1) % na, b0 + (k + 1) % na) for k in range(na)]
    me = D.meshes.new('dt_ground'); me.from_pydata(V, [], F); me.materials.append(two(f'dt_grass{kind}', p['grass'], p['grass2'], .16, .95, .5, 2.2)); me.materials.append(two(f'dt_rock{kind}', '#8d7258' if kind == 'L' else '#8f86b8', '#b59a76' if kind == 'L' else '#b9b0dc', .12)); [setattr(f, 'use_smooth', True) for f in me.polygons]; [setattr(me.polygons[i], 'material_index', 1) for i in range(rk, len(F))]; put(me, 0, 0, 0, 0, 1, {})
    pm = mk(f'dt_plaza{kind}', img=bim(f'dt_plaza{kind}', _plaza(kind)), rough=.8, spec=.2); K = Kit('plaza' + kind); K.add(lathe([(0, .06), (15.6, .06), (15.6, -.3), (0, -.3)], 72), pm, Matrix()); me = K.mesh(); uv = me.uv_layers[0]; co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); li = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', li); uv.data.foreach_set('uv', np.stack([co[li, 0] / 32 + .5, co[li, 1] / 32 + .5], 1).astype(np.float32).ravel()); put(me, 0, 0, 0, 0, 1, {})
    K = Kit('edge' + kind); [K.add(rbox(1.62, .8, .42, .10), M['stone'], T(15.9 * math.cos(a), 15.9 * math.sin(a), .10, 0, 0, a + PI / 2)) for a in np.linspace(0, 2 * PI, 61)[:-1]]; put(K.mesh(), 0, 0, 0, 0, 1, dict(c5=p['stone'])); hs = []; hi = seed
    for R, n, gap in ((21.5, 13, .62), (33.5, 20, .74 if kind == 'L' else .46), (45.5, 27, .62 if kind == 'L' else .05), (57.5, 33, .50 if kind == 'L' else .03)):
        for k in range(n):
            a = 2 * PI * (k + .5 * (n % 2)) / n - PI / 2 + r.uniform(-.02, .02); da = abs((a + PI / 2 + PI) % (2 * PI) - PI)
            if da < gap or (R > 40 and r.random() < .16): continue
            hi += 1; x, y = R * math.cos(a), R * math.sin(a); s = r.uniform(.92, 1.08) * (1.0 if R < 30 else 1.06); hs.append(put(HM[(hi * 7 + k * 3) % len(HM)], x, y, float(gz(x * 1.02, y * 1.02)) - .35, a - PI / 2, s, dict(c1=p['wall'][hi * 5 % 8], c2=p['roof'][(hi * 3 + k) % 5], c3=p['door'][hi % len(p['door'])], c4=p['trim'], c5=p['stone'])))
    for _ in range(170):
        a, R = r.uniform(0, 2 * PI), r.choice((17.6, 28.5, 40, 52, 64, 69)) + r.uniform(-1.0, 1.0); x, y = R * math.cos(a), R * math.sin(a)
        if (R < 30 and (abs(math.sin((a + PI / 2) / 2)) < .30 or r.random() < .55)) or (abs(x) < 9 and y < -10 and R < 50): continue
        put(TM[r.randrange(len(TM))], x, y, float(gz(x, y)) - .2, r.uniform(0, 6), r.uniform(.55, .9) if R < 30 else r.uniform(.8, 1.35), dict(c1=r.choice(p['tree'])))
    bm = B.Kit('bush' + kind); [bm.add((ball(14)[0] * 1.0, ball(14)[1]), M['leaf'], T(q * .8 - .8, .1 * q, .35, 0, 0, 0, .7 - .12 * abs(q - 1))) for q in range(3)]; bm = bm.mesh()
    for _ in range(60): a = r.uniform(0, 2 * PI); R = r.uniform(16.8, 19.0); x, y = R * math.cos(a), R * math.sin(a); (abs(x) > 8 or y > 0) and put(bm, x, y, 0, r.uniform(0, 6), r.uniform(.6, 1.0), dict(c1=p['bush']))
    # lamps, bunting, flags
    LP = Kit('lamp' + kind); LP.add(lathe([(0, 4.6), (.07, 4.6), (.09, .6), (.24, .3), (.24, 0), (0, 0)], 12), M['iron'], Matrix()); LP.add(ball(16), M['white'], T(0, 0, 4.9, 0, 0, 0, .42)); LP.add(lathe([(0, .5), (.12, .4), (.40, .1), (.40, 0), (0, 0)], 14), M['iron'], T(0, 0, 5.15)); LP = LP.mesh()
    for k in range(9): a = -PI / 2 + .42 + (2 * PI - .84) * k / 8; put(LP, 14.6 * math.cos(a), 14.6 * math.sin(a), 0, 0, 1, {})
    K = Kit('bunting' + kind); tri = [(-.32, 0), (.32, 0), (0, -.72)]; c_ = r.random()
    for k in range(6):
        a, b = 2 * PI * k / 6 + c_, 2 * PI * (k + 2.35) / 6 + c_; P0, P1 = np.array((20.2 * math.cos(a), 20.2 * math.sin(a), 9.5)), np.array((20.2 * math.cos(b), 20.2 * math.sin(b), 9.0)); L_ = np.linalg.norm(P1 - P0); n = int(L_ / .95); pts = [P0 + (P1 - P0) * u - np.array((0, 0, 4 * 3.0 * u * (1 - u))) for u in np.linspace(0, 1, n + 1)]; K.add(tube(pts, .035, 4), M['white'], Matrix()); rz = math.atan2(*(P1 - P0)[1::-1])
        for q in range(1, n): K.add(prism(tri, .03, 0.0, 1), M[f'f{(q + k) % 5}'], T(*pts[q], PI / 2, 0, rz))
    put(K.mesh(), 0, 0, 0, 0, 1, {}); return dict(e=E, o=obs, houses=hs, kind=kind)
def sky_mat(m=None):
    W = D.worlds.new('dt_sky'); W.use_nodes = True; nt = W.node_tree; nt.nodes.clear(); L = nt.links.new; tc = nt.nodes.new('ShaderNodeTexCoord'); se = nt.nodes.new('ShaderNodeSeparateXYZ'); L(tc.outputs['Generated'], se.inputs[0]); ab = nt.nodes.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; L(se.outputs['Z'], ab.inputs[0]); ra = nt.nodes.new('ShaderNodeValToRGB'); L(ab.outputs[0], ra.inputs[0]); e = ra.color_ramp.elements; e[0].position, e[0].color = 0.0, (*lin('#fff4d6'), 1); e[1].position, e[1].color = .85, (*lin('#2f8fe8'), 1); [setattr(e.new(p), 'color', (*lin(c), 1)) for p, c in ((.10, '#d9f1ff'), (.32, '#8fd0ff'))]; bg = nt.nodes.new('ShaderNodeBackground'); bg.inputs[1].default_value = 1.0; L(ra.outputs[0], bg.inputs[0]); o = nt.nodes.new('ShaderNodeOutputWorld'); L(bg.outputs[0], o.inputs[0]); W['bg'] = bg.name; return W
def coll(n, obs): c = D.collections.new(n); [c.objects.link(o) for o in obs if o.name not in c.objects]; return c
def _sun(n, d, e, c, ang=.035): l = D.lights.new(n, 'SUN'); l.energy = e; l.color = c; l.angle = ang; o = D.objects.new(n, l); bpy.context.scene.collection.objects.link(o); o.rotation_euler = (-Vector(d)).to_track_quat('-Z', 'Y').to_euler(); return o
SUND = (-.52, -.60, .61)
def build(people=(), log=True):
    t0 = time.time(); M = mats(); HM = [house_mesh(i, M) for i in range(10)]; TM = [tree_mesh(i, M) for i in range(4)]; Sc = bpy.context.scene; W = dict(M=M, HM=HM, TM=TM, L=town('L', M, 3, HM, TM), U=town('U', M, 11, HM, TM)); W['world'] = sky_mat(); Sc.world = W['world']; cm = mat('#ffffff', .95, .05, emit=.0); b = cm.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = (.80, .90, 1.0, 1); b.inputs['Emission Strength'].default_value = .55; CM = [cloud_mesh(i, cm) for i in range(4)]; r = random.Random(8); C = W['clouds'] = []
    for k in range(34):
        a, R, z = r.uniform(0, 6.28), r.uniform(62, 200) * S, GAP / 2 + r.uniform(-1, 1) * (13 if k % 3 else 34) * S; o = obj('dt_cloud', CM[k % 4], (R * math.cos(a), R * math.sin(a), z), (r.choice((0, 0, PI)), 0, a + PI / 2 + r.uniform(-.4, .4))); o.scale = (r.uniform(3.0, 7.0) * S,) * 3; C.append(o)
    pe = list(people); W['people'] = pe; W['cL'], W['cU'], W['cLp'], W['cUp'] = coll('dtL', W['L']['o']), coll('dtU', W['U']['o']), coll('dtLp', W['L']['o'] + pe), coll('dtUp', W['U']['o'] + pe); W['sunD'] = _sun('dt_sunD', SUND, 4.6, (1, .90, .74)); W['sunU'] = _sun('dt_sunU', (SUND[0], SUND[1], -SUND[2]), 4.4, (1, .92, .80)); W['sunC'] = _sun('dt_sunC', (-.6, -.7, .35), 1.6, (1, .93, .82)); W['sunC'].light_linking.receiver_collection = coll('dtC', C); world(W)
    if log: print('double town', round(time.time() - t0, 1), 's', len(W['L']['o']) + len(W['U']['o']), 'things', flush=True)
    return W
def world(W, up=False):
    """which town is on the ground"""
    g, h = ('U', 'L') if up else ('L', 'U'); W[g]['e'].matrix_world = Matrix.Scale(S, 4); W[h]['e'].matrix_world = Matrix.Translation((0, 0, GAP)) @ Matrix.Rotation(PI, 4, 'Y') @ Matrix.Scale(S, 4); W['up'] = up; d, u = W['sunD'].light_linking, W['sunU'].light_linking; d.receiver_collection = W[f'c{g}p']; u.receiver_collection = W[f'c{h}']
    # no blocker collections: they made every picture twice as slow. Both grounds, the clouds and the houses on the sun's side simply throw no shadow, so the sun shines in between the two towns (looks the same)
    d.blocker_collection = u.blocker_collection = None; [setattr(o, 'visible_shadow', True) for o in W.get('nosh', ())]; bpy.context.view_layer.update(); n = math.hypot(SUND[0], SUND[1]); W['nosh'] = W['clouds'] + [o for k in 'LU' for o in W[k]['o'] if 'ground' in o.name or (o.matrix_world.translation.x * SUND[0] + o.matrix_world.translation.y * SUND[1]) / n > 45]; [setattr(o, 'visible_shadow', False) for o in W['nosh']]
def show(W, on, clouds=None):
    [setattr(o, 'hide_render', not on) for k in 'LU' for o in W[k]['o']]; [setattr(o, 'hide_render', not (on if clouds is None else clouds)) for o in W['clouds']]; [setattr(W[k], 'hide_render', not on) for k in ('sunD', 'sunU', 'sunC')]
def haze(rgb, dist, cam, near=60, far=560, k=.50, col=(.66, .84, 1.04), low=(1.0, .95, .84), sun=.0):
    H, W = rgb.shape[:2]; d = np.minimum(np.asarray(dist), 5e4); y, x = np.mgrid[0:H, 0:W].astype(np.float32); R = np.asarray(cam['R']); q = (x - cam['cx'])[..., None] * R[0] - (y - cam['cy'])[..., None] * R[1] + cam['f'] * R[2]; q /= np.linalg.norm(q, axis=2, keepdims=True); up = np.clip(np.abs(q[..., 2]) * 2.6, 0, 1)[..., None]; a = (k * (1 - np.exp(-np.clip(d - near, 0, None) / far)) * (d < 2e4))[..., None]; c = np.array(low, np.float32) * (1 - up) + np.array(col, np.float32) * up; return (rgb * (1 - a) + c * a).astype(np.float32)

def grade(im, frame=0, gain=1.55, sat=1.20, gamma=.90, bloom=.05, vignette=.10, grain=.4, warm=.012):
    """sunny picture: bright middle tones, strong clean colours"""
    import air as AI, cv2
    y = AI.grade(np.ascontiguousarray(im, np.float32), frame, bloom, vignette, grain, gain).astype(np.float32) / 255; l = (y * np.array((.10, .62, .28), np.float32)).sum(2, keepdims=True); l2 = np.power(np.maximum(l, 1e-4), gamma); y = y * (l2 / np.maximum(l, 1e-4)); l = l2; hot = np.clip((y.max(2, keepdims=True) - .80) / .20, 0, 1); y = l + (y - l) * (1 + (sat - 1) * (1 - hot * .7)); y = y * np.array((1 - warm, 1, 1 + warm), np.float32); return (np.clip(y, 0, 1) * 255 + .5).astype(np.uint8)
