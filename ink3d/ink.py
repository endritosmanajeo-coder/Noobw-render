# ink.py - drives the ink engine: camera, light, actors with real human movements, the city, faces
import ctypes as C, numpy as np, os, sys, math, random, time; sys.path.insert(0, '/home/claude/p47'); from math import sin, cos, pi, atan2, hypot
import toon as T2; from toon import skia, cv2, ease, outc, inc, back, seg, lerp, mix, noise, cl, blob, poly, oval, rr, RAW, PLUS, MULT, SCREEN, grad, INK, text, post
import sets as ST; import model; from model import BN, BI, J1 as J0, PAR, F
os.chdir('/home/claude/p48'); H_ = '/home/claude/p48/'
if not os.path.exists('libink.so') or os.path.getmtime('libink.so') < os.path.getmtime('ink.c'): os.system('gcc -O3 -march=native -ffast-math -funroll-loops -shared -fPIC -o libink.tmp ink.c -lm && mv libink.tmp libink.so')
lib = C.CDLL(H_ + 'libink.so'); VP = C.c_void_p; ap = lambda a: VP(a.ctypes.data); A3 = C.c_float * 3
class LP(C.Structure): _fields_ = [(n, A3) for n in ('sun', 'suncol', 'amb', 'shade', 'rim', 'rimd', 'fog', 'ink')] + [(n, C.c_float) for n in ('fogd', 'fogh', 'rimk', 'hatch', 'lw', 'expo', 'time', 'wet')] + [('pl', (C.c_float * 7) * 8), ('npl', C.c_int)]
class OBJ(C.Structure): _fields_ = [('c', A3 * 16), ('ax', C.c_float), ('ay', C.c_float), ('sc', C.c_float), ('flash', C.c_float), ('tex', VP), ('tw', C.c_int), ('th', C.c_int), ('u0', C.c_float), ('v0', C.c_float), ('u1', C.c_float), ('v1', C.c_float), ('glow', C.c_float)]
assert lib.szL() == C.sizeof(LP) and lib.szO() == C.sizeof(OBJ)
nrm = lambda v: np.asarray(v, float) / (np.linalg.norm(v) + 1e-12); c3 = lambda c: A3(*[q / 255. for q in c])
# ---------- turning numbers
def qm(q): w, x, y, z = np.moveaxis(q, -1, 0); return np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)], -1), np.stack([2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)], -1), np.stack([2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)], -1)], -2)
def mq(m):
    m = np.asarray(m); t = m[..., 0, 0] + m[..., 1, 1] + m[..., 2, 2]; q = np.stack([1 + t, 1 + m[..., 0, 0] - m[..., 1, 1] - m[..., 2, 2], 1 - m[..., 0, 0] + m[..., 1, 1] - m[..., 2, 2], 1 - m[..., 0, 0] - m[..., 1, 1] + m[..., 2, 2]], -1); k = np.argmax(q, -1); a = m[..., 2, 1] - m[..., 1, 2], m[..., 0, 2] - m[..., 2, 0], m[..., 1, 0] - m[..., 0, 1]; b = m[..., 0, 1] + m[..., 1, 0], m[..., 0, 2] + m[..., 2, 0], m[..., 1, 2] + m[..., 2, 1]
    c = np.stack([np.stack([1 + t, *a], -1), np.stack([a[0], q[..., 1], b[0], b[1]], -1), np.stack([a[1], b[0], q[..., 2], b[2]], -1), np.stack([a[2], b[1], b[2], q[..., 3]], -1)], -2); o = np.take_along_axis(c, k[..., None, None], -2)[..., 0, :]; return o / np.linalg.norm(o, axis=-1, keepdims=True)
