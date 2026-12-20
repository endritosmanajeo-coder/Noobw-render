# THE 25TH DOOR — finishing FX, idempotent (reads out/pp, writes out/fx). A TRANSITION ON EVERY CUT, chosen per shot in
# episode.json "transitions" {shot_name: kind}: zoom (zoom-through), spin, whip, glitch, flash, dip, wipe, match.
# Plus: door-5 frame vignette (we look out from inside the calendar), impact punches on the eye snaps, a warm/cold grade.
import cv2, json, math, os, sys, numpy as np
cv2.setNumThreads(2); P = '/home/claude/p19'; SRC, DST = P + '/out/pp', P + '/out/fx'; os.makedirs(DST, exist_ok=True); FPS = 24
CU = json.load(open(P + '/build/cuts.json')); FB = CU['fb']; NM = CU['names']; NF = FB[-1]
TR = json.load(open(P + '/episode.json')).get('transitions', {})
def S(n): return FB[NM.index(n)]
def E(n): return FB[NM.index(n) + 1]
_cache = {}
def raw(i):
    i = max(0, min(NF - 1, i))
    if i not in _cache:
        _cache[i] = cv2.imread(f'{SRC}/g_{i:04d}.jpg')
        for k in [k for k in _cache if k < i - 8]: del _cache[k]
    return _cache[i]
H, W = raw(0).shape[:2]
def affine(im, scale=1.0, ang=0.0, dx=0.0, dy=0.0):
    M = cv2.getRotationMatrix2D((W / 2, H / 2), ang, scale); M[0, 2] += dx; M[1, 2] += dy
    return cv2.warpAffine(im, M, (W, H), borderMode=cv2.BORDER_REFLECT)
def zoomblur(im, scale, n=6):
    acc = np.zeros(im.shape, np.float32)
    for k in range(n): cv2.accumulate(affine(im, 1 + (scale - 1) * k / (n - 1)), acc)
    return cv2.convertScaleAbs(acc, alpha=1.0 / n)
def spinblur(im, ang, scale=1.2, n=6):
    acc = np.zeros(im.shape, np.float32)
    for k in range(n): cv2.accumulate(affine(im, scale, ang * (0.75 + 0.25 * k / (n - 1))), acc)
    return cv2.convertScaleAbs(acc, alpha=1.0 / n)
def whip(im, blur, shift): return cv2.blur(affine(im, 1.0, 0, shift, 0), (blur, 1))
def flashk(im, k, col=(255, 255, 255)): return cv2.addWeighted(im, 1 - k, np.full_like(im, col), k, 0)
def glitchf(im, k, seed):
    r = np.random.default_rng(seed); out = im.copy(); d = int(18 * k)
    b, g, rr = cv2.split(out); out = cv2.merge([np.roll(b, -d, 1), g, np.roll(rr, d, 1)])
    for _ in range(int(10 * k)):
        y0 = int(r.uniform(0, H - 40)); h_ = int(r.uniform(8, 60)); out[y0:y0 + h_] = np.roll(out[y0:y0 + h_], int(r.uniform(-120, 120) * k), 1)
    return cv2.addWeighted(out, 1.0, np.full_like(out, 255), 0.12 * k, 0)
