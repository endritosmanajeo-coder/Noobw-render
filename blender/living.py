# The family's LIVING ROOM (same house, same scale and door as bedroom.py): plum wallpaper, big sofa, Mom's vase on its stand, floor lamp, bookshelf, plant.
# H = living.build() -> door, hall, lamp, moon, fill, floorlamp (point light), vase (empty), stand, cushions[], sofa_top z, mats
import bedroom as B; from bedroom import *; from bedroom import _st, _el, _noise, _hx, _grad
def t_wall():
    N = 2048; u = N / 4; im = Image.new('RGB', (N, N)); d = ImageDraw.Draw(im)
    for i in range(8): d.rectangle([i * u / 2, 0, (i + 1) * u / 2, N], fill=('#553a6b', '#604378')[i % 2])
    for i in range(8):
        for k in range(8):
            if (i + k) % 2: continue
            cx, cy = (i + 0.5) * u / 2, (k + 0.5) * u / 2
            for a in range(4): t = math.radians(45 + 90 * a); _el(d, cx + math.cos(t) * u * 0.052, cy + math.sin(t) * u * 0.052, u * 0.043, fill='#8565a2')
            _el(d, cx, cy, u * 0.028, fill='#e3b45f')
    im = im.resize((1024, 1024), Image.LANCZOS); n = _noise(1024, 1024, 0.8, 5, 3) * 2.2 + _noise(1024, 1024, 40, 40, 4) * 2.5; return Image.fromarray(np.clip(np.asarray(im, float) + n[..., None], 0, 255).astype(np.uint8))
def t_vase():
    W, Hh = 1024, 1024; im = Image.new('RGB', (W, Hh), '#f6f3ea'); d = ImageDraw.Draw(im); bl = '#2f62b8'
    for y0, y1 in ((40, 70), (90, 100), (900, 930), (950, 990)): d.rectangle([0, y0, W, y1], fill=bl)
    for i in range(8):
        cx = (i + 0.5) * W / 8; cy = 520 + (60 if i % 2 else -60)
        for a in range(6): t = a * math.pi / 3; _el(d, cx + math.cos(t) * 34, cy + math.sin(t) * 48, 23, 32, fill=bl)
        _el(d, cx, cy, 18, 25, fill='#efb23f'); d.line([(cx, cy + 90), (cx + 16, cy + 230)], fill='#4d9a62', width=9)
    return im
VASE = [(0.0, 0.0), (0.26, 0.0), (0.30, 0.03), (0.28, 0.10), (0.40, 0.28), (0.53, 0.55), (0.56, 0.80), (0.50, 1.06), (0.34, 1.30), (0.23, 1.46), (0.22, 1.60), (0.30, 1.74), (0.345, 1.80), (0.33, 1.83), (0.27, 1.77), (0.18, 1.60), (0.18, 1.48)]
def sofa(H, m):
    K = Kit('sofa'); c = m['sofa']; A = on_(K, T(1.6, 5.35, 0)); L = 7.6
    A(rbox(L, 2.9, 0.75, 0.16, 3), c, 0, 0.1, 0.80); A(rbox(L, 0.95, 2.9, 0.34, 4), c, 0, 1.05, 2.25)
    for s in (-1, 1): A(rbox(1.0, 3.1, 1.75, 0.38, 4), c, s * (L / 2 + 0.12), 0.05, 1.55)
    for i in range(3): A(rbox(2.32, 2.2, 0.62, 0.22, 4), m['sofa2'], (i - 1) * 2.34, -0.20, 1.42); A(rbox(2.30, 0.75, 1.75, 0.30, 4), m['sofa2'], (i - 1) * 2.34, 0.62, 2.50, rx=-0.16)
    for x in (-3.6, 3.6):
        for y in (-1.15, 1.2): A(lathe([(0, 0), (0.09, 0), (0.15, 0.42), (0, 0.42)], 16), m['wood'], x, y, 0)
    K.make(); H['sofa_top'] = 1.74; H['cushions'] = []
    for i, (x, mt, r) in enumerate(((-1.4, 'pil_y', 0.22), (4.4, 'pil_r', -0.25), (0.6, 'pil_b', 0.1))):
        k = Kit(f'cushion{i}'); k.add(rbox(1.25, 0.5, 1.25, 0.24, 5), m[mt]); o = k.make(None, T(x, 4.95, 2.35, rx=-0.28, ry=r)); H['cushions'].append(o)
