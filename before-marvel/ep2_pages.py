# ep2_pages.py - 27 Dec 2026: the shots with the REAL old pages of film 2, the story of the Spider Queen (The Eagle 2, 3, 4 - 1941 / 42, public domain).
#   python3 ep2_pages.py test E06 1,20,40      -> t/p2_E06.jpg          python3 ep2_pages.py go E06        -> f/E06/0000.jpg ... (pictures that exist are kept)
import ep2_figs; from ep2_figs import P
import sys, math, os, numpy as np, cv2
from pages import T, CUT, PAGE, View, R3, quad, asp, draw, shadow, sheet3, blurx, zoomblur, dust, sweep, web, inq, sub, lift, marker, label, flat, keep, tex, clean, hole, onpage, _t, _warp
from ink import grad, rays, halft, noise, dots, sm, eout, ein, back, lerp, run, sheet, grid, rgb, FPS, OUT
import letters as LT; C_ = LT.C
W, H = 1080, 1920; TD = '/home/claude/p44/t/'
# ---------------------------------------------------------------- helpers
def aim(Q, sx, sy, d, yaw=0, pitch=0, roll=0, f=1512):
    """camera that sees the point Q at the place sx, sy of the screen (0..1), d away"""
    R = R3(yaw, pitch, roll); q = np.array([(sx - .5) * W * d / f, -(sy - .5) * H * d / f, -d]); v = View(np.array(Q, float) - q @ R.T, yaw, pitch, roll, f); return v
