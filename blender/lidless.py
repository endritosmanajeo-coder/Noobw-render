# lidless.py - 31 Dec 2026: THE LIDLESS. A thin tall human thing without eyelids. It never blinks. Its skin hangs down like a wet nightgown.
# Real human body and face (MakeHuman, CC0). Built on flesh.py (Head, Hand, Limb, flesh_mat).
import math, os, numpy as np, bpy
from mathutils import Vector, Matrix
import flesh as FL, sculpt as SC, human as HU, colossus as CO
D = bpy.data; PI = math.pi; S01 = CO.smooth01; two = FL.two; g2 = lambda q: np.exp(-q)
STARE = {'universal-female-old-minmuscle-minweight': 1.0, 'caucasian-female-old': .55, 'caucasian-female-young': .45, 'cheek_l-cheek-bones-incr': .9, 'cheek_r-cheek-bones-incr': .9, 'cheek_l-cheek-volume-decr': 1.0, 'cheek_r-cheek-volume-decr': 1.0, 'head_head-fat-decr': 1.0, 'head_head-scale-vert-incr': .6, 'head_head-oval': .6, 'mouth-scale-horiz-incr': 1.0, 'nose-scale-vert-decr': .3, 'eyebrows-trans-up': .6, **two('eye-scale-incr', .8), **two('eye-height2-incr', .8), 'eyeL': .9, 'eyeR': .9, **two('cheek-inner-decr', .8), **two('eye-bag-height-incr', .6)}
P_ = dict(long=.24, hollow=1.0, temple=.7, socket=.55, jaw=.10, skull=.10, er=.86, open=.80, ring=2.4, pw=1.15, rim=.12, cw=1.45, cut=1.10)
def gaunt(v, hang=0.0, sh=None):
    """a real thin face, pulled long; hollow cheeks and temples, deep eye sockets, a natural neck"""
    p = P_; v = v.copy(); x, y, z = v[:, 0].copy(), v[:, 1].copy(), v[:, 2].copy(); ax = np.abs(x); sg = np.sign(x); front = S01((-y + .2) / 2.0); f = S01((-3.7 - z) / 1.5) * S01((y + 2.5) / 1.3); x = x * (1 - .66 * f); y = .5 + (y - .5) * (1 - .66 * f); ax = np.abs(x)      # round and closed under the jaw
    z = np.where(z < 0, z * (1 + p['long'] * S01(-z / 5)), z * (1 + p['skull'] * S01(z / 4)))
    f = S01((-z - 4.2) / 2.2) * front; x = x * (1 - .30 * f); y = y + .45 * f; ax = np.abs(x)                                                                                    # a narrow chin
    d = g2(((ax - 2.55) / 1.05) ** 2 + ((z + 3.6) / 1.7) ** 2) * front * p['hollow']; x -= sg * .62 * d; y += .55 * d                                                          # hollow cheeks
    d = g2(((ax - 3.1) / .9) ** 2 + ((z - 1.6) / 1.3) ** 2) * p['temple']; x -= sg * .42 * d                                                                                 # hollow temples
    d = g2(((ax - 1.45) / 1.15) ** 2 + ((z - .15) / 1.05) ** 2) * front * p['socket']; y += .55 * d                                                                           # the eyes lie deep
    d = g2((x / 1.5) ** 2 + ((z + 6.6) / 1.0) ** 2) * front * p['jaw']; y -= .8 * d; z -= .5 * d
    return np.stack([x, y, z], 1)
_be = FL.big_eyes
def no_lids(v, c, kx=1.22, kz=1.4, near=0.0):
    """the lids are gone: the skin round the eye is pushed back until the whole ball lies free"""
    v = _be(v, c, kx, kz, near); R = P_['er']
    if len(v) < 3: return v
    ro = P_['open'] * R; R1 = P_['ring'] * R
    for sg in (-1, 1):
        q = v - c * np.array((sg, 1, 1)); r = np.hypot(q[:, 0], q[:, 2]) + 1e-9; w = S01((R1 - r) / (.25 * R)) * S01((.75 * R - q[:, 1]) / (.5 * R)); rn = ro + (R1 - ro) * np.clip(r / R1, 0, 1) ** P_['pw']; k = 1 + (rn / r - 1) * w; b = np.exp(-((rn - ro) / (.42 * R)) ** 2) * w; yr = -np.sqrt(max(0, R * R - ro * ro)) - .03
        v[:, 0] += q[:, 0] * (k - 1); v[:, 2] += q[:, 2] * (k - 1); v[:, 1] += (yr - q[:, 1]) * b
        d = np.exp(-((rn - ro - .30 * R) / (.20 * R)) ** 2) * w; v[:, 1] -= P_['rim'] * d                                                                                    # a sore swollen edge
    return v
