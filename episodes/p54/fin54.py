# fin54.py : pictures + cinema lens, weather, photo frames, red marker, title, words -> the finished Short (1080x1920)
#   python3 fin54.py still 10,20,30 sheet.jpg | frames 0 2 (part, of) | film out.mp4
import sys, json, os, subprocess, math, numpy as np, cv2, skia; sys.path[:0] = ['/home/claude/bl', '/home/claude/p29']; cv2.setNumThreads(1)
import lens as LE
P = '/home/claude/p54'; TL = json.load(open(P + '/build/timeline.json')); C, D, L, END = TL['cuts'], TL['dur'], TL['lines'], TL['end']; VJ = json.load(open(P + '/build/voices.json'))['lines']; N = int(round(END * 24)); W, H = 1080, 1920; CJ = json.load(open(P + '/build/cuts.json')); NM, FB = CJ['names'], CJ['fb']; F0 = dict(zip(NM, FB)); EV = {}
for q_ in 'ABC':
    if os.path.exists(f'{P}/build/ev_{q_}.json'): EV.update({int(k): v for k, v in json.load(open(f'{P}/build/ev_{q_}.json')).items() if not (q_ == 'A' and False)})
TF = skia.Typeface.MakeFromFile('/root/.fonts/LuckiestGuy-Regular.ttf'); _f = {}
def font(z): return _f.setdefault(int(z), skia.Font(TF, int(z)))
def cl(x): return max(0., min(1., x))
def back(u, s=1.9): u = cl(u) - 1; return u * u * ((s + 1) * u + s) + 1
def ease(u): u = cl(u); return u * u * (3 - 2 * u)
def eout(u): u = cl(u); return 1 - (1 - u) ** 3
def lerp(a, b, k): return a + (b - a) * k
def paint(col, stroke=0): p = skia.Paint(AntiAlias=True, Color=skia.Color(*col)); (p.setStyle(skia.Paint.kStroke_Style), p.setStrokeWidth(stroke), p.setStrokeJoin(skia.Paint.kRound_Join), p.setStrokeCap(skia.Paint.kRound_Cap)) if stroke else None; return p
def word(c, s, x, y, z, col, rot=0., k=1., ink=.17, a=255):
    f = font(z); w = f.measureText(s); c.save(); c.translate(x, y); c.rotate(rot); c.scale(k, k); q = z * ink; c.drawString(s, -w / 2 + z * .03, z * .36 + z * .055, f, paint((10, 6, 18, int(a * .55)), q)); c.drawString(s, -w / 2, z * .36, f, paint((16, 10, 26, a), q)); c.drawString(s, -w / 2, z * .36, f, paint((*col, a))); c.restore(); return w
