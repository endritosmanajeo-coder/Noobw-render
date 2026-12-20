# post.py — cinematic finishing pass for studio frames (2026-12-14)
# bloom on bright/emissive parts, optional floating embers, gentle grade + vignette, then FSRCNN x2 super-resolution.
# usage: python3 post.py <in_dir> <out_dir> <fps> [embers_start_s] [embers_ramp_s]   (reads g_####.jpg)
import cv2, numpy as np, sys, os, glob, math
MODEL = '/home/claude/models_dl/fsrcnn/models/FSRCNN_x2.pb'
def make_sr():
    sr = cv2.dnn_superres.DnnSuperResImpl_create(); sr.readModel(MODEL); sr.setModel('fsrcnn', 2); return sr
def lut_curve(contrast=1.07):
    x = np.arange(256) / 255.0; y = 0.5 + (x - 0.5) * contrast; y = y + 0.04 * np.sin((x - 0.5) * math.pi) * 0.0
    return np.clip(y * 255, 0, 255).astype(np.uint8)
class Embers:
    def __init__(s, W, H, n=140, seed=3):
        r = np.random.default_rng(seed); s.W, s.H = W, H
        s.x0 = r.uniform(0, W, n); s.y0 = r.uniform(0, H, n); s.vy = r.uniform(18, 70, n); s.ph = r.uniform(0, 6.28, n); s.sz = r.uniform(0.7, 2.2, n); s.fl = r.uniform(3, 9, n)
    def layer(s, T, k):
        L = np.zeros((s.H, s.W, 3), np.float32)
        if k <= 0: return L
        y = (s.y0 - s.vy * T) % (s.H + 30) - 15; x = s.x0 + 10 * np.sin(T * 0.9 + s.ph)
        b = k * (0.55 + 0.45 * np.sin(T * s.fl + s.ph))
        for i in range(len(x)):
            c = (40 * b[i], 150 * b[i] + 40 * b[i], 255 * b[i])
            cv2.circle(L, (int(x[i] * 4), int(y[i] * 4)), max(1, int(s.sz[i] * 4)), c, -1, cv2.LINE_AA, shift=2)
        glow = cv2.GaussianBlur(L, (0, 0), 3.0); return L + glow * 1.6
def process(img, T, emb=None, ek=0.0, vig=None, lut=None, bloom_thr=None, bloom_w=None):
    f = img.astype(np.float32)
    if bloom_thr is None: bloom_thr = 240 - 42 * ek
    if bloom_w is None: bloom_w = 0.18 + 0.4 * ek
    mx = f.max(axis=2, keepdims=True); m = np.clip((mx - bloom_thr) / (255 - bloom_thr), 0, 1)
    small = cv2.resize(f * m, None, fx=0.25, fy=0.25, interpolation=cv2.INTER_AREA); small = cv2.GaussianBlur(small, (0, 0), 5)
    glow = cv2.resize(small, (f.shape[1], f.shape[0]), interpolation=cv2.INTER_LINEAR); f = f + glow * bloom_w
    if emb is not None and ek > 0: f = f + emb.layer(T, ek)
    if vig is not None: f = f * vig[..., None]
    f += np.random.default_rng(int(T * 1000)).uniform(-0.8, 0.8, f.shape[:2])[..., None]
    out = np.clip(f, 0, 255).astype(np.uint8)
    if lut is not None: out = cv2.LUT(out, lut)
    hsv = cv2.cvtColor(out, cv2.COLOR_BGR2HSV); hsv[..., 1] = cv2.add(hsv[..., 1], 8); return cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
if __name__ == '__main__':
    src, dst, fps = sys.argv[1], sys.argv[2], float(sys.argv[3]); e0 = float(sys.argv[4]) if len(sys.argv) > 4 else -1; er = float(sys.argv[5]) if len(sys.argv) > 5 else 1.5
    only = [int(x) for x in sys.argv[6].split(',')] if len(sys.argv) > 6 else None
    os.makedirs(dst, exist_ok=True); fs = sorted(glob.glob(src + '/g_*.jpg')); sr = make_sr(); first = cv2.imread(fs[0]); H, W = first.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W]; r2 = ((xx - W / 2) / (W / 2)) ** 2 * 0.7 + ((yy - H / 2) / (H / 2)) ** 2 * 0.55; vig = (1 - 0.32 * np.clip(r2, 0, 1.4)).astype(np.float32)
    emb = Embers(W, H) if e0 >= 0 else None; lut = lut_curve()
    for p in fs:
        n = int(os.path.basename(p)[2:6])
        if only and n not in only: continue
        o = f'{dst}/g_{n:04d}.jpg'
        if os.path.exists(o) and not only: continue
        T = n / fps; ek = min(1.0, max(0.0, (T - e0) / er)) if e0 >= 0 else 0.0
        im = process(cv2.imread(p), T, emb, ek, vig, lut); im = sr.upsample(im)
        cv2.imwrite(o, im, [cv2.IMWRITE_JPEG_QUALITY, 93])
    print('POST DONE', flush=True)
