from doom import *
import letters as LT
S, cam = start(spp=4, over=OV); hh, ww = S.render.resolution_y, S.render.resolution_x; PD = dict(rim='#b7ff3c', shade='#4a2f7e', dark='#120a26', light='#f6ffdf')
from bpy_extras.object_utils import world_to_camera_view as wv
def proj(p): bpy.context.view_layer.update(); q = wv(S, cam, Vector([float(v) for v in p])); return np.array([q.x * ww, (1 - q.y) * hh])
def flash(im, a, col='#f4ffdc'): return im * (1 - a) + rgb(col) * a
def negative(im): g = im.mean(-1, keepdims=True); g = np.clip((1 - g) * 1.5 - .25, 0, 1); return g * rgb('#efffc8') + (1 - g) * rgb('#0a0516')
_b = {}
def poly(im, P, c, lw=6, ink_='#0a0614'):
    q = (np.array(P, float) * 8).astype(np.int32); h, w = im.shape[:2]; m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [q], 255, cv2.LINE_AA, 3); f = m.astype(np.float32)[..., None] / 255; im = im * (1 - f) + rgb(c) * f
    if lw: m[:] = 0; cv2.polylines(m, [q], True, 255, lw, cv2.LINE_AA, 3); f = m.astype(np.float32)[..., None] / 255; im = im * (1 - f) + rgb(ink_) * f
    return im
def bottle(im, x, y, s, col, kind=0, lv=.55):
    """a glass with glowing stuff; x, y = middle of the bottom"""
    if kind == 0: P = [(-.5, 0), (.5, 0), (.14, -1.0), (.14, -1.5), (.20, -1.55), (-.20, -1.55), (-.14, -1.5), (-.14, -1.0)]; L_ = [(-.5, 0), (.5, 0), (.5 - .36 * lv, -lv), (-.5 + .36 * lv, -lv)]
    elif kind == 1: a = np.linspace(-1.25, math.pi + 1.25, 26); P = [(.52 * math.cos(q), -.52 + .52 * math.sin(q)) for q in a] + [(-.13, -1.0), (-.13, -1.6), (.13, -1.6), (.13, -1.0)]; a = np.linspace(-.1, math.pi + .1, 20); L_ = [(.50 * math.cos(q), -.52 + .50 * math.sin(q)) for q in a]
    else: P = [(-.22, 0), (.22, 0), (.22, -1.7), (-.22, -1.7)]; L_ = [(-.22, 0), (.22, 0), (.22, -1.7 * lv), (-.22, -1.7 * lv)]
    f = lambda Q: [(x + a * s, y + b * s) for a, b in Q]; im = poly(im, f(P), '#3b2a5e', 6); im = poly(im, f(L_), col, 5); return poly(im, f([(-.10, -.2), (-.04, -.2), (-.04, -.45), (-.10, -.45)]), '#f4ffe0', 0)
