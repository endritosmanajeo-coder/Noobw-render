# cinema.py - a big old cinema at night (23 Dec 2026). The audience looks to -y, the screen hangs at y = -15. Row r stands at y = 2.9 r, 0.75 m higher each time; seats every 2.9 m.
#   import cinema as CI; H = CI.build()
#   CI.credits(H, .35)            # the rolling credits, 0..1 through the list      CI.card(H, 'MOM WILL RETURN')      CI.black(H)
#   CI.lights(H, house=.0, scr=(1, (.9, .95, 1)))     # house lights 0..1, light that comes from the screen
import math, random
import numpy as np, cairocffi as cairo
import bpy
from mathutils import Vector, Matrix
from toon import *
import toon as TN, face3d as F3, furry as FU
D = bpy.data; FONT = 'Luckiest Guy'
DY, DZ, DX = 2.9, .75, 2.9
ROWS = [('A FILM BY', 'SOMEBODY IMPORTANT'), ('NOOB', 'HIMSELF'), ('MOM', 'THE BOSS'), ('DAD', 'FELL DOWN'), ('THE TALL MAN', 'VERY TALL'), ('HIS TEETH', '214'), ('THE MOON', 'HAS A FACE'), ('SANTA', 'WRONG HOUSE'), ('SOCKS', 'STILL LOST'), ('GARY', 'GARY'), ('GARY\'S HELPER', 'ALSO GARY'), ('GARY\'S MOM', 'NOT GARY'), ('CAT', 'DID NOTHING'), ('POPCORN', '9,000,000'), ('STUNTS', 'DAD AGAIN'), ('EATEN PEOPLE', 'ZERO (ALMOST)'), ('CATERING', 'GRANDMA'), ('VOICE OF THE DOOR', 'A DOOR'), ('SECOND GARY', 'ALSO GARY'), ('YOU PAUSED', 'HI!'), ('NO HANDS', 'WERE USED'), ('THIS LINE', 'IS EMPTY'), ('STILL HERE?', 'WOW'), ('GARY', 'AGAIN')]
IW, RH = 1024, 112
def _font(c, size, bold=True): c.select_font_face(FONT if bold else 'Poppins'); c.set_font_size(size)
def _img(name, S, w, h):
    a = np.ndarray((h, w, 4), np.uint8, S.get_data()).astype(np.float32)[::-1] / 255; im = D.images.new(name, w, h); px = np.ones((h, w, 4), np.float32); px[..., 0], px[..., 1], px[..., 2] = a[..., 2], a[..., 1], a[..., 0]; im.pixels.foreach_set(px.ravel()); im.update(); im.pack(); return im
def credit_image():
    n = len(ROWS); h = RH * n + 620; S = cairo.ImageSurface(cairo.FORMAT_ARGB32, IW, h); c = cairo.Context(S); c.set_source_rgb(.012, .012, .025); c.paint()
    for i, (a, b) in enumerate(ROWS):
        y = 300 + i * RH; _font(c, 50); e = c.text_extents(a); c.move_to(IW / 2 - 26 - e[4], y); c.set_source_rgb(.62, .66, .80); c.show_text(a); c.move_to(IW / 2 + 26, y); c.set_source_rgb(1, .97, .86); c.show_text(b)
    return _img('credits', S, IW, h), h
def card_image(name, lines, sub=None, col=(.98, .80, .36)):
    S = cairo.ImageSurface(cairo.FORMAT_ARGB32, 1024, 576); c = cairo.Context(S); c.set_source_rgb(.004, .004, .010); c.paint(); g = cairo.RadialGradient(512, 288, 20, 512, 288, 560); g.add_color_stop_rgba(0, .30, .10, .16, .55); g.add_color_stop_rgba(1, 0, 0, 0, 0); c.set_source(g); c.paint()
    for i, (t, sz) in enumerate(lines): _font(c, sz); e = c.text_extents(t); x, y = 512 - e[4] / 2, 288 + (i - (len(lines) - 1) / 2) * 150 + sz * .36; c.move_to(x, y); c.text_path(t); c.set_line_width(16); c.set_source_rgb(.18, .05, .05); c.stroke_preserve(); q = cairo.LinearGradient(0, y - sz * .75, 0, y); q.add_color_stop_rgb(0, 1, .96, .80); q.add_color_stop_rgb(.55, *col); q.add_color_stop_rgb(1, .72, .38, .12); c.set_source(q); c.fill()
    return _img(name, S, 1024, 576)
