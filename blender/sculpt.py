# sculpt.py - 23 Dec 2026: sculpting with bones. Put soft shapes (cones, eggs) in a list, get ONE skin that is stretched over them, with veins, wrinkles and bone weights.
#   S = Sculpt(); S.cone(a, b, 2, 1, k=1.5, bone='arm'); S.egg(center, (3, 2, 4), k=2, bone='head'); me = S.build(h=.3)      # me = dict(V, F, W, WT, A, bones)
#   move(me, new_joints) moves the skin with new bone positions.
import ctypes as C, os, subprocess, time
import numpy as np
_d = os.path.dirname(os.path.abspath(__file__)); _so = _d + '/_sculpt.so'
if not os.path.exists(_so) or os.path.getmtime(_so) < os.path.getmtime(_d + '/sculpt.c'): subprocess.check_call(['gcc', '-O3', '-march=native', '-ffast-math', '-fopenmp', '-shared', '-fPIC', '-o', _so, _d + '/sculpt.c', '-lm'])
_L = C.CDLL(_so); fp = np.ctypeslib.ndpointer(np.float32, flags='C'); ip = np.ctypeslib.ndpointer(np.int32, flags='C')
_L.grid.argtypes = [fp, C.c_int, fp, C.c_float, C.c_int, C.c_int, C.c_int, fp]; _L.info.argtypes = [fp, C.c_int, C.c_int, fp, fp, C.c_int, C.c_float, fp, ip, fp, fp, fp]
v3 = lambda *a: np.array(a[0] if len(a) == 1 else a, float)
def nrm(a): a = np.asarray(a, float); return a / (np.linalg.norm(a) + 1e-12)
def frame(z, x=(1, 0, 0)):
    """3 axes as rows: x', y', z' with z' along z and x' as close to x as possible"""
    z = nrm(z); x = np.asarray(x, float); x = x - z * (x @ z); x = nrm(x) if np.linalg.norm(x) > 1e-6 else nrm(np.cross(z, (0, 1, .1))); return np.stack([x, np.cross(z, x), z])
class Sculpt:
    def __init__(s): s.P, s.bones, s.bi = [], [], {}
    def bone(s, name, a, b): s.bi[name] = len(s.bones); s.bones.append((name, v3(a), v3(b))); return name
    def _b(s, bone): return -1 if bone is None else s.bi[bone] if isinstance(bone, str) else bone
    def cone(s, a, b, ra, rb=None, k=1.0, bone=None, waist=0.0, u=None, f=1.0, cut=False, mat=0):
        """round stick from a to b; waist > 0 = thinner in the middle (a bone), < 0 = thicker (a muscle); u, f = flattened along u"""
        a, b = v3(a), v3(b); rb = ra if rb is None else rb; q = np.zeros(32); q[0:4] = 0, k, int(cut), s._b(bone); q[4:7], q[7:10] = a, b; q[10:13] = ra, rb, waist; q[13:16] = (0, 0, 1) if u is None else nrm(u); q[16] = f; q[29] = np.linalg.norm(b - a) / 2 + max(ra, rb) * max(1, f) * (1 + max(0, -waist)); q[30] = mat; s.P.append(q)
    def egg(s, c, r, k=1.0, bone=None, R=None, cut=False, mat=0):
        """egg with half sizes r along the rows of R"""
        q = np.zeros(32); q[0:4] = 1, k, int(cut), s._b(bone); q[4:7] = q[7:10] = c; q[16] = 1; q[17:26] = (np.eye(3) if R is None else np.asarray(R)).ravel(); q[26:29] = r; q[29] = max(r); q[30] = mat; s.P.append(q)
    def chain(s, pts, rs, k=1.0, bone=None, mat=0, **kw):
        pts = [v3(p) for p in pts]; rs = np.interp(np.linspace(0, 1, len(pts)), np.linspace(0, 1, len(np.atleast_1d(rs))), np.atleast_1d(rs)); [s.cone(pts[i], pts[i + 1], rs[i], rs[i + 1], k, bone[i] if isinstance(bone, list) else bone, mat=mat, **kw) for i in range(len(pts) - 1)]
    def build(s, h=.3, soft=.9, fq=(.62, .75, .28, .55), pad=2.0, log=True):
        from skimage.measure import marching_cubes
        t0 = time.time(); P = np.array(s.P, np.float32); add = P[P[:, 2] < .5]; lo = np.minimum(add[:, 4:7], add[:, 7:10]) - add[:, 10:12].max(1, initial=0)[:, None] - np.where(add[:, :1] > .5, add[:, 26:29].max(1)[:, None], 0); hi = np.maximum(add[:, 4:7], add[:, 7:10]) + add[:, 10:12].max(1, initial=0)[:, None] + np.where(add[:, :1] > .5, add[:, 26:29].max(1)[:, None], 0); o = (lo.min(0) - pad).astype(np.float32); n = np.ceil((hi.max(0) + pad - o) / h).astype(int) + 1
        G = np.empty(tuple(n), np.float32); _L.grid(P, len(P), o, h, *[int(q) for q in n], G); t1 = time.time(); V, F, N, _ = marching_cubes(G, 0.0, spacing=(h, h, h)); del G; V = (V + o).astype(np.float32); F = F[:, ::-1].astype(np.int32); F = F[:, ::-1]
        N = normals(V, F); nb = max(1, len(s.bones)); W = np.empty((len(V), 4), np.int32); WT = np.empty((len(V), 4), np.float32); A = np.empty((len(V), 8), np.float32); Dr = np.empty((len(V), 3), np.float32); _L.info(P, len(P), nb, V, N, len(V), soft, np.float32(fq), W, WT, A, Dr)
        if log: print(f'sculpt: {len(P)} shapes, grid {tuple(n)}, {len(V)} points, {len(F)} faces, field {t1 - t0:.1f}s, all {time.time() - t0:.1f}s', flush=True)
        return dict(V=V, F=F, N=N, W=W, WT=WT, A=A, D=Dr, bones=[(b[0], b[1].copy(), b[2].copy()) for b in s.bones], bi=dict(s.bi))
