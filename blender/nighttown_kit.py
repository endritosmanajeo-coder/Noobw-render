# nighttown_kit.py - 23 Dec 2026: the workbench of nighttown.py. Many small shapes -> one mesh, fast (numpy), with one colour per piece.
#   K = Kit('name'); K.add(shape, mat, M, tint=(1, .9, .8)); K.many(shape, mat, Ms, tints); o = K.make()
#   shape = S(V, N, U, [faces]) (points, normals, uv, all per point); bx(), cyl() ... make shapes, sh() turns the shapes of bedroom.py into this form.
#   'tint' (a colour per point) is multiplied into every material, so each stone, tile and beam looks a little different without extra textures.
#   Nodes('name') builds materials with very few steps, because every step costs render time.
import math, random
from functools import lru_cache
import numpy as np
import bpy
from mathutils import Matrix, Vector, Euler
from bedroom import T, lathe, ball, tube, curve, torus, prism, grid, merge
from studio import lin, light, empty

D = bpy.data; PI = math.pi; rad = math.radians


# ---------------------------------------------------------------- shapes
class S:
    """points V, normals N, uv U (all per point) and faces F = list of arrays (m, corners)"""
    __slots__ = ('V', 'N', 'U', 'F')
    def __init__(s, V, N, U, F):
        s.V, s.N, s.U = np.asarray(V, np.float32), np.asarray(N, np.float32), np.asarray(U, np.float32); s.F = [np.asarray(f, np.int32) for f in F if len(f)]
    def moved(s, M):
        A = np.array(M, np.float32); Q = A[:3, :3]; NM = np.linalg.inv(Q); n = s.N @ NM; n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        F = [f[:, ::-1] for f in s.F] if np.linalg.det(Q) < 0 else s.F
        return S(s.V @ Q.T + A[:3, 3], n, s.U, F)


_SH = {}
def sh(shape, key=None):
    """a shape of bedroom.py (normals per corner) -> S (normals per point); hard edges get their own points"""
    k = key or id(shape)
    if k in _SH and _SH[k][0] is shape: return _SH[k][1]
    V, blocks = shape; vi, nn, uu, sizes = [], [], [], []
    for F, U, N in blocks: vi.append(F.ravel()); nn.append(np.asarray(N).reshape(-1, 3)); uu.append(np.asarray(U).reshape(-1, 2)); sizes.append(F.shape)
    vi, nn, uu = np.concatenate(vi), np.concatenate(nn), np.concatenate(uu)
    rows = np.column_stack([vi, np.round(nn * 300).astype(np.int64), np.round(uu * 3000).astype(np.int64)]); _, first, inv = np.unique(rows, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); F, a = [], 0
    for m, c in sizes: F.append(inv[a:a + m * c].reshape(m, c)); a += m * c
    r = S(np.asarray(V)[vi[first]], nn[first], uu[first], F); _SH[k] = (shape, r); return r


def join(shapes):
    n = 0; V, N, U, F = [], [], [], []
    for q in shapes: V.append(q.V); N.append(q.N); U.append(q.U); F += [f + n for f in q.F]; n += len(q.V)
    return S(np.concatenate(V), np.concatenate(N), np.concatenate(U), F)