def pop_mesh():
    """one piece of popcorn"""
    r = random.Random(4); me = None; V, Fc = [], []
    for i in range(6):
        s = sphere_mesh(.5, 10); k = len(V); q = (0, 0, 0) if i == 0 else tuple(r.uniform(-.42, .42) for _ in range(3)); z = .82 if i == 0 else r.uniform(.5, .74); V += [tuple(v.co[j] * z + q[j] for j in range(3)) for v in s.vertices]; Fc += [tuple(a + k for a in p.vertices) for p in s.polygons]
    me = D.meshes.new('popcorn'); me.from_pydata(V, [], Fc); me.polygons.foreach_set('use_smooth', [True] * len(Fc)); me.materials.append(mat('#fff1c9', .75)); me.update(); return me
def bucket(H, name='bucket', s=1.0, full=1.0):
    """red and white popcorn bucket with a heap on top"""
    e = empty(name, (0, 0, 0)); n = 40; a = np.linspace(0, 2 * math.pi, n, endpoint=False); rows = [(0, .40), (.02, .42), (1.0, .60), (1.02, .63), (1.06, .63), (1.06, .57), (.80, .54)]; V = [(r * math.cos(q), r * math.sin(q), z) for z, r in rows for q in a]; F_ = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(rows) - 1) for j in range(n)] + [tuple(range(n))[::-1]]; me = D.meshes.new(name); me.from_pydata(V, [], F_); [me.materials.append(m) for m in (mat('#d11f2c', .5), mat('#fbf3e4', .5))]
    for i, p in enumerate(me.polygons): p.material_index = (i % n) // 4 % 2; p.use_smooth = False
    o = obj(name + 'b', me, parent=e); r = random.Random(7); P = []
    for i in range(int(46 * full)): q = math.sqrt(r.random()) * .52; w = r.uniform(0, 6.28); P.append(obj('pc', H['pop'], (q * math.cos(w), q * math.sin(w), .98 + .26 * (1 - (q / .56) ** 2) + r.uniform(-.05, .05)), (r.uniform(0, 6), r.uniform(0, 6), 0), e, scale=(r.uniform(.15, .22),) * 3))
    e.scale = (s,) * 3; return e, P
def seat(H):
    """meshes of one velvet seat, joined, shared by all"""
    vel = cloth('#a5182a', 'velvet', folds=.35, scale=9.0); blk = mat('#17131c', .5); gold = mat('#d9a63c', .3, .6, 0, .7); L = []
    e = empty('seat0', (0, 0, 0)); L.append(rbox('st_c', 1.02, .98, .72, 1.14, .16, vel, e, loc=(0, -.12, 0), e=6, ink=0)); b = rbox('st_b', 1.10, .20, .85, 3.35, .20, vel, e, loc=(0, .92, 0), rot=(-.10, 0, 0), e=6, ink=0); L.append(b); L.append(rbox('st_bb', 1.04, .05, .70, 3.15, .05, blk, e, loc=(0, 1.13, 0), rot=(-.10, 0, 0), e=6, ink=0))
    for q in (-1, 1): L.append(rbox('st_a', .17, .86, 1.42, 1.62, .08, vel, e, loc=(q * 1.27, -.05, 0), e=5, ink=0)); L.append(rbox('st_l', .10, .55, 0, 1.45, .05, blk, e, loc=(q * 1.27, .05, 0), e=5, ink=0))
    L.append(rbox('st_u', .55, .45, 0, .75, .06, blk, e, loc=(0, .1, 0), e=5, ink=0)); L.append(rbox('st_n', .16, .02, 2.62, 2.80, .02, gold, e, loc=(0, 1.17, 0), rot=(-.10, 0, 0), e=4, ink=0)); return e, L
