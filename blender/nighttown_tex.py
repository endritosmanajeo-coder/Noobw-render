# nighttown_tex.py - 23 Dec 2026: all painted pictures of nighttown.py, made with numpy and OpenCV when the town is built (nothing is stored on the disk).
#   plaster(), granite(), wood(), slate() = small seamless detail pictures (grey);  facade(...) = one old house front with stains, water marks and bare bricks (RGBA, A = how wet)
#   windows() = 24 rooms behind lit windows;  signs() = hand painted DO NOT PULL boards;  street_paint(...) = circles on the cobbles;  sky(moon) = night clouds;  smoke(), ground_map()
# Every picture is uint8, top row first.
import math, random
from functools import lru_cache
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

PI = math.pi
FONTS = '/home/claude/assets/fonts/'
hx = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
sm = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


@lru_cache(None)
def noise(n=1024, beta=1.8, lo=1, hi=400, seed=0, ax=1.0, ay=1.0):
    """seamless noise, mean 0, spread 1; lo..hi = waves per picture; ax, ay stretch it"""
    r = np.random.default_rng(seed); fx = np.fft.rfftfreq(n, 1 / n)[None] * ax; fy = np.fft.fftfreq(n, 1 / n)[:, None] * ay; f = np.hypot(fx, fy); f[0, 0] = 1
    a = np.where((f >= lo) & (f <= hi), f ** (-beta / 2 - .5), 0); s = np.fft.rfft2(r.standard_normal((n, n)).astype(np.float32)) * a; q = np.fft.irfft2(s, (n, n)).astype(np.float32); return (q - q.mean()) / q.std()


def crop(a, h, w, r):
    """random piece (h, w) out of a seamless picture"""
    n = a.shape[0]; y, x = r.integers(n), r.integers(n); return a[np.arange(y, y + h) % n][:, np.arange(x, x + w) % n]


def u8(a): return np.clip(a, 0, 255).astype(np.uint8)
def blur(a, s): return cv2.GaussianBlur(a, (0, 0), s)


def lines(n, k, seed, L=(80, 400), wig=.35, w=1):
    """thin cracks that run over the edge of a seamless picture"""
    r = random.Random(seed); im = np.zeros((n, n), np.uint8)
    for _ in range(k):
        x, y, a = r.uniform(0, n), r.uniform(0, n), r.uniform(0, 6.3); P = []
        for _ in range(int(r.uniform(*L) / 9)): P.append((x, y)); a += r.gauss(0, wig); x += 9 * math.cos(a); y += 9 * math.sin(a)
        P = np.array(P, np.float32)
        for ox in (-n, 0, n):
            for oy in (-n, 0, n): cv2.polylines(im, [((P + (ox, oy)) * 16).astype(np.int32)], False, 255, w, cv2.LINE_AA, 4)
    return im.astype(np.float32) / 255


# ---------------------------------------------------------------- seamless details
def plaster(n=1024):
    a = 142 + 17 * noise(n, 2.2, 2, 60, 1) + 12 * noise(n, 1.0, 30, 300, 2) + 13 * noise(n, 1.6, 4, 90, 3, 1.0, .35); pit = noise(n, 0.2, 40, 160, 4); a -= 60 * np.clip(pit - 2.35, 0, 1); a -= 70 * blur(lines(n, 16, 5), .7); a -= 34 * blur(lines(n, 46, 6, (30, 160), .6), .6); return u8(a)
def granite(n=512):
    a = 140 + 16 * noise(n, 1.8, 2, 40, 11) + 20 * noise(n, .3, 40, 250, 12); g = noise(n, .2, 50, 200, 13); a += 42 * np.clip(g - 1.5, 0, 1.2) - 48 * np.clip(-g - 1.6, 0, 1.2); return u8(a)
def wood(n=512):
    """grain runs along x"""
    y = np.arange(n)[:, None] + 8 * noise(n, 2.4, 1, 6, 21, .5, 1.0); s = np.sin(2 * PI * y * 13 / n); return u8(140 + 26 * np.sign(s) * np.abs(s) ** .7 + 20 * noise(n, .8, 6, 220, 22, 9.0, 1.0) + 12 * noise(n, 1.4, 2, 50, 23, 4.0, 1.0) - 60 * np.clip(noise(n, .6, 12, 200, 24, 14.0, 1.0) - 2.1, 0, 1))
def slate(n=512):
    a = 138 + 17 * noise(n, 1.8, 2, 60, 31, 1, .5) + 13 * noise(n, .5, 40, 220, 32); l = noise(n, 1.3, 6, 60, 33); return u8(a + 46 * sm(l, 1.45, 1.9) - 26 * sm(-l, 1.5, 2.1))


# ---------------------------------------------------------------- an old house front
def bricks(h, w, p, seed, c1='#7d4a3a', c2='#5f382f', mo='#6d655c'):
    """rows of old bricks, p pixels per unit (one brick = 0.95 x 0.36)"""
    r = np.random.default_rng(seed); bw, bh = .95 * p, .36 * p; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); xx = xx + 1.6 * crop(noise(1024, 2, 2, 60, 41), h, w, r); yy = yy + 1.3 * crop(noise(1024, 2, 2, 60, 42), h, w, r)
    j = np.floor(yy / bh); u = xx / bw + .5 * (j % 2); i = np.floor(u); fx = np.minimum(u - i, 1 - u + i) * bw; fy = np.minimum(yy / bh - j, 1 - yy / bh + j) * bh; e = np.minimum(fx, fy) / p; t = r.random((int(h / bh) + 3, int(w / bw) + 4)).astype(np.float32); q = t[j.astype(int), i.astype(int) + 1]
    c = hx(c1) * q[..., None] + hx(c2) * (1 - q[..., None]); c = c * (.82 + .34 * np.modf(q * 7.31)[0])[..., None]; c *= (1 + .10 * crop(noise(1024, .8, 20, 300, 43), h, w, r))[..., None]; k = sm(e, .018, .045)[..., None]; return c * k + hx(mo) * .72 * (1 - k)