@lru_cache(None)
def bx(sx, sy, sz, b=.05, back=True):
    """box with one cut edge (26 faces, looks round because the normals flow over it); uv in units, u along the longest side"""
    h = np.array([sx, sy, sz], float) / 2; b = min(b, h.min() * .98); L = int(np.argmax(h)); V, N, U, I = [], [], [], {}
    for ax in range(3):
        for sg in (-1, 1):
            p, q = (ax + 1) % 3, (ax + 2) % 3
            for a in (-1, 1):
                for c in (-1, 1):
                    v = np.zeros(3); v[ax] = sg * h[ax]; v[p] = a * (h[p] - b); v[q] = c * (h[q] - b); n = np.zeros(3); n[ax] = sg
                    s_ = [0, 0, 0]; s_[ax], s_[p], s_[q] = sg, a, c; I[(ax, tuple(s_))] = len(V); V.append(v); N.append(n); e = [p, q] if L == p else [q, p] if L == q else ([0, 2] if ax == 1 else [0, 1] if ax == 2 else [1, 2]); U.append((v[e[0]], v[e[1]]))
    V, N, U = np.array(V), np.array(N), np.array(U); F4, F3 = [], []
    def face(ids, n):
        P = V[ids]; k = np.cross(P[1] - P[0], P[2] - P[0]); return ids if k @ n > 0 else ids[::-1]
    for ax in range(3):
        for sg in (-1, 1):
            if not back and ax == 1 and sg == 1: continue
            p, q = (ax + 1) % 3, (ax + 2) % 3; ids = []
            for a, c in ((-1, -1), (1, -1), (1, 1), (-1, 1)): s_ = [0, 0, 0]; s_[ax], s_[p], s_[q] = sg, a, c; ids.append(I[(ax, tuple(s_))])
            n = np.zeros(3); n[ax] = sg; F4.append(face(ids, n))
    for ax in range(3):                                                            # edges run along ax
        p, q = (ax + 1) % 3, (ax + 2) % 3
        for a in (-1, 1):
            for c in (-1, 1):
                if not back and ((p == 1 and a == 1) or (q == 1 and c == 1)): continue
                g = lambda who, e: I[(who, tuple({ax: e, p: a, q: c}[i] for i in range(3)))]
                n = np.zeros(3); n[p], n[q] = a, c; F4.append(face([g(p, -1), g(p, 1), g(q, 1), g(q, -1)], n))
    for a in (-1, 1):
        for c in (-1, 1):
            for e in (-1, 1):
                if not back and c == 1: continue
                n = np.array([a, c, e], float); F3.append(face([I[(i, (a, c, e))] for i in range(3)], n))
    return S(V, N, U, [np.array(F4), np.array(F3)])


@lru_cache(None)
def cyl(r0, r1, h, seg=8, cap=True):
    """round bar along z from 0 to h"""
    a = np.arange(seg + 1) / seg * 2 * PI; c, s_ = np.cos(a), np.sin(a); k = (r0 - r1) / max(h, 1e-6); V = np.concatenate([np.stack([r0 * c, r0 * s_, 0 * a], 1), np.stack([r1 * c, r1 * s_, 0 * a + h], 1)]); N = np.tile(np.stack([c, s_, 0 * a + k], 1), (2, 1)); N /= np.linalg.norm(N, axis=1, keepdims=True); U = np.concatenate([np.stack([a * r0, 0 * a], 1), np.stack([a * r0, 0 * a + h], 1)]); U = U[:, ::-1]; i = np.arange(seg); F = [np.stack([i, i + 1, i + seg + 2, i + seg + 1], 1)]
    if cap:
        n = len(V); t = np.stack([r1 * c[:-1], r1 * s_[:-1], 0 * c[:-1] + h], 1); V = np.concatenate([V, t]); N = np.concatenate([N, np.tile([0, 0, 1.], (seg, 1))]); U = np.concatenate([U, t[:, :2]]); F.append(np.arange(n, n + seg)[None])
    return S(V, N, U, F)


def bar(p, q, r, seg=6, r1=None):
    """(shape, matrix) of a straight round bar from p to q"""
    p, q = Vector(p), Vector(q); d = q - p; return cyl(round(r, 4), round(r1 if r1 is not None else r, 4), 1.0, seg), Matrix.Translation(p) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Diagonal((1, 1, d.length, 1))


def quad(P, U, n=None):
    """one flat face P0..Pn with uv; n = the side it looks to (turns the face round if needed)"""
    P, U = np.array(P, float), np.array(U, float); k = np.cross(P[1] - P[0], P[2] - P[0]); k = k if np.linalg.norm(k) > 1e-9 else np.cross(P[2] - P[0], P[3] - P[0])
    if n is not None and k @ np.array(n, float) < 0: P, U, k = P[::-1], U[::-1], -k
    k /= np.linalg.norm(k); return S(P, np.tile(k, (len(P), 1)), U, [np.arange(len(P))[None]])


def quads(P, U, n):
    """many flat faces at once: P (m, 4, 3), U (m, 4, 2), all look to n"""
    P, U = np.asarray(P, np.float32), np.asarray(U, np.float32); m = len(P); k = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); bad = np.linalg.norm(k, axis=1) < 1e-9; k[bad] = np.cross(P[bad][:, 2] - P[bad][:, 0], P[bad][:, 3] - P[bad][:, 0]); f = k @ np.asarray(n, np.float32) < 0; P = np.where(f[:, None, None], P[:, ::-1], P); U = np.where(f[:, None, None], U[:, ::-1], U)
    N = np.asarray(n, np.float32); N = N / np.linalg.norm(N); return S(P.reshape(-1, 3), np.tile(N, (4 * m, 1)), U.reshape(-1, 2), [np.arange(4 * m).reshape(m, 4)])