def build():
    H = {}; H['pop'] = pop_mesh(); e0, L = seat(H); H['seats'] = {}; me = [(o.data, o.matrix_basis.copy(), [sl.material for sl in o.material_slots], [(m.type, m) for m in o.modifiers]) for o in L]
    dg = bpy.context.evaluated_depsgraph_get(); base = [D.meshes.new_from_object(o.evaluated_get(dg)) for o in L]
    for r in range(0, 6):
        for k in range(-5, 6):
            e = empty('seat', (k * DX, r * DY, r * DZ)); H['seats'][(r, k)] = e
            for (d, M, ms, _), b in zip(me, base):
                q = D.objects.new('st', b); bpy.context.scene.collection.objects.link(q); q.parent = e; q.matrix_basis = M
                for i, m_ in enumerate(ms):
                    if i < len(q.material_slots): q.material_slots[i].link = 'OBJECT'; q.material_slots[i].material = m_
    for o in L: o.hide_render = True
    car = noise_mat('#3a1224', '#5c1b33', .8, .9, 'carpet'); wal = mat('#3a1326', .85); drk = mat('#0c0910', .9); gold = mat('#d9a63c', .3, .6, 0, .7)
    for r in range(1, 7): obj('step', box_mesh(36, DY, 6), (0, r * DY + .1, r * DZ - 3), (0, 0, 0), None, car); [obj('led', box_mesh(.5, .06, .10), (q * 14.6, r * DY - DY / 2 + .06, r * DZ - .10), (0, 0, 0), None, mat('#ffd28a', .5, .3, 3.0)) for q in (-1, 1)]
    obj('front', box_mesh(36, 20, 6), (0, -8.5, -3), (0, 0, 0), None, car)
    for q in (-1, 1):
        obj('wall', box_mesh(.4, 44, 22), (q * 17, 1, 6), (0, 0, 0), None, wal)
        for i in range(7): y = -13 + i * 4.6; obj('pil', box_mesh(.5, .5, 20), (q * 16.7, y, 6), (0, 0, 0), None, mat('#551b33', .8)); obj('trim', box_mesh(.08, 3.4, .16), (q * 16.72, y + 2.3, 2.6 + max(0, y) * .2), (0, 0, 0), None, gold)
    H['lamps'] = []; H['lm'] = mat('#ffc873', .5, .3, 2.6); H['lm2'] = H['lm']
    for q in (-1, 1):
        for i in range(4): y = -8.4 + i * 7.2; z = 5.4 + max(0, y / DY * DZ); obj('sc', cyl_mesh(.34, 1.0, 24, .05).copy(), (q * 16.35, y, z), (0, 0, 0), None, H['lm']); obj('scb', box_mesh(.2, .7, .24), (q * 16.6, y, z - .62), (0, 0, 0), None, gold); l = light('POINT', (q * 15.7, y, z + .3), 260, name='sconce'); l.data.color = (1, .62, .30); l.data.shadow_soft_size = .5; H['lamps'].append(l)
    obj('ceil', box_mesh(36, 46, .4), (0, 1, 15.6), (0, 0, 0), None, drk); obj('back', box_mesh(36, .4, 22), (0, 6.6 * DY, 7), (0, 0, 0), None, wal); r = random.Random(5); st = mat('#cfe0ff', .5, .3, 4.0)
    for i in range(130): obj('star', sphere_mesh(.05, 8), (r.uniform(-16, 16), r.uniform(-14, 17), 15.35), (0, 0, 0), None, st, scale=(r.uniform(.6, 1.6),) * 3)
    obj('pwin', box_mesh(1.4, .1, .8), (0, 6.6 * DY - .3, 11.6), (0, 0, 0), None, mat('#eaf2ff', .5, .3, 9.0))
    # the screen, a real window can open in it (H['scr'].hide_render = True shows what stands behind)
    SW, SH, SZ = 20.0, 11.25, 6.4; H['scrdim'] = (SW, SH, SZ); m = D.materials.new('screen'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.02, .02, .02, 1); b.inputs['Roughness'].default_value = .9; tx = nt.nodes.new('ShaderNodeTexImage'); tx.extension = 'EXTEND'; mp = nt.nodes.new('ShaderNodeMapping'); tc = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['UV'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], tx.inputs['Vector']); nt.links.new(tx.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.6
    me_ = D.meshes.new('screen'); me_.from_pydata([(SW / 2, 0, -SH / 2), (-SW / 2, 0, -SH / 2), (-SW / 2, 0, SH / 2), (SW / 2, 0, SH / 2)], [], [(0, 1, 2, 3)]); uv = me_.uv_layers.new(name='UV'); [setattr(uv.data[i], 'uv', q) for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; me_.materials.append(m); H['scr'] = obj('screen', me_, (0, -14.9, SZ)); H['sm'], H['stx'], H['smp'], H['sb'] = m, tx, mp, b
    fr = mat('#08070b', .6)
    for q in (-1, 1): obj('fr', box_mesh(8.4, .5, 22), (q * (SW / 2 + 4.0), -15.0, 6), (0, 0, 0), None, fr)
    obj('fr', box_mesh(38, .5, 8), (0, -15.0, SZ + SH / 2 + 3.9), (0, 0, 0), None, fr); obj('fr', box_mesh(38, .5, 8), (0, -15.0, SZ - SH / 2 - 3.9), (0, 0, 0), None, fr)
    cur = cloth('#9c1526', 'curtain', folds=.5, scale=5.0)
    for q in (-1, 1):
        n = 90; V = []
        for i in range(n): u = i / (n - 1); x = q * (SW / 2 - .3 + 6.6 * u); y = -14.1 + .42 * math.sin(u * 62) + .15 * math.sin(u * 23); V += [(x, y, z) for z in (-4.4, 14.5)]
        me_ = D.meshes.new('curtain'); me_.from_pydata(V, [], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n - 1)]); me_.polygons.foreach_set('use_smooth', [True] * (n - 1)); me_.materials.append(cur); obj('curtain', me_)
    ex = obj('exit', box_mesh(2.2, .2, .95), (12.6, -13.2, 1.9), (0, 0, 0), None, mat('#1fd66a', .5, .3, 2.2)); H['img'], H['ih'] = credit_image(); H['cards'] = {}
    H['sl'] = light('AREA', (0, -13.6, SZ - .6), 0, size=1.0, name='screenlight'); H['sl'].data.shape = 'RECTANGLE'; H['sl'].data.size = 13; H['sl'].data.size_y = 7; H['sl'].rotation_euler = (math.radians(90), 0, 0); H['sl'].rotation_euler = Vector((0, 1, -.22)).to_track_quat('-Z', 'Z').to_euler(); credits(H, 0); lights(H); return H