def turn(bg, k=1.0, rot=0.0, dx=0, dy=0): M = cv2.getRotationMatrix2D((W / 2, H / 2), rot, k); M[:, 2] += (dx, dy); return cv2.warpAffine(bg, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
def LM(fn):
    """light map, computed small: fn(x, y), x 0..1, y 0..1.78 (both in widths)"""
    h, w = H // 4, W // 4; X, Y = grid(h, w); m = cv2.resize(fn((X + .5) / w, (Y + .5) / w).astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR); return m if m.ndim == 3 else m[..., None]
def pool(x, y, r, soft=1.0): """a round light, x, y, r in widths""" ; return lambda X, Y: np.exp(-(((X - x) ** 2 + (Y - y) ** 2) / (r * r)) ** (1.0 / soft))
def scr(im, g): return 1 - (1 - np.clip(im, 0, 1)) * (1 - np.clip(g, 0, 1))
def glow(im, L):
    """L = [(x, y, r, colour, amount)] in pixels: light added on top"""
    h, w = H // 4, W // 4; X, Y = grid(h, w); g = np.zeros((h, w, 3), np.float32)
    for x, y, r, c, a in L: d = ((X * 4 - x) ** 2 + (Y * 4 - y) ** 2) / (r * r); g += (a * (np.exp(-d * 3.2) * .75 + .25 * np.exp(-np.sqrt(d) * 3.0)))[..., None] * rgb(c)
    return scr(im, cv2.resize(g, (W, H)))
def beams(im, x, y, col, amt, n=14, seed=1, rot=0.0, ln=1.0, inner=.0):
    """moving light rays from a point (pixels)"""
    h, w = H // 4, W // 4; X, Y = grid(h, w); dx, dy = X * 4 - x, Y * 4 - y; a = np.arctan2(dy, dx) + rot; r = np.hypot(dx, dy) / W; rs = np.random.RandomState(seed); m = np.zeros((h, w), np.float32)
    for k in range(n): c, wd, s = rs.uniform(-math.pi, math.pi), rs.uniform(.03, .12), rs.uniform(.4, 1); d = np.abs((a - c + math.pi) % (2 * math.pi) - math.pi); m = np.maximum(m, s * np.clip(1 - d / wd, 0, 1))
    m = m * np.exp(-r / (.55 * ln)) * np.clip((r - inner) / .05, 0, 1); return scr(im, cv2.resize((m * amt)[..., None] * rgb(col), (W, H)))
def redlight(im, k, col=(1.12, .13, .10), base=.02):
    """the same picture in blood red light"""
    if k <= 0: return im
    g = (im @ np.float32((.42, .42, .16)))[..., None]; g = np.clip(g, 0, 1.2) ** 1.15; r = g * np.float32(col) * 1.25 + base * np.float32((1, .2, .3)); return im * (1 - k) + (r * .80 + im * np.float32((.42, .10, .10)) * .45) * k
def fit(sp, w): return min(1.0, w * W / sp.shape[1])
def onq(C, n, x, y): """page point x, y (pixels of the scan) on the quad of the figure n"""; b = P.BX[n]; return inq(C, (x - b[0]) / (b[2] - b[0]), (y - b[1]) / (b[3] - b[1]))
def pt(v, Q): p, d = v.px(np.array([Q])); return p[0]
def crop(C, box, x, y): return inq(C, (x - box[0]) / (box[2] - box[0]), (y - box[1]) / (box[3] - box[1]))
def mark(im, C, box, x0, y0, x1, y1, k, v, col='#ffe600'): u = lambda x: (x - box[0]) / (box[2] - box[0]); w = lambda y: (y - box[1]) / (box[3] - box[1]); return marker(im, C, u(x0), w(y0), u(x1), w(y1), k, v, col)
def wood(name='desk2', col=(30, 22, 34), hi=16):
    """dark table, seen from above"""
    if name not in _t: h, w = 1700, 1100; Y, X = np.mgrid[0:h, 0:w].astype(np.float32); n = noise(h, w, 240, 3, 2); g = np.sin(X * .045 + n * 5 + Y * .004) * .5 + np.sin(X * .16 + n * 9) * .25 + noise(h, w, 5, 8) * .22; pl = (np.abs((X % 275) - 2) < 2.4); a = np.float32(col) + (g * hi)[..., None] * np.float32((.8, .7, 1.1)); a[pl] *= .35; _t[name] = [tex(np.clip(a[..., ::-1], 0, 255).astype(np.uint8))]
    return name
def under(im, v, col=1.0, name='desk2', z=-.02, w=5.2, x=0.0): wood(name); return draw(im, name, quad((x, 0, z), w, asp(name)), v, shade=col)
def dirt(im, t, t0, x, y, n=120, seed=3, sp=1.0, col=(.80, .74, .62)):
    """a puff of dust and small paper bits (pixels)"""
    d = t - t0
    if d < 0 or d > 1.1: return im
    r = np.random.RandomState(seed)
    for a, s, z, q in r.rand(n, 4):
        an = a * 6.283; k = (1 - math.exp(-d * 5)) * (80 + 420 * s) * sp; X, Y = x + math.cos(an) * k * 1.2, y + math.sin(an) * k * .45 - 60 * s * d + 260 * d * d * z; c = max(0, 1 - d / (.45 + .6 * q)); R = 2 + 7 * z * z
        if c > 0: im = cv2.circle(im, (int(X), int(Y)), int(R), tuple(float(e) * (.35 + .65 * c) for e in col), -1, cv2.LINE_AA) if c > .25 else im
    return im
def legs(c, R, g, t):
    """shadow of eight spider legs that unfold, c = pixel, R = size in pixels -> mask 0..1"""
    m = np.zeros((H // 2, W // 2), np.uint8); q8 = lambda q: (np.array(q) * 8).astype(np.int32); cx, cy, R = c[0] / 2, c[1] / 2, R / 2
    for s in (-1, 1):
        for k, (a, l1, b, l2) in enumerate(((-70, .60, 104, .62), (-44, .60, 92, .66), (-14, .54, 78, .62), (20, .44, 62, .52))):
            e = np.clip(g * 1.55 - .13 * k - (.07 if s > 0 else 0), 0, 1); e = back(e, 1.3) if e > 0 else 0
            if e <= .01: continue
            wv = 3.2 * math.sin(t * 8 + k * 1.9 + s * .7) + 2 * math.sin(t * 21 + k * 3); a1 = math.radians(a + wv); a2 = math.radians(a + 168 + (b - 168) * e + 1.7 * wv); a3 = a2 + math.radians(26); p0 = np.array((cx + s * .02 * R, cy + (k - 1.5) * .045 * R)); d = lambda u: np.array((s * math.cos(u), math.sin(u))); p1 = p0 + R * l1 * e * d(a1); p2 = p1 + R * l2 * e * d(a2); p3 = p2 + R * .13 * e * d(a3)
            for A, B, w0, w1 in ((p0, p1, .052, .036), (p1, p2, .038, .015), (p2, p3, .015, .002)):
                n = B - A; n = np.array((-n[1], n[0])) / max(1e-6, np.hypot(*n)); cv2.fillConvexPoly(m, q8([A + n * w0 * R, B + n * w1 * R, B - n * w1 * R, A - n * w0 * R]), 255, cv2.LINE_AA, 3)
            for A, w0 in ((p1, .043), (p2, .017)): cv2.circle(m, tuple(int(z) for z in q8(A)), int(w0 * R * 8), 255, -1, cv2.LINE_AA, 3)
    return cv2.resize(cv2.GaussianBlur(m, (0, 0), 2.6), (W, H)).astype(np.float32)[..., None] / 255
def hit(im, t, t0, amt=.016):
    """the picture shakes after a hit"""
    dx, dy = LT.quake(t, t0, amt); return np.roll(im, (int(dy * W), int(dx * W)), (0, 1)) if dx or dy else im
def punch(im, t, t0, k=.045):
    """short zoom kick"""
    d = t - t0; return turn(im, 1 + k * math.exp(-d * 13)) if 0 <= d < .35 else im
FACE = (738, 101)
# ================================================================ E02: And Marvel turned her into a villain.
R0, V0 = .96, 1.58
def E02(i, t):
    T('sq', CUT('sq', 12)); red = t >= R0 or i in (18, 20, 21); u = t - R0; C = quad((-.02, -1.02 - .8 * (1 - back(t / .20, 1.3)), .10), 1.02, asp('sq'), yaw=5 - 5 * t, roll=1.0 * math.sin(t * 4) * (not red), ax=(.5, 1)); F = onq(C, 'sq', *FACE); e = sm(0, .9, u)
    if t < R0: v = aim(F, .475, .285 - .02 * t, 1.30 - .13 * t, yaw=-5 + 5 * t, pitch=5, roll=-2.5 + 2 * t)
    else: v = aim(F, .47, .285 + .045 * e, 1.20 - .36 * eout(u / 1.5, 2), yaw=1 + 3 * e, pitch=5 - 3 * e, roll=2.5 * math.sin(u * 2.2))
    if not red:
        bg = keep('e02a', lambda: halft(rays(grad(H, W, '#7fe0ff', '#1b7fe6'), .47, .30, '#d8f8ff', 24, 3, 0, .9), '#0b4fb8', np.clip(grid(H, W)[1] / H * 1.5 - .78, 0, 1), 26)); im = turn(bg, 1.12 + .08 * t, 7 * t); im = shadow(im, 'sq', C, v, (.09, -.05, -.14), 40, .5); im = draw(im, 'sq', C, v, shade=1.04); p = pt(v, F); im = glow(im, [(p[0], p[1] + 160, 900, '#fff2c0', .30)]); im = sweep(im, (t - .30) / .5, amt=.42)
        return blurx(im, 150 * (1 - eout(t / .12)) ** 2, 90)
    bg = keep('e02b', lambda: rays(grad(H, W, '#e0161c', '#5a0610'), .47, .30, '#b00d16', 26, 5, 0, .9)); im = turn(bg, 1.12, 3 * t); g = sm(.0, .50, u) if t >= R0 else 0; w = pt(v, onq(C, 'sq', 742, 215) + np.array((.05, .04, -.30)))
    im = shadow(im, 'sq', C, v, (.13, .07, -.34), 26, .70)
    if g > 0: im = im * (1 - .93 * legs(w, W * (.88 + .08 * e), float(g), t))
    im = shadow(im, 'sq', C, v, (.03, -.02, -.06), 20, .6); im = draw(im, 'sq', C, v, shade=.98, tint=(1.02, .33, .31)); k = np.clip((u - .10) / .12, 0, 1) * (1 if (i % 7) else .72)
    im = im * LM(lambda X, Y: .34 + .80 * np.exp(-((X - .47) ** 2 / .42 + (Y - .60) ** 2 / .50)))
    if k > 0:
        a, b = pt(v, onq(C, 'sq', 732.4, 97.2)), pt(v, onq(C, 'sq', 753.5, 99.5)); s = 1512 / (v.p[2] - .1) / 1512 * 1.05; m = np.zeros((H, W), np.uint8)
        for q, r, rot in ((a, 11.5, 6), (b, 7.5, 10)): cv2.ellipse(m, tuple(int(z * 8) for z in q), (int(r * s * 8), int(r * .46 * s * 8)), rot, 0, 360, 255, -1, cv2.LINE_AA, 3)
        f = (m.astype(np.float32) / 255 * k)[..., None]; im = glow(im, [(a[0], a[1], 170 * s, '#ff2a10', .95 * k), (b[0], b[1], 120 * s, '#ff2a10', .8 * k), (a[0], a[1], 46 * s, '#ffd070', .9 * k), (b[0], b[1], 32 * s, '#ffd070', .8 * k)]); im = im * (1 - f) + np.float32((1, .97, .80)) * f
        y0 = int(a[1]); X = np.arange(W, dtype=np.float32); st = np.exp(-np.abs(X - a[0]) / (190 * s)) * .75 * k; yy = np.exp(-((np.arange(-14, 15)) / (3.2)) ** 2)[:, None] * st[None]; A = max(0, y0 - 14); im[A:A + 29] = scr(im[A:A + 29], yy[..., None] * np.float32((1, .30, .16)))
    if R0 <= t < R0 + .045: im = im * .45 + np.float32((1, .25, .18)) * .55
    sp = label('VILLAIN?', 190, seed=6); im = LT.slam(im, sp, t - V0 + .13, W * .47, H * .575, scale=fit(sp, .86), rot=7, big=3.2, shake=26); im = hit(im, t, R0, .012); return punch(hit(im, t, V0, .020), t, V0)
# ================================================================ E04: He thinks it's useless.
TW = (630, 838, 996, 1366); U0, FALL = .90, 1.40
def two():
    if 'e_two' not in _t: _t['e_two'] = [tex(hole('eagle2/p53.jpg', TW, 3.4, (('e_drawer', 'e_read'), {}))[0])]
    T('e_drawer', CUT('e_drawer', 8)); T('e_read', CUT('e_read', 8)); return 'e_two'
def E04(i, t):
    n = two(); e = eout(t / .16); w = 1.06; q = max(0, t - FALL); c = np.array((1.0 * (1 - e) + .25 * q, .46 - .35 * (1 - e) - 5.5 * q * q, .02 - .9 * q)); rl = -2.0 + 10 * (1 - e) - 46 * q * (q + .25); C = quad(c, w, asp(n), roll=rl, pitch=-60 * q * q, yaw=30 * q); C0 = quad((0, .46, .02), w, asp(n), roll=-2)
    A = crop(C0, TW, 882, 1150); B = crop(C0, TW, 822, 1225); k = sm(.62, .98, t); v = aim(lerp(A, B, k), lerp(.47, .47, k), lerp(.345, .40, k), lerp(1.00 - .06 * t / .6, 1.24, k), yaw=lerp(-5 + 6 * t, 4 - 3 * t, k), pitch=lerp(4, -2, k), roll=lerp(2, -1.5, k)); im = flat('#0b0710'); im = under(im, v, 1.25); im = shadow(im, n, C, v, (.05, -.06, -.02 - .3 * q), 36, .75); im = draw(im, n, C, v, shade=1.0)
    R_ = lift(onpage(C, 'e_read', TW), .015 + .085 * e, 1.03); D_ = lift(onpage(C, 'e_drawer', TW), .01 + .05 * e, 1.02); im = shadow(im, 'e_drawer', D_, v, (.02, -.02, -.04), 16, .5); im = draw(im, 'e_drawer', D_, v); im = shadow(im, 'e_read', R_, v, (.03, -.03, -.06), 20, .6); im = draw(im, 'e_read', R_, v)
    for (x0, y0, x1, y1), t0, d in (((779, 1102, 988, 1122), .10, .16), ((775, 1140, 986, 1158), .30, .14), ((793, 1158, 962, 1174), .44, .12), ((806, 1174, 957, 1191), .56, .14)): im = mark(im, C, TW, x0, y0, x1, y1, (t - t0) / d, v)
    im = im * LM(lambda X, Y: .46 + .72 * pool(.5, .66, .80)(X, Y)); im = sweep(im, (t - .1) / .7, amt=.22) if t < .9 else im
    sp = label('USELESS', 200, seed=9); s = fit(sp, .84); out = None
    if t < FALL: im = LT.slam(im, sp, t - U0 + .13, W * .475, H * .555, scale=s, rot=8, big=3.2, shake=26)
    else: im = LT.place(im, sp, W * .475 + 170 * q, H * .555 + 4600 * q * q + 200 * q, s * (1 - .3 * q), 8 - 70 * q)                                  # paper and stamp fall off the table
    im = hit(im, t, U0, .020); im = punch(im, t, U0); return blurx(im, 260 * (1 - e) ** 2, 0) if e < .97 else im

# ================================================================ E06: His wife finds the bottle. It sticks like glue. And it's strong enough to swing on.
DR, CO, SW = (632, 838, 996, 1107), (12, 45, 312, 474), (313, 45, 556, 474); BA, BB, BC = 1.66, 2.02, 3.02
def bottle():
    """our own drawing: a little glass bottle with a label, like a paper cut-out of 1941 -> sprite"""
    if 'bot' not in _t:
        w, h = 620, 980; S = C_.ImageSurface(C_.FORMAT_ARGB32, w, h); c = C_.Context(S); c.set_line_join(C_.LINE_JOIN_ROUND); c.set_line_cap(C_.LINE_CAP_ROUND)
        def body(): c.new_path(); c.move_to(235, 175); c.line_to(235, 300); c.curve_to(235, 360, 90, 370, 80, 480); c.line_to(80, 850); c.curve_to(80, 915, 115, 930, 160, 930); c.line_to(460, 930); c.curve_to(505, 930, 540, 915, 540, 850); c.line_to(540, 480); c.curve_to(530, 370, 385, 360, 385, 300); c.line_to(385, 175); c.close_path()
        def cork(): c.new_path(); c.move_to(250, 60); c.line_to(370, 60); c.line_to(362, 180); c.line_to(258, 180); c.close_path()
        def lip(): c.new_path(); c.rectangle(218, 160, 184, 44); c.close_path()
        for f in (cork, body, lip): f(); c.set_source_rgb(1, .985, .95); c.set_line_width(64); c.stroke_preserve(); c.fill()
        cork(); c.set_source_rgb(*rgb('#d08a3c')); c.fill(); body(); g = C_.LinearGradient(80, 0, 540, 0); [g.add_color_stop_rgb(a, *rgb(k)) for a, k in ((0, '#5fd8ff'), (.35, '#d6fbff'), (.7, '#7fe6ff'), (1, '#2a9be6'))]; c.set_source(g); c.fill()
        c.save(); body(); c.clip(); c.rectangle(0, 395, w, 600); g = C_.LinearGradient(0, 395, 0, 930); g.add_color_stop_rgb(0, *rgb('#ffffff')); g.add_color_stop_rgb(1, *rgb('#c9d8ff')); c.set_source(g); c.fill(); c.set_source_rgb(*rgb('#0b0812')); c.set_line_width(7); c.move_to(60, 395); c.curve_to(200, 415, 400, 375, 560, 395); c.stroke(); c.set_source_rgba(.10, .25, .75, .55)
        for y in range(420, 940, 17):
            for x in range(400 + (y // 17 % 2) * 8, 545, 17): c.new_sub_path(); c.arc(x, y, max(.5, 6.8 * (x - 390) / 150), 0, 6.2832)
        c.fill(); c.restore(); lip(); c.set_source_rgb(*rgb('#bdf2ff')); c.fill()
        c.set_source_rgb(*rgb('#0b0812')); c.set_line_width(13)
        for f in (cork, body, lip): f(); c.stroke()
        c.set_source_rgb(1, 1, 1); c.set_line_width(20); c.move_to(120, 520); c.line_to(120, 800); c.stroke(); c.move_to(262, 215); c.line_to(262, 290); c.stroke()
        c.new_path(); c.rectangle(98, 545, 424, 250); c.set_source_rgb(*rgb('#ffe65a')); c.fill_preserve(); c.set_source_rgb(*rgb('#0b0812')); c.set_line_width(10); c.stroke(); q = LT._np(S)
        for tx, sz, y in (('SPIDER-WEB', 92, 622), ('FLUID', 116, 722)): m = LT.word(tx, sz, fill='#d11a2a', shadow=None, rim=None, deep=.02, stroke=.06, skew=.04, dots=False); k = min(1, 392 / m.shape[1]); q = _on(q, m, 310, y, k)
        _t['bot'] = q; s = np.zeros((h + 120, w + 120, 4), np.float32); s[60:60 + h, 60:60 + w, 3] = q[..., 3]; s = cv2.resize(s, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA); s[..., 3] = cv2.GaussianBlur(s[..., 3], (0, 0), 8) * .6; _t['bot_s'] = cv2.resize(s, (w + 120, h + 120))
    return _t['bot'], _t['bot_s']
def _on(q, m, x, y, k):
    m = cv2.resize(m, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); h, w = m.shape[:2]; y0, x0 = int(y - h / 2), int(x - w / 2); r = q[y0:y0 + h, x0:x0 + w]; q[y0:y0 + h, x0:x0 + w] = r * (1 - m[..., 3:]) + m; return q
def city():
    """a painted night city, wider than the screen (our own)"""
    if 'city' not in _t:
        w = 1900; im = np.concatenate([grad(1180, w, '#0a1140', '#4a2a8c'), grad(H - 1180, w, '#4a2a8c', '#e0567a')]).copy(); r = np.random.RandomState(7); X, Y = grid(H, w)
        for _ in range(170): cv2.circle(im, (int(r.uniform(0, w)), int(r.uniform(0, 1000))), int(r.choice([1, 2, 2, 3])), (1, .95, .8), -1, cv2.LINE_AA)
        cv2.circle(im, (1250, 330), 190, (1, .95, .72), -1, cv2.LINE_AA); im = halft(im, '#141046', np.clip((Y - 1000) / 1500, 0, .55), 22)
        for col, win, y0, y1, bw, seed in (('#2a2070', '#8f7ae0', 760, 1150, (90, 190), 3), ('#120c3c', '#ffd75a', 1010, 1420, (130, 250), 9)):
            r = np.random.RandomState(seed); x = -40
            while x < w:
                b = int(r.uniform(*bw)); y = int(r.uniform(y0, y1)); cv2.rectangle(im, (x, y), (x + b, H), tuple(float(q) for q in rgb(col)), -1)
                if r.rand() < .4: cv2.rectangle(im, (x + b // 3, y - 60), (x + 2 * b // 3, y), tuple(float(q) for q in rgb(col)), -1); cv2.line(im, (x + b // 2, y - 150), (x + b // 2, y - 50), tuple(float(q) for q in rgb(col)), 5)
                for wy in range(y + 30, H, 44):
                    for wx in range(x + 16, x + b - 22, 34):
                        if r.rand() < .34: cv2.rectangle(im, (wx, wy), (wx + 15, wy + 22), tuple(float(q) for q in rgb(win)), -1)
                x += b + int(r.uniform(-6, 26))
        _t['city'] = im.astype(np.float32)
    return _t['city']
def splat(im, x, y, r, k, seed=2):
    """white web that sticks (pixels)"""
    if k <= 0: return im
    rs = np.random.RandomState(seed); n = 11; A = np.sort(rs.uniform(0, 6.283, n)); L = r * k * rs.uniform(.65, 1.15, n); m = np.zeros((H, W), np.uint8); m2 = m.copy(); P_ = [(x + math.cos(a) * l, y + math.sin(a) * l) for a, l in zip(A, L)]; q8 = lambda q: (np.array(q) * 8).astype(np.int32)
    for w1, M in ((13, m), (6, m2)):
        for p in P_: cv2.line(M, tuple(q8((x, y))), tuple(q8(p)), 255, w1, cv2.LINE_AA, 3)
        for f in (.35, .62, .88): cv2.polylines(M, [q8([(x + (p[0] - x) * f, y + (p[1] - y) * f) for p in P_])], True, 255, max(2, w1 - 3), cv2.LINE_AA, 3)
        cv2.circle(M, tuple(q8((x, y))), int(r * .13 * k * 8) + w1 * 4, 255, -1, cv2.LINE_AA, 3)
    a, b = [(z.astype(np.float32) / 255)[..., None] for z in (m, m2)]; im = im * (1 - a) + np.float32((.03, .02, .06)) * a; return im * (1 - b) + b
def panel(name, f, box, fig, up): 
    if name not in _t:
        a, m = hole(f, box, up, ((fig,), {}))
        if name == 'e_sw': p = a[int(120 * up):int(180 * up), int(24 * up):int(80 * up)]; p = np.vstack([np.hstack([p, p[:, ::-1]]), np.hstack([p[::-1], p[::-1, ::-1]])]); n = (a.shape[0] // p.shape[0] + 1, a.shape[1] // p.shape[1] + 1); q = np.tile(p, (n[0], n[1], 1))[:a.shape[0], :a.shape[1]]; g = cv2.GaussianBlur(cv2.dilate(m, np.ones((15, 15), np.uint8)), (0, 0), 3).astype(np.float32)[..., None] / 255; g[:, int(228 * up):] = 0; g[:int(108 * up)] = 0; a = (a * (1 - g) + q * g).astype(np.uint8)
        _t[name] = [tex(a)]
    T(fig, CUT(fig, 8)); return name
def E06(i, t):
    panel('e_dr', 'eagle2/p53.jpg', DR, 'e_drawer', 3.6); panel('e_co', 'eagle2/p54.jpg', CO, 'e_coat', 4.0); panel('e_sw', 'eagle2/p54.jpg', SW, 'e_swing', 4.2)
    if t < BA:                                                                                                   # she opens the drawer, light comes out, the bottle jumps up
        e = eout(t / .16); w = 1.20; C = quad((0, .33 + .5 * (1 - e), 0), w, asp('e_dr'), roll=-1.5 - 5 * (1 - e)); o = sm(.10, .42, t); S0 = crop(C, DR, 668, 1003); FC = crop(C, DR, 790, 985); k = sm(.50, .95, t); v = aim(lerp(lerp(FC, S0, .35), C.mean(0), k), lerp(.50, .485, k), lerp(.34, .305, k), lerp(.98 - .10 * t, 1.36 - .05 * t, k), yaw=lerp(8 - 10 * t, -2 + 2 * t, k), pitch=lerp(-3, 2, k), roll=lerp(-2, 1.0, k))
        im = keep('e06a', lambda: rays(grad(H, W, '#1c2f86', '#0a0f33'), .5, .52, '#2b46b8', 22, 6)); im = turn(im, 1.12, 6 * t); im = shadow(im, 'e_dr', C, v, (.05, -.06, -.10), 34, .7); im = draw(im, 'e_dr', C, v, shade=.95 - .22 * k); F = lift(onpage(C, 'e_drawer', DR), .02 + .10 * e, 1.03); im = shadow(im, 'e_drawer', F, v, (.03, -.03, -.07), 20, .55); im = draw(im, 'e_drawer', F, v, shade=1.0 - .10 * k); s = pt(v, S0); a = o * (1 - .65 * k)
        im = glow(im, [(s[0], s[1], 620, '#ffc83a', .95 * a), (s[0], s[1], 190, '#fff6cf', 1.0 * a)]); im = beams(im, s[0], s[1], '#ffe28a', .75 * a, 13, 4, .5 * t, 1.1)
        b, bs = bottle(); q = (t - .66) / .26
        if q > 0:
            g = back(q, 1.9); u = np.clip(q, 0, 1); x, y = lerp(s[0], W * .475, u), lerp(s[1], H * .53, u) - 260 * math.sin(math.pi * u) * (1 - .3 * u); z = .12 + .78 * g; im = glow(im, [(x, y, 640, '#ffb21e', .85 * min(1, q))]); im = beams(im, x, y, '#ffd45a', 1.0 * min(1, q), 18, 9, -.7 * t, 1.7, .10); rt = -14 * (1 - u) + 5 * math.sin(t * 6) + 360 * (1 - eout(u)) * .25; im = LT.place(im, bs, x + 34, y + 44, z, rt); im = LT.place(im, b, x, y, z, rt); im = sweep(im, (t - 1.02) / .45, amt=.35)
        return blurx(im, 240 * (1 - e) ** 2 + (1500 * (t - BA + .07) if t > BA - .07 else 0), 90 if t < .5 else 20)
    # two panels hang side by side; a thread shoots from the first one and sticks to the second one
    u = t - BA; c2 = np.array((1.16, .10, 0)); th = 0.0
    if t > 3.75: am = 15.5 * sm(3.75, 4.55, t); th = am * math.sin((t - 3.80) * 2 * math.pi / 1.42)
    A = quad((-.02, .0, 0), 1.06, asp('e_co'), roll=-1.2); B0 = quad(c2, 1.02, asp('e_sw'), roll=1.0); piv = c2 + np.array((0, 1.75, 0)); Rz = R3(0, 0, th); B = (B0 - piv) @ Rz.T + piv
    FA = lift(onpage(A, 'e_coat', CO), .03 + .11 * eout(u / .3), 1.03); FB = lift(onpage(B0, 'e_swing', SW), .03 + .12 * sm(BB, BB + .4, t), 1.03); FB = (FB - piv) @ R3(0, 0, th * 1.16).T + piv; tip = onq(FA, 'e_coat', 240.5, 133); st = crop(B0, SW, 316, 108) + np.array((-.012, 0, .02)); wd = crop(B0, SW, 430, 96)
    p1, p2 = sm(.16, .52, u), sm(.62, 1.06, u); d1 = 1.10 + .20 * eout(u / .5); Q = lerp(lerp(tip + np.array((-.21, -.17, 0)), lerp(tip, st, .55), p1), wd, p2); v = aim(Q, lerp(.50, .48, p2), lerp(.36, .29, p2), lerp(d1, 1.02, p2), yaw=lerp(-7 + 6 * u, 6 - 9 * (u - .8), p2), pitch=lerp(3, -2, p2), roll=lerp(-3 + 4 * u, 1.5, p2)); full = sm(BC - .10, BC + .62, t)
    if full > 0: cx = (c2 - piv) @ Rz.T + piv; v = aim(lerp(Q, lerp(c2, cx, .52) + np.array((0, .0, 0)), full), lerp(.48, .485, full), lerp(.29, .475, full), lerp(1.02, 1.50 - .30 * sm(4.75, 5.45, t), full), yaw=lerp(6 - 9 * (u - .8), 0, full), pitch=lerp(-2, 0, full), roll=lerp(1.5, -th * .22, full))
    nb = sm(BC - .05, BC + .45, t); im = keep('e06b', lambda: rays(grad(H, W, '#ff9a2e', '#c92a12'), .55, .35, '#ffb84a', 22, 8)); im = turn(im, 1.15, -4 * u) if nb < 1 else im
    if nb > 0: cit = city(); X0 = int(np.clip(380 + 420 * (v.p[0] - 1.16) + 12 * th, 0, 800)); im = im * (1 - nb) + cit[:, X0:X0 + W] * nb
    if nb < 1: G = A + np.array((-.9 * nb ** 2, -.5 * nb ** 2, 0)); GF = FA + np.array((-1.0 * nb ** 2, -.5 * nb ** 2, 0)); im = shadow(im, 'e_co', G, v, (.05, -.06, -.10), 34, .6); im = draw(im, 'e_co', G, v); im = shadow(im, 'e_coat', GF, v, (.04, -.04, -.08), 24, .55); im = draw(im, 'e_coat', GF, v)
    if nb > 0:                                                                                                   # the picture hangs on two threads
        for z in (0, 1): p = pt(v, inq(B, .06 + .88 * z, .012)); q = pt(v, piv + (B[z] - piv) * .02 + np.array((0, .02, 0))); im = web(im, [p, (p + q) / 2, q], 6 * nb, fr=i, seed=z)
    im = shadow(im, 'e_sw', B, v, (.07, -.08, -.14), 40, .62); im = draw(im, 'e_sw', B, v)
    for (x0, y0, x1, y1), t0, d in (((437, 61, 537, 81), 2.20, .12), ((328, 80, 429, 100), 2.34, .16), ((430, 99, 520, 119), 3.42, .14), ((336, 119, 425, 138), 3.58, .16), ((432, 118, 540, 138), 3.86, .16), ((380, 137, 432, 156), 4.04, .10)): im = mark(im, B, SW, x0, y0, x1, y1, (t - t0) / d, v)
    fist = pt(v, onq(FB, 'e_swing', 506, 200))
    if nb > .3: q = pt(v, piv + np.array((.40, .05, .12))); im = web(im, [fist, (fist + q) / 2 + np.array((14 * math.sin(t * 9), 0)), q], 8, fr=i, seed=5)
    im = shadow(im, 'e_swing', FB, v, (.05, -.05, -.09), 28, .55); im = draw(im, 'e_swing', FB, v)
    k = np.clip((t - 1.76) / .13, 0, 1)
    if k > 0 and nb < .9:                                                                                        # the thread
        a, b = pt(v, tip), pt(v, st); L = np.linspace(0, k, 14); P_ = a + (b - a) * L[:, None]; sag = 60 * math.exp(-(t - 1.76) * 5) * math.sin((t - 1.76) * 46); P_[:, 1] += sag * np.sin(L * math.pi) - 20 * np.sin(L * math.pi); im = web(im, P_, 10, fr=i); im = splat(im, b[0], b[1], 150, back((t - 1.88) / .12, 2) if t > 1.88 else 0)
    if t < 2.62: im = LT.slam(im, LT.word('FSSHT!', 190, fill='#ffffff', low='#bfe9ff', shadow='#3a1a8c'), t - 1.70, W * .46, H * .165, rot=8, big=2.4, shake=16, flash=False, out=.52)
    im = hit(im, t, 1.89, .014); wind = abs(math.cos((t - 3.80) * 2 * math.pi / 1.42)) * sm(3.9, 4.6, t); im = blurx(im, 24 * wind, -th * .5) if wind > .1 else im
    return blurx(im, 1300 * max(0, .09 - u), 20) if u < .09 else im

# ================================================================ E08: The police hunt her. Because the chief of police is the boss of the gang.
Z0, RIP, CH, S1, S2 = .08, 1.26, 1.60, 2.02, 3.20
def brick():
    if 'brick' not in _t:
        h, w = 2300, 1500; r = np.random.RandomState(3); a = np.full((h, w, 3), (34, 22, 26), np.float32); bh, bw = 74, 190
        for j in range(h // bh + 1):
            for k in range(-1, w // bw + 2): x = k * bw + (j % 2) * bw // 2; c = np.float32((96, 58, 78)) * r.uniform(.66, 1.12) + np.float32((r.uniform(-8, 14), 0, r.uniform(-6, 10))); cv2.rectangle(a, (x + 5, j * bh + 5), (x + bw - 5, j * bh + bh - 5), tuple(float(q) for q in c), -1)
        sh = cv2.GaussianBlur(a, (0, 0), 1.2); a = sh * (1 + .10 * noise(h, w, 4, 3)[..., None] + .10 * noise(h, w, 70, 5)[..., None]) + np.roll(sh, (3, 3), (0, 1)) * -.10 + 8; _t['brick'] = [tex(np.clip(a[..., ::-1], 0, 255).astype(np.uint8))]
    return 'brick'
def poster():
    if 'poster' not in _t:
        w, h = 1000, 1440; pa = np.float32((.93, .85, .66)); im = np.ones((h, w, 3), np.float32) * pa * (1 + .035 * noise(h, w, 160, 4, 3)[..., None] + .02 * noise(h, w, 3, 6)[..., None]); x0, y0, x1, y1 = 92, 330, 908, 1130; bgp = halft(rays(grad(y1 - y0, x1 - x0, '#f2c75c', '#d9782e'), .5, .4, '#ffe08a', 16, 5, 0, .8), '#a8481c', np.clip(grid(y1 - y0, x1 - x0)[1] / 800 * 1.3 - .7, 0, 1), 26); f = P.figure('e_port'); k = 1.16; f = cv2.resize(f, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC); fh, fw = f.shape[:2]; X0, Y0 = int((x1 - x0) * .50 - 470 * k), 34; al = f[..., 3:].astype(np.float32) / 255; c = f[..., 2::-1].astype(np.float32) / 255; cv = bgp.copy(); a0, b0 = max(0, X0), max(0, Y0); a1, b1 = min(x1 - x0, X0 + fw), min(y1 - y0, Y0 + fh); A = al[b0 - Y0:b1 - Y0, a0 - X0:a1 - X0]; cv[b0:b1, a0:a1] = cv[b0:b1, a0:a1] * (1 - A) + c[b0 - Y0:b1 - Y0, a0 - X0:a1 - X0] * A; im[y0:y1, x0:x1] = cv * np.float32((1, .97, .90)); cv2.rectangle(im, (x0, y0), (x1, y1), (.05, .03, .05), 10, cv2.LINE_AA); cv2.rectangle(im, (34, 34), (w - 34, h - 34), (.05, .03, .05), 7, cv2.LINE_AA)
        def tx(s_, size, y, col='#160a10', font='Bowlby One', lim=.86): 
            m = LT.word(s_, size, fill=col, font=font, shadow=None, rim=None, outline=col, deep=.001, stroke=.02, skew=0, dots=False); k_ = min(1.0, lim * w / m.shape[1]); m = cv2.resize(m, None, fx=k_, fy=k_, interpolation=cv2.INTER_AREA); hh, ww = m.shape[:2]; a_, b_ = int(y - hh / 2), int(w / 2 - ww / 2); im[a_:a_ + hh, b_:b_ + ww] = im[a_:a_ + hh, b_:b_ + ww] * (1 - m[..., 3:]) + m[..., :3]
        tx('WANTED', 230, 190, '#b3121c'); tx('THE SPIDER QUEEN', 120, 1192); tx('BY ORDER OF THE', 44, 1272, lim=.40); tx('CHIEF OF POLICE', 84, 1342, '#b3121c', lim=.62)
        im *= (1 - .22 * np.clip(noise(h, w, 420, 9, 2), 0, 1))[..., None]; _t['poster'] = [tex((np.clip(im, 0, 1)[..., ::-1] * 255).astype(np.uint8))]
    return 'poster'
def E08(i, t):
    if t < CH:
        brick(); n = poster(); r = max(0, t - RIP); hitp = LT._hit(max(0, t - Z0 + .13), .13, 2.6) if t >= Z0 - .13 else 0; w = .80; c = np.array((-.02, .19, .012)); pull = np.clip(r / .30, 0, 1) ** 2; v = View((.05 * math.sin(t * 2.2) - .02, .05 + .02 * math.cos(t * 3), 1.42 - .13 * t), yaw=5 - 7 * t, pitch=2, roll=-2.5 + 3 * t); im = flat('#07060d'); im = draw(im, 'brick', quad((0, 0, 0), 2.0, asp('brick')), v)
        if hitp > 0:
            C = quad(c + np.array((.10 * pull, 1.75 * pull, .55 * math.sin(math.pi * min(1, pull)) + (hitp - 1) * .22)), w * (1 + (hitp - 1) * .3), asp(n), roll=2.2 + 26 * pull + (hitp - 1) * 6, pitch=42 * pull); im = shadow(im, n, C, v, (.02 + .05 * pull, -.03 - .06 * pull, -.01 - .2 * pull), 14 + 30 * pull, .7); im = sheet3(im, n, C.mean(0), w * (1 + (hitp - 1) * .3), v, bend=.018 + .10 * pull, roll=2.2 + 26 * pull + (hitp - 1) * 6, pitch=42 * pull, amb=.80)
        q = pt(v, c + np.array((-.05, .10, 0))) / W; s1 = eout((t - .12) / .42); s2 = eout((t - .50) / .40); a1 = lerp((-.25, 1.75), (q[0] + .06 * math.sin(t * 5.2), q[1] - .05 + .05 * math.cos(t * 4.1)), s1); a2 = lerp((1.35, .15), (q[0] + .10 * math.sin(t * 4.3 + 2), q[1] + .12 + .08 * math.cos(t * 5 + 1)), s2); fl = .5 + .5 * math.sin(t * 2 * math.pi * 2.2); z = sm(RIP + .10, CH - .03, t)
        disc = lambda x, y, R_: (lambda X, Y: sm(1.0, .86, np.hypot(X - x, Y - y) / R_) * .85 + .25 * np.exp(-(np.hypot(X - x, Y - y) / (R_ * 1.5)) ** 2)); D1, D2 = disc(a1[0], a1[1], .43), disc(a2[0], a2[1], .34)
        def L(X, Y): d1, d2 = D1(X, Y) * min(1, s1 * 2), D2(X, Y) * min(1, s2 * 2); m = np.float32((.17, .19, .33))[None, None] + (d1 * .95 + d2 * .62)[..., None] * np.float32((1.0, .95, .78)); m += (np.exp(-X * 3.0) * fl * .42)[..., None] * np.float32((1, .12, .10)) + (np.exp(-(1 - X) * 3.0) * (1 - fl) * .46)[..., None] * np.float32((.10, .25, 1)); return m * (1 - z)
        im = im * LM(L)
        if t > RIP - .16:                                                                                         # she takes it away herself
            k = np.clip((t - RIP + .16) / .10, 0, 1); a = np.array((W * .62, -80.0)); b = pt(v, inq(C, .60, .16)); u = np.linspace(0, k, 10); im = web(im, a + (b - a) * u[:, None], 11, fr=i); im = splat(im, b[0], b[1], 170, back((t - RIP + .07) / .10, 2) if t > RIP - .07 else 0)
        im = dust(im, t, 30, 6, .25) if z < .5 else im; im = hit(im, t, Z0, .016); return im * (1 - .9 * z)
    u = t - CH; T('e_chief', CUT('e_chief', 6)); T('e_money', CUT('e_money', 9)); o = sm(2.92, 3.34, t); k = sm(2.74, 3.30, t); w = 1.0; C = quad((0, 0, .10), w, asp('e_chief'), yaw=4 - 5 * u, roll=-2 + 1.2 * u); F = onq(C, 'e_chief', 418, 1158); M = onq(C, 'e_chief', 398, 1225)
    v = aim(lerp(F, M, k), lerp(.475, .470, k), lerp(.425, .458, k), lerp(.70 - .09 * eout(u / 1.2), 1.34 - .10 * sm(3.3, 4.6, t), k), yaw=lerp(-6 + 6 * u, 2, k), pitch=lerp(-7 + 3 * u, 0, k), roll=lerp(3 - 2 * u, 0, k))
    im = keep('e08c', lambda: halft(rays(grad(H, W, '#c2141c', '#3a0610'), .47, .42, '#ff5a1e', 24, 7, 0, .85), '#1d0308', np.clip(grid(H, W)[1] / H * 1.5 - .6, 0, 1), 26)); im = turn(im, 1.14, 10 * u) * (o * 1.0 + .0); r = np.random.RandomState(5)
    def packs(im, front):
        for j, (a, b, s, ph, z) in enumerate(r.rand(30, 5)):                                                     # the money jumps out of his bag
            if (j % 4 == 0) != front: continue
            d = t - S2 - .10 * b - (.45 * b if j > 16 else 0)
            if d < 0: continue
            an = (a - .5) * 2.5; sp = 1.5 + 1.5 * s; sc = (.15 + .10 * z) * (1.35 if front else 1); x, y = math.sin(an) * sp * d * .55, -.34 + math.cos(an) * sp * d * 1.05 - 1.55 * d * d; Q = quad((x, y, (.26 + .12 * z) if front else -.10 - .3 * z), sc, asp('e_money'), yaw=80 * math.sin(d * 3 + ph * 6), pitch=40 * math.sin(d * 4 + ph * 9), roll=ph * 360 + 190 * d * (1 if s > .5 else -1)); im = draw(im, 'e_money', Q, v, shade=1.04 if front else .80)
        return im
    im = packs(im, False) if o > 0 else im; im = shadow(im, 'e_chief', C, v, (.05, -.03, -.12), 40, .7) if o > .1 else im; im = draw(im, 'e_chief', C, v, shade=1.0, tint=lerp((1.12, .80, .62), (1.03, 1.0, .96), o)); f = pt(v, F) / W; on = eout(u / .30) * (1 if i % 11 not in (3,) or u > .5 else .5)
    im = im * LM(lambda X, Y: (on * (.02 + 1.12 * np.exp(-(((X - f[0]) / .40) ** 2 + ((Y - f[1] - .06) / .34) ** 2))) * (1 - .55 * sm(f[1] - .10, f[1] - .36, Y))) * (1 - o) + o * (.50 + .66 * pool(.48, .80, .74)(X, Y)))
    im = packs(im, True) if o > 0 else im; a, b = label('CHIEF OF POLICE', 150, seed=3), label('BOSS OF THE GANG', 150, seed=8); im = LT.slam(im, a, t - S1 + .13, W * .475, H * lerp(.185, .118, k), scale=fit(a, .84), rot=lerp(4, 3, k), big=3.0, shake=24); im = LT.slam(im, b, t - S2 + .13, W * .475, H * .575, scale=fit(b, .88), rot=-5, big=3.2, shake=28); im = hit(im, t, S1, .014); return punch(hit(im, t, S2, .022), t, S2, .06)

# ================================================================ E10: Three stories. Then her comic was cancelled, and everybody forgot her.
H1, H2, H3, CAP, CAN, GLI, FAD = .16, .47, .78, 1.12, 1.90, 2.46, 2.98
CPB = (660, 1258, 973, 1373); SDB = (0, 470, 440, 1392)
def card(k):
    """one story as a sheet of paper: the real title of the story and a real picture of her from it"""
    n = 'card%d' % k
    if n not in _t:
        w, h = 900, 1240; W_ = 852; pa = np.float32((.97, .945, .87)); im = np.ones((h, w, 3), np.float32) * pa * (1 + .03 * noise(h, w, 200, 5 + k, 3)[..., None] + .015 * noise(h, w, 3, 6)[..., None]); f1, b1, f2, b2, o1, o2 = {1: ('eagle2/p51.jpg', (25, 46, 985, 404), 'eagle2/p53.jpg', (545, 48, 990, 492), {}, {}), 2: ('eagle3/p46.jpg', (40, 128, 1945, 655), 'eagle3/p47.jpg', (662, 980, 1390, 1696), dict(sat=1.15, den=3), dict(sat=1.2, den=3)), 3: ('eagle4/p44.jpg', (20, 66, 838, 440), 'eagle4/p45.jpg', (666, 1006, 966, 1266), dict(sat=1.15), dict(sat=1.15))}[k]; y = 24
        for f, b, o in ((f1, b1, o1), (f2, b2, o2)):
            u = W_ / (b[2] - b[0]); a = clean(f, b, up=max(u, 1.0), **o)
            if u < 1: a = cv2.resize(a, None, fx=u, fy=u, interpolation=cv2.INTER_AREA)
            if k == 1 and f == f2:                                                                               # her figure alone on the paper of the page
                g = P.figure('sq'); q = P.BX['sq']; z = u / 2.6; g = cv2.resize(g, None, fx=z, fy=z, interpolation=cv2.INTER_AREA); a = np.full(a.shape, (226, 243, 250), np.uint8); X0, Y0 = int((q[0] - b[0] + 0) * u), int((q[1] - b[1] + 12) * u); xa, ya = max(0, X0), max(0, Y0); xb, yb = min(a.shape[1], X0 + g.shape[1]), min(a.shape[0], Y0 + g.shape[0]); g = g[ya - Y0:yb - Y0, xa - X0:xb - X0]; al = g[..., 3:].astype(np.float32) / 255; a[ya:yb, xa:xb] = (a[ya:yb, xa:xb] * (1 - al) + g[..., :3] * al).astype(np.uint8)
            a = a[:h - 24 - y, :W_, ::-1].astype(np.float32) / 255; im[y:y + a.shape[0], 24:24 + a.shape[1]] = a; cv2.rectangle(im, (24, y), (24 + W_, y + a.shape[0]), (.04, .03, .05), 6, cv2.LINE_AA); y += a.shape[0] + 16
        im = im[:min(h, y + 8)]; _t[n] = [tex((np.clip(im, 0, 1)[..., ::-1] * 255).astype(np.uint8))]
    return n
def sadpage():
    if 'sadp' not in _t:
        up = 1.9; a = clean('eagle2/p54.jpg', SDB, up=up); h, w = a.shape[:2]; m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [np.int32([((x - SDB[0]) * up, (y - SDB[1]) * up) for x, y in ((13, 499), (264, 482), (264, 866), (431, 941), (431, 1375), (26, 1387), (11, 1000))])], 255, cv2.LINE_AA); f = m.astype(np.float32)[..., None] / 255; pap = np.float32((226, 242, 249)) * (1 + .03 * noise(h, w, 150, 3, 3)[..., None] + .015 * noise(h, w, 3, 6)[..., None]); full = a * np.float32((.97, .98, .99)) * f + pap * (1 - f)
        b = P.BX['e_sad']; fig = P.figure('e_sad')[..., 3]; x0, y0, x1, y1 = [int(round(v)) for v in ((b[0] - SDB[0]) * up, (b[1] - SDB[1]) * up, (b[2] - SDB[0]) * up, (b[3] - SDB[1]) * up)]; q = np.zeros((h, w), np.uint8); q[y0:y1, x0:x1] = cv2.resize(fig, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA); q = cv2.GaussianBlur(cv2.dilate(q, np.ones((3, 3), np.uint8)), (0, 0), 1.0); ed = cv2.GaussianBlur(cv2.morphologyEx((q > 127).astype(np.uint8) * 255, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)), (0, 0), 1.6).astype(np.float32)[..., None] / 255; ghost = pap * (1 - .13 * ed); g = full.mean(-1, keepdims=True); grey = g * np.float32((.86, .97, 1.03)) * .80 + 34
        _t['sadp'] = [np.zeros((h, w, 4), np.uint8)]; _t['sad_'] = (full.astype(np.float32), ghost.astype(np.float32), np.clip(grey, 0, 255).astype(np.float32), q.astype(np.float32)[..., None] / 255, (1 - np.linspace(0, 1, h, dtype=np.float32)[:, None] * .86 + .13 * noise(h, w, 46, 12, 3))[..., None], _cap(h, w, up))
    return _t['sad_']
def _cap(h, w, up):
    """the place of the words THE SPIDER QUEEN! ... (they fade too)"""
    m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [np.int32([((x - SDB[0]) * up, (y - SDB[1]) * up) for x, y in ((21, 508), (258, 490), (258, 596), (170, 616), (150, 628), (90, 628), (22, 612))])], 255); return cv2.GaussianBlur(m, (0, 0), 2).astype(np.float32)[..., None] / 255
def E10(i, t):
    v0 = aim((-.02, .10, 0), .48, .45, 1.72 - .16 * eout(t / 1.1), yaw=4 - 5 * t, pitch=8, roll=3 - 3 * t); k = sm(CAP - .12, CAP + .50, t); q = sm(GLI, GLI + .62, t); Cc = quad((-.01, .02, .10), .94, (CPB[3] - CPB[1]) / (CPB[2] - CPB[0]), roll=-3); PC = np.array((1.42, -.02, 0)); hd = PC + np.array((-.16, .10, 0))
    A = lerp((-.02, .10, 0), Cc.mean(0), k); v = aim(lerp(A, hd, q), lerp(lerp(.48, .478, k), .485, q), lerp(lerp(.45, .40, k), .44, q), lerp(lerp(1.72 - .16 * eout(t / 1.1), 1.16 - .05 * (t - CAP), k), 1.38 - .24 * sm(GLI + .3, 4.7, t), q), yaw=lerp(4 - 5 * t, -2.5, q), pitch=lerp(8 - 4 * k, 2, q), roll=lerp(3 - 3 * t, 2.0 - .5 * t, q))
    im = flat('#0a0710'); im = under(im, v, 2.0, x=.8, w=6.0)
    for j, (h_, x, y, rl) in enumerate(((H1, -.19, .48, 5), (H2, .17, .05, -5), (H3, -.12, -.27, 3.5))):
        d = (t - h_ + .24) / .24
        if d <= 0: continue
        n = card(j + 1); e = np.clip(d, 0, 1) ** 2.0; s_ = (-1, 1, -1)[j]; C = quad((x + .34 * s_ * (1 - e), y - .22 * (1 - e), .012 + .02 * j + .92 * (1 - e)), .68, asp(n), roll=rl + 38 * s_ * (1 - e), yaw=-24 * s_ * (1 - e), pitch=20 * (1 - e)); im = shadow(im, n, C, v, (.012 + .10 * (1 - e), -.018 - .12 * (1 - e), -.008 - .5 * (1 - e)), 12 + 60 * (1 - e), .75); im = draw(im, n, C, v, shade=1.0)
    for j, (h_, x, y) in enumerate(((H1, .80, .185), (H2, .17, .375), (H3, .80, .575))):                          # 1, 2, 3
        if t < CAP + .12: im = LT.slam(im, LT.word(str(j + 1), 330, fill='#ffe04a', low='#ff8a1f', shadow='#a3121f'), t - h_ + .05, W * x, H * y, rot=(6, -6, 5)[j], big=2.6, shake=14, flash=False, out=CAP - .06 - h_ + .05); im = LT.slam(im, LT.box(('SEPT 1941', 'NOV 1941', 'JAN 1942')[j], 58, fill='#ffffff'), t - h_ - .02, W * x, H * (y + .098), rot=(-3, 3, -3)[j], big=1.8, shake=6, flash=False, out=CAP - .06 - h_ - .02)
    if t > CAP - .22:                                                                                            # the last words of the last story (page 52 of The Eagle 4)
        T('ecap', PAGE('eagle4/p51.jpg', CPB, 4.0, sat=1.1)); e = np.clip((t - CAP + .22) / .22, 0, 1) ** 2; C = quad((-.01 + .2 * (1 - e), .02 - .3 * (1 - e), .10 + .8 * (1 - e)), .94, asp('ecap'), roll=-3 - 26 * (1 - e)); im = shadow(im, 'ecap', C, v, (.03, -.04, -.05), 26 + 40 * (1 - e), .8); im = draw(im, 'ecap', C, v)
    if t > GLI - .1:
        full, ghost, grey, m, kk, cp = sadpage(); p = sm(FAD, FAD + 1.08, t) * 1.30 - .12; a = sm(-.07, .07, kk - p) if False else np.clip((p + .10 - (1 - kk)) / .20, 0, 1); a = a * m; z = .80 * sm(FAD + .2, 4.3, t); base = full * (1 - z) + grey * z; o = base * (1 - a) + ghost * a; a2 = cp * sm(FAD + .62, FAD + 1.22, t); yl = np.float32((92, 214, 232)); o = o * (1 - a2) + (yl * (1 - z) + (yl.mean() * np.float32((.86, .97, 1.03)) * .80 + 34) * z) * a2; _t['sadp'] = [np.dstack([np.clip(o, 0, 255).astype(np.uint8)[..., ::-1], np.full(o.shape[:2], 255, np.uint8)])]; C = quad(PC, .84, asp('sadp'), roll=1.6); im = shadow(im, 'sadp', C, v, (.03, -.04, -.03), 24, .8); im = draw(im, 'sadp', C, v)
    st = LT.stamp('CANCELLED', 190, sub='JAN 1942', col='#c40f1c', seed=4); lb = lab2('CANCELLED', 'JAN 1942')
    if t >= CAN - .13:
        pos = pt(v, Cc.mean(0)); pc = pt(v0 if False else v, Cc.mean(0)); im = LT.slam(im, lb, t - CAN + .13, pc[0] + 6, pc[1] + 215 * (1.1 / max(.5, v.p[2])), scale=fit(lb, .86) * (1.12 / max(.5, v.p[2])), rot=7, big=3.2, shake=26)
    dk = sm(2.2, 4.4, t); f = pt(v, hd + np.array((0, .02, 0))) / W; g = sm(GLI, GLI + .6, t); cx, cy = lerp(.48, f[0], g), lerp(.80, f[1], g); im = im * LM(lambda X, Y: (.46 - .42 * dk) + (.74 - .10 * dk) * pool(cx, cy, .82 - .25 * dk)(X, Y))
    if t > 1.95: im = dust(im, t * 1.3, int(150 * sm(1.95, 3.2, t)), 8, .30, (.015, .075))
    im = hit(im, t, H1, .010); im = hit(im, t, H2, .010); im = hit(im, t, H3, .010); im = hit(im, t, CAN, .020); return punch(im, t, CAN)
def lab2(a, b, size=190):
    k = ('lab2', a, b, size)
    if k not in _t:
        s_ = LT.stamp; LT.stamp = lambda tx, sz, seed=5: s_(tx, sz, sub=b, seed=seed); _t[k] = label(a, size, seed=11); LT.stamp = s_; _t.pop(('lab', a, size), None)
    return _t[k]

# ================================================================ E12: And in 1993, Marvel finally brings her back. As a bad guy.
YR0, YR1, UP_, BAD = .16, 1.28, 1.58, 3.04
def floor():
    if 'floor' not in _t: q = np.clip(noise(1200, 900, 160, 9, 3)[..., None] * 6 + np.float32((34, 40, 62)), 0, 255); q *= (1 - .55 * (np.abs((np.arange(900) % 150) - 75) > 73))[None, :, None]; _t['floor'] = [tex(q.astype(np.uint8))]
    return 'floor'
def floorshadow(im, n, C, v, h, amt=.62):
    G = C.copy(); G[0] = C[3] + np.array((.26, 0, -.62)) * h * .8; G[1] = C[2] + np.array((.26, 0, -.62)) * h * .8; G[:, 1] = P.FY + .004; q = _warp(n, G, v)
    if q is None: return im
    b, x0, y0, x1, y1 = q; m = cv2.GaussianBlur(b[..., 3], (0, 0), 8).astype(np.float32)[..., None] / 255; im[y0:y1, x0:x1] *= 1 - amt * m; return im
def E12(i, t):
    floor(); T('sq', CUT('sq', 12)); T('e_sad', CUT('e_sad', 10)); FY = P.FY; hh = 1.10; up = back((t - UP_) / .52, 1.5) if t > UP_ else 0; up = min(up, 1.0 + .5 * (up - 1)); lie = sm(UP_ - .02, UP_ + .10, t); b = t - BAD; th = 180 * sm(BAD - .16, BAD + .07, t); hope = sm(YR1 - .04, YR1 + .25, t) * (1 - sm(BAD - .10, BAD - .02, t)); bad = sm(BAD - .09, BAD - .01, t)
    sw = sm(UP_ - .06, UP_ + .56, t); v = View((.06 * math.sin(t * 1.3) - .02, lerp(.42 - .10 * t, -.20, sw) + .06 * sm(BAD, 4.1, t), lerp(1.34 - .08 * t, 1.50, sw) - .30 * sm(BAD + .06, 4.2, t)), yaw=2 - 1.2 * t, pitch=lerp(-35 + 3 * t, .5, sm(UP_ - .12, UP_ + .34, t)) - .8 * bad, roll=lerp(-5 + 4 * t, 0, sw) + .8 * math.sin(t * 2) * sw)
    bgd = keep('e12a', lambda: grad(H, W, '#171226', '#2a2038')); im = bgd * (1 - hope * 0); cx, cy = pt(v, np.array((0, FY + .62, -.5)))
    if hope > 0: g = keep('e12b', lambda: rays(grad(H, W, '#ffcf5a', '#ff8a2e'), .48, .46, '#fff0b4', 26, 11, 0, .9)); im = im * (1 - hope) + turn(g, 1.2, 9 * t) * hope
    if bad > 0: g = keep('e12c', lambda: halft(rays(grad(H, W, '#d3121b', '#3a040c'), .48, .42, '#8c0a14', 26, 5, 0, .9), '#1a0206', np.clip(grid(H, W)[1] / H * 1.6 - .7, 0, 1), 26)); im = im * (1 - bad) + turn(g, 1.2, -6 * b) * bad
    im = P.ground(im, 'floor', v, (-3.4, 3.4), (-1.35, 1.9), 1.0 + .75 * hope + .2 * bad)
    n, yaw = ('sq', th) if th < 90 else ('e_sad', th - 180); pit = -86 * (1 - up) - (0 if b < 0 else 5 * sm(.12, .9, b)); w = hh / asp(n) * (1 if n == 'sq' else .98); x0 = 0.0; C = quad((x0, FY + .012 + .02 * (1 - lie), .12 if n == 'sq' else .10), w, asp(n), yaw=yaw + (3 * math.sin(t * 2) if b < 0 else 0), pitch=pit, roll=(1 - lie) * -4 + .8 * math.sin(t * 2.2) - (0 if b < 0 else 3.2 * sm(.10, .8, b)), ax=(.5, 1))
    if up > .3: im = floorshadow(im, n, C, v, hh * min(1, up))
    gl = lerp(.62, 1.05, hope) if b < -.1 else 1.0; im = draw(im, n, C, v, shade=gl, tint=lerp(lerp((.74, .76, .92), (1.06, 1.02, .92), hope), (1.05, .56, .50), bad))
    if hope > 0: im = glow(im, [(cx, cy - 60, 760, '#ffd98a', .30 * hope)]); im = beams(im, W * .52, -140, '#fff1c0', .55 * hope, 12, 21, .16 * t, 2.2)
    if t < YR1:                                                                                                  # the years run: days and nights pass over her
        ph = 4.5 * (t / YR1) ** 1.1; f = ph % 1; day = math.sin(math.pi * f); im = im * LM(lambda X, Y: .34 + (1.35 * day) * pool(-.25 + 1.5 * f, 1.05, .80)(X, Y)); im = dust(im, t * 2.5, 90, 5, .30, (.03, .07))
        for a, x, y, z in np.random.RandomState(4).rand(16, 4):                                                    # empty pages are blown over the floor
            d = t - .05 - 1.0 * a
            if 0 < d < .5: T('leaf', lambda: tex(np.full((130, 96, 3), (214, 232, 242), np.uint8))); Q = quad((1.1 - 4.6 * d, -.55 + .8 * y + .25 * math.sin(d * 9), .1 + .5 * z), .13 + .07 * z, 1.36, yaw=700 * d + 90 * x, pitch=500 * d * z, roll=200 * d); im = draw(im, 'leaf', Q, v, shade=.80)
    fl = 1 if b > 0 and i % 13 in (5, 6) else 0; im = im * LM(lambda X, Y: lerp(1.0, .28 + .86 * pool(cx / W, cy / W, .66)(X, Y), 1.0) if b > 0 else 1.0 * (1 - .32 * hope) + .50 * hope * pool(cx / W, cy / W, .72)(X, Y)) * (1 - .22 * fl) if t >= YR1 else im
    f0 = pt(v, np.array((0, FY + .02, .15))); im = dirt(im, t, UP_ + .02, f0[0], f0[1] - 40, 150, 3, 1.1); im = dirt(im, t, UP_ + .30, f0[0], f0[1], 90, 8, .9)
    if UP_ < t < 3.0: im = dust(im, t, 46, 9, .75, (.01, -.10))
    if t >= YR0 - .10 and t < BAD + .02:
        u = np.clip((t - YR0) / (YR1 - YR0), 0, 1); yr = 1942 + int(round(51 * sm(0, 1, u) ** 1.0)); d = t - YR1; mv = sm(YR1 + .12, UP_ + .06, t); sp = LT.word(str(yr), 400, fill='#ffffff', low='#ffd22e', shadow='#d11a2a', skew=.08); k = .86 + .10 * u; k = k * (1 + (.22 * math.exp(-d * 14) if d >= 0 else .03 * math.sin(t * 80))) * lerp(1, .64, mv); al = 1 - sm(BAD - .14, BAD - .02, t)
        if d < 0:
            for j in (2, 1): im = LT.place(im, LT.word(str(max(1942, yr - j)), 400, fill='#ffffff', low='#ffd22e', shadow='#d11a2a', skew=.08), W * .475, H * lerp(.225, .098, mv) + 150 * j * u * (1 - u) * 2.2, k * (1 - .06 * j), 3, .20)
        im = LT.place(im, sp, W * .475, H * lerp(.225, .098, mv), k * np.clip((t - YR0 + .10) / .10, .3, 1), 3 + (0 if d >= 0 else 1.2 * math.sin(t * 60)), al)
        if d >= 0: im = im * (1 - .40 * math.exp(-d * 26)) + .40 * math.exp(-d * 26)
        mb = LT.box('MARVEL', 84, fill='#ffffff'); im = LT.slam(im, mb, t - 1.40 + .13, W * lerp(.72, .665, mv), H * lerp(.225, .098, mv) + 150 * lerp(1, .70, mv), rot=-4, big=2.2, shake=8, flash=False, out=BAD - .16 - 1.40 + .13)
    if 0 <= b < .045: im = im * .5 + np.float32((1, .2, .15)) * .5
    sp = label('BAD GUY', 210, seed=5); im = LT.slam(im, sp, b + .06, W * .475, H * .592, scale=fit(sp, .80), rot=-6, dur=.10, big=3.2, shake=26); im = hit(im, t, YR1, .014); im = hit(im, t, BAD + .04, .020); return punch(im, t, BAD + .04, .05)
