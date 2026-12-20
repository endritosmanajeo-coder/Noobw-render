# THE LAST 3 WORDS — finishing FX, idempotent (reads out/pp, writes out/fx). A TRANSITION ON EVERY CUT, chosen per shot in
# episode.json "transitions" {shot_name: kind}: zoom (zoom-through), spin, whip, glitch, flash, dip, wipe, match.
# Plus: door-5 frame vignette (we look out from inside the calendar), impact punches on the eye snaps, a warm/cold grade.
import cv2, json, math, os, sys, numpy as np
cv2.setNumThreads(2); P = '/home/claude/p21'; SRC, DST = P + '/out/pp', P + '/out/fx'; os.makedirs(DST, exist_ok=True); FPS = 24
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
# impacts: the hook counter slam, and WAKE / UP / FIRE
def punch(im, k, i):
    im = affine(im, 1 + 0.07 * k, 0, 14 * k * math.sin(i * 2.3), 10 * k * math.cos(i * 1.7))
    if k > 0.3: im = glitchf(im, 0.4 * k, i)
    return flashk(im, 0.35 * k, (225, 240, 255))
hits = [round(0.35 * FPS), S('s13'), S('s14'), S('s15') + round(0.25 * (E('s15') - S('s15')))]
for f0 in hits:
    for i, w in enumerate((1.0, 0.7, 0.45, 0.25, 0.12)): add(f0 + i, lambda im, k=w, i_=f0 + i: punch(im, k, i_))
def gain(g): return lambda im: cv2.convertScaleAbs(im, alpha=g, beta=4)
for nm_, g_ in json.load(open(P + '/episode.json')).get('gains', {}).items():
    if nm_ in NM:
        for i in range(S(nm_), E(nm_)): OPS.setdefault(i, []).insert(0, gain(g_))
# THE NOW-COUNTER: Noob's words left, top-right, ticks down on every word he narrates and lands on 3 on the very last word
from PIL import Image, ImageDraw, ImageFont
TMJ = json.load(open(P + '/build/timing.json')); SKIP = set(json.load(open(P + '/episode.json')).get('hud_skip_lines', []))
def line_of(t_):
    for k_, (a_, b_, w_) in TMJ['lines'].items():
        if a_ - 0.05 <= t_ <= b_ + 0.05: return k_
NW_ = [w[1] for w in TMJ['words'] if w[3] == 'noob' and line_of(w[1]) not in SKIP]; START = len(NW_) + 3
FNT = ImageFont.truetype('/root/.fonts/LuckiestGuy-Regular.ttf', int(W * 0.085)); FNS = ImageFont.truetype('/root/.fonts/LuckiestGuy-Regular.ttf', int(W * 0.03))
def hud(im, i):
    t_ = i / FPS; used = sum(1 for x in NW_ if x <= t_); v = START - used; recent = any(0 <= t_ - x < 0.12 for x in NW_)
    pil = Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB)); dr = ImageDraw.Draw(pil, 'RGBA')
    x1, y1 = int(W * 0.95), int(H * 0.205); bw, bh = int(W * 0.25), int(H * 0.075); x0, y0 = x1 - bw, y1   # below the hook text and the end question
    dr.rounded_rectangle((x0, y0, x1, y0 + bh), radius=bh // 2, fill=(10, 14, 24, 170), outline=(143, 246, 255, 230) if v > 3 else (255, 211, 92, 255), width=5)
    col = (143, 246, 255) if v > 3 else (255, 211, 92); sz = 1.0 + (0.12 if recent else 0)
    txt = str(v); f_ = FNT if not recent else ImageFont.truetype('/root/.fonts/LuckiestGuy-Regular.ttf', int(W * 0.085 * sz))
    tw = dr.textlength(txt, font=f_); dr.text((x0 + bw * 0.62 - tw / 2, y0 + bh * 0.52), txt, font=f_, fill=col, anchor='lm' if False else None) if False else dr.text((x0 + bw * 0.6 - tw / 2, y0 + bh * 0.5), txt, font=f_, fill=col, anchor='lm')
    # little speech bubble icon
    cx, cy, r_ = x0 + bh * 0.62, y0 + bh * 0.5, bh * 0.26; dr.ellipse((cx - r_, cy - r_ * 0.8, cx + r_, cy + r_ * 0.8), fill=col); dr.polygon([(cx - r_ * 0.5, cy + r_ * 0.5), (cx - r_ * 0.9, cy + r_ * 1.2), (cx - r_ * 0.05, cy + r_ * 0.7)], fill=col)
    dr.text((x0 + bw / 2, y0 + bh + 6), 'WORDS LEFT', font=FNS, fill=(235, 240, 255, 220), anchor='mt')
    return cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
# FIRE COLOUR: AgX turns the bright orange emission salmon-pink; push those pinks back to fire orange in the fire shots
def firefix(im, vmin=150, lowhue=True):
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV); h, s_, v = cv2.split(hsv)
    hm = ((h >= 150) | (h <= 8)) if lowhue else (h >= 150)
    m = (hm & (v >= vmin) & (s_ >= 40)).astype(np.uint8)
    m = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.5)
    h2 = np.full_like(h, 11); s2 = np.clip(s_.astype(np.int16) * 2 + 60, 0, 255).astype(np.uint8)
    fire_ = cv2.cvtColor(cv2.merge([h2, s2, v]), cv2.COLOR_HSV2BGR)
    return (im * (1 - m[..., None]) + fire_ * m[..., None]).astype(np.uint8)
for i in range(S('c00'), E('c00')): OPS.setdefault(i, []).insert(0, lambda im: firefix(im, 225, False))   # hook: embers only, never the lit brick wall
for nm_ in ('s09', 's10', 's11', 's12', 's13', 's14', 's15', 's17'):
    for i in range(S(nm_), E(nm_)): OPS.setdefault(i, []).insert(0, firefix)
for i in range(S('s16'), E('s16')): OPS.setdefault(i, []).insert(0, lambda im: firefix(im, 200))
# grade: cold night with warm fire, warm bright morning
def grade(i):
    if i >= S('s19'): return (0.95, 1.02, 1.08, 0)
    return (1.06, 1.0, 0.95, 0)
for i in range(NF):
    a = f'{SRC}/g_{i:04d}.jpg'
    if not os.path.exists(a): sys.exit(f'missing {a}')
    im = raw(i).copy()
    for fn in OPS.get(i, []): im = fn(im)
    im = cv2.multiply(im, grade(i)); im = hud(im, i)
    cv2.imwrite(f'{DST}/g_{i:04d}.jpg', im, [cv2.IMWRITE_JPEG_QUALITY, 93])
print('fx done', NF, 'frames;', len(OPS), 'frames with transitions/FX')
