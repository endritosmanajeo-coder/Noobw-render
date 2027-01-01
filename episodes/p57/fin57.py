# fin57.py : pictures + cinema lens, air, his eyelids, tears, the clock, words -> the finished Short (1080x1920)
#   python3 fin57.py still 10,20,30 sheet.jpg | frames 0 2 (part, of)
import sys, json, os, math, numpy as np, cv2, skia; sys.path[:0] = ['/home/claude/bl', '/home/claude/p29']; cv2.setNumThreads(1)
import lens as LE
P = '/home/claude/p57'; _s = open('/home/claude/p56/fin56.py').read(); _s = _s.replace('/home/claude/p56', P); exec(compile(_s[_s.index("P = '/home/claude/p57'"):_s.index("def cap():")], 'fin', 'exec')); BL_T = TL['blinks']; RED = (255, 64, 56); OLD = (232, 214, 190)
def cap():
    O = []
    def add(t0, t1, s, z=126, y=1590, col=WH, shk=0, x=540, fit=980): O.append([t0, t1, s, z, x, y, col, shk, fit])
    add(L['02'], W0('02', 2, -.03), 'IT ONLY', 130, 1590, YE); add(W0('02', 2, -.03), W0('02', 3, -.03), 'MOVES...', 140, 1590, YE); add(W0('02', 3, -.03), W0('02', 5, -.03), 'WHEN YOU', 126, 1590, YE); add(W0('02', 5, -.03), C['s2'] - .10, 'BLINK.', 160, 1590, YE, 2)
    for a, b in ((0, 2), (2, 4), (4, 6)): add(W0('03', a, -.02), W0('03', b, -.03) if b < 6 else le('03') + .1, "DON'T BLINK.", 112 + 8 * a, 1590, YE, 1 + a)
    add(W0('04', 1, -.03) - .02, C['s5'] - .02, 'MOM...?', 140, 1590, YE, 3)
    add(L['05'], W0('05', 1, -.03), 'SWEETIE?', 118, 1590, MOMc); add(W0('05', 1, -.03), le('05') + .12, 'ARE YOU STILL AWAKE?', 100, 1590, MOMc)
    add(L['06'], C['s7'] - .02, "IT'S GONE.", 126, 1590, YE)
    add(L['07'], W0('07', 1, -.03), "DON'T...", 130, 1640, YE, 4); add(W0('07', 1, -.03), C['s10'] - .12, 'BLINK...', 140, 1640, YE, 6)
    add(L['08'], W0('08', 2, -.03), 'YOU LOOK', 118, 1660, OLD); add(W0('08', 2, -.03), C['s11'] - .02, 'TIRED.', 138, 1660, OLD, 1)
    add(L['09'], W0('09', 1, -.04), 'SHHH...', 110, 1660, OLD); add(W0('09', 1, -.04), W0('09', 3, -.03), 'CLOSE YOUR', 110, 1660, OLD); add(W0('09', 3, -.03), C['s11'] + 2.60, 'EYES.', 126, 1660, OLD)
    return O
