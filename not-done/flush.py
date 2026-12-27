# flush.py - one flush from the inside, slow motion. every value of the engine as a curve over the seconds of the clip
import sys, time, math, os, subprocess; sys.path.insert(0, '/home/claude/p46'); from nd import *
DUR, FPS = 8.0, 24
def C(t, *k):
    """soft curve through (second, value) points"""
    if t <= k[0][0]: return k[0][1]
    for (a, x), (b, y) in zip(k, k[1:]):
        if t < b: u = (t - a) / (b - a); return x + (y - x) * u * u * (3 - 2 * u)
    return k[-1][1]
def Li(t, *k): return float(np.interp(t, [a for a, _ in k], [b for _, b in k]))
def state(t):
    tl = C(t, (1.0, 6.95), (3.7, 4.72), (4.2, 4.72), (7.9, 6.6)); sn = min(.90, max(.0, (7.19 - tl) / 1.32)); lev = C(t, (1.15, 2.17), (2.25, 2.95), (2.5, 2.92), (4.15, 1.22), (4.5, 1.30), (7.8, 1.98))
    f1 = Li(t, (1.75, 3.0), (2.0, 4.2), (2.3, 6.2), (2.75, 11.6)) if t < 5.0 else 0; f0 = Li(t, (4.05, .5), (4.3, 2.4), (4.6, 5.0), (5.0, 12.)); on = 1.75 < t < 5.0
    hu = C(t, (1.15, 2.17), (1.8, 2.45), (4.25, 2.45), (4.55, 1.25), (4.7, 1.34), (7.8, 1.98)); go = C(t, (1.0, 0), (1.5, 1), (3.4, 1), (3.9, 0)); siph = C(t, (2.2, 0), (2.7, 1), (4.1, 1), (4.7, .0))
    return dict(time=t * .55, tlev=tl, arm=math.asin(sn), flap=C(t, (.85, 0), (1.05, 1.15), (3.3, 1.15), (3.75, 0)), lev=lev, hu=hu, f0=f0 if on else 9, f1=f1 if on else 0, film=C(t, (1.35, 0), (1.7, .55), (1.95, .8), (2.76, .8), (2.86, 0)), rim=go * .95 + C(t, (3.9, 0), (4.4, .34), (7.4, .34), (8, .2)), foam=max(go * .85, siph * .8, C(t, (4.0, 0), (4.4, .55), (6.0, .0))),
                wav=.012 + .055 * go + .03 * C(t, (3.9, 0), (4.4, 1), (6.4, 0)), flow=5.4 * max(0, t - 2.0) + 1.2 * max(0, t - 2.4) ** 1.5, splash=C(t, (2.55, 0), (2.75, .34), (4.7, .34), (5.3, 0)), slev=C(t, (2.5, -.55), (3.4, -.12), (4.9, -.12), (7, -.5)))
def cam(t):
    u = C(t, (0, 0), (2.4, 1), (5.2, 2), (8, 3)); k = [(9., 8.5, 30., .0, 1.3, -.6, 29.), (4.5, 5.2, 22.5, .15, 2.55, -.4, 24.), (-3.2, 3.2, 20.5, -.35, 1.5, -.4, 24.), (-7.5, 7.0, 30., .0, 1.5, -.6, 28.)]
    # one smooth path through the four views
    T = np.array([0, 2.4, 5.2, 8.0]); A = np.array(k); m = np.zeros_like(A); m[1:-1] = (A[2:] - A[:-2]) / (T[2:] - T[:-2])[:, None]; i = int(np.clip(np.searchsorted(T, t) - 1, 0, 2)); h = T[i + 1] - T[i]; s = np.clip((t - T[i]) / h, 0, 1); q = (2 * s ** 3 - 3 * s * s + 1) * A[i] + (s ** 3 - 2 * s * s + s) * h * m[i] + (-2 * s ** 3 + 3 * s * s) * A[i + 1] + (s ** 3 - s * s) * h * m[i + 1]; return dict(zip(('cx', 'cy', 'cz', 'tx', 'ty', 'tz', 'fov'), map(float, q)), tmin=max(4., math.hypot(q[0] - q[3], q[2] - q[5]) - 9.))
def frame(t, W, H, aa): o, _ = raw(W, H, aa, **state(t), **cam(t)); return finish(o, seed=int(t * 1000))
if __name__ == '__main__':
    if sys.argv[1] == 'sheet': ts = [float(x) for x in sys.argv[2].split(',')]; f = [frame(t, 360, 640, 3) for t in ts]; [cv2.putText(i, f'{t:.2f}', (8, 26), 0, .8, (255, 255, 255), 2) for i, t in zip(f, ts)]; n = 5; f += [np.zeros_like(f[0])] * (-len(f) % n); cv2.imwrite('f/sheet.png', np.vstack([np.hstack(f[i:i + n]) for i in range(0, len(f), n)]))
    if sys.argv[1] == 'go':
        a, b = int(sys.argv[2]), int(sys.argv[3]); [cv2.imwrite(f'f/fl_{k:04d}.jpg', frame(k / FPS, 1080, 1920, 4), [cv2.IMWRITE_JPEG_QUALITY, 96]) for k in range(a, b) if not os.path.exists(f'f/fl_{k:04d}.jpg')]