def wipebar(im, x_frac):
    m = np.zeros((H, W), np.float32); x0 = int(x_frac * W); cv2.rectangle(m, (x0 - W // 3, 0), (x0 + W // 3, H), 1.0, -1); m = cv2.GaussianBlur(m, (0, 0), W / 18)
    return (im.astype(np.float32) * (1 - 0.95 * m[..., None])).astype(np.uint8)
# per-frame operations: list of (fn) applied in order
OPS = {}
def add(i, fn):
    if 0 <= i < NF: OPS.setdefault(i, []).append(fn)
for name, kind in TR.items():
    if name not in NM: continue
    f0 = S(name); sg = 1 if (NM.index(name) % 2) else -1
    if kind == 'whip':
        for k, (bl, sh) in zip((-2, -1, 0, 1), ((31, -70), (91, -210), (91, 210), (31, 70))): add(f0 + k, lambda im, bl=bl, sh=sh * sg, i_=0: whip(im, bl, sh))
    elif kind == 'spin':
        for k, a in zip((-3, -2, -1, 0, 1, 2), (12, 35, 70, -70, -35, -12)): add(f0 + k, lambda im, a=a * sg: spinblur(im, a))
    elif kind == 'zoom':
        for k, sc in zip((-4, -3, -2, -1), (1.12, 1.3, 1.65, 2.3)): add(f0 + k, lambda im, sc=sc: zoomblur(im, sc))
        for k, sc in zip((0, 1, 2, 3), (1.9, 1.45, 1.18, 1.05)): add(f0 + k, lambda im, sc=sc: zoomblur(affine(im, sc), 1 + (sc - 1) * 0.4))
    elif kind == 'glitch':
        for k, a in zip((-2, -1, 0, 1, 2), (0.4, 1.0, 1.0, 0.6, 0.25)): add(f0 + k, lambda im, a=a, s_=f0 + k: glitchf(im, a, s_))
    elif kind == 'flash':
        for k, a in zip((-2, -1, 0, 1, 2, 3), (0.25, 0.65, 0.95, 0.6, 0.3, 0.1)): add(f0 + k, lambda im, a=a: flashk(im, a))
    elif kind == 'dip':
        for k, a in zip((-3, -2, -1, 0, 1, 2), (0.35, 0.7, 0.95, 0.85, 0.5, 0.2)): add(f0 + k, lambda im, a=a: flashk(im, a, (0, 0, 0)))
    elif kind == 'wipe':
        for k, x in zip((-3, -2, -1, 0, 1, 2), (-0.25, 0.05, 0.35, 0.65, 0.95, 1.25)): add(f0 + k, lambda im, x=x if sg > 0 else 1 - x: wipebar(im, x))
    elif kind == 'match':
        add(f0 - 1, lambda im, f0=f0: cv2.addWeighted(im, 0.6, raw(f0), 0.4, 0)); add(f0, lambda im, f0=f0: cv2.addWeighted(im, 0.7, raw(f0 - 1), 0.3, 0))
# impacts: hook eye-snap and the giant eye at the end
def punch(im, k, i):
    im = affine(im, 1 + 0.07 * k, 0, 14 * k * math.sin(i * 2.3), 10 * k * math.cos(i * 1.7))
    if k > 0.3: im = glitchf(im, 0.4 * k, i)
    return flashk(im, 0.35 * k, (225, 240, 255))
for f0, kk in ((round(0.35 * FPS), 1.0), (S('s10') + round(0.86 * (E('s10') - S('s10'))) + 1, 1.0)):
    for i, w in enumerate((1.0, 0.7, 0.45, 0.25, 0.12)): add(f0 + i, lambda im, k=w * kk, i_=f0 + i: punch(im, k, i_))
# looking OUT of the calendar through door 5: dark cardboard frame with a soft edge
FR = np.zeros((H, W), np.float32); cv2.rectangle(FR, (int(W * 0.1), int(H * 0.16)), (int(W * 0.9), int(H * 0.86)), 1.0, -1); FR = cv2.GaussianBlur(FR, (0, 0), W / 30)
for i in range(S('s03'), E('s03')): add(i, lambda im: (im.astype(np.float32) * (0.22 + 0.78 * FR[..., None])).astype(np.uint8))
# lift: the hook must be bright (QA), the door-5 POV and the floor shot were too dark
def gain(g): return lambda im: cv2.convertScaleAbs(im, alpha=g, beta=4)
for i in range(0, S('s01')): add(i, gain(1.35))
for i in range(S('s03'), E('s03')): OPS.setdefault(i, []).insert(0, gain(2.3))
for i in range(S('s05a'), E('s05a')): add(i, gain(1.4))
for i in range(S('s10'), NF): add(i, gain(1.35))
# grade: warm living room, cold cardboard world, dusky giant
def grade(i):
    if i >= S('s10'): return (1.04, 1.0, 0.97, 0)
    if i >= S('s08'): return (1.07, 1.01, 0.93, 0)
    return (0.95, 1.0, 1.05, 0)
for i in range(NF):
    a = f'{SRC}/g_{i:04d}.jpg'
    if not os.path.exists(a): sys.exit(f'missing {a}')
    im = raw(i).copy()
    for fn in OPS.get(i, []): im = fn(im)
    im = cv2.multiply(im, grade(i))
    cv2.imwrite(f'{DST}/g_{i:04d}.jpg', im, [cv2.IMWRITE_JPEG_QUALITY, 93])
print('fx done', NF, 'frames;', len(OPS), 'frames with transitions/FX')
