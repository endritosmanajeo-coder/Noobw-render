# gadgets.py - things for a chase, 23 Dec 2026: a washing machine that is a rocket, a steel door with ten locks, a phone with MOM on it.
import math, random
import numpy as np
import bpy
from PIL import Image, ImageDraw
from mathutils import Vector, Matrix
import toon as TN
from toon import *
import breaker as BR, kitchen as KI, socks as SO
D = bpy.data; PI = math.pi
class Washer:
    """washing machine rocket: 4.6 wide, 6 high, round window with a hole, fins and fire. .set(loc, rot, fire, T); s.drum = empty that spins, for whoever is inside"""
    def __init__(s, sc=1.0):
        e = s.e = empty('washer', (0, -900, 0)); e.scale = (sc,) * 3; wh = mat('#f6f7fa', .28, .7); gr = mat('#c7ced9', .3, .6, 0, .7); dk = mat('#14131f', .7); red = mat('#e23b3b', .35, .6); blu = mat('#3f7de0', .4, .5); n = 72; a = np.linspace(0, 2 * PI, n, endpoint=False)
        sq = lambda k, z0=0: [(2.3 * k * np.sign(math.cos(q)) * abs(math.cos(q)) ** .22, 0, 3.0 + 3.0 * k * np.sign(math.sin(q)) * abs(math.sin(q)) ** .22) for q in a]; ci = lambda r, y: [(r * math.cos(q), y, 2.7 + r * math.sin(q)) for q in a]; F = lambda y, k: [(x, y, z) for x, _, z in sq(k)]
        SO.rings('wa_body', [F(2.0, .93), F(2.1, .97), F(1.95, 1.0), F(-1.8, 1.0), F(-2.0, .97), F(-2.06, .93), ci(1.72, -2.06), ci(1.60, -2.02), ci(1.56, -1.7)], wh, e, ink=.03, flip=True); SO.rings('wa_back', [F(2.0, .93), [(0, 2.0, 3.0)] * n], wh, e, ink=0); SO.rings('wa_drum', [ci(1.56, -1.7), ci(1.95, -1.2), ci(1.95, 1.7), [(0, 1.7, 2.7)] * n], mat('#8791a3', .35, .6, .06, .6), e, ink=0, flip=True)
        SO.rings('wa_ring', [ci(1.98, -2.04), ci(2.0, -2.22), ci(1.86, -2.34), ci(1.66, -2.30), ci(1.60, -2.1)], gr, e, ink=.024, flip=True); s.glass = obj('wa_glass', sphere_mesh(1, 40).copy(), (0, -2.02, 2.7), (0, 0, 0), e, mat('#bfe4ff', .04, 1.0, .02, 0, .15), scale=(1.62, .55, 1.62)); s.glass.visible_shadow = False
        rbox('wa_dr', .62, .05, 5.05, 5.62, .06, gr, e, loc=(-1.45, -2.08, 0), e=7, ink=.014); k = obj('wa_kn', cyl_mesh(.30, .22, 28, .05), (1.45, -2.12, 5.35), (PI / 2, 0, 0), e, blu); add_ink(k, .016); im = Image.new('RGB', (300, 120), '#0e2a1c'); d = ImageDraw.Draw(im); d.text((150, 62), 'MOON', font=KI.font(80), fill='#6cff9c', anchor='mm'); KI.quad('wa_sc', .95, .38, BR.picture_mat('wa_scm', im, .4, emit=1.4), e, (.28, -2.10, 5.35))
        for q in range(3): b = PI / 2 + 2 * PI * q / 3 + PI; f = empty('wa_f', (0, 0, 0), e); f.rotation_euler = (0, 0, b + PI / 2); V = [(2.1, -.12, 2.2), (3.9, -.12, -.9), (3.9, -.12, -1.5), (2.1, -.12, .1), (2.1, .12, 2.2), (3.9, .12, -.9), (3.9, .12, -1.5), (2.1, .12, .1)]; me = D.meshes.new('wa_fin'); me.from_pydata(V, [], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]); me.materials.append(red); add_ink(obj('wa_fin', me, parent=f), .025)
        SO.rings('wa_noz', [[(r * math.cos(q), r * math.sin(q), z) for q in a[::2]] for r, z in ((.8, .05), (.9, -.3), (1.35, -.95), (1.2, -.95), (.6, -.2))], mat('#5a6273', .35, .6, 0, .8), e, ink=.024, flip=True); s.fl = [obj('wa_fire', sphere_mesh(1, 24).copy(), (0, 0, -1.6), (0, 0, 0), e, mat(c, .6, 0, k_, 0, al), scale=(1, 1, 1)) for c, k_, al in (('#ff6a1f', 3.5, .75), ('#ffc531', 6.0, .85), ('#fff6cf', 9.0, 1.0))]; s.drum = empty('wa_spin', (0, 0, 2.7), e); s.lamp = light('AREA', (0, -900, 0), 0, size=1.2, name='wa_lamp'); s.lamp.parent = e; s.lamp.location = (0, -3.6, 5.2); s.lamp.rotation_euler = (math.radians(48), 0, 0); s.lamp.data.color = (1, .95, .85); s.all = list(e.children_recursive)
    def set(s, loc, rot=(0, 0, 0), fire=1.0, T=0.0, spin=0.0):
        s.e.location = loc; s.e.rotation_euler = rot; s.drum.rotation_euler = (0, spin, 0)
        for i, o in enumerate(s.fl): k = fire * (1 - .24 * i) * (1 + .16 * math.sin(T * 61 + i * 2)); o.scale = (max(.01, 1.05 * min(1, k * 1.2) * (1 - .22 * i)),) * 2 + (max(.01, 2.7 * k),); o.location = (0, 0, -.9 - 1.9 * k); o.hide_render = fire < .02
    def park(s): s.e.location = (0, -900, 0); s.lamp.data.energy = 0
