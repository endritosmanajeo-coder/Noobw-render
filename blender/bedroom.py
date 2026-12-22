# bedroom.py: Noob's bedroom at night for "Mom vs Monster" (p29). 2026-12-21
#   import bedroom; H = bedroom.build()
# Room inside x -8..8, y -9..7, floor top 0, ceiling 10.5. Rounded shapes, own drawings (PIL), only plain image textures, 5 real lights.
#
# HOW THINGS OPEN (rotation_euler.z of the empties, radians)
#   H['door']    hinge at (-7.85, -0.9, 0). 0 = shut. POSITIVE opens into the room: +90 deg half way, +172 deg = flat against the wall (max 180).
#   H['closetL'] hinge at x=-7.2. 0 = shut, NEGATIVE opens into the room. Stands ajar at -70 deg (max -100).
#   H['closetR'] hinge at x=-3.0. 0 = shut, POSITIVE opens into the room. Stands ajar at +55 deg (max +150).
# HIDING: for o in H['front']: o.visible_camera = False   -> gone for the camera, but it still keeps the light in the room.
# LIGHTS: H['lamp'], H['moon'], H['hall'] and the helpers H['glow'] (string lights) and H['fill'] (soft cool room light).
#   While the door is shut set H['hall'].data.energy = 0: same picture, less noise.
# SIZES: bed frame x -1.6..5.6, foot end y=-1.8 and 1.95 high, mattress top 2.4. Rug fluff is about 0.19 high. The floor inside the door's
#   swing, the rug, the closet front and the strip left of the bed are free of toys.
import bpy, math, random
import numpy as np
from functools import lru_cache
from mathutils import Vector, Euler, Matrix
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from studio import lin, light, empty
D = bpy.data; PI = math.pi; rad = math.radians
SEAM = '/home/claude/assets/facekit/seamless/'
RND = np.random.default_rng(29)

# ======================================================================= mesh kit: many shapes -> one object
def T(x=0, y=0, z=0, rx=0, ry=0, rz=0, s=1):
    return Matrix.LocRotScale(Vector((x, y, z)), Euler((rx, ry, rz)), Vector((s, s, s) if isinstance(s, (int, float)) else s))

class Kit:
    """collects shapes (points, faces, uv, normals) and makes one mesh object out of them"""
    def __init__(s, name): s.name, s.V, s.B, s.nv, s.mats = 'bd_' + name, [], [], 0, []
    def add(s, shape, m, M=None):
        V, blocks = shape; A = np.array(M if M is not None else Matrix()); Q = A[:3, :3]; NM = np.linalg.inv(Q); flip = np.linalg.det(Q) < 0
        if m not in s.mats: s.mats.append(m)
        mi = s.mats.index(m); k = m.get('uvs', 1.0); off = RND.random(2) if m.get('shift') else 0.0
        for F, U, N in blocks:
            n = N @ NM; n = n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9); F = F + s.nv
            U = U * k + off
            if flip: F, U, n = F[:, ::-1], U[:, ::-1], n[:, ::-1]
            s.B.append((F, U, n, mi))
        s.V.append(V @ Q.T + A[:3, 3]); s.nv += len(V); return s
    def mesh(s):
        V = np.concatenate(s.V); me = D.meshes.new(s.name); lo = np.concatenate([b[0].ravel() for b in s.B]).astype(np.int32)
        cnt = np.concatenate([np.full(len(b[0]), b[0].shape[1], np.int64) for b in s.B]); st = (np.cumsum(cnt) - cnt).astype(np.int32)
        me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel())
        me.loops.add(len(lo)); me.loops.foreach_set('vertex_index', lo)
        me.polygons.add(len(cnt)); me.polygons.foreach_set('loop_start', st)
        me.polygons.foreach_set('material_index', np.concatenate([np.full(len(b[0]), b[3], np.int32) for b in s.B]))
        me.polygons.foreach_set('use_smooth', np.ones(len(cnt), bool))
        uv = me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv', np.concatenate([b[1].reshape(-1, 2) for b in s.B]).astype(np.float32).ravel())
        for m in s.mats: me.materials.append(m)
        me.update(calc_edges=True); me.normals_split_custom_set(np.concatenate([b[2].reshape(-1, 3) for b in s.B]).astype(np.float32).tolist()); return me
    def make(s, parent=None, M=None): return place(s.name, s.mesh(), parent, M)

class on_:
    """places shapes relative to a base frame: A(shape, material, x, y, z, rx=, ry=, rz=, s=)"""
    def __init__(self, K, M0): self.kit, self.M0 = K, M0
    def __call__(self, shape_, mat_, *a, **k): return self.kit.add(shape_, mat_, self.M0 @ T(*a, **k))

def place(name, me, parent=None, M=None):
    o = D.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if parent is not None: o.parent = parent
    if M is not None: o.matrix_local = M
    return o

def grid(P, wrap=False, uv=(1.0, 1.0), swap=False, N=None):
    """surface through a net of points P[u][v]; outside = (u direction) x (v direction)"""
    P = np.asarray(P, float); nu, nv = P.shape[:2]; V = P.reshape(-1, 3)
    I, J = [a.ravel() for a in np.meshgrid(np.arange(nu if wrap else nu - 1), np.arange(nv - 1), indexing='ij')]; K = (I + 1) % nu
    F = np.stack([I * nv + J, K * nv + J, K * nv + J + 1, I * nv + J + 1], 1)
    U = np.stack([np.stack(c, 1) for c in ((I, J), (I + 1, J), (I + 1, J + 1), (I, J + 1))], 1) * (uv[0] / (nu if wrap else nu - 1), uv[1] / (nv - 1))
    if swap: U = U[..., ::-1]
    if N is None:
        fn = np.cross(V[F[:, 2]] - V[F[:, 0]], V[F[:, 3]] - V[F[:, 1]]); vn = np.zeros_like(V)
        for k in range(4): np.add.at(vn, F[:, k], fn)
        vn = vn.reshape(nu, nv, 3)
        for j in (0, nv - 1):
            if np.ptp(P[:, j], axis=0).max() < 1e-6: vn[:, j] = vn[:, j].sum(0)                       # all points meet in a pole
        vn = vn.reshape(-1, 3)
    else: vn = np.asarray(N, float).reshape(-1, 3)
    vn = vn / np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-12); return V, [(F, U, vn[F])]

def merge(shapes):
    V, B, n = [], [], 0
    for v, bl in shapes: B += [(F + n, U, N) for F, U, N in bl]; V.append(v); n += len(v)
    return np.concatenate(V), B

@lru_cache(None)
def rbox(sx, sy, sz, b=0.06, k=1, g=None):
    """box with round edges; uv in world units, u runs along the longest side (wood grain) or along axis g"""
    h = np.array([sx, sy, sz], float) / 2; b = min(b, h.min() * 0.999); inn = h - b; g = int(np.argmax(h)) if g is None else g
    d = b * np.tan(np.arange(1, k + 1) / k * PI / 4); out = []; ax_t = lambda a: np.concatenate([-(inn[a] + d[::-1]), [-inn[a], inn[a]], inn[a] + d])
    for ax in range(3):
        p, q = (ax + 1) % 3, (ax + 2) % 3
        for sg in (1, -1):
            C = np.zeros((2 * k + 2, 2 * k + 2, 3)); C[..., ax] = sg * h[ax]; C[..., p] = ax_t(p)[:, None]; C[..., q] = ax_t(q)[None, :]
            I = np.clip(C, -inn, inn); n = C - I; n /= np.linalg.norm(n, axis=-1, keepdims=True); X = I + n * b
            V, [(F, _, _)] = grid(X); F = F if sg > 0 else F[:, ::-1]; uv = X[..., [q, p]] if g == q else X[..., [p, q]]
            out.append((V, [(F, uv.reshape(-1, 2)[F], n.reshape(-1, 3)[F])]))
    return merge(out)

@lru_cache(None)
def cbox(sx, sy, sz):
    """plain box, uv = (x, z) on the front, in world units"""
    h = np.array([sx, sy, sz], float) / 2; out = []
    for ax in range(3):
        p, q = (ax + 1) % 3, (ax + 2) % 3; e = {0: [1, 2], 1: [0, 2], 2: [0, 1]}[ax]
        for sg in (1, -1):
            C = np.zeros((4, 3)); C[:, ax] = sg * h[ax]; C[:, p] = np.array([-1, 1, 1, -1]) * h[p]; C[:, q] = np.array([-1, -1, 1, 1]) * h[q]
            F = np.array([[0, 1, 2, 3]]) if sg > 0 else np.array([[3, 2, 1, 0]]); N = np.zeros((1, 4, 3)); N[..., ax] = sg; out.append((C, [(F, C[F][..., e], N)]))
    return merge(out)

def flat(P, UV):
    """one flat four-sided face with its own uv"""
    P = np.array(P, float); n = np.cross(P[2] - P[0], P[3] - P[1]); n /= np.linalg.norm(n)
    return P, [(np.array([[0, 1, 2, 3]]), np.array([UV], float), np.tile(n, (1, 4, 1)))]

def _cuts(pr, sharp):
    d = np.diff(pr, axis=0); a = np.arctan2(d[:, 1], d[:, 0]); c = [0]
    for i in range(1, len(d)):
        if abs((a[i] - a[i - 1] + PI) % (2 * PI) - PI) > rad(sharp): c.append(i)
    return list(zip(c, c[1:] + [len(pr) - 1]))

def lathe(prof, seg=24, sharp=38, uv=None):
    """turned shape around z, outline [(radius, z), ...] from the bottom up"""
    pr = np.array(prof, float); a = np.arange(seg) / seg * 2 * PI; c, s = np.cos(a), np.sin(a); out = []; L = np.linalg.norm(np.diff(pr, axis=0), axis=1)
    for i0, i1 in _cuts(pr, sharp):
        q = pr[i0:i1 + 1]; P = np.stack([np.outer(c, q[:, 0]), np.outer(s, q[:, 0]), np.tile(q[:, 1], (seg, 1))], -1)
        out.append(grid(P, True, uv or (2 * PI * pr[:, 0].max(), L[i0:i1].sum()), swap=uv is None))
    return merge(out)

@lru_cache(None)
def ball(seg=20, uv=None):
    f = np.linspace(-PI / 2, PI / 2, seg // 2 + 1); P = [[(math.cos(t) * math.cos(a), math.cos(t) * math.sin(a), math.sin(t)) for t in f] for a in np.arange(seg) / seg * 2 * PI]
    return grid(P, True, uv or (1, 1), N=P)

@lru_cache(None)
def torus(Rm, r, seg=28, k=10):
    a = (np.arange(seg) / seg * 2 * PI)[:, None]; b = (np.arange(k + 1) / k * 2 * PI)[None, :]
    N = np.stack([np.cos(b) * np.cos(a), np.cos(b) * np.sin(a), np.sin(b) * np.ones_like(a)], -1); C = np.stack([np.cos(a), np.sin(a), 0 * a], -1) * Rm
    return grid(C + N * r, True, N=N)

def curve(pts, n=8):
    """smooth line through the points (Catmull-Rom)"""
    p = np.array(pts, float); p = np.concatenate([[2 * p[0] - p[1]], p, [2 * p[-1] - p[-2]]]); out = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1:i + 3]
        for t in np.arange(n) / n: out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out + [p[-2]])

def tube(path, r, seg=8, cap=True, flat_=1.0):
    """round bar along a list of points, r = one radius or one per point"""
    p = np.array(path, float); r = np.full(len(p), float(r)) if np.isscalar(r) else np.array(r, float); t = np.gradient(p, axis=0); t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
    if cap:
        e = np.array([1.0, 0.8, 0.45]); p = np.concatenate([p[0] - t[0] * r[0] * e[:, None], p, p[-1] + t[-1] * r[-1] * e[::-1, None]]); w = np.array([0.02, 0.6, 0.89])
        r = np.concatenate([r[0] * w, r, r[-1] * w[::-1]]); t = np.concatenate([[t[0]] * 3, t, [t[-1]] * 3])
    a = np.cross(t[0], (0, 0, 1.0) if abs(t[0][2]) < 0.9 else (1.0, 0, 0)); a /= np.linalg.norm(a); A = [a]
    for i in range(1, len(p)): a = A[-1] - t[i] * (A[-1] @ t[i]); A.append(a / np.linalg.norm(a))
    A = np.array(A); B = np.cross(t, A); th = np.arange(seg) / seg * 2 * PI; L = np.linalg.norm(np.diff(p, axis=0), axis=1).sum()
    P = p[None] + (np.cos(th)[:, None, None] * A[None] + np.sin(th)[:, None, None] * B[None] * flat_) * r[None, :, None]
    return grid(P, True, (2 * PI * r.max(), L), swap=True)

def mold(prof, L, sharp=30):
    """moulding along local x, outline [(distance from the wall, z), ...] from the bottom up, with closed ends"""
    pr = np.array(prof, float); out = []
    for i0, i1 in _cuts(pr, sharp):
        q = pr[i0:i1 + 1]; P = np.stack([np.stack([np.full(len(q), x), -q[:, 0], q[:, 1]], -1) for x in (-L / 2, L / 2)]); out.append(grid(P, uv=(L, np.linalg.norm(np.diff(q, axis=0), axis=1).sum())))
    c = np.concatenate([pr, [[0, pr[-1, 1]], [0, pr[0, 1]]]]); ar = (c[:, 0] * np.roll(c[:, 1], -1) - np.roll(c[:, 0], -1) * c[:, 1]).sum(); i = np.arange(len(c))
    for x, sg in ((-L / 2, -1), (L / 2, 1)):
        P = np.stack([np.full(len(c), x), -c[:, 0], c[:, 1]], -1); F = (i if (ar < 0) == (sg > 0) else i[::-1])[None]; N = np.zeros((1, len(c), 3)); N[..., 0] = sg; out.append((P, [(F, c[F], N)]))
    return merge(out)

def round_(poly, it=2, f=0.25):
    p = np.array(poly, float)
    for _ in range(it): q = np.roll(p, -1, 0); p = np.stack([p * (1 - f) + q * f, p * f + q * (1 - f)], 1).reshape(-1, p.shape[1])
    return p
def star(Ro, ri=0.5, n=5, a0=90, it=2):
    return round_([((Ro if i % 2 == 0 else Ro * ri) * math.cos(rad(a0 + i * 180 / n)), (Ro if i % 2 == 0 else Ro * ri) * math.sin(rad(a0 + i * 180 / n))) for i in range(2 * n)], it, 0.18)

def prism(poly, depth, b=0.03, k=2, sharp=40, back=False):
    """shape sawn from a board: outline (x, z), front looks to -y, back at y=0, round front edge"""
    p = np.array(poly, float); x, z = p[:, 0], p[:, 1]
    if (x * np.roll(z, -1) - np.roll(x, -1) * z).sum() < 0: p = p[::-1]
    n = len(p); e = np.roll(p, -1, 0) - p; Le = np.linalg.norm(e, axis=1); e = e / np.maximum(Le, 1e-9)[:, None]; en = np.stack([e[:, 1], -e[:, 0]], 1); ep = np.roll(en, 1, 0)
    vn = en + ep; vn /= np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-9); cs = (vn * en).sum(1); mit = 1 / np.maximum(cs, 0.35); sm = (en * ep).sum(1) > math.cos(rad(sharp))
    rings = [(0.0, 0.0, 0.0), (0.0, -(depth - b), 0.0)] + [(b * (1 - math.cos(f)), -(depth - b) - b * math.sin(f), f) for f in np.arange(1, k + 1) / k * PI / 2]
    V = np.concatenate([np.stack([p[:, 0] - vn[:, 0] * mit * i, np.full(n, y), p[:, 1] - vn[:, 1] * mit * i], 1) for i, y, _ in rings]); i = np.arange(n); i1 = (i + 1) % n; F, U, N = [], [], []; al = np.cumsum(Le)
    nA = np.where(sm[:, None], vn, en); nB = np.where(sm[i1][:, None], vn[i1], en)
    for j in range(len(rings) - 1):
        F.append(np.stack([j * n + i, j * n + i1, (j + 1) * n + i1, (j + 1) * n + i], 1)); f0, f1 = rings[j][2], rings[j + 1][2]; q = lambda v, f: np.stack([v[:, 0] * math.cos(f), np.full(n, -math.sin(f)), v[:, 1] * math.cos(f)], 1)
        N.append(np.stack([q(nA, f0), q(nB, f0), q(nB, f1), q(nA, f1)], 1)); y0, y1 = rings[j][1], rings[j + 1][1]
        U.append(np.stack([np.stack([al - Le, np.full(n, y0)], 1), np.stack([al, np.full(n, y0)], 1), np.stack([al, np.full(n, y1)], 1), np.stack([al - Le, np.full(n, y1)], 1)], 1))
    B = [(np.concatenate(F), np.concatenate(U), np.concatenate(N))]; c = ((len(rings) - 1) * n + i)[None]; M_ = np.zeros((1, n, 3)); M_[..., 1] = -1; B.append((c, V[c][..., [0, 2]], M_))
    if back: B.append((i[::-1][None], V[i[::-1]][None][..., [0, 2]], -M_))
    return V, B

