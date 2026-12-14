# finishing FX on the 1080x1920 frames (in place): whip-pans, confetti, fireworks, impact flashes, end glitch
import cv2, json, math, os, sys, numpy as np
cv2.setNumThreads(2); D = '/home/claude/p10/out/pp'; FPS = 24
TM = json.load(open('/home/claude/p10/build/timing.json')); LN = TM['lines']; CU = json.load(open('/home/claude/p10/build/cuts.json')); FB = CU['fb']; NF = FB[-1]
def L(i): return LN[f'{i:02d}'][0]
only = [int(x) for x in sys.argv[1].split(',')] if len(sys.argv) > 1 else None
rng = np.random.default_rng(7)
# ---------- whip pans: 2 frames out, 2 frames in, smeared sideways
WHIP = {}
for n, c in enumerate((2, 4, 5, 8, 14, 18, 24, 31, 35)):
    sg = 1 if n % 2 == 0 else -1; f0 = FB[c]
    for k, (blur, shift) in zip((-2, -1, 0, 1), ((31, -60), (91, -190), (91, 190), (31, 60))): WHIP[f0 + k] = (blur, shift * sg)
def whip(im, blur, shift):
    im = cv2.warpAffine(im, np.float32([[1, 0, shift], [0, 1, 0]]), (im.shape[1], im.shape[0]), borderMode=cv2.BORDER_REFLECT)
    return cv2.blur(im, (blur, 1))
# ---------- confetti
CC = [(60, 76, 231), (15, 196, 241), (219, 152, 52), (113, 204, 46), (182, 89, 155), (147, 67, 232), (255, 255, 255)]
def make_conf(n, burst_y=None):
    P = []
    for i in range(n):
        P.append(dict(x=rng.uniform(-60, 1140), y=rng.uniform(-900, 1500) if burst_y is None else burst_y + rng.normal(0, 60), vx=rng.normal(0, 60) if burst_y is None else rng.normal(0, 520),
                      vy=rng.uniform(230, 420) if burst_y is None else rng.uniform(-1300, -500), w=rng.uniform(14, 26), h=rng.uniform(7, 12), a=rng.uniform(0, 6.28), va=rng.normal(0, 7),
                      fl=rng.uniform(0, 6.28), vf=rng.uniform(6, 14), c=CC[rng.integers(len(CC))], sway=rng.uniform(0.6, 1.8)))
    return P
CONF1 = make_conf(170); CONF2 = make_conf(140, burst_y=1500)
def draw_conf(im, P, t, burst=False):
    for p in P:
        if burst: x = p['x'] + p['vx'] * t; y = p['y'] + p['vy'] * t + 0.5 * 1500 * t * t; x += 0
        else: x = p['x'] + p['vx'] * t + 40 * math.sin(t * p['sway'] * 2 + p['fl']); y = p['y'] + p['vy'] * t
        if not (-40 < x < 1120 and -40 < y < 1960): continue
        a = p['a'] + p['va'] * t; fl = abs(math.cos(p['fl'] + p['vf'] * t)); w = p['w'] * (0.25 + 0.75 * fl); h = p['h']
        ca, sa = math.cos(a), math.sin(a); pts = np.array([[x + ca * dx - sa * dy, y + sa * dx + ca * dy] for dx, dy in ((-w, -h), (w, -h), (w, h), (-w, h))]) * 16
        sh = 0.65 + 0.35 * fl; col = tuple(int(v * sh) for v in p['c'])
        cv2.fillConvexPoly(im, pts.astype(np.int32), col, lineType=cv2.LINE_AA, shift=4)
# ---------- fireworks (additive glow, upper sky)
def make_fw(t0, x, y, col, n=70):
    ang = rng.uniform(0, 6.28, n); sp = rng.uniform(260, 520, n); return dict(t0=t0, x=x, y=y, col=np.array(col, np.float32), ang=ang, sp=sp, tw=rng.uniform(0, 6.28, n))
FW = [make_fw(L(9) + 2.15, 330, 430, (120, 200, 255)), make_fw(L(9) + 2.55, 760, 300, (255, 120, 220)), make_fw(L(9) + 3.0, 520, 520, (120, 255, 170)),
      make_fw(L(9) + 3.35, 860, 560, (90, 230, 255)), make_fw(L(9) + 3.65, 240, 300, (255, 200, 120))]
