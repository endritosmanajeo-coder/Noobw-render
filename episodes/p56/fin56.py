# fin56.py : pictures + cinema lens, night sky, fog, rain, split pictures, title, words -> the finished Short (1080x1920)
#   python3 fin56.py still 10,20,30 sheet.jpg | frames 0 2 (part, of)
import sys, json, os, subprocess, math, numpy as np, cv2, skia; sys.path[:0] = ['/home/claude/bl', '/home/claude/p29']; cv2.setNumThreads(1)
import lens as LE
P = '/home/claude/p56'; TL = json.load(open(P + '/build/timeline.json')); C, D, L, END = TL['cuts'], TL['dur'], TL['lines'], TL['end']; VJ = json.load(open(P + '/build/voices.json'))['lines']; N = int(round(END * 24)); W, H = 1080, 1920; CJ = json.load(open(P + '/build/cuts.json')); NM, FB = CJ['names'], CJ['fb']; EV = json.load(open(f'{P}/build/ev_A.json')) if os.path.exists(f'{P}/build/ev_A.json') else {}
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
WH, YE, MOMc, DK, FLc, LEc, RIc = (255, 255, 255), (255, 214, 60), (255, 143, 196), (255, 92, 84), (255, 150, 132), (108, 196, 255), (255, 122, 112)
le = lambda k: L[k] + VJ[k]['len']
def W0(k, i, d=0.0): w = VJ[k]['words']; return L[k] + (w[i]['start'] if i < len(w) else VJ[k]['len'] * .6) + d
def cap():
    O = []
    def add(t0, t1, s, z=126, y=1560, col=WH, shk=0, x=540, fit=980): O.append([t0, t1, s, z, x, y, col, shk, fit])
    e1 = L['02'] - .02
    add(L['01'], W0('01', 1, -.03), 'SWEETIE?', 100, 1000, MOMc, 0, 270, 480); add(W0('01', 1, -.03), W0('01', 3, -.03), 'GET AWAY', 100, 1000, MOMc, 0, 270, 480); add(W0('01', 3, -.03), W0('01', 5, -.03), 'FROM THE', 100, 1000, MOMc, 0, 270, 480); add(W0('01', 5, -.03), e1 + .10, 'WINDOW.', 118, 1000, MOMc, 2, 270, 490)
    add(L['02'], W0('02', 1, -.03), 'SWEETIE?', 100, 1000, MOMc, 0, 810, 480); add(W0('02', 1, -.03), W0('02', 3, -.03), 'GET AWAY', 100, 1000, MOMc, 0, 810, 480); add(W0('02', 3, -.03), W0('02', 5, -.03), 'FROM THE', 100, 1000, MOMc, 0, 810, 480); add(W0('02', 5, -.03), C['s1'] - .02, 'DOOR.', 124, 1000, MOMc, 2, 810, 490)
    add(L['03'], W0('03', 1, -.03), 'TWO...', 140, 1600, YE); add(W0('03', 1, -.03), C['s2'] - .02, 'MOMS?!', 170, 1600, YE, 3)
    add(L['04'], W0('04', 3, -.03), 'WHAT DO YOU', 120, 1600, YE); add(W0('04', 3, -.03), W0('04', 5, -.03), 'CALL ME', 136, 1600, YE); add(W0('04', 5, -.03), C['s3'] - .02, "WHEN I'M SICK?", 128, 1600, YE)
    add(L['05'], W0('05', 2, -.03), 'MY LITTLE', 118, 960, MOMc); add(W0('05', 2, -.03), le('05') + .30, 'POTATO.', 150, 960, MOMc, 2)
    add(L['06'], W0('06', 1, -.03), 'WAIT...', 140, 1600, YE); add(W0('06', 1, -.03), W0('06', 4, -.03), 'MY ROOM IS', 124, 1600, YE); add(W0('06', 4, -.03), W0('06', 6, -.03), 'ON THE', 124, 1600, YE); add(W0('06', 6, -.03), C['s5'] - .02, 'SECOND FLOOR.', 138, 1600, YE, 4)
    add(L['07'], C['s7'] - .02, 'MOM!!!', 230, 1600, YE, 10)
    add(L['08'], W0('08', 2, -.03), 'COME HERE,', 124, 1620, MOMc); add(W0('08', 2, -.03), W0('08', 4, -.03), 'MY LITTLE', 124, 1620, MOMc); add(W0('08', 4, -.03), C['s8'] - .02, 'POTATO.', 146, 1620, MOMc)
    add(L['09'], W0('09', 1, -.03), 'MOM...', 130, 1600, YE); add(W0('09', 1, -.03), W0('09', 3, -.03), 'WHERE ARE', 124, 1600, YE); add(W0('09', 3, -.03), C['s10'] - .02, 'YOUR FEET?', 144, 1600, YE, 4)
    add(L['10'], W0('10', 2, -.05), 'WHICH ONE...', 140, 250, FLc, 5); add(W0('10', 2, -.05), W0('10', 4, -.05), 'DO YOU', 150, 250, FLc, 6); add(W0('10', 4, -.05), C['s13'] - .02, 'LIKE?', 220, 260, FLc, 9)
    add(L['11'], W0('11', 1, -.03), 'N...', 150, 1640, YE, 3); add(W0('11', 1, -.03), C['s14'] - .02, 'NONE OF THEM?', 128, 1640, YE, 3)
    add(L['12'], W0('12', 2, -.03), 'I CAN', 150, 240, FLc, 6); add(W0('12', 2, -.03), W0('12', 3, -.03), 'DO', 190, 240, FLc, 8); add(W0('12', 3, -.03), le('12') + .25, 'BETTER.', 200, 240, FLc, 9)
    add(L['13'] - .42, L['13'] - .04, 'PSST!', 150, 1600, MOMc); add(L['13'], W0('13', 1, -.03), 'SWEETIE!', 136, 1600, MOMc); add(W0('13', 1, -.03), W0('13', 3, -.03), 'IN HERE!', 140, 1600, MOMc); add(W0('13', 3, -.03), C['s17'] - .02, 'QUICK!', 170, 1600, MOMc, 4)
    add(L['14'], W0('14', 1, -.03), 'SHHH...', 120, 1640, MOMc); add(W0('14', 1, -.03), L['15'] - .04, "IT'S GONE.", 120, 1640, MOMc); add(L['15'], le('15') + .15, "YOU'RE SO WARM.", 112, 1640, YE)
    add(L['16'], W0('16', 1, -.03), 'SWEETIE?', 130, 1640, WH); add(W0('16', 1, -.03), C['s19'] - .02, 'WHERE ARE YOU?', 116, 1640, WH)
    add(C['s21'] + .62, C['s22'] - .06, 'SHHH...', 130, 1640, MOMc, 2)
    return O
