# monsterroom.py - 29 Dec 2026: the same bedroom, but the MONSTER's child lives here. Import it BEFORE bedroom.build(): it changes wallpaper, colours, posters.
import math, random, colorsys, numpy as np, bedroom as B
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FNT = '/root/.fonts/LuckiestGuy-Regular.ttf'; F = lambda z: ImageFont.truetype(FNT, z); PI = math.pi
def shift(im, dh, ks=1.0, kv=1.0):
    a = np.asarray(im.convert('HSV'), float); a[..., 0] = (a[..., 0] + dh * 255) % 255; a[..., 1] = np.clip(a[..., 1] * ks, 0, 255); a[..., 2] = np.clip(a[..., 2] * kv, 0, 255); return Image.fromarray(a.astype(np.uint8), 'HSV').convert('RGB')
def hexs(h, dh, ks=1.0, kv=1.0): r, g, b = B._hx(h); q = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255); r, g, b = colorsys.hsv_to_rgb((q[0] + dh) % 1, min(1, q[1] * ks), min(1, q[2] * kv)); return '#%02x%02x%02x' % (int(r * 255), int(g * 255), int(b * 255))
def bone(d, x, y, L, a, w, col):
    dx, dy = math.cos(a) * L / 2, math.sin(a) * L / 2; d.line((x - dx, y - dy, x + dx, y + dy), fill=col, width=int(w)); r = w * .72
    for s in (-1, 1):
        for q in (-1, 1): cx, cy = x + s * dx - q * math.sin(a) * w * .55, y + s * dy + q * math.cos(a) * w * .55; d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col)
def t_wallpaper():
    N = 2048; u = N / 4; im = Image.new('RGB', (N, N)); d = ImageDraw.Draw(im); [d.rectangle([i * u / 2, 0, (i + 1) * u / 2, N], fill=('#3d2b60', '#48346f')[i % 2]) for i in range(8)]
    for i in range(9): [d.line([((i * .5 + o) * u, 0), ((i * .5 + o) * u, N)], fill='#6b55a0', width=6) for o in (-.022, .022)]
    for i in range(8):
        for k in range(4):
            cx, cy = (i + .5) * u / 2, (k + (.27 if i % 2 else .77)) * u; q = (i + 3 * k) % 4
            for oy in (-N, 0, N):
                y = cy + oy
                if q == 0: bone(d, cx, y, .17 * u, .7 + i, .045 * u, '#d9cfee')
                elif q == 1: [d.ellipse((cx + s * .055 * u - .042 * u, y - .05 * u, cx + s * .055 * u + .042 * u, y + .05 * u), fill='#c9f26b') for s in (-1, 1)]; [d.ellipse((cx + s * .055 * u - .014 * u, y - .03 * u, cx + s * .055 * u + .014 * u, y + .03 * u), fill='#241636') for s in (-1, 1)]
                elif q == 2: d.polygon([(cx - .16 * u, y - .03 * u), (cx - .06 * u, y - .02 * u), (cx - .03 * u, y - .07 * u), (cx, y - .03 * u), (cx + .03 * u, y - .07 * u), (cx + .06 * u, y - .02 * u), (cx + .16 * u, y - .03 * u), (cx + .10 * u, y + .05 * u), (cx + .05 * u, y + .02 * u), (cx, y + .07 * u), (cx - .05 * u, y + .02 * u), (cx - .10 * u, y + .05 * u)], fill='#8d74c9')
                else: d.polygon([(cx - .05 * u, y - .05 * u), (cx + .05 * u, y - .05 * u), (cx, y + .08 * u)], fill='#f3ead2')
    im = im.resize((1024, 1024), Image.LANCZOS); n = B._noise(1024, 1024, .8, 5, 3) * 2.2 + B._noise(1024, 1024, 40, 40, 4) * 2.5; return Image.fromarray(np.clip(np.asarray(im, float) + n[..., None], 0, 255).astype(np.uint8))
def human():
    """HUMANS ARE REAL! a blurry photo of a kid with a W on his head, walking through the woods"""
    W, H = 1200, 1600; im = Image.new('RGB', (W, H), '#e9dcb8'); d = ImageDraw.Draw(im); ph = Image.new('RGB', (960, 900), '#4d6b52'); p = ImageDraw.Draw(ph); r = random.Random(5); p.rectangle((0, 640, 960, 900), fill='#5b5a35')
    for i in range(15): x = r.randint(-30, 960); w = r.randint(24, 80); p.rectangle((x, 0, x + w, 660 + r.randint(0, 60)), fill=('#2c3a2e', '#364a39', '#26312a')[i % 3])
    K = '#2a211c'; p.rounded_rectangle((420, 330, 590, 480), 30, fill='#6b4b38'); p.polygon([(400, 350), (385, 215), (455, 300), (505, 200), (555, 300), (625, 215), (610, 350)], fill=K); p.rounded_rectangle((410, 480, 600, 690), 26, fill='#7c6a2f'); p.polygon([(420, 690), (505, 690), (430, 850), (340, 850)], fill=K); p.polygon([(505, 690), (590, 690), (690, 840), (610, 860)], fill=K); p.line((420, 520, 330, 650), fill='#7c6a2f', width=56); p.line((590, 520, 690, 620), fill='#7c6a2f', width=56)
    ph = ph.filter(ImageFilter.GaussianBlur(11)); q = np.asarray(ph, float); q += np.random.default_rng(1).normal(0, 13, q.shape); im.paste(Image.fromarray(np.clip(q, 0, 255).astype(np.uint8)), (120, 330)); d.rectangle((120, 330, 1080, 1230), outline='#2a1f1a', width=10); d.text((600, 180), 'HUMANS', font=F(250), fill='#c1272d', anchor='mm'); d.text((600, 1400), 'ARE REAL!', font=F(212), fill='#c1272d', anchor='mm'); return B._frame(im, 40)
