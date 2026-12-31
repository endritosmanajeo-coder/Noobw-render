# fin55.py : pictures + cinema lens, weather, photo frames, red marker, title, words -> the finished Short (1080x1920)
#   python3 fin55.py still 10,20,30 sheet.jpg | frames 0 2 (part, of) | film out.mp4
import sys, json, os, subprocess, math, numpy as np, cv2, skia; sys.path[:0] = ['/home/claude/bl', '/home/claude/p29']; cv2.setNumThreads(1)
import lens as LE
P = '/home/claude/p55'; TL = json.load(open(P + '/build/timeline.json')); C, D, L, END = TL['cuts'], TL['dur'], TL['lines'], TL['end']; VJ = json.load(open(P + '/build/voices.json'))['lines']; N = int(round(END * 24)); W, H = 1080, 1920; CJ = json.load(open(P + '/build/cuts.json')); NM, FB = CJ['names'], CJ['fb']; F0 = dict(zip(NM, FB)); EV = {}
for q_ in 'A':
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
LE_, RI = (186, 226, 255), (255, 122, 112)
def W0(k, i, d=0.0): w = VJ[k]['words']; return L[k] + (w[i]['start'] if i < len(w) else VJ[k]['len'] * .6) + d
def cap():
    O = []
    def add(t0, t1, s, z=126, y=1500, col=WH, shk=0, x=540): O.append([t0, t1, s, z, x, y, col, shk])
    add(L['01'], W0('01', 2, -.04), 'NINE HUNDRED...', 116, 1560, LE_); add(W0('01', 2, -.04), C['s1'] - .04, 'NINETY-NINE.', 150, 1560, LE_)
    add(L['02'], W0('02', 1, -.03), 'ONE...', 150, 1560, RI); add(W0('02', 1, -.03), W0('02', 2, -.03), 'IS...', 150, 1560, RI); add(W0('02', 2, -.03), C['s2'] - .02, 'MISSING.', 190, 1560, RI, 4)
    add(L['03'], W0('03', 1, -.03), 'ONE...', 150, 1560, LE_); add(W0('03', 1, -.03), C['s3'] - .02, 'THOUSAND.', 186, 1560, LE_, 3)
    add(L['04'], W0('04', 2, -.03), "PLEASE DON'T", 122, 1610, YE); add(W0('04', 2, -.03), W0('04', 5, -.03), 'BE MY FOOT.', 136, 1610, YE); add(W0('04', 5, -.03), W0('04', 7, -.03), "PLEASE DON'T", 122, 1610, YE, 2); add(W0('04', 7, -.03), C['s4'] - .02, 'BE MY FOOT.', 146, 1610, YE, 3)
    add(L['05'], C['s5'] - .02, "IT'S MY FOOT.", 150, 1560, YE)
    add(L['06'], W0('06', 2, -.03), 'YOU HAVE', 120, 1560, LE_); add(W0('06', 2, -.03), L['07'] - .04, '206', 260, 1540, LE_, 3); add(L['07'], W0('07', 3, -.03), 'WE ONLY NEED', 116, 1560, RI); add(W0('07', 3, -.03), W0('07', 3) + 1.0, 'ONE.', 260, 1540, RI, 5)
    add(L['08'], W0('08', 1, -.03), 'UM...', 140, 1600, YE); add(W0('08', 1, -.03), W0('08', 4, -.03), 'CAN IT BE', 130, 1600, YE); add(W0('08', 4, -.03), C['s11'] - .06, 'A SMALL ONE?', 136, 1600, YE); add(L['09'], C['s12'] - .02, 'NO.', 260, 1600, WH, 3)
    add(L['10'], W0('10', 3, -.03), 'WHAT IS THAT', 126, 1620, MOMc, 5); add(W0('10', 3, -.03), L['11'] - .04, 'NOISE?!', 190, 1620, MOMc, 8); add(L['11'], C['s13'], 'HIDE!!!', 230, 1600, RI, 12)
    add(L['12a'], W0('12a', 3, -.03), 'HOW MANY TIMES', 118, 1600, MOMc); add(W0('12a', 3, -.03), C['s17'] - .02, 'DID I TELL YOU', 118, 1600, MOMc)
    add(L['12b'], W0('12b', 1, -.02), 'NO', 300, 300, DK, 8); add(W0('12b', 1, -.02), W0('12b', 2, -.02), 'EATING', 240, 300, DK, 9); add(W0('12b', 2, -.02), C['s18'] - .02, 'IN BED!!!', 226, 300, DK, 11)
    add(L['17'], W0('17', 1, -.03), 'OOH...', 140, 1600, MOMc); add(W0('17', 1, -.03), le('17') + .15, 'PRETTY.', 124, 522, MOMc); add(L['18'], le('18') + .05, 'GOOD NIGHT, SWEETIE!', 108, 1600, MOMc)
    add(L['13'], L['14'] - .04, 'NINETY-EIGHT.', 132, 1600, LE_); add(L['14'], L['15'] - .04, 'JUST ASK HER.', 126, 1600, YE); add(L['15'], le('15') + .06, 'YOU ASK HER!', 140, 1600, RI, 4); add(L['16'], le('16') + .30, 'NOPE.', 190, 1600, YE)
    return O