def eye_tex(path, size=1400, iris=.120, pup=.020, seed=9, col=('#c9d2cf', '#6f8288')):
    """an eye that was never closed: dry, yellow at the edge, full of small red veins, a pale iris without a hard ring"""
    import cv2
    r = np.random.default_rng(seed); n = size; y, x = np.mgrid[0:n, 0:n].astype(np.float32); x = (x + .5) / n - .5; y = (y + .5) / n - .5; R = np.hypot(x, y); A = np.arctan2(y, x); f = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
    im = np.empty((n, n, 3), np.float32); im[:] = f('#e4decb'); e = np.clip((R - .33) / .17, 0, 1)[..., None]; im = im * (1 - .55 * e) + f('#b0584a') * .55 * e; bl = cv2.GaussianBlur(r.normal(0, 1, (n, n)).astype(np.float32), (0, 0), 26); bl = bl / np.abs(bl).max(); im = im * (1 + .10 * bl[..., None]) - np.array((0, 9, 16), np.float32) * np.clip(bl, 0, 1)[..., None]
    ve = np.zeros((n, n), np.uint8)
    def grow(a, q, w, k0, amp):
        P = []; da = 0.0
        for k in range(k0):
            P.append((int((.5 + q * math.cos(a)) * n * 8), int((.5 + q * math.sin(a)) * n * 8))); q -= r.uniform(.0015, .0060); da = .72 * da + r.normal(0, amp); a += da
            if q < iris * 1.04: break
            if w > 1.2 and r.random() < .045: grow(a + r.normal(0, .02), q, w * .55, int((k0 - k) * .8), amp * 1.2)
        for k in range(len(P) - 1): cv2.line(ve, P[k], P[k + 1], int(235 * (1 - k / (k0 + 10))), max(1, int(round(w * (1 - k / (k0 + 14))))), cv2.LINE_AA, 3)
    for i in range(120): grow(r.uniform(0, 2 * np.pi), r.uniform(.40, .52), r.uniform(1, 3.6), int(r.uniform(40, 92)), .0085)
    v_ = cv2.GaussianBlur(ve, (0, 0), .9).astype(np.float32)[..., None] / 255; v2 = cv2.GaussianBlur(ve, (0, 0), 7).astype(np.float32)[..., None] / 255; im = im * (1 - .22 * v2) + f('#b0564a') * .22 * v2; im = im * (1 - .80 * v_) + f('#8a1c18') * .80 * v_
    fib = r.normal(0, 1, (1, 1024)).astype(np.float32); fib = cv2.GaussianBlur(np.tile(fib, (1, 3)), (0, 0), 1.5)[:, 1024:2048][0]; fib = (fib - fib.min()) / np.ptp(fib); fb = fib[((A / (2 * np.pi) + .5) * 1023).astype(int)]; rr = np.clip(R / iris, 0, 2); ic = f(col[0]) * (fb[..., None] * .7 + .3) + f(col[1]) * (1 - fb[..., None]) * .7; ic = ic * (1 - .42 * np.clip((rr - .60) / .40, 0, 1)[..., None]); ic = ic * (.60 + .5 * np.clip(rr * 1.5, 0, 1))[..., None]; k = np.clip((1.05 - rr) / .16, 0, 1)[..., None]; im = im * (1 - k) + ic * k
    k = np.clip((pup * (1 + .05 * np.sin(A * 5 + 1) + .03 * np.sin(A * 9)) * 1.15 - R) / (pup * .25), 0, 1)[..., None]; im = im * (1 - k) + 3 * k; cv2.imwrite(path, np.clip(im, 0, 255).astype(np.uint8)[..., ::-1]); return path