def qmul(a, b): w, x, y, z = np.moveaxis(a, -1, 0); W, X, Y, Z = np.moveaxis(b, -1, 0); return np.stack([w * W - x * X - y * Y - z * Z, w * X + x * W + y * Z - z * Y, w * Y - x * Z + y * W + z * X, w * Z + x * Y - y * X + z * W], -1)
def ax(a, t): a = nrm(a); return np.array([cos(t / 2), *(a * sin(t / 2))])
def nl(a, b, k): s = np.sign((a * b).sum(-1, keepdims=True)); s[s == 0] = 1; o = a * (1 - k) + b * s * k; return o / np.linalg.norm(o, axis=-1, keepdims=True)
def a2b(a, b): a, b = nrm(a), nrm(b); v = np.cross(a, b); c = a @ b; q = np.array([1 + c, *v]); return q / np.linalg.norm(q)
R1 = lambda axis, a: qm(ax(axis, a)[None])[0]
# ---------- real human movements
MAP = dict(hips='Hips', spine='Spine', chest='Spine1', neck='Neck1', head='Head', claL='LeftShoulder', armL='LeftArm', foreL='LeftForeArm', handL='LeftHand', claR='RightShoulder', armR='RightArm', foreR='RightForeArm', handR='RightHand', thiL='LeftUpLeg', shiL='LeftLeg', footL='LeftFoot', thiR='RightUpLeg', shiR='RightLeg', footR='RightFoot')
OFF = np.array([J0[b] - (J0[PAR[b]] if b in PAR else J0[b] * 0) for b in BN]); PI = [BI[PAR[b]] if b in PAR else -1 for b in BN]
class Clip:
    C_ = {}
    def __new__(cls, n):
        if n not in cls.C_: o = super().__new__(cls); o.load(n); cls.C_[n] = o
        return cls.C_[n]
    def load(s, n):
        fn = H_ + f'bvh/{n}.npz'; 
        if os.path.exists(fn): d = np.load(fn); s.q, s.root, s.dt = d['q'], d['r'], float(d['dt']); s.dur = len(s.q) * s.dt; return
        p = H_ + f'bvh/{n}.bvh'; p = p if os.path.exists(p) else f'/home/claude/noobw-render/assets/mocap/{n}.bvh'; head, mo = open(p).read().split('MOTION'); tk = head.split(); nm, par, off, ch, st, i = [], [], [], [], [], 0
        while i < len(tk):
            t = tk[i]
            if t in ('ROOT', 'JOINT'): nm.append(tk[i + 1]); par.append(st[-1] if st else -1); st.append(len(nm) - 1); ch.append([]); off.append(None); i += 2; continue
            if t == 'End': nm.append(nm[st[-1]] + '_e'); par.append(st[-1]); st.append(len(nm) - 1); ch.append([]); off.append(None); i += 2; continue
            if t == 'OFFSET': off[st[-1]] = [float(q) for q in tk[i + 1:i + 4]]; i += 4; continue
            if t == 'CHANNELS': k = int(tk[i + 1]); ch[st[-1]] = tk[i + 2:i + 2 + k]; i += 2 + k; continue
            if t == '}': st.pop()
            i += 1
        l = mo.strip().split('\n'); s.dt = float(l[1].split()[2]); D = np.array([r.split() for r in l[2:] if r.strip()], float); stp = max(1, int(round(1 / 60 / s.dt))); D = D[::stp]; s.dt *= stp; n_ = len(D); G, root, c = {}, None, 0
        for j, a in enumerate(nm):
            R = np.tile([1., 0, 0, 0], (n_, 1))
            for q in ch[j]:
                v = D[:, c]; c += 1
                if q.endswith('position'): root = np.zeros((n_, 3)) if root is None else root; root[:, 'XYZ'.index(q[0])] = v if par[j] < 0 else root[:, 'XYZ'.index(q[0])]
                else: h = np.radians(v) / 2; e = np.zeros((n_, 4)); e[:, 0] = np.cos(h); e[:, 1 + 'XYZ'.index(q[0])] = np.sin(h); R = qmul(R, e)
            G[a] = R if par[j] < 0 else qmul(G[nm[par[j]]], R)
        o = {a: np.array(q) for a, q in zip(nm, off)}; sc = (np.linalg.norm(J0['shiL'] - J0['thiL']) + np.linalg.norm(J0['footL'] - J0['shiL'])) / (np.linalg.norm(o['LeftLeg']) + np.linalg.norm(o['LeftFoot'])); Q = np.zeros((n_, 19, 4)); nx = dict(armL='foreL', foreL='handL', thiL='shiL', shiL='footL', armR='foreR', foreR='handR', thiR='shiR', shiR='footR')
        for b in BN: m = MAP[b]; A = a2b(J0[nx[b]] - J0[b], o[MAP[nx[b]]]) if b in nx else a2b(J0['handL' if b[-1] == 'L' else 'handR'] - J0['foreL' if b[-1] == 'L' else 'foreR'], o['LeftHand' if b[-1] == 'L' else 'RightHand']) if b[:4] == 'hand' else np.array([1., 0, 0, 0]); Q[:, BI[b]] = qmul(G[m], np.tile(A, (n_, 1)))
        s.q = Q.astype(F); s.root = (root * sc).astype(F); X = np.array([fk(s.q[i], s.root[i])[0][[BI['footL'], BI['footR']], 1].min() for i in range(0, n_, 3)]); s.root[:, 1] -= np.percentile(X, 12) - .085; s.root[:, [0, 2]] -= s.root[0, [0, 2]]; s.dur = n_ * s.dt; np.savez(fn, q=s.q, r=s.root, dt=s.dt)
    def at(s, t, mirror=0):                                                                    # picture 0 of every recording is the actor with his arms out: never show it
        x = cl(t / s.dt, 1., len(s.q) - 1.001); i = int(x); k = x - i; q = nl(s.q[i], s.q[i + 1], k); r = s.root[i] * (1 - k) + s.root[i + 1] * k
        if mirror: q = q[MI] * np.array([1, 1, -1, -1]); r = r * np.array([-1, 1, 1])
        return q, r.astype(float)
    def yaw(s, t): f = qm(s.at(t)[0][None, 0])[0][:, 2]; return atan2(f[0], f[2])
MI = [BI[b[:-1] + ('R' if b[-1] == 'L' else 'L')] if b[-1] in 'LR' and b not in () and b[:-1] in ('cla', 'arm', 'fore', 'hand', 'thi', 'shi', 'foot') else BI[b] for b in BN]
def fk(q, root):                                                                            # bones -> where every joint is
    R = qm(q); p = np.zeros((19, 3))
    for i in range(19): p[i] = root if PI[i] < 0 else p[PI[i]] + R[PI[i]] @ OFF[i]
    return p, R
def place(q, r, pos=(0, 0, 0), yaw=0., pivot=None, size=1.):                                          # put a movement somewhere, turned
    y = ax((0, 1, 0), yaw); q2 = qmul(np.tile(y, (19, 1)), q); r = np.array(r, float); pv = np.array([r[0], 0, r[2]]) if pivot is None else np.array(pivot); return q2, qm(y[None])[0] @ (r - pv) * size + np.array(pos, float)
def mixp(a, b, k): return nl(a[0], b[0], k), a[1] * (1 - k) + b[1] * k
def bend(q, **k):                                                                          # extra turns of single bones and everything behind them: bend(q, armL=((x,y,z), angle))
    q = q.copy()
    for b, (a, t) in k.items():
        e = ax(a, t); S = {BI[b]}; [S.add(i) for i in range(19) if PI[i] in S]; S = sorted(S); q[S] = qmul(np.tile(e, (len(S), 1)), q[S])
    return q
def look(q, r, target, k=.85, lim=1.1):                                                       # turns the head towards something
    p, R = fk(q, r); d = nrm(np.array(target, float) - p[BI['head']] - np.array([0, .12, 0])); f_ = R[BI['head']][:, 2]; ang = math.acos(cl(float(f_ @ d), -1, 1)); a = np.cross(f_, d); a = a if np.linalg.norm(a) > 1e-6 else np.array([0, 1., 0]); t = min(ang, lim) * k; return bend(bend(q, neck=(a, t * .35)), head=(a, t * .65))
