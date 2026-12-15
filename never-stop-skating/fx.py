# finishing FX on the 1080x1920 frames (in place): whip-pans, impact flashes, red pulses, soft snow-glow lift on the morning shots
import cv2, json, math, sys, numpy as np
cv2.setNumThreads(2); D = '/home/claude/p14/out/pp'; FPS = 24
TM = json.load(open('/home/claude/p14/build/timing.json')); LN = TM['lines']; CU = json.load(open('/home/claude/p14/build/cuts.json')); FB = CU['fb']; NF = FB[-1]
def L(i): return LN[f'{i:02d}'][0]
def LE(i): return LN[f'{i:02d}'][1]
only = [int(x) for x in sys.argv[1].split(',')] if len(sys.argv) > 1 else None
WHIP = {}
for n, c in enumerate((1, 5, 13)):
    sg = 1 if n % 2 == 0 else -1; f0 = FB[c]
    for k, (blur, shift) in zip((-2, -1, 0, 1), ((31, -60), (91, -190), (91, 190), (31, 60))): WHIP[f0 + k] = (blur, shift * sg)
def whip(im, blur, shift):
    im = cv2.warpAffine(im, np.float32([[1, 0, shift], [0, 1, 0]]), (im.shape[1], im.shape[0]), borderMode=cv2.BORDER_REFLECT); return cv2.blur(im, (blur, 1))
def flash(im, col, k): return cv2.addWeighted(im, 1 - k, np.full_like(im, col), k, 0)
F = lambda t: round(t * FPS)
FL = {F(0.05): ((255, 255, 255), 0.5), F(0.05) + 1: ((255, 255, 255), 0.2), F(L(5) + 0.45): ((255, 255, 255), 0.3), F(LE(7) + 0.1): ((255, 255, 255), 0.5), F(L(10)): ((255, 255, 255), 0.45), F(L(10)) + 1: ((255, 255, 255), 0.2), F(L(15) - 0.05): ((255, 255, 255), 0.35)}
for i in range(NF):
    if only and i not in only: continue
    if i not in FL and i not in WHIP: continue
    p = f'{D}/g_{i:04d}.jpg'; im = cv2.imread(p)
    if i in FL: im = flash(im, *FL[i])
    if i in WHIP: im = whip(im, *WHIP[i])
    cv2.imwrite(p, im, [cv2.IMWRITE_JPEG_QUALITY, 93])
print('fx done')