CAP = cap()
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); RR = np.hypot((xx - 540) / 540 * .82, (yy - 940) / 960 * .92)
GR = {}                                                                                # per shot: tint, lift, contrast, saturation, vignette, glow
for k in NM: GR[k] = dict(t=(1.0, 1.0, 1.0), l=.0, c=1.06, s=1.05, v=.34, g=.16)
for k in ('s0', 's1', 's2'): GR[k].update(t=(.93, 1.0, 1.10), c=1.14, s=.96, v=.55, e=1.16, g=.14)
GR['s3'].update(t=(.94, 1.0, 1.08), c=1.10, v=.50, e=1.05)
for k in ('s6', 's12', 's13'): GR[k].update(t=(.97, 1.0, 1.06), c=1.14, s=1.0, v=.46, e=1.16)
for k in ('s7', 's9', 's11'): GR[k].update(t=(.95, 1.0, 1.08), c=1.16, s=.92, v=.58, e=1.18)
for k in ('s4', 's5', 's8', 's10', 's20'): GR[k].update(t=(.99, 1.0, 1.03), c=1.07, v=.42, e=1.06)
for k in ('s14', 's15', 's16', 's17', 's18', 's19'): GR[k].update(t=(1.03, 1.0, .95), v=.34, g=.18)
def grade(u, k):
    g = GR[k]; u = u * g.get('e', 1.0); u = np.where(u > .70, .70 + (u - .70) * .80, u); b = np.clip(u - .74, 0, 1); s_ = cv2.resize(b, (W // 4, H // 4), interpolation=cv2.INTER_AREA); q = cv2.GaussianBlur(s_, (0, 0), 5) * .6 + cv2.GaussianBlur(s_, (0, 0), 16) * .8; u = u + g['g'] * 2.2 * cv2.resize(q, (W, H)); u = u * np.array(g['t'], np.float32); m = u.mean(2, keepdims=True); u = m + (u - m) * g['s']; u = (u - .45) * g['c'] + .45 + g['l']; return u * (1 - g['v'] * np.clip(RR - .42, 0, 1.2) ** 1.7)[..., None]
def boneicon(c, x, y, w, col, ink=(16, 10, 26), al=1.0):
    h = w * .20
    if al < .995: c.saveLayerAlpha(skia.Rect.MakeLTRB(x - w, y - w, x + w, y + w), int(255 * al))
    for cc, g in ((ink, 9), (col, 0)):
        p = paint(cc); c.drawRect(skia.Rect.MakeLTRB(x - w * .32 - g, y - h * .5 - g, x + w * .32 + g, y + h * .5 + g), p); [c.drawCircle(x + sx * w * .36, y + sy * h * .62, h * .78 + g, p) for sx in (-1, 1) for sy in (-1, 1)]
    if al < .995: c.restore()
def plate(c, a, b, y=336, k=1.0, col=WH, al=1.0, sub=None):
    """the counter: a little bone and how many there are"""
    c.save(); c.translate(540, y); c.scale(k, k); f = font(104); g = font(64); wa, wb = f.measureText(a), g.measureText(b); w = wa + wb + 190; p = paint((14, 10, 24, int(205 * al))); c.drawRoundRect(skia.Rect.MakeLTRB(-w / 2 - 34, -72, w / 2 + 34, 72), 40, 40, p); boneicon(c, -w / 2 + 62, 0, 118, (236, 226, 200), al=al); x = -w / 2 + 150; c.drawString(a, x, 38, f, paint((*col, int(255 * al)))); c.drawString(b, x + wa + 14, 38, g, paint((190, 186, 200, int(255 * al)))); c.restore()
def hud(c, t, name):
    tk = W0('01', 3); pop = lambda t0, a=.35: 1 + a * math.exp(-(t - t0) / .09) if t >= t0 else 1.0
    if name == 's0':
        if t > 1.05: plate(c, '998' if t < tk else '999', '/ 1000', k=pop(tk) if t >= tk else min(1, .6 + (t - 1.05) / .12 * .4))
    elif name == 's1':
        r = t > W0('02', 2, -.03); q = t - C['s1']; al = 1 - cl((q - .46) / .12) if q < .8 else cl((q - .96) / .12)          # never over the eyes
        if al > .02: plate(c, '999', '/ 1000', k=pop(W0('02', 2, -.03), .3), col=(255, 122, 112) if r else WH, al=al)
    elif name == 's2': r = t > W0('03', 1, -.03); plate(c, '1000?' if r and int(t * 9) % 2 == 0 else '999', '/ 1000', k=pop(W0('03', 1, -.03), .3), col=(255, 214, 60) if r else WH)
    elif name == 's8': u = cl((t - C['s8'] - .06) / .80); n = int(round(206 * u ** 1.6)); plate(c, str(n), 'HIS BONES', k=1 + .10 * abs(math.sin(u * 7 * math.pi)), col=(255, 214, 60))
    elif name in ('s18', 's19', 's20'):
        t0 = C['s18'] + 1.70
        if t > t0 - .5 and t < C['s20'] + 3.2: plate(c, '999' if t < t0 else '998', '/ 1000', k=pop(t0, .4), col=WH if t < t0 else (255, 122, 112), al=min(1, (t - t0 + .5) / .12))
def draw(a, t, name, rec):
    a = np.dstack([a, np.full(a.shape[:2], 255, np.uint8)]).copy(); c = skia.Canvas(a)
    if t < 2.15: u = cl((2.15 - t) / .15); word(c, 'WHEN THE MONSTER', 540, 112, 92, WH, 0, 1, a=int(255 * u)); word(c, 'COUNTS ITS BONES', 540, 212, 100, YE, 0, 1, a=int(255 * u))
    hud(c, t, name)
    for t0, t1, s_, z, x, y, col, shk in CAP:
        if t0 <= t < t1: f = font(z).measureText(s_); z = z * min(1, 980 / f); q = back((t - t0 + .03) / .10); word(c, s_, x + shk * math.sin(t * 80), y + shk * .6 * math.cos(t * 67), z, col, 0, .70 + .30 * q)
    return a[:, :, :3]
def zoomed(u, k, cx=.5, cy=.5, tx=None, ty=None): M = np.array([[k, 0, W * (cx - k * cx)], [0, k, H * (cy - k * cy)]], np.float32); return cv2.warpAffine(u, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
def load(n):
    f = f'{P}/out/fr/g_{n:04d}.jpg'; im = cv2.cvtColor(cv2.imread(f), cv2.COLOR_BGR2RGB); u = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4); u = cv2.addWeighted(u, 1.30, cv2.GaussianBlur(u, (0, 0), 1.4), -.30, 0); return u.astype(np.float32) / 255
def picture(n, words=True):
    i = max(j for j in range(len(NM)) if FB[j] <= n); name = NM[i]; k = n - FB[i]; t = n / 24.; tt = k / 24.; u = load(n); rec = EV.get(n); zf = f'{P}/out/z/z_{n:04d}.exr'; z = LE.depth(zf) if os.path.exists(zf) else None
    if z is not None and rec:
        if rec['ap'] >= .8: u = LE.lens(u, z, max(.6, rec['foc']), rec['ap'], tol=.5)
        Cm = LE.Cam(rec, W, H)
        if name in ('s0', 's1', 's2', 's3'): u = LE.haze(u, z, 7, 30, (.05, .08, .13), .60); u = LE.dust(u, z, Cm, t, ((94, 106), (-12, 2), (.1, 6)), 170, k=.40 * (1 if name != 's0' else max(.12, cl((tt - .55) / .6))), foc=max(1.5, rec['foc']), ap=12)
        elif name in ('s6', 's7', 's9', 's11', 's12', 's13'): u = LE.haze(u, z, 12, 26, (.08, .11, .19), .35); u = LE.dust(u, z, Cm, t, ((-4, 8), (-11, 5), (1, 9.5)), 120 + int(260 * (name == 's13')), k=.36, foc=max(1.5, rec['foc']), ap=11)
        else: u = LE.dust(u, z, Cm, t, ((-7, 7), (-6, 5), (2, 8.5)), 60 + 160 * (name == 's14'), k=.28, foc=max(1.5, rec['foc']), ap=12)
    u = grade(u, name)
    if name == 's6':
        for t0, a_ in ((2.70, .55), (2.95, .35)): u = u + a_ * math.exp(-max(0, tt - t0) / .07) * (tt >= t0) * np.array([.55, .70, 1.0], np.float32) * (u * .8 + .12)
    for t0, g_, dc in PUNCH:
        if t >= t0 and t - t0 < .8 and name == NM[max(j for j in range(len(NM)) if C[NM[j]] <= t0 + .001)]: u = zoomed(u, 1 + g_ * math.exp(-(t - t0) / dc), .5, .47)
    u = u + np.random.default_rng(n).normal(0, .0085, (H // 2, W // 2, 1)).astype(np.float32).repeat(2, 0).repeat(2, 1); u8 = (np.clip(u, 0, 1) * 255 + .5).astype(np.uint8); return draw(u8, t + .004, name, rec) if words else u8
PUNCH = [(W0('01', 3), .025, .10), (C['s5'] + .24, .06, .12), (C['s6'] + 2.66, .05, .16), (W0('07', 3), .03, .14), (L['11'], .03, .10), (C['s14'] + .26, .02, .12), (L['12b'], .05, .14), (C['s18'] + 1.70, .03, .12)]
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