def padlock_mesh(body, steel, r=.34):
    """one mesh: body and shackle"""
    b = rbox('pl_b', r, r * .42, -r * 1.5, 0, .06, body, None, e=5, ink=0, n=20); T = []; n = 10
    for i in range(17): a = PI * i / 16; T.append((r * .62 * math.cos(a), r * .95 * math.sin(a) + .02))
    V, F = [], []
    for i, (x, z) in enumerate(T):
        t = (T[min(i + 1, 16)][0] - T[max(i - 1, 0)][0], T[min(i + 1, 16)][1] - T[max(i - 1, 0)][1]); L = math.hypot(*t); nx, nz = -t[1] / L, t[0] / L
        for j in range(n): q = 2 * PI * j / n; V.append((x + nx * .075 * math.cos(q), .075 * math.sin(q), z + nz * .075 * math.cos(q)))
    F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(16) for j in range(n)]; me = D.meshes.new('pl_s'); me.from_pydata(V, [], F); me.materials.append(steel); o = obj('pl_s', me); import bmesh; bm = bmesh.new(); bm.from_mesh(b.data); k = len(bm.faces); bm.from_mesh(me); bm.faces.ensure_lookup_table(); [setattr(f, 'material_index', 1) for f in bm.faces[k:]]; [setattr(f, 'smooth', True) for f in bm.faces]; out = D.meshes.new('padlock'); bm.to_mesh(out); bm.free(); out.materials.append(body); out.materials.append(steel); D.objects.remove(b); D.objects.remove(o); return out