WH, YE, TMc, MMc, KID, MOMc, DK = (255, 255, 255), (255, 214, 60), (190, 236, 190), (240, 150, 255), (255, 214, 60), (255, 143, 196), (255, 92, 84)
w0 = lambda k, i: L[k] + VJ[k]['words'][i]['start']; le = lambda k: L[k] + VJ[k]['len']; Y0 = 1500
CAP = [(L['01'], 0, 'WHY IS', 120, 540, Y0, KID, 0), (w0('01', 2) - .02, 0, 'HE', 230, 540, Y0, DK, 5), (w0('01', 3), 0, 'IN MY', 120, 540, Y0, KID, 0), (w0('01', 5), C['s1'], 'BABY PHOTO?!', 142, 540, Y0, KID, 0),
       (L['02'], le('02') + .12, "HE'S HERE.", 136, 540, Y0, KID, 0), (L['03'], le('03') + .10, 'AND HERE.', 146, 540, Y0, KID, 0), (L['04'], C['s3'], 'AND HERE?!', 172, 540, Y0, KID, 5), (L['05'], w0('05', 1) - .05, "THAT'S...", 124, 540, Y0, KID, 0), (w0('05', 1), C['s4'], 'TONIGHT.', 176, 540, Y0, DK, 3),
       (L['06'], C['s5'], 'HI.', 150, 300, 1180, TMc, 0), (C['s5'] + .02, C['s6'] - .06, 'AAAAAH!!!', 215, 540, 1590, WH, 13),
       (L['09'], 0, "IT'S NOT", 126, 540, Y0, TMc, 0), (w0('09', 2), 0, 'WHAT IT', 126, 540, Y0, TMc, 0), (w0('09', 4), C['s6b'], 'LOOKS LIKE!', 150, 540, Y0, TMc, 3),
       (L['10'], w0('10', 2) - .03, "HE'S WALKING!", 128, 540, 1560, MOMc, 0), (w0('10', 2), C['s8'], "HE'S WALKING!", 146, 540, 1560, MOMc, 4),
       (L['11'], w0('11', 3) - .04, "I'M DOING IT!", 128, 540, 1560, KID, 0), (w0('11', 3), L['12'], 'ALL BY MYSELF!', 140, 540, 1560, KID, 0), (L['12'], w0('12', 1) - .02, 'YES...', 110, 330, 560, TMc, 6), (w0('12', 1), w0('12', 2) - .02, 'YOU...', 110, 330, 560, TMc, 6), (w0('12', 2), C['s10'], 'ARE...', 110, 330, 560, TMc, 6),
       (L['23'], w0('23', 2) - .02, 'GIVE US...', 104, 560, 1420, DK, 5), (w0('23', 2), C['s10b'] + .02, 'THE BOY...', 118, 560, 1420, DK, 6), (L['13'], 0, 'NOT', 200, 540, 1560, TMc, 3), (w0('13', 1), 0, 'THIS', 200, 540, 1560, TMc, 3), (w0('13', 2), L['13'] + VJ['13']['words'][-1]['end'] + .05, 'ONE.', 230, 540, 1560, TMc, 4),
       (L['14'], w0('14', 3) - .10, 'IT WAS YOU.', 118, 540, Y0, KID, 0), (w0('14', 3), le('14') + .08, 'THE WHOLE TIME.', 112, 540, Y0, KID, 0), (L['15'], C['s12'], 'WHY?', 132, 540, Y0, KID, 0), (L['16'], w0('16', 2) - .03, 'YOU WAVED', 120, 540, 1560, TMc, 0), (w0('16', 2), C['s13'] - .05, 'AT ME.', 134, 540, 1560, TMc, 0),
       (L['17'], le('17') + .14, 'ME?', 160, 540, 1480, TMc, 0), (L['18'], w0('18', 2) - .03, 'THIS TIME,', 120, 540, 1580, KID, 0), (w0('18', 2), le('18') + .04, "YOU'RE IN FRONT.", 118, 540, 1580, KID, 0), (L['19'], C['s16'] - .16, 'CHEEEEESE!', 160, 540, 1580, TMc, 4),
       (L['20'], w0('20', 1) - .05, 'WAIT...', 130, 540, 1560, KID, 0), (w0('20', 1), 0, 'WHY IS', 124, 540, 1560, KID, 0), (w0('20', 3) - .02, 0, 'SHE', 220, 540, 1560, DK, 5), (w0('20', 4), C['s16b'], 'IN THE PHOTO?!', 136, 540, 1560, KID, 0), (L['21'], END, 'HI, SWEETIE!!!', 160, 540, 1590, MMc, 5)]
