# ink.py - 27 Dec 2026: THE LIVING COMIC. Real 3D (body, pose, light, camera) drawn like a modern printed comic: hard shadows, big blacks, hatching, ink lines, dots.
#   S, cam = start(); me = mesh('thor', V, F, col=C); look(cam, (0,-40,12), (0,0,12), lens=35); sun('key', az, el); sun('rim', ...); sun('fill', ...)
#   P = shoot(S)                 -> passes (col, k, r, f, n, z, a, e)
#   im = ink(P, bg, fr, pal)     -> finished 8 bit picture (bgr). Everything is in display colours, no film look needed.
import sys, os, math, time
sys.path[:0] = ['/home/claude/p44']; sys.path.append('/home/claude/noobw-render/blender')
import numpy as np, cv2, bpy, OpenEXR
from mathutils import Vector, Matrix
W, H, FPS = 1080, 1920, 24
OUT = '/home/claude/p44/f'; os.makedirs(OUT, exist_ok=True); TMP = f'/dev/shm/ink{os.getpid()}'
def rgb(h): h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)
def sm(a, b, x): u = np.clip((x - a) / (b - a + 1e-9), 0, 1); return u * u * (3 - 2 * u)
def ein(x, p=3): return np.clip(x, 0, 1) ** p
def eout(x, p=3): return 1 - (1 - np.clip(x, 0, 1)) ** p
def back(x, s=1.7): x = np.clip(x, 0, 1) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2                     # shoots a bit over, then settles
def lerp(a, b, u): return np.asarray(a, float) * (1 - u) + np.asarray(b, float) * u
def wob(t, f=2.0, seed=0): return math.sin(t * f * 6.283 + seed * 2.1) * .55 + math.sin(t * f * 3.7 + seed * 5.3 + 1) * .45
# ---------------------------------------------------------------- blender side
def start(w=W, h=H, spp=4, over=1.0):
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.engine = 'CYCLES'; c = S.cycles; c.device = 'CPU'; c.samples = spp; c.use_adaptive_sampling = False; c.use_denoising = False
    for q in ('max_bounces', 'diffuse_bounces', 'glossy_bounces', 'transmission_bounces', 'volume_bounces'): setattr(c, q, 0)
    c.transparent_max_bounces = 2; c.sample_clamp_direct = 0; S.render.use_persistent_data = True; S.render.film_transparent = True; S.render.resolution_x = int(w * over); S.render.resolution_y = int(h * over); S.render.resolution_percentage = 100; S.render.threads_mode = 'AUTO'; S.render.use_compositing = S.render.use_sequencer = False
    v = S.view_layers[0]; v.use_pass_diffuse_color = v.use_pass_diffuse_direct = v.use_pass_normal = v.use_pass_z = v.use_pass_emit = True; v.use_pass_combined = True
    S.world = bpy.data.worlds.new('w'); S.world.use_nodes = True; S.world.node_tree.nodes['Background'].inputs[1].default_value = 0
    i = S.render.image_settings
    if hasattr(i, 'media_type'): i.media_type = 'MULTI_LAYER_IMAGE'
    i.file_format = 'OPEN_EXR_MULTILAYER'; i.color_depth = '16'; i.exr_codec = 'NONE'; S.view_settings.view_transform = 'Raw' if 'Raw' in [q.identifier for q in S.view_settings.bl_rna.properties['view_transform'].enum_items] else 'Standard'
    cd = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', cd); S.collection.objects.link(cam); S.camera = cam; cd.sensor_fit = 'HORIZONTAL'; cd.sensor_width = 24; cd.clip_end = 20000; return S, cam
def look(cam, at, to, lens=35, roll=0.0):
    a, b = Vector(at), Vector(to); q = (b - a).to_track_quat('-Z', 'Y'); cam.matrix_world = Matrix.Translation(a) @ q.to_matrix().to_4x4() @ Matrix.Rotation(math.radians(roll), 4, 'Z'); cam.data.lens = lens
