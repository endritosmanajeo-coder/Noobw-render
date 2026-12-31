# bones.py - 30 Dec 2026: real human bones. Shapes: MyoHub/myo_sim (Apache License 2.0, https://github.com/MyoHub/myo_sim), read as plain numbers, never run.
#   import bones as BN; V, F = BN.load('hat_skull')            welded points and triangles, metres, the body stands along +y, looks to +x
import struct, os, numpy as np
SRC = '/home/claude/dl/bones/myo/myo_sim/models/meshes/'
def raw(name):
    b = open(SRC + name + '.stl', 'rb').read(); n = struct.unpack('<I', b[80:84])[0]; d = np.frombuffer(b, np.dtype([('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')]), n, 84); return d['v'].reshape(-1, 3).astype(np.float64)
def weld(P, tol=1e-5):
    k = np.round(P / tol).astype(np.int64); _, i, inv = np.unique(k, axis=0, return_index=True, return_inverse=True); F = inv.reshape(-1, 3); F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]; return P[i], F
def load(name): return weld(raw(name))
def loop(V, F, n=1):
    """Loop subdivision: every triangle becomes four and the surface gets smooth"""
    for _ in range(n):
        E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); O = np.concatenate([F[:, 2], F[:, 0], F[:, 1]]); S = np.sort(E, 1); U, inv, cnt = np.unique(S, axis=0, return_inverse=True, return_counts=True); inv = inv.ravel(); nv = len(V); ne = len(U)
        op = np.zeros((ne, 3)); np.add.at(op, inv, V[O]); mid = .5 * (V[U[:, 0]] + V[U[:, 1]]); inn = cnt == 2; Ev = np.where(inn[:, None], .375 * (V[U[:, 0]] + V[U[:, 1]]) + .125 * op, mid)
        val = np.bincount(U.ravel(), minlength=nv); nb = np.zeros((nv, 3)); np.add.at(nb, U[:, 0], V[U[:, 1]]); np.add.at(nb, U[:, 1], V[U[:, 0]]); be = (.625 - (.375 + .25 * np.cos(2 * np.pi / np.maximum(val, 1))) ** 2) / np.maximum(val, 1); Nv = V * (1 - val * be)[:, None] + nb * be[:, None]
        bd = cnt == 1
        if bd.any(): bv = np.zeros((nv, 3)); bc = np.zeros(nv); np.add.at(bv, U[bd, 0], V[U[bd, 1]]); np.add.at(bv, U[bd, 1], V[U[bd, 0]]); np.add.at(bc, U[bd].ravel(), 1); q = bc == 2; Nv[q] = .75 * V[q] + .125 * bv[q]; q = (bc > 0) & (bc != 2); Nv[q] = V[q]
        m = len(F); a, b, c = nv + inv[:m], nv + inv[m:2 * m], nv + inv[2 * m:]; F = np.concatenate([np.stack([F[:, 0], a, c], 1), np.stack([F[:, 1], b, a], 1), np.stack([F[:, 2], c, b], 1), np.stack([a, b, c], 1)]); V = np.concatenate([Nv, Ev])
    return V, F
def normals(V, F):
    n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); N = np.zeros_like(V); [np.add.at(N, F[:, i], n) for i in range(3)]; return N / (np.linalg.norm(N, axis=1)[:, None] + 1e-20)
def smooth(V, F, a, n=1):
    """mean of the neighbours, n times"""
    E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); E = np.concatenate([E, E[:, ::-1]]); c = np.bincount(E[:, 0], minlength=len(V)).clip(1)
    for _ in range(n): s = np.stack([np.bincount(E[:, 0], a[E[:, 1], k], len(V)) for k in range(a.shape[1])], 1) if a.ndim == 2 else np.bincount(E[:, 0], a[E[:, 1]], len(V)); a = s / (c[:, None] if a.ndim == 2 else c)
    return a
def comps(V, F):
    """split into connected pieces, biggest first: list of (V, F)"""
    p = np.arange(len(V))
    while True:
        q = p.copy(); [np.minimum.at(q, F[:, i], p[F].min(1)) for i in range(3)]; q = q[q]
        if (q == p).all(): break
        p = q
    out = []
    for r in np.unique(p):
        k = p == r; f = F[k[F[:, 0]]]
        if len(f) < 8: continue
        ix = np.cumsum(k) - 1; out.append((V[k], ix[f]))
    return sorted(out, key=lambda a: -len(a[1]))
