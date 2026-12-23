# moon.py - the Moon with a big Earth in the sky, 23 Dec 2026.  import moon as MN; H = MN.build((0, 800, 0)); MN.lights(H, 1); MN.helmet(parent, r); G = MN.height(x, y) in the moon's own metres. The camera looks to +y.
import math, random
import numpy as np
import bpy
from PIL import Image, ImageDraw, ImageFilter
from mathutils import Vector, Matrix
import toon as TN
from toon import *
import breaker as BR
D = bpy.data; PI = math.pi
_r = np.random.default_rng(11); CR = [(x, y, r) for x, y, r in ((-7.5, 7, 3.4), (8.5, 12, 4.6), (3, 24, 6.0), (-16, 22, 6.5), (20, 30, 8), (-4, 40, 7), (-28, 44, 9), (11, -3, 1.7), (-9.5, -3.4, 1.4), (4.6, 4.6, 1.0), (-3.4, 12.5, 1.2))] + [(float(_r.uniform(-60, 60)), float(_r.uniform(4, 90)), float(_r.uniform(.6, 2.6))) for _ in range(70)]
def height(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); z = .10 * np.sin(x * .55 + 1.1) * np.cos(y * .43) + .05 * np.sin(x * 1.7 + y * 1.3); k = np.clip((y - 30) / 60, 0, 1); z = z + k * (5 + 4 * np.sin(x * .07 + .6) + 2.6 * np.sin(x * .17 + 2))
    for cx, cy, r in CR: d = np.hypot(x - cx, y - cy) / r; z = z + r * .16 * (np.exp(-((d - 1) / .20) ** 2) - .95 * np.clip(1 - d ** 2.2, 0, 1) ** .6)
    f = np.exp(-((x / 4.2) ** 2 + ((y + .3) / 2.6) ** 2) ** 2); return z * (1 - f)                              # flat where people stand