LIT = dict(rim=(.8, .75, .25), fill=(.3, -1, .1), rime=1.0, fille=1.0)
def sun(kind, d, e=1.0, ang=.5):
    """d = the direction the light comes FROM. key = a real sun with real shadows; rim and fill are drawn from the shape (no noise, no cost)"""
    if kind != 'key': LIT[kind] = np.array(d, np.float32) / np.linalg.norm(d); LIT[kind + 'e'] = e; return
    o = bpy.data.objects.get('sun_key')
    if o is None: l = bpy.data.lights.new('sun_key', 'SUN'); o = bpy.data.objects.new('sun_key', l); bpy.context.scene.collection.objects.link(o)
    o.data.energy = math.pi * e; o.data.angle = math.radians(ang); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector(d).to_track_quat('Z', 'Y'); return o
_m = {}
def mat():
    if 'm' not in bpy.data.materials:
        m = bpy.data.materials.new('m'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); L = nt.links.new; A = lambda n: (lambda q: (setattr(q, 'attribute_name', n), q)[1])(nt.nodes.new('ShaderNodeAttribute'))
        c, e = A('Col'), A('Emi'); d = nt.nodes.new('ShaderNodeBsdfDiffuse'); L(c.outputs['Color'], d.inputs[0]); em = nt.nodes.new('ShaderNodeEmission'); L(c.outputs['Color'], em.inputs[0]); L(e.outputs['Fac'], em.inputs[1]); ad = nt.nodes.new('ShaderNodeAddShader'); L(d.outputs[0], ad.inputs[0]); L(em.outputs[0], ad.inputs[1]); o = nt.nodes.new('ShaderNodeOutputMaterial'); L(ad.outputs[0], o.inputs[0])
    return bpy.data.materials['m']
def setcol(me, col, emi=None):
    n = len(me.vertices); a = me.attributes.get('Col') or me.attributes.new('Col', 'FLOAT_COLOR', 'POINT'); c = np.ones((n, 4), np.float32); c[:, :3] = col; a.data.foreach_set('color', c.ravel()); e = me.attributes.get('Emi') or me.attributes.new('Emi', 'FLOAT', 'POINT'); q = np.zeros(n, np.float32); q[:] = 0 if emi is None else emi; e.data.foreach_set('value', q)
def mesh(name, V, F, col=(.8, .8, .8), emi=None, smooth=True, auto=None):
    V = np.asarray(V, np.float32); F = [list(map(int, f)) for f in F] if not isinstance(F, np.ndarray) else F
    me = bpy.data.meshes.new(name)
    if isinstance(F, np.ndarray) and F.shape[1] == 4 and (F[:, 2] == F[:, 3]).any(): F = [list(map(int, f[:3])) if f[2] == f[3] else list(map(int, f)) for f in F]
    me.from_pydata(V, [], F if not isinstance(F, np.ndarray) else F.tolist()); me.polygons.foreach_set('use_smooth', np.full(len(me.polygons), smooth)); setcol(me, col, emi); me.materials.append(mat()); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if auto is not None: me.set_sharp_from_angle(angle=math.radians(auto))
    me.update(); return o
def move(o, V): o.data.vertices.foreach_set('co', np.asarray(V, np.float32).ravel()); o.data.update()
def shoot(S):
    S.render.filepath = TMP; bpy.ops.render.render(write_still=True); p = TMP + '.exr' if os.path.exists(TMP + '.exr') else TMP; g = {}
    with OpenEXR.File(p, separate_channels=True) as x:
        for q_ in x.parts:
            for k, c_ in q_.channels.items(): g['.'.join(k.split('.')[-2:])] = np.array(c_.pixels, np.float32)
    os.remove(p)
    al = g['Combined.A']; q = 1 / np.maximum(al, .02); st = lambda n, c: np.stack([g[f'{n}.{x}'] for x in c], -1); nm = lambda *o: next(x for x in o if any(y.startswith(x + '.') for y in g))
    dc, dd, em = nm('Diffuse Color', 'DiffCol'), nm('Diffuse Direct', 'DiffDir'), nm('Emission', 'Emit'); dz = nm('Depth', 'Z'); k = g[f'{dd}.R'] * q; N = st(nm('Normal'), 'XYZ'); R_ = np.clip(N @ np.asarray(LIT['rim'], np.float32), 0, 1) * LIT['rime']; F_ = np.clip(N @ np.asarray(LIT['fill'], np.float32), 0, 1) * LIT['fille']
    return dict(col=np.clip(st(dc, 'RGB') * q[..., None], 0, 1), k=k, r=R_, f=F_, n=N, z=np.minimum(next(v for k_, v in g.items() if k_.startswith(dz + '.')), 1e5), a=np.clip(al, 0, 1), e=st(em, 'RGB'))