def mommy():
    """his mother in a golden heart"""
    W, H = 1200, 1600; im = Image.new('RGB', (W, H), '#e5668f'); d = ImageDraw.Draw(im); [d.ellipse((x - 26, y - 26, x + 26, y + 26), fill='#ee86a8') for x in range(0, W + 1, 150) for y in range(0, H + 1, 150)]
    d.ellipse((330, 330, 870, 1250), fill='#d8d2c4', outline='#1c1424', width=16); d.ellipse((372, 470, 828, 1130), fill='#9fdc93')
    for x in (470, 730): d.ellipse((x - 105, 560, x + 105, 770), fill='#17131f'); d.ellipse((x - 26, 620, x + 26, 712), fill='#fff6c8'); [d.line((x + s * 60 + q * 22 * s, 590 - q * 6, x + s * 118 + q * 26 * s, 540 - q * 22), fill='#17131f', width=12) for s in ((-1,) if x < 600 else (1,)) for q in range(3)]
    d.rounded_rectangle((500, 830, 700, 1150), 70, fill='#17131f'); [d.polygon([(508, 850 + 44 * i), (508, 890 + 44 * i), (608, 870 + 44 * i)], fill='#fffaf0') for i in range(7)]; [d.polygon([(692, 872 + 44 * i), (692, 912 + 44 * i), (592, 892 + 44 * i)], fill='#fffaf0') for i in range(6)]
    for x, y in ((400, 360), (600, 300), (800, 360)): d.rounded_rectangle((x - 120, y - 70, x + 120, y + 70), 60, fill='#35c6c0', outline='#17131f', width=14)
    d.text((600, 160), 'I LOVE', font=F(170), fill='#fff6df', anchor='mm', stroke_width=12, stroke_fill='#7d1d44'); d.text((600, 1410), 'MOMMY', font=F(250), fill='#fff6df', anchor='mm', stroke_width=14, stroke_fill='#7d1d44'); return B._frame(im, 56, '#e8b53e')
_cat, _cloth, _mk, _wallp = B.art_cat, B.t_cloth, B.mk, B.t_wallpaper
B.t_wallpaper = t_wallpaper; B.art_planet = human; B.art_rocket = mommy; B.art_cat = lambda: shift(_cat(), .22, 1.0, .85)
def cloth_(base, kind, c2, n=512): q = {'#a4c4e0': ('#4d3f78', '#a9e05f'), '#f2f3ef': ('#cbd6b8', '#5f8f4a'), '#4f86b8': ('#6f3f86', '#f3ead2'), '#e8a93a': ('#8d2f63', '#73244f')}.get(base, (base, c2)); return _cloth(q[0], kind, q[1], n)
B.t_cloth = cloth_; RAMP = dict(cream=(.52, 1.1, .62), ceiling=(.12, 1.0, .55), wood=(.72, .55, .75), oak=(.70, .55, .72), birch=(.62, .6, .7), aqua=(.25, .9, .75), closet=(.65, 1.0, .8), plaster=(.60, 1.6, .60)); COL = dict(bulb='#a8ff58', glowstar='#d59bff')
def mk_(name, col='#ffffff', rough=.55, spec=.3, metal=0., emit=0., img=None, ramp=None, uvs=1., shift=False):
    if ramp and name in RAMP: ramp = tuple(hexs(h, *RAMP[name]) for h in ramp)
    return _mk(name, COL.get(name, col), rough, spec, metal, emit, img, ramp, uvs, shift)
B.mk = mk_
def recolour(o, dh=.30, ks=.9, kv=.80):
    """turns the colours of a picture that is already on a thing (the patchwork blanket)"""
    import bpy
    for sl in o.material_slots:
        for nd in sl.material.node_tree.nodes if sl.material and sl.material.use_nodes else []:
            if nd.type == 'TEX_IMAGE' and nd.image and nd.image.size[0] > 300:
                im = nd.image; w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(h, w, 4); q = Image.fromarray((np.clip(a[..., :3], 0, 1) * 255).astype(np.uint8)); f = f'/tmp/_rc_{o.name}.png'; shift_(q, dh, ks, kv).transpose(Image.FLIP_TOP_BOTTOM).save(f); nd.image = bpy.data.images.load(f, check_existing=False); return True
shift_ = shift