def card(w, h, curl=0.0, d=0.012):
    """sheet of paper facing -y, uv 0..1, corners may lift off the wall"""
    x = np.linspace(-1, 1, 9 if curl else 2); z = np.linspace(-1, 1, 11 if curl else 2); X, Z = np.meshgrid(x, z, indexing='ij')
    return grid(np.stack([X * w / 2, -d - curl * (np.abs(X) ** 5 * np.abs(Z) ** 5 + 0.25 * np.abs(Z) ** 8), Z * h / 2], -1))

# ======================================================================= pictures (PIL, no words, no brands)
def _hx(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def _grad(w, h, *cols):
    c = np.array([_hx(x) for x in cols], float); t = np.linspace(0, len(c) - 1, h); a = np.stack([np.interp(t, np.arange(len(c)), c[:, k]) for k in range(3)], -1)
    return Image.fromarray(np.repeat(a[:, None], w, 1).astype(np.uint8))
def _soft(a, sx, sy):
    h, w = a.shape; fx, fy = np.fft.rfftfreq(w), np.fft.fftfreq(h)[:, None]; return np.fft.irfft2(np.fft.rfft2(a) * np.exp(-2 * PI ** 2 * ((fx * sx) ** 2 + (fy * sy) ** 2)), (h, w))
def _noise(n, m, sx, sy, seed): a = _soft(np.random.default_rng(seed).standard_normal((n, m)), sx, sy); return a / a.std()
def _pt(p, dx=0.0, dy=0.0): return [(float(x) + dx, float(y) + dy) for x, y in p]
def _st(cx, cy, r, ri=0.5, n=5, a0=-90, it=2): return _pt(star(r, ri, n, a0, it), cx, cy)
def _el(d, x, y, rx, ry=None, **k): ry = rx if ry is None else ry; d.ellipse([x - rx, y - ry, x + rx, y + ry], **k)

def t_wallpaper():
    """4 x 4 units, tiles: teal stripes with small stars"""
    N = 2048; u = N / 4; im = Image.new('RGB', (N, N)); d = ImageDraw.Draw(im)
    for i in range(8): d.rectangle([i * u / 2, 0, (i + 1) * u / 2, N], fill=('#23657d', '#2b748b')[i % 2])
    for i in range(9):
        for o in (-0.022, 0.022): d.line([((i * 0.5 + o) * u, 0), ((i * 0.5 + o) * u, N)], fill='#4b95a6', width=6)
    for i in range(8):
        for k in range(4):
            cx, cy = (i + 0.5) * u / 2, (k + (0.27 if i % 2 else 0.77)) * u
            for oy in (-N, 0, N):
                y = cy + oy
                if i % 2: d.polygon(_st(cx, y, 0.062 * u, 0.36, 4), fill='#9fd3d4'); _el(d, cx, y + 0.5 * u, 0.020 * u, fill='#7fbcc3')
                elif (i // 2 + 2 * k) % 5 == 2:
                    r = 0.10 * u; L = Image.new('L', (int(3 * r),) * 2, 0); e = ImageDraw.Draw(L); _el(e, 1.5 * r, 1.5 * r, r, fill=255); _el(e, 1.93 * r, 1.25 * r, 0.86 * r, fill=0); im.paste(_hx('#f7e6b0'), (int(cx - 1.5 * r), int(y - 1.5 * r)), L)
                else: d.polygon(_st(cx, y, (0.118 if k % 2 else 0.092) * u, 0.5, 5, -90 + ((i * 7 + k * 5) % 5 - 2) * 7), fill='#f7e6b0')
    im = im.resize((1024, 1024), Image.LANCZOS); n = _noise(1024, 1024, 0.8, 5, 3) * 2.2 + _noise(1024, 1024, 40, 40, 4) * 2.5
    return Image.fromarray(np.clip(np.asarray(im, float) + n[..., None], 0, 255).astype(np.uint8))

def t_hallpaper():
    N = 1024; u = N / 4; im = Image.new('RGB', (N, N)); d = ImageDraw.Draw(im)
    for i in range(8): d.rectangle([i * u / 2, 0, (i + 1) * u / 2, N], fill=('#d9a874', '#e3b988')[i % 2])
    for i in range(4):
        for k in range(4): x, y = (2 * i + 1.5) * u / 2, (k + 0.5) * u; d.polygon(_st(x, y, 0.1 * u, 0.42, 4), fill='#f4dcb4'); _el(d, x, y, 0.022 * u, fill='#c7925c')
    return im.resize((512, 512), Image.LANCZOS)

def t_grain(n=1024):
    """grey wood grain, streaks run along x, tiles"""
    y = np.arange(n)[:, None] + _noise(n, n, 190, 70, 11) * 24 + _noise(n, n, 70, 22, 12) * 3; s = np.sin(2 * PI * y * 15 / n)
    a = 0.56 + 0.13 * np.sign(s) * np.abs(s) ** 0.7 + 0.085 * _noise(n, n, 100, 0.9, 13) + 0.085 * _noise(n, n, 160, 5, 14); a -= 0.13 * (_noise(n, n, 14, 0.7, 15) > 2.0)
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))

def t_floor():
    """8 x 8 units: ten boards cut from the channel's planks picture, mixed up so it does not repeat, plus fine grain"""
    src = Image.open(SEAM + 'planks.png').convert('RGB'); rows = [(41, 125), (127, 202), (205, 272), (275, 350), (353, 424), (427, 497), (500, 567)]; r = random.Random(8); n = 2048; h = n / 10; out = Image.new('RGB', (n, n))
    for i in range(10):
        y0, y1 = rows[(i * 3 + i // 7) % 7]; b = src.crop((0, y0, 623, y1)); a = np.roll(np.asarray(b, float), r.randrange(623), 1); a = a[:, ::-1] if r.random() < 0.5 else a
        a = np.concatenate([a, a[:, :117]], 1)[:, :700]; k = r.uniform(0.9, 1.1); a = a * (k, k * r.uniform(0.98, 1.02), k * r.uniform(0.94, 1.06)); b = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((n, int(h) + 1), Image.LANCZOS); out.paste(b, (0, int(i * h)))
    a = np.asarray(out, float); g = _noise(n, n, 60, 1.1, 21) * 5 + _noise(n, n, 16, 0.8, 22) * 3; a = a * (0.86, 0.88, 0.98) + g[..., None]; e = np.abs((np.arange(n) / h + 0.5) % 1 - 0.5) * h
    a *= np.clip(0.35 + e / 5.0, 0.35, 1)[:, None, None]; d = np.clip(1 + (e - 9) * 0.012, 0.9, 1)[:, None, None]; return Image.fromarray(np.clip(a * d, 0, 255).astype(np.uint8))

def t_plaster():
    a = np.asarray(Image.open(SEAM + 'plaster.png').convert('L'), float); a = 0.80 + (a - a.mean()) / a.std() * 0.075; return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))