CAP = cap()
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); RR = np.hypot((xx - 540) / 540 * .82, (yy - 940) / 960 * .92)
GR = {}                                                                                # per shot: tint, lift, contrast, saturation, vignette, glow, exposure
for k in NM: GR[k] = dict(t=(.97, 1.0, 1.05), l=.0, c=1.12, s=.90, v=.55, g=.14, e=1.05)
GR['s0'].update(v=.30, s=.92, e=1.08); GR['s3'].update(v=.25, s=.90, e=1.05); GR['s1'].update(e=1.18, s=.80, c=1.16)
for k in ('s2', 's4'): GR[k].update(e=1.12, s=.86, v=.60)
GR['s5'].update(e=1.22, s=.74, t=(.94, 1.0, 1.10), c=1.12, v=.50, g=.18)
for k in ('s6', 's7', 's9', 's15'): GR[k].update(s=.82, t=(1.0, 1.0, 1.0), e=.96, c=1.14)
for k in ('s8', 's10'): GR[k].update(s=.82, t=(1.0, 1.0, 1.0), e=.98, c=1.16, v=.60)
GR['s11'].update(s=.80, t=(.98, 1.0, 1.05), e=1.02, c=1.14, v=.62)
for k in ('s12', 's14'): GR[k].update(s=.84, t=(.98, 1.0, 1.05), e=1.18, c=1.12, v=.50, g=.20)
GR['s13'].update(s=.80, e=1.10, c=1.14, v=.60)
for k in ('s16', 's17', 's19', 's20', 's21'): GR[k].update(s=.82, t=(.94, 1.0, 1.10), e=1.12, c=1.14, v=.58)
GR['s20'].update(e=1.04); GR['s18'].update(s=.92, t=(1.03, 1.0, .95), e=1.15, v=.40); GR['s22'].update(s=.88, t=(1.0, 1.0, 1.0), e=1.02, c=1.10, v=.70)
def grade(u, k, vig=True):
    h, w = u.shape[:2]; g = GR[k]; u = u * g.get('e', 1.0); u = np.where(u > .70, .70 + (u - .70) * .80, u); b = np.clip(u - .74, 0, 1); s_ = cv2.resize(b, (w // 4, h // 4), interpolation=cv2.INTER_AREA); q = cv2.GaussianBlur(s_, (0, 0), 5) * .6 + cv2.GaussianBlur(s_, (0, 0), 16) * .8; u = u + g['g'] * 2.2 * cv2.resize(q, (w, h)); u = u * np.array(g['t'], np.float32); m = u.mean(2, keepdims=True); u = m + (u - m) * g['s']; u = (u - .42) * g['c'] + .42 + g['l']
    if not vig: y, x = np.mgrid[0:h, 0:w].astype(np.float32); r = np.hypot((x - w / 2) / (w / 2) * .82, (y - h / 2) / (h / 2) * .92); return u * (1 - g['v'] * np.clip(r - .42, 0, 1.2) ** 1.7)[..., None]
    return u * (1 - g['v'] * np.clip(RR - .42, 0, 1.2) ** 1.7)[..., None]
def draw(a, t, name, rec):
    a = np.dstack([a, np.full(a.shape[:2], 255, np.uint8)]).copy(); c = skia.Canvas(a)
    if name == 's0':
        on2 = t >= L['02'] - .05; word(c, 'WHICH ONE IS', 540, 118, 104, WH); word(c, 'YOUR MOM?', 540, 236, 138, YE)
        for x, s_, col, act in ((270, 'LEFT', LEc, not on2), (810, 'RIGHT', RIc, on2)): word(c, s_, x, 1128, 92 if act else 78, col, 0, 1 + (.05 * math.sin(t * 9) if act else 0))
    for t0, t1, s_, z, x, y, col, shk, fit in CAP:
        if t0 <= t < t1: f = font(z).measureText(s_); z = z * min(1, fit / f); q = back((t - t0 + .03) / .10); word(c, s_, x + shk * math.sin(t * 80), y + shk * .6 * math.cos(t * 67), z, col, 0, .70 + .30 * q)
    return a[:, :, :3]
def zoomed(u, k, cx=.5, cy=.5): M = np.array([[k, 0, W * (cx - k * cx)], [0, k, H * (cy - k * cy)]], np.float32); return cv2.warpAffine(u, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
def load(f, w=W, h=H):
    im = cv2.cvtColor(cv2.imread(f), cv2.COLOR_BGR2RGB); u = cv2.resize(im, (w, h), interpolation=cv2.INTER_LANCZOS4); u = cv2.addWeighted(u, 1.30, cv2.GaussianBlur(u, (0, 0), 1.4), -.30, 0); return u.astype(np.float32) / 255
def cooked(f, zf, rec, name, t, w=W, h=H, part=''):
    """one rendered picture with depth of field, air, sky, rain and colour"""
    u = load(f, w, h); z = LE.depth(zf, w, h) if os.path.exists(zf) else None
    if z is not None and rec:
        if rec['ap'] >= .8: u = LE.lens(u, z, max(.6, rec['foc']), rec['ap'] * w / W, tol=.5)
        Cm = LE.Cam(rec, w, h); Cm.f = rec['lens'] / 36.0 * max(w, h)
        if name in ('s12', 's14', 's5'):
            hd = {'s12': (-2, 60, 62), 's14': (-2, 60, 62), 's5': (30, 60, 34)}[name]; u = LE.nightsky(u, z, Cm, hd, T=t, k=1.0 if name != 's5' else .8)
            if name != 's5': u = LE.hfog(u, z, Cm, H=8.0, dens=.010, col=(.050, .070, .108), T=t, wisps=.9)
            u = LE.haze(u, z, 40 if name != 's5' else 10, 230 if name != 's5' else 80, (.045, .062, .10), .50); u = LE.rain(u, z, Cm, t, box={'s12': ((-30, 34), (-44, 30), (-6.6, 46)), 's14': ((-26, 26), (-24, 26), (2, 56)), 's5': ((9.5, 27), (-1.5, 16), (-7, 22))}[name], n=5200 if name != 's5' else 2600, v=30.0, k=.34, wind=(2.2, .6), L=.040)
        elif name == 's11': u = LE.nightsky(u, z, Cm, (14, -300, 92), T=t, k=3.4, wide=.80, dark=(.03, .042, .075)); u = LE.haze(u, z, 12, 60, (.030, .045, .085), .75); u = LE.dust(u, z, Cm, t, ((-3, 14), (-206, -184), (.5, 12)), 160, k=.26, foc=max(1.5, rec['foc']), ap=10)
        elif name in ('s0', 's3') and part == 'R': u = LE.nightsky(u, z, Cm, (60, 14, 26), T=t, k=.9); u = LE.haze(u, z, 12, 90, (.040, .058, .10), .60); u = LE.rain(u, z, Cm, t, box=((10.8, 30), (-10, 16), (-4, 14)), n=2200, v=26.0, k=.38, wind=(1.4, .4), L=.035)
        elif name == 's22': pass
        else: u = LE.haze(u, z, 6, 26, (.035, .050, .085), .38); u = LE.dust(u, z, Cm, t, ((-9, 8), (-8, 14), (.5, 9.0)), 110, k=.24, foc=max(1.5, rec['foc']), ap=11)
    if name == 's12': u = u * (1 + 1.7 * math.exp(-max(0, t - C['s12']) / .26))                      # the first pictures are not black
    return grade(u, name, w == W and h == H)
LAY = {'s0': (('L', 0, 0, 540, 1185), ('R', 540, 0, 540, 1185), ('B', 0, 1185, 1080, 735)), 's3': (('L', 0, 0, 1080, 960), ('R', 0, 960, 1080, 960))}
def picture(n, words=True):
    i = max(j for j in range(len(NM)) if FB[j] <= n); name = NM[i]; k = n - FB[i]; t = n / 24.; tt = k / 24.
    if name in LAY:
        u = np.zeros((H, W, 3), np.float32); sp = 'R' if t >= L['02'] - .05 else 'L'
        for p, x, y, w, h in LAY[name]:
            q = cooked(f'{P}/out/fr/g_{n:04d}_{p}.jpg', f'{P}/out/z/z{p}_{n:04d}.exr', EV.get(f'{n}{p}'), name, t, w, h, p)
            if name == 's0' and p != 'B': a = ease((t - (L['01'] if sp == 'L' else L['02'] - .05)) / .12); act = p == sp; q = q * lerp(1.0, 1.06 if act else .62, a if sp == 'R' or act else a)
            u[y:y + h, x:x + w] = q
        g = 6
        if name == 's0': u[:1185, 540 - g:540 + g] = .015; u[1185 - g:1185 + g] = .015
        else: u[960 - g:960 + g] = .015
    else: u = cooked(f'{P}/out/fr/g_{n:04d}.jpg', f'{P}/out/z/z_{n:04d}.exr', EV.get(str(n)), name, t)
    for t0, g_, dc in PUNCH:
        if t >= t0 and t - t0 < .8 and name == NM[max(j for j in range(len(NM)) if C[NM[j]] <= t0 + .001)]: u = zoomed(u, 1 + g_ * math.exp(-(t - t0) / dc), .5, .47)
    if str(n) in CALM: u = cv2.warpAffine(u, np.array([[1.03, 0, -.015 * W + CALM[str(n)][0]], [0, 1.03, -.015 * H + CALM[str(n)][1]]], np.float32), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)      # he trembles, but the picture stays calm
    if name == 's13': q = float(np.clip(tt / 1.95, 0, 1)); u = zoomed(u, 1 + .24 * q * q * (3 - 2 * q), .56, .40)      # slowly to the eye
    if name == 's12':
        for t0, a_ in ((C['s12'] + .98, .35), (C['s12'] + 1.12, .22)): u = u + a_ * math.exp(-max(0, t - t0) / .09) * (t >= t0) * np.array([.55, .68, 1.0], np.float32) * (u * .9 + .05)
    u = u + np.random.default_rng(n).normal(0, .0105, (H // 2, W // 2, 1)).astype(np.float32).repeat(2, 0).repeat(2, 1); u8 = (np.clip(u, 0, 1) * 255 + .5).astype(np.uint8); return draw(u8, t + .004, name, None) if words else u8
CALM = json.load(open(P + '/build/calm.json'))
PUNCH = [(L['05'], .03, .12), (C['s5'] + 1.60, .03, .12), (L['07'], .05, .12), (C['s8'] + .24, .03, .10), (C['s12'] + .98, .05, .14), (C['s13'] + .10, .05, .14), (W0('12', 3), .03, .14), (C['s15'] + .62, .05, .12), (C['s22'] + .30, .06, .12)]
if __name__ == '__main__':
    md = sys.argv[1]
    if md == 'still':
        w_ = int(os.environ.get('W', 288)); O = [cv2.resize(picture(int(q))[:, :, ::-1], (w_, int(w_ * 16 / 9)), interpolation=cv2.INTER_AREA) for q in sys.argv[2].split(',')]; nn = int(os.environ.get('N', 8)); O += [np.zeros_like(O[0])] * (-len(O) % nn if len(O) > nn else 0); cv2.imwrite(sys.argv[3], np.vstack([np.hstack(O[i:i + nn]) for i in range(0, len(O), nn)]), [1, 90])
    elif md == 'frames':
        a, b = int(sys.argv[2]), int(sys.argv[3]); os.makedirs(P + '/out/fin', exist_ok=True); rg = [int(x) for x in os.environ['RANGE'].split(',')] if os.environ.get('RANGE') else (0, N - 1)
        for n in range(rg[0], rg[1] + 1):
            f = f'{P}/out/fin/f_{n:04d}.jpg'
            if n % b == a and not os.path.exists(f): cv2.imwrite(f, picture(n)[:, :, ::-1], [1, 97, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
        print('PART', a, 'done', flush=True)
