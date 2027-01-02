# fin58.py : pictures + cinema lens, dust in the torch light, glow, title, words in the colour of who speaks -> the finished Short (1080x1920)
#   python3 fin58.py still 10,20,30 sheet.jpg | frames 0 2 (part, of)
import sys, json, os, math, numpy as np, cv2, skia; sys.path[:0] = ['/home/claude/bl', '/home/claude/p29']; cv2.setNumThreads(1)
import lens as LE
P = '/home/claude/p58'; _s = open('/home/claude/p56/fin56.py').read(); _s = _s.replace('/home/claude/p56', P); exec(compile(_s[_s.index("P = '/home/claude/p58'"):_s.index("def cap():")], 'fin', 'exec'))
OLD, MANYc, LIDc, BONEc, BONE2, TALLc, FLc2 = (236, 220, 196), (150, 244, 196), (255, 158, 150), (255, 236, 178), (150, 214, 255), (196, 176, 255), (255, 168, 128)
def cap():
    O = []
    def add(t0, t1, s, z=126, y=1590, col=WH, shk=0, x=540, fit=980): O.append([t0, t1, s, z, x, y, col, shk, fit])
    add(L['01'], W0('01', 2, -.03), 'THEY SAY...', 124, 1600, OLD); add(W0('01', 2, -.03), W0('01', 4, -.03), 'IT SLEEPS', 136, 1600, OLD); add(W0('01', 4, -.03), W0('01', 5, -.03), 'RIGHT', 136, 1600, OLD); add(W0('01', 5, -.03), C['s2'] - .12, 'ABOVE US.', 148, 1600, OLD)
    add(L['02'], W0('02', 3, -.03), 'IT HAS ONLY...', 120, 1640, OLD); add(W0('02', 3, -.03), C['s3'] - .02, 'TWO EYES.', 152, 1640, OLD)
    add(L['03'], C['s4'] - .02, 'ONLY TWO?!', 164, 200, MANYc, 4)
    add(L['04'], W0('04', 3, -.03), 'AND AT NIGHT...', 120, 1640, OLD); add(W0('04', 3, -.03), C['s5'] - .02, 'IT CLOSES THEM.', 124, 1640, OLD)
    add(L['05'], W0('05', 2, -.03), 'IT CAN', 130, 1640, LIDc, 2); add(W0('05', 2, -.03), C['s6'] - .02, 'CLOSE THEM?!', 140, 1640, LIDc, 4)
    add(L['06'], W0('06', 2, -.03), 'ITS BONES...', 126, 1640, OLD); add(W0('06', 2, -.03), W0('06', 5, -.03), 'ARE ON THE', 120, 1640, OLD); add(W0('06', 5, -.03), C['s7'] - .02, 'INSIDE.', 152, 1640, OLD)
    add(L['07'], L['08'] - .04, 'INSIDE?!', 150, 1680, BONEc, 4, 540); add(L['08'], W0('08', 1, -.03), 'EWWW,', 150, 1680, BONE2, 2); add(W0('08', 1, -.03), C['s8'] - .02, "THAT'S DISGUSTING!", 116, 1680, BONE2, 3)
    add(L['09'], W0('09', 2, -.03), 'WHAT HAPPENS', 118, 1640, TALLc); add(W0('09', 2, -.03), C['s9'] - .05, 'IF YOU WAKE IT UP?', 108, 1640, TALLc)
    add(L['10'], W0('10', 2, -.03), 'IT CALLS...', 130, 260, OLD); add(W0('10', 2, -.03), W0('10', 3, -.04), 'ITS...', 140, 260, OLD); add(W0('10', 3, -.04), C['s10'] - .02, 'MOM.', 240, 270, DK, 3)
    add(L['11'], W0('11', 2, -.03), "I DON'T", 130, 1640, FLc2, 1); add(W0('11', 2, -.03), C['s11'] - .05, 'LIKE THIS STORY.', 120, 1640, FLc2, 2)
    add(L['12'], W0('12', 1, -.03), 'UM...', 126, 1640, YE); add(W0('12', 1, -.03), W0('12', 2, -.03), 'GUYS?', 140, 1640, YE); add(W0('12', 2, -.03), W0('12', 5, -.03), 'I HAVE SCHOOL', 126, 1640, YE); add(W0('12', 5, -.03), C['s12'] - .03, 'TOMORROW.', 150, 1640, YE)
    add(C['s12'], C['s13'] - .03, 'AAAAAH!', 200, 200, WH, 11)
    add(L['14'], W0('14', 2, -.03), 'WHO IS', 140, 1640, MOMc, 2); add(W0('14', 2, -.03), C['s14'] - .05, 'STILL AWAKE?!', 138, 1640, MOMc, 4)
    add(L['15'], W0('15', 2, -.02), 'SCOOT OVER!', 126, 1640, YE, 2); add(W0('15', 2, -.02), C['s15'] - .05, 'SCOOT OVER!', 140, 1640, YE, 4)
    add(L['16'], W0('16', 2, -.03), 'GOOD NIGHT,', 126, 1640, MOMc); add(W0('16', 2, -.03), C['s16'] - .10, 'BOYS.', 160, 1640, MOMc)
    add(L['17'], W0('17', 2, -.03), 'THEY SAY...', 124, 1640, YE); add(W0('17', 2, -.03), W0('17', 5, -.03), 'SHE HAS EYES...', 124, 1640, YE); add(W0('17', 5, -.03), W0('17', 9, -.03), 'IN THE BACK', 124, 1640, YE); add(W0('17', 9, -.03), C['s17'] - .20, 'OF HER HEAD.', 130, 1640, YE, 1)
    add(L['18'], END + 1, 'I SAW THAT.', 146, 1640, MOMc, 2)
    return O