def facade(W, H, holes=(), seed=1, c1='#c9ab7c', c2='#b08f62', old='#8c8a7a', p=36, brick=.5, drips=(), damp=1.0, beams=()):
    """W x H units. holes = [(x0, x1, z0, z1)] windows and doors (x from -W/2), drips = extra places (x, z, width, length) where water runs down"""
    r = np.random.default_rng(seed); h, w = int(H * p), int(W * p); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); X = xx / p - W / 2; Z = H - yy / p
    n1 = crop(noise(1024, 2.4, 1, 40, 51), h, w, r); n2 = crop(noise(1024, 1.7, 5, 200, 52), h, w, r); n3 = crop(noise(1024, .6, 40, 400, 53), h, w, r)
    k = sm(n1 + .5 * n2, -1.1, 1.1)[..., None]; c = hx(c1) * k + hx(c2) * (1 - k); wet = .25 + .08 * n2
    # an older colour under the paint
    o = sm(crop(noise(1024, 2.0, 2, 120, 54), h, w, r) + .35 * n2, 1.15, 1.32); rim = np.clip(blur(o, 1.6) - o, 0, 1); c = c * (1 - .72 * o[..., None]) + hx(old) * .72 * o[..., None]; c *= (1 - .45 * rim)[..., None]
    c *= (1 + .045 * n3 + .05 * n2)[..., None]
    # bare bricks where the plaster fell off
    if brick > 0:
        m = np.full((h, w), -9.0, np.float32)
        for _ in range(r.integers(2, 5)):
            s = r.choice([-1, 1]); cx = s * W / 2 * r.uniform(.55, 1.0) if r.random() < .75 else r.uniform(-.4, .4) * W; cz = r.uniform(.0, .30) * H if r.random() < .6 else r.uniform(.3, .95) * H; a, b = r.uniform(.7, 2.2) * brick ** .5, r.uniform(.6, 1.7) * brick ** .5; m = np.maximum(m, 1 - ((X - cx) / a) ** 2 - ((Z - cz) / b) ** 2)
        m = m + .50 * n2 + .32 * n1; bm = sm(m, .30, .36); sh = np.clip(blur(bm, 2.2) * 1.5 - bm, 0, 1); c = c * (1 - bm[..., None]) + bricks(h, w, p, seed) * bm[..., None]; up = np.roll(bm, 3, 0); c *= (1 - .55 * np.clip(bm - up, 0, 1) - .20 * sh * (1 - bm))[..., None]; c += (26 * np.clip(up - bm, 0, 1))[..., None]
    # water that runs down: under sills, under the eaves, under every beam end
    col = np.interp(np.arange(w), np.arange(0, w + 3, 2), np.abs(r.standard_normal(w // 2 + 2 if (w + 3) % 2 == 0 else (w + 4) // 2))[:len(np.arange(0, w + 3, 2))]).astype(np.float32); col = .55 * col + .45 * blur(np.abs(r.standard_normal((1, w))).astype(np.float32), 3)[0]; run = np.zeros((h, w), np.float32)
    def drip(x, z, wd, L, k_):
        a = np.exp(-(np.abs(X - x) / wd) ** 2.6); d = z - Z; run[:] = np.maximum(run, k_ * a * (d > 0) * np.exp(-np.clip(d, 0, None) / L) * np.clip(col * (1.2 - .15 * d), 0, 1.6))
    for x0, x1, z0, z1 in holes:
        for x in (x0 - .15, x1 + .15): drip(x + r.uniform(-.1, .1), z0 - .25, r.uniform(.16, .34), r.uniform(1.6, 4.2), r.uniform(.6, 1.0))
        drip((x0 + x1) / 2, z0 - .3, (x1 - x0) * .55, r.uniform(.5, 1.3), .55)
    for x, z, wd, L in drips: drip(x, z, wd, L, 1.0)
    for x in np.arange(-W / 2, W / 2, .8): drip(x + r.uniform(-.4, .4), H, r.uniform(.2, .6), r.uniform(.6, 3.2), r.uniform(.25, .75))
    run = np.clip(run * (1 + .25 * n2), 0, 1); c = c * (1 - .66 * run[..., None]) + hx('#22281f') * .30 * run[..., None]; wet += .55 * run
    # dirt that climbs up from the wet street, green at the foot
    d = Z / (2.6 * damp + .001) + .35 * n1 + .16 * n2; k = sm(-d, -1.0, -.15); c = c * (1 - .60 * k[..., None]) + hx('#2b3328') * .28 * k[..., None]; e = np.exp(-((d - 1.05) / .10) ** 2); c += (15 * e)[..., None]; wet += .5 * k
    g = sm(n2 + .6 * n1, .9, 1.9) * sm(-Z, -3.4 * damp, -.3); c = c * (1 - .5 * g[..., None]) + hx('#4c5f34') * .5 * g[..., None]
    c *= (1 - .32 * sm(Z, H - 1.3, H))[..., None]                                                 # dark under the roof
    for x0, x1, z0, z1 in holes: q = np.maximum(np.maximum(x0 - X, X - x1), np.maximum(z0 - Z, Z - z1)); c *= (1 - .28 * np.exp(-np.clip(q, 0, None) / .22))[..., None]
    return np.dstack([u8(c), u8(255 * np.clip(wet, 0, 1))])


# ---------------------------------------------------------------- rooms behind the windows
CW, CH = 256, 384
def _glow(im, x, y, rad_, col, k): yy, xx = np.mgrid[0:im.shape[0], 0:im.shape[1]].astype(np.float32); d = np.hypot(xx - x, yy - y); im += (k * np.exp(-(d / rad_) ** 1.35))[..., None] * hx(col); return im
def _sil(im, draw, k=.35, soft=1.6, col=None):
    """a dark shape in the room"""
    m = Image.new('L', (im.shape[1], im.shape[0]), 0); draw(ImageDraw.Draw(m)); a = blur(np.asarray(m, np.float32) / 255, soft)[..., None]; return im * (1 - a * (1 - k)) + (0 if col is None else a * hx(col))
def _folds(w, h, n, seed, sway=6):
    r = np.random.default_rng(seed); x = np.arange(w, dtype=np.float32)[None] + sway * np.sin(np.arange(h, dtype=np.float32)[:, None] / h * 3 + seed); p = x / w * n * 2 * PI; return .74 + .20 * np.sin(p + r.uniform(0, 6)) + .10 * np.sin(2.3 * p + 1.1) + .05 * np.sin(5.1 * p)
def room(kind, seed):
    r = random.Random(seed); w, h = CW, CH; pal = [('#ffc978', '#c8702a'), ('#ffb65c', '#a9501d'), ('#ffdca0', '#d38b44'), ('#ff9d4c', '#7c3317'), ('#ffe7bd', '#d9a765'), ('#f7b26e', '#8e4a2c')][seed % 6]; t = np.linspace(0, 1, h, dtype=np.float32)[:, None, None] ** .85; im = np.broadcast_to(hx(pal[0]) * (1 - t) + hx(pal[1]) * t, (h, w, 3)).copy(); x0 = r.uniform(.25, .75) * w
    im *= (1 + .035 * np.sin(np.arange(w) / w * r.choice((7, 9, 12)) * 2 * PI))[None, :, None]                         # striped wallpaper
    if kind == 'lamp': _glow(im, x0, 120, 105, '#ffe9c0', .62); im = _sil(im, lambda d: d.line([(x0, 0), (x0, 70)], fill=255, width=3), .4, 1); sh = Image.new('L', (w, h), 0); ImageDraw.Draw(sh).polygon([(x0 - 20, 68), (x0 + 20, 68), (x0 + 44, 108), (x0 - 44, 108)], fill=255); a = blur(np.asarray(sh, np.float32) / 255, 1.5)[..., None]; im = im * (1 - a) + hx('#fff3d6') * a
    elif kind == 'table': y = 232; _glow(im, x0, y, 95, '#ffeccb', .62); im = _sil(im, lambda d: (d.rectangle([0, 330, w, h], fill=255), d.rectangle([x0 - 5, 262, x0 + 5, 330], fill=255), d.ellipse([x0 - 20, 318, x0 + 20, 334], fill=255)), .28, 2); sh = Image.new('L', (w, h), 0); ImageDraw.Draw(sh).polygon([(x0 - 22, 206), (x0 + 22, 206), (x0 + 42, 264), (x0 - 42, 264)], fill=255); a = blur(np.asarray(sh, np.float32) / 255, 1.5)[..., None]; im = im * (1 - a) + hx('#fff0cc') * a
    elif kind == 'shelf':
        def b(d):
            for y in (120, 200, 280): d.rectangle([20, y, w - 20, y + 7], fill=255); x = 30; [None for _ in ()]
            for y in (120, 200, 280):
                x = 28
                while x < w - 40: ww = r.randint(8, 20); hh = r.randint(26, 58); d.rectangle([x, y - hh, x + ww, y], fill=r.randint(130, 235)); x += ww + r.choice((1, 2, 2, 14))
        im = _sil(im, b, .42, 1.3); _glow(im, w * .5, 40, 120, '#ffe2b0', .35)
    elif kind == 'cat': _glow(im, w * .3, 130, 120, '#ffe4b8', .45); im = _sil(im, lambda d: (d.ellipse([132, 268, 214, 392], fill=255), d.ellipse([146, 222, 206, 280], fill=255), d.polygon([(149, 244), (152, 202), (175, 228)], fill=255), d.polygon([(203, 244), (200, 202), (178, 228)], fill=255), d.line([(208, 372), (236, 350), (240, 300)], fill=255, width=13, joint='curve')), .06, 1.2)
    elif kind == 'man': _glow(im, w * .5, 150, 130, '#ffe8c4', .50); im = _sil(im, lambda d: (d.ellipse([92, 118, 164, 212], fill=255), d.rectangle([112, 196, 146, 240], fill=255), d.polygon([(40, 400), (54, 262), (104, 232), (152, 232), (202, 262), (216, 400)], fill=255)), .07, 2.4)
    elif kind == 'plant':
        def b(d):
            d.polygon([(100, 384), (92, 318), (164, 318), (156, 384)], fill=255)
            for i in range(15): a = -PI / 2 + (i - 7) * .19; L = r.uniform(80, 150); x1, y1 = 128 + L * math.cos(a) * .8, 322 + L * math.sin(a); mx, my = 128 + L * .5 * math.cos(a), 322 + L * .62 * math.sin(a); d.line([(128, 322), (mx, my), (x1, y1 + 22 * abs(i - 7) / 7)], fill=255, width=4, joint='curve'); [d.ellipse([q[0] - 9, q[1] - 6, q[0] + 9, q[1] + 6], fill=255) for q in ((mx, my), (x1, y1 + 22 * abs(i - 7) / 7), ((mx + x1) / 2, (my + y1) / 2))]
        im = _sil(im, b, .16, 1.2, '#1c2408'); _glow(im, w * .75, 90, 90, '#ffe9c0', .4)
    elif kind == 'picture': im = _sil(im, lambda d: (d.rectangle([58, 96, 150, 176], fill=255), d.rectangle([170, 120, 214, 176], fill=200)), .45, 1.2); im = _sil(im, lambda d: (d.rectangle([0, 292, w, 300], fill=255), d.rectangle([30, 300, 40, 384], fill=255), d.rectangle([200, 300, 210, 384], fill=255)), .35, 1.8); _glow(im, 100, 30, 110, '#fff0cf', .5)
    elif kind == 'stairs': im = _sil(im, lambda d: [d.rectangle([i * 32, 360 - i * 34, w, 372 - i * 34], fill=235) for i in range(9)], .5, 1.6); _glow(im, 60, 90, 110, '#ffe6b8', .5)
    elif kind == 'tv': im = im * .30; _glow(im, w * .55, 260, 150, '#9fd0ff', .75)
    elif kind == 'dim': im = im * .42; _glow(im, x0, 300, 80, '#ffb060', .45)
    cur = r.choice(['#c4553a', '#e7d9b8', '#6d8a6a', '#d9a24a', '#8c4a55', '#e9e2cf', '#5d7285'])
    m = r.random(); half = kind in ('dim', 'tv') and r.random() < .5
    if kind != 'none':
        cw = int(w * r.uniform(.17, .30)); lo = r.uniform(.55, 1.0)
        for q in (0, 1):
            f = _folds(cw, h, r.choice((3, 4)), seed * 7 + q)[..., None]; y = np.arange(h, dtype=np.float32)[:, None] / h; x = np.arange(cw, dtype=np.float32)[None] / cw; x = x if q == 0 else 1 - x; edge = 1.0 - .55 * np.exp(-((y - .62) / .16) ** 2) if m < .6 else np.ones_like(y); k = sm(edge - x, -.02, .03)[..., None] * (.92 if kind != 'man' else .9); s = slice(0, cw) if q == 0 else slice(w - cw, w); lit_ = im[:, s].mean((0, 1)) / 255; c = hx(cur) * f * (.40 + .75 * lit_); im[:, s] = im[:, s] * (1 - k) + c * k
        if m > .45: f = _folds(w, 54, 11, seed + 3, 2)[..., None]; im[:54] = im[:54] * .12 + hx(cur) * f * .80
    if r.random() < .30 and kind not in ('cat', 'man', 'plant'): y0 = int(h * .56); f = _folds(w, h - y0, 14, seed + 5, 2)[..., None]; k = .62; im[y0:] = im[y0:] * (1 - k) + (im[y0:].mean((0, 1)) * .35 + hx('#f3e6cc') * .62) * f * k * 1.05; im[y0 - 3:y0 + 2] *= .45
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); v = np.minimum(np.minimum(xx, w - xx) / 26, np.minimum(yy, h - yy) / 26); im *= (.62 + .38 * np.clip(v, 0, 1))[..., None]; im *= (1 - .16 * sm(-yy, -40, 0))[..., None]; return u8(im)
ROOMS = ['lamp', 'table', 'shelf', 'picture', 'plant', 'lamp', 'cat', 'table', 'dim', 'picture', 'man', 'lamp', 'stairs', 'shelf', 'tv', 'table', 'plant', 'dim', 'lamp', 'picture', 'table', 'shelf', 'man', 'lamp']
def windows():
    """6 x 4 rooms; cell(i) = uv rectangle"""
    A = np.zeros((CH * 4, CW * 6, 3), np.uint8)
    for i, k in enumerate(ROOMS): A[(i // 6) * CH:(i // 6 + 1) * CH, (i % 6) * CW:(i % 6 + 1) * CW] = room(k, i + 1)
    return A
def cell(i, pad=.012): c, r = i % 6, i // 6; return (c + pad) / 6, 1 - (r + 1 - pad) / 4, (c + 1 - pad) / 6, 1 - (r + pad) / 4


def shopwin(kind, seed=1, w=512, h=384):
    """what stands behind a big shop window at night"""
    r = random.Random(seed); t = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]; im = np.broadcast_to(hx('#ffce86') * (1 - t) + hx('#b2622a') * t, (h, w, 3)).copy()
    for x in (w * .22, w * .72): _glow(im, x, 40, 130, '#fff0cf', .55)
    def b(d):
        for y in (128, 250, 372):
            d.rectangle([0, y, w, y + 12], fill=255); x = 14
            while x < w - 40:
                q = r.randint(32, 62); e = r.randint(34, 84)
                if kind == 'clock': d.ellipse([x, y - q, x + q, y], fill=230); d.ellipse([x + 7, y - q + 7, x + q - 7, y - 7], fill=60); d.line([(x + q / 2, y - q / 2), (x + q / 2, y - q + 13)], fill=255, width=3); d.line([(x + q / 2, y - q / 2), (x + q * .72, y - q * .4)], fill=255, width=3)
                elif kind == 'bread': d.ellipse([x, y - e * .5, x + q * 1.3, y + 4], fill=200); [d.line([(x + q * (.3 + .28 * j), y - e * .44), (x + q * (.4 + .28 * j), y - 8)], fill=90, width=4) for j in range(3)]; q *= 1.3
                else: d.rectangle([x + q * .3, y - e, x + q * .7, y], fill=225); d.ellipse([x, y - e * .55, x + q, y], fill=225)
                x += q + r.randint(6, 26)
    im = _sil(im, b, .34, 1.1); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); v = np.minimum(np.minimum(xx, w - xx) / 34, np.minimum(yy, h - yy) / 34); return u8(im * (.55 + .45 * np.clip(v, 0, 1))[..., None])


# ---------------------------------------------------------------- hand painted letters
_e = [(.5 + .42 * math.cos(a), .5 + .5 * math.sin(a)) for a in np.linspace(-1.9, 4.6, 14)]
ABC = {'D': [[(.12, 0), (.1, 1)], [(.0, .03), (.5, .03), (.84, .28), (.86, .66), (.55, .95), (.02, .99)]], 'O': [_e], 'N': [[(.1, 1), (.1, 0)], [(.1, 0), (.86, 1)], [(.86, 1), (.88, 0)]], 'T': [[(0, .03), (1, 0)], [(.5, 0), (.52, 1)]], 'P': [[(.12, 1), (.1, 0)], [(.02, .03), (.55, .0), (.84, .22), (.62, .5), (.12, .54)]], 'U': [[(.1, 0), (.1, .62), (.3, .96), (.62, .97), (.86, .62), (.88, 0)]], 'L': [[(.12, 0), (.1, .98), (.82, .95)]], '!': [[(.5, 0), (.46, .66)], [(.46, .93), (.47, .95)]]}
def brush(text, w, h, box, size, seed, drips=True, thick=.16):
    """alpha picture (h, w): the words painted with a wide wet brush; box = (x, y, width) of the line, size = height of a letter"""
    r = random.Random(seed); m = np.zeros((h, w), np.float32); x, y, width = box; adv = {c: (.55 if c == '!' else .45 if c == ' ' else .86) for c in set(text)}; tot = sum(adv[c] + .16 for c in text) - .16; sx = min(size * 1.0, width / tot); x += (width - tot * sx) / 2; ends = []; th = size * thick
    for c in text:
        cw = adv[c] * sx; oy = r.uniform(-.04, .04) * size; sl = r.uniform(-.05, .05); hh = size * r.uniform(.94, 1.06)
        for st in ABC.get(c, []):
            p = np.array(st, np.float32) + np.array([[r.uniform(-.03, .03), r.uniform(-.025, .025)] for _ in st]); q = np.linspace(0, len(p) - 1, 60); P = np.stack([np.interp(q, np.arange(len(p)), p[:, k]) for k in (0, 1)], 1); K = np.ones(9) / 9
            if len(p) > 2: P = np.stack([np.convolve(np.pad(P[:, k], 4, 'edge'), K, 'valid') for k in (0, 1)], 1)
            P = np.stack([x + P[:, 0] * cw + sl * (P[:, 1] - .5) * hh, y + oy + P[:, 1] * hh], 1)
            for i in range(59): cv2.line(m, tuple(int(v * 8) for v in P[i]), tuple(int(v * 8) for v in P[i + 1]), 1.0, max(1, int(th * (1.08 - .22 * i / 59 + .05 * math.sin(i * .5)))), cv2.LINE_AA, 3)
            ends.append(P[np.argmax(P[:, 1])]); ends.append(P[r.randrange(60)])
        x += cw + .16 * sx
    rg = np.random.default_rng(seed); n = crop(noise(1024, .6, 12, 260, 61, .16, 1.0), h, w, rg); m = np.clip(m, 0, 1) * (1 - .55 * sm(n, 1.05, 1.7)); e = blur(crop(noise(1024, 1.2, 20, 200, 62), h, w, rg), .8); m = sm(blur(m, 1.0) + .10 * e, .38, .62)
    if drips:
        for p in ends:
            if r.random() < .42:
                L = size * r.uniform(.12, .75); a = th * r.uniform(.10, .18)
                for i in range(int(L)): cv2.circle(m, (int((p[0] + .4 * math.sin(i * .05)) * 8), int((p[1] + th * .35 + i) * 8)), int(a * 8 * (1 - .35 * i / L)), 1.0, -1, cv2.LINE_AA, 3)
                cv2.circle(m, (int(p[0] * 8), int((p[1] + th * .35 + L) * 8)), int(a * 8 * 1.45), 1.0, -1, cv2.LINE_AA, 3)
    return np.clip(m, 0, 1)
def planks(w, h, n, seed, c1, c2, paint=None, wear=1.2):
    r = np.random.default_rng(seed); g = crop(noise(1024, .8, 6, 240, 63, .10, 1.0), h, w, r); g2 = crop(noise(1024, 1.9, 2, 60, 64, .4, 1.0), h, w, r); c = np.zeros((h, w, 3), np.float32); ph = h / n
    for i in range(n): a, b = int(i * ph), int((i + 1) * ph); k = r.uniform(.78, 1.14); c[a:b] = (hx(c1) * .5 + hx(c2) * .5) * k
    c *= (1 + .16 * g + .10 * g2)[..., None]
    if paint: m = sm(-g - .5 * g2, -wear, -wear + .45)[..., None]; c = c * (1 - m) + hx(paint) * (1 + .03 * g + .05 * g2)[..., None] * m
    y = np.arange(h) % ph; e = np.minimum(y, ph - y); c *= (.30 + .70 * np.clip(e / 4.5, 0, 1))[:, None, None]
    for i in range(n):
        for x in (w * .055, w * .945):
            for q in (.3, .72): cv2.circle(c, (int(x), int((i + q) * ph)), 6, (38, 34, 34), -1, cv2.LINE_AA); cv2.ellipse(c, (int(x), int((i + q) * ph) + 16), (4, 14), 0, 0, 360, tuple(float(v) for v in hx('#6d4128') * .8), -1, cv2.LINE_AA)
    return c
SW, SH = 768, 512
def signs():
    """3 x 2 boards: 0 white boards, red letters - 1 wood, white letters - 2 yellow, black - 3 white, red, crooked - 4 red, white letters - 5 a hand on a rope, crossed out"""
    out = []
    for i, (n, c1, c2, paint, ink, wear) in enumerate(((3, '#6e5640', '#8b6d4d', '#efe8d6', '#c3201b', 1.5), (3, '#7c5b3c', '#5d422c', None, '#f1ead8', 0), (2, '#6e5640', '#8b6d4d', '#e9b52c', '#1b1a1d', 1.4), (4, '#6e5640', '#83684b', '#e6e1d3', '#b81b19', 1.0), (3, '#6e5640', '#8b6d4d', '#b2261f', '#f5eedb', 1.3), (3, '#6e5640', '#8b6d4d', '#efe8d6', '#c3201b', 1.5))):
        c = planks(SW, SH, n, 70 + i, c1, c2, paint, wear)
        if i < 5:
            a = brush('DO NOT', SW, SH, (50, 62, SW - 100), 158, 80 + i, thick=.20) if i != 3 else brush('DO NOT', SW, SH, (54, 44, SW - 108), 150, 83, thick=.17)
            b = brush('PULL!' if i in (1, 3) else 'PULL', SW, SH, (60, 278, SW - 120), 172 if i != 3 else 188, 90 + i, thick=.21); a = np.maximum(a, b)
        else:
            m = Image.new('L', (SW, SH), 0); d = ImageDraw.Draw(m); d.line([(384, 26), (390, 486)], fill=255, width=30)                       # the rope, a fist around it, a big cross
            d.rounded_rectangle([296, 196, 476, 330], 46, fill=255); d.line([(290, 300), (150, 420)], fill=255, width=74); [d.line([(312, y), (468, y - 6)], fill=0, width=7) for y in (228, 262, 296)]; dark = np.asarray(m, np.float32) / 255; c = c * (1 - .93 * blur(dark, 1.2)[..., None]) + hx('#1d1b20') * .93 * blur(dark, 1.2)[..., None]; m = Image.new('L', (SW, SH), 0); d = ImageDraw.Draw(m); d.ellipse([152, 24, 616, 488], outline=255, width=38); d.line([(220, 92), (548, 420)], fill=255, width=38); a = blur(np.asarray(m, np.float32) / 255, 1.2); a *= 1 - .4 * sm(crop(noise(1024, .6, 12, 260, 61, .16, 1.0), SH, SW, np.random.default_rng(5)), 1.0, 1.7)
        c = c * (1 - .95 * a[..., None]) + hx(ink) * .95 * a[..., None] * (1 + .06 * crop(noise(1024, .8, 6, 240, 63, .10, 1.0), SH, SW, np.random.default_rng(i)))[..., None]
        r = np.random.default_rng(40 + i); q = crop(noise(1024, 1.8, 2, 90, 65), SH, SW, r); st = crop(noise(1024, .5, 8, 200, 66, 1.0, .06), SH, SW, r); c *= (1 - .22 * sm(q, .4, 1.8) - .16 * sm(st, .8, 2.0))[..., None]; yy = np.arange(SH, dtype=np.float32)[:, None, None] / SH; c *= 1.04 - .16 * yy; out.append(u8(c))
    return np.vstack([np.hstack(out[:3]), np.hstack(out[3:])])
def sign_cell(i): c, r = i % 3, i // 3; return c / 3, 1 - (r + 1) / 2, (c + 1) / 3, 1 - r / 2


def posters():
    """4 x 1 sheets of old paper: the town rule, a lost umbrella, a dance evening, a ladder for sale (no brands)"""
    W, H = 300, 420; out = []; f = lambda s, n='PatrickHand-Regular.ttf': ImageFont.truetype(FONTS + n, s)
    def ln(d, y, s, z, col='#2a2430', n='PatrickHand-Regular.ttf'): d.text((W / 2, y), s, font=f(z, n), fill=col, anchor='mm')
    for i in range(4):
        im = Image.new('RGB', (W, H), ('#e9dcbc', '#e2d6c0', '#d9b46a', '#dfe0d2')[i]); d = ImageDraw.Draw(im)
        if i == 0: d.rectangle([12, 12, W - 13, H - 13], outline='#8f1d1a', width=6); ln(d, 58, 'TOWN RULE', 46, '#8f1d1a'); ln(d, 112, 'No. 1', 40); d.line([(W / 2, 140), (W / 2, 292)], fill='#17151b', width=9); d.polygon([(W / 2 + 4, 250), (W / 2 + 52, 262), (W / 2 + 40, 304), (W / 2 + 2, 280)], fill='#b3221d'); ln(d, 328, 'NEVER PULL', 44); ln(d, 374, 'THE ROPE', 44)
        if i == 1: ln(d, 56, 'LOST', 62, '#8f1d1a'); d.pieslice([70, 110, 230, 270], 180, 360, fill='#33507e'); d.line([(150, 190), (150, 300), (172, 312), (186, 296)], fill='#2a2430', width=7, joint='curve'); ln(d, 344, 'my umbrella', 38); ln(d, 384, '(it went UP)', 32)
        if i == 2: d.ellipse([60, 90, 240, 270], fill='#f3e4b4'); d.ellipse([100, 76, 262, 240], fill='#d9b46a'); ln(d, 50, 'NIGHT DANCE', 42, '#3d2147'); ln(d, 312, 'Saturday', 44, '#3d2147'); ln(d, 362, 'bring a hat', 34, '#3d2147')
        if i == 3: ln(d, 50, 'FOR SALE', 48); [d.line([(x, 90), (x - 14, 300)], fill='#6d4a2d', width=9) for x in (118, 190)]; [d.line([(116 - k * 1.7, 114 + k * 28), (188 - k * 1.7, 114 + k * 28)], fill='#6d4a2d', width=8) for k in range(7)]; ln(d, 336, 'very long', 38); ln(d, 378, 'ladder', 38)
        a = np.asarray(im, np.float32).copy(); r = np.random.default_rng(i); a *= (1 + .05 * crop(noise(1024, 1.8, 2, 200, 71), H, W, r) - .20 * sm(crop(noise(1024, .5, 8, 200, 66, 1.0, .06), H, W, r), .7, 2.0))[..., None]; out.append(u8(a))
    return np.hstack(out)
def icons():
    """5 x 1 pictures for the iron signs over the doors: key, boot, bread, clock, fish"""
    N = 256; out = []
    for i, bg in enumerate(('#27414a', '#5a2f24', '#3d4a2c', '#2c2f4d', '#214a4c')):
        im = Image.new('RGB', (N, N), bg); d = ImageDraw.Draw(im); c = '#e8c069'; d.rectangle([8, 8, N - 9, N - 9], outline=c, width=7)
        if i == 0: d.ellipse([44, 84, 124, 172], outline=c, width=20); d.line([(120, 128), (214, 128)], fill=c, width=20); d.line([(180, 128), (180, 168)], fill=c, width=17); d.line([(207, 128), (207, 160)], fill=c, width=17)
        if i == 1: d.polygon([(84, 44), (146, 44), (146, 150), (206, 168), (212, 208), (80, 208)], fill=c); d.rectangle([76, 44, 154, 64], fill='#fff0c4')
        if i == 2: d.ellipse([34, 78, 222, 188], fill=c); [d.line([(78 + 42 * k, 92), (96 + 42 * k, 150)], fill='#7d4a22', width=11) for k in range(3)]
        if i == 3: d.ellipse([44, 44, 212, 212], fill=c); d.ellipse([60, 60, 196, 196], fill='#f7edcf'); d.line([(128, 128), (128, 78)], fill='#22202a', width=11); d.line([(128, 128), (162, 146)], fill='#22202a', width=11)
        if i == 4: d.ellipse([38, 88, 176, 176], fill=c); d.polygon([(160, 132), (224, 84), (212, 132), (224, 180)], fill=c); d.ellipse([66, 116, 82, 132], fill='#22202a')
        a = np.asarray(im, np.float32); r = np.random.default_rng(20 + i); a = a * (1 - .35 * sm(crop(noise(1024, 1.4, 4, 200, 73), N, N, r), .9, 1.9) + .05 * crop(noise(1024, .8, 10, 300, 74), N, N, r))[..., None]; out.append(u8(a))
    return np.hstack(out)
def clock_face(n=640, hh=11.0, mm=56):
    im = Image.new('RGB', (n, n), '#10151c'); d = ImageDraw.Draw(im); c = n / 2; d.ellipse([6, 6, n - 6, n - 6], fill='#2c2a26'); d.ellipse([24, 24, n - 24, n - 24], fill='#ffe3a6'); d.ellipse([56, 56, n - 56, n - 56], outline='#5a3a1c', width=5)
    f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', 62) if False else None
    for i in range(60): a = i * PI / 30; r0, r1 = (c - 62, c - 34) if i % 5 == 0 else (c - 50, c - 36); d.line([(c + r0 * math.sin(a), c - r0 * math.cos(a)), (c + r1 * math.sin(a), c - r1 * math.cos(a))], fill='#3a2413', width=9 if i % 5 == 0 else 4)
    ro = ['XII', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI']
    for i, s in enumerate(ro):                                                       # Roman figures drawn as strokes, feet to the middle
        L = Image.new('L', (170, 90), 0); e = ImageDraw.Draw(L); x = 0; W = {'I': 20, 'V': 46, 'X': 46}; tot = sum(W[q] for q in s); x = 85 - tot / 2
        for q in s:
            if q == 'I': e.line([(x + 10, 10), (x + 10, 80)], fill=255, width=11)
            if q == 'V': e.line([(x + 6, 10), (x + 23, 80)], fill=255, width=11); e.line([(x + 40, 10), (x + 23, 80)], fill=255, width=6)
            if q == 'X': e.line([(x + 6, 10), (x + 40, 80)], fill=255, width=11); e.line([(x + 40, 10), (x + 6, 80)], fill=255, width=6)
            x += W[q]
        L = L.rotate(-i * 30, expand=True, resample=Image.BICUBIC); R = c - 108; px, py = c + R * math.sin(i * PI / 6), c - R * math.cos(i * PI / 6); im.paste('#33200f', (int(px - L.width / 2), int(py - L.height / 2)), L)
    def hand(a, l, w0): s_, c_ = math.sin(a), math.cos(a); p = [(-w0, 40), (-w0 * .7, -l * .7), (-w0 * 1.5, -l * .74), (0, -l), (w0 * 1.5, -l * .74), (w0 * .7, -l * .7), (w0, 40)]; d.polygon([(c + x * c_ - y * s_, c + x * s_ + y * c_) for x, y in p], fill='#1c120c')
    hand((hh % 12 + mm / 60) * PI / 6, c * .52, 11); hand(mm * PI / 30, c * .80, 8); d.ellipse([c - 20, c - 20, c + 20, c + 20], fill='#1c120c'); a = np.asarray(im, np.float32); yy, xx = np.mgrid[0:n, 0:n]; q = np.hypot(xx - c, yy - c * 1.05) / c; a = a * (1.08 - .34 * q ** 2)[..., None]; a *= (1 - .14 * sm(crop(noise(1024, 1.8, 2, 90, 65), n, n, np.random.default_rng(1)), .5, 2))[..., None]; return u8(a)


# ---------------------------------------------------------------- paint on the street, sky, smoke, hills
def street_paint(marks, x0, x1, y0, y1, p=36, seed=3):
    """marks = [(kind, x, y, radius, colour, turn)], kind 'ring', 'dash', 'cross', 'words'. Picture: x to the right, y up"""
    w, h = int((x1 - x0) * p), int((y1 - y0) * p); rgb = np.zeros((h, w, 3), np.uint8); al = np.zeros((h, w), np.float32); rn = np.random.default_rng(seed)
    for kind, x, y, r, col, turn in marks:
        R = int((r + .9) * p) if kind != 'words' else int(r * 1.05 * p); n = 2 * R; m = np.zeros((n, n), np.float32); yy, xx = np.mgrid[0:n, 0:n].astype(np.float32); dx, dy = (xx - R) / p, (R - yy) / p; q = np.hypot(dx, dy); a = np.arctan2(dy, dx) + turn; wob = r * (1 + .025 * np.sin(3 * a + x) + .015 * np.sin(7 * a + y)); band = .17
        if kind in ('ring', 'dash'):
            m = sm(-np.abs(q - wob), -band, -band + .05)
            if kind == 'dash': m *= sm(np.abs(((a * 7 / PI) % 2) - 1), .30, .36)
        if kind == 'cross': u, v = dx * math.cos(turn) + dy * math.sin(turn), -dx * math.sin(turn) + dy * math.cos(turn); m = np.maximum(sm(-np.abs(u - v), -.26, -.20), sm(-np.abs(u + v), -.26, -.20)) * (q < r)
        if kind == 'words': a_ = np.maximum(brush('DO NOT', n, n, (n * .06, n * .24, n * .88), n * .22, int(x * 7 + y), False, .19), brush('PULL', n, n, (n * .10, n * .54, n * .80), n * .24, int(x * 5 + y), False, .19)); M = cv2.getRotationMatrix2D((R, R), math.degrees(turn), 1); m = cv2.warpAffine(a_.astype(np.float32), M, (n, n))
        wear = crop(noise(1024, 1.2, 10, 300, 81), n, n, rn) + .7 * crop(noise(1024, 1.8, 2, 40, 82), n, n, rn); m = np.clip(m, 0, 1) * (.35 + .65 * sm(-wear, -.75, .35)); cx, cy = int((x - x0) * p), int((y1 - y) * p); a0, b0, a1, b1 = max(0, cy - R), max(0, cx - R), min(h, cy + R), min(w, cx + R)
        if a1 <= a0 or b1 <= b0: continue
        s = m[a0 - cy + R:a1 - cy + R, b0 - cx + R:b1 - cx + R]; k = s > al[a0:a1, b0:b1]; al[a0:a1, b0:b1] = np.maximum(al[a0:a1, b0:b1], s); rgb[a0:a1, b0:b1][k] = hx(col)
    k = cv2.dilate(rgb, np.ones((5, 5), np.uint8)); rgb = np.where(rgb.max(2, keepdims=True) > 0, rgb, k); return np.dstack([rgb, u8(al * 255)])


def sky(moon, w=1024, h=512):
    """round picture of the night: thick clouds lit from behind by the moon, a paler strip over the hills"""
    v, u = np.mgrid[0:h, 0:w].astype(np.float32); el = (.5 - (v + .5) / h) * PI; az = -((u + .5) / w - .5) * 2 * PI; dx, dy, dz = np.cos(el) * np.cos(az), np.cos(el) * np.sin(az), np.sin(el); mo = np.asarray(moon, float); mo /= np.linalg.norm(mo); c = np.clip(dx * mo[0] + dy * mo[1] + dz * mo[2], -1, 1)
    z = np.maximum(dz, .035); px, py = dx / z * 150, dy / z * 150; L = 1400.0; n = 1024; N1, N2 = noise(n, 2.6, 1, 120, 91), noise(n, 2.0, 3, 300, 92); g = lambda N, s, o: cv2.remap(N, ((px * s + o) % n).astype(np.float32), ((py * s + o) % n).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    q = g(N1, n / L, 100) + .45 * g(N2, n / L * 1.7, 300); fade = sm(dz, .02, .22); d = sm(q * fade, -1.3, 1.4)                                    # 0 = thin cloud (moon shines through), 1 = thick
    halo = np.exp(-(np.arccos(c) / .42) ** 1.5); wide = np.exp(-(np.arccos(c) / 1.15) ** 2); dark, mid, lite = hx('#0f1d2c') / 255, hx('#2a4356') / 255, hx('#a9c4d2') / 255; srgb = lambda x: x ** 2.2
    col = srgb(dark)[None, None] * (.55 + .7 * wide[..., None]) + srgb(mid)[None, None] * ((1 - d) * (.38 + 1.05 * wide))[..., None] + srgb(lite)[None, None] * (halo * (.16 + .62 * (1 - d) ** 1.6))[..., None]
    hz = np.exp(-np.abs(dz) / .10); col += srgb(hx('#3a5a66') / 255)[None, None] * (hz * (.35 + .9 * wide))[..., None]; lo = sm(-dz, 0, .06)[..., None]; col = col * (1 - lo) + srgb(hx('#121c1f') / 255)[None, None] * lo; return u8(255 * np.clip(col, 0, 1) ** (1 / 2.2))


def smoke(n=256):
    """RGBA puff for chimney smoke"""
    r = np.random.default_rng(3); yy, xx = np.mgrid[0:n, 0:n].astype(np.float32) / n - .5; q = np.hypot(xx, yy) * 2; a = np.clip(1 - q ** 1.7, 0, 1) * (.62 + .30 * crop(noise(512, 2.2, 2, 60, 95), n, n, r)); a *= sm(1 - q, 0, .35); return np.dstack([np.full((n, n, 3), 255, np.uint8), u8(255 * np.clip(a, 0, 1))])


def ground_map(n=1024):
    """grass and fields on the hills, seen from above"""
    a = noise(n, 2.2, 2, 80, 101); b = noise(n, 1.0, 40, 400, 102); k = sm(a, -1, 1)[..., None]; c = hx('#38492f') * k + hx('#4d4a33') * (1 - k); c *= (1 + .10 * b + .05 * a)[..., None]; return u8(c)


# ---------------------------------------------------------------- walls of stone and brick (A = height, for relief), seamless
def _rows(n, unit, rh, lw, seed, c, mo, gap, rough_=.10, tone=.30):
    """courses of stones: rh = (min, max) height, lw = (min, max) length in units; the picture is `unit` units wide"""
    r = np.random.default_rng(seed); p = n / unit; hs = []
    while sum(hs) < unit: hs.append(r.uniform(*rh))
    hs = np.array(hs) * unit / sum(hs); ys = np.concatenate([[0], np.cumsum(hs)]) * p; wx, wy = 2.2 * noise(1024, 2.2, 2, 40, 201)[:n, :n], 2.2 * noise(1024, 2.2, 2, 40, 202)[:n, :n]; yy, xx = np.mgrid[0:n, 0:n].astype(np.float32); xx = (xx + wx) % n; yy = (yy + wy) % n; j = np.clip(np.searchsorted(ys, yy, 'right') - 1, 0, len(hs) - 1); e = np.minimum(yy - ys[j], ys[j + 1] - yy); val = np.zeros((n, n), np.float32); cid = np.zeros((n, n), np.float32)
    for i in range(len(hs)):
        ls = []
        while sum(ls) < unit: ls.append(r.uniform(*lw))
        xs = np.concatenate([[0], np.cumsum(np.array(ls) * unit / sum(ls))]) * p; o = r.uniform(0, n); m = j == i; q = (xx[m] + o) % n; k = np.clip(np.searchsorted(xs, q, 'right') - 1, 0, len(ls) - 1); e[m] = np.minimum(e[m], np.minimum(q - xs[k], xs[k + 1] - q)); t, u = r.random(len(ls)).astype(np.float32), r.random(len(ls)).astype(np.float32); val[m] = t[k]; cid[m] = u[k]
    e = e / p; k = sm(e, gap * .5, gap * 1.5)[..., None]; n1, n2 = noise(1024, 1.7, 4, 200, 203)[:n, :n], noise(1024, .6, 40, 400, 204)[:n, :n]; C = np.stack([hx(q) for q in c]); idx = np.minimum((cid * len(c)).astype(int), len(c) - 1); col = C[idx] * (1 - tone / 2 + tone * val)[..., None] * (1 + rough_ * n1 + .06 * n2)[..., None]; col = col * k + hx(mo) * (1 + .1 * n2)[..., None] * (1 - k); ht = 60 + 120 * sm(e, 0, gap * 2.8) + 26 * val + 12 * n1 + 7 * n2; return np.dstack([u8(col), u8(ht)])
def ashlar(n=1024): return _rows(n, 9.0, (.62, 1.05), (.9, 2.1), 211, ('#7d7a70', '#6f6f69', '#8a8272', '#66686a', '#7f7463'), '#3b3a36', .05)
def brickwall(n=1024): return _rows(n, 7.2, (.36, .36), (.86, .98), 212, ('#7a4636', '#6a3b31', '#83503c', '#5b3733', '#6f4a3c'), '#57504a', .035, .12, .34)
def ripple(n=512): return u8(128 + 40 * noise(n, 1.6, 4, 40, 221))
def wetmap(n=512): return u8(128 + 45 * noise(n, 2.4, 2, 40, 231))