class Head(FL.Head):
    def __init__(s, levels=3, m=None, face=None, shape=None, **k):
        old = FL.flesh_shape, FL.big_eyes, FL.ROLLS[0], CO.eye_tex; CO.eye_tex = lambda *a, **q: eye_tex('/home/claude/p57/build/eye_lidless.png', iris=q.get('iris', .12)); FL.flesh_shape = shape or gaunt; FL.big_eyes = no_lids; FL.ROLLS[0] = 0.0; FL.CW[0] = P_['cw']; FL.CUTF[0] = lambda c, e: (c[:, 2] > e[2] - (P_['cut'] + .10 * S01((-c[:, 1] - .15) / .55) - .25 * S01((c[:, 1] + .1) / .5))) & (np.abs(c[:, 0]) < 1.6); kw = dict(sh=(0, 0, 0), folds=.45, brow=.12, eyek=(1.22, 1.40, .0, 1.34), lash=(2, .05, .002), jk=(1.5, .95, .55, .10), iris=.120, hairs_=(1500, 12.0, 27.0, .013)); kw.update(k)
        try: super().__init__(levels, m, face=face or STARE, **kw)
        finally: FL.flesh_shape, FL.big_eyes, FL.ROLLS[0], CO.eye_tex = old; FL.CW[0] = None; FL.CUTF[0] = None
        s._cap(); s._scalp()
    def _scalp(s, near=.62, soft=.30):
        """dark skin below the hair, so no light stripe shows between two strings of hair"""
        from scipy.spatial import cKDTree
        d = s.o.data; n = len(d.vertices); V = np.zeros(n * 3, np.float32); d.vertices.foreach_get('co', V); V = V.reshape(-1, 3); H = s.hP[:, :9]; u = np.linspace(0, 1, 4, endpoint=False)[None, None, :, None]; Q = (H[:, :-1, None] * (1 - u) + H[:, 1:, None] * u).reshape(-1, 3); K_ = cKDTree(Q); r, _ = K_.query(V, distance_upper_bound=2.0); f_ = np.array((0, -.80, -.60)); r1, _ = K_.query(V + f_ * .95, distance_upper_bound=3.0); near = near - (near - .05) * S01((np.minimum(r1, 3) - .60) / .30); a = d.attributes['big'].data; b = np.zeros(n, np.float32); a.foreach_get('value', b); a.foreach_set('value', np.maximum(b, S01((near + soft - np.minimum(r, 2)) / soft)).astype(np.float32)); d.update()
    def _cap(s):
        """skin under the jaw: closes the open edge where the neck comes in"""
        F = s.F; e = np.sort(np.stack([F, np.roll(F, -1, 1)], -1).reshape(-1, 2), 1); u, c = np.unique(e, axis=0, return_counts=True); b = u[c == 1]; b = b[(s.V[b[:, 0], 2] < -3.2) & (s.V[b[:, 1], 2] < -3.2)]; nb = {}
        for i, j in b.tolist(): nb.setdefault(i, []).append(j); nb.setdefault(j, []).append(i)
        best, seen = [], set()
        for st in nb:
            if st in seen: continue
            L_, p, q = [st], None, st; seen.add(st)
            while True:
                n = [k for k in nb[q] if k != p and k not in seen]
                if not n: break
                p, q = q, n[0]; L_.append(q); seen.add(q)
            if len(L_) > len(best): best = L_
        s.rim = np.array(best); n = len(best); s.kr = np.array([1.0, .985, .90, .75, .55, .30, .08]); m = len(s.kr); Fc = np.array([(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m - 1) for i in range(n)], np.int32); X = s.V + s.N0 * s.dis[:, None]; P = s._capv(X); s.cap = FL.quads('lid_cap', P, Fc, s.m, s.o); A = np.zeros((len(P), 9), np.float32); A[:, 0] = s.A[np.tile(s.rim, m), 0]; A[:, 2] = s.A[np.tile(s.rim, m), 2]; A[:, 3] = np.repeat(np.array([0, .05, .25, .45, .6, .7, .8]), n) * .8; FL._attr(s.cap.data, A, P); s.all.append(s.cap); print('rim', n, flush=True)
    def _capv(s, X): R = X[s.rim]; c = R.mean(0); up = 1.5 * (1 - s.kr ** 2)[:, None, None] * np.float32((0, .15, 1)); return (c + (R - c)[None] * s.kr[:, None, None] + up).reshape(-1, 3).astype(np.float32)
    def set(s, T=0.0, **k):
        X = super().set(T=T, **k)
        if hasattr(s, 'cap'): s.cap.data.vertices.foreach_set('co', s._capv(X).ravel()); s.cap.data.update()
        return X
    def fall(s, T=0.0, sway=.0, wet=1.0):
        """the hair falls straight down, wherever the head is, and does not go through the head"""
        M = np.array(s.o.matrix_world)[:3, :3]; M = M / np.linalg.norm(M[:, 0]); g = M.T @ np.array((0, 0, -1.0)); g = g + sway * (M.T @ np.array((math.sin(T * 1.7), .4 * math.cos(T * 1.3), 0))); g /= np.linalg.norm(g); P = s.hP.copy(); k0 = 8 if P.shape[1] < 20 else 8; e = P[:, k0:k0 + 1]; o = P[:, k0 + 1:] - e; dn = -np.minimum(o[..., 2:3], 0); o = o.copy(); o[..., 2:3] += dn; u = np.linspace(0, 1, o.shape[1])[None, :, None]; rg = np.random.default_rng(12); cl_ = rg.integers(0, 60, len(P)); sp = rg.normal(0, 1, (60, 3))[cl_] * .85 + rg.normal(0, 1, (len(P), 3)) * .32; ln = (rg.uniform(.45, 1.15, 60)[cl_] * rg.uniform(.85, 1.1, len(P)))[:, None, None]; Q = e + (o * .8 + g * dn) * ln + (sp - (sp @ g)[:, None] * g)[:, None] * u ** 1.3
        c = np.array((0, .35, .3)); R = np.array((3.30, 4.35, 5.4)) * 1.01; dq = (Q - c) / R; r = np.linalg.norm(dq, axis=2, keepdims=True); Q = np.where(r < 1, c + (Q - c) / np.maximum(r, .05), Q)                    # not through the skull
        c = np.array((0, -1.6, -4.6)); R = np.array((2.05, 2.5, 3.6)); dq = (Q - c) / R; r = np.linalg.norm(dq, axis=2, keepdims=True); Q = np.where(r < 1, c + (Q - c) / np.maximum(r, .05), Q); P[:, k0 + 1:] = Q
        for _ in range(2): P[:, k0 + 1:-1] = P[:, k0 + 1:-1] * .5 + .25 * (P[:, k0:-2] + P[:, k0 + 2:])
        n, k = P.shape[:2]; q = 4; t = np.gradient(P, axis=1); t /= np.linalg.norm(t, axis=2)[..., None] + 1e-9; uu = np.cross(t, (.3, .2, 1.)); uu /= np.linalg.norm(uu, axis=2)[..., None] + 1e-9; v = np.cross(t, uu); a = np.linspace(0, 2 * PI, q, endpoint=False); rr = (s.hr * (1 - np.linspace(0, 1, k) ** 3 * .9))[None, :, None, None]; X = P[:, :, None] + rr * (np.cos(a)[None, None, :, None] * uu[:, :, None] + np.sin(a)[None, None, :, None] * v[:, :, None]); s.hair.data.vertices.foreach_set('co', X.astype(np.float32).ravel()); s.hair.data.update()
    def sit(s, b, T=0.0, look=None, k=1.0, **kw):
        """put the head on the body b"""
        M = b.headM.copy(); M[:3, :3] *= k; s.o.matrix_world = Matrix(M.tolist()); bpy.context.view_layer.update(); s.fall(T); s.set(T=T, **{**dict(pup=.022), **kw}); (s.look(look), setattr(s.eyes[0].rotation_euler, 'z', s.eyes[0].rotation_euler.z + .06)) if look is not None else None