def stand(H, m):
    K = Kit('stand'); A = on_(K, T(-3.75, 3.1, 0)); o = m['wood']
    A(lathe([(0, 0), (0.62, 0), (0.62, 0.10), (0.30, 0.20), (0.16, 0.34), (0.13, 0.6), (0.19, 1.0), (0.24, 1.35), (0.17, 1.7), (0.12, 2.1), (0.17, 2.42), (0.42, 2.60), (0.80, 2.66), (0.84, 2.71), (0.84, 2.78), (0.80, 2.82), (0, 2.82)], 36), o)
    A(lathe([(0, 0), (0.60, 0), (0.60, 0.014), (0, 0.014)], 36), m['white'], 0, 0, 2.822); H['stand'] = K.make(); H['stand_top'] = (-3.75, 3.1, 2.836)
    e = H['vase'] = empty('bd_vase', H['stand_top']); K = Kit('vase'); K.add(lathe(VASE, 48), m['vase']); H['vase_mesh'] = K.make(e)
    K = Kit('flowers'); r = random.Random(3)
    for i, mt in enumerate(('red', 'yellow', 'pink', 'white', 'orange')):
        a = i * 1.257; x, y, z = math.cos(a) * 0.36, math.sin(a) * 0.30, 2.62 + 0.22 * (i % 2); K.add(tube(curve([(math.cos(a) * 0.06, math.sin(a) * 0.06, 1.1), (x * 0.5, y * 0.5, 2.0), (x, y, z)], 5), 0.028, 6), m['green']); q = T(x, y, z)
        for p in range(6): b = p * PI / 3; K.add(ball(12), m[mt], q @ T(math.cos(b) * 0.135, math.sin(b) * 0.135, 0, s=(0.105, 0.105, 0.05)))
        K.add(ball(12), m['yellow' if mt != 'yellow' else 'orange'], q @ T(0, 0, 0.03, s=(0.075, 0.075, 0.06)))
    H['flowers'] = K.make(e)
def lamp_floor(H, m):
    K = Kit('floorlamp'); A = on_(K, T(6.6, 4.6, 0)); A(lathe([(0, 0), (0.72, 0), (0.72, 0.07), (0.15, 0.15), (0.055, 0.25), (0.055, 6.2), (0, 6.2)], 30), m['brass'])
    A(lathe([(0.98, 5.45), (1.0, 5.45), (0.60, 7.0), (0.58, 7.0)], 40), m['shade']); K.make(); H['floorlamp'] = light('POINT', (6.6, 4.6, 6.1), 1500, (1.0, 0.64, 0.32), 0.3, name='bd_floorlamp'); H['floorlamp'].visible_camera = False
def shelf_(H, m):
    K = Kit('bookshelf'); A = on_(K, T(-5.5, 6.35, 0)); w = m['wood']; r = random.Random(9); W, Hh = 4.6, 7.6
    for x in (-W / 2, W / 2): A(rbox(0.16, 1.2, Hh, 0.03, 1), w, x, 0, Hh / 2)
    A(cbox(W, 0.08, Hh), m['oak'], 0, 0.56, Hh / 2)
    for i in range(6): A(rbox(W, 1.2, 0.14, 0.03, 1), w, 0, 0, 0.10 + i * (Hh - 0.2) / 5)
    cols = ['red', 'orange', 'yellow', 'green', 'blue', 'mint', 'pink', 'white', 'cloth_n', 'cloth_p']
    for i in range(5):
        x = -W / 2 + 0.16; z = 0.18 + i * (Hh - 0.2) / 5
        while x < W / 2 - 0.3:
            if r.random() < 0.10: x += r.uniform(0.3, 0.6); continue
            t, h = r.uniform(0.12, 0.26), r.uniform(0.85, 1.22); A(rbox(t, 0.8, h, 0.025, 1), m[r.choice(cols)], x + t / 2, -0.05, z + h / 2); x += t + 0.012
    K.make()