def normals(V, F):
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; n = np.cross(b - a, c - a); N = np.stack([np.bincount(F.ravel(), np.repeat(n[:, i], 3), len(V)) for i in range(3)], 1); return (N / (np.linalg.norm(N, axis=1)[:, None] + 1e-12)).astype(np.float32)
def largest(me):
    """throw away small loose bits"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    F = me['F']; n = len(me['V']); g = coo_matrix((np.ones(len(F) * 2, np.int8), (np.r_[F[:, 0], F[:, 1]], np.r_[F[:, 1], F[:, 2]])), (n, n)); k, lab = connected_components(g, False); keep = lab == np.bincount(lab).argmax(); new = np.cumsum(keep) - 1
    for q in ('V', 'N', 'W', 'WT', 'A', 'D'): me[q] = me[q][keep]
    me['F'] = new[F[keep[F[:, 0]]]].astype(np.int32); me['parts'] = k; return me
def _rot(a, b):
    """smallest turn that brings direction a to direction b"""
    a, b = nrm(a), nrm(b); v = np.cross(a, b); c = a @ b
    if c < -.9999: x = nrm(np.cross(a, (1, 0, 0) if abs(a[0]) < .9 else (0, 1, 0))); return 2 * np.outer(x, x) - np.eye(3)
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c)
def move(me, new, V=None):
    """new = {bone: (a, b)} or {bone: 4x4}; bones that are not named stay where they are"""
    M = np.zeros((len(me['bones']), 3, 4), np.float32); M[:, 0, 0] = M[:, 1, 1] = M[:, 2, 2] = 1
    for i, (nm, a, b) in enumerate(me['bones']):
        if nm not in new: continue
        q = new[nm]
        if isinstance(q, np.ndarray) and q.shape == (4, 4): M[i] = q[:3]; continue
        a1, b1 = v3(q[0]), v3(q[1]); R = _rot(b - a, b1 - a1); M[i, :, :3] = R; M[i, :, 3] = a1 - R @ a
    V = me['V'] if V is None else V; X = np.zeros_like(V)
    for k in range(4): m = M[me['W'][:, k]]; X += me['WT'][:, k:k + 1] * (np.einsum('nij,nj->ni', m[:, :, :3], V) + m[:, :, 3])
    return X
_L.nz.argtypes = [fp, C.c_int, C.c_float, C.c_int, fp]; _L.ridge.argtypes = [fp, C.c_int, C.c_float, C.c_float, fp]; _L.lic.argtypes = [fp, fp, C.c_int, C.c_float, C.c_float, C.c_int, fp]
_f = lambda a: np.ascontiguousarray(a, np.float32)
def noise(V, f, oct=3): V = _f(V); o = np.empty(len(V), np.float32); _L.nz(V, len(V), f, oct, o); return o
def ridge(V, f, warp=1.0): V = _f(V); o = np.empty(len(V), np.float32); _L.ridge(V, len(V), f, warp, o); return o
def lines(V, D, f, step=.1, L=7): V, D = _f(V), _f(D); o = np.empty(len(V), np.float32); _L.lic(V, D, len(V), f, step, L, o); return o
def tris(F): return F if F.shape[1] == 3 else np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]])
class Smooth:
    """average with the neighbours, used for hollows (dark places) and soft shapes"""
    def __init__(s, F, n):
        from scipy.sparse import coo_matrix
        e = np.concatenate([np.stack([F[:, i], F[:, (i + 1) % F.shape[1]]], 1) for i in range(F.shape[1])]); e = np.concatenate([e, e[:, ::-1]]); A = coo_matrix((np.ones(len(e), np.float32), (e[:, 0], e[:, 1])), (n, n)).tocsr(); A.data[:] = 1; d = np.asarray(A.sum(1)).ravel(); from scipy.sparse import diags; s.A = (diags(1 / np.maximum(d, 1)) @ A).astype(np.float32).tocsr()
    def __call__(s, X, it=10):
        for _ in range(it): X = s.A @ X
        return X