# ---------- somebody
FX0, FX1, FY0, FY1 = -.16, .16, 1.46, 1.78
class Actor:
    n = 0
    def __init__(s, col, hood=True, h=.0105, size=1., seed=0): s.g = model.human(h, hood); s.col, s.size = col, size; s.face = None; s.flash = 0.; s.seed = seed; s.tails = [Tail(s, i) for i in range(2)] if col.get('scarf') else []; s.hl = s.hr = 'fist'; s.buf = {}; s.hide = ()
    def set(s, q, r): s.q, s.root = q, np.array(r, float); s.p, s.R = fk(q, np.zeros(3)); s.p = s.p * s.size + s.root * np.array([1, 1, 1]); s.M = np.concatenate([s.R * s.size, (s.p - np.einsum('ijk,ik->ij', s.R * s.size, np.array([J0[b] for b in BN])))[:, :, None]], 2).astype(F).copy(); s.done = 0
    def bone(s, b, off=(0, 0, 0)): i = BI[b]; return s.M[i][:, :3] @ (J0[b] + np.array(off)) + s.M[i][:, 3]
    def skin(s):
        if s.done: return
        s.out = []
        for key, g in [('b', s.g)] + [(k, s.g['hands'][k]) for k in (s.hl + 'L', s.hr + 'R')]:
            if key not in s.buf: s.buf[key] = np.empty_like(g['v']), np.empty_like(g['n'])
            v, n = s.buf[key]; lib.skin(len(g['v']), ap(g['v']), ap(g['n']), ap(g['bi']), ap(g['bw']), ap(s.M), ap(v), ap(n)); s.out.append((g, v, n))
        for t in s.tails: g = t.mesh(); s.out.append((g, g['v'], g['n']))
        s.done = 1