CAP = [(t0, t1 or CAP[i + 1][0] - .02, *q) for i, (t0, t1, *q) in enumerate(CAP)]
TOP = {'s7': .17, 's8': .115, 's9': .015, 's10': .09, 's13': .13, 's16b': .14}; PGI = {'s7': 2, 's8': 3, 's9': 4, 's10': 5, 's13': 1, 's16b': 6}; ROT = {1: 1.2, 2: -1.4, 3: .9, 4: -1.0, 5: 2.6, 6: -1.2}
# where he is in every photo (share of the photo: x, y, radius)
SPOT = json.load(open(P + '/build/spots.json')) if os.path.exists(P + '/build/spots.json') else {'1': [.61, .27, .20], '2': [.83, .30, .19], '3': [.30, .12, .15], '4': [.46, .14, .20], '5': [.60, .28, .28], '6': [.42, .25, .17]}
MARK = [('s0', 1, w0('01', 2) - .02, .38), ('s2', 2, L['02'] - .02, .26), ('s2', 3, L['03'] + .04, .30), ('s2', 4, L['04'] + .04, .30), ('s16', 6, w0('20', 3) - .02, .34)]
FLIP = {2: L['03'] - .36, 3: L['04'] - .36, 4: C['s3'], 1: C['s1'], 6: C['s16b']}                # a circle stays until its page turns
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); RR = np.hypot((xx - 540) / 540 * .82, (yy - 940) / 960 * .92)
GR = {}                                                                                # per shot: tint, lift, contrast, saturation, vignette, glow
for k in NM: GR[k] = dict(t=(1.0, 1.0, 1.0), l=.0, c=1.04, s=1.05, v=.30, g=.16)
for k in ('s0', 's1', 's2', 's3', 's4', 's6b', 's16'): GR[k].update(t=(1.0, .985, .95), v=.50, g=.18, c=1.06)
for k in ('s7', 's13b'): GR[k].update(t=(1.015, 1.0, .965), l=.004, v=.32, g=.13, s=1.06, e=.93)
GR['s13'].update(t=(1.01, 1.0, .98), l=.002, v=.36, g=.16, s=1.06, e=.92); GR['s13b'].update(t=(1.01, 1.0, .98), g=.18, v=.38, e=.95); GR['s8'].update(t=(.97, 1.0, 1.05), l=.012, s=.92, v=.34, g=.24); GR['s9'].update(t=(1.03, 1.005, .93), l=.006, v=.28, g=.16, s=1.05, e=.96); GR['s10b'].update(c=1.10, v=.42, s=1.0)
for k in ('s11', 's12', 's14', 's14b', 's15', 's16b'): GR[k].update(t=(1.03, 1.0, .945), l=.004, v=.38, g=.16)
GR['s10bd'] = {**GR['s10b'], 'e': 1.36, 'v': .30, 'l': .012}
def grade(u, k):
    g = GR[k]; u = u * g.get('e', 1.0); u = np.where(u > .70, .70 + (u - .70) * .80, u); b = np.clip(u - .74, 0, 1); s_ = cv2.resize(b, (W // 4, H // 4), interpolation=cv2.INTER_AREA); q = cv2.GaussianBlur(s_, (0, 0), 5) * .6 + cv2.GaussianBlur(s_, (0, 0), 16) * .8; u = u + g['g'] * 2.2 * cv2.resize(q, (W, H)); u = u * np.array(g['t'], np.float32); m = u.mean(2, keepdims=True); u = m + (u - m) * g['s']; u = (u - .45) * g['c'] + .45 + g['l']; return u * (1 - g['v'] * np.clip(RR - .42, 0, 1.2) ** 1.7)[..., None]
def printed(u, k):
    """the look of an old printed photo, k = how much"""
    if k <= 0: return u
    m = u.mean(2, keepdims=True); q = u * .82 + m * .18; q = (.05 + q * .90) * np.array([1.05, 1.0, .88], np.float32); return u * (1 - k) + q * k
_pg = {}
def pagepic(i):
    if i not in _pg: a = cv2.imread(f'{P}/build/page{i}.png'); a = cv2.resize(a, (1200, 1600), interpolation=cv2.INTER_AREA) if a.shape[1] != 1200 else a; _pg[i] = cv2.cvtColor(a, cv2.COLOR_BGR2RGB).astype(np.float32) / 255
    return _pg[i]
PX, PY, PW = .075 * 1200, .065 * 1600, .85 * 1200; BORD = 34 / PW
def framed(u, name, e, k):
    """u = the living picture; e 0..1: the printed photo on its page opens until it fills everything; k = size of the photo at the start"""
    i = PGI[name]; top = TOP[name]; ch = W * 1.25; y0 = top * H; kk = lerp(k, 1.0, e); rot = ROT[i] * (1 - e); cx, cy = W / 2, y0 + ch / 2; sx, sy = lerp(540, cx, e), lerp(905, cy, e); M = cv2.getRotationMatrix2D((cx, cy), rot, kk); M[0, 2] += sx - cx; M[1, 2] += sy - cy; live = cv2.warpAffine(u, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    a, b = lerp(y0, -40, e), lerp(y0 + ch, H + 40, e); x0, x1 = lerp(0, -40, e), lerp(W, W + 40, e); R = np.array([[x0, a], [x1, a], [x1, b], [x0, b]], np.float32); R = R @ M[:, :2].T + M[:, 2]; mk = np.zeros((H, W), np.float32); cv2.fillConvexPoly(mk, np.round(R * 16).astype(np.int32), 1.0, cv2.LINE_AA, 4)
    pw_in = PW - 2 * 34; sc = W / pw_in; A = np.array([[sc, 0, -(PX + 34) * sc], [0, sc, y0 - (PY + 34) * sc]]); Q = np.vstack([M, [0, 0, 1]]) @ np.vstack([A, [0, 0, 1]]); pg = cv2.warpAffine(pagepic(i), Q[:2], (W, H), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_CONSTANT, borderValue=(.16, .11, .09)); pg = pg * (.80 - .30 * np.clip(RR - .3, 0, 1))[..., None]
    if e > .02: g_ = .02 * e; B2 = np.array([[x0 - 70, a - 70], [x1 + 70, a - 70], [x1 + 70, b + 70], [x0 - 70, b + 70]], np.float32); B2 = B2 @ M[:, :2].T + M[:, 2]; bm = np.zeros((H, W), np.float32); cv2.fillConvexPoly(bm, np.round(B2 * 16).astype(np.int32), 1.0, cv2.LINE_AA, 4); pg = pg * (1 - bm[..., None]) + np.array([.95, .93, .88], np.float32) * bm[..., None]
    return pg * (1 - mk[..., None]) + live * mk[..., None]
def zoomed(u, z, fx, fy, tx=.5, ty=.5):
    """the point (fx, fy) of the picture stands at (tx, ty) of the screen when z is large"""
    if z < 1.003: return u
    M = np.float32([[z, 0, tx * W - fx * W * z], [0, z, ty * H - fy * H * z]]); M[0, 2] = min(0, max(W - W * z, M[0, 2])); M[1, 2] = min(0, max(H - H * z, M[1, 2])); return cv2.warpAffine(u, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
def homog(rec):
    q = rec['trk']; dst = np.array([[q[k][0] * W, (1 - q[k][1]) * H] for k in ('p00', 'p10', 'p11', 'p01')], np.float32); return cv2.getPerspectiveTransform(np.array([[0, 0], [1, 0], [1, 1], [0, 1]], np.float32), dst)
def at_(Hm, u, v): p = Hm @ np.array([u, v, 1.0]); return p[:2] / p[2]
def stroke(c, pts, z, col=(226, 30, 34)):
    if len(pts) < 2: return
    pa = skia.Path(); pa.moveTo(*pts[0]); [pa.lineTo(*p) for p in pts[1:]]; q = paint((*[int(x * .45) for x in col], 90), z * 1.35); c.save(); c.translate(3, 5); c.drawPath(pa, q); c.restore(); c.drawPath(pa, paint((*col, 235), z)); q = paint((255, 120, 110, 90), z * .32); c.save(); c.translate(-z * .12, -z * .14); c.drawPath(pa, q); c.restore()
def ring(Hm, sp, k, seed):
    u, v, r = sp; r_ = np.random.default_rng(seed); a0 = -2.3 + r_.uniform(-.3, .3); n = 90; O = []
    for i in range(int(n * k) + 1): f = i / n; a = a0 + f * 2 * math.pi * 1.12; q = 1 + .05 * math.sin(2 * a + seed) + .10 * (f - .5) * (1 if f > .9 else .3); O.append(tuple(at_(Hm, u + r * q * math.cos(a), v + r * q * .86 * math.sin(a))))
    return O
def heart(Hm, k):
    O = []
    for i in range(int(110 * k) + 1): a = 2 * math.pi * (i / 110) ; x = 16 * math.sin(a) ** 3; y = -(13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)); O.append(tuple(at_(Hm, .50 + x * .0268 + .006 * math.sin(3 * a), .525 + y * .0272 + .006 * math.sin(5 * a))))
    return O
def draw(a, t, name, rec):
    a = np.dstack([a, np.full(a.shape[:2], 255, np.uint8)]).copy(); c = skia.Canvas(a)
    if rec and 'p00' in rec.get('trk', {}):
        Hm = homog(rec); wpx = np.linalg.norm(at_(Hm, 1, .4) - at_(Hm, 0, .4)); z = 17 * wpx / 1000
        for sh, pid, t0, d in MARK:
            if sh == name and t0 <= t < FLIP[pid]: stroke(c, ring(Hm, SPOT[str(pid)], ease((t - t0) / d), pid), z)
        if name == 's16': k = ease((t - C['s16'] - .34) / .85); stroke(c, heart(Hm, k), z * 1.15) if k > 0 else None
    if t < 2.05: u = cl((2.05 - t) / .15); q = 1.0; word(c, 'WHEN THE MONSTER IS IN', 540, 118, 80, WH, 0, q, a=int(255 * u)); word(c, 'ALL YOUR BABY PHOTOS', 540, 214, 92, YE, 0, q, a=int(255 * u))
    for t0, t1, s_, z, x, y, col, shk in CAP:
        if t0 <= t < t1: f = font(z).measureText(s_); z = z * min(1, 960 / f); q = back((t - t0 + .03) / .10); word(c, s_, x + shk * math.sin(t * 80), y, z, col, 0, .70 + .30 * q)
    return a[:, :, :3]
UMB = np.array([8.80, 70.95, 6.95])
def dry(P): return ((P[:, 0] - UMB[0]) ** 2 + (P[:, 1] - UMB[1]) ** 2 < 2.05 ** 2) & (P[:, 2] < UMB[2] + .5)
def flame2d(u, z, Cm, Pw, size, T, seed=0):
    """a real little flame with a warm glow, hidden when something stands in front of it"""
    x, y, d = Cm.to(np.array([Pw]))[0]
    if d < .6 or not (-60 < x < W + 60 and -60 < y < H + 60): return u
    xi, yi = int(np.clip(x, 2, W - 3)), int(np.clip(y, 2, H - 3)); vis = float((z[yi - 2:yi + 3, xi - 2:xi + 3] > d - .45).mean())
    if vis < .3: return u
    h = size * Cm.f / d; fl = 1 + .10 * math.sin(T * 23 + seed) + .06 * math.sin(T * 37); sw = .10 * math.sin(T * 9 + seed) * h; S = np.zeros((H, W, 4), np.uint8); c = skia.Canvas(S)
    for k, col in ((1.0, (255, 120, 20, 255)), (.74, (255, 178, 46, 255)), (.44, (255, 240, 170, 255))):
        hh, ww = h * k * fl, h * .36 * k; b = y + h * .5; pa = skia.Path(); pa.moveTo(x + sw * k, b - hh * 1.28); pa.cubicTo(x + ww * .9, b - hh * .62, x + ww * 1.25, b - hh * .10, x, b); pa.cubicTo(x - ww * 1.25, b - hh * .10, x - ww * .9, b - hh * .62, x + sw * k, b - hh * 1.28); c.drawPath(pa, skia.Paint(AntiAlias=True, Color=skia.Color(*col), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, max(.6, h * .02))))
    a = S[..., 3:].astype(np.float32) / 255; rgb = S[..., :3].astype(np.float32) / 255; r = np.hypot(xx - x, yy - (y - h * .15)); g = (np.exp(-(r / (h * 1.1)) ** 2) * .55 + np.exp(-r / (h * 2.6)) * .30) * vis * fl; u = u + g[..., None] * np.array([1.0, .56, .18], np.float32) * (1 - np.clip(u, 0, 1) * .6); return u * (1 - a) + rgb * a
def load(n):
    f = f'{P}/out/fr/g_{n:04d}.jpg'; im = cv2.cvtColor(cv2.imread(f), cv2.COLOR_BGR2RGB); u = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4); u = cv2.addWeighted(u, 1.30, cv2.GaussianBlur(u, (0, 0), 1.4), -.30, 0); return u.astype(np.float32) / 255
def picture(n, words=True):
    i = max(j for j in range(len(NM)) if FB[j] <= n); name = NM[i]; k = n - FB[i]; t = n / 24.; tt = k / 24.; hold = name in ('s7', 's8', 's9', 's10', 's13'); m = FB[i] if hold and k < 12 else n; u = load(m); rec = EV.get(n); zf = f'{P}/out/z/z_{m:04d}.exr'; z = LE.depth(zf) if os.path.exists(zf) else None
    if z is not None and rec:
        if rec['ap'] >= .8: u = LE.lens(u, z, max(.6, rec['foc']), rec['ap'], tol=.35)
        Cm = LE.Cam(rec, W, H); wt = max(0, tt - .5) if hold else tt
        if name == 's8': u = LE.haze(u, z, 9, 70, (.60, .68, .77), .55); u = LE.splashes(u, z, Cm, wt, (-5, 7, 64.5, 88), .02, 300, k=.5, seed=5); u = LE.splashes(u, z, Cm, wt, (7, 11.2, 64.2, 84), .41, 170, k=.5, dry=dry, seed=6); u = LE.rain(u, z, Cm, wt, ((-8, 15), (63.6, 92), (0, 15)), 3600, dry=dry, k=.62)
        if name in ('s13', 's13b'): out = lambda P_: P_[:, 0] < 9.35; wt2 = wt + (5 if name == 's13b' else 0); u = LE.haze(u, z, 14, 75, (.23, .32, .52), .45) if rec['m'][3] < 8 else u; u = LE.snow(u, z, Cm, wt2, ((8.9, 27), (-9, 15), (-1.2, 13)), 1250, v=1.35, wind=(.10, .55), size=.050, foc=max(1.5, rec['foc']), ap=9.0, dry=out)
        if name in ('s13', 's13b'): u = flame2d(u, z, Cm, (3.55, 2.6, 4.03), .34, t, 1) if name == 's13' else u; u = flame2d(u, z, Cm, (9.10, 2.12 if name == 's13' else 1.72, 5.27), .27, t, 3)
        if name == 's9': u = LE.haze(u, z, 25, 160, (.74, .87, 1.0), .35)
        if name in ('s11', 's12', 's14', 's14b', 's15'): u = LE.dust(u, z, Cm, t, ((-4, 6), (-4, 5), (3, 8.5)), 90, k=.34, foc=max(1.5, rec['foc']), ap=12)
        if name in ('s0', 's2', 's3', 's6b', 's16'): u = LE.dust(u, z, Cm, t, ((-1, 4), (-2.5, 3), (3.1, 6.5)), 40, k=.22, foc=max(1.0, rec['foc']), ap=16, size=.008)
        if name in ('s1', 's4'): u = LE.dust(u, z, Cm, t, ((-1, 5), (-3, 2), (3, 7)), 60, k=.30, foc=max(1.0, rec['foc']), ap=14, size=.009)
    u = grade(u, 's10bd' if 675 <= n < 719 else name)                                 # a dark room, but a phone has to show it
    if hold and k < 22:
        if name == 's7': e = eout(k / 13.); u = printed(u, 1 - ease(k / 14.)); u = zoomed(u, lerp(1.52, 1.0, e), .5, TOP['s7'] + .703 * .44)
        else: e = ease((k - 4) / 8.) if k < 12 else 1.0; u = printed(u, 1 - ease((k - 6) / 11.)); u = framed(u, name, e, .84) if e < 1 else u
        fl = {0: .75, 1: .42, 2: .20, 3: .08}.get(k, 0) * (.55 if name == 's7' else 1); u = u * (1 - fl) + fl
    if name == 's16b' and k < 9: e = eout(k / 9.); u = printed(u, .6 * (1 - e)); u = zoomed(u, lerp(1.62, 1.0, e), .54, TOP['s16b'] + .703 * .25)
    if name == 's16': fl = {0: .95, 1: .80, 2: .60, 3: .42, 4: .27, 5: .16, 6: .08}.get(k, 0); u = u * (1 - fl) + fl * np.array([1, .99, .96], np.float32)
    for t0, g_, dc in ((C['s5'], .07, .14), (w0('01', 2), .022, .12), (L['13'] + VJ['13']['words'][-1]['end'] + .10, .06, .20), (C['s16b'], .03, .12), (C['s14b'] + .34, .015, .15)):
        if t >= t0 and t - t0 < 1.0 and (name != 's16b' or t0 >= C['s16b']): u = zoomed(u, 1 + g_ * math.exp(-(t - t0) / dc), .5, .47, .5, .47)
    u = u + np.random.default_rng(n).normal(0, .0085, (H // 2, W // 2, 1)).astype(np.float32).repeat(2, 0).repeat(2, 1); u8 = (np.clip(u, 0, 1) * 255 + .5).astype(np.uint8); return draw(u8, t + .004, name, rec) if words else u8
if __name__ == '__main__':
    md = sys.argv[1]
    if md == 'still':
        O = [cv2.resize(picture(int(q))[:, :, ::-1], (int(os.environ.get('W', 288)),) * 1 + (int(int(os.environ.get('W', 288)) * 16 / 9),), interpolation=cv2.INTER_AREA) for q in sys.argv[2].split(',')]; nn = int(os.environ.get('N', 8)); O += [np.zeros_like(O[0])] * (-len(O) % nn if len(O) > nn else 0); cv2.imwrite(sys.argv[3], np.vstack([np.hstack(O[i:i + nn]) for i in range(0, len(O), nn)]), [1, 90])
    elif md == 'frames':
        a, b = int(sys.argv[2]), int(sys.argv[3]); os.makedirs(P + '/out/fin', exist_ok=True); rg = [int(x) for x in os.environ['RANGE'].split(',')] if os.environ.get('RANGE') else (0, N - 1)
        for n in range(rg[0], rg[1] + 1):
            f = f'{P}/out/fin/f_{n:04d}.jpg'
            if n % b == a and not os.path.exists(f): cv2.imwrite(f, picture(n)[:, :, ::-1], [1, 97, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
        print('PART', a, 'done', flush=True)
