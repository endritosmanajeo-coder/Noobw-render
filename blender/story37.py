# story37.py - 23 Dec 2026: people and things of NEVER PULL THE ROPE that other films can use too
#   L = Lulu(); L.hair(0..1) (0 = hair over the face, 1 = red clip, face free); L.sway(T)      little sister in a night dress, long black hair
#   F = Foot(m); F.pose(M)                                                                        the giant's foot, sole down, toes to -y, heel at y = 0 (sculpture units, 10.4 long)
#   T = Tram(); T.e = empty to move it (about 24 long, 8 high), T.lit(k)                          the red tram, number 7
#   sole_map() = how deep the foot presses into the ground (for giant footprints)
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from family import *
import face3d as F3, longhair as LH, townsfolk as TF, sculpt as SC, human as HU, colossus as CO
class Lulu:
    def __init__(s, k=.50):
        wh = cloth('#efe6d8', 'lulu_dress', folds=.5); pk = cloth('#ff9fb5', 'lulu_trim'); c = s.c = Kid('lulu', dict(skin='#f6cdaa', shirt='#efe6d8', pants='#f6cdaa', shirt_m=wh, leg_w=.30, arm_w=.38, sleeve=.80, sleeve_m=wh, shoes='#ff9fb5', brow='#17120f', lashes=True, head=1.30), k); TF.narrow(c, .90, 1.28, .38); s.sk = TF.skirt(c, 'lulu_skirt', wh, .60, -1.35, .92, .52, 1.36, .98); loft('lulu_collar', [(1.86, .60, .47, 0), (1.93, .70, .56, 0), (2.02, .68, .54, 0), (2.06, .56, .44, 0)], pk, c.body); F3.upgrade(c); s.root = c.root
        r = np.random.default_rng(4); n = 4200; a = r.uniform(-math.pi, math.pi, n); q = np.sqrt(r.uniform(.02, 1, n)); H = 1.24; Ln = r.uniform(.86, 1.0, n); u = np.linspace(0, 1, 16); P0 = np.zeros((n, 16, 3)); P1 = np.zeros((n, 16, 3)); cl = r.integers(0, 260, n); ca = r.uniform(-math.pi, math.pi, 260); R = .70
        for st, P in ((0, P0), (1, P1)):
            an = a.copy()
            if st == 1: f = np.abs(a) < 1.18; an = np.where(f, np.where(a < .30, -1.22 - .42 * (a + 1.18) / 1.5, 1.16 + .30 * (a - .30)), a)                                        # the front hair goes to the sides, most of it to the left under the clip
            for i, w in enumerate(u):
                top = min(1, w / .24); dn = max(0, (w - .24) / .76); ang = a + (an - a) * top ** .8; rad = R * (.20 + .80 * np.minimum(1, q + top * (1 - q) + 0)) * np.where(top < 1, (.25 + .75 * np.sin(top * math.pi / 2)), 1); z = H + .10 * np.cos(np.minimum(1, rad / R) * 1.4) - .06 * top; z = z - dn * (2.55 * Ln); clump = (ca[cl] - ang + math.pi) % (2 * math.pi) - math.pi; ang2 = ang + np.where(np.abs(clump) < .16, clump, 0) * dn * .8; rr = rad + .05 * dn + .10 * np.clip(dn - .45, 0, 1) + .035 * np.sin(q * 40 + 5 * dn) * dn; back = np.cos(ang2) < .1; rr = rr + np.where(back, .06, .0) * dn; P[:, i] = np.stack([rr * np.sin(ang2) * (1 + .16 * np.clip(dn * 1.4 - .4, 0, 1)), -rr * np.cos(ang2) * (1 + .10 * np.clip(dn * 1.4 - .4, 0, 1)) + .0, z], 1)
        s.P0, s.P1, s.u, s.n = P0, P1, u, n; s.S = LH.Strands('luluhair', [16] * n, LH.hair_mat('luluhair', sharp=.16, soft=.34, mix=.40, col=(.010, .009, .012)), c.neck); s.R = np.repeat(.0085 * (1.05 - .75 * u ** 2)[None], n, 0) * 1.25; red = mat('#e01f2f', .25, .7); s.clip = empty('luluclip', (0, 0, 0)); s.clip.parent = c.neck; add_ink(rbox('clip', .20, .045, 0, .10, .04, red, s.clip, ink=.012), .010); [obj('clipdot', sphere_mesh(.045, 12), (x, -.05, .05), (0, 0, 0), s.clip, mat('#fff3e8', .3, .6)) for x in (-.10, .10)]; s.clip.location = (-.47, -.60, .98); s.clip.rotation_euler = (.0, .28, -.62); s.k = None; s.hair(0)
    def hair(s, k, T=0.0, swing=(0, 0)):
        w = k * k * (3 - 2 * k); P = s.P0 * (1 - w) + s.P1 * w; d = np.clip((s.u - .24) / .76, 0, 1)[None, :] ** 1.5; P = P.copy(); P[..., 0] += d * (.05 * math.sin(T * 1.7) + swing[0]) + d * .018 * np.sin(T * 2.3 + s.P0[:, :1, 0] * 9); P[..., 1] += d * (.04 * math.sin(T * 1.3 + 1) + swing[1]); s.S.set(P.astype(np.float32), s.R.astype(np.float32)); s.k = k
        for o in s.clip.children: o.hide_render = k < .6 or not s.on
    on = True
    def show(s, on):
        s.on = on; s.S.show(on); [setattr(o, 'hide_render', not on) for o in s.c.root.children_recursive]; [setattr(o, 'hide_render', not on or (s.k or 0) < .6) for o in s.clip.children]
