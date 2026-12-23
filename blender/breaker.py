# breaker.py - things that really break, 23 Dec 2026. A wall of bricks, a steel door, a window, a plank door: one piece until something flies through, then every piece falls with its own weight, turns, bounces and stays lying.
#   import breaker as BR
#   W = BR.wall('wall', 9, 8, .5)                      # bricks            BR.panel('door', 4.4, 7.2, .35, img=..., n=90)  = steel, wood, stone, glass (Voronoi pieces, any picture on the front)
#   W.place((0, 12, 0), rz=0)                          # stands on its bottom edge; local x = across, y = thickness, z = up
#   W.bake(hit=(0, 4), dirn=(0, -1, .15), power=17, hole=2.1)       # once: works out where every piece flies (real impulses, floor, friction)
#   W.set(t)                                           # seconds since the hit; t < 0 = still in one piece;  W.bulge(k) = pressed out from behind before it breaks
import math, random
import numpy as np
import bpy
from mathutils import Vector, Matrix, Quaternion
from toon import *
D = bpy.data
def _mesh(name, V, F, mats, idx=None, uv=None):
    me = D.meshes.new(name); me.from_pydata([tuple(map(float, v)) for v in V], [], F); [me.materials.append(m) for m in mats]
    if idx is not None: me.polygons.foreach_set('material_index', idx)
    if uv is not None:
        l_ = me.uv_layers.new(name='UVMap')
        for lp in me.loops: l_.data[lp.index].uv = uv[lp.vertex_index]
    me.update(); return me
