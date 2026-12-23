# between.py - 23 Dec 2026: every second picture is not rendered but made out of its two neighbours (before the air is added, so rain, clouds and fog stay real in every picture).
#   import between; mid = between.mid(A, B)      A, B = (rgb linear, dist from air.grab) of picture i-1 and i+1  ->  the same pair for picture i
import cv2, numpy as np
_d = None
def _grey(rgb): x = np.minimum(np.asarray(rgb), 8.0) @ np.array((.25, .65, .10), np.float32); x = x / (x + .10); return (np.clip(x, 0, 1) * 255).astype(np.uint8)
def flows(a, b):
    global _d
    if _d is None: _d = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); _d.setFinestScale(0); _d.setPatchSize(8); _d.setPatchStride(3); _d.setVariationalRefinementIterations(5)
    return _d.calc(a, b, None), _d.calc(b, a, None)
def _half(f):
    """flow a->b seen from the middle: the arrow that belongs to the pixel where it is at half time"""
    H, W = f.shape[:2]; X, Y = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32)); g = f.copy()
    for _ in range(3): g = cv2.remap(f, X - .5 * g[..., 0], Y - .5 * g[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return X, Y, g
def mid(A, B, dist_class=None):
    (ra, da), (rb, db) = A, B; ga, gb = _grey(ra), _grey(rb); fab, fba = flows(ga, gb); X, Y, f = _half(fab); _, _, g = _half(fba)
    w = lambda im, q, s, m=cv2.INTER_CUBIC: cv2.remap(im, X + s * q[..., 0], Y + s * q[..., 1], m, borderMode=cv2.BORDER_REPLICATE)
    A3, B3 = np.ascontiguousarray(ra, np.float32), np.ascontiguousarray(rb, np.float32); a, b = np.maximum(w(A3, f, -.5), 0), np.maximum(w(B3, g, -.5), 0); ta, tb = a / (a + .1), b / (b + .1); e = cv2.GaussianBlur(np.abs(ta - tb).max(2), (0, 0), 1.2)                    # where the two do not agree something was hidden before: take the one whose arrows fit together
    ca = cv2.GaussianBlur(np.linalg.norm(f + w(fba, f, .5, cv2.INTER_LINEAR), axis=2), (0, 0), 1.5); cb = cv2.GaussianBlur(np.linalg.norm(g + w(fab, g, .5, cv2.INTER_LINEAR), axis=2), (0, 0), 1.5); k = np.clip((e - .04) / .10, 0, 1); wa = .5 * (1 - k) + k * (cb + .05) / (ca + cb + .10); wa = wa[..., None].astype(np.float32); out = np.ascontiguousarray(a * wa + b * (1 - wa), np.float32)
    H, W = e.shape; n = max(8, W // 45); mid.score = float(np.percentile(cv2.blur(np.minimum(np.abs(ta - tb).max(2), .5) * (np.minimum(ca, cb) > .6), (n, n))[::4, ::4], 99.7)); mid.move = float(np.percentile(np.linalg.norm(fab, axis=2)[::8, ::8], 98)) * 720 / W
    D, E = np.asarray(da, np.float32), np.asarray(db, np.float32); d = np.where(wa[..., 0] >= .5, w(D, f, -.5, cv2.INTER_NEAREST), w(E, g, -.5, cv2.INTER_NEAREST)).astype(np.float32); r = d.view(type(da)) if isinstance(da, np.ndarray) and type(da) is not np.ndarray else d
    if getattr(da, 'cov', None) is not None: r.cov = np.ascontiguousarray(np.clip(w(np.ascontiguousarray(da.cov, np.float32), f, -.5, cv2.INTER_LINEAR) * wa[..., 0] + w(np.ascontiguousarray(db.cov, np.float32), g, -.5, cv2.INTER_LINEAR) * (1 - wa[..., 0]), 0, 1), np.float32); r.env = np.ascontiguousarray(np.maximum(w(np.ascontiguousarray(da.env, np.float32), f, -.5, cv2.INTER_LINEAR) * wa + w(np.ascontiguousarray(db.env, np.float32), g, -.5, cv2.INTER_LINEAR) * (1 - wa), 0), np.float32)
    return out, r