def foot_mesh(levels=3):
    """V (heel at y = 0, sole at z = 0, toes to -y), F, G = 1 on the leg above the ankle; left foot, sculpture units"""
    M = HU.Human(**CO.FACE); R = HU.Rig(M); nm = R.names; b = [i for i, n in enumerate(nm) if n.endswith('.L') and n.startswith(('foot', 'toe', 'lowerleg'))]; f = M.faces('body'); f = f[(R.W[:, b].sum(1)[f] > .5).all(1)]; u, fc = HU.compact(M.v, f); V = M.v[u].copy(); lo = V[:, 2] < V[:, 2].min() + .25; d = V[lo][:, :2]; c = d.mean(0); w, e = np.linalg.eigh(np.cov((d - c).T)); ax = e[:, 1]; ax = ax if ax[1] > 0 else -ax; a = math.atan2(ax[0], ax[1]); Rz = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]); V = (V - np.array([c[0], c[1], V[:, 2].min()])) @ Rz.T; V *= CO.HS; y = V[lo][:, 1]; V[:, 1] -= y.max(); V, F = HU.subdivide(V, fc, levels); return V, F
class Foot:
    def __init__(s, m, levels=4):
        V, F = foot_mesh(levels); V = V.astype(np.float32); T3 = SC.tris(F.astype(np.int32)); N = SC.normals(V, T3); n = len(V); up = np.zeros_like(V); up[:, 1] = 1; D = up - N * (up * N).sum(1)[:, None]; D /= np.linalg.norm(D, axis=1)[:, None] + 1e-6; C = np.cross(N, D); sole = np.clip(-N[:, 2] * 1.6 - .3, 0, 1); l1 = SC.lines(V, C, 2.3, .10, 7); l2 = SC.lines(V, D, 4.6, .06, 7); cr = SC.ridge(V, .55, 1.6); cr2 = SC.ridge(V, 1.5, .8); ve = SC.ridge(V, .7, 1.0) * (1 - sole); big = SC.noise(V, .3, 3); d = l1 * (.05 + .10 * sole) + l2 * .035 - cr * .10 * sole - cr2 * .05 * sole + ve * .05 * (N[:, 2] > 0); X = V + N * d[:, None]; sm = SC.Smooth(F, n); Vs = sm(X, 14); Vb = sm(Vs, 70); N1 = SC.normals(X.astype(np.float32), T3); ao = np.clip(((Vs - X) * N1).sum(1) * 12, 0, 1) * .5 + np.clip(((Vb - X) * N1).sum(1) * 3.6, 0, 1) * .7; ao = np.clip(ao + .5 * cr * sole + .3 * cr2 * sole + .28 * sole * np.clip(SC.noise(V, .8, 3) * 2 + .5, 0, 1), 0, 1)
        tall = lambda z: z + 1.25 * np.maximum(0, z - 9.0) ** 2 / (np.maximum(0, z - 9.0) + 3.0); X[:, 2] = tall(X[:, 2]); V = V.copy(); V[:, 2] = tall(V[:, 2])        # a longer lower leg: it must reach into the clouds
        d_ = bpy.data.meshes.new('giantfoot'); d_.vertices.add(n); d_.vertices.foreach_set('co', X.astype(np.float32).ravel()); d_.loops.add(F.size); d_.loops.foreach_set('vertex_index', F.astype(np.int32).ravel()); d_.polygons.add(len(F)); d_.polygons.foreach_set('loop_start', np.arange(0, F.size, 4, dtype=np.int32)); d_.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); d_.update(calc_edges=True); d_.materials.append(m)
        for q, a in zip(('fib', 'wri', 'vein', 'ao', 'joint', 'mat', 'big', 'fine'), (l2 * .5, l1, ve, ao, .45 * sole, 0 * big, big, SC.noise(V, 7, 2))): d_.attributes.new(q, 'FLOAT', 'POINT').data.foreach_set('value', np.asarray(a, np.float32))
        d_.attributes.new('rest', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', V.ravel()); s.o = bpy.data.objects.new('giantfoot', d_); bpy.context.scene.collection.objects.link(s.o); s.V = V
    def pose(s, M): from mathutils import Matrix; s.o.matrix_world = Matrix(np.asarray(M).tolist())
def sole_map(res=.07, depth=.62):
    """(map, x0, y0, res): how deep every place of the sole is, 0..1"""
    V, F = foot_mesh(4); q = V[V[:, 2] < depth + .4]; x0, y0 = q[:, 0].min() - 1.2, q[:, 1].min() - 1.2; n = (int((q[:, 0].max() + 1.2 - x0) / res) + 1, int((q[:, 1].max() + 1.2 - y0) / res) + 1); A = np.full(n, 9.0); i, j = ((q[:, 0] - x0) / res).astype(int), ((q[:, 1] - y0) / res).astype(int); np.minimum.at(A, (i, j), q[:, 2]); from scipy.ndimage import grey_closing, gaussian_filter; D = np.clip((depth - A) / depth, 0, 1); D = grey_closing(D, 5); D = np.clip(D * 1.9, 0, 1) ** .75; return gaussian_filter(D, 1.3), x0, y0, res
class Tram:
    def __init__(s):
        e = s.e = empty('tram', (0, 0, 0)); red = mat('#b3161f', .28, .7, 0, 0); cream = mat('#e9d9b4', .4, .5); dark = mat('#1d1a1c', .5, .5, 0, .4); s.gl = mat('#ffcf86', .3, .3, 1.0); roof = mat('#6d747c', .5, .4, 0, .3); L, W, H = 12.0, 2.55, 7.4; s.o = []; A = s.o.append
        A(add_ink(rbox('tr_low', W, L, .9, 3.6, .35, red, e, ink=0), .05)); A(rbox('tr_belt', W + .03, L + .03, 3.45, 3.85, .1, cream, e, ink=0)); A(add_ink(rbox('tr_up', W, L, 3.7, 6.7, .35, red, e, ink=0), .05)); A(add_ink(rbox('tr_roof', W - .25, L - .3, 6.6, 7.35, .5, roof, e, ink=0), .05)); A(rbox('tr_skirt', W - .25, L - .8, .35, 1.0, .1, dark, e, ink=0))
        for sx in (-1, 1):
            for i in range(8): y = -L + 1.75 + i * (2 * L - 3.5) / 7; A(obj('tr_win', box_mesh(.10, 2.15, 2.25), (sx * (W + .01), y, 5.15), (0, 0, 0), e, s.gl)); A(obj('tr_fr', box_mesh(.16, .16, 2.5), (sx * (W + .02), y + 1.32, 5.15), (0, 0, 0), e, cream))
        for sy in (-1, 1): A(obj('tr_front', box_mesh(3.7, .10, 2.1), (0, sy * (L + .01), 5.05), (0, 0, 0), e, s.gl)); A(obj('tr_post', box_mesh(.18, .16, 2.3), (0, sy * (L + .03), 5.05), (0, 0, 0), e, red)); [A(obj('tr_lamp', sphere_mesh(.34, 16), (q * 1.55, sy * (L + .05), 2.2), (0, 0, 0), e, mat('#fff0c8', .2, .5, 3.0))) for q in (-1, 1)]; A(obj('tr_bump', box_mesh(4.4, .5, .5), (0, sy * (L + .25), 1.0), (0, 0, 0), e, dark))
        for sx in (-1, 1):
            for y in (-8, -5, 5, 8): A(obj('tr_wheel', cyl_mesh(.95, .35, 24, .05), (sx * 1.9, y, .95), (0, math.pi / 2, 0), e, dark))
        im = BRimg('7'); q = bpy.data.materials.new('tr_seven'); q.use_nodes = True; nt = q.node_tree; t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; b = nt.nodes['Principled BSDF']; nt.links.new(t.outputs[0], b.inputs['Base Color']); nt.links.new(t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .5
        for sy in (-1, 1): d = bpy.data.meshes.new('seven'); w = .75; d.from_pydata([(-w * sy * -1, 0, -w), (w * sy * -1, 0, -w), (w * sy * -1, 0, w), (-w * sy * -1, 0, w)], [], [(0, 1, 2, 3)]); uv = d.uv_layers.new(name='uv'); [setattr(uv.data[i], 'uv', z) for i, z in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; d.materials.append(q); A(obj('seven', d, (0, sy * (L + .12), 6.95), (0, 0, 0), e))
        A(obj('tr_pole', cyl_mesh(.10, 5.0, 10), (0, 1.5, 9.0), (.75, 0, 0), e, dark)); s.lit(1.0)
    def lit(s, k): b = s.gl.node_tree.nodes['Principled BSDF']; b.inputs['Emission Strength'].default_value = 2.4 * k
    def show(s, on): [setattr(o, 'hide_render', not on) for o in s.e.children_recursive]
    def scale(s, k): s.e.scale = (k, k, k)
def BRimg(t, n=200):
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new('RGB', (n, n), '#f4e6bd'); d = ImageDraw.Draw(im); f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 170); w = d.textlength(t, font=f); d.text(((n - w) / 2, -6), t, font=f, fill='#8d1218'); p = '/home/claude/p37/build/seven.png'; im.save(p); return bpy.data.images.load(p)