def gown_mat(name='gownskin'):
    """the skin that hangs: paler, thinner, big blue veins"""
    return FL.flesh_mat(name, s=1.0, a='#d9c7b8', b='#b2968a', pale='#efe6da', red='#9c5a52', vein='#44598a', deep='#3a1c1c', wet=.75, sss=.34, rad=.55, ring='#94505a', scalp='#120e0c', bs_=.70, fine=1.1)
def lid_mat(name='lidskin'):
    """thin, bloodless skin, like wet paper"""
    return FL.flesh_mat(name, s=1.0, a='#c8b1a0', b='#8e7066', pale='#e2d5c6', red='#843d39', vein='#34466f', deep='#17090b', wet=.85, sss=.20, rad=.34, ring='#7c3038', scalp='#120e0c', bs_=.80, fine=1.25)
# ---------------------------------------------------------------- the body: far too tall, far too thin, arms down to the floor
HSX = 4.35; WK = .68                                                                       # WK: world units for 10 cm of the human
LONG = {**{f'{b}.{s}': (1.95, .74) for s in 'LR' for b in ('upperarm01', 'upperarm02')}, **{f'{b}.{s}': (2.35, .70) for s in 'LR' for b in ('lowerarm01', 'lowerarm02')}, **{f'finger{i}-{j}.{s}': (2.35, .82) for s in 'LR' for i in range(1, 6) for j in (1, 2, 3)}, **{f'metacarpal{i}.{s}': (1.45, .92) for s in 'LR' for i in range(1, 5)}, 'neck01': (1.75, .74), 'neck02': (1.75, .72), 'neck03': (1.75, .74), **{f'{b}.{s}': (1.25, .85) for s in 'LR' for b in ('upperleg01', 'upperleg02', 'lowerleg01', 'lowerleg02')}, 'spine02': (1.12, .92), 'spine03': (1.12, .90)}
class LongHand(FL.Hand):
    """its hand alone, for very close pictures: thin, grey, fingers twice as long as they should be. aim(tip1, tip2, ...) puts two finger tips on two places"""
    def _pts(s, P):
        X = s.R.pose(P, LONG) if P else s.M.v; Y, F = HU.subdivide(s._loc(X[s.u]), s.fc, s.levels)
        if not hasattr(s, 'F'): s.F = (F[:, ::-1] if s.neg else F).astype(np.int32)
        return Y.astype(np.float32)
    def aim(s, c, k=.062, down=(0, 0, -1.0), palm=(0, 1.0, 0), pair=(2, 3), **kw):
        """the middle between two finger tips comes to the place c; the fingers point 'down', the palm looks to 'palm'"""
        y = -np.asarray(down, float); y /= np.linalg.norm(y); z = -np.asarray(palm, float); z = z - y * (z @ y); z /= np.linalg.norm(z); x = np.cross(y, z); W = np.eye(4); W[:3, 0], W[:3, 1], W[:3, 2] = x * k, y * k, z * k; o = s.pose(W, **kw); d = np.asarray(c, float) - .5 * (o[pair[0] - 1][1] + o[pair[1] - 1][1]); T = Matrix.Translation(Vector(d.tolist()))
        for q in s.all: q.matrix_world = T @ q.matrix_world
        return [(a + d, b + d) for a, b in o]