def vault(W=5.0, H=8.4, seed=4):
    """the MOM-PROOF door: a BR.Broken with steel pieces, bolts and ten padlocks. looks to -y"""
    im = Image.new('RGB', (800, 1344), '#8894a6'); d = ImageDraw.Draw(im); r = random.Random(1); [d.line((0, y, 800, y + r.randint(-3, 3)), fill=r.choice(('#8f9bad', '#818d9f', '#8a96a8')), width=3) for y in range(0, 1344, 5)]; [d.rectangle((30, y, 770, y + 14), fill='#5f6b7d') for y in (40, 420, 900, 1290)]; [d.ellipse((x - 17, y - 17, x + 17, y + 17), fill='#d3dbe5', outline='#434c5b', width=5) for x in (34, 766) for y in range(60, 1330, 104)]
    for i in range(-3, 14): d.polygon([(i * 110, 690), (i * 110 + 55, 690), (i * 110 + 165, 800), (i * 110 + 110, 800)], fill='#f4c52e')
    d.rectangle((60, 250, 610, 500), fill='#c92f35', outline='#f6f2e8', width=12); d.text((335, 322), '100%', font=KI.font(110), fill='#ffd94a', anchor='mm'); d.text((335, 432), 'MOM-PROOF', font=KI.font(96), fill='#ffffff', anchor='mm'); w = BR.panel('vault', W, H, .5, img=im, n=120, hit=(0, 3.4), chips=46, inside='#6d7686', metal=.35, rough=.38, seed=seed)
    gold, st = mat('#e7b13c', .3, .6, 0, .75), mat('#dbe2ea', .22, .7, 0, .9); me = padlock_mesh(gold, st); me2 = padlock_mesh(mat('#d6343e', .35, .5), st, .28); parts = [(o.data, tuple(c)) for o, c in zip(w.o, w.c)]
    for o in w.o: D.objects.remove(o)
    D.objects.remove(w.root); rr = random.Random(7)
    for i, (x, z) in enumerate(((-1.75, 7.9), (-.65, 8.0), (.55, 7.9), (1.75, 7.6), (-1.9, 2.4), (1.85, 2.2), (-1.0, 1.4), (.35, 1.75), (1.2, 1.1), (-.9, 4.7), (.5, 4.8))): parts.append((me if i % 3 else me2, (x, -.42, z)))
    b = BR.Broken('vault', W, H, .5, parts, seed); b.locks = list(range(len(parts) - 11, len(parts))); return b
class Phone:
    """a phone that rings: MOM"""
    def __init__(s, sc=1.0):
        e = s.e = empty('phone', (0, -900, 0)); e.scale = (sc,) * 3; bk = rbox('ph_b', .36, .05, 0, 1.45, .06, mat('#23212e', .3, .6), e, e=6, ink=.014); im = Image.new('RGB', (360, 760), '#ff77ad'); d = ImageDraw.Draw(im); [d.rectangle((0, y, 360, y + 1), fill=(255, 119 + y // 9, 173 + y // 14)) for y in range(760)]; d.ellipse((90, 110, 270, 290), fill='#ffe3c8'); d.pieslice((76, 86, 284, 300), 180, 360, fill='#6a3b22'); [d.ellipse((x, 74, x + 56, 130), fill='#ff4f98') for x in (92, 152, 212)]; [d.ellipse((x, 200, x + 20, 226), fill='#2a1a20') for x in (140, 200)]; d.line((132, 186, 168, 198), fill='#4a2412', width=8); d.line((228, 186, 192, 198), fill='#4a2412', width=8); d.arc((150, 236, 210, 276), 200, 340, fill='#8a2a30', width=7); d.text((180, 400), 'MOM', font=KI.font(120), fill='#ffffff', anchor='mm'); d.text((180, 486), 'is calling', font=KI.font(48), fill='#fff0f6', anchor='mm'); d.ellipse((40, 590, 150, 700), fill='#e5383b'); d.ellipse((210, 590, 320, 700), fill='#33b45a'); s.scr = KI.quad('ph_s', .64, 1.33, BR.picture_mat('ph_sm', im, .25, emit=1.3), e, (0, -.056, .725))
    def set(s, loc, rot=(0, 0, 0)): s.e.location = loc; s.e.rotation_euler = rot
    def park(s): s.e.location = (0, -900, 0)
