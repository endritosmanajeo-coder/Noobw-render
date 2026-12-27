# nd.py - talks to the engine: named values in, finished picture out
import ctypes, numpy as np, cv2, os, math
L = ctypes.CDLL(os.environ.get('NDLIB', '/home/claude/p46/libnd.so')); L.render.argtypes = [ctypes.POINTER(ctypes.c_float), ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.POINTER(ctypes.c_float)]
IX = dict(cx=0, cy=1, cz=2, tx=3, ty=4, tz=5, fov=6, time=7, cut=8, lev=9, hu=10, f0=11, f1=12, wav=13, rim=14, foam=15, tlev=16, arm=17, flap=18, show=19, slev=20, flow=21, film=22, key=24, riml=25, amb=26, dyt=28, dys=29, dyb=30, splash=31, simple=32, gas=33, gastop=34, tmin=40, far=41, fog0=42, fog1=43)
BASE = dict(cx=9., cy=8.5, cz=30., tx=-.35, ty=1.3, tz=-.6, fov=29., time=0, cut=0, lev=2.17, hu=2.17, f0=9, f1=0, wav=.012, rim=0, foam=0, tlev=6.95, arm=.20, flap=0, show=7, slev=-.55, flow=0, film=0, key=1, riml=1, amb=1, dyt=0, dys=0, dyb=0, splash=0, simple=0, gas=0, gastop=9, tmin=18, far=70, fog0=60, fog1=.05)
def raw(W=1080, H=1920, aa=4, **k):
    p = np.zeros(160, np.float32); q = dict(BASE); q.update(k)
    for a, v in q.items(): p[IX[a]] = v
    o = np.zeros((H, W, 4), np.float32); n = L.render(p.ctypes.data_as(ctypes.POINTER(ctypes.c_float)), 160, W, H, aa, o.ctypes.data_as(ctypes.POINTER(ctypes.c_float))); return o, n
def aces(x): return np.clip((x * (2.51 * x + .03)) / (x * (2.43 * x + .59) + .14), 0, 1)
def finish(o, exp=1.0, bloom=.10, vig=.30, focus=None, dof=0., seed=0, grain=.010):
    c = o[..., :3] * exp; d = o[..., 3]; H, W = d.shape; s = H / 1920
    if dof and focus:
        coc = np.clip(np.abs(d - focus) - 2.2, 0, 9) * dof; b1 = cv2.GaussianBlur(c, (0, 0), 3.2 * s); b2 = cv2.GaussianBlur(c, (0, 0), 7. * s); a = np.clip(coc, 0, 1)[..., None]; b = np.clip(coc - 1, 0, 1)[..., None]; a = cv2.GaussianBlur(a, (0, 0), 1.5 * s)[..., None]; c = (c * (1 - a) + b1 * a) * (1 - b) + b2 * b
    q = cv2.resize(np.clip(c - .85, 0, 6), (W // 4, H // 4), interpolation=cv2.INTER_AREA); g = sum(cv2.GaussianBlur(q, (0, 0), r * s) for r in (3, 9, 26)); c = c + cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR) * bloom
    y, x = np.mgrid[0:H, 0:W].astype(np.float32); v = 1 - vig * np.clip(((x / W - .5) ** 2 * 1.3 + (y / H - .5) ** 2 * 1.5) * 1.9, 0, 1); c = c * v[..., None]; c = aces(c * .82); c = np.clip(c, 0, 1) ** (1 / 2.2); c = c + np.random.default_rng(seed).normal(0, grain, (H, W, 1)).astype(np.float32); return (np.clip(c, 0, 1)[..., ::-1] * 255 + .5).astype(np.uint8)