def _frame(im, w, col='#f6f0e2'): d = ImageDraw.Draw(im); d.rectangle([0, 0, im.width - 1, im.height - 1], outline=col, width=w); return im.resize((im.width // 2, im.height // 2), Image.LANCZOS)

def art_rocket():
    W, H = 1200, 1600; im = _grad(W, H, '#182557', '#3c3a8c', '#8a4fa6'); d = ImageDraw.Draw(im); r = random.Random(3)
    for _ in range(80): _el(d, r.randrange(W), r.randrange(H), r.choice((3, 4, 5, 8)), fill='#fff3cf')
    for x, y, s in ((210, 260, 46), (980, 900, 36), (330, 830, 30), (1010, 300, 24)): d.polygon(_st(x, y, s, 0.3, 4), fill='#ffe9a8')
    _el(d, 130, 1620, 520, fill='#f6dfa2')
    for x, y, s in ((60, 1290, 60), (300, 1350, 84), (470, 1480, 48), (180, 1500, 44)): _el(d, x, y, s, fill='#e3c47c'); _el(d, x + 7, y + 9, s * 0.8, fill='#ecd091')
    L = Image.new('RGBA', (1000, 1500)); e = ImageDraw.Draw(L); c = 500
    for w, h, col in ((120, 400, '#ff6b2c'), (84, 290, '#ffb52e'), (46, 180, '#fff0a6')): e.polygon(_pt(round_([(c - w, 1020), (c + w, 1020), (c + w * 0.7, 1020 + h * 0.5), (c, 1020 + h * 1.12), (c - w * 0.7, 1020 + h * 0.5)], 3)), fill=col)
    for s in (-1, 1): e.polygon(_pt(round_([(c + s * 100, 700), (c + s * 300, 960), (c + s * 290, 1110), (c + s * 215, 1070), (c + s * 90, 1000)], 3)), fill='#d8392f')
    hw = lambda t: 150 * (1 - (1 - min(t / 0.55, 1)) ** 2) ** 0.62 * (1 - 0.32 * max(0, (t - 0.55) / 0.45) ** 1.8); ys = [170 + 850 * t for t in np.linspace(0, 1, 40)]; ws = [hw(t) for t in np.linspace(0, 1, 40)]
    body = [(c - w, y) for w, y in zip(ws, ys)] + [(c + w, y) for w, y in zip(ws, ys)][::-1]; e.polygon(body, fill='#f7f2e4'); mask = Image.new('L', L.size); ImageDraw.Draw(mask).polygon(body, fill=255)
    P = Image.new('RGBA', L.size); q = ImageDraw.Draw(P); q.rectangle([0, 0, 1000, 395], fill='#e2453a'); q.rectangle([0, 395, 1000, 420], fill='#b9332b'); q.rectangle([0, 860, 1000, 915], fill='#f2b23a'); _el(q, c + 240, 560, 190, 620, fill=(40, 30, 80, 46)); L.paste(P, (0, 0), ImageChops.multiply(mask, P.getchannel('A')))
    _el(e, c, 590, 92, fill='#f2b23a'); _el(e, c, 590, 70, fill='#2d6fb0'); _el(e, c, 590, 62, fill='#6fc6ea'); e.arc([c - 44, 546, c + 44, 634], 190, 260, fill='white', width=12); e.polygon(_pt(round_([(c - 24, 900), (c + 24, 900), (c + 24, 1130), (c, 1160), (c - 24, 1130)], 2)), fill='#d8392f')
    L = L.rotate(-24, Image.BICUBIC, center=(500, 750)); im.paste(L, (110, 20), L); return _frame(im, 64)

def art_planet():
    W, H = 1200, 1600; im = _grad(W, H, '#f6c552', '#ee8a45'); d = ImageDraw.Draw(im)
    for x, y, s in ((230, 270, 60), (960, 250, 38), (1000, 1290, 66), (190, 1330, 40), (600, 200, 26), (840, 1430, 28), (420, 1440, 24)): d.polygon(_st(x, y, s, 0.48), fill='#fff1c4')
    c = (600, 790); L = Image.new('RGBA', (1400, 1400)); e = ImageDraw.Draw(L); o = 700
    for rx, ry, col in ((590, 150, '#c9483c'), (540, 122, '#f7ead0'), (470, 92, '#e8a13c')): _el(e, o, o, rx, ry, fill=col)
    _el(e, o, o, 400, 62, fill=(0, 0, 0, 0)); B = Image.new('RGBA', L.size); b = ImageDraw.Draw(B); _el(b, o, o, 350, fill='#1f8f93'); m = B.getchannel('A'); S = Image.new('RGBA', L.size); s = ImageDraw.Draw(S)
    for y, h, col in ((-300, 90, '#2fa9a5'), (-170, 60, '#8fd6c4'), (-60, 90, '#25999a'), (70, 46, '#f3e3b4'), (150, 90, '#2fa9a5'), (270, 100, '#17767f')): s.polygon([(o - 380 + i * 20, o + y + 16 * math.sin(i * 0.33 + y)) for i in range(39)] + [(o + 380 - i * 20, o + y + h + 16 * math.sin(i * 0.3 + 2)) for i in range(39)], fill=col)
    B.paste(S, (0, 0), ImageChops.multiply(m, S.getchannel('A'))); G = Image.new('RGBA', L.size, (10, 50, 80, 110)); g = m.copy(); _el(ImageDraw.Draw(g), o - 70, o - 60, 345, fill=0); B.paste(G, (0, 0), ImageChops.multiply(g, G.getchannel('A')))
    F = L.copy(); ImageDraw.Draw(F).rectangle([0, 0, 1400, o], fill=(0, 0, 0, 0)); A = Image.alpha_composite(Image.alpha_composite(L, B), F).rotate(20, Image.BICUBIC); im.paste(A, (c[0] - 700, c[1] - 700), A)
    _el(d, 930, 480, 74, fill='#f7ead0'); _el(d, 950, 495, 16, fill='#dcc9a0'); _el(d, 905, 455, 22, fill='#dcc9a0'); _el(d, 260, 1130, 46, fill='#c9483c'); return _frame(im, 64)

def art_cat():
    W, H = 1200, 1500; im = Image.new('RGB', (W, H), '#7fcdb5'); d = ImageDraw.Draw(im); K = '#2a2030'; O, O2 = '#f6993c', '#d9742a'
    for i in range(-3, 12): d.polygon([(i * 160, 0), (i * 160 + 70, 0), (i * 160 - 330, H), (i * 160 - 400, H)], fill='#8ed8c1')
    d.polygon(_pt(round_([(230, 1500), (260, 1150), (420, 1010), (780, 1010), (940, 1150), (970, 1500)], 3)), fill=O); d.polygon(_pt(round_([(440, 1500), (460, 1210), (740, 1210), (760, 1500)], 3)), fill='#fde6c2')
    for s in (-1, 1): d.polygon(_pt(round_([(600 + s * 390, 200), (600 + s * 430, 640), (600 + s * 120, 460)], 2, 0.16)), fill=O); d.polygon(_pt(round_([(600 + s * 362, 290), (600 + s * 380, 560), (600 + s * 200, 470)], 2, 0.16)), fill='#f58fa0')
    _el(d, 600, 760, 440, 370, fill=O)
    for x, a in ((600, 0), (500, -14), (700, 14)): d.polygon(_pt(round_([(x - 26, 392 + abs(a) * 2), (x + 26, 392 + abs(a) * 2), (x + a * 1.2 + 8, 540), (x + a * 1.2 - 8, 540)], 2)), fill=O2)
    for s in (-1, 1):
        for k in (0, 1): d.polygon(_pt(round_([(600 + s * 432, 700 + k * 90), (600 + s * 432, 740 + k * 90), (600 + s * 320, 728 + k * 80)], 2)), fill=O2)
    _el(d, 430, 690, 128, 140, fill='white', outline=K, width=14); _el(d, 765, 700, 92, 100, fill='white', outline=K, width=14); _el(d, 486, 716, 50, fill=K); _el(d, 470, 698, 17, fill='white'); _el(d, 722, 676, 36, fill=K); _el(d, 711, 664, 12, fill='white')
    _el(d, 480, 885, 128, 96, fill='#fde6c2'); _el(d, 720, 885, 128, 96, fill='#fde6c2'); d.polygon(_pt(round_([(545, 800), (655, 800), (600, 862)], 2)), fill='#e8607a')
    d.polygon(_pt(round_([(395, 890), (600, 925), (820, 875), (790, 1010), (610, 1075), (430, 1010)], 3)), fill=K); d.polygon(_pt(round_([(600, 990), (770, 960), (800, 1130), (715, 1190), (630, 1120)], 3)), fill='#f0647c'); d.line([(705, 1000), (716, 1110)], fill='#c8455f', width=10)
    for x in (470, 540, 660): d.polygon(_pt(round_([(x, 912), (x + 56, 920), (x + 50, 966), (x + 6, 960)], 1)), fill='#fffdf2')
    for s in (-1, 1):
        for k in (-1, 0, 1): d.line([(600 + s * 330, 880 + k * 34), (600 + s * 560, 860 + k * 78)], fill=K, width=9)
    d.polygon(_pt(round_([(600, 1190), (420, 1110), (420, 1290)], 2)), fill='#d8392f'); d.polygon(_pt(round_([(600, 1190), (780, 1110), (780, 1290)], 2)), fill='#d8392f'); _el(d, 600, 1195, 44, fill='#f7c948'); return _frame(im, 60)

def art_kid():
    """a child's crayon drawing: house, sun, me, and a very tall smiling man"""
    W, H = 1400, 1040; im = Image.new('RGB', (W, H), '#fbf5e6'); L = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(L); r = random.Random(5)
    def ln(p, c, w=20):
        for k in range(2): q = [(x + r.uniform(-6, 6), y + r.uniform(-6, 6)) for x, y in p]; d.line(q, fill=c, width=w - 5 * k, joint='curve'); [_el(d, x, y, (w - 5 * k) / 2, fill=c) for x, y in q]
    def scr(x0, x1, y0, y1, c, st=22, w=20): ln([(x0 if i % 2 else x1, y0 + i * st) for i in range(int((y1 - y0) / st) + 1)], c, w)
    scr(70, 1330, 900, 975, '#5fae4c', 20, 26); scr(150, 470, 570, 880, '#e8b04a', 26, 26); ln([(140, 890), (140, 560), (480, 560), (480, 890)], '#a8562a'); ln([(100, 570), (310, 360), (520, 570), (100, 570)], '#d33f35', 28); scr(230, 390, 470, 550, '#d33f35', 24)
    ln([(270, 890), (270, 730), (360, 730), (360, 890)], '#6d3b1e', 18); ln([(400, 620), (460, 620), (460, 680), (400, 680), (400, 620)], '#3d7fd0', 14)
    a = np.linspace(0, 2 * PI, 14); ln([(1220 + 62 * math.cos(t), 170 + 62 * math.sin(t)) for t in a], '#f4b400', 26); scr(1180, 1260, 130, 210, '#f7c531', 22, 24); [ln([(1220 + 100 * math.cos(t), 170 + 100 * math.sin(t)), (1220 + 150 * math.cos(t), 170 + 150 * math.sin(t))], '#f4b400', 16) for t in a[:-1:2] + 0.3]
    kid = 690; ln([(kid + 52 * math.cos(t), 700 + 52 * math.sin(t)) for t in a], '#f0b400', 24); scr(kid - 30, kid + 30, 670, 730, '#f7cf3c', 18, 18); ln([(kid, 755), (kid, 840), (kid - 30, 905)], '#2f6fc4', 22); ln([(kid, 840), (kid + 32, 905)], '#2f6fc4', 22); ln([(kid - 64, 742), (kid, 780), (kid + 70, 740)], '#2f6fc4', 18)
    t0 = 930; g = '#4b4658'; ln([(t0 + 66 * math.cos(t), 180 + 84 * math.sin(t)) for t in a], g, 22); ln([(t0, 270), (t0 + 8, 620), (t0 - 50, 905)], g, 24); ln([(t0 + 8, 620), (t0 + 62, 905)], g, 24); ln([(t0, 330), (t0 - 90, 520), (kid + 76, 736)], g, 18); ln([(t0, 330), (t0 + 100, 520), (t0 + 90, 760)], g, 18)
    for x in (-24, 24): _el(d, t0 + x, 162, 9, fill=g); _el(d, kid + x * 0.7, 692, 7, fill='#2a2030')
    ln([(t0 - 36, 205), (t0 - 14, 226), (t0 + 14, 226), (t0 + 36, 205)], '#c23a3a', 10); ln([(kid - 18, 716), (kid, 726), (kid + 18, 716)], '#2a2030', 8)
    m = np.asarray(L.getchannel('A'), float) * np.clip(1.02 + 0.2 * np.random.default_rng(2).standard_normal((H, W)), 0.3, 1); im.paste(L.convert('RGB'), (0, 0), Image.fromarray(m.astype(np.uint8))); return im.resize((W // 2, H // 2), Image.LANCZOS)

def art_lake():
    """painting for the hallway: evening lake with a small boat"""
    W, H = 1100, 1300; im = _grad(W, H, '#4a5fa8', '#e98a6a', '#ffd08a', '#ffd08a'); d = ImageDraw.Draw(im); _el(d, 700, 520, 120, fill='#fff1c0')
    for base, amp, col, s in ((640, 170, '#8a6aa0', 1), (720, 120, '#5d5590', 5), (790, 60, '#3c4a78', 9)): d.polygon([(0, H)] + [(x, base - amp * (0.5 + 0.5 * math.sin(x * 0.006 * s ** 0.35 + s)) - 0.2 * amp * math.sin(x * 0.021 + s)) for x in range(0, W + 20, 20)] + [(W, H)], fill=col)
    im.paste(_grad(W, 500, '#e9a070', '#4f7fa8', '#2c5a86'), (0, 800)); d = ImageDraw.Draw(im); r = random.Random(4)
    for _ in range(46): y = r.randrange(820, 1280); x = r.gauss(700, 60 + (y - 800) * 0.35); w = r.uniform(20, 90); d.rounded_rectangle([x - w, y, x + w, y + 7], 4, fill='#ffd9a0')
    d.polygon(_pt(round_([(250, 1010), (560, 1010), (510, 1080), (300, 1080)], 2)), fill='#7a3a28'); d.line([(400, 1010), (400, 720)], fill='#4a2a20', width=12); d.polygon([(414, 730), (414, 980), (560, 980)], fill='#fbf2df'); d.polygon([(388, 780), (388, 980), (290, 980)], fill='#e8573f'); return _frame(im, 40)

def art_whale():
    W, H = 1100, 1100; im = _grad(W, H, '#bfe6ea', '#7fc4d8', '#2f7fb0', '#1d5a94'); d = ImageDraw.Draw(im); d.polygon(_pt(round_([(180, 620), (300, 420), (620, 380), (860, 520), (1000, 420), (1040, 470), (960, 640), (700, 800), (330, 800)], 3)), fill='#34558f'); d.polygon(_pt(round_([(190, 660), (420, 700), (700, 690), (700, 790), (340, 800)], 3)), fill='#dfeaf0'); d.polygon(_pt(round_([(940, 500), (900, 360), (980, 380), (1000, 440), (1070, 380), (1080, 480), (1000, 540)], 2)), fill='#34558f'); _el(d, 350, 590, 20, fill='#14203c'); _el(d, 343, 583, 7, fill='white'); d.arc([250, 560, 400, 690], 20, 110, fill='#14203c', width=10)
    for s in (-1, 1): d.arc([480 + (s - 1) * 60, 200, 600 + (s - 1) * 60, 400], 180 if s > 0 else 270, 270 if s > 0 else 360, fill='#f4fbfb', width=26)
    [d.arc([x, 880, x + 130, 960], 200, 340, fill='#8fcfe2', width=12) for x in range(60, 1000, 170)]; return _frame(im, 50)

def t_clock(rim='#f7f1e0', h=(0, 1), col='#2b2a3a'):
    im = Image.new('RGB', (512, 512), rim); d = ImageDraw.Draw(im)
    for i in range(12): a = i * PI / 6; r0 = 188 if i % 3 else 172; d.line([(256 + r0 * math.sin(a), 256 - r0 * math.cos(a)), (256 + 218 * math.sin(a), 256 - 218 * math.cos(a))], fill=col, width=12 if i % 3 else 22)
    for a, l, w in ((h[0] * PI / 6 + h[1] * PI / 360, 112, 26), (h[1] * PI / 30, 168, 18)): d.line([(256 - 24 * math.sin(a), 256 + 24 * math.cos(a)), (256 + l * math.sin(a), 256 - l * math.cos(a))], fill=col, width=w)
    _el(d, 256, 256, 22, fill='#d8392f'); return im.resize((256, 256), Image.LANCZOS)

def t_cloth(base, kind, c2, n=512):
    im = Image.new('RGB', (n * 2, n * 2), base); d = ImageDraw.Draw(im); N = n * 2
    if kind == 'stripes': [d.rectangle([x, 0, x + N / 8 * 0.30, N], fill=c2) for x in np.arange(8) * N / 8]
    if kind == 'stars':
        for i in range(4):
            for k in range(4): d.polygon(_st((i + 0.5 * (k % 2) + 0.25) * N / 4, (k + 0.5) * N / 4, N * 0.055, 0.5, 5, -90 + (i * 3 + k) % 4 * 14), fill=c2)
    if kind == 'dots': [_el(d, (i + 0.5 * (k % 2) + 0.25) * N / 6, (k + 0.5) * N / 6, N * 0.018, fill=c2) for i in range(6) for k in range(6)]
    if kind == 'band':
        for x in np.arange(4) * N / 4: d.rectangle([x, 0, x + N / 8, N], fill=c2); [d.line([(x + N / 8 + q, 0), (x + N / 8 + q, N)], fill='#fbe9bd', width=8) for q in (N / 24, N / 12)]
    a = np.asarray(im.resize((n, n), Image.LANCZOS), float); w = (np.indices((n, n)).sum(0) % 4 < 2) * 5.0 - 2.5; return Image.fromarray(np.clip(a + w[..., None] + _noise(n, n, 30, 30, 6)[..., None] * 2, 0, 255).astype(np.uint8))

def t_runner():
    W, H = 512, 1024; im = Image.new('RGB', (W, H), '#a5362f'); d = ImageDraw.Draw(im); [d.rectangle([x, 0, x + w, H], fill=c) for x, w, c in ((24, 26, '#f0cf8a'), (W - 50, 26, '#f0cf8a'), (66, 10, '#2f4a6e'), (W - 76, 10, '#2f4a6e'))]
    for k in range(4): y = (k + 0.5) * H / 4; d.polygon([(256, y - 112), (386, y), (256, y + 112), (126, y)], fill='#f0cf8a'); d.polygon([(256, y - 84), (354, y), (256, y + 84), (158, y)], fill='#2f4a6e'); d.polygon(_st(256, y, 46, 0.45, 4), fill='#e8a13c')
    return im

def t_globe():
    im = _grad(512, 256, '#4aa3d8', '#2f86c4', '#4aa3d8'); a = _noise(256, 512, 26, 22, 31) + 0.5 * _noise(256, 512, 9, 8, 32); g = np.array(im, float); g[a > 0.75] = _hx('#6fbf5f'); g[a > 1.7] = _hx('#e2c46a'); g[:18] = 245; g[-22:] = 245; return Image.fromarray(g.astype(np.uint8))

def t_rug(): t = np.linspace(1, 0, 64)[:, None, None]; r = np.random.default_rng(1).uniform(0.95, 1.0, (1, 64, 1)); a = np.array(_hx('#b9a27e')) * (1 - t) ** 1.6 + np.array(_hx('#fdf6e8')) * (1 - (1 - t) ** 1.6); return Image.fromarray(np.clip(a * r, 0, 255).astype(np.uint8))

def t_night():
    """the whole sky as one picture around the house (no border anywhere): +x, the window side, is in the middle"""
    W, H = 4096, 2048; px = W / 360; top = _grad(W, H // 2, '#0d1740', '#16275f', '#23408a', '#5b86c8'); im = Image.new('RGB', (W, H), '#101c38'); im.paste(top, (0, 0)); mx, my = W / 2 - 19 * px, H / 2 - 15 * px
    y, x = np.mgrid[0:H // 2, 0:W]; g = np.exp(-(((x - mx) ** 2 + (y - my) ** 2) ** 0.5) / (10 * px)); a = np.array(im, float); a[:H // 2] += g[..., None] * (96, 104, 96); im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); r = random.Random(12)
    for _ in range(1500): s = r.choice((1, 1, 1.5, 2, 3)); c = r.randrange(170, 256); _el(d, r.randrange(W), r.uniform(0, H / 2 - 4 * px), s, fill=(c, c, 255))
    _el(d, mx, my, 3.4 * px, fill='#fff6d6'); [_el(d, mx + a_ * px, my + b_ * px, c_ * px, fill='#ecdcb0') for a_, b_, c_ in ((-1.2, -0.9, 0.75), (1.1, 0.5, 0.95), (-0.5, 1.6, 0.5), (0.9, -1.7, 0.4))]
    for base, amp, col, k in ((H / 2 - 5 * px, 3.0, '#2c4680', 7), (H / 2 - 1.5 * px, 2.2, '#1f3566', 13), (H / 2 + 2 * px, 1.6, '#162750', 19)): d.polygon([(0, H)] + [(q, base - amp * px * (math.sin(2 * PI * k * q / W + k) + 0.45 * math.sin(2 * PI * k * 3 * q / W))) for q in range(0, W + 8, 8)] + [(W, H)], fill=col)
    for _ in range(70):
        q = r.randrange(W); b = H / 2 + r.uniform(1, 6) * px; w = r.uniform(1.6, 2.8) * px; h = r.uniform(1.6, 2.6) * px
        if r.random() < 0.45: d.rectangle([q, b - h, q + w, b + 3 * px], fill='#1b2a52'); d.polygon([(q - 0.3 * px, b - h), (q + w / 2, b - h - 1.5 * px), (q + w + 0.3 * px, b - h)], fill='#141f40'); [d.rectangle([q + f * w, b - 0.7 * h, q + (f + 0.2) * w, b - 0.35 * h], fill='#ffcf74') for f in (0.2, 0.6) if r.random() < 0.7]
        else: d.polygon([(q, b - 4.6 * px), (q + 1.3 * px, b + px), (q - 1.3 * px, b + px)], fill='#13214a')
    return im

# ======================================================================= materials
def bim(name, im, data=False):
    b = D.images.new('bd_' + name, im.width, im.height, alpha=True)
    if data: b.colorspace_settings.name = 'Non-Color'
    b.pixels.foreach_set(np.ascontiguousarray(np.asarray(im.convert('RGBA'), np.float32)[::-1] / 255).ravel()); b.update(); return b

def mk(name, col='#ffffff', rough=0.55, spec=0.3, metal=0.0, emit=0.0, img=None, ramp=None, uvs=1.0, shift=False):
    x = D.materials.new('bd_' + name); x.use_nodes = True; nt = x.node_tree; b = nt.nodes['Principled BSDF']; I = b.inputs
    I['Base Color'].default_value = (*lin(col), 1); I['Roughness'].default_value = rough; I['Specular IOR Level'].default_value = spec; I['Metallic'].default_value = metal
    if emit: I['Emission Color'].default_value = (*lin(col), 1); I['Emission Strength'].default_value = emit
    if img is not None:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = img; o = t.outputs['Color']
        if ramp:
            r = nt.nodes.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position, e[1].position = 0.18, 0.88
            for k in (0, 1): e[k].color = (*lin(ramp[k]), 1)
            nt.links.new(o, r.inputs['Fac']); o = r.outputs['Color']
        nt.links.new(o, I['Base Color'])
    x['uvs'] = uvs; x['shift'] = shift; return x

def mk_shade(name, col, emit, through):
    """glowing lamp shade: bright near the bulb, lets part of the light of the real lamp inside through"""
    x = D.materials.new('bd_' + name); x.use_nodes = True; nt = x.node_tree; N = nt.nodes; N.remove(N['Principled BSDF']); Lk = nt.links.new
    lp, tr, em, df, ad, mx = [N.new('ShaderNode' + k) for k in ('LightPath', 'BsdfTransparent', 'Emission', 'BsdfDiffuse', 'AddShader', 'MixShader')]
    uv, sp, cr, mu = [N.new('ShaderNode' + k) for k in ('TexCoord', 'SeparateXYZ', 'ValToRGB', 'Math')]; mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = emit; mu.name = 'glow'
    e = cr.color_ramp.elements; e[0].color = (0.42,) * 3 + (1,); e[1].color = (0.45,) * 3 + (1,); q = e.new(0.42); q.color = (1, 1, 1, 1); cr.color_ramp.interpolation = 'EASE'
    Lk(uv.outputs['UV'], sp.inputs[0]); Lk(sp.outputs['Y'], cr.inputs['Fac']); Lk(cr.outputs['Color'], mu.inputs[0]); Lk(mu.outputs[0], em.inputs['Strength'])
    em.inputs['Color'].default_value = (*lin(col), 1); df.inputs['Color'].default_value = (*lin('#f3d9ae'), 1); tr.inputs['Color'].default_value = (*through, 1)
    Lk(em.outputs[0], ad.inputs[0]); Lk(df.outputs[0], ad.inputs[1]); Lk(lp.outputs['Is Shadow Ray'], mx.inputs[0]); Lk(ad.outputs[0], mx.inputs[1]); Lk(tr.outputs[0], mx.inputs[2]); Lk(mx.outputs[0], N['Material Output'].inputs['Surface']); return x

def mk_fluff(img):
    """rug: every tuft is shaded with its own upward normal on both sides, which makes it look soft instead of spiky"""
    x = D.materials.new('bd_rug'); x.use_nodes = True; nt = x.node_tree; N = nt.nodes; N.remove(N['Principled BSDF']); Lk = nt.links.new
    g, mu, vm, t, df = [N.new('ShaderNode' + k) for k in ('NewGeometry', 'Math', 'VectorMath', 'TexImage', 'BsdfDiffuse')]; mu.operation = 'MULTIPLY_ADD'; mu.inputs[1].default_value = -2; mu.inputs[2].default_value = 1; vm.operation = 'SCALE'; t.image = img; t.extension = 'EXTEND'
    Lk(g.outputs['Backfacing'], mu.inputs[0]); Lk(g.outputs['Normal'], vm.inputs[0]); Lk(mu.outputs[0], vm.inputs['Scale']); Lk(vm.outputs[0], df.inputs['Normal']); Lk(t.outputs['Color'], df.inputs['Color']); Lk(df.outputs[0], N['Material Output'].inputs['Surface']); return x

def mk_glass():
    x = D.materials.new('bd_glass'); x.use_nodes = True; nt = x.node_tree; N = nt.nodes; N.remove(N['Principled BSDF']); Lk = nt.links.new
    lw, tr, gl, mx = [N.new('ShaderNode' + k) for k in ('LayerWeight', 'BsdfTransparent', 'BsdfGlossy', 'MixShader')]; lw.inputs['Blend'].default_value = 0.35; tr.inputs['Color'].default_value = (0.86, 0.94, 0.97, 1); gl.inputs['Roughness'].default_value = 0.12
    Lk(lw.outputs['Facing'], mx.inputs[0]); Lk(tr.outputs[0], mx.inputs[1]); Lk(gl.outputs[0], mx.inputs[2]); Lk(mx.outputs[0], N['Material Output'].inputs['Surface']); return x

def materials():
    g = bim('grain', t_grain(), True); pl = bim('plaster', t_plaster(), True); pic = lambda n, f: mk(n, img=bim(n, f), rough=0.62, spec=0.2); fk = lambda n, k: mk(n, img=bim(n, Image.open(SEAM + f'fabric_{n}.png')), rough=0.9, spec=0.1, uvs=k); w = dict(img=g, uvs=0.25, shift=True)
    m = dict(
        wall=mk('wallpaper', img=bim('wallpaper', t_wallpaper()), rough=0.7, spec=0.2, uvs=0.25), hallwall=mk('hallpaper', img=bim('hallpaper', t_hallpaper()), rough=0.75, spec=0.2, uvs=0.25),
        floor=mk('floor', img=bim('floor', t_floor()), rough=0.36, spec=0.42), plaster=mk('plaster', img=pl, ramp=('#b9ad9a', '#f1e7d3'), rough=0.85, spec=0.15, uvs=0.2), ceil=mk('ceiling', img=pl, ramp=('#3d5f92', '#6f93c2'), rough=0.9, spec=0.1, uvs=0.17),
        cream=mk('cream', ramp=('#d9cbb0', '#f3e9d5'), rough=0.42, spec=0.35, **w), wood=mk('wood', ramp=('#5a2f18', '#b5713c'), rough=0.38, spec=0.42, **w), oak=mk('oak', ramp=('#8a4a20', '#d99a55'), rough=0.4, spec=0.4, **w), birch=mk('birch', ramp=('#b98a55', '#ecca94'), rough=0.45, spec=0.35, **w),
        closet=mk('closet', ramp=('#5d4a3c', '#8d755e'), rough=0.8, spec=0.15, **w), aqua=mk('aqua', ramp=('#5fb3ad', '#86d0c6'), rough=0.55, **w), brass=mk('brass', '#f0b445', 0.26, 0.5, 0.85), steel=mk('steel', '#c9ced8', 0.3, 0.5, 0.8),
        sheet=mk('sheet', img=bim('sheet', t_cloth('#a4c4e0', 'stars', '#eef5fb')), rough=0.9, spec=0.1, uvs=0.3), pil1=mk('pillow1', img=bim('pillow1', t_cloth('#f2f3ef', 'stripes', '#6f93c4')), rough=0.9, spec=0.1), pil2=mk('pillow2', img=bim('pillow2', t_cloth('#4f86b8', 'stars', '#fbf3dc')), rough=0.9, spec=0.1),
        curtain=mk('curtain', img=bim('curtain', t_cloth('#e8a93a', 'band', '#d6902a')), rough=0.9, spec=0.1), runner=mk('runner', img=bim('runner', t_runner()), rough=0.95, spec=0.05), globe=mk('globe', img=bim('globe', t_globe()), rough=0.3, spec=0.5),
        rocket=pic('poster_rocket', art_rocket()), planet=pic('poster_planet', art_planet()), cat=pic('poster_cat', art_cat()), kid=pic('drawing_kid', art_kid()), lake=pic('painting_lake', art_lake()), whale=pic('picture_whale', art_whale()), face1=pic('clock_wall', t_clock(h=(12, 4))), face2=pic('clock_alarm', t_clock('#fffbea', h=(12, 4))),
        flannel=fk('flannel', 1.1), floral=fk('floral', 0.8), track=fk('tracksuit', 0.8), knit=fk('knit', 0.8), rug=mk_fluff(bim('rug', t_rug())), glass=mk_glass(), mud=mk('mud', '#4a2a17', 0.3, 0.55), dark=mk('dark', '#3b2a22', 0.8, 0.15), black=mk('black', '#1f1d26', 0.35, 0.5),
        shade=mk_shade('lampshade', '#ffc060', 2.6, (0.55, 0.42, 0.28)), sconce=mk_shade('sconce', '#ffb95c', 3.0, (0.8, 0.7, 0.5)), bulb=mk('bulb', '#ffc867', 0.3, 0.3, emit=5.0), star=mk('glowstar', '#b8f7a0', 0.6, 0.2, emit=0.85), dome=mk('dome', '#e9e6dc', 0.35, 0.4), water=mk('water', '#8fc4dd', 0.1, 0.5))
    for n, c in dict(red='#dd4036', orange='#f08a2c', yellow='#f7c431', green='#5bb651', blue='#3a84d4', purple='#8d5fc9', mint='#6fd0b5', pink='#f48fb1', white='#f5f0e4', navy='#28406e', teal='#1f8f93', grey='#9aa0ac', tan='#c98f58', leaf='#4f9a4a', coral='#ee6a55').items(): m[n] = mk(n, c, 0.36 if n not in ('tan',) else 0.9, 0.42)
    for n, c in dict(cloth_r='#d9493c', cloth_y='#f0b53a', cloth_n='#2f4775', cloth_w='#f3ede0', cloth_g='#5f9e6c', cloth_p='#8a63b8').items(): m[n] = mk(n, c, 0.92, 0.1)
    return m

# ======================================================================= room
def wm(side, s=0.0, z=0.0, d=0.0):
    """frame of a wall: local x runs along the wall, local -y points into the room. s = world coordinate along the wall, d = distance from the wall"""
    return {'B': T(s, 7 - d, z), 'F': T(s, -9 + d, z, rz=PI), 'L': T(-8 + d, s, z, rz=PI / 2), 'R': T(8 - d, s, z, rz=-PI / 2), 'H': T(-13 + d, s, z, rz=PI / 2)}[side]
SKIRT = [(0.11, 0), (0.11, 0.46), (0.085, 0.51), (0.085, 0.55), (0.055, 0.61), (0.02, 0.64)]
RAIL = [(0.075, 2.84), (0.075, 2.90), (0.095, 2.94), (0.11, 2.98), (0.11, 3.05), (0.09, 3.10), (0.05, 3.13), (0.0, 3.13)]
PICR = [(0.03, 9.5), (0.07, 9.51), (0.095, 9.55), (0.095, 9.61), (0.07, 9.65), (0.03, 9.66)]
CROWN = [(0.03, 9.96), (0.09, 9.97), (0.10, 10.05), (0.17, 10.08), (0.24, 10.14), (0.33, 10.25), (0.39, 10.37), (0.42, 10.40), (0.50, 10.42), (0.50, 10.5)]
def wainscot(K, side, segs, m):
    for u0, u1 in segs:
        L = u1 - u0; n = max(1, round(L / 0.66)); w = L / n
        for i in range(n): K.add(rbox(round(w - 0.016, 4), 0.1, 2.42, 0.03, 1), m['cream'], wm(side, u0 + (i + 0.5) * w, 1.71, 0.02))
        K.add(mold(SKIRT, L), m['cream'], wm(side, (u0 + u1) / 2)); K.add(mold(RAIL, L), m['cream'], wm(side, (u0 + u1) / 2))
def wall(K, side, mat_, rects, sg):
    for u0, u1, z0, z1 in rects:
        c, zc = (u0 + u1) / 2, (z0 + z1) / 2; V, B = cbox(round(u1 - u0, 4), 0.4, round(z1 - z0, 4)); K.add((V, [(F, U + (sg * c, zc), N) for F, U, N in B]), mat_, wm(side, c, zc, -0.2))
def casing(K, side, u0, u1, z1, mt, z0=0.0):
    h = z1 - z0
    for u, s in ((u0, -1), (u1, 1)): K.add(rbox(0.3, 0.13, h, 0.035, 1), mt, wm(side, u + s * 0.16, z0 + h / 2, 0.045)); K.add(rbox(0.1, 0.15, h, 0.04, 2), mt, wm(side, u + s * 0.35, z0 + h / 2, 0.055)); K.add(rbox(0.05, 0.13, h, 0.02, 1), mt, wm(side, u + s * 0.027, z0 + h / 2, 0.05))
    c = (u0 + u1) / 2; w = u1 - u0; K.add(rbox(w + 0.8, 0.15, 0.36, 0.04, 1), mt, wm(side, c, z1 + 0.18, 0.055)); K.add(rbox(w + 1.0, 0.26, 0.11, 0.045, 2), mt, wm(side, c, z1 + 0.40, 0.08))
KNOB = [(0, 0), (0.17, 0), (0.17, 0.03), (0.13, 0.06), (0.062, 0.08), (0.052, 0.14), (0.10, 0.17), (0.15, 0.23), (0.166, 0.30), (0.14, 0.37), (0.08, 0.41), (0, 0.42)]
def knob(K, mt, M, s=1.0): K.add(lathe(KNOB, 24), mt, M @ T(rx=PI / 2, s=s))
def leaf(K, W, Hh, th, m, wood, M, louvre=False):
    """door leaf: x 0..W from the hinge, thickness around y=0, z 0..Hh"""
    st = 0.3 if louvre else 0.46; A = on_(K, M); R_ = [(0, 0.62), (3.3, 3.7), (Hh - 0.4, Hh)] if louvre else [(0, 0.72), (2.95, 3.5), (Hh - 0.5, Hh)]
    for x in (st / 2, W - st / 2): A(rbox(st, th, Hh, 0.03, 1), wood, x, 0, Hh / 2)
    for a, b in R_: A(rbox(round(W - 2 * st + 0.03, 4), th - 0.01, round(b - a, 4), 0.025, 1), wood, W / 2, 0, (a + b) / 2)
    cols = [(st, W - st)] if louvre else [(st, W / 2 - 0.17), (W / 2 + 0.17, W - st)]
    if not louvre: [A(rbox(0.36, th - 0.01, round(b - a + 0.02, 4), 0.025, 1), wood, W / 2, 0, (a + b) / 2) for a, b in ((0.72, 2.95), (3.5, Hh - 0.5))]
    for a, b in [(R_[0][1], R_[1][0])] + ([] if louvre else [(R_[1][1], R_[2][0])]):
        A(cbox(round(W - 2 * st + 0.02, 4), 0.05, round(b - a + 0.02, 4)), wood, W / 2, 0, (a + b) / 2)
        for x0, x1 in cols: A(rbox(round(x1 - x0 - 0.12, 4), th - 0.03, round(b - a - 0.12, 4), 0.07, 2), wood, (x0 + x1) / 2, 0, (a + b) / 2)
    if louvre:
        a, b = R_[1][1], R_[2][0]; n = round((b - a) / 0.262)
        for i in range(n): A(rbox(round(W - 2 * st + 0.03, 4), 0.19, 0.036, 0.016, 1), wood, W / 2, 0, a + (i + 0.5) * (b - a) / n, rx=louvre * 0.62)

def shell(H, m):
    span = dict(L=(-9.4, 7.4), R=(-9.4, 7.4), B=(-8.4, 8.4), F=(-8.4, 8.4)); hole = dict(L=(-4.32, -0.78, 0.0, 7.72), B=(-7.32, -2.88, 0.0, 9.52), R=(0.4, 4.6, 3.5, 8.5)); trim = dict(L=[(-9, -4.63), (-0.47, 7)], B=[(-8, -7.6), (-2.6, 8)], R=[(-9, 7)], F=[(-8, 8)])
    for side in 'LBRF':
        K = Kit('wall_' + side); a, b = span[side]; R_ = [(a, b, 0.0, 10.5)]
        if side in hole: u0, u1, z0, z1 = hole[side]; R_ = [(a, u0, 0.0, 10.5), (u1, b, 0.0, 10.5), (u0, u1, z1, 10.5)] + ([(u0, u1, 0.0, z0)] if z0 else [])
        wall(K, side, m['wall'], R_, 1 if side in 'LB' else -1); wainscot(K, side, trim[side], m); L, c = (16, -1) if side in 'LR' else (16, 0)
        K.add(cbox(L, 0.06, 0.95), m['plaster'], wm(side, c, 10.03, 0.0)); K.add(mold(PICR, L), m['cream'], wm(side, c)); K.add(mold(CROWN, L), m['cream'], wm(side, c)); o = K.make()
        if side == 'F': H['front'].append(o)
    K = Kit('floor'); q = lambda x, y: (y / 8, x / 8); K.add(flat([(-13.4, -9.4, 0), (8.4, -9.4, 0), (8.4, 10.4, 0), (-13.4, 10.4, 0)], [q(-13.4, -9.4), q(8.4, -9.4), q(8.4, 10.4), q(-13.4, 10.4)]), m['floor']); K.make()
    K = Kit('ceiling'); K.add(cbox(16.8, 16.8, 0.4), m['ceil'], T(0, -1, 10.7)); H['ceiling'].append(K.make())
    K = Kit('glow_stars'); r = random.Random(41); P = [(-0.3, 2.4, 0.5)]                                    # plastic stars that glow in the dark
    K.add(prism(round_([(math.cos(a) * 0.5, math.sin(a) * 0.5) for a in np.linspace(rad(50), rad(310), 22)] + [(math.cos(a) * 0.40 + 0.17, math.sin(a) * 0.40) for a in np.linspace(rad(285), rad(75), 18)], 1), 0.05, 0.02, 2), m['star'], T(-0.3, 2.4, 10.5, rx=PI / 2 + PI, rz=0.6))
    while len(P) < 46:
        x, y, s = r.uniform(-7, 7), r.uniform(-8, 6.2), r.choice((0.13, 0.17, 0.17, 0.23, 0.31))
        if all(math.hypot(x - a, y - b) > 0.62 + (s + c) for a, b, c in P) and math.hypot(x - 0.6, y + 2.2) > 1.3: P.append((x, y, s)); K.add(prism(star(s, 0.5), 0.045, 0.018, 1), m['star'], T(x, y, 10.5, rx=-PI / 2, rz=r.uniform(0, 6)))
    H['ceiling'].append(K.make())
    K = Kit('ceiling_lamp'); M = T(0.6, -2.2, 10.5, rx=PI); K.add(lathe([(0.78, 0), (0.8, 0.06), (0.74, 0.13), (0.62, 0.15)], 36), m['brass'], M); K.add(lathe([(0.66, 0.10), (0.62, 0.24), (0.48, 0.38), (0.28, 0.47), (0.08, 0.50), (0, 0.50)], 36), m['dome'], M); K.add(ball(12), m['brass'], M @ T(0, 0, 0.53, s=0.06)); H['ceiling'].append(K.make())

def doors(H, m):
    c = m['cream']; K = Kit('door_frame'); casing(K, 'L', -4.215, -0.885, 7.615, c)
    for u in (-4.2675, -0.8325): K.add(rbox(0.105, 0.46, 7.7, 0.012, 1), c, wm('L', u, 3.85, -0.2))
    K.add(rbox(3.54, 0.46, 0.105, 0.012, 1), c, wm('L', -2.55, 7.667, -0.2)); K.add(rbox(3.4, 0.1, 0.12, 0.02, 1), c, wm('L', -2.55, 7.57, -0.1)); K.add(rbox(3.36, 0.56, 0.07, 0.03, 1), m['wood'], wm('L', -2.55, 0.03, -0.15))
    for u in (-4.17, -0.93): K.add(rbox(0.12, 0.1, 7.6, 0.02, 1), c, wm('L', u, 3.8, -0.1))
    K.make(); e = H['door'] = empty('bd_door_hinge', (-7.85, -0.9, 0)); K = Kit('door'); M = T(0, 0, 0.075, rz=-PI / 2) @ T(0.01, -0.09, 0); leaf(K, 3.28, 7.5, 0.18, m, m['oak'], M)
    for s in (0, PI): knob(K, m['brass'], M @ T(3.05, 0, 3.22) @ T(rz=s) @ T(0, -0.09, 0)); K.add(rbox(0.16, 0.03, 0.34, 0.012, 1), m['brass'], M @ T(3.05, 0, 2.86) @ T(rz=s) @ T(0, -0.095, 0)); K.add(ball(10), m['black'], M @ T(3.05, 0, 2.88) @ T(rz=s) @ T(0, -0.108, 0, s=(0.03, 0.01, 0.04)))
    for z in (0.9, 3.9, 6.8): K.add(tube([(0, 0, -0.16), (0, 0, 0.16)], 0.035, 8), m['brass'], T(-0.01, 0.0, z))
    K.make(e)
    # closet: opening in the back wall, two tall slatted doors standing ajar, clothes inside
    K = Kit('closet'); casing(K, 'B', -7.2, -3.0, 9.4, c); w = m['closet']
    for u in (-7.26, -2.94): K.add(rbox(0.12, 0.46, 9.5, 0.012, 1), c, wm('B', u, 4.75, -0.2))
    K.add(rbox(4.44, 0.46, 0.12, 0.012, 1), c, wm('B', -5.1, 9.46, -0.2))
    for x in (-7.42, -2.78): K.add(cbox(0.2, 3.0, 9.6), w, T(x, 8.8, 4.8))
    K.add(cbox(4.7, 0.2, 9.6), w, T(-5.1, 10.1, 4.8)); K.add(cbox(4.7, 3.0, 0.2), w, T(-5.1, 8.8, 9.6)); K.add(rbox(4.4, 1.5, 0.1, 0.03, 1), m['birch'], T(-5.1, 9.2, 8.05)); K.add(tube([(-7.3, 8.75, 7.55), (-2.9, 8.75, 7.55)], 0.06, 10), m['steel'])
    for x, y, z, a, b_, h, mt in ((-6.4, 9.2, 8.1, 1.2, 1.0, 0.8, 'cloth_n'), (-4.9, 9.2, 8.1, 1.3, 1.0, 0.55, 'cloth_y'), (-6.3, 8.9, 0, 1.5, 1.1, 0.8, 'tan'), (-4.0, 8.9, 0, 1.4, 1.1, 1.0, 'cloth_g')): K.add(rbox(a, b_, h, 0.06, 1), m[mt], T(x, y, z + h / 2)); K.add(rbox(a + 0.06, b_ + 0.06, 0.16, 0.05, 1), m['white'], T(x, y, z + h - 0.07))
    K.make(); K = Kit('closet_clothes'); r = random.Random(6)
    for i, mt in enumerate(('flannel', 'cloth_y', 'cloth_n', 'floral', 'cloth_w', 'track', 'cloth_r', 'knit')):
        x = -6.85 + i * 0.5; ln = (2.5, 3.6, 2.6, 4.4, 2.4, 2.8, 3.9, 2.4)[i]; M = T(x, 8.75, 7.36, rz=PI / 2 + r.uniform(-0.45, 0.45)); garment(K, m[mt], M, 1.5, ln, i); K.add(tube(curve([(0, 0, -0.04), (0, 0, 0.12), (0.05, 0, 0.24), (0.0, 0, 0.29), (-0.06, 0, 0.23)], 3), 0.016, 5), m['steel'], M)
        K.add(tube([(-0.6, 0, -0.26), (0, 0, -0.04), (0.6, 0, -0.26)], 0.035, 6), m['birch'], M)
    K.make()
    for nm, x, s, a in (('closetL', -7.2, 1, -70), ('closetR', -3.0, -1, 55)):
        e = H[nm] = empty('bd_' + nm + '_hinge', (x, 6.86, 0), rot=(0, 0, rad(a))); K = Kit(nm); M = T(0, 0, 0.06, rz=0 if s > 0 else PI) @ T(0.01, 0.08 * s, 0); leaf(K, 2.08, 9.28, 0.14, m, c, M, louvre=s)
        knob(K, m['oak'], M @ T(1.92, 0, 4.1) @ T(rz=0 if s > 0 else PI) @ T(0, -0.07, 0), 0.85); K.make(e)

def garment(K, mt, M, w, L, seed):
    r = random.Random(seed); ph = r.uniform(0, 6); a = np.arange(28) / 28 * 2 * PI; rows = []
    for t in np.linspace(1, 0, 15):
        k = min(1, t / 0.14); hw = w / 2 * (0.2 + 0.72 * k ** 0.55 + 0.16 * t); dp = 0.13 + 0.13 * t; f = 1 + 0.16 * t * np.cos(6 * a + ph) + 0.07 * t * np.cos(11 * a + ph * 2)
        rows.append(np.stack([hw * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** 0.8 * f, dp * np.sin(a) * f, np.full(28, -L * t - 0.03)], -1))
    K.add(grid(np.stack(rows, 1), True, (3, L)), mt, M)
    for s in (-1, 1): K.add(tube(curve([(s * w * 0.40, 0, -0.32), (s * w * 0.52, 0, -0.75), (s * w * 0.55, 0.04, -1.25), (s * w * 0.56, 0.08, -min(1.9, L * 0.8))], 4), 0.15, 10, flat_=0.7), mt, M)

def window(H, m):
    c = m['cream']; K = Kit('window'); casing(K, 'R', 0.5, 4.5, 8.4, c, 3.6)
    for u in (0.45, 4.55): K.add(rbox(0.1, 0.46, 5.0, 0.012, 1), c, wm('R', u, 6.0, -0.2))
    for z in (3.55, 8.45): K.add(rbox(4.2, 0.46, 0.1, 0.012, 1), c, wm('R', 2.5, z, -0.2))
    K.add(rbox(5.3, 0.5, 0.16, 0.06, 2), c, wm('R', 2.5, 3.54, 0.16)); K.add(rbox(4.8, 0.13, 0.26, 0.04, 1), c, wm('R', 2.5, 3.33, 0.055))
    for u in (0.59, 4.41): K.add(rbox(0.2, 0.14, 4.8, 0.045, 1), c, wm('R', u, 6.0, -0.22))
    for z in (3.69, 8.31): K.add(rbox(4.0, 0.14, 0.2, 0.045, 1), c, wm('R', 2.5, z, -0.22))
    K.add(rbox(0.17, 0.13, 4.6, 0.045, 1), c, wm('R', 2.5, 6.0, -0.22)); [K.add(rbox(3.8, 0.11, 0.12, 0.04, 1), c, wm('R', 2.5, z, -0.22)) for z in (5.2, 6.8)]
    M = wm('R', 2.5, 9.0, 0.42); K.add(tube([(-3.55, 0, 0), (3.55, 0, 0)], 0.065, 12), m['wood'], M)
    for s in (-1, 1): K.add(ball(16), m['wood'], M @ T(s * 3.68, 0, 0, s=0.16)); K.add(rbox(0.12, 0.5, 0.14, 0.04, 1), m['wood'], M @ T(s * 3.3, 0.2, -0.02)); K.add(lathe([(0, 0), (0.17, 0), (0.15, 0.05), (0, 0.06)], 16), m['wood'], M @ T(s * 3.3, 0.36, 0, rx=PI / 2))
    K.make(); K = Kit('curtains')
    for s in (-1, 1):                                                                                   # local x: the panel hangs from the outer end s*3.4 towards the window
        nf = 7; u = np.linspace(0, 1, nf * 8 + 1); rows = []
        for z in np.concatenate([np.linspace(0.3, 3.2, 10), np.linspace(3.5, 8.92, 14)]):
            if z > 3.35: k = (z - 3.35) / 5.57; w = 0.78 + 0.92 * k ** 0.55; am = 0.075 + 0.05 * k
            else: k = (3.35 - z) / 3.05; w = 0.78 + 0.5 * k ** 0.6; am = 0.075 + 0.06 * k
            rows.append(np.stack([s * (3.4 - w * u), -am * np.cos(2 * PI * nf * u + 0.5 * math.sin(z * 1.3)) - 0.03 * np.sin(5 * u + z), np.full(len(u), z)], -1))
        P = np.stack(rows, 1); P = P[::-1] if s > 0 else P; K.add(grid(P, uv=(1.6, 5.2)), m['curtain'], wm('R', 2.5, 0, 0.42)); K.add(torus(1, 0.12, 28, 8), m['cloth_r'], wm('R', 2.5, 0, 0.42) @ T(s * 3.01, 0, 3.35, s=(0.42, 0.15, 0.75)))
        for k in range(nf): K.add(torus(0.105, 0.022, 16, 6), m['brass'], M @ T(s * (3.4 - 1.7 * (k + 0.5) / nf), 0, -0.02, ry=PI / 2))
    K.make()

def hall(H, m):
    c = m['cream']; K = Kit('hall'); wall(K, 'H', m['hallwall'], [(-9.4, 3.4, 0.0, 10.5)], 1); wainscot(K, 'H', [(-9, 3)], m); K.add(mold(CROWN, 12), c, wm('H', -3)); K.add(cbox(5.4, 12.8, 0.4), m['plaster'], T(-10.7, -3, 10.7))
    for y in (-9.2, 3.2): K.add(cbox(5.0, 0.4, 10.5), m['hallwall'], T(-10.7, y, 5.25))
    K.add(rbox(2.5, 11.4, 0.05, 0.02, 1), m['cloth_r'], T(-10.6, -3, 0.02)); K.add(flat([(-11.8, -8.6, 0.05), (-9.4, -8.6, 0.05), (-9.4, 2.6, 0.05), (-11.8, 2.6, 0.05)], [(0, 0), (1, 0), (1, 2.4), (0, 2.4)]), m['runner'])
    M = wm('H', -3.45, 5.75); pictureframe(K, M, 1.9, 2.25, m['brass'], m['lake'])
    A = on_(K, wm('H', -3.45))                                 # small sideboard with a plant under the picture
    A(rbox(2.7, 0.85, 0.13, 0.05, 2), m['wood'], 0, -0.56, 2.72); A(rbox(2.4, 0.7, 0.62, 0.05, 1), m['wood'], 0, -0.52, 2.35)
    for x in (-0.6, 0.6): A(rbox(1.06, 0.06, 0.44, 0.03, 1), m['oak'], x, -0.88, 2.35); A(ball(12), m['brass'], x, -0.95, 2.35, s=0.06)
    for x in (-1.08, 1.08):
        for y in (-0.24, -0.82): A(lathe([(0, 0), (0.06, 0), (0.08, 0.3), (0.11, 1.7), (0.12, 2.05)], 12), m['wood'], x, y, 0)
    A(lathe([(0, 0), (0.2, 0), (0.3, 0.2), (0.32, 0.42), (0.24, 0.6), (0.2, 0.66), (0.17, 0.62), (0, 0.6)], 24), m['teal'], 0.7, -0.52, 2.78); r = random.Random(2)
    for i in range(11): a = i * 2.4; L = r.uniform(0.55, 0.85); A(leaf_blade(L, 0.13), m['leaf'], 0.7, -0.52, 3.38, rx=r.uniform(0.25, 0.75), rz=a)
    A(lathe([(0, 0), (0.15, 0), (0.17, 0.06), (0.06, 0.1), (0.05, 0.34), (0.1, 0.4), (0, 0.42)], 18), m['brass'], -0.75, -0.55, 2.78); A(tube([(0, 0, 0), (0, 0, 0.42)], 0.05, 10), m['white'], -0.75, -0.55, 3.18)
    K.make(); K = Kit('hall_sconces'); B = Kit('hall_sconce_arms')
    for y in (-6.0, -0.9): K.add(lathe([(0.34, 0), (0.24, 0.62)], 28, uv=(1, 1)), m['sconce'], wm('H', y, 6.0, 0.48)); B.add(lathe([(0, 0), (0.17, 0), (0.15, 0.05), (0, 0.07)], 20), m['brass'], wm('H', y, 5.9, 0.0) @ T(rx=PI / 2)); B.add(tube(curve([(0, -0.03, 0), (0, -0.28, -0.12), (0, -0.46, 0.0), (0, -0.48, 0.2)], 5), 0.035, 8), m['brass'], wm('H', y, 5.9))
    K.make().visible_shadow = False; B.make()

def leaf_blade(L, w): t = np.linspace(0, 1, 7); return grid(np.stack([np.stack([s * w * np.sin(PI * np.clip(t * 0.93 + 0.05, 0, 1)) ** 0.8, -0.35 * L * t ** 2 * 1.2, L * t], -1) for s in (-1, 0, 1)]))
def pictureframe(K, M, w, h, mt, pic, b=0.13):
    for s in (-1, 1): K.add(rbox(b, 0.12, h + 2 * b, 0.04, 2), mt, M @ T(s * (w + b) / 2, -0.06, 0)); K.add(rbox(w + 0.04, 0.12, b, 0.04, 2), mt, M @ T(0, -0.06, s * (h + b) / 2))
    K.add(card(w + 0.02, h + 0.02, d=0.05), pic, M)

# ======================================================================= bed and nightstand
def headtop(x): return 4.62 + 0.98 * (0.5 + 0.5 * math.cos(PI * min(1, abs(x) / 3.3)))                    # top edge of the headboard, x from the bed centre
def bed(H, m):
    w, w2 = m['wood'], m['oak']; C = T(2.0, 0, 0); K = Kit('bed'); A = on_(K, C); n = 8; pw = 6.6 / n
    for i in range(n):                                                                                  # headboard: upright boards cut along the arch, thick rounded rim, two posts
        xc = -3.3 + (i + 0.5) * pw; zt = headtop(xc); V, B = rbox(round(pw - 0.02, 4), 0.2, round(zt - 0.4, 4), 0.035, 1); V = V.copy(); up = V[:, 2] > 0; V[up, 2] += [headtop(xc + q) - zt for q in V[up, 0]]; K.add((V, B), w2, C @ T(xc, 6.5, (zt + 0.4) / 2))
    A(tube([(x, 6.5, headtop(x)) for x in np.linspace(-3.4, 3.4, 45)], 0.17, 12), w)
    for x in (-3.43, 3.43): A(rbox(0.34, 0.34, 4.75, 0.08, 2), w, x, 6.5, 2.4); A(lathe([(0.1, 0), (0.11, 0.05), (0.07, 0.09), (0.13, 0.14), (0.19, 0.24), (0.18, 0.34), (0.11, 0.42), (0, 0.44)], 20), w, x, 6.5, 4.76)
    A(rbox(6.5, 7.9, 0.5, 0.05, 1), m['dark'], 0, 2.45, 0.33)
    for s in (-1, 1):
        A(rbox(0.26, 7.95, 1.0, 0.09, 2), w, s * 3.46, 2.4, 1.0)
        for y in (0.45, 4.35): A(rbox(0.1, 3.45, 0.66, 0.045, 2), w2, s * 3.585, y, 0.98); [A(ball(14), m['brass'], s * 3.69, y + q, 1.0, s=0.085) for q in (-0.8, 0.8)]
        A(rbox(0.36, 0.36, 1.78, 0.1, 2), w, s * 3.42, -1.62, 0.97); A(lathe([(0, 0), (0.2, 0), (0.24, 0.1), (0.2, 0.2), (0, 0.2)], 18), w, s * 3.42, -1.62, 0.0)
    A(rbox(6.6, 0.22, 1.2, 0.05, 1), w, 0, -1.62, 1.05); A(tube([(x, -1.62, 1.72 + 0.12 * math.cos(PI * x / 6.6)) for x in np.linspace(-3.3, 3.3, 25)], 0.13, 12), w); [A(rbox(1.95, 0.1, 0.78, 0.06, 2), w2, x, -1.73, 1.08) for x in (-2.15, 0, 2.15)]
    K.make(); K = Kit('mattress'); K.add(rbox(6.6, 7.7, 1.1, 0.3, 4, 1), m['sheet'], T(2.0, 2.45, 1.85)); K.make()
    H['pillows'] = [pillow('pillow_L', m['pil1'], m['cloth_n'], 2.95, 1.95, 0.95, T(0.42, 5.86, 3.27, rx=-0.42, rz=0.05)), pillow('pillow_R', m['pil1'], m['cloth_n'], 2.95, 1.95, 0.95, T(3.58, 5.86, 3.27, rx=-0.42, rz=-0.05)), pillow('pillow_small', m['pil2'], m['cloth_y'], 1.35, 1.3, 0.55, T(-0.62, 5.1, 2.98, rx=-0.36, rz=0.22))]
    # string lights hang in small bows along the rim
    hk = np.linspace(-3.4, 3.4, 8); pts = []
    for i in range(7):
        for t in np.linspace(0, 1, 12, endpoint=i == 6): x = hk[i] + (hk[i + 1] - hk[i]) * t; pts.append((2 + x, 6.27, headtop(x) + 0.09 - 0.17 * 4 * t * (1 - t)))
    K = Kit('string_cord'); K.add(tube(pts, 0.018, 6), m['cloth_g']); [K.add(ball(10), m['brass'], T(2 + x, 6.27, headtop(x) + 0.1, s=0.045)) for x in hk]; K.make(); K = Kit('string_bulb')
    K.add(lathe([(0.03, 0.0), (0.035, 0.05), (0.03, 0.08), (0, 0.085)], 10), m['cloth_g'], T(0, 0, -0.06)); K.add(lathe([(0, -0.27), (0.045, -0.255), (0.08, -0.2), (0.085, -0.15), (0.06, -0.09), (0.03, -0.055)], 14), m['bulb']); me = K.mesh(); L = np.array(pts); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]); r = random.Random(7)
    for d in np.linspace(0.12, s[-1] - 0.12, 24): p = [np.interp(d, s, L[:, k]) for k in range(3)]; o = place('bd_string_bulb', me, None, T(*p, rx=r.uniform(-0.1, 0.25), ry=r.uniform(-0.2, 0.2))); o.visible_diffuse = o.visible_shadow = False; H['strings'].append(o)

def pillow(name, mt, trim, w, h, t, M):
    n = 25; u = np.sin(np.linspace(-1, 1, n) * PI / 2) * 0.25 + np.linspace(-1, 1, n) * 0.75; U, V = np.meshgrid(u, u, indexing='ij'); X = w / 2 * U * (1 - 0.07 * (1 - V ** 2) * U ** 2); Z = h / 2 * V * (1 - 0.08 * (1 - U ** 2) * V ** 2)
    th = t / 2 * ((1 - U ** 4) * (1 - V ** 4)) ** 0.55; ru = 0.03 * t * np.sin(9 * np.arctan2(V, U)) * (U ** 2 + V ** 2) * (1 - np.abs(U) ** 6) * (1 - np.abs(V) ** 6); K = Kit(name)
    K.add(grid(np.stack([X, -th - ru, Z], -1), uv=(w / 2.3, h / 2.3)), mt); K.add(grid(np.stack([X, th * 0.8 + ru, Z], -1)[::-1], uv=(w / 2.3, h / 2.3)), mt)
    e = np.concatenate([np.stack([X[:, 0], Z[:, 0]], -1)[:-1], np.stack([X[-1], Z[-1]], -1)[:-1], np.stack([X[::-1, -1], Z[::-1, -1]], -1)[:-1], np.stack([X[0, ::-1], Z[0, ::-1]], -1)]); K.add(tube(np.stack([e[:, 0], 0 * e[:, 0], e[:, 1]], -1), 0.032, 6), trim); return K.make(None, M)

def nightstand(H, m):
    w, w2 = m['wood'], m['oak']; K = Kit('nightstand'); C = T(6.6, 5.8, 0); A = on_(K, C)
    A(rbox(1.75, 1.5, 0.15, 0.06, 2), w, 0, 0, 2.525); A(rbox(1.58, 1.34, 1.85, 0.07, 1), w, 0, 0, 1.53); [A(lathe([(0, 0), (0.07, 0), (0.1, 0.25), (0.13, 0.62), (0, 0.64)], 14), w, x, y, 0) for x in (-0.66, 0.66) for y in (-0.54, 0.54)]
    for z, h in ((2.0, 0.66), (1.17, 0.82)): A(rbox(1.34, 0.1, h, 0.045, 2), w2, 0, -0.67, z); A(ball(14), m['brass'], 0, -0.78, z, s=0.085)
    L = T(6.75, 5.85, 2.6); K.add(lathe([(0, 0), (0.36, 0), (0.37, 0.05), (0.3, 0.09), (0.2, 0.12), (0.3, 0.2), (0.4, 0.36), (0.41, 0.5), (0.33, 0.68), (0.2, 0.8), (0.11, 0.87), (0.1, 0.95), (0, 0.95)], 28), m['teal'], L); K.add(torus(0.405, 0.022, 28, 6), m['yellow'], L @ T(0, 0, 0.44)); K.add(tube([(0, 0, 0.9), (0, 0, 1.38)], 0.04, 10), m['brass'], L)
    K.add(torus(0.80, 0.028, 32, 6), m['cloth_y'], L @ T(0, 0, 1.12)); K.add(torus(0.50, 0.026, 28, 6), m['cloth_y'], L @ T(0, 0, 2.12)); [K.add(tube([(0, 0, 2.08), (0.5 * math.cos(a), 0.5 * math.sin(a), 2.12)], 0.014, 5), m['brass'], L) for a in (0.4, 2.5, 4.6)]; K.add(tube([(0, 0, 1.36), (0, 0, 2.1)], 0.012, 5), m['brass'], L)
    # alarm clock with two bells, a glass of water
    Q = T(6.08, 5.36, 2.6, rz=-0.32); q = on_(K, Q); q(lathe([(0, 0), (0.24, 0), (0.29, 0.03), (0.3, 0.1), (0.3, 0.16), (0.28, 0.21), (0.245, 0.22), (0.24, 0.19), (0, 0.19)], 28), m['red'], 0, 0.1, 0.38, rx=PI / 2); q(card(0.47, 0.47, d=0.0), m['face2'], 0, -0.092, 0.38)
    for s in (-1, 1): q(lathe([(0.13, 0), (0.12, 0.05), (0.08, 0.1), (0, 0.13)], 16), m['brass'], s * 0.17, 0, 0.66, ry=s * 0.55); q(tube([(s * 0.12, 0, 0.6), (s * 0.18, 0, 0.7)], 0.02, 6), m['brass']); q(tube([(s * 0.14, 0, 0.13), (s * 0.22, -0.02, 0.02)], 0.03, 6), m['brass'])
    q(tube(curve([(-0.13, 0, 0.8), (0, 0, 0.93), (0.13, 0, 0.8)], 5), 0.017, 6), m['brass']); q(ball(8), m['brass'], 0, 0, 0.72, s=0.04)
    K.make(); K = Kit('water_glass'); G = T(7.12, 5.35, 2.6); K.add(lathe([(0, 0.0), (0.14, 0.0), (0.155, 0.02), (0.18, 0.5), (0.165, 0.5), (0.142, 0.05), (0, 0.04)], 24), m['glass'], G); K.add(lathe([(0, 0.06), (0.138, 0.06), (0.158, 0.36), (0, 0.36)], 24), m['water'], G); K.make().visible_shadow = False
    K = Kit('lamp_shade'); K.add(lathe([(0.80, 1.12), (0.50, 2.12)], 36, uv=(1, 1)), m['shade'], L); K.make(); K = Kit('lamp_bulb'); K.add(ball(14), m['bulb'], L @ T(0, 0, 1.52, s=(0.15, 0.15, 0.19))); o = K.make(); o.visible_shadow = o.visible_diffuse = False

# ======================================================================= rug and muddy footprints
RUG = (-3.6, -1.5); PRINTS = [(-5.3, 5.6), (-5.6, 3.6), (-5.0, 1.6), (-4.2, -0.2), (-2.9, 0.9), (-2.6, 2.6)]
STEP = [(-0.15, -1.0), (0.25, -1.0), (0.45, -0.9), (1.0, 0.25), (0.45, 1.0), (0.85, 0.5)]                    # which way each foot points
def rug_top(x, y): k = np.clip((3.40 - np.hypot(np.asarray(x) - RUG[0], np.asarray(y) - RUG[1])) / 0.5, 0, 1); return 0.17 * k * k * (3 - 2 * k)
def rug(H, m):
    n = 27000; g = np.random.default_rng(3); i = np.arange(n) + 0.5; r = 3.27 * np.sqrt(i / n); th = i * 2.39996323; x = r * np.cos(th) + g.normal(0, 0.012, n); y = r * np.sin(th) + g.normal(0, 0.012, n)
    fl = lambda s, sd: _noise(256, 256, s, s, sd)[np.clip(((y + 3.5) * 36).astype(int), 0, 255), np.clip(((x + 3.5) * 36).astype(int), 0, 255)]
    e = np.clip((r - 2.85) / 0.42, 0, 1) ** 1.5; ph = fl(9, 5) * 1.6 + g.normal(0, 1.0, n); dx = np.cos(ph) * (1 - e) + np.cos(th) * e * 1.4; dy = np.sin(ph) * (1 - e) + np.sin(th) * e * 1.4; q = np.hypot(dx, dy) + 1e-6; dx /= q; dy /= q
    ln = (g.uniform(0.3, 0.75, n) + 0.5 * e)[:, None]; L = (g.uniform(0.15, 0.21, n) * (1 + 0.10 * np.clip(fl(6, 8), -1.5, 1.5)))[:, None]; w = g.uniform(0.016, 0.025, n)[:, None]; z = np.array([[0, 0, 1.0]])
    d = np.stack([dx, dy, 0 * x], 1); s = np.stack([-dy, dx, 0 * x], 1); b = np.stack([x, y, 0 * x + 0.025], 1); mid = b + L * 0.5 * (np.sin(0.6 * ln) * d + np.cos(0.6 * ln) * z); tip = mid + L * 0.55 * (np.sin(1.35 * ln) * d + np.cos(1.35 * ln) * z)
    V = np.stack([b - s * w, b + s * w, mid - s * w * 1.25, mid + s * w * 1.25, tip - s * w * 0.4, tip + s * w * 0.4], 1).reshape(-1, 3); o = np.arange(n)[:, None, None] * 6; F = (np.array([[[0, 1, 3, 2], [2, 3, 5, 4]]]) + o).reshape(-1, 4)
    rn = g.normal(0, 0.12, (n, 3)); rn[:, 2] = 0; nn = np.stack([z + 0.15 * d + rn] * 2 + [z + 0.3 * d + rn] * 2 + [z + 0.5 * d + rn] * 2, 1).reshape(-1, 3); nn /= np.linalg.norm(nn, axis=1, keepdims=True); u = g.random(n)
    U = np.stack([np.repeat(u, 6), np.tile([0.03, 0.03, 0.5, 0.5, 0.97, 0.97], n)], 1); K = Kit('rug'); K.add((V, [(F, U[F], nn[F])]), m['rug']); K.add(lathe([(3.32, 0.0), (3.30, 0.025), (3.2, 0.032), (0, 0.032)], 72, uv=(0.0, 0.0)), m['rug']); H['rug'] = K.make(None, T(*RUG, 0))

def dome(cx, cy, a, b, rot, t, seed):
    r = random.Random(seed); th = np.arange(20) / 20 * 2 * PI; f = 1 + 0.05 * np.sin(3 * th + r.uniform(0, 6)) + 0.04 * np.sin(5 * th + r.uniform(0, 6)); q = np.array([1, 0.94, 0.78, 0.48, 0.0]); X = a * f[:, None] * np.cos(th)[:, None] * q; Y = b * f[:, None] * np.sin(th)[:, None] * q
    return np.stack([cx + X * math.cos(rot) - Y * math.sin(rot), cy + X * math.sin(rot) + Y * math.cos(rot), np.tile(t * (1 - q ** 2.4) ** 0.6 - 0.05 * q ** 8, (20, 1))], -1)
def prints(H, m):
    for i, ((px, py), (fx, fy)) in enumerate(zip(PRINTS, STEP)):
        K = Kit(f'print_{i}'); yaw = math.atan2(-fx, fy); c, s = math.cos(yaw), math.sin(yaw); sd = -1 if i % 2 else 1; r = random.Random(i); D_ = [(0, -0.33, 0.19, 0.25, 0, 0.055), (0.02, -0.12, 0.16, 0.24, 0, 0.05), (0, 0.03, 0.29, 0.19, 0, 0.06)]
        for a in (-36, 2, 38): a = rad(a); ux, uy = math.sin(a), math.cos(a); D_ += [(ux * 0.29, 0.02 + uy * 0.29, 0.092, 0.2, -a, 0.055), (ux * 0.55, 0.02 + uy * 0.55, 0.042, 0.075, -a, 0.035)]
        for _ in range(6): a = r.uniform(0, 6.28); q = r.uniform(0.45, 0.72); e = r.uniform(0.018, 0.045); D_.append((q * math.sin(a), q * math.cos(a), e, e * 1.2, a, 0.025))
        for k, (cx, cy, a, b, rot, t) in enumerate(D_):
            P = dome(cx * sd, cy, a, b, rot * sd, t, i * 50 + k); X = P[..., 0] * c - P[..., 1] * s; Y = P[..., 0] * s + P[..., 1] * c; top = rug_top(px + X, py + Y); low = P[..., 2] < 0; z = P[..., 2] + top + 0.012; z[low & (top < 0.02)] = 0.002; K.add(grid(np.stack([X, Y, z], -1), True), m['mud'])
        H['prints'].append(K.make(None, T(px, py, 0)))

# ======================================================================= toys
def paint(K, shape, nv, mats, pick, M):
    """one surface, several colours: pick(column, row) -> index into mats"""
    V, [(F, U, N)] = shape; q = np.arange(len(F)); g = pick(q // (nv - 1), q % (nv - 1))
    for k, mt in enumerate(mats): K.add((V, [(F[g == k], U[g == k], N[g == k])]), mt, M)
def eye(A, x, y, z, s, m, d=(0, -1)): A(ball(12), m['black'], x, y, z, s=s); A(ball(8), m['white'], x + s * 0.35 * (d[1] or 1) * -1, y - s * 0.7, z + s * 0.4, s=s * 0.32)

def toy_rocket(A, m):
    A(lathe([(0, 0.16), (0.2, 0.16), (0.15, 0.34), (0, 0.34)], 20), m['grey']); A(lathe([(0, 0.34), (0.24, 0.34), (0.34, 0.55), (0.385, 0.85), (0.385, 1.1), (0.34, 1.38), (0.27, 1.58)], 28), m['white']); A(lathe([(0.27, 1.58), (0.2, 1.76), (0.11, 1.92), (0.045, 1.99), (0, 2.0)], 28), m['red'])
    A(torus(0.372, 0.035), m['yellow'], 0, 0, 0.72); A(torus(0.272, 0.032), m['yellow'], 0, 0, 1.58); A(lathe([(0, 0), (0.19, 0), (0.19, 0.04), (0.15, 0.07), (0, 0.05)], 24), m['yellow'], 0, -0.36, 1.14, rx=PI / 2); A(ball(16), m['blue'], 0, -0.405, 1.14, s=(0.14, 0.04, 0.14)); A(ball(8), m['white'], -0.05, -0.44, 1.19, s=0.025)
    f = prism(round_([(0.26, 0.95), (0.5, 0.66), (0.68, 0.24), (0.68, 0.0), (0.54, 0.0), (0.44, 0.24), (0.26, 0.42)], 2), 0.1, 0.035, 2, back=True)
    for a in (-32, 90, 212): K_ = T(rz=rad(a)) @ T(0, 0.05, 0); A.kit.add(f, m['red'], A.M0 @ K_)
def toy_robot(A, m):
    for s in (-1, 1):
        A(rbox(0.24, 0.36, 0.14, 0.06, 2), m['navy'], s * 0.17, -0.03, 0.07); A(tube([(s * 0.17, 0, 0.12), (s * 0.17, 0, 0.36)], 0.06, 10), m['grey']); A(ball(12), m['orange'], s * 0.36, 0, 0.74, s=0.1); A(tube(curve([(s * 0.38, 0, 0.72), (s * 0.5, -0.03, 0.56), (s * 0.47, -0.16, 0.42)], 5), 0.05, 10), m['grey']); A(torus(0.075, 0.032, 16, 8), m['orange'], s * 0.47, -0.22, 0.36, rx=0.4)
        A(lathe([(0, 0), (0.1, 0), (0.1, 0.05), (0.05, 0.08), (0, 0.08)], 18), m['orange'], s * 0.29, 0, 1.12, ry=s * PI / 2); A(lathe([(0, 0), (0.095, 0), (0.095, 0.03), (0, 0.03)], 20), m['white'], s * 0.13, -0.195, 1.14, rx=PI / 2); A(ball(12), m['black'], s * 0.12, -0.225, 1.14, s=(0.048, 0.02, 0.055))
    A(rbox(0.66, 0.44, 0.56, 0.1, 3), m['mint'], 0, 0, 0.58); A(rbox(0.46, 0.06, 0.32, 0.03, 2), m['white'], 0, -0.21, 0.6); [A(ball(10), m[c], x, -0.245, 0.53, s=0.045) for x, c in ((-0.13, 'red'), (0, 'yellow'), (0.13, 'blue'))]; A(rbox(0.3, 0.04, 0.07, 0.015, 1), m['navy'], 0, -0.235, 0.67)
    A(tube([(0, 0, 0.84), (0, 0, 0.96)], 0.09, 12), m['grey']); A(rbox(0.56, 0.4, 0.38, 0.11, 3), m['mint'], 0, 0, 1.12); A(tube(curve([(-0.1, -0.2, 1.02), (0, -0.212, 0.99), (0.1, -0.2, 1.02)], 4), 0.016, 6), m['black']); A(tube([(0, 0, 1.3), (0, 0, 1.46)], 0.02, 8), m['grey']); A(ball(12), m['red'], 0, 0, 1.5, s=0.07)
def toy_dino(A, m):
    p = [(1.02, 0, 0.3), (0.8, 0, 0.33), (0.52, 0, 0.45), (0.24, 0, 0.6), (-0.08, 0, 0.66), (-0.36, 0, 0.72), (-0.55, 0, 0.94), (-0.62, 0, 1.2), (-0.72, 0, 1.38), (-0.88, 0, 1.42), (-1.02, 0, 1.38)]; r = [0.03, 0.08, 0.17, 0.3, 0.35, 0.28, 0.19, 0.145, 0.165, 0.175, 0.13]; c = curve(p, 4); rr = np.interp(np.linspace(0, 10, len(c)), range(11), r)
    A(tube(c, rr, 16), m['green']); A(ball(18), m['yellow'], -0.06, 0, 0.55, s=(0.36, 0.3, 0.27)); [A(tube([(x, y, 0.5), (x * 1.05, y * 1.15, 0.12)], [0.15, 0.13], 12), m['green']) for x in (-0.26, 0.28) for y in (-0.19, 0.19)]
    for k in range(5, 37, 4): q = c[k]; t = c[k + 1] - c[k - 1]; a = math.atan2(t[2], t[0]); h = 0.09 + 0.09 * math.sin(PI * (k - 2) / 38); A.kit.add(prism(round_([(-h * 0.8, -0.03), (h * 0.8, -0.03), (0.0, h * 1.5)], 2), 0.07, 0.025, 2, back=True), m['orange'], A.M0 @ T(*q, ry=-a + PI) @ T(0, 0.035, rr[k] - 0.02))
    for s in (-1, 1): eye(A, -0.86, s * 0.155, 1.48, 0.042, m)
    A(tube(curve([(-1.09, -0.1, 1.36), (-0.98, -0.165, 1.33), (-0.84, -0.17, 1.36)], 4), 0.012, 6), m['black']); [A(ball(8), m['black'], -1.13, s * 0.05, 1.42, s=0.018) for s in (-1, 1)]
def toy_rings(A, m):
    A(lathe([(0, 0), (0.5, 0), (0.54, 0.05), (0.51, 0.12), (0.3, 0.15), (0, 0.15)], 32), m['blue']); A(tube([(0, 0, 0.1), (0, 0, 1.2)], 0.07, 12), m['yellow'])
    for i, c in enumerate(('red', 'orange', 'yellow', 'green', 'purple')): A(torus(round(0.37 - 0.045 * i, 3), 0.108, 28, 10), m[c], 0, 0, 0.255 + 0.192 * i)
    A(ball(16), m['red'], 0, 0, 1.25, s=0.14)
def toy_blocks(A, m):
    q = 0.44; A(rbox(q, q, q, 0.05, 2), m['red'], -0.5, 0, q / 2); A(rbox(q, q, q, 0.05, 2), m['blue'], 0.5, 0, q / 2, rz=0.12); ar = [(-0.27, 0), (-0.15, 0)] + [(0.15 * math.cos(a), 0.02 + 0.19 * math.sin(a)) for a in np.linspace(PI, 0, 9)] + [(0.15, 0), (0.27, 0), (0.27, 0.44), (-0.27, 0.44)]
    A(prism(ar, 0.42, 0.03, 2), m['green'], 0, 0.21, 0); A(rbox(1.5, q, 0.15, 0.04, 2), m['yellow'], 0, 0, q + 0.077); z = q + 0.155; A(rbox(0.4, 0.4, 0.4, 0.05, 2), m['mint'], -0.46, 0, z + 0.2); A(lathe([(0, 0), (0.17, 0), (0.19, 0.02), (0.19, 0.4), (0.17, 0.42), (0, 0.42)], 24), m['orange'], 0.02, 0, z); A(rbox(0.4, 0.4, 0.4, 0.05, 2), m['purple'], 0.5, 0, z + 0.2, rz=-0.1)
    A(prism([(-0.27, 0), (0.27, 0), (0, 0.3)], 0.4, 0.035, 2, back=True), m['blue'], -0.46, 0.2, z + 0.405); A(lathe([(0, 0), (0.24, 0), (0.24, 0.02), (0.03, 0.34), (0, 0.35)], 24), m['red'], 0.02, 0, z + 0.425); A(ball(14), m['yellow'], 0.5, 0, z + 0.55, s=0.15)
def toy_ball(K, M, m, r, c=('red', 'white', 'blue', 'white', 'yellow', 'white')): paint(K, ball(24), 13, [m[x] for x in c], lambda I, J: (I // 4) % 6, M @ T(s=r)); K.add(ball(14), m[c[0]], M @ T(0, 0, r * 0.945, s=(r * 0.27, r * 0.27, r * 0.09)))
def toy_books(A, m, x0, x1, seed, hmax=1.22, lean=True):
    r = random.Random(seed); x = x0; cs = ['red', 'navy', 'yellow', 'teal', 'coral', 'green', 'purple', 'blue', 'orange', 'pink']; r.shuffle(cs); i = 0
    while x < x1 - 0.2:
        t = r.uniform(0.13, 0.24); h = r.uniform(0.78, 1) * hmax; d = r.uniform(0.7, 0.8); c = cs[i % 10]; c2 = m['white'] if c not in ('yellow', 'pink') else m['navy']; last = lean and x + t > x1 - 0.42; ry = 0.24 if last else 0; dx = h / 2 * math.sin(ry) if last else 0
        B = lambda s, mt, a, b, e: A.kit.add(s, mt, A.M0 @ T(x + t / 2 + dx - (0.02 if last else 0), 0, h / 2 * math.cos(ry) + (t / 2 * math.sin(ry)), ry=-ry if last else 0) @ T(a, b, e)); B(rbox(round(t, 3), round(d, 3), round(h, 3), 0.03, 2, 2), m[c], 0, 0, 0); B(cbox(round(t - 0.05, 3), round(d - 0.03, 3), 0.02), m['white'], 0, 0.03, h / 2 + 0.001)
        for e, k in ((0.34, 0.06), (-0.34, 0.06)) if i % 2 else ((0.22, 0.16), (-0.36, 0.035)): B(rbox(round(t + 0.012, 3), 0.1, k, 0.012, 1), c2, 0, -d / 2 + 0.044, e * h)
        x += t + 0.012 + (0.3 if last else 0); i += 1
def bunny(A, m, c='pink'):
    A(ball(20), m['cloth_w'], 0, 0, 0, s=(0.34, 0.3, 0.31))
    for s in (-1, 1): A(ball(16), m['cloth_w'], s * 0.15, 0.02, 0.45, s=(0.095, 0.06, 0.3), ry=s * 0.18); A(ball(12), m[c], s * 0.155, -0.03, 0.45, s=(0.055, 0.035, 0.22), ry=s * 0.18); eye(A, s * 0.13, -0.275, 0.04, 0.042, m); A(ball(10), m[c], s * 0.2, -0.24, -0.07, s=(0.06, 0.02, 0.04))
    A(ball(10), m[c], 0, -0.305, -0.03, s=(0.045, 0.03, 0.032))
def teddy(A, m):
    A(ball(22), m['tan'], 0, 0, 0, s=(0.42, 0.37, 0.38)); A(ball(16), m['cloth_w'], 0, -0.28, -0.1, s=(0.19, 0.15, 0.15)); A(ball(12), m['black'], 0, -0.43, -0.04, s=(0.06, 0.04, 0.045)); A(tube(curve([(-0.07, -0.42, -0.13), (0, -0.435, -0.16), (0.07, -0.42, -0.13)], 4), 0.012, 6), m['black'])
    for s in (-1, 1): A(ball(14), m['tan'], s * 0.31, 0.02, 0.3, s=(0.15, 0.09, 0.15)); A(ball(12), m['cloth_w'], s * 0.31, -0.05, 0.3, s=(0.09, 0.05, 0.09)); eye(A, s * 0.16, -0.325, 0.08, 0.045, m)
def shelf(H, m):
    K = Kit('toy_shelf'); M0 = wm('L', -6.95, 0, 0); A = on_(K, M0); w = m['birch']; y0 = -0.63
    for s in (-1, 1): A(rbox(0.14, 1.0, 5.3, 0.045, 2), w, s * 1.68, y0, 2.65)
    for z in (0.33, 2.02, 3.64): A(rbox(3.3, 0.96, 0.12, 0.035, 1), w, 0, y0, z)
    A(rbox(3.62, 1.08, 0.15, 0.06, 2), w, 0, y0, 5.32); A(rbox(3.2, 0.86, 0.3, 0.03, 1), w, 0, y0, 0.15); A(cbox(3.3, 0.05, 5.0), m['aqua'], 0, -0.16, 2.7)
    A(rbox(1.36, 0.8, 1.02, 0.13, 3), m['cloth_r'], -0.86, -0.66, 0.91); A(rbox(1.4, 0.84, 0.13, 0.06, 2), m['cloth_w'], -0.86, -0.66, 1.4); A(prism(star(0.27, 0.5), 0.035, 0.015, 1), m['cloth_y'], -0.86, -1.05, 0.88); bunny(on_(K, M0 @ T(-0.98, -0.68, 1.5, rz=0.15, s=0.82)), m); A(rbox(0.36, 0.36, 0.36, 0.05, 2), m['blue'], -0.42, -0.66, 1.48, ry=0.5, rz=0.3)
    toy_ball(K, M0 @ T(0.86, -0.66, 0.97, rx=0.5, ry=0.35), m, 0.58); toy_books(on_(K, M0 @ T(0, -0.64, 2.08)), m, -1.58, 0.42, 4); toy_rings(on_(K, M0 @ T(1.02, -0.66, 2.08, s=0.98)), m)
    toy_robot(on_(K, M0 @ T(-0.98, -0.68, 3.70, rz=0.2, s=0.96)), m); toy_blocks(on_(K, M0 @ T(0.7, -0.66, 3.70, s=1.0)), m); toy_dino(on_(K, M0 @ T(-0.62, -0.62, 5.39, rz=PI + 0.12, s=1.0)), m); toy_rocket(on_(K, M0 @ T(1.12, -0.6, 5.39, rz=0.15, s=0.95)), m); K.make()

def left_corner(H, m):
    """between the open door and the closet: toy box, hooks with backpack and cap"""
    K = Kit('toy_box'); A = on_(K, wm('L', 3.72)); b = m['blue']; y = m['yellow']
    for yy in (-1.22, -0.2): A(rbox(2.16, 0.13, 1.16, 0.05, 2), b, 0, yy, 0.78)
    for s in (-1, 1): A(rbox(0.13, 1.1, 1.16, 0.05, 2), b, s * 1.02, -0.71, 0.78); [A(ball(14), y, s * 0.96, yy, 0.12, s=0.13) for yy in (-1.16, -0.28)]; A(rbox(0.16, 0.05, 1.18, 0.02, 1), y, s * 0.99, -1.285, 0.78); A(tube(curve([(s * 1.09, -0.95, 0.98), (s * 1.17, -0.85, 0.8), (s * 1.17, -0.57, 0.8), (s * 1.09, -0.47, 0.98)], 5), 0.035, 8), m['cloth_w'])
    A(rbox(2.24, 0.17, 0.12, 0.045, 2), y, 0, -1.22, 1.37); A(cbox(1.96, 0.95, 0.06), m['navy'], 0, -0.71, 0.92); A(rbox(2.2, 0.12, 1.1, 0.05, 2), b, 0, -0.2, 1.93, rx=-0.06); A(rbox(2.24, 0.15, 0.13, 0.05, 2), y, 0, -0.165, 2.47); A(prism(star(0.3, 0.5), 0.05, 0.02, 2), y, 0, -1.28, 0.78)
    teddy(on_(K, wm('L', 3.72) @ T(-0.42, -0.74, 1.55, rz=0.12)), m); [A(tube(curve([(-0.42 + s * 0.36, -0.85, 1.2), (-0.42 + s * 0.42, -1.12, 1.42), (-0.42 + s * 0.4, -1.3, 1.34)], 5), 0.115, 12), m['tan']) for s in (-1, 1)]; toy_ball(K, wm('L', 3.72) @ T(0.56, -0.68, 1.3, rx=0.6, ry=-0.4), m, 0.38, ('green', 'white', 'orange', 'white', 'purple', 'white')); K.make()
    K = Kit('hooks'); A = on_(K, wm('L', 3.72, 5.95)); A(rbox(2.1, 0.1, 0.34, 0.045, 2), m['cream'], 0, -0.04, 0)
    for x in (-0.6, 0.0, 0.6): A(lathe([(0, 0), (0.09, 0), (0.045, 0.05), (0.045, 0.22), (0.1, 0.26), (0.1, 0.31), (0, 0.34)], 16), m['oak'], x, -0.08, 0.02, rx=PI / 2 - 0.25)
    B = on_(K, wm('L', 3.72, 5.95) @ T(-0.5, -0.42, -1.2, rz=0.08)); c, p, n = m['cloth_r'], m['cloth_y'], m['cloth_n']                 # backpack
    B(rbox(1.18, 0.6, 1.55, 0.27, 4), c, 0, 0, 0); B(rbox(0.9, 0.3, 0.7, 0.13, 3), p, 0, -0.32, -0.3); B(rbox(0.94, 0.12, 0.24, 0.055, 2), p, 0, -0.44, -0.02); B(tube([(x, -0.30 + 0.05 * abs(x) ** 2, 0.42 - 0.75 * abs(x) ** 3) for x in np.linspace(-0.56, 0.56, 17)], 0.022, 6), n); B(rbox(0.05, 0.03, 0.16, 0.012, 1), m['yellow'], 0.3, -0.325, 0.32)
    B(tube(curve([(-0.16, 0.05, 0.74), (-0.12, 0.05, 1.05), (0, 0.05, 1.18), (0.12, 0.05, 1.05), (0.16, 0.05, 0.74)], 5), 0.04, 8), n); B(prism(star(0.15, 0.5), 0.03, 0.012, 1), c, 0, -0.47, -0.36); [B(rbox(0.18, 0.4, 0.62, 0.08, 2), n, s * 0.6, -0.02, -0.35) for s in (-1, 1)]; [B(tube(curve([(s * 0.36, 0.24, 0.66), (s * 0.62, 0.12, 0.2), (s * 0.66, 0.14, -0.4), (s * 0.4, 0.26, -0.74)], 5), 0.06, 8, flat_=0.4), n) for s in (-1, 1)]
    C = on_(K, wm('L', 3.72, 5.95) @ T(0.6, -0.36, -0.24, rx=PI / 2 - 0.35)); C(lathe([(0.42, 0), (0.42, 0.06), (0.38, 0.22), (0.27, 0.35), (0.12, 0.41), (0, 0.42)], 28), m['cloth_n']); C(ball(8), m['cloth_y'], 0, 0, 0.42, s=(0.05, 0.05, 0.03)); C(prism(round_([(0.4 * math.cos(a), 0.4 * math.sin(a) * 1.55) for a in np.linspace(PI, 2 * PI, 14)] + [(0.3, 0.0), (-0.3, 0.0)], 1), 0.05, 0.02, 2, back=True), m['cloth_y'], 0, 0, 0.0, rx=-PI / 2); K.make()

# ======================================================================= pictures on the walls, bunting, clock, switch
def decor(H, m):
    K = Kit('posters')
    for x, z, w, h, p, a, c in ((-0.15, 7.02, 1.95, 2.6, 'planet', 0.025, 'red'), (2.05, 7.38, 1.75, 2.19, 'cat', -0.03, 'blue'), (4.25, 7.02, 1.95, 2.6, 'rocket', 0.02, 'yellow')):
        M = wm('B', x, z) @ T(ry=a); K.add(card(w, h, 0.07), m[p], M); [K.add(lathe([(0, 0), (0.05, 0.0), (0.04, 0.05), (0.065, 0.09), (0.05, 0.12), (0, 0.13)], 12), m[c], M @ T(s * (w / 2 - 0.1), -0.03, h / 2 - 0.1, rx=PI / 2)) for s in (-1, 1)]
    pictureframe(K, wm('L', -6.95, 8.55), 1.85, 1.38, m['oak'], m['kid']); K.make()
    K = Kit('bunting'); hk = [(-2.35, 9.33), (2.75, 9.36), (7.85, 9.33)]; cs = ['coral', 'yellow', 'mint', 'white', 'orange']; j = 0
    for (x0, z0), (x1, z1) in zip(hk, hk[1:]):
        t = np.linspace(0, 1, 33); X = x0 + (x1 - x0) * t; Z = z0 + (z1 - z0) * t - 0.55 * 4 * t * (1 - t); K.add(tube(np.stack([X, 0 * X + 6.88, Z], 1), 0.02, 6), m['cloth_w'])
        for i in range(9): u = (i + 0.5) / 9; k = u * 32; x = np.interp(k, range(33), X); z = np.interp(k, range(33), Z); sl = math.atan2(-0.55 * 4 * (1 - 2 * u), x1 - x0); K.add(prism(round_([(-0.2, 0.0), (0.2, 0.0), (0.0, -0.46)], 1, 0.1), 0.022, 0.008, 1), m[cs[j % 5]], T(x, 6.875 - 0.02 * (j % 2), z, rx=0.06 + 0.05 * (j % 3), ry=-sl)); j += 1
    [K.add(ball(10), m['brass'], T(x, 6.9, z, s=0.055)) for x, z in hk]; K.make()
    K = Kit('wall_clock'); M = wm('L', -2.55, 8.88); K.add(lathe([(0, 0), (0.52, 0), (0.57, 0.04), (0.57, 0.11), (0.52, 0.16), (0.46, 0.15), (0.45, 0.07), (0, 0.07)], 40), m['red'], M @ T(0, 0, 0, rx=PI / 2)); K.add(card(0.89, 0.89, d=0.0), m['face1'], M @ T(0, -0.076, 0))
    M = wm('L', -4.95, 4.0); K.add(rbox(0.26, 0.05, 0.4, 0.03, 2), m['white'], M @ T(0, -0.02, 0)); K.add(rbox(0.1, 0.06, 0.18, 0.02, 1), m['cream'], M @ T(0, -0.045, 0, rx=0.15)); K.make()

# ======================================================================= desk corner (right wall), front wall, small things on the floor
def desk(H, m):
    M0 = wm('R', -5.45); K = Kit('desk'); A = on_(K, M0); b, w = m['birch'], m['white']; A(rbox(4.1, 1.95, 0.16, 0.07, 3), b, 0, -1.12, 2.92); A(rbox(3.7, 1.6, 0.44, 0.05, 1), w, 0, -1.1, 2.62); [A(rbox(1.7, 0.06, 0.32, 0.03, 2), b, x, -1.92, 2.62) for x in (-0.9, 0.9)]; [A(ball(12), m['red'], x, -1.99, 2.62, s=0.075) for x in (-0.9, 0.9)]
    [A(lathe([(0, 0), (0.07, 0), (0.09, 0.4), (0.14, 2.0), (0.14, 2.5)], 16), b, x, y) for x in (-1.72, 1.72) for y in (-0.42, -1.78)]
    L = on_(K, M0 @ T(-1.35, -0.6, 3.0, rz=0.5)); L(lathe([(0, 0), (0.33, 0), (0.33, 0.05), (0.25, 0.1), (0.06, 0.12), (0, 0.12)], 28), m['red']); L(tube([(0, 0, 0.1), (0, 0.28, 0.95)], 0.035, 8), m['steel']); L(ball(12), m['red'], 0, 0.28, 0.95, s=0.075); L(tube([(0, 0.28, 0.95), (0, -0.35, 1.55)], 0.035, 8), m['steel']); L(ball(12), m['red'], 0, -0.35, 1.55, s=0.075)  # desk lamp, off
    L(lathe([(0.36, 0), (0.33, 0.1), (0.2, 0.32), (0.1, 0.42), (0.08, 0.5), (0, 0.52)], 28), m['red'], 0, -0.62, 1.14, rx=-0.45); L(lathe([(0, 0.1), (0.31, 0.02), (0.355, 0.0)], 28), m['white'], 0, -0.62, 1.14, rx=-0.45)
    P = on_(K, M0 @ T(1.35, -0.55, 3.0)); P(lathe([(0, 0), (0.17, 0), (0.19, 0.03), (0.2, 0.4), (0.18, 0.4), (0.17, 0.08), (0, 0.08)], 24), m['mint']); r = random.Random(4)
    for i, c in enumerate(('red', 'yellow', 'blue', 'green', 'orange', 'purple')): a = i * 1.05; h = r.uniform(0.62, 0.8); Q = T(0.07 * math.cos(a), 0.07 * math.sin(a), 0.08, rx=-0.2 * math.sin(a), ry=0.2 * math.cos(a)); K.add(tube([(0, 0, 0), (0, 0, h)], 0.03, 6, cap=False), m[c], P.M0 @ Q); K.add(lathe([(0.03, 0), (0.01, 0.07), (0, 0.09)], 6), m['birch'], P.M0 @ Q @ T(0, 0, h))
    A(rbox(1.05, 0.75, 0.03, 0.012, 1), w, 0.1, -1.25, 3.015, rz=0.12); A(card(0.98, 0.7, d=0), m['kid'], 0.1, -1.25, 3.034, rx=-PI / 2, rz=0.12); [A(tube([(x, y, 3.03), (x + 0.2 * math.cos(a), y + 0.2 * math.sin(a), 3.03)], 0.028, 6), m[c]) for x, y, a, c in ((0.85, -1.4, 0.4, 'red'), (0.8, -1.2, 1.3, 'blue'), (-0.65, -1.5, 2.2, 'green'))]
    for i, (c, a) in enumerate((('teal', 0.1), ('coral', -0.15), ('navy', 0.2))): A(rbox(0.95, 0.7, 0.13, 0.03, 2), m[c], -0.45, -0.5, 3.07 + i * 0.135, rz=a)
    B = on_(K, wm('R', -5.45, 5.55)); B(rbox(2.7, 0.05, 1.75, 0.01, 1), m['tan'], 0, -0.03, 0); [B(rbox(0.13, 0.12, 1.98, 0.045, 2), b, s * 1.38, -0.06, 0) for s in (-1, 1)]; [B(rbox(2.8, 0.12, 0.13, 0.045, 2), b, 0, -0.06, s * 0.92) for s in (-1, 1)]   # pin board
    for x, z, h, p, a, asp, c in ((-0.85, 0.05, 0.95, 'whale', 0.06, 1.0, 'red'), (0.12, 0.15, 1.15, 'cat', -0.05, 0.8, 'yellow'), (0.92, -0.12, 0.95, 'planet', 0.07, 0.75, 'blue')): Q = T(x, -0.05, z, ry=a); B.kit.add(card(h * asp, h), m[p], B.M0 @ Q); B.kit.add(ball(10), m[c], B.M0 @ Q @ T(0, -0.04, h / 2 - 0.07, s=0.045))
    K.make(); K = Kit('chair'); A = on_(K, wm('R', -5.3, 0, 2.85) @ T(rz=0.22)); A(rbox(1.5, 1.45, 0.15, 0.065, 3), m['teal'], 0, 0, 1.72)
    for x in (-0.6, 0.6): A(lathe([(0, 0), (0.06, 0), (0.085, 0.8), (0.09, 1.66)], 14), b, x, 0.55, 0); A(tube([(x, -0.6, 0.05), (x, -0.62, 1.7), (x, -0.74, 3.35)], 0.085, 12), b); A(tube([(x, 0.55, 0.6), (x, -0.6, 0.6)], 0.045, 8), b)
    A(rbox(1.42, 0.12, 0.5, 0.055, 3), m['teal'], 0, -0.73, 3.1, rx=0.07); A(rbox(1.3, 0.1, 0.26, 0.045, 2), m['teal'], 0, -0.68, 2.45, rx=0.07); H['chair'] = K.make()
    K = Kit('planet_mobile'); M = T(5.7, -4.6, 0); K.add(tube([(0, 0, 10.5), (0, 0, 9.4)], 0.012, 5), m['cloth_w'], M); [K.add(tube([(-0.95 * math.cos(a), -0.95 * math.sin(a), 9.4), (0.95 * math.cos(a), 0.95 * math.sin(a), 9.4)], 0.03, 8), m['birch'], M) for a in (0.3, 0.3 + PI / 2)]; K.add(ball(18), m['yellow'], M @ T(0, 0, 8.6, s=0.3)); K.add(tube([(0, 0, 9.4), (0, 0, 8.8)], 0.01, 5), m['cloth_w'], M)
    for i, (c, r_, l) in enumerate((('blue', 0.18, 0.9), ('coral', 0.22, 1.3), ('mint', 0.16, 0.7), ('purple', 0.2, 1.1))): a = 0.3 + i * PI / 2; x, y = 0.93 * math.cos(a), 0.93 * math.sin(a); K.add(tube([(x, y, 9.4), (x, y, 9.4 - l)], 0.01, 5), m['cloth_w'], M); K.add(ball(16), m[c], M @ T(x, y, 9.4 - l - r_ * 0.9, s=r_)); i == 1 and K.add(torus(0.34, 0.035, 28, 6), m['white'], M @ T(x, y, 9.4 - l - r_ * 0.9, rx=0.4, s=(1, 1, 0.4)))
    K.make()

def front(H, m):
    """things on the front wall; they are hidden together with it"""
    K = Kit('dresser'); A = on_(K, wm('F', -3.1)); w, k = m['aqua'], m['birch']; A(rbox(3.3, 1.12, 0.15, 0.06, 2), k, 0, -0.68, 3.22); A(rbox(3.1, 1.0, 2.75, 0.07, 1), w, 0, -0.65, 1.78); [A(lathe([(0, 0), (0.08, 0), (0.13, 0.42), (0, 0.44)], 14), k, x, y, 0) for x in (-1.38, 1.38) for y in (-0.3, -1.0)]
    for z in (0.87, 1.72, 2.57):
        for x in (-0.76, 0.76): A(rbox(1.42, 0.08, 0.72, 0.035, 2), w, x, -1.16, z); A(ball(12), k, x, -1.26, z, s=0.09)
    G = on_(K, wm('F', -3.1) @ T(0.85, -0.65, 3.3)); G(lathe([(0, 0), (0.3, 0), (0.28, 0.07), (0.06, 0.12), (0.05, 0.3), (0, 0.3)], 24), k); G(ball(24, (1, 1)), m['globe'], 0, 0, 0.82, s=0.48, rx=0.35); G(tube([(0.55 * math.sin(a), 0, 0.82 - 0.55 * math.cos(a)) for a in np.linspace(-0.2, PI + 0.1, 24)], 0.028, 8), m['brass'], rz=0.5)
    P = on_(K, wm('F', -3.1) @ T(-0.9, -0.6, 3.3)); P(lathe([(0, 0), (0.22, 0), (0.3, 0.38), (0.33, 0.4), (0.33, 0.48), (0.28, 0.48), (0.26, 0.4), (0, 0.4)], 24), m['orange']); r = random.Random(9)
    for i in range(10): P(leaf_blade(r.uniform(0.7, 1.05), 0.14), m['leaf'], 0, 0, 0.36, rx=r.uniform(0.15, 0.7), rz=i * 2.4)
    H['front'].append(K.make()); K = Kit('front_pictures'); pictureframe(K, wm('F', -3.1, 6.55), 1.9, 1.9, m['white'], m['whale'])
    for x, k in ((2.2, 0.45), (4.0, 0.0), (5.8, -0.45)):                                                 # moon phases cut from wood
        a = np.linspace(-PI / 2, PI / 2, 20); out = [(0.6 * math.cos(t), 0.6 * math.sin(t)) for t in a] + [(-0.6 * (1 if k == 0 else -0.35) * math.cos(t), 0.6 * math.sin(t)) for t in a[::-1][1:-1]]; K.add(prism([(p[0] * (1 if k >= 0 else -1), p[1]) for p in out], 0.09, 0.035, 2), m['cloth_y'] if k == 0 else m['cream'], wm('F', x, 6.6))
    H['front'].append(K.make())

def shoe(K, M, m, c, c2):
    A = on_(K, M); A(prism(round_([(0.2, 0.48), (0.24, 0.2), (0.2, -0.05), (0.27, -0.32), (0.2, -0.56), (0, -0.65), (-0.22, -0.56), (-0.27, -0.3), (-0.2, -0.05), (-0.24, 0.2), (-0.19, 0.48), (0, 0.55)], 2), 0.14, 0.04, 2, back=True), m['white'], rx=-PI / 2); a = np.arange(20) / 20 * 2 * PI; s = np.sin(a); rows = []
    for y, hw, h in ((0.515, 0.03, 0.2), (0.5, 0.12, 0.3), (0.44, 0.17, 0.43), (0.3, 0.195, 0.5), (0.12, 0.2, 0.5), (-0.04, 0.2, 0.43), (-0.2, 0.22, 0.33), (-0.36, 0.235, 0.27), (-0.5, 0.2, 0.21), (-0.59, 0.11, 0.13), (-0.615, 0.02, 0.05)): rows.append(np.stack([hw * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** 0.8, np.full(20, y), 0.12 + h * np.where(s > 0, s, 0.12 * s)], -1))
    A(grid(np.stack(rows, 1), True), m[c]); A(ball(16), m['black'], 0, 0.25, 0.615, s=(0.135, 0.19, 0.035)); A(torus(1, 0.2, 24, 8), m[c2], 0, 0.25, 0.6, s=(0.15, 0.205, 0.17)); A(ball(16), m['white'], 0, -0.44, 0.16, s=(0.235, 0.195, 0.17)); A(rbox(0.2, 0.05, 0.3, 0.02, 2), m[c2], 0, 0.02, 0.62, rx=-0.5)
    for y, z in ((-0.03, 0.555), (-0.12, 0.505), (-0.21, 0.445)): A(tube(curve([(-0.14, y, z - 0.07), (0, y - 0.01, z + 0.015), (0.14, y, z - 0.07)], 4), 0.022, 6), m['white'])
def floor_things(H, m):
    K = Kit('floor_things'); shoe(K, T(4.35, -2.75, 0, rz=0.35), m, 'cloth_r', 'cloth_n'); shoe(K, T(5.15, -2.6, 0.235, rz=-0.9, ry=PI / 2), m, 'cloth_r', 'cloth_n')
    p = curve([(0, 0, 0.1), (0, -0.4, 0.1), (0.04, -0.75, 0.105), (0.25, -0.98, 0.1), (0.6, -1.02, 0.09)], 6); r = np.interp(np.linspace(0, 4, 25), range(5), [0.175, 0.165, 0.17, 0.17, 0.12]); S = tube(p, r, 14, flat_=0.55); paint(K, S, 31, [m['cloth_w'], m['cloth_r'], m['cloth_n']], lambda I, J: np.where((J < 6) | (J > 25), 1, np.where((J // 3) % 2 == 0, 0, 2)), T(3.0, -2.35, 0, rz=0.5))
    Q = T(0.55, -2.75, 0.0, rz=-0.25); x = np.linspace(0, 1, 9)                                          # open picture book
    for s, pic in ((-1, 'whale'), (1, 'rocket')): z = 0.05 + 0.11 * np.sin(np.clip(x * 1.05, 0, 1) * PI) ** 0.8 * (1 - 0.5 * x); P = np.stack([np.stack([s * x * 0.62, np.full(9, y), z], -1) for y in (-0.42, 0.42)], 1); P = P if s > 0 else P[::-1]; K.add(grid(P), m[pic], Q); K.add(rbox(0.66, 0.9, 0.05, 0.02, 1), m['teal'], Q @ T(s * 0.33, 0, 0.025))
    K.make()

# ======================================================================= light, sky, build
def aim(o, to): o.rotation_euler = (Vector(to) - o.location).to_track_quat('-Z', 'Y').to_euler(); return o
def lights(H):
    H['moon'] = aim(light('SPOT', (18.5, 0.7, 11.6), 17000, (0.40, 0.60, 1.0), 0.35, name='bd_moon'), (1.6, 3.2, 2.7)); H['moon'].data.spot_size = rad(36); H['moon'].data.spot_blend = 0.1      # shines through the window onto the bed
    H['fill'] = aim(light('AREA', (4.2, -7.5, 9.3), 1700, (0.50, 0.68, 1.0), 2.4, name='bd_fill'), (-3.2, 1.8, 1.5))                                                                             # soft cool light so the left side stays readable
    H['lamp'] = light('POINT', (6.75, 5.85, 4.16), 850, (1.0, 0.60, 0.27), 0.16, name='bd_lamp')
    g = H['glow'] = light('AREA', (2.0, 6.18, 5.75), 130, (1.0, 0.66, 0.30), 6.4, name='bd_glow'); g.data.shape = 'RECTANGLE'; g.data.size_y = 0.25; g.rotation_euler = (rad(108), 0, 0)      # string lights: warm shine on the wall above the headboard
    H['hall'] = light('POINT', (-10.5, -2.9, 8.3), 1500, (1.0, 0.66, 0.33), 0.35, name='bd_hall')
    for k in ('moon', 'fill', 'lamp', 'glow', 'hall'): H[k].visible_camera = False
def sky():
    W = D.worlds.new('bd_night'); bpy.context.scene.world = W; W.use_nodes = True; nt = W.node_tree; bg = next(n for n in nt.nodes if n.type == 'BACKGROUND'); e = nt.nodes.new('ShaderNodeTexEnvironment'); e.image = bim('night_sky', t_night()); nt.links.new(e.outputs['Color'], bg.inputs['Color'])
    lp = nt.nodes.new('ShaderNodeLightPath'); k = nt.nodes.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; k.inputs[1].default_value = 1.25; nt.links.new(lp.outputs['Is Camera Ray'], k.inputs[0]); nt.links.new(k.outputs[0], bg.inputs['Strength'])      # only a picture: gives no light
    try: W.cycles.sampling_method = 'NONE'
    except Exception: pass

def build():
    global RND; RND = np.random.default_rng(29); H = dict(front=[], ceiling=[], prints=[], strings=[], pillows=[]); old = set(D.materials); m = materials()
    for f in (shell, doors, window, hall, bed, nightstand, rug, prints, shelf, left_corner, decor, desk, front, floor_things): f(H, m)
    lights(H); sky(); H['mats'] = m
    for x in set(D.materials) - old: x.cycles.emission_sampling = 'NONE'
    bpy.context.view_layer.update(); return H
