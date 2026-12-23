# kitchen.py - Mom's kitchen in the evening, 23 Dec 2026. The camera looks to +y; back wall y = 6, side walls x = -8 and 8, ceiling 10.6. Everything hangs on H['e'], so the room can stand anywhere.
#   import kitchen as KI; H = KI.build((0, -400, 0));  KI.score(H, 4, 0)  = the board on the fridge;  KI.lights(H, 1.0);  H['table'] can be hidden or moved
import math, random
import numpy as np
import bpy
from PIL import Image, ImageDraw, ImageFont
from mathutils import Vector, Matrix
import toon as TN
from toon import *
import breaker as BR
D = bpy.data; PI = math.pi; F1 = '/home/claude/.fonts/LuckiestGuy-Regular.ttf'
def font(sz):
    import glob
    for p in [F1] + glob.glob('/usr/share/fonts/**/LuckiestGuy*.ttf', recursive=True) + glob.glob('/root/.fonts/**/Luckiest*', recursive=True) + glob.glob('/usr/share/fonts/**/DejaVuSans-Bold.ttf', recursive=True):
        try: return ImageFont.truetype(p, sz)
        except Exception: pass
def pic(w, h, bg): im = Image.new('RGB', (w, h), bg); return im, ImageDraw.Draw(im)
def _tiles():
    im, d = pic(1024, 1024, '#efe4cc')
    for i in range(8):
        for j in range(8):
            c = '#e9dcc0' if (i + j) % 2 else '#4fa39a'; d.rectangle((i * 128 + 2, j * 128 + 2, i * 128 + 126, j * 128 + 126), fill=c); d.line((i * 128 + 6, j * 128 + 8, i * 128 + 120, j * 128 + 8), fill='#ffffff' if (i + j) % 2 else '#74bdb4', width=4)
    return im
def _wall():
    im, d = pic(1024, 1024, '#ffd98a')
    for i in range(16): d.rectangle((i * 64, 0, i * 64 + 32, 1024), fill='#ffcf72')
    for i in range(8):
        for j in range(8):
            x, y = i * 128 + 48 + 64 * (j % 2), j * 128 + 64
            for k in range(6): a = k * PI / 3; d.ellipse((x + 11 * math.cos(a) - 8, y + 11 * math.sin(a) - 8, x + 11 * math.cos(a) + 8, y + 11 * math.sin(a) + 8), fill='#ff8f6b')
            d.ellipse((x - 6, y - 6, x + 6, y + 6), fill='#fff3d0')
    return im
def _checks():
    im = Image.new('RGB', (512, 512), '#fbf5ea'); o = Image.new('RGBA', (512, 512), (0, 0, 0, 0)); d = ImageDraw.Draw(o); n = 10; w = 512 / n
    for i in range(0, n, 2): d.rectangle((i * w, 0, (i + 1) * w, 512), fill=(214, 52, 62, 130)); 
    o2 = Image.new('RGBA', (512, 512), (0, 0, 0, 0)); d = ImageDraw.Draw(o2)
    for i in range(0, n, 2): d.rectangle((0, i * w, 512, (i + 1) * w), fill=(214, 52, 62, 130))
    im = Image.alpha_composite(Image.alpha_composite(im.convert('RGBA'), o), o2).convert('RGB'); return im
