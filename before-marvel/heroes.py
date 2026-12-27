# heroes.py - parts for all heroes of the living comic: drawn muscles, hair locks, hammer, cape, clouds
from bodies import *
def bump(d, r, p=2.0): return np.clip(1 - (np.abs(d) / r) ** p, 0, 1)
def normals(V, F):
    n = np.zeros_like(V); a = np.cross(V[F[:, 2]] - V[F[:, 0]], V[F[:, 3]] - V[F[:, 1]])
    for i in range(4): np.add.at(n, F[:, i], a)
    return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-9)
def muscles(B, k=1.0):
    """chest plates, six pack, ribs, V line, collar bones: pushes the points of the resting body (front and a bit of back)"""
    V = B.rest; N = normals(V, B.F); x, y, z = V.T; ax = np.abs(x); J = {b: B.R.h[B.R.i[b]] for b in ('upperarm01.L', 'spine01', 'spine05', 'upperleg01.L', 'neck01')}; zs = J['upperarm01.L'][2]; zh = J['upperleg01.L'][2]; u = (z - zh) / (zs - zh)      # 0 = hip joint, 1 = shoulder joint
    xs = J['upperarm01.L'][0]; q = ax / xs; tor = B.w('spine', 'breast', 'pelvis', 'root', 'clavicle', 'shoulder') + .5 * B.w('upperarm'); fr = sm(.05, .45, -N[:, 1]) * np.clip(tor, 0, 1); d = np.zeros(len(V))
    lo = .735 + .05 * (q - .45) ** 2 * 4; pec = sm(lo - .012, lo + .035, u) * sm(1.02, .86, u) * sm(.02, .10, q) * sm(1.02, .80, q); d += .26 * pec * (1 - .55 * sm(lo + .05, .98, u)); d -= .10 * bump(q, .035) * sm(.70, .78, u) * sm(1.0, .9, u)
    for c, h in ((.665, .040), (.575, .042), (.480, .046), (.345, .080)):
        w_ = .30 if c > .4 else .26; d += .17 * bump((q - .165) / .150, 1, 2.6) * bump((u - c) / h, 1, 2.6) * (q < w_ + .06)
    d -= .06 * bump(q, .028) * sm(.24, .30, u) * sm(.72, .66, u); d -= .05 * bump(q - .345, .035) * sm(.30, .40, u) * sm(.70, .62, u)
    for i in range(4): c0 = .70 - i * .055; d += .10 * bump((q - .60 - .02 * i) / .10, 1) * bump((u - c0 + (q - .6) * .35) / .024, 1)
    a = u - (.05 + (q - .12) * .42); d -= .09 * bump(a, .022) * sm(.08, .16, q) * sm(.60, .48, q) * (u > .0)
    d += .09 * bump((u - (1.035 + .02 * q)) / .022, 1) * sm(.08, .2, q) * sm(.95, .75, q)
    V2 = V + N * (d * fr * k)[:, None]
    # shoulder, arm and leg cuts
    for s_ in 'LR':
        w1 = B.w('upperarm01.' + s_, 'upperarm02.' + s_); h, t = B.R.h[B.R.i['upperarm01.' + s_]], B.R.t[B.R.i['upperarm02.' + s_]]; L = np.linalg.norm(t - h); e = nrm(t - h); s = ((V - h) @ e) / L; V2 += N * (k * w1 * (-.10 * bump((s - .47) / .05, 1) + .10 * bump((s - .72) / .20, 1) * sm(-.2, .4, -N[:, 1])))[:, None]
    B.V0 = B.V0.copy(); B.V0[B.u] = V2; B.M.v = B.V0; B.rest = V2; return B
def paint(B, col, w): return lambda C: C * (1 - w[:, None]) + rgb(col) * w[:, None]
def hard(w, c=.5, s=.04): return sm(c - s, c + s, w)
# ---------------------------------------------------------------- things
def superbox(sx, sy, sz, n=5.0, nu=36, nv=20, rough=0.0, seed=0):
    u = np.linspace(-math.pi, math.pi, nu, endpoint=False); v = np.linspace(-math.pi / 2, math.pi / 2, nv); U, Q = np.meshgrid(u, v); d = np.stack([np.cos(Q) * np.cos(U), np.cos(Q) * np.sin(U), np.sin(Q)], -1).reshape(-1, 3); r = (np.abs(d) ** n).sum(1) ** (-1 / n); V = d * r[:, None]
    if rough: rs = np.random.RandomState(seed); f = sum(np.sin(V @ rs.normal(0, 1, 3) * fq + rs.uniform(0, 6)) * a for fq, a in ((3, .5), (5, .4), (8, .3), (13, .2), (21, .13))); V = V * (1 + rough * f[:, None])
    F = [(i * nu + j, i * nu + (j + 1) % nu, (i + 1) * nu + (j + 1) % nu, (i + 1) * nu + j) for i in range(nv - 1) for j in range(nu)]; return V * (sx, sy, sz), np.array(F)
