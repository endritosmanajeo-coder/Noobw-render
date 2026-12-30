# album.py - an old photo album with pages that really turn, printed photos with date and handwriting, an instant camera (30 Dec 2026)
#   import album as AL; A = AL.Album([page1.png, page2.png ...]); A.at((x, y, z), rot); A.set(i, p)   page i lies on the right, p 0..1 = it turns to the left
#   A.pt(u, v) -> world point on the right page (0..1 from the left / from the top);  A.corner(p) -> the corner that a hand holds
#   AL.page(photo.jpg, 'FIRST STEPS!', out.png, crop=(0..1 top), ...) draws a page;  AL.snapshot(img, top, stamp) -> the printed look
import math, random; import numpy as np, bpy, cv2
from mathutils import Vector, Matrix, Euler
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import toon as TN; from toon import cloth, add_ink; from studio import mat, empty; from cast import rbox, obj, cyl_mesh, sphere_mesh
D = bpy.data; PI = math.pi; W, H = 3.0, 4.0; HF = '/root/.fonts/hand/'
PH = dict(x=.075, y=.065, w=.85, h=.85 * 1.25 * .75)                                     # the photo on the page (share of the page), 4:5
def font(n, s): return ImageFont.truetype(HF + n, s)
def snapshot(im, top=.12, stamp=None, fade=.55, size=(2000, 2500), warm=1.0):
    """im = RGB picture 9:16; cuts 4:5 out of it (top = where it begins) and makes it look printed"""
    h, w = im.shape[:2]; ch = int(w * 1.25); y0 = int(top * h); q = cv2.resize(im[y0:y0 + ch], size, interpolation=cv2.INTER_AREA).astype(np.float32) / 255; g = q.mean(2, keepdims=True); q = q * (1 - .22 * fade) + g * .22 * fade; q = .055 * fade + q * (1 - .13 * fade); q = q * np.array([1 + .05 * fade * warm, 1.0, 1 - .13 * fade * warm], np.float32); q = q + .10 * fade * np.sin((np.clip(q, 0, 1) - .5) * PI) * .5
    yy, xx = np.mgrid[0:size[1], 0:size[0]].astype(np.float32); r = np.hypot((xx / size[0] - .5) * 1.0, (yy / size[1] - .5) * 1.0); q *= (1 - .42 * np.clip(r - .32, 0, 1) ** 1.2 * 1.6)[..., None]; q += cv2.resize(np.random.default_rng(4).normal(0, .014, (1250, 1000, 3)).astype(np.float32), size, interpolation=cv2.INTER_LINEAR); im2 = Image.fromarray((np.clip(q, 0, 1) * 255).astype(np.uint8))
    if stamp:
        q_ = size[0] / 1000; f = ImageFont.truetype('/root/.fonts/BlackOpsOne-Regular.ttf', int(60 * q_)); l = Image.new('L', size, 0); ImageDraw.Draw(l).text((size[0] - 46 * q_, size[1] - 40 * q_), stamp, font=f, fill=255, anchor='rs'); g1 = l.filter(ImageFilter.GaussianBlur(10 * q_)); sh = Image.new('L', size, 0); ImageDraw.Draw(sh).text((size[0] - 43 * q_, size[1] - 36 * q_), stamp, font=f, fill=255, anchor='rs', stroke_width=int(5 * q_)); sh = sh.filter(ImageFilter.GaussianBlur(4 * q_)); a_ = np.asarray(im2, float) / 255; k = lambda q: np.asarray(q, float)[..., None] / 255
        a_ = a_ * (1 - .62 * k(sh)); a_ = a_ + k(g1) * np.array([1., .36, .05]) * .55; a_ = a_ * (1 - k(l)) + np.array([1., .50, .10]) * k(l); im2 = Image.fromarray((np.clip(a_, 0, 1) * 255).astype(np.uint8))
    return im2