def picture_mat(name, img, rough=.5, metal=0.0, spec=.4, bump=0.0, emit=0.0):
    """a drawn picture (PIL image or file) as the front of a thing"""
    im = img if isinstance(img, bpy.types.Image) else None
    if im is None:
        a = np.asarray(img.convert('RGBA'), np.float32)[::-1] / 255; im = D.images.new(name, a.shape[1], a.shape[0]); im.pixels.foreach_set(a.ravel()); im.update(); im.pack()
    m = D.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; nt.links.new(t.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; b.inputs['Specular IOR Level'].default_value = spec
    if bump: bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .05; nt.links.new(t.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    if emit: nt.links.new(t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = emit
    return m
def _cells(W, H, hit, n, seed, stretch=1.0, near=.55):
    """Voronoi cells of a rectangle, small ones around the hit"""
    from scipy.spatial import Voronoi
    r = np.random.default_rng(seed); hx, hz = hit; P = []
    k = int(n * near); q = r.random(k) ** .75 * min(W, H) * .52; a = r.random(k) * 6.283; P += [(hx + q[i] * math.cos(a[i]), hz + q[i] * math.sin(a[i]) * stretch) for i in range(k)]
    P += [(r.uniform(-W / 2, W / 2), r.uniform(0, H)) for _ in range(n - k)]; P = np.array([p for p in P if -W / 2 + .03 < p[0] < W / 2 - .03 and .03 < p[1] < H - .03])
    Z = np.concatenate([P, P * [-1, 1] + [-W, 0], P * [-1, 1] + [W, 0], P * [1, -1], P * [1, -1] + [0, 2 * H]]) / [1, stretch]; vo = Voronoi(Z); out = []
    for i in range(len(P)):
        reg = vo.regions[vo.point_region[i]]
        if -1 in reg or len(reg) < 3: continue
        v = vo.vertices[reg] * [1, stretch]; c = v.mean(0); o = np.argsort(np.arctan2(v[:, 1] - c[1], v[:, 0] - c[0])); out.append(v[o])
    return out
class Broken:
    """pieces that belong together. me = [(mesh, rest position)], sizes in metres of our world"""
    def __init__(s, name, W, H, Dp, parts, seed=1):
        s.name, s.W, s.H, s.D = name, W, H, Dp; s.root = empty(name, (0, -900, 0)); s.o, s.c, s.v, s.rad = [], [], [], []; r = random.Random(seed); s.seed = seed
        for me, c in parts:
            o = D.objects.new(name + '_p', me); bpy.context.scene.collection.objects.link(o); o.parent = s.root; o.location = c; o.rotation_mode = 'QUATERNION'; s.o.append(o); s.c.append(c); co = np.array([v.co[:] for v in me.vertices]); s.v.append(co); s.rad.append(np.linalg.norm(co, axis=1).max())
        s.c = np.array(s.c, float); s.rad = np.array(s.rad); m = max(len(v) for v in s.v); s.vv = np.stack([np.concatenate([v, np.repeat(v[:1], m - len(v), 0)]) for v in s.v]); s.n = len(s.o); s.P = None; s.k = 0.0
    def place(s, loc, rz=0.0): s.root.location = loc; s.root.rotation_euler = (0, 0, rz)
    def park(s): s.root.location = (0, -900, 0)
    def show(s, on):
        for o in s.o: o.hide_render = not on
    def bake(s, hit=(0, 2), dirn=(0, -1, .1), power=16.0, hole=2.0, secs=3.0, g=19.0, floor=0.0, spread=.55, e=.32, mu=.55, loose=1.35, seed=None, spin=1.0, fps=48, wall=None):
        """works out the flight of every piece. hole = radius that is torn out; pieces up to loose x hole come down more slowly; floor in the panel's own height"""
        q = np.random.default_rng(s.seed if seed is None else seed); n = s.n; c = s.c; dx = np.stack([c[:, 0] - hit[0], np.zeros(n), c[:, 2] - hit[1]], 1); r = np.linalg.norm(dx, axis=1); d0 = np.asarray(dirn, float); d0 /= np.linalg.norm(d0); out = dx / np.maximum(r, .15)[:, None]
        inn = r < hole * (1 + .10 * q.standard_normal(n)); lo = ~inn & (r < hole * loose) & (q.random(n) < .75); f = np.exp(-(r / hole) ** 2 * .9); V = np.zeros((n, 3)); V[inn] = (d0 * power * (.35 + .75 * f[:, None]) * (1 + .25 * q.standard_normal(n))[:, None] + out * power * spread * (.35 + .5 * r / hole)[:, None] * (1 + .3 * q.standard_normal(n))[:, None] + np.stack([q.standard_normal(n) * .6, q.standard_normal(n) * .6, 1.2 + 1.4 * q.random(n)], 1))[inn]
        V[lo] = (d0 * power * .07 + np.stack([q.standard_normal(n) * .3, q.standard_normal(n) * .25, 0 * r], 1))[lo]; w = q.standard_normal((n, 3)) * (2.2 + 26 * f / (1 + 2.2 * s.rad))[:, None] * spin; w[lo] *= .12; t0 = r / 42.0 + np.where(lo, .10 + .55 * q.random(n), 0); mv = inn | lo
        dt = 1 / 192; N_ = int(secs * fps) + 1; every = int(round(1 / fps / dt)); P = np.zeros((N_, n, 3)); Q = np.zeros((N_, n, 4)); p = c.copy(); R = np.tile(np.eye(3), (n, 1, 1)); I = (.42 * s.rad) ** 2; done = np.zeros(n, bool)
        def rotm(w_):
            a = np.linalg.norm(w_, axis=1); k = w_ / np.maximum(a, 1e-9)[:, None]; a = a * dt; K = np.zeros((n, 3, 3)); K[:, 0, 1], K[:, 0, 2], K[:, 1, 0], K[:, 1, 2], K[:, 2, 0], K[:, 2, 1] = -k[:, 2], k[:, 1], k[:, 2], -k[:, 0], -k[:, 1], k[:, 0]; return np.eye(3)[None] + np.sin(a)[:, None, None] * K + (1 - np.cos(a))[:, None, None] * (K @ K)
        for i in range((N_ - 1) * every + 1):
            t = i * dt
            if i % every == 0: P[i // every] = p; Q[i // every] = _quat(R)
            on = mv & (t >= t0) & ~done; V[on, 2] -= g * dt; p[on] += V[on] * dt; w_ = np.where(on[:, None], w, 0); R = rotm(w_) @ R; X = np.einsum('nij,nkj->nki', R, s.vv); z = X[:, :, 2] + p[:, 2:3]; k = z.argmin(1); zm = z[np.arange(n), k]; h = on & (zm < floor)
            if h.any():
                rc = X[np.arange(n), k]; p[h, 2] += (floor - zm)[h]; vc = V + np.cross(w, rc); vn = vc[:, 2]; rn = np.cross(rc, np.array([0, 0, 1.0])); j = np.where(h & (vn < 0), -(1 + np.where(vn < -1.2, e, 0.0)) * vn / (1 + (rn ** 2).sum(1) / I), 0); V[:, 2] += j; w += (rn * j[:, None]) / I[:, None]
                vc = V + np.cross(w, rc); vt = vc.copy(); vt[:, 2] = 0; sp = np.linalg.norm(vt, axis=1); td = vt / np.maximum(sp, 1e-6)[:, None]; rt = np.cross(rc, td); jt = np.where(h, np.minimum(mu * (j + g * dt * 1.5), sp / (1 + (rt ** 2).sum(1) / I)), 0); V -= td * jt[:, None]; w -= rt * jt[:, None] / I[:, None]; w[h] *= .985; V[h] *= .996
                slow = h & (np.linalg.norm(V, axis=1) < .32) & (np.linalg.norm(w, axis=1) < .9); s.cnt = getattr(s, 'cnt', np.zeros(n)) if i else np.zeros(n); s.cnt = np.where(slow, s.cnt + 1, 0); done |= s.cnt > 14
        s.P, s.Q, s.fps, s.hit, s.hole, s.d0, s.r, s.inn = P, Q, fps, hit, hole, d0, r, inn; s.cnt = np.zeros(n); return s
    def bulge(s, k):
        """before the break: pressed out like a cushion, with cracks between the pieces"""
        b = np.exp(-(s.r / (s.hole * .85)) ** 2)[:, None]; X = s.c + s.d0 * k * b; tl = k * .55 * np.exp(-(s.r / s.hole) ** 2)
        for i, o in enumerate(s.o): dx, dz = s.c[i, 0] - s.hit[0], s.c[i, 2] - s.hit[1]; o.location = X[i]; o.rotation_quaternion = Quaternion((-dz * s.d0[1], 0, dx * s.d0[1]) if abs(dx) + abs(dz) > .01 else (1, 0, 0), -tl[i])
    def set(s, t):
        if t <= 0 or s.P is None:
            for o, c in zip(s.o, s.c): o.location = c; o.rotation_quaternion = (1, 0, 0, 0)
            return
        x = min(t * s.fps, len(s.P) - 1.001); i = int(x); f = x - i; P = s.P[i] * (1 - f) + s.P[i + 1] * f; q0, q1 = s.Q[i], s.Q[i + 1]; q1 = np.where((q0 * q1).sum(1, keepdims=True) < 0, -q1, q1); Q = q0 * (1 - f) + q1 * f; Q /= np.linalg.norm(Q, axis=1, keepdims=True)
        for o, p, q in zip(s.o, P, Q): o.location = p; o.rotation_quaternion = q
    def world(s, i, t): return s.root.matrix_world @ Vector(s.P[min(len(s.P) - 1, int(t * s.fps)), i])
def _quat(R):
    out = np.empty((len(R), 4))
    for i, r in enumerate(R): out[i] = Matrix(r.tolist()).to_quaternion()
    return out
def wall(name, W, H, Dp=.5, bw=.92, bh=.36, cols=('#b4523a', '#a34531', '#c06247', '#96402f', '#b85a3c'), mortar='#d8cbb8', seed=1, cap=True):
    """a wall of real bricks"""
    r = random.Random(seed); ms = [mat(c, .85) for c in cols]; g = .035; parts = []; ny = int(H / bh); full = []
    def brick(w):
        V = [(x, y, z) for x in (-w / 2 + g / 2, w / 2 - g / 2) for y in (-Dp / 2, Dp / 2) for z in (-bh / 2 + g / 2, bh / 2 - g / 2)]; me = bpy.data.meshes.new('b'); import bmesh; bm = bmesh.new(); vs = [bm.verts.new(v) for v in V]; bmesh.ops.convex_hull(bm, input=vs); bmesh.ops.bevel(bm, geom=list(bm.edges), offset=.035, segments=1, affect='EDGES'); bm.to_mesh(me); bm.free(); return me
    B = {k: [brick(bw * k) for _ in range(1)][0] for k in (1.0, .5)}; Bm = {(k, i): B[k].copy() for k in B for i in range(len(ms))}
    for (k, i), me in Bm.items(): me.materials.append(ms[i])
    for j in range(ny):
        x = -W / 2; z = (j + .5) * bh; h = j % 2
        if h: parts.append((Bm[(.5, r.randrange(len(ms)))], (x + bw / 4, 0, z))); x += bw / 2
        while x < W / 2 - .02:
            k = 1.0 if W / 2 - x >= bw - .02 else .5; parts.append((Bm[(k, r.randrange(len(ms)))], (x + bw * k / 2, r.uniform(-.012, .012), z))); x += bw * k
    w_ = Broken(name, W, H, Dp, parts, seed); return w_
def panel(name, W, H, Dp=.3, img=None, front=None, inside='#8b8f98', back=None, n=80, hit=(0, 3), seed=1, stretch=1.0, near=.55, gap=.004, rough=.45, metal=.0, chips=0, inmat=None):
    """a flat thing (door, window, floor plate) cut into Voronoi pieces. img = PIL picture for the front"""
    f = front or (picture_mat(name + '_pic', img, rough, metal) if img is not None else mat('#9aa3b2', rough)); m2 = inmat or mat(inside, .7); b = back or m2; parts = []
    for v in _cells(W, H, hit, n, seed, stretch, near):
        c = v.mean(0); q = v + (c - v) / np.maximum(np.linalg.norm(c - v, axis=1), 1e-6)[:, None] * gap; k = len(q); V = [(x - c[0], -Dp / 2, z - c[1]) for x, z in q] + [(x - c[0], Dp / 2, z - c[1]) for x, z in q]; F = [tuple(range(k)), tuple(range(k, 2 * k))[::-1]] + [(i, i + k, (i + 1) % k + k, (i + 1) % k) for i in range(k)]; uv = [((x + W / 2) / W, z / H) for x, z in q] * 2
        parts.append((_mesh(name + '_c', V, F, [f, b, m2], [0, 1] + [2] * k, uv), (c[0], 0, c[1])))
    r = random.Random(seed)
    for _ in range(chips): s_ = r.uniform(.05, .14); V = [(r.uniform(-1, 1) * s_, r.uniform(-1, 1) * s_ * .6, r.uniform(-1, 1) * s_) for _ in range(5)]; a, rr = r.uniform(0, 6.28), r.uniform(.1, 1.2); parts.append((_mesh(name + '_ch', V, [(0, 1, 2), (0, 2, 3), (0, 3, 1), (1, 3, 2), (1, 2, 4), (2, 0, 4)], [m2]), (hit[0] + rr * math.cos(a), 0, hit[1] + rr * math.sin(a))))
    return Broken(name, W, H, Dp, parts, seed)