def tube(P, r, n=10, cap=True):
    P = np.asarray(P, float); r = np.broadcast_to(np.asarray(r, float), (len(P),)); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; a = nrm(np.cross(T[0], (0, 0, 1)) if abs(T[0][2]) < .9 else np.cross(T[0], (1, 0, 0))); V = []
    for p, t, q in zip(P, T, r): a = nrm(a - t * (a @ t)); b = np.cross(t, a); w = np.arange(n) * 2 * math.pi / n; V.append(p + q * (np.cos(w)[:, None] * a + np.sin(w)[:, None] * b))
    V = np.concatenate(V); F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(P) - 1) for j in range(n)]; m = len(V)
    if cap: V = np.concatenate([V, P[:1], P[-1:]]); F += [(j, m, m, (j + 1) % n) for j in range(n)] + [((len(P) - 1) * n + j, (len(P) - 1) * n + (j + 1) % n, m + 1, m + 1) for j in range(n)]
    return V, np.array(F)
class Bag:
    """many pieces -> one mesh with colours"""
    def __init__(s): s.V, s.F, s.C, s.E, s.n = [], [], [], [], 0
    def add(s, VF, col, emi=0.0, M=None):
        V, F = VF; V = np.asarray(V, float) if M is None else np.asarray(V, float) @ np.asarray(M)[:3, :3].T + np.asarray(M)[:3, 3]; s.V.append(V); s.F.append(np.asarray(F) + s.n); c = np.zeros((len(V), 3), np.float32); c[:] = rgb(col) if isinstance(col, str) else col; s.C.append(c); s.E.append(np.full(len(V), emi, np.float32)); s.n += len(V); return s
    def obj(s, name, **k): s.V = np.concatenate(s.V); s.F = np.concatenate(s.F); return mesh(name, s.V, s.F, col=np.concatenate(s.C), emi=np.concatenate(s.E), **k)
def M4(R=np.eye(3), t=(0, 0, 0)): m = np.eye(4); m[:3, :3] = R; m[:3, 3] = t; return m
def hammer():
    """the 1940 one: a dark stone tied to a yellow handle with cords. Middle of the grip = 0, handle along +z, head on top"""
    b = Bag(); V, F = superbox(1.95, 1.15, 1.10, 6, 48, 30, .030, 4); b.add((V + (0, 0, 4.3), F), '#5b606e')
    b.add(tube([(0, 0, z) for z in np.linspace(-1.5, 5.75, 24)], [.25 + .02 * math.sin(i * 1.7) for i in range(24)], 12), '#d9a62b')
    for z in np.linspace(-1.2, 1.3, 9): b.add(tube([(math.cos(a) * .30, math.sin(a) * .30, z + .03 * math.sin(a * 2)) for a in np.linspace(0, 6.283, 14)], .085, 6, False), '#7a4a1c')
    b.add(superbox(.42, .42, .30, 4, 16, 8)[:2], '#8b8f99', M=M4(t=(0, 0, -1.6)))
    for s1 in (-1, 1):
        for k in (-.16, .16): a = np.linspace(0, 2 * math.pi, 40); q = np.stack([np.cos(a), np.sin(a)], 1); r = (np.abs(q) ** 6).sum(1) ** (-1 / 6); b.add(tube([(s1 * (q_[0] * 1.24) * .72 + k, -1.24 * q_[1] * (1), 4.3 + q_[0] * 1.2) for q_ in q * r[:, None]], .12, 8, False), '#f0c040')
    a = np.linspace(0, 2 * math.pi, 40); q = np.stack([np.cos(a), np.sin(a)], 1); r = (np.abs(q) ** 6).sum(1) ** (-1 / 6); q = q * r[:, None]; b.add(tube([(p[0] * 2.05, -1.25 * p[1], 4.3) for p in q], .12, 8, False), '#f0c040'); return b