def sym(**k): return {f'{a}.{s}': (v if s == 'L' else (v[0], -v[1], -v[2])) for a, v in k.items() for s in 'LR'}
class Body:
    """b = Body(); b.make(pose, at=(x, y, z), rz=0) -> the skin; b.headM = where the head sits (give it to Head.o.matrix_world)"""
    def __init__(s, levels=2, m=None, face=None, cut=6.05, hm=None):
        M = s.M = HU.Human(**(face or STARE)); s.rig = HU.Rig(M); f = M.faces('body', lambda c: c[:, 2] < 5.22); s.u, s.f = HU.compact(M.v, f); s.lv = levels; s.m = m; s.o = None; e = M.v[M.part('helper-l-eye')].mean(0); s.hm = np.array((0, -.60, e[2])); r0, F = HU.subdivide(M.v[s.u], s.f, levels); s.r0 = r0.astype(np.float32); s.F = F.astype(np.int32); s.T3 = SC.tris(s.F); n = len(r0); s.sm = SC.Smooth(s.F, n); N0 = SC.normals(s.r0, s.T3); x, y, z = s.r0.T; ax = np.abs(x)
        back = S01((N0[:, 1] - .15) / .5); top = 5.5; sp = np.exp(-(ax / .16) ** 2) * back * S01((z - .2) / .8) * S01((top + .5 - z) / .4); d = .20 * sp * (.35 + .65 * np.sin(z * 2 * np.pi / .42) ** 2); ribz = z + .30 * np.abs(y + .4) - .10 * ax; rb = np.clip(np.sin(ribz * 2 * np.pi / .38), 0, 1) ** .8; tor = S01((z - 2.2) / .5) * S01((5.0 - z) / .5) * (ax < 1.75) * S01((1.80 - ax) / .25) * S01((ax - .10) / .3); d += .10 * rb * tor; d -= .42 * np.exp(-((z - 1.7) / .8) ** 2 - (x / 1.1) ** 2) * S01((-N0[:, 1] - .1) / .5)
        d += .17 * np.exp(-((ax - 1.0) / .42) ** 2 - ((z - 4.2) / .75) ** 2) * back; d += .14 * np.exp(-((z - 5.10 - .10 * ax) / .13) ** 2) * S01((-N0[:, 1]) / .4) * S01((ax - .15) / .2) * S01((1.75 - ax) / .2); s.d = d.astype(np.float32); W = s.rig.W; kn = np.zeros(len(M.v))
        for i, nm in enumerate(s.rig.names):
            if nm.startswith('finger') or nm.startswith('lowerarm01') or nm.startswith('lowerleg01'): c = s.rig.h[i]; r_ = .16 if nm.startswith('finger') else .55; kn = np.maximum(kn, np.exp(-(np.linalg.norm(M.v - c, axis=1) / r_) ** 2))
        s.kn = HU.subdivide(np.repeat(kn[s.u][:, None], 3, 1), s.f, levels)[0][:, 0].astype(np.float32); s.loop = s._loop(); print('lidless body', n, 'points', 'eye', e.round(2), flush=True)
    def _loop(s):
        """the open edge at the neck, one point after the other"""
        E = {}
        for q in s.F:
            for i in range(4):
                a, b = int(q[i]), int(q[(i + 1) % 4])
                if a != b: E[(a, b)] = 1
        nx = {a: b for (a, b) in E if (b, a) not in E}; best = []; seen = set()
        for a0 in nx:
            if a0 in seen: continue
            L = [a0]; seen.add(a0); b = nx[a0]
            while b != a0 and b in nx and b not in seen: L.append(b); seen.add(b); b = nx[b]
            if len(L) > len(best) and s.r0[L, 2].mean() > 4.5: best = L
        return np.array(best)
    def collar(s, Z, rr=.27, up=.62, n=9):
        """closes the neck: skin from the open edge to the thin neck"""
        L = Z[s.loop]; b, c = (np.array(s.J[k][0], float) for k in ('neck01', 'neck02')); t = (c - b) / np.linalg.norm(c - b); h = (L - b) @ t; ax_ = b + h[:, None] * t; v = L - ax_; r = np.linalg.norm(v, axis=1, keepdims=True); v = v / r; top = float(h.mean()) + up; G = b + top * t + v * rr * .94; K = ax_ + v * (rr * 1.25) + t * .06; u = np.linspace(0, 1, n)[1:, None, None]; return ((1 - u) ** 2 * L + 2 * u * (1 - u) * K + u ** 2 * G)                                # (rings, points, 3)
    def frame(s, at=(0, 0, 0), rot=None, k=WK):
        """where the body is: at = place of the hips, rot = 3x3"""
        W = np.eye(4); W[:3, :3] = (np.eye(3) if rot is None else np.asarray(rot, float)) * k; W[:3, 3] = at; return W
    def points(s, P=None, stretch=None, W=None):
        """all points of the skin in the world"""
        X = s.rig.pose(P or {}, {**LONG, **(stretch or {})}); v, _ = HU.subdivide(X[s.u], s.f, s.lv); s.v = v; return v @ W[:3, :3].T + W[:3, 3]
    def make(s, P=None, stretch=None, W=None, name='lidbody', seed=0):
        s.points(P, stretch, np.eye(4)); R = s.rig; V = (s.v * HSX).astype(np.float32); N = SC.normals(V, s.T3); V = V + N * (s.d * HSX)[:, None]; up = np.tile(np.float32([0, 0, 1]), (len(V), 1)); Y, A = FL.skin(V, s.F, s=1.0, seed=seed, lines=up); A[:, 4] = np.clip(A[:, 4] * .6 + .85 * s.kn, 0, 1); Z = (Y / HSX) @ W[:3, :3].T + W[:3, 3]; s.J = {k_: ((W @ np.r_[a, 1])[:3], (W @ np.r_[b, 1])[:3]) for k_, (a, b) in R.J.items()}; C = s.collar(Z); nl = len(s.loop); nr = len(C); id_ = np.vstack([s.loop[None], len(Z) + np.arange(nr * nl).reshape(nr, nl)]); F2 = np.array([(id_[k, j], id_[k, (j + 1) % nl], id_[k + 1, (j + 1) % nl], id_[k + 1, j])[::-1] for k in range(nr) for j in range(nl)], np.int32); A2 = np.repeat(A[s.loop][None], nr, 0).reshape(nr * nl, -1); r2 = (s.r0[s.loop][None] * (1 - np.linspace(.1, .7, nr)[:, None, None] * np.array((1, 1, 0))) + np.linspace(.08, .9, nr)[:, None, None] * np.array((0, 0, 1))).reshape(-1, 3); o = FL.quads(name, np.vstack([Z, C.reshape(-1, 3)]), np.vstack([s.F, F2]), s.m or lid_mat()); FL._attr(o.data, np.vstack([A, A2]).astype(A.dtype), np.vstack([s.r0, r2]) * HSX)
        i = R.i['head']; M_ = np.eye(4); M_[:3, :3] = R.Rw[i] / HSX; M_[:3, 3] = R.A[i, :, :3] @ s.hm + R.A[i, :, 3]; s.o = o; s.headM = W @ M_; s.X = Z; return o
    # ---- where are the joints (without the skin), and arms that reach a place
    def fk(s, P, stretch=None):
        R = s.rig; st = {**LONG, **(stretch or {})}; n = len(R.names); Rw = np.zeros((n, 3, 3)); pos = np.zeros((n, 3)); S = np.zeros((n, 3, 3)); J = {}
        for i, k in enumerate(R.names):
            p = R.par[i]; r = P.get(k); L = np.eye(3) if r is None else r if isinstance(r, np.ndarray) else HU.rot(*r); d = R.t[i] - R.h[i]; d = d / (np.linalg.norm(d) + 1e-9); a, th = st.get(k, (1.0, 1.0)); S[i] = th * np.eye(3) + (a - th) * np.outer(d, d)
            if p < 0: Rw[i] = L; pos[i] = R.h[i]
            else: Rw[i] = Rw[p] @ L; pos[i] = pos[p] + Rw[p] @ S[p] @ (R.h[i] - R.h[p])
            J[k] = (pos[i], pos[i] + Rw[i] @ S[i] @ (R.t[i] - R.h[i]))
        return J, Rw
    def grip(s, sd, c, sp=0.0, th=(0, 0, 0)):
        """fingers: c = (first, second, third joint) in degrees or four of them"""
        R = s.rig; h = lambda k: R.h[R.i[k]]; lx = h(f'finger2-1.{sd}') - h(f'finger5-1.{sd}'); lx /= np.linalg.norm(lx); mid = h(f'finger3-1.{sd}') - h(f'wrist.{sd}'); pal = np.cross(lx, mid); c = [c] * 4 if not hasattr(c[0], '__len__') else c; sg = 1 if sd == 'L' else -1; out = {}; nn = pal / np.linalg.norm(pal)
        for i in range(4):
            for j in range(3): out[f'finger{i + 2}-{j + 1}.{sd}'] = FL.turn(lx, math.radians(c[i][j]) * GS[0] * sg) @ (FL.turn(nn, math.radians(sp * (1.5 - i))) if j == 0 else np.eye(3))
        for j in range(3): out[f'finger1-{j + 1}.{sd}'] = FL.turn(mid / np.linalg.norm(mid), math.radians(th[j]) * sg) @ (FL.turn(nn, math.radians(th[3]) * sg) if j == 0 and len(th) > 3 else np.eye(3))
        return out
    def reach(s, P, W, wrist, tip=None, elbow=None, sd='L', stretch=None, x0=(0, 20, 0, 20, 0, 0, 0, 0), it=60, palm=None):
        """turn shoulder, elbow and wrist until the hand is at the place 'wrist' and the middle finger points to 'tip' (world); elbow = a place the elbow likes"""
        from scipy.optimize import least_squares
        Wi = np.linalg.inv(W); w = lambda p: (Wi @ np.r_[np.asarray(p, float), 1])[:3]; tw = w(wrist); tt = None if tip is None else w(tip); te = None if elbow is None else w(elbow); P = dict(P); sg = 1 if sd == 'L' else -1
        def put(x): q = dict(P); q[f'upperarm01.{sd}'] = (x[0], sg * x[1], sg * x[2]); q[f'lowerarm01.{sd}'] = (x[3], sg * x[4], sg * x[5]); q[f'wrist.{sd}'] = (x[6], sg * x[7], 0); return q
        def err(x):
            J, _ = s.fk(put(x), stretch); e = list((J[f'wrist.{sd}'][0] - tw) * 3); 
            if tt is not None: d = J[f'finger3-1.{sd}'][0] - J[f'wrist.{sd}'][0]; d /= np.linalg.norm(d); g = tt - tw; g /= np.linalg.norm(g); e += list((d - g) * 2.0)
            if te is not None: e += list((J[f'lowerarm01.{sd}'][0] - te) * .25)
            if palm is not None: g_ = lambda q: J[f'finger{q}-1.{sd}'][0]; n_ = -sg * np.cross(g_(2) - g_(5), g_(3) - J[f'wrist.{sd}'][0]); n_ /= np.linalg.norm(n_) + 1e-9; pw = Wi[:3, :3] @ np.asarray(palm, float); pw /= np.linalg.norm(pw); e += list((n_ - pw) * 1.2)
            return np.r_[e, np.asarray(x) * .002]
        r = least_squares(err, x0, max_nfev=it); q = put(r.x); J, _ = s.fk(q, stretch); print('reach', sd, 'miss', round(float(np.linalg.norm(J[f'wrist.{sd}'][0] - tw)) * WK, 2), r.x.round(0).tolist(), flush=True); return q
    def facing(s, P, W, to, roll=0.0, side=0.0, nod=0.0, keys=('head',), stretch=None):
        """turn the head to the place 'to' (world); roll = how far it is laid on its side (degrees), side / nod = how far it looks past the place"""
        from scipy.optimize import least_squares
        P = dict(P); i = s.rig.i['head']; x0 = np.concatenate([np.array(P.get(k, (0, 0, 0)), float) for k in keys]); Rk = W[:3, :3] / np.linalg.norm(W[:3, 0])
        def put(x): q = dict(P); q.update({k: tuple(x[3 * j:3 * j + 3]) for j, k in enumerate(keys)}); return q
        def aim(x):
            J, Rw = s.fk(put(x), stretch); M = Rk @ Rw[i]; h = (W @ np.r_[J['head'][0], 1])[:3]; d = np.asarray(to, float) - h; d /= np.linalg.norm(d); r = np.cross(d, (0, 0, 1.0)); r /= np.linalg.norm(r); u = np.cross(r, d); a, b, c = (math.radians(v) for v in (roll, side, nod)); f = d * math.cos(b) * math.cos(c) + r * math.sin(b) + u * math.sin(c); f /= np.linalg.norm(f); up = u * math.cos(a) + r * math.sin(a); up = up - f * (up @ f); up /= np.linalg.norm(up); return M @ np.array((0, -1.0, 0)), M @ np.array((0, 0, 1.0)), f, up
        def err(x): a, b, f, up = aim(x); return np.r_[(a - f) * 2, (b - up) * 1.5, (x - x0) * .0006]
        r = least_squares(err, x0, max_nfev=80); a, b, f, up = aim(r.x); print('facing', round(float(a @ f), 3), 'up', round(float(b @ up), 3), r.x.round(0).tolist(), flush=True); return put(r.x)