def _earth():
    n = 1024; r = np.random.default_rng(5); q = np.zeros((n // 2, n), np.float32)
    for k, a in ((6, 1.0), (13, .55), (28, .3), (60, .16)): g = r.random((k // 2 + 2, k + 1)).astype(np.float32); g[:, -1] = g[:, 0]; q += a * np.asarray(Image.fromarray(g).resize((n, n // 2), Image.BICUBIC))
    q = (q - q.min()) / (q.max() - q.min()); c = np.zeros((n // 2, n, 3), np.float32); c[:] = (28, 96, 190); s = np.clip((q - .40) / .12, 0, 1)[..., None]; c = c * (1 - s) + np.float32((52, 150, 215)) * s; l_ = np.clip((q - .53) / .015, 0, 1)[..., None]; c = c * (1 - l_) + np.float32((74, 160, 78)) * l_; h = np.clip((q - .66) / .06, 0, 1)[..., None]; c = c * (1 - h) + np.float32((196, 170, 110)) * h
    w = np.zeros((n // 2, n), np.float32)
    for k, a in ((9, 1.0), (22, .7), (50, .45), (110, .25)): g = r.random((k // 2 + 2, k + 1)).astype(np.float32); g[:, -1] = g[:, 0]; w += a * np.asarray(Image.fromarray(g).resize((n, n // 2), Image.BICUBIC))
    w = (w - w.min()) / (w.max() - w.min()); w = np.clip((w - .54) / .14, 0, 1)[..., None] * .92; c = c * (1 - w) + 250 * w; y = np.abs(np.linspace(-1, 1, n // 2)); p = np.clip((y - .86) / .05, 0, 1)[:, None, None]; c = c * (1 - p) + 248 * p; return Image.fromarray(c.clip(0, 255).astype(np.uint8))
def build(at=(0, 800, 0)):
    H = {'at': at}; e = H['e'] = empty('moon', at); xs = np.concatenate([np.linspace(-70, -14, 40), np.linspace(-13.6, 13.6, 100), np.linspace(14, 70, 40)]); ys = np.concatenate([np.linspace(-14, 16, 130), np.linspace(16.5, 95, 90)]); X, Y = np.meshgrid(xs, ys); Z = height(X, Y); n = len(xs); V = np.stack([X, Y, Z], -1).reshape(-1, 3); F = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(len(ys) - 1) for j in range(n - 1)]
    m = noise_mat('#a9a7b8', '#d3d0da', .55, .95, 'moondust'); me = D.meshes.new('moon_g'); me.from_pydata(V.tolist(), [], F); me.polygons.foreach_set('use_smooth', [True] * len(F)); me.materials.append(m); me.update(); H['ground'] = obj('moon_g', me, parent=e); r = random.Random(3); rock = []
    for k in range(3):
        s_ = sphere_mesh(1, 7).copy(); [setattr(v, 'co', v.co * r.uniform(.78, 1.12)) for v in s_.vertices]; s_.polygons.foreach_set('use_smooth', [False] * len(s_.polygons)); rock.append(s_)
    for i in range(46):
        x, y = r.uniform(-22, 22), r.uniform(-9, 34)
        if abs(x) < 5 and abs(y) < 3.5: continue
        k = r.uniform(.10, .46) * (1 + max(0, y) * .03); obj('moon_r', rock[i % 3], (x, y, float(height(x, y)) + k * .3), (r.uniform(0, 3), r.uniform(0, 3), 0), e, mat('#b7b4c4', .95), scale=(k, k * 1.1, k * .7))
    st = mat('#ffffff', .5, .3, 5.0); q = sphere_mesh(1, 8)
    for i in range(420):
        a, b = r.uniform(-1.5, 1.5), r.uniform(.0, 1.35); d = 170; k = r.choice((.12, .16, .16, .22, .34)); obj('moon_s', q, (d * math.sin(a) * math.cos(b), d * math.cos(a) * math.cos(b), d * math.sin(b)), (0, 0, 0), e, st, scale=(k,) * 3)
    H['sky'] = obj('moon_sky', sphere_mesh(1, 40).copy(), (0, 20, 0), (0, 0, 0), e, mat('#070817', 1.0, 0, .8), scale=(190,) * 3); H['sky'].visible_shadow = False
    pm = BR.picture_mat('earth', _earth(), .5, spec=.4, emit=.22); k, n_ = 48, 96; me = D.meshes.new('earth'); V = [(math.cos(2 * PI * j / n_) * math.sin(PI * i / k), math.sin(2 * PI * j / n_) * math.sin(PI * i / k), math.cos(PI * i / k)) for i in range(k + 1) for j in range(n_ + 1)]; me.from_pydata(V, [], [(i * (n_ + 1) + j, (i + 1) * (n_ + 1) + j, (i + 1) * (n_ + 1) + j + 1, i * (n_ + 1) + j + 1) for i in range(k) for j in range(n_)]); uv = me.uv_layers.new(name='UVMap'); [setattr(uv.data[l.index], 'uv', ((l.vertex_index % (n_ + 1)) / n_, 1 - (l.vertex_index // (n_ + 1)) / k)) for l in me.loops]; me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.materials.append(pm); me.update()
    H['earth'] = obj('earth', me, (-10, 92, 33), (.3, .3, 1.2), e, scale=(15,) * 3); H['halo'] = obj('earth_h', sphere_mesh(1, 40).copy(), (-10, 92, 33), (0, 0, 0), e, mat('#7cc4ff', 1.0, 0, .5, 0, .10), scale=(16.4,) * 3)
    # a little flag: MOM-FREE ZONE
    fl = H['flag'] = empty('moon_flag', (-5.0, 3.6, 0), e); obj('mf_p', cyl_mesh(.06, 4.6, 12, .02), (0, 0, 2.3), (0, 0, 0), fl, mat('#d8dde6', .3, .7, 0, .8)); im = Image.new('RGB', (640, 384), '#e23b3b'); d = ImageDraw.Draw(im); import kitchen as KI; d.text((320, 130), 'MOM-FREE', font=KI.font(124), fill='#ffffff', anchor='mm'); d.text((320, 268), 'ZONE', font=KI.font(140), fill='#ffd94a', anchor='mm'); fm = BR.picture_mat('mf_m', im, .8); nx = 24; V = [(.06 + 2.5 * u, .10 * math.sin(u * 7) * u, 4.5 - 1.5 * v + .06 * math.sin(u * 5)) for v in (0, 1) for u in np.linspace(0, 1, nx)]; me = D.meshes.new('mf_f'); me.from_pydata(V, [], [(j, j + nx, j + nx + 1, j + 1) for j in range(nx - 1)]); uv = me.uv_layers.new(name='UVMap'); [setattr(uv.data[l.index], 'uv', ((l.vertex_index % nx) / (nx - 1), 1 - l.vertex_index // nx)) for l in me.loops]; me.materials.append(fm); obj('mf_f', me, parent=fl)
    a, b, c = at; s1 = light('AREA', (a - 13, b - 12, c + 17), 0, size=4.0, name='mo_sun'); s1.rotation_euler = (Vector((a, b, c + 2)) - s1.location).to_track_quat('-Z', 'Y').to_euler(); s1.data.color = (1, .97, .92); s2 = light('AREA', (a + 6, b + 26, c + 14), 0, size=10.0, name='mo_earth'); s2.rotation_euler = (Vector((a, b, c + 3)) - s2.location).to_track_quat('-Z', 'Y').to_euler(); s2.data.color = (.45, .70, 1.0); s3 = light('AREA', (a - 30, b + 20, c + 60), 0, size=20.0, name='mo_far'); s3.rotation_euler = (Vector((a, b + 45, c)) - s3.location).to_track_quat('-Z', 'Y').to_euler(); H['L'] = (s1, s2, s3); return H
def lights(H, k=1.0): [setattr(l.data, 'energy', e * k) for l, e in zip(H['L'], (6500, 5200, 60000))]
def helmet(parent, r, loc=(0, 0, 0), col='#cfe9ff'):
    """a round glass over the head"""
    g = obj('helmet', sphere_mesh(1, 48).copy(), loc, (0, 0, 0), parent, mat(col, .03, 1.0, .02, 0, .13), scale=(r,) * 3); g.visible_shadow = False; ring = obj('helm_r', cyl_mesh(1, .22, 48, .05), (loc[0], loc[1], loc[2] - r * .86), (0, 0, 0), parent, mat('#f0f2f7', .3, .7), scale=(r * .60, r * .60, 1)); s1 = obj('helm_g', sphere_mesh(1, 20).copy(), (loc[0] - r * .46, loc[1] - r * .74, loc[2] + r * .50), (0, .5, 0), parent, mat('#ffffff', .4, 0, 1.2, 0, .42), scale=(r * .13, r * .03, r * .07)); return [g, ring, s1]
