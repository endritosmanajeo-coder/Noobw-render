# letters.py - 27 Dec 2026: the comic lettering of the living comic (free fonts Bangers, Luckiest Guy, Bowlby One; drawn with cairo).
# Sprites are float32 pictures (h, w, 4), colour already multiplied with alpha, rgb 0..1. Screens are float rgb pictures 0..1 like in ink.py. Positions are pixels, x, y = middle.
#   word(text, size, fill, outline, shadow, skew, arc, ...) -> sprite          box(text, size) -> yellow caption box       boom(text, size) -> letters in a spiky burst      stamp(text, size) -> red rubber stamp
#   place(im, sprite, x, y, scale, rot, alpha) -> im                            slam(im, sprite, t, x, y, ...) -> im (t = seconds since it starts)
#   name_card(im, t, 'IRON MAN', 'AUG 1939', '1963', t2=.6)                     caption(im, words, t) with words = [(word, start, end), ...] in seconds
import os, math, shutil, subprocess, functools
import numpy as np, cv2, cairocffi as C
W, H = 1080, 1920
FD = '/home/claude/p44/fonts/'
def _fonts():
    d = os.path.expanduser('~/.fonts'); os.makedirs(d, exist_ok=True); new = False
    for f in os.listdir(FD):
        if f.endswith('.ttf') and not os.path.exists(f'{d}/{f}'): shutil.copy(FD + f, d); new = True
    if new: subprocess.run(['fc-cache', '-f', d], check=False)