CAP = cap(); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); RR = np.hypot((xx - 540) / 540 * .82, (yy - 940) / 960 * .92)
GR = {}
for k in NM: GR[k] = dict(t=(1.0, 1.0, 1.02), l=.0, c=1.14, s=.92, v=.50, g=.16, e=1.42)
for k in ('s0', 's2', 's4', 's6', 's9'): GR[k].update(e=1.13, s=.92, c=1.16, v=.56)
GR['s1'].update(e=1.55, v=.48); GR['s3'].update(e=1.45, s=.86); GR['s5'].update(e=1.36); GR['s7'].update(e=1.28); GR['s8'].update(e=1.45, s=.84); GR['s10'].update(e=1.62)
GR['s11'].update(e=1.62, v=.44); GR['s12'].update(e=1.42); GR['s13'].update(e=1.45, v=.44); GR['s14'].update(e=2.25, v=.34, s=.95, c=1.10, t=(.96, 1.0, 1.06)); GR['s15'].update(e=1.06, s=.88, v=.46); GR['s16'].update(e=1.30, v=.50); GR['s17'].update(e=1.16, s=.86, v=.60, t=(.99, 1.0, 1.02))
def grade(u, k):
    h, w = u.shape[:2]; g = GR[k]; u = u * g['e']; u = np.where(u > .70, .70 + (u - .70) * .60, u); b = np.clip(u - .70, 0, 1); s_ = cv2.resize(b, (w // 4, h // 4), interpolation=cv2.INTER_AREA); q = cv2.GaussianBlur(s_, (0, 0), 5) * .6 + cv2.GaussianBlur(s_, (0, 0), 18) * .8; u = u + g['g'] * 2.2 * cv2.resize(q, (w, h)); u = u * np.array(g['t'], np.float32); m = u.mean(2, keepdims=True); u = m + (u - m) * g['s']; p = .16; u = np.where(u < p, u, p + (u - p) * g['c']); return u * (1 - g['v'] * np.clip(RR - .42, 0, 1.2) ** 1.7)[..., None]
DARK = (556, 559); KEEP = {556: .25, 559: .60}
def steady(n, im):
    """the torch flickered too much (that is not good for everybody's eyes): only two short dips stay, the others get their light back from the pictures before and after"""
    if n not in DARK: return im
    L_ = lambda a: (a.astype(np.float32) / 255) ** 2.2; b = [q for q in (next(k for k in range(n, n - 9, -1) if k not in DARK), next(k for k in range(n, n + 9) if k not in DARK))]; w = [1 / (abs(q - n)) for q in b]; B = sum(L_(cv2.imread(f'{P}/out/fr/g_{q:04d}.jpg')) * k for q, k in zip(b, w)) / sum(w); D_ = L_(im); g = lambda a: cv2.GaussianBlur(a, (0, 0), 7) + .004; r = np.clip(g(B) / g(D_), .8, 3.2); k = KEEP.get(n, 1.0); r = 1 + (r - 1) * k; return (np.clip(D_ * r, 0, 1) ** (1 / 2.2) * 255 + .5).astype(np.uint8)
def load(f): im = cv2.cvtColor(steady(int(f[-8:-4]), cv2.imread(f)), cv2.COLOR_BGR2RGB); u = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4); u = cv2.addWeighted(u, 1.35, cv2.GaussianBlur(u, (0, 0), 1.4), -.35, 0); return u.astype(np.float32) / 255
def zoomed(u, k, cx=.5, cy=.5): M = np.array([[k, 0, W * (cx - k * cx)], [0, k, H * (cy - k * cy)]], np.float32); return cv2.warpAffine(u, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
UNDER = ((-7, 7), (191, 209), (.4, 8.3))
def torch(u, rec, k=1.0, t=0.0):
    """the light of the torch itself: a small sun with a soft halo"""
    tr = rec['trk'].get('tor'); tq = rec['trk'].get('torR')
    if not tr or k < .01: return u
    cx, cy = tr[0] * W, (1 - tr[1]) * H; R = max(20.0, abs(tq[0] - tr[0]) * W) if tq else 60.0; d2 = (xx - cx) ** 2 + ((yy - cy) * 1.15) ** 2; g = .95 * np.exp(-d2 / (1.05 * R) ** 2) + .34 * np.exp(-d2 / (3.0 * R) ** 2) + .13 * np.exp(-np.sqrt(d2) / (4.6 * R)); return u + (k * g)[..., None] * np.array((1.0, .86, .60), np.float32)
def cooked(n, name, t):
    rec = EV.get(str(n)); u = load(f'{P}/out/fr/g_{n:04d}.jpg'); zf = f'{P}/out/z/z_{n:04d}.exr'; z = LE.depth(zf, W, H) if os.path.exists(zf) else None
    if z is not None and rec:
        if rec['ap'] >= .8: u = LE.lens(u, z, max(.4, rec['foc']), rec['ap'], tol=.5)
        Cm = LE.Cam(rec, W, H); Cm.f = rec['lens'] / 36.0 * H
        if name == 's15': u = LE.haze(u, z, 6, 22, (.060, .044, .034), .30)
        elif name == 's17': u = LE.haze(u, z, 6, 34, (.034, .044, .066), .45)
        else: warm = name not in ('s14', 's8', 's11'); u = LE.haze(u, z, 7, 24, (.052, .038, .026) if warm else (.020, .032, .058), .34); u = LE.dust(u, z, Cm, t, UNDER, 130, k=.26 if name != 's14' else .12, foc=max(1.2, rec['foc']), ap=10)
    return grade(u, name)
def picture(n, words=True):
    i = max(j for j in range(len(NM)) if FB[j] <= n); name = NM[i]; t = n / 24.; tt = t - C[name]; rec = EV.get(str(n)); u = cooked(n, name, t)
    if rec and name in ('s0', 's2', 's4', 's6', 's9'): u = torch(u, rec, .85 * (1 + .05 * math.sin(t * 17)), t)
    if rec and name == 's16' and tt > .10: u = torch(u, rec, .80 * (1 - .4 * (math.sin(t * 43) > .5) * (math.exp(-(tt - .10) / .12) > .2)), t)
    for t0, g_, dc in PUNCH:
        if t >= t0 and t - t0 < .8 and name == NM[max(j for j in range(len(NM)) if C[NM[j]] <= t0 + .001)]: u = zoomed(u, 1 + g_ * math.exp(-(t - t0) / dc), .5, .45)
    if name in ('s12', 's17'):                                                                                                     # the glass shakes: red and blue go apart for a moment
        s_ = 7 * math.exp(-((tt % (D['s12'] / 5)) if name == 's12' else max(0.0, tt - .62)) / .07) * (1 if name == 's12' else float(tt >= .62))
        if s_ > .4: u = np.dstack([np.roll(u[..., 0], int(round(s_)), 1), u[..., 1], np.roll(u[..., 2], -int(round(s_)), 1)])
    u = u + np.random.default_rng(n).normal(0, .0115, (H // 2, W // 2, 1)).astype(np.float32).repeat(2, 0).repeat(2, 1); u8 = (np.clip(u, 0, 1) * 255 + .5).astype(np.uint8); return draw(u8, t + .004, name) if words else u8
def draw(a, t, name):
    a = np.dstack([a, np.full(a.shape[:2], 255, np.uint8)]).copy(); c = skia.Canvas(a); T1 = C['s1'] + .02
    if t < T1 + .16: q = 1 + .02 * math.sin(t * 6); o = 255 if t < T1 else int(255 * (1 - (t - T1) / .16)); word(c, 'MONSTERS TELL', 540, 176, 122, WH, 0, q, a=o); word(c, 'SCARY STORIES', 540, 322, 148, YE, 0, q, a=o)
    for t0, t1, s_, z, x, y, col, shk, fit in CAP:
        if t0 <= t < t1: f = font(z).measureText(s_); z = z * min(1, fit / f); q = back((t - t0 + .03) / .10); word(c, s_, x + shk * math.sin(t * 80), y + shk * .6 * math.cos(t * 67), z, col, 0, .70 + .30 * q)
    return a[:, :, :3]
PUNCH = [(L['03'], .05, .14), (W0('10', 3), .05, .20), (C['s13'] + .22, .05, .14), (C['s17'] + .62, .07, .14)] + [(C['s12'] + i * D['s12'] / 5, .05, .09) for i in range(5)]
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