def lab(t, seed=0, lit=1.0, bl=5.0):
    k = ('lab', seed, round(lit, 1), bl)
    if k not in _b:
        im = grad(hh, ww, '#120824', '#4a2a78' if lit > .5 else '#1c0f33', 1.1); x, y = grid(hh, ww); im = halft(im, '#6b3fa0' if lit > .5 else '#26143f', np.clip(.75 - np.hypot(x - ww * .5, y - hh * .38) / hh * 1.6, 0, 1), 20, 30); rs = np.random.RandomState(seed + 3); a = np.linspace(math.pi, 0, 16); cx, w_, y1, y2 = ww * .5, ww * .30, hh * .30, hh * .60; W_ = [(cx + w_ * math.cos(q), y1 - w_ * 1.1 * math.sin(q)) for q in a] + [(cx + w_, y2), (cx - w_, y2)]; im = poly(im, W_, '#8fd0ff' if lit > 1.5 else '#2c3f8a', 16)
        for q in (-.5, 0, .5): m = np.zeros((hh, ww), np.uint8); cv2.line(m, (int(cx + w_ * q), int(y1 - w_ * 1.1 * math.sqrt(1 - q * q))), (int(cx + w_ * q), int(y2)), 255, 14, cv2.LINE_AA); f = m.astype(np.float32)[..., None] / 255; im = im * (1 - f) + rgb('#0a0614') * f
        for q in (.05, .55): m = np.zeros((hh, ww), np.uint8); yy = int(y1 + (y2 - y1) * q); cv2.line(m, (int(cx - w_), yy), (int(cx + w_), yy), 255, 12, cv2.LINE_AA); f = m.astype(np.float32)[..., None] / 255; im = im * (1 - f) + rgb('#0a0614') * f
        for sh in (.36, .56, .76):
            for sd in (0, 1):
                x0, x1 = (0, ww * .17) if sd == 0 else (ww * .83, ww); im = poly(im, [(x0 - 9, hh * sh), (x1, hh * sh), (x1, hh * sh + 22), (x0 - 9, hh * sh + 22)], '#2a1a44', 6)
                for j in range(2): im = bottle(im, x0 + (x1 - x0) * (.28 + .46 * j), hh * sh - 4, ww * rs.uniform(.085, .115), ['#b7ff3c', '#ff6ad5', '#4fe0ff', '#ffb02e'][rs.randint(4)], rs.randint(3), rs.uniform(.3, .7))
        for sg in (-1, 1):                                                                                       # two coils
            X = ww * (.5 + sg * .405); im = poly(im, [(X - 60, hh * 1.02), (X + 60, hh * 1.02), (X + 40, hh * .84), (X - 40, hh * .84)], '#3a2a5a', 7)
            for j in range(9): yy = hh * (.84 - j * .021); im = poly(im, [(X - 48 + j * 2, yy), (X + 48 - j * 2, yy), (X + 48 - j * 2, yy - 24), (X - 48 + j * 2, yy - 24)], '#c98a3a' if j % 2 else '#8a5a24', 5)
            a = np.linspace(0, 2 * math.pi, 24); im = poly(im, [(X + 74 * math.cos(q), hh * .635 + 46 * math.sin(q)) for q in a], '#c9d2e2', 7)
        _b[k] = cv2.GaussianBlur(im.astype(np.float32), (0, 0), bl) if bl else im
    return _b[k]
def coils(im, i, amt=1.0):
    sd = i // 2; a, b = np.array((ww * .095, hh * .635)), np.array((ww * .905, hh * .635)); return bolt(im, a, b, 200 + sd, 12, '#f6ffe0', '#8cff3a', 2, amt, .22)
CAST = []
def only(*o):
    """hide everything else"""
    for q in CAST: h = q not in o; ([setattr(z, 'hide_render', h) for z in (q.o, q.gog, q.teeth, q.hair, q.col)] if isinstance(q, Doom) else q.hide(h))