# ---- the library: every bone alone, Blender axes (it looks to -y, z up, its right hand is at -x), decimetres, with dirt in its hollows
CACHE = '/home/claude/assets/bones/parts.npz'
FINGER = ('2mc', '3mc', '4mc', '5mc', '1mc'); PHAL = [('2proxph', '2midph', '2distph'), ('3proxph', '3midph', '3distph'), ('4proxph', '4midph', '4distph'), ('5proxph', '5midph', '5distph'), ('thumbprox', 'thumbdist')]
CARP = ('scaphoid', 'lunate', 'triquetrum', 'pisiform', 'trapezium', 'trapezoid', 'capitate', 'hamate')
def _bvh_ao(V, F, N, n=28, far=1.6):
    import bpy; from mathutils.bvhtree import BVHTree; from mathutils import Vector
    bv = BVHTree.FromPolygons(V.tolist(), F.tolist()); r = np.random.default_rng(3); d = r.normal(0, 1, (n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; e = np.ptp(V, axis=0).max(); far = min(far, .45 * e); ao = np.zeros(len(V))
    for i in range(len(V)):
        nn = Vector(N[i]); p = Vector(V[i]) + nn * (.004 * e); c = 0
        for q in d: v = Vector(q) + nn * 1.02; c += bv.ray_cast(p, v.normalized(), far)[0] is not None
        ao[i] = c / n
    return ao
def _fin(V, F, sub, c=(0, 0, 0), ao=True):
    V, F = loop(V, F, sub); V = np.stack([-V[:, 2], -V[:, 0], V[:, 1]], 1) * 10 - np.array(c); N = normals(V, F); e = np.ptp(V, axis=0).max(); cv = np.zeros(len(V))
    for k in (3, 10, 30): d = ((V - smooth(V, F, V, k)) * N).sum(1); cv += np.clip(-d / (np.percentile(np.abs(d), 95) + 1e-9), -1, 1) / 3
    return dict(V=V.astype(np.float32), F=F.astype(np.int32), N=N.astype(np.float32), cav=cv.astype(np.float32), ao=(_bvh_ao(V, F, N) if ao else np.zeros(len(V))).astype(np.float32))
def build():
    P = {}; L = lambda n: load(n); conv = lambda v: np.array((-v[2], -v[0], v[1])) * 10
    # skull and jaw together, 0 = middle between the ears
    c = conv((.012, .540, 0)); P['skull'] = _fin(*L('hat_skull'), 1, c); P['jaw'] = _fin(*L('hat_jaw'), 1, c); P['SKULL'] = _fin(*L('hat_skull'), 2, c); P['JAW'] = _fin(*L('hat_jaw'), 2, c)
    C = comps(*L('hat_ribs_scap')); n = 0
    for v, f in C:
        m = v.mean(0)
        if len(f) > 9000 or len(f) < 60: continue                                                    # the badge of the project on the breast bone does not belong to a human
        k = conv(m); nm = ('scapR' if m[2] > 0 else 'scapL') if len(f) == 1595 else 'sternum' if len(f) == 1450 else ('clavR' if m[2] > 0 else 'clavL') if len(f) == 524 else None
        if nm is None: nm = f'rib{n:02d}'; n += 1
        P[nm] = _fin(v, f, 2 if nm.startswith('rib') else 1, k); P[nm]['at'] = k
    for src, tag, lo in (('hat_cervical', 'vc', 200), ('hat_thoracic', 'vt', 200), ('hat_lumbar', 'vl', 200)):
        q = sorted([a for a in comps(*L(src)) if len(a[1]) > lo], key=lambda a: -a[0][:, 1].mean())
        for i, (v, f) in enumerate(q): k = conv(.5 * (v.min(0) + v.max(0))); P[f'{tag}{i}'] = _fin(v, f, 1, k); P[f'{tag}{i}']['at'] = k
    for nm in ('l_pelvis', 'r_pelvis', 'sacrum'): P[nm] = _fin(*L(nm), 2, conv((-.09, -.02, 0))); P[nm]['at'] = np.zeros(3)
    for nm in ('r_femur', 'r_tibia', 'r_fibula', 'humerus', 'ulna', 'radius'): P[nm] = _fin(*L(nm), 2)
    for nm in FINGER + CARP + tuple(x for q in PHAL for x in q): P[nm] = _fin(*L(nm), 0 if len(L(nm)[1]) > 4400 else 1)
    np.savez_compressed(CACHE, **{f'{k}|{a}': x for k, d in P.items() for a, x in d.items()}); return P
def parts():
    if not os.path.exists(CACHE): return build()
    z = np.load(CACHE); P = {}
    for k in z.files: a, b = k.split('|'); P.setdefault(a, {})[b] = z[k]
    return P