def net(P, U=None, N=None, wrap=False):
    """surface through points P[u][v]; outside = (u direction) x (v direction)"""
    P = np.asarray(P, np.float32); nu, nv = P.shape[:2]
    if N is None:
        du = np.gradient(P, axis=0) if not wrap else np.roll(P, -1, 0) - np.roll(P, 1, 0); dv = np.gradient(P, axis=1); N = np.cross(du, dv); N /= np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-9)
    if U is None: a, b = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing='ij'); U = np.stack([a, b], -1)
    I = np.arange(nu * nv).reshape(nu, nv); J = np.roll(I, -1, 0) if wrap else I[1:]; I0 = I if wrap else I[:-1]; F = np.stack([I0[:, :-1], J[:, :-1], J[:, 1:], I0[:, 1:]], -1).reshape(-1, 4)
    return S(P.reshape(-1, 3), np.asarray(N).reshape(-1, 3), np.asarray(U).reshape(-1, 2), [F])


# ---------------------------------------------------------------- matrices in bulk
def Ms(P, rz=0.0, rx=0.0, ry=0.0, s=1.0):
    """n matrices from positions, angles (numbers or arrays) and sizes (number, (n,) or (n, 3)); turn order: x, then y, then z"""
    P = np.asarray(P, np.float32).reshape(-1, 3); n = len(P); f = lambda a: np.broadcast_to(np.asarray(a, np.float32), (n,)); rz, rx, ry = f(rz), f(rx), f(ry); cz, sz, cx, sx, cy, sy = np.cos(rz), np.sin(rz), np.cos(rx), np.sin(rx), np.cos(ry), np.sin(ry)
    M = np.zeros((n, 4, 4), np.float32); M[:, 0, 0] = cz * cy; M[:, 0, 1] = cz * sy * sx - sz * cx; M[:, 0, 2] = cz * sy * cx + sz * sx; M[:, 1, 0] = sz * cy; M[:, 1, 1] = sz * sy * sx + cz * cx; M[:, 1, 2] = sz * sy * cx - cz * sx; M[:, 2, 0] = -sy; M[:, 2, 1] = cy * sx; M[:, 2, 2] = cy * cx; M[:, :3, 3] = P; M[:, 3, 3] = 1
    s = np.asarray(s, np.float32); s = s[:, None] if s.ndim == 1 and len(s) == n and n != 3 else s; M[:, :3, :3] *= np.broadcast_to(s, (n, 3))[:, None, :]; return M