# ---------------------------------------------------------------- the drawing
_g = {}
def grid(h, w):
    if (h, w) not in _g: y, x = np.mgrid[0:h, 0:w].astype(np.float32); _g[h, w] = (x, y)
    return _g[h, w]
def noise(h, w, s, seed=0, oct=1):
    """soft random cloud, about -1..1; s = size of the spots in pixels"""
    k = ('n', h, w, round(s, 1), seed, oct)
    if k not in _g:
        o = np.zeros((h, w), np.float32); a = 1.0
        for i in range(oct): r = np.random.RandomState(seed * 31 + i); q = max(2, int(math.ceil(h / s)) + 3), max(2, int(math.ceil(w / s)) + 3); o += a * cv2.resize(r.uniform(-1, 1, q).astype(np.float32), (int(q[1] * s) + 1, int(q[0] * s) + 1), interpolation=cv2.INTER_CUBIC)[:h, :w]; a *= .5; s = max(2, s / 2)
        _g[k] = o
    return _g[k]
def dots(h, w, p=9.0, ang=45):
    """halftone screen 0..1 (compare with a tone to get dots)"""
    k = ('d', h, w, p, ang)
    if k not in _g: x, y = grid(h, w); c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang)); _g[k] = .5 + .25 * (np.cos((x * c + y * s) * 6.2832 / p) + np.cos((-x * s + y * c) * 6.2832 / p))
    return _g[k]
def edge2(q, d):
    """second difference in both directions: jumps and creases, not slopes"""
    a = np.abs(np.roll(q, d, 0) + np.roll(q, -d, 0) - 2 * q); b = np.abs(np.roll(q, d, 1) + np.roll(q, -d, 1) - 2 * q); a[:d] = a[-d:] = 0; b[:, :d] = b[:, -d:] = 0; return np.maximum(a, b)