BASE = {**arm('R', (-.52, -.30, -1), (.10, -.9, -.35), (.2, -1, .2)), **arm('L', (.52, -.30, -1), (-.10, -.9, -.35), (-.2, -1, .2))}
RAGE = {**arm('R', (-.90, -.45, .30), (-.25, -.60, 1), (-.1, -.55, 1)), **arm('L', (.90, -.45, .30), (.25, -.60, 1), (.1, -.55, 1))}
mx = lambda A, B_, u: {k: np.asarray(A[k], float) * (1 - u) + np.asarray(B_[k], float) * u for k in A}
TB, TC = 1.32, 3.05
def p07(i, t):
    only(Dm); L1 = 1.0 if t > .34 and not (.40 < t < .46) else 0; L2 = 1.0 if t > .64 and not (.70 < t < .76) else 0; hd0 = np.array((0, -1.28, 7.3))
    if t < TB: Dm.pose(BASE, t, lens=(L2, L1), rot={'spine03': (10, 0, 0), 'neck01': (14, 0, 0), 'head': (22 - 3 * t, 0, 6 - 6 * t)}, curl=(45, 45), thumb=(10, 10)); look(cam, hd0 + np.array((.2, -10.5 + 1.1 * t, .5)), hd0 + np.array((0, 0, .25)), 38, roll=3); sun('key', (.3, .9, -.2), .02); sun('rim', (-.9, .5, .3), .55 * max(L1, L2) + .1); sun('fill', (.1, -1, .4), .06); return ink(shoot(S), lab(t, 0, 0) * .35, i, {**PD, 'rim': '#4c6b1c'})
    u = back((t - TB) / .22, 1.8); la = math.sin(t * 34) * (t > TC + .1); k = sm(TC - .10, TC + .28, t); K = mx(BASE, RAGE, back((t - TC + .06) / .36, 1.6) if t > TC - .06 else 0); Dm.pose(K, t, lens=1.15 + .15 * math.sin(t * 30), wild=.22, rot={'spine03': (10 - 20 * k + 1.5 * la, 0, 3 * math.sin(t * 2.1)), 'neck01': (10 - 14 * k, 0, 0), 'head': (16 * (1 - u) + 2 - 13 * k + 2.4 * la, 5 * math.sin(t * 1.7), -6 + 8 * math.sin(t * 1.3))}, curl=(45 - 15 * k, 45 - 15 * k), thumb=(10, 10), spread=(8, 8))
    hj = Dm.B.J['head'][0]; hd = np.array((hj[0] * .6, hj[1], hj[2] - .02 * la)); a = hd + np.array((.8 - .35 * (t - TB), -6.7 + .30 * (t - TB), -1.35)); b = hd + np.array((.05, 0, -.62)); a2 = hd + np.array((-.8, -13.2 + .5 * (t - TC), -3.6)); b2 = hd + np.array((0, 0, 1.15)); look(cam, a * (1 - k) + a2 * k, b * (1 - k) + b2 * k, 33 - 3 * k, roll=-6 + 9 * k)
    fl = t < TB + .10 or 1.95 < t < 2.03 or TC + .30 < t < TC + .42 or 4.35 < t < 4.45; sun('key', (.30, -.70, -.66) if not fl else (-.5, -.6, .6)); sun('rim', (-.88, .35, .30)); sun('fill', (.1, -1, .4), 1.0); bg = lab(t, 0, 2.0 if fl else 1.0)
    if fl: bg = bolt(bg, (ww * .62, -20), (ww * .46, hh * .5), 60 + i // 2, 26, '#ffffff', '#8fd0ff')
    bg = coils(bg, i, .9 if (i // 2) % 5 else .2); im = ink(shoot(S), bg, i, PD)
    if k > .6:
        h1, h2 = proj(Dm.B.J['finger3-2.R'][1]), proj(Dm.B.J['finger3-2.L'][1]); im = bolt(im, h1, h2, 300 + i // 2, 20, '#fbffe8', '#9dff3a', 3, 1, .24)
        for q, h_ in enumerate((h1, h2)): rs = np.random.RandomState(i // 2 * 3 + q); an = rs.uniform(-2.8, -.3); im = bolt(im, h_, h_ + rs.uniform(200, 420) * np.array((math.cos(an), math.sin(an))), i + q * 50, 10, '#fbffe8', '#9dff3a', 1, 1, .28)
    if t < TB + .045: im = negative(im)
    elif t < TB + .16: im = flash(im, .55 * (1 - (t - TB) / .16))
    return im
def c07(t): j = math.exp(-max(0, t - TB) * 7) * (t >= TB); k = math.exp(-max(0, t - TC - .1) * 6) * (t >= TC + .1); return dict(zoom=1.0 + .045 * t / 5 + .06 * j + .04 * k, dx=(.03 * j + .02 * k) * math.sin(t * 95), dy=(.03 * j + .025 * k) * math.cos(t * 83), rot=(1.2 * j + .8 * k) * math.sin(t * 70))
def pp07(im, i, t):
    if t >= TB + .06: im = LT.name_card(im, t - TB - .06, 'DOCTOR DOOM', '1940', '1962', t2=.95, y=.715, out=TC - TB - .22)
    return im
# ------------------------------------------------ S08: he shrinks two people
FEAR = {**arm('R', (-.60, -.55, .40), (-.05, -.45, 1), (0, -.3, 1)), **arm('L', (.60, -.55, .40), (.05, -.45, 1), (0, -.3, 1)), **leg('L', (.28, -.15, -1), (.06, .12, -1)), **leg('R', (-.28, .10, -1), (-.06, .16, -1))}
SHY = {**arm('R', (-.35, -.70, -.35), (.45, -.60, .80), (.3, -.4, 1)), **arm('L', (.40, -.65, -.40), (-.45, -.60, .80), (-.3, -.4, 1)), **leg('L', (.20, -.20, -1), (.02, .20, -1)), **leg('R', (-.25, .10, -1), (.05, .22, -1))}
NAT = {**arm('R', (-.35, -.10, -1), (-.10, -.45, -1), (-.05, -.5, -1)), **arm('L', (.35, -.10, -1), (.10, -.45, -1), (.05, -.5, -1)), **leg('L', (.25, -.10, -1), (.05, .10, -1)), **leg('R', (-.25, .08, -1), (-.05, .12, -1))}
table = Bag().add(superbox(46, 26, 2, 14, 24, 10), '#46356a', M=M4(t=(0, 12, -2)))
for q_ in range(-4, 5): table.add(tube(np.array([(q_ * 7.0 + 3.5, y_, .02) for y_ in np.linspace(-0.5, 24, 12)]), .07, 6), '#241a3c')
for q_ in range(4): table.add(tube(np.array([(x_, 1.5 + q_ * 7.0, .02) for x_ in np.linspace(-22, 22, 16)]), .07, 6), '#241a3c')
table = table.obj('table', auto=30)
def beam(im, i, p1, rx, amt=1.0, xc=None, ht=None):
    """a column of light from above: round pool on the floor, three tones, bright drops of light falling inside"""
    p1 = np.asarray(p1, float); ry = rx * .20; xc = p1[0] if xc is None else xc; ht = rx * .72 if ht is None else ht; out = im; H_, W_ = im.shape[:2]; m = np.zeros((H_, W_), np.uint8)
    for k, c, al in ((1.0, '#5cc81c', .46), (.80, '#a4f436', .30), (.26, '#fbffe8', .50)):
        j = 1 + .05 * math.sin(i * 2.1 + k * 5); a = np.linspace(0, 2 * math.pi, 60); E_ = np.stack([p1[0] + rx * k * j * np.cos(a), p1[1] + ry * k * j * np.sin(a)], 1); P = np.concatenate([[(xc - ht * k * j, -80.0), (xc + ht * k * j, -80.0)], E_]); h_ = cv2.convexHull(P.astype(np.float32)); m[:] = 0; cv2.fillPoly(m, [(h_ * 8).astype(np.int32)], 255, cv2.LINE_AA, 3); f = m.astype(np.float32)[..., None] / 255 * amt * al; out = out * (1 - f) + rgb(c) * f
    m[:] = 0; rs = np.random.RandomState(4)
    for q in range(22):                                                                              # falling light
        u = rs.uniform(-.92, .92); v = (rs.rand() + i * .055 * (1 + .5 * rs.rand())) % 1.15 - .1; l = .05 + .07 * rs.rand(); X = lambda w: (xc + u * ht + (p1[0] + u * rx - xc - u * ht) * w, -80 + (p1[1] + ry * .6 * math.cos(u * 2.2) + 80) * w); a_, b_ = X(max(0, v)), X(min(1, max(0, v + l))); cv2.line(m, (int(a_[0] * 8), int(a_[1] * 8)), (int(b_[0] * 8), int(b_[1] * 8)), 255, 4 + int(rs.rand() * 5), cv2.LINE_AA, 3)
    a = np.linspace(0, 2 * math.pi, 80); E_ = np.stack([p1[0] + rx * np.cos(a), p1[1] + ry * np.sin(a)], 1); m2 = np.zeros_like(m); fr = (a > .06) & (a < math.pi - .06); cv2.polylines(m2, [(E_[fr] * 8).astype(np.int32)], False, 255, 9, cv2.LINE_AA, 3)
    for m_, c, al in ((m, '#fdfff0', .80), (m2, '#efffc0', .95)): f = m_.astype(np.float32)[..., None] / 255 * amt * al; out = out * (1 - f) + rgb(c) * f
    return out
A1 = 1.62
def shrink(t):
    """in three jumps"""
    s = 1.0
    for a, b in ((.42, .62), (.74, .40), (1.06, .17)): s = s + (b - s) * back(np.clip((t - a) / .16, 0, 1), 1.6)
    return s
def p08a(i, t):
    Dm_, h = None, 0
    if t < A1:
        only(Jn, Wn); s = shrink(t); v = sm(.30, .46, t); Kj, Kw = mx(NAT, FEAR, v), mx(NAT, SHY, v); wb = math.sin(t * 40) * .02 * (t > .4); Jn.pose(Kj, t, at=(-4.0 * s ** .8, 0, 0), size=s * (1 + wb), look_=(.02, .05), rot={'head': (-18 * v, 0, 0)}, curl=(10, 10), head=1.35); Wn.pose(Kw, t, at=(4.0 * s ** .8, 0, 0), size=s * (1 - wb), look_=(-.02, .05), rot={'head': (-18 * v, 0, 0)}, curl=(15, 15), head=1.35); table.hide_render = False
        cs = max(.30, s) ** .55; look(cam, (0, -26.5 * cs, 4.2 * cs + .8), (0, 0, 8.4 * cs + .1), 30, roll=2 * math.sin(t * 2)); sun('key', (-.35, -.80, .55)); sun('rim', (.75, .55, .35)); sun('fill', (.3, -1, 0)); bg = lab(t, 1, 1.0); im = ink(shoot(S), bg, i, PD)
        if .34 < t < 1.36: p1 = proj((0, 0, 0)); im = beam(im, i, p1, abs(proj((4.0 * s ** .8 + 4.3 * s, 0, 0))[0] - p1[0]), .92 * sm(.34, .42, t) * (1 - sm(1.28, 1.36, t)))
        for a in (.42, .74, 1.06):
            if a <= t < a + .22: u = (t - a) / .22; p1 = proj((0, 0, 7 * s)); r = ww * (.15 + .75 * eout(u, 2)); m = np.zeros((hh, ww), np.uint8); cv2.ellipse(m, (int(p1[0]), int(p1[1])), (int(r), int(r * 1.15)), 0, 0, 360, 255, max(2, int(46 * (1 - u))), cv2.LINE_AA); f = m.astype(np.float32)[..., None] / 255; im = im * (1 - f) + rgb('#e8ffb0') * f
            if a <= t < a + .045: im = flash(im, .6)
        return im
    q = t - A1; only(Jn, Wn, Dm); table.hide_render = False; dn = eout(q / .30, 2.4); hit = q > .30; jl = math.exp(-max(0, q - .30) * 9) * math.sin(max(0, q - .30) * 40) * hit
    Jn.pose(mx(FEAR, SHY, 0), t, at=(-2.0, 0, 0 + .5 * abs(jl)), size=.36, look_=(0, .06), rot={'head': (-22, 0, 0)}, curl=(8, 8), head=1.35); Wn.pose(SHY, t, at=(2.0, .2, .5 * abs(jl)), size=.36, look_=(0, .06), rot={'head': (-22, 0, 0)}, curl=(12, 12), head=1.35); top = 13.2 + 14 * (1 - dn); GRAB = {**arm('R', (-.30, -1, .05), (.12, -.90, -.42), (0, -.12, -1)), **arm('L', (.5, .3, -1), (.2, .3, -1), (.1, .2, -1))}
    kw = dict(t=t, curl=(30, 46), thumb=(10, 34), spread=(0, 4)); Dm.pose(GRAB, **kw); f = np.mean([Dm.B.J[f'finger{k}-3.R'][1] for k in (1, 2, 3, 4)], 0); K_ = 7.0; Dm.pose(GRAB, xf=(K_, np.array((0, -.6, top + 1.6)) - f * K_), **kw)
    look(cam, (0, -24.5, 6.0), (0, 0, 7.9), 27); sun('key', (-.35, -.75, .60)); sun('rim', (.75, .55, .35)); sun('fill', (.3, -1, 0)); im = ink(shoot(S), lab(t, 1, 1.0, 14.0), i, PD); im = dome(im, 6.4, top - 1.2, z0=14 * (1 - dn)); _b['dq'] = q
    if .30 <= q < .345: im = flash(im, .6)
    return im
def c08a(t): j = sum(math.exp(-(t - a) * 12) * (t >= a) for a in (.42, .74, 1.06)) * (t < A1); k = math.exp(-max(0, t - A1 - .30) * 8) * (t >= A1 + .30); return dict(zoom=1.0 + .03 * j + .05 * k, dx=.015 * j * math.sin(t * 95) + .03 * k * math.sin(t * 90), dy=.015 * j * math.cos(t * 83) + .04 * k * math.cos(t * 77), rot=.8 * k * math.sin(t * 70))
def dome(im, R, top, z0=0.0, tint=.10, lw=9):
    """a glass bell over the small ones, painted on top"""
    cyl = top - R; a = np.linspace(0, math.pi, 30); P = [proj((R * math.cos(q), 0, z0 * 0 + cyl + R * math.sin(q) + 0)) for q in a]; P = [proj((R, 0, z0))] + P + [proj((-R, 0, z0))]; m = np.zeros((hh, ww), np.uint8); q8 = (np.array(P) * 8).astype(np.int32); b = [proj((R * math.cos(q), R * math.sin(q), z0)) for q in np.linspace(0, 2 * math.pi, 50)]; cv2.fillPoly(m, [q8], 255, cv2.LINE_AA, 3); f = m.astype(np.float32)[..., None] / 255 * tint; im = im * (1 - f) + rgb('#d8ffe8') * f; m[:] = 0; cv2.polylines(m, [q8], False, 255, lw + 7, cv2.LINE_AA, 3); cv2.polylines(m, [(np.array(b) * 8).astype(np.int32)], True, 255, lw + 7, cv2.LINE_AA, 3); f = m.astype(np.float32)[..., None] / 255; im = im * (1 - f) + rgb('#0a0614') * f; m[:] = 0; cv2.polylines(m, [q8], False, 255, lw - 2, cv2.LINE_AA, 3); cv2.polylines(m, [(np.array(b) * 8).astype(np.int32)], True, 255, lw - 2, cv2.LINE_AA, 3); f = m.astype(np.float32)[..., None] / 255; im = im * (1 - f) + rgb('#e6fff2') * f
    kp = proj((0, 0, top + .75)); kr = float(abs(proj((.85, 0, top))[0] - kp[0])); [cv2.circle(im, (int(kp[0]), int(kp[1])), int(kr + d_), tuple(float(v) for v in rgb(c_)), -1, cv2.LINE_AA) for d_, c_ in ((8, '#0a0614'), (0, '#9fd8c8'), (-kr * .45, '#e6fff2'))]
    for x_, w_, za, zb in ((-.80, .10, .10, .74), (-.62, .035, .16, .70), (.84, .05, .30, .66)):
        m[:] = 0; za, zb = z0 + (cyl - z0) * za, z0 + (cyl - z0) * zb + R * .35; A_ = [proj((R * (x_ - w_ / 2) * (1 - .10 * s_ ** 4), 0, za + (zb - za) * s_)) for s_ in np.linspace(0, 1, 8)]; B_ = [proj((R * (x_ + w_ / 2) * (1 - .10 * s_ ** 4), 0, za + (zb - za) * s_)) for s_ in np.linspace(1, 0, 8)]; cv2.fillPoly(m, [(np.array(A_ + B_) * 8).astype(np.int32)], 255, cv2.LINE_AA, 3); f = m.astype(np.float32)[..., None] / 255 * .62; im = im * (1 - f) + rgb('#ffffff') * f
    return im
class Bug:
    """a spider, bigger than the two people"""
    def __init__(s):
        s.legs = [(sg, k) for sg in (-1, 1) for k in range(4)]; b = Bag(); V, F = superbox(1.5, 2.0, 1.3, 2, 30, 20, .02, 3); b.add((V + (0, 2.4, .3), F), '#3a2430'); b.add(superbox(1.05, 1.25, .85, 2, 24, 16), '#52333f'); rs = np.random.RandomState(3)
        for j in range(8): b.add(superbox(.17 if j < 2 else .11, .17 if j < 2 else .11, .17 if j < 2 else .11, 2, 12, 8), '#c8ff5a', 1.2, M=M4(t=((-1) ** j * (.22 + .22 * (j // 2 % 3)), -1.05 + .10 * (j // 2), .42 + .16 * (j // 3))))
        for q in (-1, 1): b.add(tube([(q * .35, -1.1, -.1), (q * .45, -1.6, -.2), (q * .30, -1.95, -.55)], [.20, .16, .03], 8), '#1c1018')
        for j in range(90): d = nrm(rs.normal(0, 1, 3)); d[2] = abs(d[2]); p = d * (1.5, 2.0, 1.3) + (0, 2.4, .3); b.add(tube([p, p + d * .30, p + d * .55 + (0, .12, 0)], [.05, .035, .005], 5), '#1c1018')
        s.o = b.obj('bug', auto=60); s.V = b.V.copy(); s.lg = [mesh(f'bl{j}', *tube(np.array([(0, i, 0.) for i in range(12)]), .2, 8), col=rgb('#3a2430')) for j in range(8)]
    def hide(s, h): [setattr(o, 'hide_render', bool(h)) for o in [s.o] + s.lg]
    def pose(s, t, M, walk=1.0):
        R, o = M[:3, :3], M[:3, 3]; move(s.o, s.V @ R.T + o)
        for j, (sg, k) in enumerate(s.legs): ph = t * 11 * walk + (k % 2) * math.pi + (sg > 0) * math.pi; sw = math.sin(ph) * .30; lf = max(0, math.cos(ph)) * .55; a = (-.95 + k * .62) + sw; d = np.array((sg * math.cos(a), math.sin(a), 0)); p0 = np.array((sg * .75, -.55 + k * .42, .1)); p1 = p0 + d * 1.5 + (0, 0, 1.55 + lf); p2 = p0 + d * 3.3 + (0, 0, .55 + lf); p3 = p0 + d * 4.5 + (0, 0, -.75 + lf * .7); s_ = np.linspace(0, 1, 4); P = np.concatenate([p0 + (p1 - p0) * s_[:, None], p1 + (p2 - p1) * s_[1:, None], p2 + (p3 - p2) * s_[1:, None]]); P = np.concatenate([P, P[-1:] + d * .1, P[-1:] + d * .2]); move(s.lg[j], tube(P @ R.T + o, [.24, .26, .24, .20, .20, .19, .16, .13, .11, .07, .05, .02], 8)[0])
def p08b(i, t):
    only(Jn, Wn, Dm); Bg.hide(False); table.hide_render = False; hm = lambda f, p: .5 + .5 * math.sin(t * f + p); K1 = {**FEAR, **arm('R', (-.45, -.85, .30 + .25 * hm(13, 0)), (-.05, -.75, .75), (0, -.4, 1)), **arm('L', (.45, -.85, .30 + .25 * hm(13, 3.1)), (.05, -.75, .75), (0, -.4, 1))}; u = sm(0, 3.2, t); e = eout(t / .55, 2.6)
    Jn.pose(K1, t, at=(-2.35, -1.2, 0), size=.44, look_=(.05, .04), rot={'head': (-14, 0, -16), 'spine03': (4, 0, 0)}, curl=(12, 12), head=1.4); Wn.pose(SHY, t, at=(2.35, -.6, 0), size=.44, look_=(-.04, .06), rot={'head': (-18, 0, 14 + 3 * math.sin(t * 9))}, curl=(16, 16), head=1.4)
    kw = dict(t=t, wild=.2, lens=1.1 + .15 * math.sin(t * 20), rot={'spine03': (16, 0, 0), 'neck01': (12, 0, 0), 'head': (4 + 3 * math.sin(t * 1.6), 7 * math.sin(t * .9) - 5, 0)}, curl=(45, 45), thumb=(10, 10)); Dm.pose(BASE, **kw); f = Dm.B.J['head'][0]; K_ = 7.2; Dm.pose(BASE, xf=(K_, np.array((0, 26, 15.0 - 22 * (1 - e))) - f * K_), **kw)
    bz = 13.6 - 2.6 * u; R_ = np.stack([np.array((1.0, 0, 0)), np.array((0, .10, 1.0)), np.array((0, -1.0, .10))], 1); R_ = R_ @ turn((0, 0, 1), 158 + 6 * math.sin(t * 2)); Bg.pose(t, M4(R_ * .92, (5.2 - .5 * u, -7.4, bz)), 1.0)
    look(cam, (-.5 + .6 * u, -27.5 + 3.0 * u, 5.4), (.1, 0, 9.2 - .5 * u), 27, roll=-2 + 3 * u); sun('key', (.10, -.72, -.45) if False else (-.40, -.80, .45)); sun('rim', (.75, .55, .35)); sun('fill', (.3, -1, 0)); bg = coils(lab(t, 1, 1.0, 14.0), i, .5); P = shoot(S); im = ink(P, bg, i, PD); _b['bug'] = None; im2 = dome(im, 6.6, 14.6)
    # the spider sits on the glass: draw it again over the glass
    al = (P['a'] > .5) & (P['z'] < np.linalg.norm(np.array(cam.location) - (4, -7.4, bz)) + 2.2); bp = proj((5.0, -7.4, bz)); gx, gy = grid(hh, ww); al = al & (np.hypot(gx - bp[0], gy - bp[1]) < ww * .34); al = cv2.GaussianBlur(cv2.dilate(al.astype(np.float32), np.ones((7, 7))), (0, 0), 1.0)[..., None]; return im2 * (1 - al) + im * al
def c08b(t): k = math.exp(-((t * 13 / math.pi) % 1) * 5) * .004; return dict(zoom=1.0 + .012 * t, dx=k * math.sin(t * 90), dy=k)
# ------------------------------------------------ S09: the two names
T1, T2, T3 = .34, 1.04, 1.70
def p09(i, t):
    Bg.hide(True); table.hide_render = True; k = 1 if t >= T2 - .12 else 0; q = Wn if k else Jn; only(q); a = (t - T2 + .12) if k else t; jit = math.sin(t * 31) * .8
    if not k: Jn.pose({**FEAR}, t, at=(0, 0, 0), look_=(.02, .05), rot={'head': (-10 + jit, 3, -8)}, curl=(8, 8), head=1.25); c = Jn.T_(Jn.B.J['head'][0][None])[0]
    else: Wn.pose(SHY, t, at=(0, 0, 0), look_=(-.02, .05), rot={'head': (-10 + jit, -3, 10)}, curl=(14, 14), head=1.25); c = Wn.T_(Wn.B.J['head'][0][None])[0]
    look(cam, c + np.array((-.6 if not k else .6, -10.2 + .8 * a, -1.2)), c + np.array((0, 0, -.55)), 34, roll=(-7 if not k else 7)); sun('key', (-.45, -.75, .50) if not k else (.45, -.75, .50)); sun('rim', (.8, .5, .3) if not k else (-.8, .5, .3)); sun('fill', (.2, -1, 0)); bg = rays(grad(hh, ww, '#1c0f3a', '#3f8f1c' if not k else '#a02a78', 1.0), .5, .42, '#6fd31f' if not k else '#e0469a', 22, 5 + k, amt=.65, turn=t * .15); im = ink(shoot(S), bg, i, {**PD, 'rim': '#d8ff7a' if not k else '#ff9ad8'}); return im
def pp09(im, i, t):
    for t0, tx, tm, c1 in ((T1, 'JAN', T2 - .12, '#ffd93b'), (T2, 'WANDA', 99, '#ffd93b')):
        if t0 <= t < tm: im = LT.slam(im, _w(tx), t - t0, W * .5, H * .665, rot=-5 if tx == 'JAN' else 4)
    return im
_ws = {}
def _w(tx, size=330):
    if tx not in _ws: _ws[tx] = LT.word(tx, size, fill='#ffd93b')
    return _ws[tx]
def c09(t): j = sum(math.exp(-(t - a) * 10) * (t >= a) for a in (T1, T2)); return dict(zoom=1.0 + .05 * j + .02 * t, dx=.02 * j * math.sin(t * 95), dy=.025 * j * math.cos(t * 83), rot=.8 * j * math.sin(t * 70))
Dm = Jn = Wn = Bg = None
def cast(*n):
    global Dm, Jn, Wn, Bg
    if 'd' in n: Dm = Doom(); CAST.append(Dm)
    if 'j' in n: Jn = Folk('jan', 0, '#2f8fd8', '#f0c040', '#f0c95a'); Wn = Folk('wanda', 1, '#f1eefa', '#c03a7a', '#3a2030'); CAST.extend([Jn, Wn])
    if 'b' in n: Bg = Bug(); Bg.hide(True)
SH = dict(S07=(134, p07, c07, pp07, 'd'), S08a=(66, p08a, c08a, None, 'dj'), S08b=(86, p08b, c08b, None, 'djb'), S09=(66, p09, c09, pp09, 'jb'))
if __name__ == '__main__':
    w = sys.argv[1]; n, f, c, pp, who = SH[w]; cast(*who); table.hide_render = w in ('S07', 'S09')
    if len(sys.argv) > 2: ids = [int(q) for q in sys.argv[2].split(',')]; run(w, n, f, c, pp, only=ids); sheet(w + '_t', ids, f't/{w}.jpg', int(sys.argv[3]))
    else: run(w, n, f, c, pp)
