# lens.py - a cinema lens after the render (30 Dec 2026): blurry backgrounds from the depth picture, warm haze, rain, snow and dust that know what is in front of them.
#   from lens import *;  z = depth('z_0003.exr');  img = lens(img, z, foc=6.0, ap=12)          img = float 0..1 (RGB), ap = blur radius in pixels far away
#   haze(img, z, a, b, col, k);  C = Cam(rec, W, H);  img = rain(img, z, C, T, ...), snow(...), dust(...)
import numpy as np, cv2, math
def depth(f, W=1080, H=1920):
    import OpenEXR; q = OpenEXR.File(f); z = next(v.pixels for p in q.parts for k, v in p.channels.items() if 'Depth' in k); z = np.minimum(z.astype(np.float32), 4000.0)
    return cv2.resize(z, (W, H), interpolation=cv2.INTER_NEAREST)
def _disc(r):
    n = int(math.ceil(r)); y, x = np.mgrid[-n:n + 1, -n:n + 1]; k = np.clip(r + .5 - np.hypot(x, y), 0, 1).astype(np.float32); return k / k.sum()
def _blur(a, r):
    if r < 1: return a
    if r <= 5: return cv2.filter2D(a, -1, _disc(r), borderType=cv2.BORDER_REPLICATE)
    s = 2 if r <= 11 else 4; h, w = a.shape[:2]; b = cv2.resize(a, (w // s, h // s), interpolation=cv2.INTER_AREA); b = cv2.filter2D(b, -1, _disc(r / s), borderType=cv2.BORDER_REPLICATE); return cv2.resize(b, (w, h), interpolation=cv2.INTER_LINEAR)
def lens(img, z, foc, ap, near=1.0, tol=0.0):
    """foc = what is sharp, ap = blur radius (pixels) of things far away; tol = distance around foc that stays sharp"""
    if ap < .8: return img
    d = np.sign(z - foc) * np.maximum(0, np.abs(z - foc) - tol); c = np.clip(ap * d / np.maximum(z, .05), -ap * near, ap); c = cv2.GaussianBlur(c, (3, 3), 0); L0 = np.clip(img, 0, 1) ** 2.2; L = L0 * (1 + 1.5 * np.clip(img.max(2, keepdims=True) - .80, 0, .2)); out = L0.copy(); R = [r for r in (1.5, 3, 5, 8, 12, 17, 24) if r < ap] + [ap]; prev, pr = L0, 0.0
    for r in R:
        w = np.clip(c / (r * .55), 0, 1)[..., None]; q = _blur(np.concatenate([L * w, w], 2), r); B = q[..., :3] / np.maximum(q[..., 3:], 1e-3); B = np.where(q[..., 3:] > .004, B, L); m = (c > pr)[..., None]; k = np.clip((c - pr) / (r - pr), 0, 1)[..., None]; out = np.where(m, prev * (1 - k) + B * k, out); prev, pr = B, r
    if near > 0 and (c < -1.2).any():
        w = np.clip((-c - .6) / 2.5, 0, 1)[..., None]; r = float(min(ap * near, max(2, np.percentile(-c[c < -1.2], 80)))); q = _blur(np.concatenate([L * w, w], 2), r); a = np.clip(q[..., 3:], 0, 1); out = out * (1 - a) + q[..., :3]
    return np.clip(out, 0, 1.6) ** (1 / 2.2)
def haze(img, z, a, b, col, k):
    f = np.clip((z - a) / max(1e-3, b - a), 0, 1)[..., None] * k; return img * (1 - f) + np.array(col, np.float32) * f
class Cam:
    """rec = dict(m = 16 numbers of the camera matrix, lens = mm) written by the events pass"""
    def __init__(s, rec, W=1080, H=1920):
        M = np.array(rec['m'], float).reshape(4, 4); s.R = M[:3, :3]; s.p = M[:3, 3]; s.f = rec['lens'] / 36.0 * max(W, H); s.W, s.H = W, H
    def to(s, P):
        q = (np.asarray(P, float) - s.p) @ s.R; d = -q[..., 2]; k = s.f / np.maximum(d, 1e-3); return np.stack([s.W / 2 + q[..., 0] * k, s.H / 2 - q[..., 1] * k, d], -1)
def _free(z, x, y, d, W, H):
    xi, yi = np.clip(x.astype(int), 0, W - 1), np.clip(y.astype(int), 0, H - 1); return (x > -40) & (x < W + 40) & (y > -60) & (y < H + 60) & (d > .5) & (z[yi, xi] > d)
def rain(img, z, C, T, box=((-14, 14), (-14, 14), (0, 12)), n=2600, v=19.0, wind=(1.2, 0), dry=None, k=.55, L=.045, seed=3, col=(.80, .88, 1.0)):
    """dry(P) -> True where no rain falls (under an umbrella)"""
    r = np.random.default_rng(seed).random((n, 4)); B = np.array(box, float); S = B[:, 1] - B[:, 0]; P = B[:, 0] + r[:, :3] * S; vz = v * (.85 + .3 * r[:, 3]); h = np.mod(P[:, 2] - vz * T - B[2, 0], S[2]) + B[2, 0]; P[:, 2] = h; P[:, 0] += wind[0] * (B[2, 1] - h) / v * 1.0; P[:, 1] += wind[1] * (B[2, 1] - h) / v
    Q = P.copy(); Q[:, 2] += vz * L; Q[:, 0] -= wind[0] * L; ok = np.ones(n, bool)
    if dry is not None: ok &= ~dry(P)
    a, b = C.to(P), C.to(Q); ok &= _free(z, (a[:, 0] + b[:, 0]) / 2, (a[:, 1] + b[:, 1]) / 2, a[:, 2], C.W, C.H) & (a[:, 2] > 1.2); lay = np.zeros((C.H, C.W), np.float32)
    for i in np.where(ok)[0]: w = max(1, min(4, int(round(11.0 / a[i, 2])))); g = min(1.0, .35 + 2.6 / a[i, 2]) * (.6 + .4 * r[i, 3]); cv2.line(lay, (int(a[i, 0] * 8), int(a[i, 1] * 8)), (int(b[i, 0] * 8), int(b[i, 1] * 8)), float(g), w, cv2.LINE_AA, 3)
    lay = np.clip(lay * k, 0, 1)[..., None]; return img * (1 - lay * .75) + np.array(col, np.float32) * lay
def splashes(img, z, C, T, area, zg=0.0, n=260, per=.34, k=.6, dry=None, seed=5):
    r = np.random.default_rng(seed).random((n, 5)); u = np.mod(T / per + r[:, 2], 1); c = np.floor(T / per + r[:, 2]); f = lambda a: np.mod(np.sin(a * 12.9898 + c * 78.233) * 43758.5453, 1); X = area[0] + (area[1] - area[0]) * f(r[:, 0] * 50); Y = area[2] + (area[3] - area[2]) * f(r[:, 1] * 70); P = np.stack([X, Y, np.full(n, zg + .02)], -1); ok = np.ones(n, bool)
    if dry is not None: ok &= ~dry(P)
    a = C.to(P); b = C.to(P + np.array([.0, .35, 0])); ok &= _free(z + .25, a[:, 0], a[:, 1], a[:, 2], C.W, C.H) & (a[:, 2] > 1.5); lay = np.zeros((C.H, C.W), np.float32)
    for i in np.where(ok)[0]: s = C.f / a[i, 2]; R = .05 + .22 * u[i]; fl = max(.10, min(1, abs(b[i, 1] - a[i, 1]) / (s * .35 + 1e-6))); cv2.ellipse(lay, (int(a[i, 0] * 8), int(a[i, 1] * 8)), (max(4, int(R * s * 8)), max(3, int(R * s * fl * 8))), 0, 0, 360, float((1 - u[i]) * .8), max(1, int(9 / a[i, 2])), cv2.LINE_AA, 3)
    lay = np.clip(lay * k, 0, 1)[..., None]; return img * (1 - lay * .6) + np.array((.82, .90, 1.0), np.float32) * lay
def snow(img, z, C, T, box=((-14, 14), (-14, 14), (-2, 12)), n=900, v=1.5, wind=(.5, .2), size=.05, foc=8.0, ap=10.0, k=.95, seed=8, col=(.96, .98, 1.0), dry=None):
    r = np.random.default_rng(seed).random((n, 6)); B = np.array(box, float); S = B[:, 1] - B[:, 0]; P = r[:, :3] * S; P += np.array([wind[0], wind[1], -v]) * T * (.7 + .6 * r[:, 3:4]); P[:, 0] += .35 * np.sin(T * 1.4 + r[:, 4] * 20); P[:, 1] += .25 * np.cos(T * 1.1 + r[:, 5] * 20); P = np.mod(P, S) + B[:, 0]; a = C.to(P); ok = _free(z, a[:, 0], a[:, 1], a[:, 2], C.W, C.H) & (a[:, 2] > max(.9, .28 * foc)); ok &= ~dry(P) if dry is not None else True
    small = np.zeros((C.H, C.W), np.float32); big = np.zeros((C.H // 2, C.W // 2), np.float32)
    for i in np.where(ok)[0]:
        d = a[i, 2]; R = size * (.6 + .8 * r[i, 3]) * C.f / d; co = min(30, ap * abs(d - foc) / d); q = R + co; al = max(.07, min(1, (R / q) ** 1.5 * 1.15))
        if q < 6: cv2.circle(small, (int(a[i, 0] * 8), int(a[i, 1] * 8)), max(6, int(q * 8)), float(al), -1, cv2.LINE_AA, 3)
        else: l = np.zeros_like(big); cv2.circle(l, (int(a[i, 0] * 4), int(a[i, 1] * 4)), int(q * 4), float(al), -1, cv2.LINE_AA, 3); big = 1 - (1 - big) * (1 - l)
    lay = 1 - (1 - np.clip(cv2.GaussianBlur(small, (3, 3), 0), 0, 1)) * (1 - cv2.resize(cv2.GaussianBlur(big, (3, 3), 0), (C.W, C.H))); lay = np.clip(lay * k, 0, 1)[..., None]; return img * (1 - lay) + np.array(col, np.float32) * lay
def dust(img, z, C, T, box, n=140, k=.5, col=(1.0, .86, .55), seed=2, foc=5.0, ap=14.0, size=.012): return snow(img, z, C, T, box, n, -.05, (.10, .06), size, foc, ap, k, seed, col)
def hfog(img, z, C, ground=-6.6, H=6.0, dens=.010, col=(.10, .15, .25), T=0.0, far=260.0, wisps=.5, seed=3):
    """fog that lies on the ground: thick below, thin above (31 Dec 2026); C = Cam"""
    h, w = z.shape; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); d = np.stack([(xx - w / 2) / C.f, -(yy - h / 2) / C.f, -np.ones_like(xx)], -1); zz = np.minimum(z, far); dw = d @ np.asarray(C.R, np.float32).T; dz = dw[..., 2]; L = np.sqrt((d ** 2).sum(-1)); z0 = float(C.p[2]) - ground; z1 = z0 + dz * zz; e = lambda q: np.exp(-np.clip(q, -.5 * H, 40 * H) / H); I = np.where(np.abs(dz * zz) > 1e-3, H * (e(z0) - e(z1)) / np.where(np.abs(dz) > 1e-6, dz, 1e-6), zz * e(z0)) * L
    if wisps:
        P = np.asarray(C.p, np.float32)[None, None, :2] + dw[..., :2] * np.minimum(zz, 90)[..., None] * .55; r = np.random.default_rng(seed); n = np.zeros((h, w), np.float32)
        for k in range(5): a = r.uniform(0, 6.28); f = .06 * 1.7 ** k; n += np.sin((P[..., 0] * math.cos(a) + P[..., 1] * math.sin(a)) * f + z1 * .10 * (k + 1) + T * (.25 + .12 * k) + r.uniform(0, 6)) / 1.6 ** k
        I = I * (1 + wisps * .5 * np.clip(n, -1.6, 1.6))
    f = np.clip(1 - np.exp(-dens * I), 0, .985)[..., None]; return img * (1 - f) + np.array(col, np.float32) * f
_SKY = {}
def nightsky(u, z, C, to, col=(.105, .140, .205), dark=(.012, .018, .034), wide=.62, k=1.0, T=0.0, far=900.0, seed=4):
    """torn clouds with a moon behind them; to = a point far away in the direction of the glow; only where nothing stands (31 Dec 2026)"""
    H, W = z.shape; m = np.clip((z - far * .9) / (far * .1), 0, 1).astype(np.float32)
    if m.max() < .01: return u
    if seed not in _SKY:
        r = np.random.default_rng(seed); n = np.zeros((512, 1024), np.float32)
        for q in range(6): a, b = 4 * 2 ** q, 8 * 2 ** q; g = r.normal(0, 1, (a, b)).astype(np.float32); g = np.concatenate([g, g[:, :1]], 1); n += cv2.resize(g, (1024, 512), interpolation=cv2.INTER_CUBIC) / 1.75 ** q
        n = (n - n.min()) / np.ptp(n); _SKY[seed] = np.clip((n - .34) / .42, 0, 1)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); d = np.stack([(xx - W / 2) / C.f, -(yy - H / 2) / C.f, -np.ones_like(xx)], -1) @ np.asarray(C.R, np.float32).T; d /= np.linalg.norm(d, axis=-1, keepdims=True); g = np.asarray(to, float) - np.asarray(C.p, float); g /= np.linalg.norm(g); a = np.arccos(np.clip(d @ g.astype(np.float32), -1, 1)); glow = np.exp(-(a / wide) ** 2 * 1.4)[..., None]
    az = (np.arctan2(d[..., 0], d[..., 1]) / (2 * math.pi) + .5 + T * .0016) % 1.0; el = np.clip(.5 - d[..., 2] * .9, 0, 1); n = cv2.remap(_SKY[seed], (az * 1023).astype(np.float32), (el * 511).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)[..., None]
    s = np.array(dark, np.float32) * (.5 + .8 * n) + np.array(col, np.float32) * glow * (.30 + 1.15 * n) * k; return u * (1 - m[..., None]) + (u * .4 + s) * m[..., None]