def locks(R, D, L, r, bend=(0, 0, -1), curl=.25, seed=0, n=8, flat=.55, k=6):
    """hair: roots R, start directions D, lengths L, thickness r -> (paths function) V(t), F. All in the resting head"""
    rs = np.random.RandomState(seed); m = len(R); s = np.linspace(0, 1, n); D = D / np.linalg.norm(D, axis=1, keepdims=True); b = np.asarray(bend, float); ph = rs.uniform(0, 6.28, m); P = R[:, None] + D[:, None] * (L[:, None, None] * s[None, :, None]) + b * (L[:, None, None] * .55 * (s ** 2)[None, :, None]); side = np.cross(D, b + 1e-3); side /= np.linalg.norm(side, axis=1, keepdims=True) + 1e-9; P += side[:, None] * (L[:, None, None] * curl * .3 * np.sin(s[None, :, None] * 5 + ph[:, None, None])); return P, s, r, ph, flat, k
def lockmesh(P, s, r, flat, k, up):
    m, n = P.shape[:2]; T = np.gradient(P, axis=1); T /= np.linalg.norm(T, axis=2, keepdims=True) + 1e-9; A = np.cross(T, up); A /= np.linalg.norm(A, axis=2, keepdims=True) + 1e-9; B_ = np.cross(A, T); w = np.arange(k) * 2 * math.pi / k; pr = np.clip(np.minimum(1, .55 + s * 2.2) * (1 - s ** 2.6), .02, 1); rr = r[:, None, None, None] * pr[None, :, None, None]
    V = P[:, :, None] + rr * (np.cos(w)[None, None, :, None] * A[:, :, None] + flat * np.sin(w)[None, None, :, None] * B_[:, :, None]); i, j, q = np.meshgrid(np.arange(m), np.arange(n - 1), np.arange(k), indexing='ij'); a = lambda i_, j_, q_: ((i_ * n + j_) * k + q_ % k); F = np.stack([a(i, j, q), a(i, j, q + 1), a(i, j + 1, q + 1), a(i, j + 1, q)], -1).reshape(-1, 4); return V.reshape(-1, 3), F
# ---------------------------------------------------------------- sky
def fbm(h, w, s, seed=0, oct=5, dx=0.0, dy=0.0, sx=1.0):
    o = np.zeros((h, w), np.float32); a = 1.0; tot = 0
    for i in range(oct):
        r = np.random.RandomState(seed * 17 + i); g = r.uniform(-1, 1, (64, 64)).astype(np.float32); y = (np.arange(h, dtype=np.float32) + dy) / s; x = (np.arange(w, dtype=np.float32) + dx) / (s * sx); mx, my = np.meshgrid(x % 61 + 1, y % 61 + 1); o += a * cv2.remap(g, mx, my, cv2.INTER_CUBIC); tot += a; a *= .52; s *= .5
    return o / tot
