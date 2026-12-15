# finishing FX on the 1080x1920 frames (in place): PEEPHOLE fisheye + brass ring on the peephole shot, whip-pans,
# impact flashes, and a dark "swallow" vignette as we go into the slot
import cv2, json, math, sys, numpy as np
cv2.setNumThreads(2); D = '/home/claude/p16/out/pp'; FPS = 24
TM = json.load(open('/home/claude/p16/build/timing.json')); LN = TM['lines']; CU = json.load(open('/home/claude/p16/build/cuts.json')); FB = CU['fb']; NF = FB[-1]; NM = CU['names']
def L(i): return LN[f'{i:02d}'][0]
def LE(i): return LN[f'{i:02d}'][1]
only = [int(x) for x in sys.argv[1].split(',')] if len(sys.argv) > 1 else None
SI = {n: i for i, n in enumerate(NM)}
WHIP = {}
for n, c in enumerate((SI['s01'], SI['s04'], SI['s09'], SI['s11b'])):
    sg = 1 if n % 2 == 0 else -1; f0 = FB[c]
    for k, (blur, shift) in zip((-2, -1, 0, 1), ((31, -60), (91, -190), (91, 190), (31, 60))): WHIP[f0 + k] = (blur, shift * sg)
def whip(im, blur, shift):
    im = cv2.warpAffine(im, np.float32([[1, 0, shift], [0, 1, 0]]), (im.shape[1], im.shape[0]), borderMode=cv2.BORDER_REFLECT); return cv2.blur(im, (blur, 1))
def flash(im, col, k): return cv2.addWeighted(im, 1 - k, np.full_like(im, col), k, 0)
F = lambda t: round(t * FPS)
FL = {F(0.4): ((255, 255, 255), 0.45), F(0.4) + 1: ((255, 255, 255), 0.18), F(L(5)): ((255, 240, 220), 0.25), F(L(9) - 0.1): ((255, 255, 255), 0.35),
      F(L(10) - 0.1): ((255, 255, 255), 0.3), F(L(12) + 0.1): ((255, 255, 255), 0.45), F(L(12) + 0.1) + 1: ((255, 255, 255), 0.18), F(L(15) - 0.3): ((200, 220, 255), 0.25)}
H, Wd = 1920, 1080
# peephole: barrel distortion into a circle, brass rim, everything outside black
yy, xx = np.mgrid[0:H, 0:Wd].astype(np.float32); cx, cy = Wd / 2, H * 0.47; R = Wd * 0.58
dx, dy = (xx - cx) / R, (yy - cy) / R; rr = np.sqrt(dx * dx + dy * dy); k_ = 0.42
sc = (1 + k_ * rr * rr) * 0.78; MX = (cx + dx * sc * R).astype(np.float32); MY = (cy + dy * sc * R).astype(np.float32)
inside = (rr < 1.0).astype(np.float32); edge = np.clip((1.0 - rr) / 0.06, 0, 1); vign = np.clip(1.1 - rr ** 2 * 0.65, 0, 1) * edge
ring = ((rr > 0.985) & (rr < 1.06)).astype(np.float32) * np.clip(1 - np.abs(rr - 1.02) / 0.04, 0, 1)
def peephole(im):
    w = cv2.remap(im, MX, MY, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT); w = (w.astype(np.float32) * vign[..., None])
    gl = np.zeros_like(w); gl[..., 0] = 40; gl[..., 1] = 110; gl[..., 2] = 165
    w = w + gl * ring[..., None] * (0.6 + 0.4 * np.clip(-dy, 0, 1))[..., None]; return np.clip(w, 0, 255).astype(np.uint8)
PEEP = set(range(FB[SI['s07']], FB[SI['s07'] + 1]))
def swallow(im, k):
    m = np.clip(1.25 - rr * (0.9 + 2.2 * k), 0, 1) ** 1.5; return (im.astype(np.float32) * m[..., None]).astype(np.uint8)
SW = {f: (f - FB[SI['s11a']]) / max(1, FB[SI['s11a'] + 1] - FB[SI['s11a']]) for f in range(FB[SI['s11a']], FB[SI['s11a'] + 1])}
for i in range(NF):
    if only and i not in only: continue
    if i not in FL and i not in WHIP and i not in PEEP and i not in SW: continue
    p = f'{D}/g_{i:04d}.jpg'; im = cv2.imread(p)
    if im is None: continue
    if i in PEEP: im = peephole(im)
    if i in SW and SW[i] > 0.45: im = swallow(im, (SW[i] - 0.45) / 0.55)
    if i in FL: im = flash(im, *FL[i])
    if i in WHIP: im = whip(im, *WHIP[i])
    cv2.imwrite(p, im, [cv2.IMWRITE_JPEG_QUALITY, 93])
print('fx done')
