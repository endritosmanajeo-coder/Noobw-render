# ropes.py - 23 Dec 2026: ropes made of wet hair that hang from the clouds.
#   R = RopeField(points)            # points = [(x, y, z_end)]; R.set(T, top=lambda t: (dx, dy, dz), wave=t0, skip=(0,)) moves all of them: top = how the head above moves, the ropes follow late
#   H = HeroRope(x, y, z_end)        # thousands of single hairs for close-ups; H.set(T, bend=..., tight=0..1, shake=, up=)
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import longhair as LH
def tag_tex(path='/home/claude/p37/build/tag.png'):
    from PIL import Image, ImageDraw, ImageFont
    if os.path.exists(path): return path
    r = np.random.default_rng(5); W, H = 360, 520; a = np.full((H, W, 3), (150, 22, 18), np.float32); a += r.normal(0, 9, (H, W, 1)); im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); f = next(p for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf') if os.path.exists(p))
    for i, t in enumerate(('DO', 'NOT', 'PULL')): ft = ImageFont.truetype(f, 118 if t != 'PULL' else 112); w = d.textlength(t, font=ft); d.text(((W - w) / 2 + r.uniform(-6, 6), 92 + i * 130), t, font=ft, fill=(240, 232, 214))
    d.ellipse((W / 2 - 20, 26, W / 2 + 20, 66), fill=(20, 12, 10)); d.rectangle((8, 8, W - 9, H - 9), outline=(90, 10, 10), width=7); im = im.rotate(0); im.save(path); return path
def tag_mat():
    import bpy
    m = bpy.data.materials.new('ropetag'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(tag_tex()); m.node_tree.links.new(t.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .5; return m
class Tags:
    """red paper tags, one mesh for all"""
    def __init__(s, n, w=.62, h=.90):
        import bpy
        s.n, s.w, s.h = n, w, h; d = s.d = bpy.data.meshes.new('tags'); d.from_pydata([(0, 0, 0)] * (4 * n), [], [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(n)]); uv = d.uv_layers.new(name='uv')
        for i in range(n): [setattr(uv.data[4 * i + k], 'uv', q) for k, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]
        d.materials.append(tag_mat()); s.o = bpy.data.objects.new('tags', d); bpy.context.scene.collection.objects.link(s.o)
    def set(s, P, yaw, lean):
        """P n*3 top middle, yaw = way it looks, lean = swing"""
        c, q = np.cos(yaw), np.sin(yaw); X = np.stack([c, q, 0 * c], 1) * s.w / 2; dn = np.stack([-q * np.sin(lean), c * np.sin(lean), -np.cos(lean)], 1) * s.h; V = np.stack([P - X + dn, P + X + dn, P + X, P - X], 1).reshape(-1, 3); s.d.vertices.foreach_set('co', V.astype(np.float32).ravel()); s.d.update()
class RopeField:
    def __init__(s, pts, top=235, strands=11, n=30, seed=3, tag_h=4.6):
        r = np.random.default_rng(seed); s.p = np.array(pts, float); s.N = len(pts); s.k, s.n, s.top = strands, n, top; s.near = s.p[:, 2] < 6.5; u = np.linspace(0, 1, n); s.z = s.p[:, 2:3] + (top - s.p[:, 2:3]) * u[None] ** 1.9                               # many points near the ground
        s.thick = r.uniform(.15, .25, s.N); s.ph = r.uniform(0, 6.28, (s.N, 4)); s.fr = r.uniform(.5, 1.1, (s.N, 2)); a = np.arange(strands) * 2.399 + r.uniform(0, 1, (s.N, strands)); s.a = a; s.rr = np.sqrt((np.arange(strands) + .5) / strands) * r.uniform(.8, 1.15, (s.N, strands)); s.tw = r.uniform(.5, .9, s.N) * r.choice((-1, 1), s.N); s.len = r.uniform(0, 1, (s.N, strands)) ** 2 * 1.6; s.S = LH.Strands('ropefield', [n] * (s.N * strands), LH.hair_mat()); h = np.minimum(s.p[:, 2] + 2.2, tag_h); s.tagz = np.where(s.near, np.maximum(h, s.p[:, 2] + 1.2), 0); s.T = Tags(int(s.near.sum())); s.ty = r.uniform(0, 6.28, s.N)
    def centre(s, T, top=None, wave=None, src=(1.6, 8), amp=1.0):
        """middle lines of all ropes, N*n*3"""
        z = s.z; hang = np.clip((60 - z) / 60, 0, 1); sx = amp * (.30 * np.sin(T * s.fr[:, :1] * 1.6 + s.ph[:, :1] - z * .035) + .12 * np.sin(T * 2.7 + s.ph[:, 1:2] + z * .09)) * (.25 + hang); sy = amp * (.26 * np.sin(T * s.fr[:, 1:2] * 1.4 + s.ph[:, 2:3] - z * .03)) * (.25 + hang); C = np.stack([s.p[:, :1] + sx, s.p[:, 1:2] + sy, z], -1)
        if wave is not None:                                                      # the jerk runs from rope to rope: everything jumps up and trembles
            t = T - wave - np.hypot(s.p[:, 0] - src[0], s.p[:, 1] - src[1])[:, None] / 95.0; on = t > 0; t = np.maximum(t, 0); C[..., 2] += on * 1.5 * (1 - np.exp(-t * 14)) * np.exp(-t * 1.1); w = on * np.exp(-t * 2.4) * .55 * hang; C[..., 0] += w * np.sin(t * 38 - z * .9 + s.ph[:, :1]); C[..., 1] += w * np.sin(t * 33 - z * .8 + s.ph[:, 1:2])
        if top is not None:
            lag = np.clip((75 - z) / 75, 0, 1) * .34 + s.ph[:, 3:4] * .012; tt = T - lag; D = np.stack([np.asarray(top(q), float) for q in np.linspace(tt.min(), tt.max(), 60)]); g = (tt - tt.min()) / max(1e-6, np.ptp(tt)) * 59; i = np.clip(g.astype(int), 0, 58); f = (g - i)[..., None]; C += D[i] * (1 - f) + D[i + 1] * f; C[..., 2] = np.maximum(C[..., 2], .12)
        return C
    def set(s, T, top=None, wave=None, skip=(), hide=None, amp=1.0, **k):
        C = s.centre(T, top, wave, amp=amp, **k); z = s.z; u = np.clip((z - s.p[:, 2:3]) / 3.2, 0, 1); an = s.a[:, :, None] + (s.tw[:, None] * z)[:, None, :]; rad = (s.thick[:, None] * (.35 + .65 * u) + (1 - u) ** 2 * .10)[:, None, :] * s.rr[:, :, None]; P = np.repeat(C[:, None], s.k, 1); P[..., 0] += rad * np.cos(an); P[..., 1] += rad * np.sin(an); P[..., 2] -= s.len[:, :, None] * (1 - u)[:, None, :] ** 2; P[..., 2] = np.maximum(P[..., 2], .06); R = np.repeat((s.thick[:, None] * .34 * (.25 + .75 * np.clip((z - s.p[:, 2:3]) / 1.6, 0, 1)))[:, None], s.k, 1)
        off = np.zeros(s.N, bool); off[list(skip)] = True
        if hide is not None: off |= hide(s.p)
        R[off] = 0; P[off, ..., 2] += 4000; s.C = C; s.S.set(P.astype(np.float32), R.astype(np.float32)); q = np.where(s.near)[0]; zt = s.tagz[q]; i = np.array([np.searchsorted(s.z[a], b) for a, b in zip(q, zt)]); i = np.clip(i, 1, s.n - 1); f = (zt - s.z[q, i - 1]) / (s.z[q, i] - s.z[q, i - 1]); A = C[q, i - 1] * (1 - f)[:, None] + C[q, i] * f[:, None]; yw = s.ty[q] * .25 - .3 + .35 * np.sin(T * .9 + s.ph[q, 0]); A = A + np.stack([np.sin(yw), -np.cos(yw), 0 * yw], 1) * (s.thick[q] + .10)[:, None]; A[off[q], 2] += 4000; s.T.set(A, yw, .12 * np.sin(T * 1.9 + s.ph[q, 1]))
    def show(s, on): s.S.show(on); s.T.o.hide_render = not on
class HeroRope:
    def __init__(s, x, y, z0, r=.27, hairs=2600, n=64, plies=3, top=60, seed=8):
        q = np.random.default_rng(seed); s.x, s.y, s.z0, s.r, s.m, s.n = x, y, z0, r, hairs, n; u = np.linspace(0, 1, n) ** 1.7; s.zz = z0 + (top - z0) * u; s.end = np.abs(q.normal(0, 1, hairs)) ** 1.5 * 1.15; s.ply = q.integers(0, plies, hairs); a = q.uniform(0, 6.28, hairs); b = np.sqrt(q.uniform(0, 1, hairs)) * .50; s.ox, s.oy = b * np.cos(a), b * np.sin(a); s.plies = plies; s.fz = (q.random(hairs) < .055) * q.uniform(.25, 1.0, hairs); s.fa = q.uniform(0, 6.28, hairs); s.fk = q.uniform(1.2, 3.2, hairs); s.cl = q.integers(0, 26, hairs); s.ca = q.uniform(0, 6.28, 26); s.cr = q.uniform(.05, .30, 26); s.w = q.uniform(.7, 1.25, hairs); s.S = LH.Strands('herorope', [n] * hairs, LH.hair_mat()); s.T = Tags(1, .78, 1.12); import bpy; from mathutils import Vector
        me = bpy.data.meshes.new('ropedrop'); t = np.linspace(0, math.pi, 13); ph = np.linspace(0, 6.283, 17)[:-1]; V = [(math.sin(a) * math.cos(b), math.sin(a) * math.sin(b), math.cos(a) * (1 + .5 * (math.cos(a) > 0) * math.cos(a) ** 2)) for a in t for b in ph]; me.from_pydata(V, [], [(i * 16 + j, i * 16 + (j + 1) % 16, (i + 1) * 16 + (j + 1) % 16, (i + 1) * 16 + j) for i in range(12) for j in range(16)]); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); m = bpy.data.materials.new('drop'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.55, .68, .8, 1); b.inputs['Roughness'].default_value = .03; b.inputs['Metallic'].default_value = .0; b.inputs['Specular IOR Level'].default_value = 1.0; b.inputs['Coat Weight'].default_value = 1; b.inputs['Alpha'].default_value = .38; me.materials.append(m); s.dr = [bpy.data.objects.new('ropedrop', me) for _ in range(7)]; [bpy.context.scene.collection.objects.link(o) for o in s.dr]; s.dp = q.uniform(0, 1, (7, 3))
    def line(s, T, bend=None, shake=0.0, up=0.0):
        z = s.zz; c = np.zeros((s.n, 3)); c[:, 0] = s.x; c[:, 1] = s.y; c[:, 2] = z + up; g = np.clip((22 - z) / 22, 0, 1); c[:, 0] += .10 * np.sin(T * 1.3) * g + shake * .16 * np.sin(T * 71 - z * 1.7) * np.exp(-((z - 7) / 9) ** 2); c[:, 1] += .08 * np.sin(T * 1.1 + 1) * g + shake * .12 * np.sin(T * 64 - z * 1.5)
        if bend is not None: c[:, :2] += np.array([bend(q) for q in z])
        return c
    def set(s, T, bend=None, tight=0.0, shake=0.0, up=0.0, drops=True, tagz=5.6, tagyaw=0.0):
        c = s.line(T, bend, shake, up); z = s.zz; tw = z * 1.55; u = np.clip((z[None] - s.z0 - s.end[:, None] * .3) / 1.5, 0, 1); r = s.r * (1 - .12 * tight); pa = tw[None] + s.ply[:, None] * 2 * math.pi / s.plies; lx = np.cos(pa) * .47, np.sin(pa) * .47; b2 = tw[None] * 2.1; ox = s.ox[:, None] * np.cos(b2) - s.oy[:, None] * np.sin(b2); oy = s.ox[:, None] * np.sin(b2) + s.oy[:, None] * np.cos(b2); fl = s.fz[:, None] * (1 - .6 * tight) * (.5 + .5 * np.sin(z[None] * s.fk[:, None] + s.fa[:, None])) ** 2
        X = (lx[0] + ox) * r * (.55 + .45 * u) + fl * .30 * np.cos(s.fa[:, None] + z[None] * .4); Y = (lx[1] + oy) * r * (.55 + .45 * u) + fl * .30 * np.sin(s.fa[:, None] + z[None] * .4); e = (1 - u) ** 1.6; X = X * (1 - e) + e * (s.cr[s.cl] * np.cos(s.ca[s.cl]))[:, None]; Y = Y * (1 - e) + e * (s.cr[s.cl] * np.sin(s.ca[s.cl]))[:, None]; P = np.stack([c[None, :, 0] + X, c[None, :, 1] + Y, np.repeat(c[None, :, 2], s.m, 0) + 0], -1); lo = c[0, 2] + s.end[:, None] * .75; P[..., 2] = np.maximum(P[..., 2], lo + 0 * P[..., 2]); R = np.repeat((.0085 * s.w)[:, None], s.n, 1) * (.35 + .65 * np.clip((P[..., 2] - lo) / 1.2, 0, 1)); s.S.set(P.astype(np.float32), R.astype(np.float32)); s.c = c
        A = np.array([np.interp(tagz + up, c[:, 2], c[:, i]) for i in range(3)]); s.T.set((A + np.array([math.sin(tagyaw), -math.cos(tagyaw), 0]) * (r + .06))[None], np.array([tagyaw]), np.array([.10 * math.sin(T * 2.1)]))
        for o, p in zip(s.dr, s.dp):                                             # drops run down, hang at the end, fall
            k = (T * .42 + p[0]) % 1.0; run = min(1, k / .62); zz = c[0, 2] + (1 - run ** 1.4) * 7.5; a = p[1] * 6.28 + zz * 1.55; q = np.array([np.interp(zz, c[:, 2], c[:, i]) for i in range(3)]); sz = .020 + .014 * p[2]
            if k > .72: f = (k - .72) / .42; q[2] = c[0, 2] - 16 * f * f; o.location = q
            else: o.location = q + np.array([math.cos(a), math.sin(a), 0]) * r * (1.02 if run < .97 else 0)
            o.scale = (sz, sz, sz * (1.25 if k > .6 else 1.0)); o.hide_render = bool(not drops or q[2] < .05)
    def show(s, on): s.S.show(on); s.T.o.hide_render = not on; [setattr(o, 'hide_render', not on) for o in s.dr]