def paper(w=1200, h=1600, seed=1, col=(236, 222, 190)):
    r = np.random.default_rng(seed); n = cv2.resize(r.normal(0, 1, (h // 60, w // 60)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) * 3.5 + cv2.resize(r.normal(0, 1, (h // 8, w // 8)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) * 1.6 + r.normal(0, 2.2, (h, w)); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); e = np.clip(1 - np.minimum(np.minimum(xx, w - xx), np.minimum(yy, h - yy)) / 170, 0, 1) ** 2 * 26; a = np.array(col, np.float32)[None, None] + n[..., None] - e[..., None] * np.array([.7, 1.0, 1.5]); return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
def scratch(d, text, x, y, h, col, seed=3, w=13, gap=.30):
    """letters scratched by somebody with very long claws who never learned to write"""
    G = {'Y': (((0, 0), (.32, .48)), ((.70, 0), (.30, .50), (.26, 1.0))), 'O': (((.38, 0), (.06, .30), (.05, .72), (.36, 1.0), (.68, .70), (.70, .28), (.40, .02), (.30, .08)),), 'U': (((.02, 0), (.05, .70), (.32, 1.0), (.62, .72), (.66, 0)),), '+': (((.32, .22), (.32, .82)), ((.02, .54), (.64, .50))), 'M': (((.0, 1.0), (.10, 0), (.40, .62), (.72, 0), (.84, 1.0)),), 'E': (((.60, .02), (.04, .05), (.06, .97), (.64, .94)), ((.05, .50), (.52, .47))), ' ': ()}
    r = random.Random(seed)
    for c in text:
        for st in G[c]:
            P = [(x + (a + r.uniform(-.03, .03)) * h, y + (b + r.uniform(-.03, .03)) * h) for a, b in st]
            for q in range(2): Q = [(a + r.uniform(-4, 4), b + r.uniform(-4, 4)) for a, b in P]; d.line(Q, fill=col, width=w - 4 * q, joint='curve'); [d.ellipse((a - w / 2.4, b - w / 2.4, a + w / 2.4, b + w / 2.4), fill=col) for a, b in Q]
        x += (.72 if c != ' ' else .18) * h + gap * h * .45 + (.14 * h if c == 'M' else 0)
    return x
def page(photo, cap, out, seed=1, rot=1.2, fnt='GloriaHallelujah.ttf', col='#3b4a7a', size=118, claws=None, K=2):
    """photo = PIL picture (from snapshot); K = 2 draws 2400 x 3200 pixels, sharp enough to fly into the photo"""
    im = paper(seed=seed).resize((1200 * K, 1600 * K), Image.BICUBIC); w, h = im.size; r = random.Random(seed); pw = int(PH['w'] * w); ph = int(pw * 1.25); b = 34 * K; m = 30 * K; card = Image.new('RGBA', (pw + 2 * m, ph + 2 * m), (0, 0, 0, 0)); cd = ImageDraw.Draw(card); cd.rectangle((m, m, m + pw, m + ph), fill=(250, 247, 238, 255)); card.paste(photo.resize((pw - 2 * b, ph - 2 * b), Image.LANCZOS), (m + b, m + b)); card = card.rotate(rot, Image.BICUBIC, expand=False); x0, y0 = int(PH['x'] * w) - m, int(PH['y'] * h) - m
    sh = Image.new('RGBA', card.size, (0, 0, 0, 0)); sh.paste((40, 25, 20, 130), (0, 0), card.split()[3]); sh = sh.filter(ImageFilter.GaussianBlur(14 * K)); im.paste(sh, (x0 + 9 * K, y0 + 14 * K), sh); im.paste(card, (x0, y0), card); d = ImageDraw.Draw(im, 'RGBA')
    for tx, ty, a in ((x0 + 60 * K, y0 + 44 * K, -42), (x0 + pw + 4 * K, y0 + 40 * K, 44)): t = Image.new('RGBA', (210 * K, 62 * K), (244, 226, 150, 165)); t = t.rotate(a, Image.BICUBIC, expand=True); im.paste(t, (tx - t.size[0] // 2, ty - t.size[1] // 2), t)
    cy = y0 + m + ph + int((h - y0 - m - ph) * .50)
    if claws: q = 166 * K; tw = scratch(ImageDraw.Draw(Image.new('L', (10, 10))), claws, 0, 0, q, 0); scratch(d, claws, (w - tw) / 2 + 12 * K, cy - 100 * K, q, (30, 22, 26), w=17 * K)
    elif cap:
        size *= K; t = Image.new('RGBA', (w, 330 * K), (0, 0, 0, 0)); td = ImageDraw.Draw(t); f = font(fnt, size)
        while td.textlength(cap, font=f) > w * .86: size -= 4 * K; f = font(fnt, size)
        td.text((w / 2, 165 * K), cap, font=f, fill=col, anchor='mm', stroke_width=2 * K, stroke_fill=col); t = t.rotate(r.uniform(-1.6, 1.8), Image.BICUBIC); im.paste(t, (0, cy - 165 * K), t)
    im.save(out); return out
def _tex(name, f, rough=.62):
    m = D.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; t = nt.nodes.new('ShaderNodeTexImage'); t.image = f if not isinstance(f, str) else D.images.load(f, check_existing=True); t.extension = 'EXTEND'; nt.links.new(t.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = .25; return m, t
def hz(x): x = abs(x); return .12 + .20 * (1 - math.exp(-x * 4.5)) - .045 * x / W                    # how high the pages lie
class Album:
    N, K = 34, 5
    def __init__(s, pages, blank=None):
        s.e = empty('album', (0, -900, 0)); cv = cloth('#8a2436', 'al_cover', folds=.25); gd = mat('#e2b04a', .3, metal=.7); rbox('al_c', W + .16, H / 2 + .14, 0, .10, .05, cv, s.e, e=14, ink=.018)
        for sx in (-1, 1):
            for sy in (-1, 1): rbox('al_g', .26, .26, -.012, .112, .04, gd, s.e, loc=(sx * (W - .05), sy * (H / 2 - .07), 0), e=14, ink=.012)
        s.im = [D.images.load(p, check_existing=True) for p in pages]; paper(seed=31).save('/tmp/al_blank.png') if blank is None else None; s.blank = D.images.load(blank or '/tmp/al_blank.png', check_existing=True); ed = mat('#d9c9a0', .8); s.mR, s.tR = _tex('al_pr', s.im[0]); s.mL, s.tL = _tex('al_pl', s.blank); s.mF, s.tF = _tex('al_pf', s.im[0]); s.mB, s.tB = _tex('al_pb', s.blank); s.R = s._stack(1, s.mR, ed); s.L = s._stack(-1, s.mL, ed); s.F = s._leaf('al_lf', s.mF, False); s.B = s._leaf('al_lb', s.mB, True); s.p = 0; s.i = 0; s.set(0, 0)
    def _stack(s, sx, m, ed):
        N, K = 30, 2; X = np.linspace(0, W, N); V = [(sx * x, -H / 2 + H * k / (K - 1), hz(x)) for k in range(K) for x in X]; F = [(k * N + i, k * N + i + 1, (k + 1) * N + i + 1, (k + 1) * N + i) for k in range(K - 1) for i in range(N - 1)]; nf = len(F); b = len(V); V += [(sx * x, y, .09) for y in (-H / 2, H / 2) for x in X]; F += [(i, i + 1, b + i + 1, b + i) for i in range(N - 1)] + [(N + i, N + i + 1, b + N + i + 1, b + N + i) for i in range(N - 1)] + [(N - 1, 2 * N - 1, b + 2 * N - 1, b + N - 1)]
        me = D.meshes.new('al_st'); me.from_pydata(V, [], F); me.materials.append(m); me.materials.append(ed); uv = me.uv_layers.new(name='UVMap')
        for p in me.polygons:
            p.material_index = 0 if p.index < nf else 1; p.use_smooth = p.index < nf
            for li in p.loop_indices: v = V[me.loops[li].vertex_index]; uv.data[li].uv = ((abs(v[0]) / W) if sx > 0 else 1 - abs(v[0]) / W, (v[1] + H / 2) / H)
        o = D.objects.new('al_st', me); bpy.context.scene.collection.objects.link(o); o.parent = s.e; return o
    def _leaf(s, name, m, back):
        N, K = s.N, s.K; F = [(k * N + i, k * N + i + 1, (k + 1) * N + i + 1, (k + 1) * N + i) for k in range(K - 1) for i in range(N - 1)]; F = [tuple(reversed(f)) for f in F] if back else F; me = D.meshes.new(name); me.from_pydata([(0, 0, 0)] * (N * K), [], F); me.materials.append(m); uv = me.uv_layers.new(name='UVMap')
        for li, l in enumerate(me.loops): i, k = l.vertex_index % N, l.vertex_index // N; u = i / (N - 1); uv.data[li].uv = (1 - u if back else u, k / (K - 1))
        [setattr(p, 'use_smooth', True) for p in me.polygons]; o = D.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.parent = s.e; return o
    def _shape(s, p):
        N, K = s.N, s.K; u = np.linspace(0, 1, N); ds = W / (N - 1); V = np.zeros((K, N, 3))
        for k in range(K):
            yy = -1 + 2 * k / (K - 1); pk = min(1, max(0, p - .05 * yy * math.sin(PI * p))); a = PI * pk + 1.25 * math.sin(PI * pk) * math.cos(PI * pk) * (u - .30) + .25 * np.sin(2 * PI * u) * math.sin(PI * pk) * (1 if pk < .5 else -1) * .5; x = np.concatenate([[0], np.cumsum(np.cos(a[:-1]) * ds)]); z = hz(0) + np.concatenate([[0], np.cumsum(np.sin(a[:-1]) * ds)]); z = np.maximum(z, np.array([hz(q) for q in x]) + .012); V[k] = np.stack([x, np.full(N, yy * H / 2), z], -1)
        return V
    def set(s, i, p=0.0):
        s.i, s.p = i, p; n = len(s.im); on = 0 < p < 1; s.F.hide_render = s.B.hide_render = not on; s.tR.image = s.im[min(n - 1, i + (1 if p > 0 else 0))]
        if on:
            s.tF.image = s.im[i]; V = s._shape(p); s.V = V
            for o, d in ((s.F, .004), (s.B, -.004)): q = V.copy(); q[..., 2] += d * 0; o.data.vertices.foreach_set('co', q.reshape(-1, 3).astype(np.float32).ravel()); o.data.update()
            dx = np.gradient(V, axis=1); nr = np.cross(dx, np.array([0, 1.0, 0])); nr /= np.linalg.norm(nr, axis=2, keepdims=True) + 1e-9; q = (V - nr * .006) if (nr[..., 2].mean() < 0) == (p < .5) else (V + nr * .006); 
            s.F.data.vertices.foreach_set('co', q.reshape(-1, 3).astype(np.float32).ravel()); s.F.data.update()
    def at(s, loc, rot=(0, 0, 0), k=1.0): s.e.location = loc; s.e.rotation_euler = rot; s.e.scale = (k,) * 3; bpy.context.view_layer.update()
    def pt(s, u, v, up=0.0): x = u * W; return s.e.matrix_world @ Vector((x, H / 2 - v * H, hz(x) + up))
    def photo(s, u, v, up=0.0): return s.pt(PH['x'] + PH['w'] * u, PH['y'] + PH['h'] * v, up)        # a place inside the printed photo (0..1)
    def corner(s, p): V = s._shape(max(.001, min(.999, p))); return s.e.matrix_world @ Vector(V[0, -1])
    def park(s): s.e.location = (0, -900, 0)
class Camera:
    """instant camera, looks to its -y"""
    def __init__(s):
        r = s.r = empty('icam', (0, -900, 0)); c, k, w = mat('#f4ead6', .4), mat('#221c2a', .3), mat('#ffffff', .2); rbox('ic_b', .62, .36, -.36, .40, .10, c, r, e=5, ink=.018); rbox('ic_g', .54, .30, .36, .56, .08, k, r, loc=(0, .04, 0), e=5, ink=.014)
        for i, q in enumerate(('#e4392f', '#ff9a2e', '#ffd23a', '#58c26a', '#2f7fd0')): rbox('ic_s', .035, .012, -.34, .02, .005, mat(q, .5), r, loc=(-.09 + .045 * i, -.362, 0), e=8, ink=0)
        for rr, y0, m in ((.27, -.40, k), (.20, -.50, mat('#3a3346', .25)), (.13, -.56, mat('#6fa8d8', .05, spec=.9))): o = obj('ic_l', cyl_mesh(rr, .16, 30, .02), (0, y0, .02), (PI / 2, 0, 0), r, m); add_ink(o, .010)
        s.fl = mat('#fffbe8', .2, emit=1.0).copy(); o = rbox('ic_f', .15, .03, .34, .50, .02, s.fl, r, loc=(.34, -.31, 0), e=8, ink=.010); rbox('ic_o', .46, .02, -.30, -.25, .01, k, r, loc=(0, -.36, 0), e=8, ink=0); o = obj('ic_r', cyl_mesh(.055, .05, 16, .01), (-.44, -.37, .06), (PI / 2, 0, 0), r, mat('#e4392f', .3)); s.b = next(n for n in s.fl.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    def at(s, loc, rot=(0, 0, 0), k=1.0, flash=0.0): s.r.location = loc; s.r.rotation_euler = rot; s.r.scale = (k,) * 3; s.b.inputs['Emission Strength'].default_value = .4 + 60 * flash
    def park(s): s.r.location = (0, -900, 0)