GS = [1.0]
def rotm(rx=0.0, ry=0.0, rz=0.0): return HU.rot(rx, ry, rz)
def mixp(A, B, u):
    """a pose between two poses"""
    o = {}
    for k in set(A) | set(B):
        a, b = A.get(k, (0, 0, 0)), B.get(k, (0, 0, 0)); im = isinstance(a, np.ndarray) or isinstance(b, np.ndarray)
        if im: a = a if isinstance(a, np.ndarray) else HU.rot(*a); b = b if isinstance(b, np.ndarray) else HU.rot(*b); q = a * (1 - u) + b * u; U, _, Vt = np.linalg.svd(q); o[k] = U @ Vt
        else: o[k] = tuple(np.array(a, float) * (1 - u) + np.array(b, float) * u)
    return o
def neck(J, headM, m, name='lidneck', r=.30, down=.9, seed=5):
    """a long neck with far too many vertebrae, from the chest into the head"""
    a, b, c, e = (np.array(J[k][0], float) for k in ('spine01', 'neck01', 'neck02', 'neck03')); h = np.array(J['head'][0], float); H = np.asarray(headM); z = H[:3, 2] / np.linalg.norm(H[:3, 2]); q = H[:3, 3] - z * .10; P = [b + (a - b) * .35, b, c, e, h, q]; L = FL.curve(P, 10)[2]; o = FL.Limb(name, m, L, r=r, joints=np.arange(.35, L - .3, .36), kind='finger', seed=seed, tip=False, nu=72, taper=.86, sc=2.6); o.pose(P, up=tuple(H[:3, 1])); return o.o