def draw_fw(im, T):
    lay = np.zeros((im.shape[0] // 2, im.shape[1] // 2, 3), np.uint8); any_ = False
    for f in FW:
        t = T - f['t0']
        if not (0 <= t < 1.6): continue
        any_ = True; fade_ = max(0.0, 1 - t / 1.6) ** 1.5; r = f['sp'] * (1 - math.exp(-t * 3.2)) / 3.2 * 2.2
        xs = f['x'] + np.cos(f['ang']) * r; ys = f['y'] + np.sin(f['ang']) * r + 90 * t * t
        for k in range(len(xs)):
            tw = 0.6 + 0.4 * math.sin(f['tw'][k] + t * 30); c = tuple(float(v * fade_ * tw) for v in f['col'])
            cv2.circle(lay, (int(xs[k] / 2 * 16), int(ys[k] / 2 * 16)), int(3.2 * 16), c, -1, cv2.LINE_AA, 4)
            cv2.line(lay, (int(xs[k] / 2 * 16), int(ys[k] / 2 * 16)), (int((xs[k] - np.cos(f['ang'][k]) * 18 * fade_) / 2 * 16), int((ys[k] - np.sin(f['ang'][k]) * 18 * fade_) / 2 * 16)), c, 2, cv2.LINE_AA, 4)
        if t < 0.12: cv2.circle(lay, (int(f['x'] / 2), int(f['y'] / 2)), 26, tuple(float(v) for v in f['col']), -1, cv2.LINE_AA)
    if not any_: return im
    glow = cv2.GaussianBlur(cv2.resize(lay, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA), (0, 0), 6)
    big = cv2.add(cv2.resize(lay, (im.shape[1], im.shape[0])), cv2.resize(glow, (im.shape[1], im.shape[0])))
    return cv2.add(im, big)
def flash(im, col, k): return cv2.addWeighted(im, 1 - k, np.full_like(im, col), k, 0)
F_SLAM = round((L(17) + 1.3) * FPS + 0.3 * FPS); F_MOUTH = round((L(23) + 0.2) * FPS); F_EYES = round((L(24) + 0.12) * FPS)
for i in range(NF):
    if only and i not in only: continue
    p = f'{D}/g_{i:04d}.jpg'; im = cv2.imread(p); T = i / FPS; ch = False
    if T < L(3) - 0.1:                                                  # opening confetti; it freezes mid-air on "Leaving is what costs you"
        draw_conf(im, CONF1, min(T, L(2) + 0.1)); ch = True
    if L(13) + 0.35 <= T < L(14):                                       # prize-win burst for the teddy
        draw_conf(im, CONF2, T - (L(13) + 0.35), burst=True); ch = True
    if L(9) + 2.0 <= T < L(9) + 5.4: im = draw_fw(im, T); ch = True
    for fr, col, k in ((F_SLAM, (255, 255, 255), 0.55), (F_SLAM + 1, (255, 255, 255), 0.2), (F_MOUTH, (40, 30, 230), 0.45), (F_MOUTH + 1, (40, 30, 230), 0.2), (F_EYES, (255, 255, 255), 0.35)):
        if i == fr: im = flash(im, col, k); ch = True
    if i in WHIP: im = whip(im, *WHIP[i]); ch = True
    if i >= NF - 9:                                                     # end glitch: RGB split + scanline jitter
        k = (i - (NF - 9)) / 8; b, g, r = cv2.split(im); s = int(6 + 30 * k)
        b = np.roll(b, s, 1); r = np.roll(r, -s, 1); im = cv2.merge((b, g, r))
        for _ in range(int(3 + 8 * k)): y0 = int(rng.integers(0, 1900)); h = int(rng.integers(8, 60)); im[y0:y0 + h] = np.roll(im[y0:y0 + h], int(rng.integers(-80, 80)), 1)
        ch = True
    if ch: cv2.imwrite(p, im, [cv2.IMWRITE_JPEG_QUALITY, 93])
print('fx done')