def bits(H, m):
    K = Kit('rug'); K.add(lathe([(0, 0.05), (1.1, 0.05)], 72), m['cloth_y'], T(0.6, -0.4, 0, s=(1.35, 1.0, 1)))
    for a, b, mt in ((1.1, 1.9, 'cloth_w'), (1.9, 2.7, 'cloth_r'), (2.7, 3.4, 'cloth_w'), (3.4, 3.75, 'cloth_y')): K.add(lathe([(a, 0.05), (b, 0.05)] + ([(b + 0.03, 0.03), (b, 0.0)] if b > 3.7 else []), 72), m[mt], T(0.6, -0.4, 0, s=(1.35, 1.0, 1)))
    K.make(); K = Kit('pictures')
    for x, z, w, h, p in ((-0.7, 6.9, 1.9, 2.3, 'kid'), (1.7, 7.0, 2.1, 1.6, 'lake'), (4.0, 6.8, 1.7, 2.2, 'cat')): pictureframe(K, T(x, 6.95, z), w, h, m['brass'] if p == 'lake' else m['wood'], m[p])
    K.make(); K = Kit('plant'); A = on_(K, T(6.9, -1.6, 0)); A(lathe([(0, 0), (0.55, 0), (0.80, 1.3), (0.86, 1.3), (0.86, 1.45), (0.74, 1.45), (0.70, 1.2), (0, 1.2)], 30), m['orange']); r = random.Random(4)
    for i in range(15):
        a = i * 2.4; l = r.uniform(1.5, 2.4); h = 2.2 + 2.6 * (i / 15); pts = curve([(0, 0, 1.2), (math.cos(a) * l * 0.35, math.sin(a) * l * 0.35, h), (math.cos(a) * l, math.sin(a) * l, h - 0.35)], 6); A(tube(pts, 0.04, 6), m['green'])
        A(ball(14), m['green'], math.cos(a) * l * 0.8, math.sin(a) * l * 0.8, h - 0.08, rz=a, ry=0.35, s=(0.72, 0.30, 0.05))
    K.make()
def lights(H):
    H['moon'] = aim(light('SPOT', (18.5, 0.7, 11.6), 9000, (0.40, 0.60, 1.0), 0.35, name='bd_moon'), (0.5, 1.2, 1.0)); H['moon'].data.spot_size = rad(36); H['moon'].data.spot_blend = 0.1
    H['fill'] = aim(light('AREA', (3.2, -7.8, 9.4), 2300, (0.92, 0.80, 0.86), 3.0, name='bd_fill'), (-1.0, 2.0, 1.5)); H['lamp'] = light('POINT', (0.6, -2.2, 9.0), 900, (1.0, 0.74, 0.46), 0.6, name='bd_lamp')
    H['hall'] = light('POINT', (-10.5, -2.9, 8.3), 1500, (1.0, 0.66, 0.33), 0.35, name='bd_hall')
    for k in ('moon', 'fill', 'lamp', 'hall'): H[k].visible_camera = False
def build():
    B.RND = np.random.default_rng(29); H = dict(front=[], ceiling=[], prints=[], strings=[], pillows=[]); old = set(D.materials); keep = B.t_wallpaper; B.t_wallpaper = t_wall; m = B.materials(); B.t_wallpaper = keep
    m['sofa'] = mk('sofa', '#1f7f83', 0.92, 0.1); m['sofa2'] = mk('sofa2', '#2a969a', 0.92, 0.1); m['vase'] = mk('vase', img=bim('vase', t_vase()), rough=0.18, spec=0.6)
    for n, c in dict(pil_y='#f3bd3c', pil_r='#e2553f', pil_b='#f1ead9').items(): m[n] = mk(n, c, 0.92, 0.1)
    B.shell(H, m); B.doors(H, m); B.window(H, m); B.hall(H, m)
    for o in list(D.objects):
        if o.name.startswith('bd_closet'): D.objects.remove(o, do_unlink=True)
    K = Kit('patch'); K.add(cbox(4.7, 0.1, 9.7), m['wall'], T(-5.1, 7.02, 4.85)); K.make()
    for f in (sofa, stand, lamp_floor, shelf_, bits): f(H, m)
    lights(H); B.sky(); H['mats'] = m
    for x in set(D.materials) - old: x.cycles.emission_sampling = 'NONE'
    bpy.context.view_layer.update(); return H