class Tail:                                                                                 # one end of the scarf: hangs, flies, follows
    def __init__(s, a, i, n=22, ln=1.25): s.a, s.i, s.n, s.ln = a, i, n, ln * (1. if i == 0 else .82); s.x = None
    def anchor(s): a = s.a; return a.bone('neck', ((.035 if s.i == 0 else -.03), .02, -.085)), a.R[BI['chest']]
    def step(s, dt, wind=(0, 0, 0), t=0., g=-7.):
        p0, R = s.anchor(); z = s.a.size; d = s.ln * z / s.n
        if s.x is None: s.x = np.array([p0 + np.array([0, -d * i * .8, -d * i * .6]) for i in range(s.n + 1)]); s.o = s.x.copy()
        w = np.array(wind, float); u = np.linspace(0, 1, s.n + 1)[:, None]; k = np.arange(s.n + 1); fl = np.stack([np.sin(t * 9 + k * .55 + s.i * 2) * .5, np.sin(t * 7.3 + k * .42 + s.i) * .55, np.cos(t * 8.1 + k * .5 + 1 + s.i) * .4], 1) * (np.linalg.norm(w) * .38 + .3); v = (s.x - s.o); s.o = s.x.copy(); acc = np.array([0, g * z, 0]) + (w - v / max(dt, 1e-3) * .9) * 2.6 + fl * u * 3.2; s.x = s.x + v * .965 + acc * dt * dt; s.x[0] = p0; s.x[1] = p0 + R @ np.array([(.25 if s.i == 0 else -.25), -.25, -.93]) * d
        c, rad = s.a.bone('chest', (0, .02, -.0)), .155 * z; c2 = s.a.bone('hips', (0, .02, 0))
        for _ in range(9):
            e = s.x[1:] - s.x[:-1]; l = np.linalg.norm(e, axis=1, keepdims=True) + 1e-9; q = e * (1 - d / l) * .5; q[0] *= 0; s.x[1:] -= q; s.x[:-1] += q; s.x[0] = p0
            for cc in (c, c2, (c + c2) / 2): e = s.x[2:] - cc; l = np.linalg.norm(e, axis=1, keepdims=True); s.x[2:] += np.where(l < rad, e / (l + 1e-9) * (rad - l), 0)
        s.x[:, 1] = np.maximum(s.x[:, 1], .02)
    def mesh(s):
        x = s.x; n = s.n; T = np.gradient(x, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; side = s.a.R[BI['chest']][:, 0]; V, N, R_ = [], [], []; w = .080 * s.a.size; x = x.copy(); u_ = np.linspace(0, 1, n + 1); sp = min(1., float(np.linalg.norm(x[-1] - x[0])) / (s.ln * s.a.size)); L_ = nrm(np.cross(nrm(x[-1] - x[0]), (.2, 1, .1))); x += np.outer(np.sin(T2.G.t * 8.5 - u_ * 8.5 + s.i * 1.7) * u_ * .13 * sp, np.array([0, 1., 0])) * s.a.size + np.outer(np.sin(T2.G.t * 6.7 - u_ * 7 + s.i) * u_ * .10 * sp, L_) * s.a.size; T = np.gradient(x, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
        b0 = s.a.R[BI['chest']][:, 0]; k0 = abs(float(np.mean(T[1:8], 0) @ b0)) ** 2; side = nrm(b0 * (1 - k0) + np.array([.15, 1., .35]) * k0)
        for i in range(n + 1): u = side - T[i] * (T[i] @ side); u /= np.linalg.norm(u) + 1e-9; tw = .5 * sin(i * .35 + s.i * 2 + T2.G.t * 3) * i / n; m = np.cross(T[i], u); u2 = u * cos(tw) + m * sin(tw); m = np.cross(T[i], u2); side = u; ww = w * (.62 + .5 * min(1, i / n * 2.2)); V += [x[i] - u2 * ww, x[i] - u2 * ww * .33 + m * ww * .22, x[i] + u2 * ww * .33 - m * ww * .12, x[i] + u2 * ww]; N += [m, m, m, m]; R_ += [(q, i / n * s.ln + s.i * .1, s.i) for q in (-1, -.33, .33, 1)]
        f = [(i * 4 + j, i * 4 + j + 1, i * 4 + j + 4) for i in range(n) for j in range(3)] + [(i * 4 + j + 1, i * 4 + j + 5, i * 4 + j + 4) for i in range(n) for j in range(3)]; V = np.array(V, F); N = np.array(N, F); m = len(V); f = np.array(f, np.int32); o = N * .006 * s.a.size
        return dict(v=np.concatenate([V + o, V - o]).copy(), n=np.concatenate([N, -N]).copy(), r=np.array(R_ * 2, F), f=np.ascontiguousarray(np.concatenate([f, f[:, [0, 2, 1]] + m]).astype(np.int32)), m=np.full(len(f) * 2, 8, np.uint8), p=np.full(len(f) * 2, 23 + s.i, np.uint8), two=1)
# ---------- boxes, pipes and such
class Mesh:
    def __init__(s): s.V, s.N, s.R, s.F_, s.M_, s.P_ = [], [], [], [], [], []; s.k = 0
    def add(s, v, n, f, m, p=0, r=None): v = np.asarray(v, F); s.V.append(v); s.N.append(np.asarray(n, F)); s.R.append(v if r is None else np.asarray(r, F)); s.F_.append(np.asarray(f, np.int32) + s.k); s.M_.append(np.full(len(f), m, np.uint8)); s.P_.append(np.full(len(f), p % 32, np.uint8)); s.k += len(v); return s
    def box(s, c, h, m, yaw=0., p=0, top=None, R=None):
        c, h = np.array(c, float), np.array(h, float); R = R1((0, 1, 0), yaw) if R is None else R
        for a in range(3):
            for q in (-1, 1): n = np.zeros(3); n[a] = q; u, w = np.zeros(3), np.zeros(3); u[(a + 1) % 3] = 1; w[(a + 2) % 3] = 1; P_ = np.array([(n + u * i + w * j) * h for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); f = [(0, 1, 2), (0, 2, 3)] if q > 0 else [(0, 2, 1), (0, 3, 2)]; s.add(P_ @ R.T + c, np.tile(R @ n, (4, 1)), f, top if top is not None and a == 1 and q > 0 else m, p + 0, P_ + c)
        return s
    def cyl(s, c, r, h, m, n=14, p=0, r2=None, cap=True):                                       # upright
        r2 = r if r2 is None else r2; a = np.linspace(0, 2 * pi, n + 1); c = np.array(c, float); S, Q = np.sin(a), np.cos(a); v = np.concatenate([np.stack([S * r, a * 0, Q * r], 1), np.stack([S * r2, a * 0 + h, Q * r2], 1)]) + c; nn = np.tile(np.stack([S, a * 0 + (r - r2) / h, Q], 1), (2, 1)); rr_ = np.stack([np.tile(a * max(r, r2), 2), v[:, 1], np.zeros(2 * n + 2)], 1); f = [(i, i + 1, i + n + 1) for i in range(n)] + [(i + 1, i + n + 2, i + n + 1) for i in range(n)]; s.add(v, nn, f, m, p, rr_)
        if cap: v = np.concatenate([[[0, h, 0]], np.stack([S * r2, a * 0 + h, Q * r2], 1)]) + c; s.add(v, np.tile([0, 1, 0], (n + 2, 1)), [(0, i + 1, i + 2) for i in range(n)], m, p + 1)
        return s
    def pipe(s, a, b, r, m, n=8, p=0): a, b = np.array(a, float), np.array(b, float); d = nrm(b - a); u = nrm(np.cross(d, (0, 1, 0) if abs(d[1]) < .9 else (1, 0, 0))); w = np.cross(d, u); an = np.linspace(0, 2 * pi, n + 1); q = np.outer(np.cos(an), u) + np.outer(np.sin(an), w); v = np.concatenate([a + q * r, b + q * r]); f = np.array([(i, i + 1, i + n + 1) for i in range(n)] + [(i + 1, i + n + 2, i + n + 1) for i in range(n)]); t = np.cross(v[f[0, 1]] - v[f[0, 0]], v[f[0, 2]] - v[f[0, 0]]) @ q[0]; return s.add(v, np.tile(q, (2, 1)), f if t > 0 else f[:, [0, 2, 1]], m, p)
    def done(s): return dict(v=np.ascontiguousarray(np.concatenate(s.V)), n=np.ascontiguousarray(np.concatenate(s.N)), r=np.ascontiguousarray(np.concatenate(s.R)), f=np.ascontiguousarray(np.concatenate(s.F_)), m=np.concatenate(s.M_), p=np.concatenate(s.P_))
# ---------- the picture
class View:
    def __init__(s, w=1920, h=1080, ss=2, sm=2048): lib.init(w, h, ss, sm); s.w, s.h, s.ss = w, h, ss; s.a = np.zeros((h, w, 4), np.uint8); s.d = np.zeros((h, w), F); s.sk = np.zeros((h, w, 4), np.uint8); s.surf = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(w, h, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), s.a, w * 4); s.c = s.surf.getCanvas(); s.space = None
    def cam(s, eye, look, fov=40., roll=0.): eye, look = np.array(eye, float), np.array(look, float); z = nrm(look - eye); x = nrm(np.cross(z, (0, 1, 0))); y = np.cross(x, z); c, q = cos(roll), sin(roll); x, y = x * c + y * q, y * c - x * q; s.R = np.array([x, y, z], F); s.eye = eye.astype(F); s.f = s.h * .5 / math.tan(math.radians(fov) / 2); lib.camera(ap(np.ascontiguousarray(s.R)), ap(s.eye), C.c_float(s.f))
    def pt(s, p): v = s.R @ (np.array(p, float) - s.eye); return (s.w / 2 + s.f * v[0] / max(v[2], .05), s.h / 2 - s.f * v[1] / max(v[2], .05), v[2])
    def see(s, p, r=.15): x, y, z = s.pt(p); return 0 if z < .1 else 1 if not (0 <= x < s.w and 0 <= y < s.h) else float(s.d[int(y), int(x)] <= 1 / max(z - r, .05))
    def draw(s, lp, world, actors, sky, center=(0, 1, 0), ext=6.):
        sun = np.array(list(lp.sun), float); z = nrm(sun); x = nrm(np.cross((0, 1, 0), z)); y = np.cross(z, x); c = np.array(center, float); M = np.array([[*(x / ext), -(x @ c) / ext], [*(y / ext), -(y @ c) / ext], [*z, -(z @ c)]], F); lib.sclear(ap(np.ascontiguousarray(M))); lib.clear(); n = 1 + len(world) + len(actors); O = (OBJ * (n + 1))(); k = 1
        for a in actors:
            a.face is None and hasattr(a, 'fk_') and a.look(); a.skin(); o = O[k]; [setattr_c(o, i, q) for i, q in a.col['pal'].items()]; u = s.pt(a.p[1]); o.ax, o.ay = u[0], u[1]; o.sc = a.col.get('style', 1.); o.flash = a.flash
            if a.face is not None: o.tex = a.face.ctypes.data; o.tw, o.th = a.face.shape[1], a.face.shape[0]; o.u0, o.v0, o.u1, o.v1 = FX0, FY0, FX1, FY1
            for g, v, nn in a.out: lib.smesh(len(v), ap(v), len(g['f']), ap(g['f'])); lib.mesh(len(v), ap(v), ap(nn), ap(g['r']), len(g['f']), ap(g['f']), ap(g['m']), ap(g['p']), k, 0 if g.get('two') else 1)
            k += 1
        for g, col, sc, near in world:
            o = O[k]; [setattr_c(o, i, q) for i, q in col.items() if not isinstance(i, str)]; o.sc = sc; o.glow = col.get('glow', 0.); u_ = s.pt(col['at']) if 'at' in col else (0, 0); o.ax, o.ay = u_[0], u_[1]
            if 'tex' in col: o.tex = col['tex'].ctypes.data; o.tw, o.th = col['tex'].shape[1], col['tex'].shape[0]
            near and lib.smesh(len(g['v']), ap(g['v']), len(g['f']), ap(g['f'])); lib.mesh(len(g['v']), ap(g['v']), ap(g['n']), ap(g['r']), len(g['f']), ap(g['f']), ap(g['m']), ap(g['p']), k, 1); k += 1
        lib.pano(ap(sky), sky.shape[1], sky.shape[0], ap(s.sk)); lib.shade(C.byref(lp), O, ap(s.sk), ap(s.space if s.space is not None else s.sk), ap(s.a), ap(s.d)); return s.a
def setattr_c(o, i, q): o.c[i][0], o.c[i][1], o.c[i][2] = q[0] / 255., q[1] / 255., q[2] / 255.
def night(**k):
    l = LP(); d = dict(sun=nrm((-.45, .62, .55)), suncol=(1.02, 1.0, 1.06), amb=(.62, .60, .92), shade=(.62, .56, .80), rim=(.78, .88, 1.), rimd=nrm((.7, .35, -.75)), fog=(.20, .17, .42), ink=(.055, .035, .11), fogd=.012, fogh=1.2, rimk=.9, hatch=1., lw=1., expo=1., time=0., wet=1.); d.update(k)
    for n, v in d.items(): setattr(l, n, A3(*[float(q) for q in v]) if isinstance(v, (tuple, list, np.ndarray)) else v)
    return l
def lamp(l, pos, col, r): k = l.npl; l.pl[k][:] = [*map(float, pos), *[float(q) for q in col], float(r)]; l.npl = k + 1; return l
def pano_night(w=8192, h=2140, moon=(.0, .42), mr=250, seed=2, mcol=(253, 246, 224), mc2=(224, 208, 204), mg=((150, 130, 255), (230, 220, 255)), ccol=((66, 50, 132), (112, 70, 150), (186, 104, 158)), pal=((8, 8, 34), (20, 18, 72), (58, 40, 122), (150, 80, 150), (232, 128, 146))):   # the whole sky around us: elevation 1.25 .. -.35
    s = skia.Surface.MakeRaster(skia.ImageInfo.Make(w, h, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType)); c = s.getCanvas(); Y = lambda e: (1.25 - e) / 1.6 * h; X = lambda a: (a / (2 * pi) + .5) * w; c.drawRect(skia.Rect.MakeWH(w, h), grad(skia.Paint(), 0, 0, 0, Y(-.02), [RAW(q) for q in pal], [0, .42, .74, .93, 1])); rs = random.Random(seed)
    for i in range(2600): x, y, r = rs.random() * w, rs.random() ** 1.25 * Y(.12), rs.choice([1.2, 1.5, 2., 2., 3.2]); c.drawPath(oval(x, y, r), T2.fil((255, 248, 226), rs.uniform(.25, 1), False)); r > 3 and T2.glow(c, x, y, 22, (170, 190, 255), .5)
    mo = [(q * (1 if q == 0 else rs.random()), rs.random()) for q in range(26)]; r1 = random.Random(seed + 5); cr_ = [(r1.random() * 6.28, r1.random() ** .6 * .86, r1.uniform(.03, .15), r1.uniform(.7, 1)) for i in range(26)]
    for ox in (-w, 0, w):
        x, y = X(moon[0]) + ox, Y(moon[1]); T2.glow(c, x, y, mr * 5, mg[0], .5); T2.glow(c, x, y, mr * 1.9, mg[1], .5); c.drawPath(oval(x, y, mr), T2.fil(mcol, 1, False)); [c.drawPath(oval(x + cos(q) * d * mr, y + sin(q) * d * mr, z * mr, z * mr * f_), T2.fil(mc2, .75, False)) for q, d, z, f_ in cr_]
    for l in range(3):
        for i in range(30 - l * 4):
            e = (.30, .17, .06)[l] * rs.uniform(.6, 1.5); a = rs.random() * w; z = (.8, 1.1, 1.5)[l] * rs.uniform(.7, 1.3); base = ccol[l]
            if abs((a - X(moon[0]) + w / 2) % w - w / 2) < mr * 1.9 + 200 * z and abs(Y(e) - Y(moon[1])) < mr * 1.5: continue
            for ox in (-w, 0, w):
                if not -900 < a + ox < w + 900: continue
                r2 = random.Random(i * 7 + l); P_ = [(a + ox + (j - 5) * 62 * z + r2.uniform(-14, 14), Y(e) - r2.uniform(20, 92) * z * (1 - ((j - 5) / 6.2) ** 2), r2.uniform(38, 74) * z) for j in range(11)]
                p = skia.Path(); [p.addCircle(*q) for q in P_]; p.addRoundRect(skia.Rect.MakeLTRB(a + ox - 370 * z, Y(e) - 34 * z, a + ox + 370 * z, Y(e) + 40 * z), 38 * z, 38 * z); c.drawPath(p, T2.fil(base, .92, False)); c.save(); c.clipPath(p, True); q = skia.Path(); [q.addCircle(X_ + 12 * z, Y_ + 26 * z, R_) for X_, Y_, R_ in P_]; q.toggleInverseFillType(); c.drawPath(q, T2.fil(mix(base, (255, 214, 224), .42), .9, False)); c.restore()
    return s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType).copy()
def boxes_city(seed=3, r0=17., n=9, step=19., lo=-26., hi=16., g=-48., skip=lambda x, z: False):    # houses all around our roof (our roof is at height 0)
    rs = random.Random(seed); out = []; pals = (((98, 84, 140), (74, 64, 116)), ((132, 82, 112), (96, 62, 98)), ((78, 92, 150), (60, 70, 122)), ((116, 104, 140), (86, 78, 116)))
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            if (i == 0 and j == 0) or skip(i * step, j * step): continue
            d = max(abs(i), abs(j)); w, l = rs.uniform(6.2, 8.4), rs.uniform(6.2, 8.4); t = rs.uniform(lo, hi) + max(0, d - 3) * 2.2 * rs.random(); t = min(t, -3.) if d == 1 else t; c = (i * step + rs.uniform(-1, 1), g / 2 + t / 2, j * step + rs.uniform(-1, 1)); m = Mesh(); H2 = (t - g) / 2; m.box(c, (w, H2, l), 20, top=21); m.box((c[0], t + .25, c[2] - l + .2), (w, .35, .2), 23); m.box((c[0], t + .25, c[2] + l - .2), (w, .35, .2), 23); m.box((c[0] - w + .2, t + .25, c[2]), (.2, .35, l), 23); m.box((c[0] + w - .2, t + .25, c[2]), (.2, .35, l), 23)
            for _ in range(rs.randrange(1, 4)): x, z = c[0] + rs.uniform(-.6, .6) * w, c[2] + rs.uniform(-.6, .6) * l; q = rs.random(); (tank(m, x, t, z, rs.uniform(1.3, 1.9)) if q < .4 else m.box((x, t + 1.2, z), (1.7, 1.2, 1.4), 20, top=21) if q < .65 else (m.pipe((x, t, z), (x, t + rs.uniform(3, 7), z), .06, 7), m.box((x, t + 3, z), (.9, .03, .03), 7)))
            a, b = rs.choice(pals); warm = rs.choice([(255, 206, 122), (255, 190, 110), (250, 224, 160), (150, 214, 255)]); out.append((m.done(), {4: a, 5: (90, 82, 128), 6: (112, 74, 72), 7: (92, 88, 120), 8: a, 0: a, 12: warm, 13: (58, 66, 128)}, rs.uniform(.16, .42), 0, warm))
    o = []
    for g_, col, sc, near, warm in out: col = dict(col); o.append((g_, col, sc, near, warm))
    return o
def tank(m, x, y, z, r=1.5, p=8): m.cyl((x, y + 1.9, z), r, 2.6 * r / 1.5, 22, 16, p); m.cyl((x, y + 1.9 + 2.6 * r / 1.5, z), r * 1.14, 1.35 * r, 22, 16, p + 2, .04, False); [m.pipe((x + a * r * .75, y, z + b * r * .75), (x + a * r * .72, y + 1.95, z + b * r * .72), .09, 7, 6, p + 3) for a in (-1, 1) for b in (-1, 1)]; [m.pipe((x + a * r * .75, y + .3, z + b * r * .75), (x + c * r * .75, y + 1.7, z + d * r * .75), .04, 7, 5, p + 4) for a, b, c, d in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1))]; return m
def space_tex(seed=4):                                                                      # what is inside the creatures of the night
    rs = np.random.default_rng(seed); a = np.zeros((1080, 1920, 3), F); y, x = np.mgrid[0:1080, 0:1920].astype(F)
    n = sum(cv2.resize(rs.random((5 * 2 ** i, 8 * 2 ** i)).astype(F), (960, 540), interpolation=cv2.INTER_CUBIC) / 1.7 ** i for i in range(6)); n = np.vstack([np.hstack([n, n[:, ::-1]])] * 1 + [np.hstack([n, n[:, ::-1]])[::-1]]); n = (n - n.min()) / (n.max() - n.min()); n2 = np.roll(np.roll(n, 300, 1), 170, 0); a += np.clip((n[..., None] - .45) * 2.6, 0, 1) * np.array([.42, .20, .85]) + np.clip((n2[..., None] - .55) * 3, 0, 1) * np.array([.10, .45, .75]) + np.array([.035, .02, .10])
    for r, k in ((1.2, 900), (2.2, 160), (3.6, 34)):
        for _ in range(k): cv2.circle(a, (int(rs.integers(1920)), int(rs.integers(1080))), int(r), tuple(float(q) for q in (np.array([1., .95, .85]) * rs.uniform(.5, 1.2))), -1, cv2.LINE_AA)
    o = np.empty((1080, 1920, 4), np.uint8); o[..., :3] = np.clip(a * 255, 0, 255); o[..., 3] = 255; return o