def nails(b, W, m, k=WK, name='lidnail'):
    """long yellow nails on every finger"""
    out = []; R = b.rig
    for sd in 'LR':
        h = lambda q: R.h[R.i[q]]; lx = h(f'finger2-1.{sd}') - h(f'finger5-1.{sd}'); mid = h(f'finger3-1.{sd}') - h(f'wrist.{sd}'); up0 = np.cross(lx, mid) * (1 if sd == 'L' else -1); up0 /= np.linalg.norm(up0)
        for i in range(1, 6):
            nm = f'finger{i}-3.{sd}'; j = R.i[nm]; p0, p1 = (np.array(q) for q in b.J[nm]); t = p1 - p0; t /= np.linalg.norm(t); u = W[:3, :3] @ R.Rw[j] @ (up0 if i > 1 else lx / np.linalg.norm(lx) * (1 if sd == 'L' else 1)); u = u - t * (u @ t); u /= np.linalg.norm(u) + 1e-9; w = .062 * k / .68; o = CO.nail_obj(f'{name}{sd}{i}', w, w * 1.7, w * 1.5, 40 + i + (9 if sd == 'R' else 0), m); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2] = np.cross(t, u), t, u; M[:3, 3] = p1 - t * w * .9 + u * w * .62; o.matrix_world = Matrix(M.tolist()); out.append(o)
    return out
