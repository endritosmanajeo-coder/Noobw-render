# cinematic 180-degree-shutter motion blur from optical flow (DIS), never across a cut.  out/fr -> out/mb
import cv2, json, os, sys, numpy as np
cv2.setNumThreads(2)
SRC, DST = '/home/claude/p14/out/fr', '/home/claude/p14/out/mb'; os.makedirs(DST, exist_ok=True)
CU = json.load(open('/home/claude/p14/build/cuts.json')); FB = set(CU['fb']); NF = CU['fb'][-1]
only = [int(x) for x in sys.argv[1].split(',')] if len(sys.argv) > 1 else None
dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
K, SHUT, MAXD = 9, 0.5, 46.0                                           # samples, shutter (fraction of a frame), max smear in px
cache = {}
def img(i):
    if i not in cache:
        im = cv2.imread(f'{SRC}/g_{i:04d}.jpg'); cache[i] = (im, cv2.cvtColor(im, cv2.COLOR_BGR2GRAY))
        for k in [k for k in cache if k < i - 2]: del cache[k]
    return cache[i]
H = W = None
for i in range(NF):
    if only and i not in only: continue
    o = f'{DST}/g_{i:04d}.jpg'
    if os.path.exists(o) and not only: continue
    im, g = img(i)
    if H is None: H, W = g.shape; X, Y = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    fw = dis.calc(g, img(i + 1)[1], None) if (i + 1 < NF and (i + 1) not in FB) else None
    bw = dis.calc(g, img(i - 1)[1], None) if (i > 0 and i not in FB) else None
    if fw is None and bw is None: cv2.imwrite(o, im, [cv2.IMWRITE_JPEG_QUALITY, 95]); continue
    if fw is None: fw = -bw
    if bw is None: bw = -fw
    for f in (fw, bw):                                                   # clamp crazy vectors
        m = np.sqrt(f[..., 0] ** 2 + f[..., 1] ** 2); s = np.minimum(1.0, MAXD / (m * SHUT * 0.5 + 1e-6)); f *= s[..., None]
    acc = np.zeros(im.shape, np.float32)
    for k in range(K):
        a = (k / (K - 1) - 0.5) * SHUT; f = fw if a >= 0 else bw; a = abs(a)
        cv2.accumulate(cv2.remap(im, X + f[..., 0] * a, Y + f[..., 1] * a, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT), acc)
    cv2.imwrite(o, cv2.convertScaleAbs(acc, alpha=1.0 / K), [cv2.IMWRITE_JPEG_QUALITY, 95])
print('mblur done')
