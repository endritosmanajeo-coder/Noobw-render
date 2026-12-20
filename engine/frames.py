"""Frame stages that never reuse stale output.

The old mblur.py / post.py skipped any output frame that already existed, so after a
re-render (new timing, a fixed shot) the motion-blur and post folders silently kept
the OLD frames. Here a frame is (re)processed when its output is missing, smaller
than 2 KB (render placeholder), or older than its input. --force redoes everything.

    python3 -m engine mblur <episode_dir> [--force] [--only 10,11,12]
    python3 -m engine post  <episode_dir> [--force] [--only ...]
"""
import glob, json, os, re, sys
from .episode import Episode

def todo(src, dst, n, force=False, only=None, ext='jpg'):
    out = []
    for i in range(n):
        if only and i not in only: continue
        a, b = f'{src}/g_{i:04d}.{ext}', f'{dst}/g_{i:04d}.jpg'
        if not os.path.exists(a): raise SystemExit(f'input frame missing: {a} (render it first)')
        if force or not os.path.exists(b) or os.path.getsize(b) < 2048 or os.path.getmtime(b) < os.path.getmtime(a): out.append(i)
    return out

def mblur(ep: Episode, force=False, only=None, K=9, SHUT=0.5, MAXD=46.0):
    import cv2, numpy as np
    cv2.setNumThreads(2); SRC, DST = ep.d('frames'), ep.d('mb'); os.makedirs(DST, exist_ok=True)
    CU = json.load(open(ep.d('build', 'cuts.json'))); FB = set(CU['fb']); NF = CU['fb'][-1]
    work = todo(SRC, DST, NF, force, only)
    if not force and not only:                       # blur uses neighbours: a changed frame also dirties i-1 and i+1
        work = sorted({j for i in work for j in (i - 1, i, i + 1) if 0 <= j < NF})
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); cache = {}
    def img(i):
        if i not in cache:
            im = cv2.imread(f'{SRC}/g_{i:04d}.jpg')
            if im is None: raise SystemExit(f'unreadable frame g_{i:04d}.jpg')
            cache[i] = (im, cv2.cvtColor(im, cv2.COLOR_BGR2GRAY))
            for k in [k for k in cache if k < i - 2]: del cache[k]
        return cache[i]
    X = Y = None
    for i in work:
        im, g = img(i); o = f'{DST}/g_{i:04d}.jpg'
        if X is None: H, W = g.shape; X, Y = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
        fw = dis.calc(g, img(i + 1)[1], None) if (i + 1 < NF and (i + 1) not in FB) else None
        bw = dis.calc(g, img(i - 1)[1], None) if (i > 0 and i not in FB) else None
        if fw is None and bw is None: cv2.imwrite(o, im, [cv2.IMWRITE_JPEG_QUALITY, 95]); continue
        if fw is None: fw = -bw
        if bw is None: bw = -fw
        for f in (fw, bw):
            m = np.sqrt(f[..., 0] ** 2 + f[..., 1] ** 2); s = np.minimum(1.0, MAXD / (m * SHUT * 0.5 + 1e-6)); f *= s[..., None]
        acc = np.zeros(im.shape, np.float32)
        for k in range(K):
            a = (k / (K - 1) - 0.5) * SHUT; f = fw if a >= 0 else bw; a = abs(a)
            cv2.accumulate(cv2.remap(im, X + f[..., 0] * a, Y + f[..., 1] * a, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT), acc)
        cv2.imwrite(o, cv2.convertScaleAbs(acc, alpha=1.0 / K), [cv2.IMWRITE_JPEG_QUALITY, 95])
    return len(work), NF

def post(ep: Episode, force=False, only=None):
    """bloom + grade + vignette + FSRCNN x2 (lib/post.py), only on frames that need it."""
    import cv2, numpy as np
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'lib'))
    import post as P
    cv2.setNumThreads(2); SRC, DST = ep.d('mb'), ep.d('pp'); os.makedirs(DST, exist_ok=True)
    NF = json.load(open(ep.d('build', 'cuts.json')))['fb'][-1]; work = todo(SRC, DST, NF, force, only)
    if not work: return 0, NF
    pc = ep.cfg.get('post', {}); e0 = pc.get('embers_start', -1); er = pc.get('embers_ramp', 1.5)
    sr = P.make_sr(); first = cv2.imread(f'{SRC}/g_{work[0]:04d}.jpg'); H, W = first.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W]; r2 = ((xx - W / 2) / (W / 2)) ** 2 * 0.7 + ((yy - H / 2) / (H / 2)) ** 2 * 0.55
    vig = (1 - 0.32 * np.clip(r2, 0, 1.4)).astype(np.float32); emb = P.Embers(W, H) if e0 >= 0 else None; lut = P.lut_curve()
    for n in work:
        T = n / ep.fps; ek = min(1.0, max(0.0, (T - e0) / er)) if e0 >= 0 else 0.0
        im = P.process(cv2.imread(f'{SRC}/g_{n:04d}.jpg'), T, emb, ek, vig, lut); cv2.imwrite(f'{DST}/g_{n:04d}.jpg', sr.upsample(im), [cv2.IMWRITE_JPEG_QUALITY, 93])
    return len(work), NF
