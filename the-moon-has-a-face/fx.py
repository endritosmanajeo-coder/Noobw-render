# THE MOON HAS A FACE — finishing FX, idempotent: reads out/pp, writes out/fx (unchanged frames are hard links).
#  * moonlight god rays on night shots where the moon is in frame (radial blur of the moon's light, from its detected centre)
#  * HOOK: eyes snap open -> pale flash, zoom punch, RGB split, shake
#  * whip-pans on the beat cuts; the morning grin turn -> punch + flash; end snap (loop) -> same as the hook
import cv2, json, os, sys, numpy as np
cv2.setNumThreads(2); P = '/home/claude/p18'; SRC, DST = P + '/out/pp', P + '/out/fx'; os.makedirs(DST, exist_ok=True); FPS = 24
CU = json.load(open(P + '/build/cuts.json')); FB = CU['fb']; NM = CU['names']; NF = FB[-1]
def S(name): return FB[NM.index(name)]
def E(name): return FB[NM.index(name) + 1]
GOD = set()
for n in ('c00', 's02', 's03', 's04a', 's05', 's07'): GOD |= set(range(S(n), E(n)))
NIGHT = set(range(0, S('s08'))) | set(range(S('s09') + (E('s09') - S('s09')) // 2, NF)); DAY = set(range(S('s08'), S('s09') + (E('s09') - S('s09')) // 2))
MORN = {S('s08') + i: k for i, k in enumerate((0.95, 0.75, 0.55, 0.38, 0.24, 0.12, 0.05))}   # white flash into 'this morning'
HIT = {}                                                  # frame -> strength of an impact (flash/punch/split/shake)
def hit(f0, k=1.0):
    for i, w in enumerate((1.0, 0.7, 0.45, 0.25, 0.12)): HIT[f0 + i] = max(HIT.get(f0 + i, 0), w * k)
hit(round(0.35 * FPS))                                    # hook: eyes snap open
s9 = S('s09'); hit(s9 + round(0.85 * (E('s09') - s9)) + 1)  # end: eyes snap open again (loop)
s8 = S('s08'); hit(s8 + round(0.55 * (E('s08') - s8)), 0.8)   # morning: everyone turns with the moon's grin
WHIP = {}
for n, c in enumerate(('s02', 's05', 's08')):
    sg = 1 if n % 2 == 0 else -1; f0 = S(c)
    for k, (blur, shift) in zip((-2, -1, 0, 1), ((31, -60), (91, -190), (91, 190), (31, 60))): WHIP[f0 + k] = (blur, shift * sg)
def god_rays(im):
    sm = cv2.resize(im, (im.shape[1] // 4, im.shape[0] // 4), interpolation=cv2.INTER_AREA); g = cv2.cvtColor(sm, cv2.COLOR_BGR2GRAY)
    sat = cv2.cvtColor(sm, cv2.COLOR_BGR2HSV)[..., 1]
    m = ((g > 165) & (sat < 45)).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    n, lab, st, cen = cv2.connectedComponentsWithStats(m)
    best = None
    for j in range(1, n):                                             # the moon: big, round, near-white (not the W logo, not faces)
        x, y, w_, h_, ar = st[j]; asp = w_ / max(1, h_); fill = ar / max(1, w_ * h_)
        if ar >= 1500 and 0.7 < asp < 1.45 and fill > 0.55 and (best is None or ar > st[best, 4]): best = j
    if best is None: return im
    j = best; cx, cy = cen[j]; m = (lab == j)
    src = cv2.GaussianBlur(sm * m[..., None].astype(np.uint8), (0, 0), 2).astype(np.float32)
    acc = np.zeros_like(src); h, w = src.shape[:2]
    for k in range(14):                                               # zoom-blur outward from the moon centre
        s_ = 1.0 + 0.045 * k; M = np.float32([[s_, 0, cx * (1 - s_)], [0, s_, cy * (1 - s_)]])
        acc += cv2.warpAffine(src, M, (w, h)) * (1.0 - k / 14) ** 1.4
    acc /= 4.5; disc = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.5)[..., None]; acc *= (1 - 0.92 * np.clip(disc * 1.3, 0, 1))   # glow around the moon, not on its face
    ray = cv2.resize(acc, (im.shape[1], im.shape[0]), interpolation=cv2.INTER_LINEAR)
    tint = np.array([1.0, 0.95, 0.85], np.float32)                   # BGR: faintly cool moonlight
    return np.clip(im.astype(np.float32) + ray * tint * 0.55, 0, 255).astype(np.uint8)
def impact(im, k, i):
    h, w = im.shape[:2]; s_ = 1.0 + 0.07 * k                          # zoom punch
    M = cv2.getRotationMatrix2D((w / 2 + 14 * k * np.sin(i * 2.3), h / 2 + 10 * k * np.cos(i * 1.7)), 0, s_); im = cv2.warpAffine(im, M, (w, h), borderMode=cv2.BORDER_REFLECT)
    if k > 0.3:                                                       # RGB split
        d = int(10 * k); b, g, r = cv2.split(im); im = cv2.merge([np.roll(b, -d, 1), g, np.roll(r, d, 1)])
    return cv2.addWeighted(im, 1 - 0.42 * k, np.full_like(im, (255, 240, 225)), 0.42 * k, 0)   # pale flash
def whip(im, blur, shift):
    im = cv2.warpAffine(im, np.float32([[1, 0, shift], [0, 1, 0]]), (im.shape[1], im.shape[0]), borderMode=cv2.BORDER_REFLECT); return cv2.blur(im, (blur, 1))
done = 0
for i in range(NF):
    a, b = f'{SRC}/g_{i:04d}.jpg', f'{DST}/g_{i:04d}.jpg'
    if not os.path.exists(a): sys.exit(f'missing {a}')
    if os.path.exists(b): os.remove(b)
    if False: os.link(a, b); continue
    im = cv2.imread(a)
    if i in GOD: im = god_rays(im)
    if i in HIT: im = impact(im, HIT[i], i)
    if i in WHIP: im = whip(im, *WHIP[i])
    if i in NIGHT: im = cv2.multiply(im, (1.06, 1.0, 0.95, 0.0))       # cool moonlit grade (BGR)
    elif i in DAY: im = cv2.multiply(im, (0.95, 1.0, 1.05, 0.0))       # warm-but-wrong morning
    if i in MORN: im = cv2.addWeighted(im, 1 - MORN[i], np.full_like(im, 255), MORN[i], 0)
    cv2.imwrite(b, im, [cv2.IMWRITE_JPEG_QUALITY, 93]); done += 1
print('fx done', done, 'frames changed of', NF)