def edge1(q, d): a = np.abs(np.roll(q, d, 0) - np.roll(q, -d, 0)); b = np.abs(np.roll(q, d, 1) - np.roll(q, -d, 1)); a[:d] = a[-d:] = 0; b[:, :d] = b[:, -d:] = 0; return np.maximum(a, b).max(-1) if q.ndim == 3 else np.maximum(a, b)
def fat(m, r): return m if r < 1 else cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * int(r) + 1,) * 2))
PAL = dict(shade='#3a2a7a', dark='#140c33', light='#fff3dc', rim='#37e0ff', ink='#07060d', lit=.34, half=.10, black=.115, hatch=.30, rimw=1.0, lines=1.0, dot=9.0, crease=.42)
def ink(P, bg, fr=0, pal=None, on2=True):
    """bg = float picture (rgb 0..1) behind everything. fr = frame number (the ink breathes a little on every second picture)"""
    p = {**PAL, **(pal or {})}; h, w = P['a'].shape; u = w / 1080; j = (fr // 2) % 4 if on2 else 0; n1 = noise(h, w, 26 * u, 3 + j); n2 = noise(h, w, 7 * u, 11 + j); a = P['a'][..., None]; col = P['col']; k0 = cv2.GaussianBlur(P['k'], (0, 0), 1.7 * u); k = k0 + .035 * n1; f = P['f']; x, y = grid(h, w); lit, half = p['lit'], p['half']
    A = sm(lit - .02, lit + .02, k)[..., None]; B = sm(half - .02, half + .02, k); D = dots(h, w, p['dot'] * u); mid = np.clip((k - half) / (lit - half), 0, 1); Bd = (B * (.35 + .65 * (D < mid * 1.05)))[..., None]                       # half tone: dots
    sh, dk, lt = rgb(p['shade']), rgb(p['dark']), rgb(p['light']); g = col.mean(-1, keepdims=True); c0 = col * .20 + dk * .55 * (.4 + g) ; c1 = col * (.42 * (sh / sh.max()) + .20) + sh * .13; c2 = np.clip(col * lt * 1.04 + .015, 0, 1); im = c0 * (1 - Bd) + c1 * Bd; im = im * (1 - A) + c2 * A
    hot = sm(.86, .93, k0 + .02 * n1)[..., None]; im = im * (1 - hot * .34) + hot * .34                                                                                    # the brightest spot
    # blacks and hatching: the lines follow the form
    s = k * .9 + f * .34 + .03 * n2; N = P['n']; ph = ((x + y) / (8.6 * u) + N[..., 0] * 5.5 - N[..., 2] * 7.5) * 3.1416; ln = .5 + .5 * np.sin(ph + .5 * n1); t = np.clip((s - p['black']) / max(1e-3, p['hatch'] - p['black']), 0, 1); blk = np.maximum(sm(.02, -.02, s - p['black']), sm(-.10, .10, ln - .12 - t * 1.05) * (t < .999)); blk = blk * (g[..., 0] > .02)
    # lines
    q = p['lines']; z = np.log(np.maximum(P['z'], .01)); d = max(1, int(round(1.6 * u))); ez = (edge2(z, d) > .020 * 1.0).astype(np.uint8); en = (edge1(N, d) > p['crease'] * 2).astype(np.uint8); ec = (edge1(col, d) > .20).astype(np.uint8); ea = (edge1(P['a'], d) > .4).astype(np.uint8); em = P['e'].max(-1); ec[em > .3] = 0; en[em > .3] = 0
    thick = cv2.GaussianBlur((P['k'] < half).astype(np.float32), (0, 0), 9 * u); L1 = fat(ea | ez, 1.6 * u * q).astype(np.float32); L2 = fat(ea | ez, 4.2 * u * q).astype(np.float32); ln_ = L1 * (1 - thick) + L2 * thick; tag = ((em > .004) & (em < .06)).astype(np.float32)
    if tag.any(): tag = cv2.GaussianBlur(fat(tag, 2 * u), (0, 0), 1.0 * u); ln_ = ln_ * (1 - tag) + (ea | ez).astype(np.float32) * .62 * tag; blk = blk * (1 - .72 * tag)
    ln_ = ln_; ln_ = np.maximum(ln_, np.maximum(en * .9, fat(ec, .8 * u * q)).astype(np.float32)); ln_ = sm(.28, .62, cv2.GaussianBlur(ln_, (0, 0), 1.15 * u)); outer = fat(ea, 3.0 * u * q).astype(np.float32); outer = sm(.3, .6, cv2.GaussianBlur(outer, (0, 0), 1.1 * u))
    I = rgb(p['ink']); K = np.clip(np.maximum(blk, ln_), 0, 1)[..., None]; im = im * (1 - K) + I * K
    rm = (sm(.36, .41, cv2.GaussianBlur(P["r"], (0, 0), 1.6 * u) + .018 * n1) * p['rimw'] * (1 - .85 * ln_))[..., None]; im = im * (1 - rm) + (rgb(p['rim']) * .86 + col * .14) * rm                                    # coloured light from behind
    E_ = P['e']; ke = np.clip(em * 1.2, 0, 1)[..., None]; im = im * (1 - ke) + np.clip(E_, 0, 1) * ke; out = bg * (1 - a) + im * a; o = (outer * (1 - P['a']))[..., None] * .97; out = out * (1 - o) + I * o
    if em.max() > .2: gl = cv2.resize(np.clip(E_, 0, 3) * a, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA); gl = cv2.GaussianBlur(gl, (0, 0), 5 * u) * .8 + cv2.GaussianBlur(gl, (0, 0), 18 * u) * .8; out = 1 - (1 - np.clip(out, 0, 1)) * (1 - np.clip(cv2.resize(gl, (w, h)), 0, 1))
    return out
def paper(im, fr=0, grain=.045, mis=1, vig=.30, dot=0.0):
    """print it: colours a hair out of place, paper grain, darker corners -> 8 bit bgr"""
    h, w = im.shape[:2]; u = w / 1080; o = im.copy(); d = max(1, int(round(mis * u)))
    if mis: o[..., 0] = np.roll(im[..., 0], (d, -d), (0, 1)); o[..., 2] = np.roll(im[..., 2], (-d, d), (0, 1))
    o = o * (1 + grain * noise(h, w, 2.2, 41 + (fr // 2) % 3)[..., None] + .03 * noise(h, w, 5, 5)[..., None]); x, y = grid(h, w); v = 1 - vig * np.clip(((x / w - .5) ** 2 * 1.5 + (y / h - .5) ** 2 * 1.35) * 2.0, 0, 1) ** 1.3; o = o * v[..., None]; return (np.clip(o, 0, 1) * 255 + .5).astype(np.uint8)[..., ::-1]
# ---------------------------------------------------------------- painted backgrounds
def grad(h, w, top, bot, p=1.0): t = (np.linspace(0, 1, h, dtype=np.float32) ** p)[:, None, None]; return np.broadcast_to(rgb(top) * (1 - t) + rgb(bot) * t, (h, w, 3)).copy()
def rays(im, cx, cy, col, n=26, seed=0, turn=0.0, amt=1.0, inner=0.0):
    """light beams from a point, hard edges like a comic cover"""
    h, w = im.shape[:2]; x, y = grid(h, w); a = np.arctan2(y - cy * h, x - cx * w) + turn; r = np.hypot(y - cy * h, x - cx * w) / h; rs = np.random.RandomState(seed); e = np.sort(rs.uniform(-math.pi, math.pi, n * 2)); i = np.searchsorted(e, ((a + math.pi) % (2 * math.pi) - math.pi).ravel()).reshape(h, w); m = ((i % 2 == 0) & (r > inner)).astype(np.float32) * amt; m = cv2.GaussianBlur(m, (0, 0), 1.0)[..., None]; return im * (1 - m) + rgb(col) * m
def halft(im, col, tone, p=16.0, ang=30):
    """big printed dots; tone = picture 0..1"""
    h, w = im.shape[:2]; m = sm(-.06, .06, tone - (1 - dots(h, w, p * w / 1080, ang)) * .98 - .01)[..., None]; return im * (1 - m) + rgb(col) * m
def bolt(im, p0, p1, seed=0, w0=16, col='#ffffff', glow='#58b4ff', branch=3, amt=1.0, jag=.16):
    """hand drawn lightning, points in pixels"""
    h, w = im.shape[:2]; u = w / 1080; rs = np.random.RandomState(seed); m = np.zeros((h, w), np.uint8)
    def go(a, b, wd, lv):
        a, b = np.array(a, float), np.array(b, float); pts = [a, b]
        for d in range(5):
            q = [pts[0]]
            for s, e in zip(pts[:-1], pts[1:]): v = e - s; n = np.array([-v[1], v[0]]); q += [(s + e) / 2 + n * rs.uniform(-jag, jag) * 1.5, e]
            pts = q
        for i, (s, e) in enumerate(zip(pts[:-1], pts[1:])):
            t = i / len(pts); cv2.line(m, tuple(int(v * 8) for v in s), tuple(int(v * 8) for v in e), 255, max(1, int(wd * u * (1 - .75 * t))), cv2.LINE_AA, 3)
            if lv and rs.rand() < .10: v = e - s; L = np.hypot(*(b - a)) * rs.uniform(.12, .35); an = math.atan2(*(b - a)[::-1]) + rs.uniform(-1, 1); go(e, e + L * np.array([math.cos(an), math.sin(an)]), wd * .45, lv - 1)
    go(p0, p1, w0, branch); f = m.astype(np.float32) / 255; s = cv2.resize(f, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA); g = cv2.resize(cv2.GaussianBlur(s, (0, 0), 4 * u) * 1.6 + cv2.GaussianBlur(s, (0, 0), 16 * u) * 2.6, (w, h)); im = 1 - (1 - np.clip(im, 0, 1)) * (1 - np.clip(g[..., None] * rgb(glow) * amt, 0, 1)); f = (f * amt)[..., None]; return im * (1 - f) + rgb(col) * f
def rain(im, fr, n=240, col='#cfe6ff', ang=14, amt=.55, seed=0, ln=(60, 200)):
    h, w = im.shape[:2]; u = w / 1080; rs = np.random.RandomState(seed + fr * 7); m = np.zeros((h, w), np.uint8); d = math.tan(math.radians(ang))
    for _ in range(n): x, y, L = rs.uniform(-.15, 1.15) * w, rs.uniform(-.1, 1) * h, rs.uniform(*ln) * u; cv2.line(m, (int(x), int(y)), (int(x - d * L), int(y + L)), int(rs.uniform(90, 255)), 1 + int(rs.rand() < .3), cv2.LINE_AA)
    f = (m.astype(np.float32) / 255 * amt)[..., None]; return im * (1 - f) + rgb(col) * f
def speed(im, cx, cy, fr, n=70, col='#ffffff', amt=.9, inner=.30, seed=0):
    """action lines pointing at a spot"""
    h, w = im.shape[:2]; rs = np.random.RandomState(seed + (fr // 2) * 13); m = np.zeros((h, w), np.uint8); c = np.array([cx * w, cy * h]); R = math.hypot(w, h)
    for _ in range(n):
        a = rs.uniform(0, 6.283); r0 = (inner + rs.uniform(0, .22)) * h; wd = rs.uniform(.002, .012); e = np.array([math.cos(a), math.sin(a)]); q = np.array([-e[1], e[0]]); cv2.fillConvexPoly(m, np.array([c + e * r0, c + e * R + q * R * wd, c + e * R - q * R * wd], np.int32), 255, cv2.LINE_AA)
    f = (m.astype(np.float32) / 255 * amt)[..., None]; return im * (1 - f) + rgb(col) * f
def cam2(im, zoom=1.0, dx=0.0, dy=0.0, rot=0.0, out=None):
    """2D camera on a finished picture (dx, dy in parts of the width)"""
    h, w = im.shape[:2]; ow, oh = out or (w, h); s = zoom * ow / w; M = cv2.getRotationMatrix2D((w / 2, h / 2), rot, s); M[0, 2] += ow / 2 - w / 2 + dx * ow; M[1, 2] += oh / 2 - h / 2 + dy * ow; return cv2.warpAffine(im, M, (ow, oh), flags=cv2.INTER_CUBIC if s > 1 else cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
# ---------------------------------------------------------------- one shot -> pictures. The drawing changes on every second picture (like a hand made film), the 2D camera moves on every one.
OV = 1.12                                                                                                      # 3D pictures are drawn a bit bigger than the screen, so the 2D camera can move
def put(shot, i, im): d = f'{OUT}/{shot}'; os.makedirs(d, exist_ok=True); cv2.imwrite(f'{d}/{i:04d}.jpg', im, [1, 95])
def run(shot, n, pic, cam=None, post=None, on=2, only=None, grain=.045):
    """pic(i, t) -> float rgb picture (any size); cam(t) -> dict(zoom, dx, dy, rot) or None; post(im, i, t) -> last drawing on the finished size. Pictures that exist are kept."""
    t0 = time.time(); k = 0; last = None; key = None
    for i in (only if only is not None else range(n)):
        name = shot if only is None else shot + '_t'
        if only is None and os.path.exists(f'{OUT}/{name}/{i:04d}.jpg'): continue
        j = i // on * on
        if j != key: last = pic(j, j / FPS); key = j
        t = i / FPS; c = dict(zoom=1.0, dx=0.0, dy=0.0, rot=0.0); c.update((cam(t) if cam else None) or {}); im = cam2(last.astype(np.float32), out=(W, H), **c)
        if post: im = post(im, i, t)
        put(name, i, paper(im, i, grain=grain)); k += 1
        if k in (1, 4) or k % 24 == 0: print(shot, i, 'of', n, f'{(time.time() - t0) / k:.2f} s each', flush=True)
    print(shot, 'DONE', flush=True)
def sheet(shot, ids, out, w=300):
    ims = [cv2.imread(f'{OUT}/{shot}/{i:04d}.jpg') for i in ids]; ims = [cv2.resize(q, (w, int(q.shape[0] * w / q.shape[1])), interpolation=cv2.INTER_AREA) for q in ims if q is not None]; cv2.imwrite(out, np.hstack(ims), [1, 90])