# ---------- the face, drawn by hand like in a comic
_fs = {}
def face(skin=(248, 204, 170), hair=(70, 42, 46), iris=(150, 92, 40), open=1., lx=0., ly=0., brow=.6, by=0., m=0., mo=0., teeth=0, glow_=0., gcol=(110, 255, 236), tired=0., plaster=1, n=640, blush=0., hurt=0., sweat=0., cute=0, stache=0, glasses=0, tear=0., gap=0):
    if n not in _fs: _fs[n] = [skia.Surface(n, n) for _ in range(2)]
    s, sm = _fs[n]; c, g = s.getCanvas(), sm.getCanvas(); c.restoreToCount(1); g.restoreToCount(1); c.resetMatrix(); g.resetMatrix(); c.clear(skia.Color(*[int(q) for q in skin])); g.clear(skia.Color(0, 0, 0)); k = n / (FX1 - FX0)
    for q in (c, g): q.scale(k, -k); q.translate(-FX0, -FY1)
    ink = (40, 22, 40); fil, stk = (lambda col, a=1.: T2.fil(col, a, False)), (lambda col, w, a=1.: T2.stk(col, w, a, False)); sh = mix(skin, (150, 60, 90), .34)
    c.drawPath(blob([(-.16, 1.70), (-.07, 1.668), (0, 1.676), (.07, 1.668), (.16, 1.70), (.16, 1.80), (-.16, 1.80)]), fil(sh, .8))
    if blush: [c.drawPath(oval(q * .074, 1.566, .018, .009), fil((255, 120, 110), .45 * blush)) for q in (-1, 1)]
    for q in (-1, 1): [c.drawPath(poly([(q * (.066 + i * .007), 1.572 - i * .001), (q * (.061 + i * .007), 1.561 - i * .001)], False), stk((196, 104, 92), .0014, .75)) for i in range(3)]
    if cute: [z.save() for z in (c, g)]; [(z.translate(0, 1.6035), z.scale(1.06, 1.32), z.translate(0, -1.6035)) for z in (c, g)]
    for q in (-1, 1):                                                                          # eyes: sharp, with a thick upper line
        op = cl(open, .0, 1.25); T_ = lambda p: (q * p[0], p[1]); yt, yb = 1.6035 + .0245 * op, 1.6035 - .0175 * min(op, 1.1); up = [(.0235, 1.5985), (.036, yt - .0035), (.054, yt + .002), (.072, yt - .003), (.0855, 1.6085)]; lo = [(.0835, 1.6015), (.070, yb + .0015), (.052, yb), (.034, yb + .004)]
        if op < .12: c.drawPath(blob([T_(p) for p in ((.025, 1.600), (.040, 1.594), (.056, 1.592), (.072, 1.595), (.087, 1.603))], False), stk(ink, .0062)); continue
        e = blob([T_(p) for p in up + lo]); c.save(); c.clipPath(e, True); g.save(); g.clipPath(e, True); c.drawPath(e, fil((252, 250, 250))); c.drawPath(blob([T_(p) for p in ((.02, 1.64), (.09, 1.64), (.09, yt - .008), (.054, yt - .0085), (.02, yt - .012))]), fil((176, 170, 210)))
        ix, iy = q * .0545 + lx * .010, 1.6055 + ly * .008; c.drawPath(oval(ix, iy, .0172, .0225), fil(ink)); c.drawPath(oval(ix, iy, .0150, .0203), fil(mix(iris, (20, 8, 30), .35))); c.drawPath(oval(ix, iy - .006, .0128, .0132), fil(iris)); c.drawPath(oval(ix, iy - .0105, .0090, .0070), fil(mix(iris, (255, 240, 170), .55))); c.drawPath(oval(ix, iy + .001, .0062, .0088), fil((18, 8, 26)))
        if glow_: c.drawPath(e, fil(gcol, .30 * glow_)); c.drawPath(oval(ix, iy, .0168, .0220), fil(mix(gcol, (0, 60, 90), .55), glow_)); c.drawPath(oval(ix, iy - .002, .0140, .0186), fil(gcol, glow_)); c.drawPath(oval(ix, iy - .003, .0085, .0115), fil((255, 255, 255), .95 * glow_)); g.drawPath(e, fil((255, 255, 255), .9 * glow_))
        c.drawPath(oval(ix - .0055, iy + .0085, .0046, .0056), fil((255, 255, 255))); c.drawPath(oval(ix + .0060, iy - .0095, .0024, .0026), fil((255, 255, 255), .9)); c.restore(); g.restore()
        L_ = [T_(p) for p in ((.0205, 1.5965), (.034, yt - .002), (.054, yt + .0052), (.074, yt + .0012), (.0935, 1.6125), (.0865, 1.6105), (.072, yt - .0050), (.054, yt - .0022), (.036, yt - .0070))]; c.drawPath(blob(L_), fil(ink)); c.drawPath(poly([T_((.081, yt - .009)), T_((.097, yt + .002)), T_((.088, 1.6095))]), fil(ink)); c.drawPath(blob([T_(p) for p in ((.080, 1.5985), (.068, yb), (.052, yb - .0012))], False), stk(ink, .0023)); c.drawPath(blob([T_(p) for p in ((.034, yt + .0055), (.054, yt + .0115), (.074, yt + .007))], False), stk(ink, .0014, .7))
        if tired: [c.drawPath(blob([T_(p) for p in ((.034, yb - .006 - i * .004), (.054, yb - .0105 - i * .004), (.074, yb - .005 - i * .004))], False), stk((130, 70, 110), .0019, .8 * tired)) for i in range(2)]
    if cute: [z.restore() for z in (c, g)]
    for q in (-1, 1): b = brow * .0125; y = 1.6445 + by * .010 + .009 * cute; T_ = lambda p: (q * p[0], p[1]); c.drawPath(blob([T_(p) for p in ((.0185, y - b - .0035), (.022, y - b + .0040), (.052, y + .0066), (.082, y + .0055), (.0965, y - .0025), (.080, y + .0008), (.052, y - .0010))]), fil(mix(hair, ink, .4)))
    c.drawPath(blob([(.0015, 1.578), (.0062, 1.5665), (-.0012, 1.5640)], False), stk(ink, .0020, .9)); c.drawPath(poly([(.0062, 1.5665), (.0125, 1.5690), (.0050, 1.5760)]), fil(sh, .7))
    if plaster: 
        for z in (c,): z.save(); z.translate(.0, 1.5905); z.rotate(9); z.drawPath(rr(-.0215, -.0055, .043, .0115, .004), stk(ink, .0030)); z.drawPath(rr(-.0215, -.0055, .043, .0115, .004), fil((250, 236, 214))); z.drawPath(rr(-.0068, -.0055, .0136, .0115, .001), fil((236, 206, 176))); [z.drawPath(oval(i * .0035, j * .003, .0007), fil((190, 140, 120))) for i in (-1, 0, 1) for j in (-1, 1)]; z.restore()
    mw = .0200 + .006 * mo; my = 1.5315
    if mo < .07: c.drawPath(blob([(-mw, my + m * .004), (-.004, my - m * .0035), (mw * .92, my + m * .0055)], False), stk(ink, .0032)); c.drawPath(poly([(-.006, my - .0105), (.005, my - .0110)], False), stk(ink, .0016, .5))
    else:
        h_ = .034 * mo; p = blob([(-mw, my + .004 + m * .003), (0, my + .0065), (mw, my + .004 + m * .003), (mw * .8, my - h_ * .6), (0, my - h_), (-mw * .8, my - h_ * .6)]); c.drawPath(p, fil((104, 24, 44))); c.save(); c.clipPath(p, True); c.drawPath(oval(0, my - h_ * .95, mw * .7, h_ * .42), fil((226, 96, 100))); c.drawRect(skia.Rect.MakeLTRB(-.05, my - .0015, .05, my + .02), fil((255, 252, 246))); teeth and (c.drawRect(skia.Rect.MakeLTRB(-.05, my - h_ - .01, .05, my - h_ * .62), fil((255, 252, 246))), c.drawPath(poly([(-.05, my - h_ * .3), (.05, my - h_ * .3)], False), stk((104, 24, 44), .001))); c.restore(); c.drawPath(p, stk(ink, .0032))
    if gap and mo >= .07: c.drawRect(skia.Rect.MakeLTRB(.0005, my - .004, .0085, my + .004), fil((104, 24, 44)))
    if stache: c.drawPath(blob([(-.040, my + .006), (-.022, my + .0205), (0, my + .0165), (.022, my + .0205), (.040, my + .006), (.020, my + .0085), (0, my + .0065), (-.020, my + .0085)]), fil(hair)); c.drawPath(blob([(-.040, my + .006), (-.022, my + .0205), (0, my + .0165), (.022, my + .0205), (.040, my + .006), (.020, my + .0085), (0, my + .0065), (-.020, my + .0085)]), stk(ink, .0022))
    if glasses: [(c.drawPath(oval(q * .0545, 1.6035, .0335, .0300), fil((210, 240, 255), .16)), c.drawPath(oval(q * .0545, 1.6035, .0335, .0300), stk((40, 32, 54), .0040))) for q in (-1, 1)]; c.drawPath(blob([(-.021, 1.609), (0, 1.613), (.021, 1.609)], False), stk((40, 32, 54), .0040))
    if tear:
        for q in (-1, 1): u = (T2.G.t * .5 + q * .21) % 1; c.drawPath(blob([(q * .034, 1.586), (q * .054, 1.5895), (q * .074, 1.587), (q * .054, 1.582)]), fil((200, 236, 255), .85 * tear)); X_ = q * (.066 + .008 * u); Y_ = 1.580 - .075 * u; c.drawPath(blob([(X_, Y_ + .0095), (X_ + .0046, Y_), (X_, Y_ - .0045), (X_ - .0046, Y_)]), fil((196, 234, 255), tear)); c.drawPath(blob([(X_, Y_ + .0095), (X_ + .0046, Y_), (X_, Y_ - .0045), (X_ - .0046, Y_)]), stk(ink, .0009, .6 * tear)); c.drawPath(poly([(q * .066, 1.582), (X_, Y_ + .008)], False), stk((200, 236, 255), .0022, .5 * tear))
    if hurt: c.drawPath(poly([(.074, 1.560), (.094, 1.545)], False), stk((190, 50, 60), .0032, hurt)); c.drawPath(poly([(-.030, 1.672), (-.050, 1.655)], False), stk((190, 50, 60), .0028, hurt))
    if sweat: c.drawPath(blob([(.100, 1.648), (.1055, 1.634), (.100, 1.6285), (.0945, 1.634)]), fil((190, 230, 255), sweat)); c.drawPath(blob([(.100, 1.648), (.1055, 1.634), (.100, 1.6285), (.0945, 1.634)]), stk(ink, .0012, sweat))
    a = s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType).copy()
    if glow_: a[..., 3] = 255 - sm.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[..., 0]
    return a