def _evening():
    im = Image.new('RGB', (512, 512)); p = np.zeros((512, 512, 3), np.float32); g = np.linspace(0, 1, 512)[:, None]; a, b, c = [np.array(q, np.float32) for q in ((60, 70, 140), (240, 120, 110), (255, 205, 120))]; q = np.where(g < .55, a * (1 - g / .55) + b * g / .55, b * (1 - (g - .55) / .45) + c * (g - .55) / .45); p[:] = q[:, None]; im = Image.fromarray(p.astype(np.uint8)); d = ImageDraw.Draw(im)
    for x, h, w in ((0, 120, 120), (110, 170, 90), (190, 100, 130), (310, 190, 80), (380, 130, 132)): d.rectangle((x, 512 - h, x + w, 512), fill='#3a2a55'); [d.rectangle((x + 16 + i * 30, 512 - h + 24 + j * 40, x + 28 + i * 30, 512 - h + 44 + j * 40), fill='#ffd36b') for i in range(max(1, w // 32)) for j in range(h // 44) if (i * 7 + j * 3 + x) % 3]
    [d.ellipse((x, y, x + 3, y + 3), fill='#ffffff') for x, y in ((60, 40), (140, 90), (230, 30), (330, 70), (420, 40), (470, 120))]; return im
def board_image(mom, mon):
    im, d = pic(640, 800, '#24463c'); d.rectangle((0, 0, 639, 799), outline='#b98352', width=26); W = '#f6f3e6'; f = font(104); d.text((320, 130), 'MOM', font=f, fill='#ffb3d3', anchor='mm'); d.text((320, 300), str(mom), font=font(210), fill=W, anchor='mm'); d.line((110, 410, 530, 404), fill=W, width=7); d.text((320, 490), 'MONSTERS', font=font(84), fill='#9fe08a', anchor='mm'); d.text((320, 655), str(mon), font=font(210), fill=W, anchor='mm'); r = random.Random(2); [d.point((r.randrange(30, 610), r.randrange(30, 770)), fill='#6d8a80') for _ in range(5000)]; return im
def _img(name, im): a = np.asarray(im.convert('RGBA'), np.float32)[::-1] / 255; q = D.images.new(name, a.shape[1], a.shape[0]); q.pixels.foreach_set(a.ravel()); q.update(); q.pack(); return q
def quad(name, w, h, m, parent, loc, rot=(0, 0, 0), uv=(1, 1)):
    """a flat picture: w across x, h up z, looks to -y"""
    me = D.meshes.new(name); me.from_pydata([(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [], [(0, 1, 2, 3)]); l_ = me.uv_layers.new(name='UVMap'); [setattr(l_.data[i], 'uv', q) for i, q in enumerate(((0, 0), (uv[0], 0), (uv[0], uv[1]), (0, uv[1])))]; me.materials.append(m); me.update(); return obj(name, me, loc, rot, parent)
def build(at=(0, -400, 0)):
    H = {}; e = H['e'] = empty('kitchen', at); P = lambda nm, im, r=.6, **k: BR.picture_mat(nm, im, r, **k); wood = mat('#a8683a', .6); dwood = mat('#7d4a29', .6); white = mat('#fbf4e6', .45); mint = mat('#9fd8c6', .30, .6); red = mat('#d6343e', .4, .5); steel = mat('#c4ccd6', .25, .7, 0, .85); dark = mat('#2b2533', .6); cream = mat('#fff0cf', .5)
    quad('k_floor', 16, 16, P('k_tiles', _tiles(), .35, spec=.5), e, (0, -1.5, 0), (-PI / 2, 0, 0), (1, 1)); wm = P('k_wall', _wall(), .85); quad('k_back', 16, 10.6, wm, e, (0, 6, 5.3), uv=(1, .66)); quad('k_left', 16, 10.6, wm, e, (-8, -1.5, 5.3), (0, 0, PI / 2), (1, .66)); quad('k_right', 16, 10.6, wm, e, (8, -1.5, 5.3), (0, 0, -PI / 2), (1, .66)); quad('k_ceil', 16, 16, mat('#fff6e2', .9), e, (0, -1.5, 10.6), (PI / 2, 0, 0)); obj('k_skirting', box_mesh(16, .16, .5), (0, 5.95, .25), (0, 0, 0), e, white); quad('k_front', 16, 10.6, mat('#ffd98a', .9), e, (0, -9.5, 5.3), (0, 0, PI))
    # window with the evening town, curtains
    H['win'] = quad('k_sky', 3.4, 3.4, P('k_eve', _evening(), .9, emit=1.1), e, (-1.6, 5.93, 6.7)); [obj('k_fr', box_mesh(*s_), l_, (0, 0, 0), e, white) for s_, l_ in (((3.9, .2, .25), (-1.6, 5.86, 8.5)), ((4.2, .5, .22), (-1.6, 5.7, 4.92)), ((.25, .2, 3.6), (-3.4, 5.86, 6.7)), ((.25, .2, 3.6), (.2, 5.86, 6.7)), ((.12, .14, 3.4), (-1.6, 5.88, 6.7)), ((3.4, .14, .12), (-1.6, 5.88, 6.8)))]; cu = cloth('#ff8fa8', 'k_curt', folds=.7, scale=4.0)
    for sx in (-1, 1): V = [[(-1.6 + sx * (1.95 - .85 * u * (1 - .35 * (1 - abs(2 * z - 1)))) , 5.72 + .10 * math.sin(u * 26), 8.7 - 3.9 * z) for u in np.linspace(0, 1, 26)] for z in np.linspace(0, 1, 9)]; n = 26; me = D.meshes.new('k_cu'); me.from_pydata([p for r in V for p in r], [], [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(8) for j in range(25)]); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.materials.append(cu); obj('k_cu', me, parent=e)
    obj('k_rod', cyl_mesh(.07, 4.6, 14, .02), (-1.6, 5.7, 8.78), (0, PI / 2, 0), e, dwood)
    # counter with sink and stove, cupboards on the wall
    rbox('k_cnt', 4.55, 1.05, 0, 2.55, .06, cream, e, loc=(-3.4, 4.8, 0), e=9, ink=.02); rbox('k_top', 4.7, 1.15, 2.55, 2.80, .06, wood, e, loc=(-3.4, 4.75, 0), e=9, ink=.02)
    for i in range(4): x = -6.6 + i * 2.15; rbox('k_dr', .92, .05, .35, 2.25, .06, mint, e, loc=(x, 3.72, 0), e=8, ink=.014); obj('k_kn', sphere_mesh(.10, 14), (x + .62, 3.6, 1.95), (0, 0, 0), e, steel)
    for x in (-6.55, -4.35): rbox('k_up', 1.02, .62, 6.3, 9.0, .08, mint, e, loc=(x, 5.3, 0), e=8, ink=.018); obj('k_kn', sphere_mesh(.10, 14), (x + .70, 4.62, 6.7), (0, 0, 0), e, steel)
    rbox('k_stove', 1.12, 1.1, 0, 2.86, .08, white, e, loc=(2.5, 4.75, 0), e=8, ink=.02); rbox('k_oven', .82, .05, .55, 1.95, .10, dark, e, loc=(2.5, 3.62, 0), e=6, ink=.012); obj('k_glow', box_mesh(1.3, .03, .9), (2.5, 3.55, 1.25), (0, 0, 0), e, mat('#ff9a3c', .5, .2, 1.6)); [obj('k_knob', cyl_mesh(.12, .12, 16, .02), (1.8 + i * .47, 3.6, 2.45), (PI / 2, 0, 0), e, red) for i in range(4)]
    pot = obj('k_pot', cyl_mesh(.62, .85, 32, .05), (2.35, 4.6, 3.34), (0, 0, 0), e, red); add_ink(pot, .02); lid = obj('k_lid', sphere_mesh(.64, 28), (2.35, 4.6, 3.76), (0, 0, 0), e, steel, scale=(1, 1, .28)); add_ink(lid, .02); obj('k_lk', sphere_mesh(.11, 14), (2.35, 4.6, 4.0), (0, 0, 0), e, dark); H['lid'] = lid; rbox('k_hood', 1.2, .9, 6.6, 7.3, .1, steel, e, loc=(2.5, 5.0, 0), e=7, ink=.02, top=.6); rbox('k_pipe', .45, .45, 7.2, 10.6, .05, steel, e, loc=(2.5, 5.4, 0), e=7, ink=.015)
    # the fridge with the board
    rbox('k_fr1', 1.55, 1.25, .25, 4.9, .28, mint, e, loc=(5.75, 4.6, 0), e=5, ink=.028); rbox('k_fr2', 1.55, 1.25, 5.0, 7.7, .28, mint, e, loc=(5.75, 4.6, 0), e=5, ink=.028); [obj('k_h', cyl_mesh(.08, L, 14, .03), (4.55, 3.20, z), (0, 0, 0), e, steel) for z, L in ((4.0, 1.4), (5.7, .9))]
    H['board_m'] = P('k_board', board_image(4, 0), .8); H['board'] = quad('k_bd', 1.7, 2.12, H['board_m'], e, (5.95, 3.27, 3.45), (0, 0, 0)); [obj('k_mag', cyl_mesh(.11, .07, 16, .02), (5.95 + x, 3.22, z), (PI / 2, 0, 0), e, mat(c, .4, .5)) for x, z, c in ((-.7, 4.42, '#ffd049'), (.7, 4.42, '#ff6fae'), (-.95, 6.6, '#4f8de0'), (.4, 7.0, '#ffd049'), (.1, 5.9, '#d6343e'))]
    # table: cloth, plates, peas, glasses, the empty cookie jar
    t = H['table'] = empty('k_table', (0, 0, 0), e); ck = P('k_check', _checks(), .85); me = D.meshes.new('k_cl'); X, Y = 3.3, 1.55; n = 60; a = np.linspace(0, 2 * PI, n * 4, endpoint=False); rim = lambda k, z, w: [(X * k * np.sign(math.cos(q)) * abs(math.cos(q)) ** .28 * (1 + w * math.sin(q * 34)), Y * k * np.sign(math.sin(q)) * abs(math.sin(q)) ** .28 * (1 + w * math.sin(q * 34)), z) for q in a]; R = [rim(.02, 2.72, 0), rim(.6, 2.72, 0), rim(.985, 2.72, 0), rim(1.0, 2.69, 0), rim(1.01, 2.4, .008), rim(1.03, 1.75, .02)]; k = len(a); V = [p for r in R for p in r]; me.from_pydata(V, [], [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j)[::-1] for i in range(5) for j in range(k)]); uv = me.uv_layers.new(name='UVMap'); [setattr(uv.data[l.index], 'uv', (V[l.vertex_index][0] * .30 + .5 + .0, V[l.vertex_index][1] * .30 + .5 + (V[l.vertex_index][2] - 2.7) * .3)) for l in me.loops]; me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.materials.append(ck); add_ink(obj('k_cloth', me, parent=t), .02); [rbox('k_leg', .16, .16, 0, 2.6, .04, dwood, t, loc=(sx * 2.7, sy * 1.1, 0), e=7, ink=.014) for sx in (-1, 1) for sy in (-1, 1)]
    green = mat('#5fae3f', .55); r = random.Random(4); pea = sphere_mesh(.09, 12)
    def plate(x, y): o = obj('k_pl', cyl_mesh(.62, .07, 40, .03), (x, y, 2.77), (0, 0, 0), t, white); add_ink(o, .012); obj('k_pl2', cyl_mesh(.44, .03, 40, .01), (x, y, 2.815), (0, 0, 0), t, mat('#e8dcc4', .5)); return o
    H['plates'] = [plate(x, y) for x, y in ((-1.9, .55), (1.0, .55), (2.45, -.35))]
    for x, y in ((-1.9, .55), (1.0, .55), (2.45, -.35)):
        for i in range(16): q, w = r.uniform(0, 6.28), r.uniform(0, .30); obj('k_pea', pea, (x + w * math.cos(q), y + w * math.sin(q), 2.90 + (.10 if i > 10 else 0)), (0, 0, 0), t, green)
        for i in range(2): br_ = empty('k_bro', (x + .20 - .4 * i, y - .22, 2.84), t); obj('k_bs', cyl_mesh(.06, .22, 10, .02), (0, 0, .1), (0, 0, 0), br_, mat('#9ccf6a', .6)); [obj('k_bh', sphere_mesh(.12, 12), (.10 * math.cos(q * 1.26), .10 * math.sin(q * 1.26), .28 + .03 * (q % 2)), (0, 0, 0), br_, mat('#3f8f3a', .8)) for q in range(5)]
    J = H['jar'] = empty('k_jar', (-.45, -.35, 2.74), t); j_ = obj('k_jg', cyl_mesh(.46, .95, 32, .10), (0, 0, .50), (0, 0, 0), J, mat('#dff1f5', .06, .9, .05, 0, .34)); obj('k_jl', cyl_mesh(.38, .16, 28, .04), (.70, -.25, .08), (0, .0, 0), J, red); lb, d = pic(420, 200, '#fff6df'); d.rectangle((4, 4, 415, 195), outline='#c98a4b', width=10); d.text((210, 104), 'COOKIES', font=font(86), fill='#8a4b22', anchor='mm'); quad('k_lab', .62, .30, P('k_labm', lb, .8), J, (0, -.475, .50)); [obj('k_cr', sphere_mesh(.035, 8), (r.uniform(-.8, .9), r.uniform(-.75, -.45), .02), (0, 0, 0), J, mat('#b9783c', .8)) for _ in range(26)]
    # lamp over the table and the light of the room
    L = H['lamp'] = empty('k_lamp', (0, 0, 9.0), e); obj('k_cord', cyl_mesh(.03, 1.8, 8, .0), (0, 0, .9), (0, 0, 0), L, dark); sh = rbox('k_shade', 1.05, 1.05, -.75, .15, .03, red, L, e=2.0, ink=.02, top=.35, n=40); obj('k_bulb', sphere_mesh(.30, 20), (0, 0, -.62), (0, 0, 0), L, mat('#fff1c4', .5, .2, 6.0))
    k1 = light('AREA', (at[0], at[1] - .5, at[2] + 8.0), 0, size=2.0, name='k_warm'); k1.rotation_euler = (0, 0, 0); k1.data.color = (1.0, .80, .52); k2 = light('AREA', (at[0] - 1.6, at[1] + 4.9, at[2] + 6.8), 0, size=3.0, name='k_win'); k2.rotation_euler = (-PI / 2 + .3, 0, 0); k2.data.color = (1.0, .62, .55); k3 = light('AREA', (at[0], at[1] - 8.8, at[2] + 7.5), 0, size=6.0, name='k_room'); k3.rotation_euler = (math.radians(60), 0, 0); k3.data.color = (1.0, .90, .78); H['L'] = (k1, k2, k3); return H
def lights(H, k=1.0): [setattr(l.data, 'energy', e * k) for l, e in zip(H['L'], (900, 260, 520))]
def score(H, a, b):
    t = [n for n in H['board_m'].node_tree.nodes if n.type == 'TEX_IMAGE'][0]; t.image = _img(f'board{a}{b}', board_image(a, b))