_fonts()
def rgb(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
def _np(s):
    b = np.ndarray((s.get_height(), s.get_width(), 4), np.uint8, bytearray(s.get_data())).astype(np.float32) / 255; return b[..., [2, 1, 0, 3]].copy()
def _path(c, text, size, font, track, skew, arc, lead):
    """all letters as one path, middle at 0, bent (arc = how high the middle is, in letter heights) and leaning (skew)"""
    c.select_font_face(font); c.set_font_size(size); out = []; lines = text.split('\n'); y = 0
    for l in lines:
        c.new_path(); x = 0
        for ch in l: c.move_to(x, y); c.text_path(ch); x += c.text_extents(ch)[4] + track * size
        w = x - track * size; p = [(t, list(q)) for t, q in c.copy_path()]; c.new_path()
        for t, q in p: out.append((t, [v - (w / 2 if i % 2 == 0 else 0) for i, v in enumerate(q)]))
        y += size * lead
    xs = [q[i] for t, q in out for i in range(0, len(q), 2)]; ys = [q[i] for t, q in out for i in range(1, len(q), 2)]; cy = (min(ys) + max(ys)) / 2; hw = max(1, max(map(abs, xs))); res = []
    for t, q in out:
        r = []
        for i in range(0, len(q), 2): x, y = q[i], q[i + 1] - cy; r += [x - skew * y, y - arc * size * (1 - (x / hw) ** 2) + arc * size * .5]
        res.append((t, r))
    return res
def _draw(c, p):
    c.new_path()
    for t, q in p: (c.move_to if t == 0 else c.line_to if t == 1 else c.curve_to if t == 2 else lambda *a: c.close_path())(*q)
def _ext(p): xs = [v for t, q in p for v in q[0::2]]; ys = [v for t, q in p for v in q[1::2]]; return min(xs), min(ys), max(xs), max(ys)
def _lin(y0, y1, *st):
    g = C.LinearGradient(0, y0, 0, y1)
    for a, h in st: g.add_color_stop_rgb(a, *rgb(h))
    return g
@functools.lru_cache(256)
def word(text, size=170, fill='#ffd22e', outline='#0b0812', shadow='#c4162a', skew=.10, arc=0.0, low=None, font='Bangers', track=.015, stroke=.13, deep=.11, rim='#ffffff', lead=.92, dots=True):
    """big comic letters: 3D side (shadow), thick ink outline, colour running from fill to low, printed dots, thin light edge. rim=None = without the white outside line"""
    s = C.ImageSurface(C.FORMAT_ARGB32, 8, 8); c = C.Context(s); p = _path(c, text, size, font, track, skew, arc, lead); x0, y0, x1, y1 = _ext(p); m = size * (stroke + deep + .14); w, h = int(x1 - x0 + 2 * m + size * deep), int(y1 - y0 + 2 * m + size * deep); s = C.ImageSurface(C.FORMAT_ARGB32, w, h); c = C.Context(s); c.translate(m - x0, m - y0); c.set_line_join(C.LINE_JOIN_ROUND)
    d = size * deep
    if rim: _draw(c, p); [(c.save(), c.translate(d * a, d * a), _draw(c, p), c.set_source_rgb(*rgb(rim)), c.set_line_width(size * (stroke * 2 + .085)), c.stroke(), c.restore()) for a in (0, .5, 1)]
    for i in range(int(d), -1, -2): c.save(); c.translate(i, i); _draw(c, p); c.set_source_rgb(*rgb(outline)); c.set_line_width(size * stroke * 2 * .92); c.stroke(); c.restore()
    if shadow:
        for i in range(int(d * .86), 0, -1): c.save(); c.translate(i, i); _draw(c, p); c.set_source_rgb(*rgb(shadow)); c.set_line_width(size * stroke * .55); c.stroke_preserve(); c.fill(); c.restore()
    _draw(c, p); c.set_source_rgb(*rgb(outline)); c.set_line_width(size * stroke * 1.25); c.stroke(); low = low or fill; _draw(c, p); c.set_source(_lin(y0, y1, (0, fill), (.45, fill), (1, low))); c.fill()
    if dots:
        c.save(); _draw(c, p); c.clip(); r0 = size * .034; st = size * .072; y = y0 + (y1 - y0) * .48; k = 0; c.set_source_rgba(1, 1, 1, .0)
        while y < y1 + st:
            u = (y - y0 - (y1 - y0) * .48) / max(1, (y1 - y0) * .52); x = x0 - st + (k % 2) * st / 2
            while x < x1 + st: c.new_sub_path(); c.arc(x, y, r0 * min(1.25, .25 + u), 0, 6.2832); x += st
            y += st * .5; k += 1
        c.set_source_rgba(*rgb(shadow or outline), .36); c.fill(); c.restore()
    c.save(); _draw(c, p); c.clip(); c.translate(size * .018, size * .022); _draw(c, p); c.set_source_rgba(1, 1, 1, .75); c.set_line_width(size * .022); c.stroke(); c.restore()
    return _np(s)
@functools.lru_cache(256)
def box(text, size=64, fill='#ffe04a', ink='#0b0812', font='Bangers', pad=.32, track=.04, tilt=0.0, edge=.085):
    """caption box of a comic: flat colour, ink frame, small hard shadow"""
    s = C.ImageSurface(C.FORMAT_ARGB32, 8, 8); c = C.Context(s); p = _path(c, text, size, font, track, .06, 0, .95); x0, y0, x1, y1 = _ext(p); q = size * pad; e = size * edge; sh = size * .13; w, h = x1 - x0 + 2 * q, y1 - y0 + 2 * q * .8; s = C.ImageSurface(C.FORMAT_ARGB32, int(w + 4 * e + sh + 8), int(h + 4 * e + sh + 8)); c = C.Context(s); c.translate(2 * e + 2, 2 * e + 2)
    k = size * .05; R = [(0, k), (w, -k * .4), (w + k * .6, h - k * .3), (-k * .5, h + k * .5)]
    def quad(dx=0): c.new_path(); [(c.move_to if i == 0 else c.line_to)(a + dx, b + dx) for i, (a, b) in enumerate(R)]; c.close_path()
    c.set_line_join(C.LINE_JOIN_MITER); quad(sh); c.set_source_rgb(*rgb(ink)); c.set_line_width(e * 2); c.stroke_preserve(); c.fill(); quad(); c.set_line_width(e * 2.4); c.stroke_preserve(); c.set_source(_lin(0, h, (0, fill), (.6, fill), (1, fill))); c.fill(); c.translate(q - x0, q * .8 - y0); _draw(c, p); c.set_source_rgb(*rgb(ink)); c.fill(); return _np(s)
@functools.lru_cache(64)
def boom(text, size=190, fill='#ffe04a', burst='#ff3b1f', edge='#ffffff', spikes=15, seed=3, wide=1.45, **k):
    """sound word in a spiky explosion"""
    w = word(text, size, fill=fill, low='#ff9d1c', shadow='#7a0f1c', **{'rim': None, **k}); hh, ww = w.shape[:2]; Rx, Ry = ww * .5 * wide, hh * .5 * wide * 1.35; S = int(2 * Rx * 1.18), int(2 * Ry * 1.18); s = C.ImageSurface(C.FORMAT_ARGB32, *S); c = C.Context(s); c.translate(S[0] / 2, S[1] / 2); r = np.random.RandomState(seed); pts = []
    for i in range(spikes * 2): a = i / spikes * math.pi + r.uniform(-.07, .07); q = (1.0 + r.uniform(-.16, .14)) if i % 2 == 0 else (.70 + r.uniform(-.05, .05)); pts.append((math.cos(a) * Rx * q, math.sin(a) * Ry * q))
    def poly(k): c.new_path(); [(c.move_to if i == 0 else c.line_to)(x * k, y * k) for i, (x, y) in enumerate(pts)]; c.close_path()
    c.set_line_join(C.LINE_JOIN_MITER); poly(1.0); c.set_source_rgb(*rgb('#0b0812')); c.set_line_width(size * .13); c.stroke_preserve(); c.fill(); poly(1.0); c.set_source_rgb(*rgb(edge)); c.fill(); poly(.90); c.set_source_rgb(*rgb(burst)); c.fill(); poly(.90); c.set_source_rgb(*rgb('#0b0812')); c.set_line_width(size * .035); c.stroke(); b = _np(s)
    y, x = (S[1] - hh) // 2, (S[0] - ww) // 2; a = w[..., 3:]; b[y:y + hh, x:x + ww] = b[y:y + hh, x:x + ww] * (1 - a) + w; return b
@functools.lru_cache(64)
def stamp(text, size=150, col='#d0141f', sub=None, seed=5, frame=True, font='Black Ops One'):
    """red rubber stamp: double frame, worn ink"""
    s = C.ImageSurface(C.FORMAT_ARGB32, 8, 8); c = C.Context(s); p = _path(c, text, size, font, .03, 0, 0, 1.0); x0, y0, x1, y1 = _ext(p); q = size * .30; extra = size * .42 if sub else 0; w, h = x1 - x0 + 2 * q, y1 - y0 + 2 * q * .85 + extra; m = size * .16; s = C.ImageSurface(C.FORMAT_ARGB32, int(w + 2 * m), int(h + 2 * m)); c = C.Context(s); c.translate(m, m); c.set_source_rgb(*rgb(col)); c.set_line_join(C.LINE_JOIN_ROUND)
    if frame: c.rectangle(0, 0, w, h); c.set_line_width(size * .085); c.stroke(); k = size * .105; c.rectangle(k, k, w - 2 * k, h - 2 * k); c.set_line_width(size * .025); c.stroke()
    c.save(); c.translate(q - x0, q * .85 - y0); _draw(c, p); c.fill(); c.restore()
    if sub: sp = _path(c, sub, size * .34, 'Bowlby One', .06, 0, 0, 1); a0, b0, a1, b1 = _ext(sp); c.save(); c.translate(w / 2 - (a0 + a1) / 2, h - q * .62 - b1); _draw(c, sp); c.fill(); c.restore()
    a = _np(s); hh, ww = a.shape[:2]; r = np.random.RandomState(seed); n1 = cv2.resize(r.rand(hh // 3 + 2, ww // 3 + 2).astype(np.float32), (ww, hh), interpolation=cv2.INTER_CUBIC); n2 = cv2.resize(r.rand(hh // 38 + 3, ww // 38 + 3).astype(np.float32), (ww, hh), interpolation=cv2.INTER_CUBIC); wear = np.clip((n1 * .62 + n2 * .55 - .20) * 5.5, 0, 1); wear = .10 + .90 * wear; return (a * wear[..., None] * .95).astype(np.float32)
# ---------------------------------------------------------------- putting them on the picture
def place(im, sp, x, y, scale=1.0, rot=0.0, alpha=1.0, squash=1.0, mul=False):
    """sprite onto the picture (rot in degrees, positive = against the clock). mul=True: like ink soaked into paper"""
    if sp is None or alpha <= 0 or scale <= .004: return im
    h, w = im.shape[:2]; sh, sw = sp.shape[:2]; a = math.radians(rot); ca, sa = math.cos(a) * scale, math.sin(a) * scale; hw = (abs(ca) * sw + abs(sa) * sh * squash) / 2 + 2; hh = (abs(sa) * sw + abs(ca) * sh * squash) / 2 + 2; X0, Y0, X1, Y1 = max(0, int(x - hw)), max(0, int(y - hh)), min(w, int(x + hw) + 1), min(h, int(y + hh) + 1)
    if X1 <= X0 or Y1 <= Y0: return im
    src = sp
    while scale < .5: src = cv2.resize(src, (max(1, src.shape[1] // 2), max(1, src.shape[0] // 2)), interpolation=cv2.INTER_AREA); scale *= 2; sh, sw = src.shape[:2]; ca, sa = math.cos(a) * scale, math.sin(a) * scale
    M = np.array([[ca, sa * squash, 0], [-sa, ca * squash, 0]], np.float64); M[0, 2] = x - X0 - (M[0, 0] * sw / 2 + M[0, 1] * sh / 2); M[1, 2] = y - Y0 - (M[1, 0] * sw / 2 + M[1, 1] * sh / 2); q = cv2.warpAffine(src, M, (X1 - X0, Y1 - Y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0)) * alpha
    im = im if im.flags.writeable and im.dtype == np.float32 else im.astype(np.float32).copy(); r = im[Y0:Y1, X0:X1]; A = q[..., 3:]
    if mul: c = np.where(A > 1e-4, q[..., :3] / np.maximum(A, 1e-4), 1); im[Y0:Y1, X0:X1] = r * (1 - A) + r * c * A * 1.0 + c * A * .12
    else: im[Y0:Y1, X0:X1] = r * (1 - A) + q[..., :3]
    return im
def _hit(t, dur, big): u = np.clip(t / dur, 0, 1); k = big + (1 - big) * u ** 2.2; return k if t < dur else 1 - .07 * math.exp(-(t - dur) * 22) * math.cos((t - dur) * 46)
def slam(im, sp, t, x, y, scale=1.0, rot=0.0, dur=.13, big=3.4, shake=16, alpha=1.0, flash=True, mul=False, out=None):
    """flies in huge, hits (small flash and shake), sits still after about 0.2 s. out = time when it leaves again (shrinks away in 0.12 s)"""
    if t < 0: return im
    k = _hit(t, dur, big); a = alpha * min(1, .25 + t / dur); d = shake * math.exp(-(t - dur) * 17) if t >= dur else 0; dx, dy = d * math.sin(t * 95), d * math.cos(t * 81)
    if out is not None and t > out: u = min(1, (t - out) / .12); k *= 1 - u ** 2; a *= 1 - u
    if flash and dur <= t < dur + .055: im = im * .72 + .28
    return place(im, sp, x + dx, y + dy, scale * k, rot + (1 - min(1, t / dur)) * 7, a, mul=mul)
def quake(t, t0, amt=.012, dur=.28):
    """picture shake after a hit at t0 -> (dx, dy) in parts of the width, for cam()"""
    d = t - t0; return (0.0, 0.0) if d < 0 or d > dur else (amt * (1 - d / dur) ** 2 * math.sin(d * 88), amt * (1 - d / dur) ** 2 * math.cos(d * 73))
COL = {'IRON MAN': ('#ffd22e', '#ff7a1a', '#a3121f'), 'THOR': ('#ffffff', '#7fd0ff', '#1846b8'), 'BLACK PANTHER': ('#ffe04a', '#ffb400', '#3a1360'), 'SPIDER QUEEN': ('#ffe04a', '#ff8a1f', '#a5123f'), 'DOCTOR DOOM': ('#d8ff4a', '#4bd23a', '#0d4a2a')}
def name_card(im, t, name, year_old, year_marvel=None, t2=.6, y=.575, x=.455, size=None, out=None):
    """the same card for every hero: year box, the name slams in, then a white box MARVEL: year. y = height of the name (part of the picture), free of the subtitles"""
    if t < 0: return im
    a, b, sh = COL.get(name, ('#ffd22e', '#ff7a1a', '#a3121f')); two = name if len(name) <= 8 else name.replace(' ', '\n'); s = size or {1: 250}.get(1 if len(two) <= 5 else 0, 0) or (190 if '\n' in two else 215); w = word(two, s, fill=a, low=b, shadow=sh, skew=.12, arc=.06); lim = .80 * W; k = min(1.0, lim / w.shape[1]); X, Y = x * W, y * H; hh = w.shape[0] * k / 2
    im = slam(im, w, t, X, Y, scale=k, rot=4, out=out); yb = box(year_old, 74); im = slam(im, yb, t - .12, X - .40 * W + yb.shape[1] * .5 + 20, Y - hh - 18, rot=3, big=2.2, shake=8, flash=False, out=None if out is None else out - .12)
    if year_marvel: mb = box(f'MARVEL: {year_marvel}', 62, fill='#ffffff'); im = slam(im, mb, t - t2, min(X + .40 * W, .87 * W) - mb.shape[1] * .5, Y + hh + 16, rot=-3, big=2.0, shake=8, flash=False, out=None if out is None else out - t2)
    return im
def chunks(words, most=3, chars=17, gap=.32):
    """splits the sentence into groups that are on screen together"""
    out, cur = [], []
    for i, q in enumerate(words):
        if cur and (len(cur) >= most or sum(len(c[0]) + 1 for c in cur) + len(q[0]) > chars or q[1] - cur[-1][2] > gap or cur[-1][0][-1] in '.!?,'): out.append(cur); cur = []
        cur.append(q)
    if cur: out.append(cur)
    return out
def caption(im, words, t, y=.725, size=112, col='#ffffff', now='#ffe23a', most=3, hold=.25):
    """subtitles: 2 to 4 words together, the spoken one is yellow and a little bigger. Always in the safe middle of the screen"""
    G = chunks(words, most)
    for i, g in enumerate(G):
        a = g[0][1] - .04; b = min(g[-1][2] + hold, G[i + 1][0][1] - .04 if i + 1 < len(G) else 1e9)
        if a <= t < b:
            S = [word(q[0].upper(), size, fill=now if q[1] - .03 <= t and (j + 1 == len(g) or t < g[j + 1][1] - .03) else col, shadow=None, rim=None, deep=.035, stroke=.17, skew=.06, dots=False, track=.02) for j, q in enumerate(g)]; pad = size * .30; wd = [s.shape[1] - pad * 1.30 for s in S]; tot = sum(wd); lim = .80 * W; k = min(1.0, lim / tot); pop = 1 + .16 * math.exp(-(t - a) * 26) ; x = .475 * W - tot * k / 2
            for j, (s, w) in enumerate(zip(S, wd)):
                on = g[j][1] - .03 <= t and (j + 1 == len(g) or t < g[j + 1][1] - .03); u = (t - g[j][1] + .03); im = place(im, s, x + w * k / 2, y * H, k * pop * (1 + (.10 * math.exp(-u * 14) + .03 if on else 0)), 0); x += w * k
            return im
    return im
if __name__ == '__main__':
    import sys; sys.path.insert(0, '/home/claude/p44'); from ink import grad, rays, paper; import time; t0 = time.time()
    im = rays(grad(H, W, '#3a0f5c', '#c02a4a'), .5, .4, '#7a1f7a', 20, 2).astype(np.float32); im = place(im, boom('KRAKK!', 200), 540, 330, 1, 6); im = place(im, stamp('SEPT 1941', 120), 330, 640, 1, 9); im = place(im, stamp('NOT MARVEL', 130, sub='CHECKED'), 640, 800, .8, -7); im = name_card(im, 5, 'IRON MAN', 'AUG 1939', '1963'); ws = [('She', 0, .3), ('did.', .3, .8)]; im = caption(im, [('He', 0, .2), ('throws', .2, .6), ('his', .6, .8), ('hammer,', .8, 1.3)], .4); im = place(im, word('WHO COPIED\nWHO?', 150, fill='#ffffff', low='#ffd22e', shadow='#d11a5a', arc=.15), 540, 1620); print('one picture', time.time() - t0); b = paper(im); im2 = rays(grad(H, W, '#101a4c', '#2a6fd6'), .5, .4, '#4f9bff', 20, 2).astype(np.float32); im2 = name_card(im2, .10, 'THOR', 'APR 1940', '1962'); c = paper(im2); im3 = rays(grad(H, W, '#101010', '#3a3a3a'), .5, .4, '#ffd22e', 20, 2).astype(np.float32); im3 = name_card(im3, 3, 'BLACK PANTHER', 'JULY 1941', '1966'); d = paper(im3); cv2.imwrite('/home/claude/p44/t/pages_letters.jpg', np.hstack([cv2.resize(q, (720, 1280), interpolation=cv2.INTER_AREA) for q in (b, c, d)]), [1, 90])