CAP = cap(); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); RR = np.hypot((xx - 540) / 540 * .82, (yy - 940) / 960 * .92); POVS = ('s0', 'sb', 's2', 's4', 's5', 's6', 's8', 's10', 's11'); TBLK = C['s11'] + 2.52
GR = {}
for k in NM: GR[k] = dict(t=(.95, 1.0, 1.08), l=.0, c=1.10, s=.84, v=.42, g=.16, e=1.30)
for k in ('s0', 'sb'): GR[k].update(e=1.86, s=.88, c=1.12, g=.22)
GR['s2'].update(e=1.62, s=.80, c=1.12); GR['s4'].update(e=1.28, s=.78, c=1.14, v=.50); GR['s8'].update(e=1.04, s=.82, c=1.10, v=.46)
for k in ('s5',): GR[k].update(e=1.18, s=.95, t=(1.03, 1.0, .95), c=1.08)
GR['s6'].update(e=1.55, s=.84)
for k in ('s1', 's3', 's7', 's9'): GR[k].update(e=1.32, s=.82, t=(.97, 1.0, 1.05), c=1.12, v=.50)
for k in ('s10', 's11'): GR[k].update(e=1.36, s=.80, c=1.14, v=.46, t=(.98, 1.0, 1.05))
def grade(u, k):
    h, w = u.shape[:2]; g = GR[k]; u = u * g['e']; u = np.where(u > .70, .70 + (u - .70) * .62, u); b = np.clip(u - .70, 0, 1); s_ = cv2.resize(b, (w // 4, h // 4), interpolation=cv2.INTER_AREA); q = cv2.GaussianBlur(s_, (0, 0), 5) * .6 + cv2.GaussianBlur(s_, (0, 0), 18) * .8; u = u + g['g'] * 2.2 * cv2.resize(q, (w, h)); u = u * np.array(g['t'], np.float32); m = u.mean(2, keepdims=True); u = m + (u - m) * g['s']; p = .16; u = np.where(u < p, u, p + (u - p) * g['c']); return u * (1 - g['v'] * np.clip(RR - .42, 0, 1.2) ** 1.7)[..., None]
def load(f): im = cv2.cvtColor(cv2.imread(f), cv2.COLOR_BGR2RGB); u = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4); u = cv2.addWeighted(u, 1.35, cv2.GaussianBlur(u, (0, 0), 1.4), -.35, 0); return u.astype(np.float32) / 255
def hpath(t): a, b, c = ease((t - .08) / .54), ease((t - .62) / .60), ease((t - 1.42) / 1.08); return lerp(lerp(lerp(.94, .90, a), .60, b), .47, c), lerp(lerp(lerp(.92, .22, a), .135, b), -.21, c)
def tipy(t): d_, z_ = hpath(t - C['s11']); return 960 - (z_ + .015) / d_ * 1440
def closed(t, name):
    """how far his eyelids are shut: 0 open, 1 shut"""
    k = 0.0
    for i, tb in enumerate(BL_T):
        a = ease((t - (tb - .13)) / .09); b = 1 - ease((t - (tb + .06)) / .20); k = max(k, min(a, b)) if tb - .2 < t < tb + .3 else k
        if i == 0: k = max(k, *(q * math.exp(-((t - tb + d) / .045) ** 2) for q, d in ((.30, .98), (.42, .60), (.36, .36))))
    if name == 's4': k = max(k, .34 * math.exp(-((t - C['s4'] - 1.05) / .05) ** 2), .26 * math.exp(-((t - C['s4'] - 2.2) / .045) ** 2))
    if name == 's8': k = max(k, .36 * math.exp(-((t - C['s8'] - 1.75) / .05) ** 2), .30 * math.exp(-((t - C['s8'] - 2.35) / .045) ** 2))
    return k
_r = np.random.default_rng(3); LU = [(x + _r.normal(0, 7), _r.uniform(150, 235), _r.normal(0, .10), _r.uniform(5, 9)) for x in np.linspace(-40, 1120, 34)]; LD = [(x + _r.normal(0, 9), _r.uniform(60, 110), _r.normal(0, .12), _r.uniform(3.5, 6)) for x in np.linspace(-20, 1100, 30)]
def lids(u, k, t, top=None):
    """what one sees when the own eyes close: the edge of the lids with the lashes, dark red skin"""
    x = np.arange(W, dtype=np.float32); q = np.abs((x - 540) / 540); cen = 1185 + 70 * (1 - q ** 2); yu0 = -120 + 250 * q ** 2.4; yl0 = H + 130 - 230 * q ** 2.4; e = k
    yu = yu0 + (cen + 14 - yu0) * e; yl = yl0 + (cen - 6 - yl0) * e ** 1.15
    if top is not None: a_ = cl((1120 - top) / 520); yt = np.minimum(top - 40 + (130 * q ** 2 - 70 * (1 - q ** 2)) * a_ + 70 * (1 - q ** 2) * (1 - a_), cen + 14); g_ = ease((t - C['s11'] - 1.22) / .40); yu = np.maximum(yu, yu * (1 - g_) + yt * g_); m_ = ease((t - C['s11'] - 1.80) / .68); yl = np.minimum(yl, yl0 + (cen - 6 - yl0) * m_)
    soft = 26 - 16 * e; a = np.clip((yy - yu[None]) / soft + .5, 0, 1) * np.clip((yl[None] - yy) / soft + .5, 0, 1); d = np.minimum(np.abs(yy - yu[None]), np.abs(yy - yl[None])); sk = np.array((.052, .017, .015), np.float32) * (.55 + 1.5 * np.exp(-d / 34))[..., None] + np.array((.10, .045, .036), np.float32) * np.exp(-((d - 9) / 7) ** 2)[..., None] * (1 - .6 * e)
    im = np.zeros((H, W, 4), np.uint8); c = skia.Canvas(im); f = lambda v, xx_: float(np.interp(xx_, x, v))
    for x0, ln, dv, wd in LU: y0 = f(yu, x0); s_ = (x0 - 540) / 540; L_ = ln * (1 - .15 * e); p = skia.Path(); p.moveTo(x0, y0 - 6); p.quadTo(x0 + (s_ * .30 + dv) * L_, y0 + L_ * .62, x0 + (s_ * .95 + dv) * L_, y0 + L_ * .86); c.drawPath(p, paint((6, 3, 4), wd))
    for x0, ln, dv, wd in LD: y0 = f(yl, x0); s_ = (x0 - 540) / 540; p = skia.Path(); p.moveTo(x0, y0 + 5); p.quadTo(x0 + (s_ * .25 + dv) * ln, y0 - ln * .55, x0 + (s_ * .8 + dv) * ln, y0 - ln * .80); c.drawPath(p, paint((6, 3, 4), wd))
    al = cv2.GaussianBlur(im[..., 3].astype(np.float32) / 255, (0, 0), 5.0 - 2.2 * e); u = u * (1 - .92 * al)[..., None]; return u * a[..., None] + sk * (1 - a)[..., None]
_n = [cv2.resize(cv2.GaussianBlur(np.random.default_rng(q).normal(0, 1, (60, 34)).astype(np.float32), (0, 0), 3.2), (W, H), interpolation=cv2.INTER_CUBIC) for q in range(4)]; _n = [q / np.abs(q).max() for q in _n]
def weep(u, w, t):
    """tears stand in his eyes: the picture swims, most at the bottom"""
    if w < .02: return u
    g = np.clip((yy / H - .25) / .75, 0, 1) ** 1.4 * .85 + .15; a, b = math.sin(t * 2.2), math.cos(t * 1.7); dx = (_n[0] * a + _n[1] * b) * 17 * w * g; dy = (_n[2] * b + _n[3] * a) * 22 * w * g; v = cv2.remap(u, xx + dx, yy + dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); bl = cv2.resize(cv2.GaussianBlur(cv2.resize(v, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 1 + 3.2 * w), (W, H)); m = (np.clip(g * w * 1.15, 0, .85))[..., None]; return v * (1 - m) + bl * 1.05 * m
def zoomed(u, k, cx=.5, cy=.5): M = np.array([[k, 0, W * (cx - k * cx)], [0, k, H * (cy - k * cy)]], np.float32); return cv2.warpAffine(u, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
def cooked(n, name, t):
    rec = EV.get(str(n)); u = load(f'{P}/out/fr/g_{n:04d}.jpg'); zf = f'{P}/out/z/z_{n:04d}.exr'; z = LE.depth(zf, W, H) if os.path.exists(zf) else None
    if z is not None and rec:
        if rec['ap'] >= .8: u = LE.lens(u, z, max(.4, rec['foc']), rec['ap'], tol=.5)
        Cm = LE.Cam(rec, W, H); Cm.f = rec['lens'] / 36.0 * H
        if name in ('s0', 'sb', 's2', 's5', 's6'): warm = name in ('s5', 's6'); u = LE.haze(u, z, 9, 46, (.090, .055, .028) if warm else (.030, .044, .078), .55); u = LE.dust(u, z, Cm, t, ((-9, 3), (-7, 3), (.5, 9.0)), 120, k=.24, foc=max(1.5, rec['foc']), ap=10)
        elif name in ('s4', 's8', 's10', 's11'): u = LE.dust(u, z, Cm, t, ((-3, 6), (-4, 2.6), (2.0, 9.5)), 90, k=.20, foc=max(1.2, rec['foc']), ap=10)
        else: u = LE.haze(u, z, 5, 24, (.030, .044, .075), .30)
    return grade(u, name)
RFL = [None]
def mirror(u, n, name, t):
    """in his eye one sees what he sees"""
    rec = EV.get(str(n)); 
    if not rec or 'eye' not in rec['trk']: return u
    if RFL[0] is None:
        q = cooked(int(round(C['s9'] * 24)) - 2, 's8', C['s9'] - .08); h_, w_ = 1330, 1000; q = q[130:130 + h_, 40:40 + w_][:, ::-1]; q = np.clip((q - .02) * 1.05, 0, 1); y, x = np.mgrid[0:600, 0:600].astype(np.float32); a, b = (x - 299.5) / 300, (y - 299.5) / 300; r = np.hypot(a, b); k = (.55 + .45 * np.clip(r, 0, 1) ** 2); sx, sy = a * k / .98, b * k / .98; im = cv2.remap(q, (sx * .5 + .5) * (w_ - 1), (sy * .5 + .5) * (h_ - 1), cv2.INTER_LINEAR); m = np.clip((1 - r) / .16, 0, 1); RFL[0] = (im, m)
    e, er = rec['trk']['eye'], rec['trk']['eyeR']; cx, cy = e[0] * W, (1 - e[1]) * H; R = abs(er[0] - e[0]) * W / .30; im, m = RFL[0]; tt = (t - C['s9']) / D['s9']; S = R * (.140 + .030 * tt); M = np.array([[S / 300, 0, cx - S], [0, S / 300, cy + R * .030 - S]], np.float32); a = cv2.warpAffine(im, M, (W, H)); b = cv2.warpAffine(m, M, (W, H)); k = (b * (.62 + .16 * tt))[..., None]; return u * (1 - k) + np.clip(a * 1.12, 0, 1) * k
def picture(n, words=True):
    i = max(j for j in range(len(NM)) if FB[j] <= n); name = NM[i]; t = n / 24.; tt = t - C[name]; top = None; k = 0.0
    if name == 's11' and t > TBLK + .10: u = np.zeros((H, W, 3), np.float32) + np.array((.012, .004, .004), np.float32) * (1 + .5 * _n[0])[..., None]
    else:
        u = cooked(n, name, t)
        if name == 's9': u = mirror(u, n, name, t)
        for t0, g_, dc in PUNCH:
            if t >= t0 and t - t0 < .8 and name == NM[max(j for j in range(len(NM)) if C[NM[j]] <= t0 + .001)]: u = zoomed(u, 1 + g_ * math.exp(-(t - t0) / dc), .5, .45)
        if name in POVS:
            w = {'sb': .75 * ease(tt / D['sb'] * 1.2 - .2), 's2': .35 * ease(tt / D['s2']), 's4': .85 * ease((tt - .8) / (D['s4'] - .8)), 's8': .80 * ease((tt - 1.2) / 1.5), 's10': .30 * ease(tt / D['s10'])}.get(name, 0.0); k = closed(t, name)
            for tb in BL_T:                                                                # after a blink everything is soft for a moment
                if tb <= t < tb + .5: s_ = 9 * (1 - ease((t - tb - .08) / .34)); u = cv2.GaussianBlur(u, (0, 0), s_) if s_ > .4 else u; w *= ease((t - tb) / .5)
            u = weep(u, w, t); top = tipy(t) if name == 's11' and tt > 1.2 else None; u = lids(u, k, t, top)
    u = u + np.random.default_rng(n).normal(0, .0115, (H // 2, W // 2, 1)).astype(np.float32).repeat(2, 0).repeat(2, 1); u8 = (np.clip(u, 0, 1) * 255 + .5).astype(np.uint8); return draw(u8, t + .004, name, k) if words else u8
def eyeicon(c, x, y, s, k, col, a):
    """a small eye, k = how far it is shut"""
    h = s * .52 * (1 - k) + 1.5
    for cl_, wd in (((14, 8, 22, a), s * .30), ((*col, a), s * .115)): p = skia.Path(); p.moveTo(x - s, y); p.quadTo(x, y - 2 * h, x + s, y); p.quadTo(x, y + 2 * h, x - s, y); p.close(); c.drawPath(p, paint(cl_, wd))
    if k < .6: c.drawCircle(x, y, s * .30 * (1 - .4 * k), paint((*col, a)))
def draw(a, t, name, k):
    a = np.dstack([a, np.full(a.shape[:2], 255, np.uint8)]).copy(); c = skia.Canvas(a); T1 = C['s1'] - .06
    if t < T1: q = 1 + .025 * math.sin(t * 7); word(c, "DON'T", 540, 190, 150, WH, 0, q); word(c, 'BLINK', 540, 352, 214, YE, 0, q)
    else:
        o = ease((t - T1) / .18); st = min(t, TBLK); red = t > TBLK; col = RED if red else WH; al = int((235 if red else 205) * o); s_ = f'{st:04.1f}'; f = font(74); w = f.measureText('00.0'); x0 = 540 - (w + 116) / 2
        if t < C['s11'] + 2.60 or red: c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x0 - 30, 92, w + 176, 116), 58, 58), paint((8, 6, 16, int(120 * o)))); eyeicon(c, x0 + 44, 150, 44, 1.0 if red else k, col, al); c.drawString(s_, x0 + 116, 176, f, paint((14, 8, 22, al), 13)); c.drawString(s_, x0 + 116, 176, f, paint((*col, al)))
    for t0, t1, s_, z, x, y, col, shk, fit in CAP:
        if t0 <= t < t1: f = font(z).measureText(s_); z = z * min(1, fit / f); q = back((t - t0 + .03) / .10); word(c, s_, x + shk * math.sin(t * 80), y + shk * .6 * math.cos(t * 67), z, col, 0, .70 + .30 * q)
    if t > TBLK + .18: q = back((t - TBLK - .15) / .14); word(c, 'YOU', 540, 850, 170, WH, 0, .7 + .3 * q); word(c, 'BLINKED.', 540, 1040, 214, RED, 0, .7 + .3 * q)
    return a[:, :, :3]
PUNCH = [(C['s2'] + .10, .05, .16), (C['s4'] + .10, .06, .16), (C['s7'] + .80, .05, .12), (C['s8'] + .92, .05, .14), (C['s10'] + .08, .07, .16)]
if __name__ == '__main__':
    md = sys.argv[1]
    if md == 'still':
        w_ = int(os.environ.get('W', 288)); O = [cv2.resize(picture(int(q))[:, :, ::-1], (w_, int(w_ * 16 / 9)), interpolation=cv2.INTER_AREA) for q in sys.argv[2].split(',') if os.path.exists(f'{P}/out/fr/g_{int(q):04d}.jpg') and os.path.getsize(f'{P}/out/fr/g_{int(q):04d}.jpg') > 0]; nn = int(os.environ.get('N', 8)); O += [np.zeros_like(O[0])] * (-len(O) % nn if len(O) > nn else 0); cv2.imwrite(sys.argv[3], np.vstack([np.hstack(O[i:i + nn]) for i in range(0, len(O), nn)]), [1, 90])
    elif md == 'frames':
        a, b = int(sys.argv[2]), int(sys.argv[3]); os.makedirs(P + '/out/fin', exist_ok=True); rg = [int(x) for x in os.environ['RANGE'].split(',')] if os.environ.get('RANGE') else (0, N - 1)
        for n in range(rg[0], rg[1] + 1):
            f = f'{P}/out/fin/f_{n:04d}.jpg'
            if n % b == a and not os.path.exists(f): cv2.imwrite(f, picture(n)[:, :, ::-1], [1, 97, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
        print('PART', a, 'done', flush=True)