def credits(H, u):
    """u 0..1 : how far the list has rolled"""
    h = H['ih']; w = 576 / h; H['stx'].image = H['img']; H['smp'].inputs['Scale'].default_value = (1, w, 1); H['smp'].inputs['Location'].default_value = (0, (1 - w) * (1 - max(0, min(1, u))), 0); H['scr'].hide_render = False
def show(H, im): H['stx'].image = im; H['smp'].inputs['Scale'].default_value = (1, 1, 1); H['smp'].inputs['Location'].default_value = (0, 0, 0); H['scr'].hide_render = False
def black(H):
    if 'k' not in H['cards']: im = D.images.new('blackcard', 8, 8); im.pixels.foreach_set(np.tile(np.float32([0, 0, 0, 1]), 64)); im.update(); H['cards']['k'] = im
    show(H, H['cards']['k'])
def card(H, *lines, col=(.98, .80, .36)):
    k = str(lines)
    if k not in H['cards']: H['cards'][k] = card_image('card', lines, col=col)
    show(H, H['cards'][k])
def lights(H, house=.35, scr=1.0, col=(.80, .88, 1.0)):
    for l in H['lamps']: l.data.energy = 260 * house
    H['lm'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .3 + 2.6 * house; H['sl'].data.energy = 1500 * scr; H['sl'].data.color = col