class Shade(Actor):                                                                           # a creature of the night: our body, filled with stars, with horns and eyes that shine
    G_ = {}
    def __init__(s, h=.0135, size=1., seed=0, horns=2):
        k = (h, horns)
        if k not in Shade.G_:
            g = dict(model.human(h, False)); m = np.full(len(g['m']), 13, np.uint8); ad = []; rs = random.Random(3); H0 = lambda x, y, z: (x, y, z)
            for q in (-1, 1): ad += [model.tube([(q * .075, 1.70, .02), (q * .19, 1.80, .0), (q * .16, 2.00, .06)], .040, 13, 'head', 1, .9), model.tube([(q * .10, 1.64, -.06), (q * .22, 1.66, -.12), (q * .27, 1.80, -.16)], .030, 13, 'head', 2, .9)]
            for i in range(6): ad.append(model.tube([(0, 1.44 - i * .085, -.09), (0, 1.47 - i * .085, -.19), (0, 1.54 - i * .085, -.27 + abs(i - 2) * .02)], .034, 13, 'chest', 3 + i, .7))
            for q in (-1, 1): v, n, f = model.skin_of(lambda p: model.ell(p.rot('z', q * .42), (q * .052 * cos(.42) + 1.606 * sin(q * .42), 1.606 * cos(.42) - q * q * .052 * sin(.42) * 1, .098), (.034, .0105, .030)), (-.12, 1.54, .04), (.12, 1.68, .15), .0045); ad.append(model.Part(v, n, f, 14, model.only(len(v), 'head'), part=26))
            j = model.join(ad); o = len(g['v']); keep = ~np.isin(g['m'], (15, 8, 0)); g.update(f=np.ascontiguousarray(np.concatenate([g['f'][keep], j['f'] + o])), m=np.concatenate([m[keep], j['m']]), p=np.concatenate([(g['p'][keep] * 0).astype(np.uint8), (j['m'] == 14).astype(np.uint8)]), **{q: np.ascontiguousarray(np.concatenate([g[q], j[q]])) for q in ('v', 'n', 'r', 'bi', 'bw')}); g['hands'] = {k_: dict(q, m=np.full(len(q['m']), 13, np.uint8), p=q['p'] * 0) for k_, q in g['hands'].items()}; Shade.G_[k] = g
        s.g = Shade.G_[k]; s.col = dict(pal={13: (300, 280, 360), 11: (150, 120, 255), 14: (255, 255, 255)}); s.size = size; s.face = None; s.flash = 0.; s.seed = seed; s.tails = []; s.hl = s.hr = 'open'; s.buf = {}
def reach(K, t, bone, mirror=0): q, r = K.at(t, mirror); p, _ = fk(q, r); d = p[BI[bone]] - r; return atan2(d[0], d[2]), hypot(d[0], d[2]), p[BI[bone]][1]
COOL = dict(scarf=1, style=2., pal={0: (222, 44, 58), 1: (238, 240, 248), 2: (40, 38, 58), 3: (44, 44, 66), 4: (246, 200, 168), 5: (246, 200, 168), 6: (38, 34, 56), 7: (122, 134, 220), 8: (222, 44, 58), 9: (250, 248, 246), 10: (236, 232, 224), 11: (240, 240, 246), 12: (36, 32, 50), 14: (34, 32, 48), 15: (120, 76, 48)})
HERO = dict(scarf=1, pal={0: (252, 212, 156), 1: (238, 128, 38), 2: (96, 46, 44), 3: (46, 50, 92), 4: (246, 198, 164), 5: (246, 198, 164), 6: (62, 36, 48), 7: (236, 150, 120), 8: (20, 160, 156), 9: (244, 240, 222), 10: (240, 232, 214), 11: (214, 60, 52), 12: (54, 44, 66), 15: (120, 76, 48)})