def clouds(h, w, cols, seed=0, s=520, t=0.0, wind=60, ink_='#0a0a18', line=3, sx=1.7):
    """storm clouds in flat colours with ink edges; cols from dark to light"""
    q = 2; f = fbm(h // q, w // q, s / q, seed, 6, t * wind / q, t * wind * .2 / q, sx); f = 1 - np.abs(f) * 1.7; f = cv2.GaussianBlur(f, (0, 0), 1.2); lv = np.linspace(.05, .92, len(cols) - 1); im = np.zeros((h // q, w // q, 3), np.float32) + rgb(cols[0]); e = np.zeros((h // q, w // q), np.float32)
    for c, l in zip(cols[1:], lv): m = sm(l - .012, l + .012, f); im = im * (1 - m[..., None]) + rgb(c) * m[..., None]; e = np.maximum(e, bump((f - l) / .020, 1) * (l > .3))
    im = cv2.resize(im, (w, h), interpolation=cv2.INTER_CUBIC); e = sm(.35, .75, cv2.resize(e, (w, h), interpolation=cv2.INTER_CUBIC))[..., None]; return np.clip(im * (1 - e * .85) + rgb(ink_) * e * .85, 0, 1)
def keyed(t, K, ease=lambda u: u * u * (3 - 2 * u)):
    """K = [(time, dict), ...]: mixes directions and numbers between key poses"""
    if t <= K[0][0]: return dict(K[0][1])
    for (a, A), (b, B_) in zip(K[:-1], K[1:]):
        if t < b: u = ease((t - a) / (b - a)); return {k: (np.asarray(A.get(k, B_[k]), float) * (1 - u) + np.asarray(B_[k], float) * u) for k in B_}
    return dict(K[-1][1])
def arm(side, up, low, hand=None):
    d = {f'upperarm01.{side}': up, f'upperarm02.{side}': up, f'lowerarm01.{side}': low, f'lowerarm02.{side}': low}; d.update({f'wrist.{side}': hand} if hand is not None else {}); return d
def leg(side, up, low, foot=None):
    d = {f'upperleg01.{side}': up, f'upperleg02.{side}': up, f'lowerleg01.{side}': low, f'lowerleg02.{side}': low}; d.update({f'foot.{side}': foot} if foot is not None else {}); return d

# ---------------------------------------------------------------- costumes with sharp borders: every border is a smooth field (0 = the edge), the material cuts it
def regions(o, base, L):
    """L = [(field per point, colour), ...]: where field > 0 the colour is used; later ones lie on top"""
    me = o.data; n = len(me.vertices); m = bpy.data.materials.new(o.name + '_r'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); K = nt.links.new
    c = nt.nodes.new('ShaderNodeRGB'); c.outputs[0].default_value = (*[float(v) for v in rgb(base)], 1); last = c.outputs[0]
    for i, (f, col) in enumerate(L):
        a = me.attributes.new(f'R{i}', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.asarray(f, np.float32)); q = nt.nodes.new('ShaderNodeAttribute'); q.attribute_name = f'R{i}'; g = nt.nodes.new('ShaderNodeMath'); g.operation = 'GREATER_THAN'; g.inputs[1].default_value = 0; K(q.outputs['Fac'], g.inputs[0]); x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; K(g.outputs[0], x.inputs[0]); K(last, x.inputs[6]); x.inputs[7].default_value = (*[float(v) for v in rgb(col)], 1); last = x.outputs[2]
    d = nt.nodes.new('ShaderNodeBsdfDiffuse'); K(last, d.inputs[0]); u = nt.nodes.new('ShaderNodeOutputMaterial'); K(d.outputs[0], u.inputs[0]); me.materials.clear(); me.materials.append(m); return o
def cumulus(im, y, cols, seed=0, r=(90, 210), n=16, t=0.0, wind=30, ink_='#0a0a18', lw=5, depth=0.0):
    """a bank of round comic clouds: y = height of its top (part of the picture); cols = (shadow, middle, light)"""
    h, w = im.shape[:2]; u = w / 1080; rs = np.random.RandomState(seed); m = np.zeros((h, w), np.uint8); m1, m2 = m.copy(), m.copy(); P = [((rs.uniform(-.15, 1.15) * w + t * wind * u) % (1.4 * w) - .2 * w, (y + rs.uniform(-.02, .05)) * h, rs.uniform(*r) * u) for _ in range(n)]; sh = 8
    for x_, y_, q in P: cv2.circle(m, (int(x_ * sh), int(y_ * sh)), int(q * sh), 255, -1, cv2.LINE_AA, 3)
    cv2.rectangle(m, (0, int(y * h)), (w, h), 255, -1)
    for x_, y_, q in P: cv2.circle(m1, (int((x_ - q * .10) * sh), int((y_ - q * .16) * sh)), int(q * .86 * sh), 255, -1, cv2.LINE_AA, 3); cv2.circle(m2, (int((x_ - q * .22) * sh), int((y_ - q * .34) * sh)), int(q * .56 * sh), 255, -1, cv2.LINE_AA, 3)
    e = cv2.dilate(m, np.ones((3, 3), np.uint8), iterations=max(1, int(lw * u / 2))); A = lambda q: (cv2.GaussianBlur(q, (0, 0), .8).astype(np.float32) / 255)[..., None]; a, b, c, d = A(e), A(m), A(cv2.min(m1, m)), A(cv2.min(m2, m)); im = im * (1 - a) + rgb(ink_) * a; im = im * (1 - b) + rgb(cols[0]) * b; im = im * (1 - c) + rgb(cols[1]) * c; return im * (1 - d) + rgb(cols[2]) * d
def follow(X0, P0, k=4):
    """points P0 follow the k nearest points of the skin X0 -> (index, weights, offsets)"""
    d = np.linalg.norm(P0[:, None] - X0[None], axis=2); i = np.argsort(d, 1)[:, :k]; w = 1 / (np.take_along_axis(d, i, 1) + 1e-3) ** 2; w /= w.sum(1, keepdims=True); return i, w