# ---------------------------------------------------------------- many shapes -> one object
class Kit:
    def __init__(s, name, warp=None): s.name, s.V, s.N, s.U, s.C, s.F, s.mi, s.mats, s.nv, s.warp = 'nt_' + name, [], [], [], [], {}, {}, [], 0, warp
    def _mi(s, m):
        if m not in s.mats: s.mats.append(m)
        return s.mats.index(m)
    def raw(s, V, N, U, F, m, C):
        i = s._mi(m); s.V.append(V); s.N.append(N); s.U.append(U); s.C.append(C)
        for f in F:
            if len(f): k = f.shape[1]; s.F.setdefault(k, []).append(f + s.nv); s.mi.setdefault(k, []).append(np.full(len(f), i, np.int32))
        s.nv += len(V)
    def add(s, shape, m, M=None, tint=(1, 1, 1), uv=None):
        q = shape if isinstance(shape, S) else sh(shape)
        if M is not None: q = q.moved(M)
        U = q.U if uv is None else q.U * np.asarray(uv[:2], np.float32) + np.asarray(uv[2:], np.float32)
        t = np.asarray(tint, np.float32); s.raw(q.V, q.N, U, q.F, m, np.broadcast_to(t, (len(q.V), 3))); return s
    def many(s, shape, m, M, tints=None, uvoff=None):
        """the same shape n times: M (n, 4, 4), tints (n, 3) or (n, points, 3), uvoff (n, 2)"""
        q = shape if isinstance(shape, S) else sh(shape); M = np.asarray(M, np.float32); n, k = len(M), len(q.V)
        if n == 0: return s
        R = M[:, :3, :3]; V = np.einsum('nij,kj->nki', R, q.V) + M[:, None, :3, 3]; NM = np.linalg.inv(R); N = np.einsum('nji,kj->nki', NM, q.N); N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9)
        U = np.broadcast_to(q.U, (n, k, 2)) if uvoff is None else q.U[None] + np.asarray(uvoff, np.float32)[:, None]; C = np.ones((n, k, 3), np.float32) if tints is None else np.broadcast_to(np.asarray(tints, np.float32).reshape(n, -1, 3), (n, k, 3))
        o = (np.arange(n) * k)[:, None, None]; F = [(f[None] + o).reshape(-1, f.shape[1]) for f in q.F]; s.raw(V.reshape(-1, 3), N.reshape(-1, 3), U.reshape(-1, 2), F, m, C.reshape(-1, 3)); return s
    def arrays(s):
        V = np.concatenate(s.V).astype(np.float32)
        return (s.warp(V) if s.warp else V), np.concatenate(s.N).astype(np.float32), np.concatenate(s.U).astype(np.float32), np.concatenate(s.C).astype(np.float32)
    def mesh(s):
        V, N, U, C = s.arrays(); me = D.meshes.new(s.name); ks = sorted(s.F); F = [np.concatenate(s.F[k]) for k in ks]; mi = np.concatenate([q for k in ks for q in s.mi[k]]); lo = np.concatenate([f.ravel() for f in F]).astype(np.int32); cnt = np.concatenate([np.full(len(f), k, np.int64) for f, k in zip(F, ks)]); st = (np.cumsum(cnt) - cnt).astype(np.int32)
        me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(len(lo)); me.loops.foreach_set('vertex_index', lo); me.polygons.add(len(cnt)); me.polygons.foreach_set('loop_start', st); me.polygons.foreach_set('material_index', mi); me.polygons.foreach_set('use_smooth', np.ones(len(cnt), bool))
        me.uv_layers.new(name='UVMap').data.foreach_set('uv', U[lo].ravel()); me.attributes.new('tint', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', C.ravel())
        for m in s.mats: me.materials.append(m)
        me.update(calc_edges=True); me.attributes.new('custom_normal', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', N.ravel()); me.update(); return me
    def make(s, parent=None, M=None, col=None): return put(s.name, s.mesh(), parent, M, col)
    def tris(s): return sum((k - 2) * len(f) for k, q in s.F.items() for f in q)


class at:
    """A = at(K, M0); A(shape, mat, x, y, z, rx=, ry=, rz=, s=, tint=)"""
    def __init__(s, K, M0=None, tint=(1, 1, 1)): s.K, s.M0, s.t = K, M0 if M0 is not None else Matrix(), tint
    def __call__(self, shape, mat_, *a, tint=None, uv=None, **k): return self.K.add(shape, mat_, self.M0 @ T(*a, **k), self.t if tint is None else tint, uv)
    def bar(s, p, q, r, m, seg=6, r1=None, tint=None): b, M = bar(p, q, r, seg, r1); return s.K.add(b, m, s.M0 @ M, s.t if tint is None else tint)
    def tube(s, pts, r, m, seg=6, n=0, tint=None, cap=True): return s.K.add(tube(curve(pts, n) if n else np.array(pts, float), r, seg, cap), m, s.M0, s.t if tint is None else tint)
    def to(self, *a, **k): return at(self.K, self.M0 @ T(*a, **k), self.t)


def put(name, me, parent=None, M=None, col=None):
    o = D.objects.new(name, me); (col or bpy.context.scene.collection).objects.link(o)
    if parent is not None: o.parent = parent
    if M is not None: o.matrix_local = Matrix(M) if not isinstance(M, Matrix) else M
    return o


# ---------------------------------------------------------------- pictures and materials
def image(name, a, data=False):
    """numpy picture (h, w), (h, w, 3) or (h, w, 4), uint8, top row first -> Blender image"""
    if a.ndim == 2: a = np.repeat(a[..., None], 3, 2)
    if a.shape[2] == 3: a = np.concatenate([a, np.full((*a.shape[:2], 1), 255, np.uint8)], 2)
    im = D.images.new(name, a.shape[1], a.shape[0], alpha=True); im.alpha_mode = 'CHANNEL_PACKED'
    if data: im.colorspace_settings.name = 'Non-Color'
    im.pixels.foreach_set((a[::-1].astype(np.float32) * (1 / 255.)).ravel()); im.update(); im.pack(); return im


class Nodes:
    """small helper: n = Nodes('wall'); c = n.tex(img, n.uv(.2)); n.set(n.tint(c), rough=.3); n.m = the material"""
    def __init__(s, name, rough=.6, spec=.5, metal=0.0):
        s.m = D.materials.new('nt_' + name); s.m.use_nodes = True; s.nt = s.m.node_tree; s.b = s.nt.nodes['Principled BSDF']; s.L = s.nt.links.new; s._c = {}
        s.b.inputs['Roughness'].default_value = rough; s.b.inputs['Specular IOR Level'].default_value = spec; s.b.inputs['Metallic'].default_value = metal
        try: s.m.cycles.emission_sampling = 'NONE'
        except Exception: pass
    def new(s, kind, **kw):
        n = s.nt.nodes.new('ShaderNode' + kind)
        for k, v in kw.items(): setattr(n, k, v)
        return n
    def inp(s, sock, v):
        if isinstance(v, bpy.types.NodeSocket): s.L(v, sock)
        elif isinstance(v, str): sock.default_value = (*lin(v), 1)
        elif isinstance(v, (tuple, list)) and len(sock.default_value) == 4 and len(v) == 3: sock.default_value = (*v, 1)
        else: sock.default_value = v
    def math(s, op, a, b=0.0, clamp=False):
        n = s.new('Math', operation=op, use_clamp=clamp); s.inp(n.inputs[0], a); s.inp(n.inputs[1], b); return n.outputs[0]
    def mr(s, x, a0, a1, b0=0.0, b1=1.0): n = s.new('MapRange'); s.inp(n.inputs[0], x); [s.inp(n.inputs[i + 1], v) for i, v in enumerate((a0, a1, b0, b1))]; return n.outputs[0]
    def mix(s, f, a, b, mode='MIX'):
        n = s.new('Mix', data_type='RGBA', blend_type=mode, clamp_factor=True); s.inp(n.inputs[0], f); s.inp(n.inputs[6], a); s.inp(n.inputs[7], b); return n.outputs[2]
    def attr(s, name, out='Vector', kind='GEOMETRY'):
        k = ('a', name, kind)
        if k not in s._c: s._c[k] = s.new('Attribute', attribute_name=name, attribute_type=kind)
        return s._c[k].outputs[out]
    def uv(s, sx=1.0, sy=None, ox=0.0, oy=0.0, src=None):
        """uv (or any vector) * (sx, sy) + offset"""
        if src is None:
            if 'uv' not in s._c: s._c['uv'] = s.new('TexCoord')
            src = s._c['uv'].outputs['UV']
        n = s.new('VectorMath', operation='MULTIPLY_ADD'); s.L(src, n.inputs[0]); n.inputs[1].default_value = (sx, sx if sy is None else sy, 0); n.inputs[2].default_value = (ox, oy, 0); return n.outputs[0]
    def pos(s):
        if 'pos' not in s._c: s._c['pos'] = s.new('NewGeometry')
        return s._c['pos'].outputs['Position']
    def tex(s, im, vec, out='Color', ext='REPEAT', interp='Linear'):
        n = s.new('TexImage', image=im, extension=ext, interpolation=interp); s.L(vec, n.inputs[0]); return n.outputs[out] if out else n
    def scale(s, col, k):
        """colour * number"""
        n = s.new('VectorMath', operation='SCALE'); s.inp(n.inputs[0], col); s.inp(n.inputs['Scale'], k); return n.outputs[0]
    def mul(s, a, b): n = s.new('VectorMath', operation='MULTIPLY'); s.inp(n.inputs[0], a); s.inp(n.inputs[1], b); return n.outputs[0]
    def tint(s, col): return s.mul(col, s.attr('tint'))
    def bump(s, h, strength=.4, dist=.05): n = s.new('Bump'); n.inputs['Strength'].default_value = strength; n.inputs['Distance'].default_value = dist; s.L(h, n.inputs['Height']); return n.outputs[0]
    def set(s, col=None, rough=None, normal=None, spec=None, metal=None, glow=None, power=None, coat=None, coat_rough=.08):
        b = s.b.inputs
        for k, v in (('Base Color', col), ('Roughness', rough), ('Specular IOR Level', spec), ('Metallic', metal), ('Emission Color', glow), ('Emission Strength', power)):
            if v is not None: s.inp(b[k], v)
        if normal is not None: s.L(normal, b['Normal'])
        if coat is not None: s.inp(b['Coat Weight'], coat); b['Coat Roughness'].default_value = coat_rough
        return s.m