# ---------------------------------------------------------------- too much skin: it hangs from the chest and the arms down to the floor
def gown(b, keys, z0=4.75, nu=120, nv=100, flare=1.4, hold=34, step=22, lo=0.0, extra=1.10, seed=3, save=None, train=.0, stiff=.12, length=None):
    """real cloth physics: keys = [(pose, W), ...] from standing to the last pose; b = a coarse body (levels=1). A tube of skin starts on the chest and falls to the floor, then the body moves"""
    sc = bpy.context.scene; r0 = b.r0; XK = [b.points(P, None, W) + 0.0 for P, W in keys]; ph = np.linspace(0, 2 * PI, nu, endpoint=False); z_ = z0 + .22 * np.sin(ph * 3 + 1) + .14 * np.sin(ph * 7 + 2); a = np.arctan2(r0[:, 0], -(r0[:, 1] + .15)); band = (np.abs(r0[:, 2] - z0) < .9) & (np.abs(r0[:, 0]) < 1.62); ib = np.nonzero(band)[0]; WT = []
    for p, z in zip(ph, z_): d = np.abs((a[ib] - p + PI) % (2 * PI) - PI); w = np.exp(-(d / .10) ** 2 - ((r0[ib, 2] - z) / .12) ** 2) + 1e-12; WT.append(w / w.sum())
    WT = np.array(WT); RK = [WT @ X[ib] for X in XK]; R = RK[0]; c = R.mean(0); V = []; back = np.clip(-np.cos(ph), 0, 1)
    for j in range(nv):
        v = j / (nv - 1); H = (c[2] - lo) * (extra + train * back * S01(v * 1.5)) if length is None else length * (1 + train * back * S01(v * 1.5)); f = 1 + (flare - 1) * S01(v * 1.4); d = R - c; h = v * H; z = R[:, 2] * (1 - v) + c[2] * v - h; ov = np.maximum(0, lo + .06 - z); zz = np.maximum(z, lo + .06 + .02 * np.sin(ph * 7 + j)); rad = np.linalg.norm(d[:, :2], axis=1)[:, None] + 1e-6; dr = d[:, :2] / rad; V.append(np.c_[c[:2] + d[:, :2] * f + dr * ((.03 + .45 * v) * (j > 0) + ov[:, None] * .9), zz])
    V = np.concatenate(V); F = [(j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i) for j in range(nv - 1) for i in range(nu)]; me = D.meshes.new('gown_c'); me.from_pydata(V.tolist(), [], F); o = D.objects.new('gown_c', me); sc.collection.objects.link(o); g = o.vertex_groups.new(name='pin'); g.add(list(range(nu)), 1.0, 'REPLACE'); g.add(list(range(nu, 2 * nu)), .7, 'REPLACE')
    bo = FL.quads('gown_b', XK[0].astype(np.float32), b.F, D.materials[0]); nK = len(keys); T_ = [1 + 12] + [13 + step * k for k in range(1, nK)] if nK > 1 else [1]; frames = T_[-1] + hold
    def anim(ob, S):
        ob.shape_key_add(name='Basis')
        for k in range(1, nK):
            q = ob.shape_key_add(name=f'k{k}'); q.data.foreach_set('co', S[k].astype(np.float32).ravel())
            for m_, t in enumerate(T_): q.value = 1.0 if m_ == k else 0.0; q.keyframe_insert('value', frame=t)
            q.value = 0.0; q.keyframe_insert('value', frame=1)
    if nK > 1:
        S = [None]
        for k in range(1, nK): W_ = V.copy(); W_[:nu] = RK[k]; W_[nu:2 * nu] = RK[k] + (V[nu:2 * nu] - V[:nu]); S.append(W_)
        anim(o, S); anim(bo, [None] + XK[1:])
    bo.modifiers.new('col', 'COLLISION'); bo.collision.thickness_outer = .03; bo.collision.cloth_friction = 12; fm = D.meshes.new('flc'); fm.from_pydata([(-90, -90, lo), (90, -90, lo), (90, 90, lo), (-90, 90, lo)], [], [(0, 1, 2, 3)]); fl = D.objects.new('flc', fm); sc.collection.objects.link(fl); fl.modifiers.new('col', 'COLLISION'); fl.collision.thickness_outer = .03; fl.collision.cloth_friction = 30
    cl = o.modifiers.new('cloth', 'CLOTH'); st = cl.settings; st.quality = 7; st.mass = .35; st.tension_stiffness = 14; st.compression_stiffness = 10; st.shear_stiffness = 4; st.bending_stiffness = stiff; st.air_damping = 1.2; st.vertex_group_mass = 'pin'; cl.collision_settings.distance_min = .035; cl.collision_settings.collision_quality = 3; cl.collision_settings.use_self_collision = False; cl.point_cache.frame_start = 1; cl.point_cache.frame_end = frames; f0 = sc.frame_current
    for f in range(1, frames + 1): sc.frame_set(f)
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); P = np.empty(len(e.data.vertices) * 3, np.float32); e.data.vertices.foreach_get('co', P); P = P.reshape(-1, 3); sc.frame_set(f0); [D.objects.remove(q) for q in (o, bo, fl)]
    if save: np.savez_compressed(save, P=P, nu=nu, nv=nv)
    return P, nu, nv
def cover(P, nu, nv, m, name='lidgown', seed=3, thick=.035, lv=1):
    """points of the cloth -> a sheet of skin with veins, folds, and a torn edge"""
    F = np.array([(j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i) for j in range(nv - 1) for i in range(nu)], np.int32); rest = np.stack([np.tile(np.cos(np.linspace(0, 2 * PI, nu, endpoint=False)) * 6, nv), np.tile(np.sin(np.linspace(0, 2 * PI, nu, endpoint=False)) * 6, nv), -np.repeat(np.arange(nv), nu) * .42], 1); q, F2 = HU.subdivide(np.stack([P, rest], -1), F, lv); P2, r2 = q[..., 0], q[..., 1]; k = HSX / WK; V = (P2 * k).astype(np.float32); F2 = F2.astype(np.int32); ln = np.zeros_like(V); ln[:, 2] = 1; Y, A = FL.skin(V, F2, s=.8, seed=seed, lines=ln); A[:, 2] = np.clip(A[:, 2] * 1.7 + .8 * SC.ridge(V * .55 + 5, .42, 1.5) * S01(SC.noise(V * .5 + 3, .30, 2) * 2.4 + .3), 0, 1.6); A[:, 4] = np.clip(A[:, 4] + .55 * S01(SC.noise(r2.astype(np.float32), .22, 3) * 2.2 - .1), 0, 1); A[:, 3] *= .38; n0 = SC.noise(r2.astype(np.float32), .8, 3); edge = -r2[:, 2] / (.42 * (nv - 1)); keep = edge < .965 + .03 * n0; A[:, 4] = np.clip(A[:, 4] + .5 * S01((edge - .86) / .12), 0, 1); f = F2[keep[F2].all(1)]; o = FL.quads(name, Y / k, f, m); FL._attr(o.data, A, r2 * 1.0); sd = o.modifiers.new('th', 'SOLIDIFY'); sd.thickness = thick; sd.offset = 0; return o
