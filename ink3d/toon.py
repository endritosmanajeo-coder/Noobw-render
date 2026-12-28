# toon.py - our own cartoon studio (27 Dec 2026). Skia draws people, light, props; post.c finishes a picture. Everything can be used again.
import skia, numpy as np, math, random, os, ctypes, cv2
from math import sin, cos, pi, hypot, atan2, acos
cv2.setNumThreads(1); W, H = 1920, 1080; INK = (32, 20, 54); PA = skia.Path; HERE = os.path.dirname(os.path.abspath(__file__))
class G: t = 0.; amp = {}; ls = 1.                                                                    # clock of the whole film and loudness of the spoken lines
class Light:
    def __init__(s): s.set()
    def set(s, amb=(1, 1, 1), sh=(.66, .60, .84), rim=(255, 226, 170), ra=0., d=(-.55, -.83)): s.amb, s.sh, s.rim, s.ra, s.d = amb, sh, rim, ra, d
L = Light()
cl = lambda x, a=0., b=1.: a if x < a else b if x > b else x
mix = lambda a, b, k: tuple(a[i] + (b[i] - a[i]) * k for i in range(3)); lerp = lambda a, b, k: a + (b - a) * k
def ease(x): x = cl(x); return x * x * (3 - 2 * x)
def outc(x): x = cl(x); return 1 - (1 - x) ** 3
def inc(x): x = cl(x); return x ** 3
def back(x, k=1.9): x = cl(x) - 1; return 1 + x * x * ((k + 1) * x + k)                       # arrives, goes a little too far, comes back
def seg(t, a, b): return cl((t - a) / (b - a)) if b != a else float(t >= a)
def spring(t, f=2.2, damp=5.): return 1 - math.exp(-damp * max(t, 0)) * cos(2 * pi * f * max(t, 0)) if t > 0 else 0.
def noise(t, k=0): return .5 * sin(t * 1.7 + k * 1.3) + .3 * sin(t * 2.9 + k * 2.1 + 1) + .2 * sin(t * 5.3 + k * 3.7 + 2)
def K(col, a=1., dark=False):
    m = L.amb; m = (m[0] * L.sh[0], m[1] * L.sh[1], m[2] * L.sh[2]) if dark else m; return skia.Color4f(cl(col[0] * m[0] / 255), cl(col[1] * m[1] / 255), cl(col[2] * m[2] / 255), a)
RAW = lambda col, a=1.: skia.Color4f(cl(col[0] / 255), cl(col[1] / 255), cl(col[2] / 255), a)
def fil(col, a=1., lit=True, dark=False, mode=None):
    p = skia.Paint(AntiAlias=True); p.setColor4f(K(col, a, dark) if lit else RAW(col, a)); mode is not None and p.setBlendMode(mode); return p
def stk(col, w, a=1., lit=True, mode=None):
    p = fil(col, a, lit, mode=mode); p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(w); p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join); return p
PLUS, MULT, SCREEN = skia.BlendMode.kPlus, skia.BlendMode.kMultiply, skia.BlendMode.kScreen
class at:                                                                                   # a moved, turned, scaled corner of the picture; the light stays where it is
    def __init__(s, c, x=0, y=0, r=0, sx=1, sy=None): s.a = c, x, y, r, sx, sx if sy is None else sy
    def __enter__(s):
        c, x, y, r, sx, sy = s.a; c.save(); c.translate(x, y); r and c.rotate(math.degrees(r)); (sx != 1 or sy != 1) and c.scale(sx, sy); s.o = L.d; dx, dy = L.d; L.d = ((dx * cos(r) + dy * sin(r)) * (-1 if sx < 0 else 1), (-dx * sin(r) + dy * cos(r)) * (-1 if sy < 0 else 1)); return c
    def __exit__(s, *a): s.a[0].restore(); L.d = s.o
def oval(x, y, rx, ry=None): p = PA(); ry = rx if ry is None else ry; p.addOval(skia.Rect.MakeLTRB(x - rx, y - ry, x + rx, y + ry)); return p
def rr(x, y, w, h, r=0): p = PA(); p.addRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r); return p
def poly(P, close=True): p = PA(); p.moveTo(*P[0]); [p.lineTo(*q) for q in P[1:]]; close and p.close(); return p
def blob(P, close=True, k=1.):                                                              # smooth line through all points
    n = len(P); p = PA(); p.moveTo(*P[0]); g = (lambda i: P[i % n]) if close else (lambda i: P[max(0, min(n - 1, i))])
    for i in range(n if close else n - 1): a, b, d, e = g(i - 1), g(i), g(i + 1), g(i + 2); p.cubicTo(b[0] + (d[0] - a[0]) * k / 6, b[1] + (d[1] - a[1]) * k / 6, d[0] - (e[0] - b[0]) * k / 6, d[1] - (e[1] - b[1]) * k / 6, d[0], d[1])
    close and p.close(); return p
def curve(P, n=14):                                                                         # points on a soft curve through 3 points (or more)
    if len(P) == 3: (ax, ay), (bx, by), (cx, cy) = P; qx, qy = 2 * bx - (ax + cx) / 2, 2 * by - (ay + cy) / 2; return [((1 - u) ** 2 * ax + 2 * u * (1 - u) * qx + u * u * cx, (1 - u) ** 2 * ay + 2 * u * (1 - u) * qy + u * u * cy) for u in [i / n for i in range(n + 1)]]
    o = []; m = len(P)
    for i in range(m - 1):
        a, b, d, e = P[max(0, i - 1)], P[i], P[i + 1], P[min(m - 1, i + 2)]
        for j in range(5): u = j / 5; o.append(tuple(.5 * (2 * b[q] + (d[q] - a[q]) * u + (2 * a[q] - 5 * b[q] + 4 * d[q] - e[q]) * u * u + (3 * b[q] - a[q] - 3 * d[q] + e[q]) * u ** 3) for q in (0, 1)))
    return o + [P[-1]]
def tube(P, w0, w1, cap=True, wf=None):                                                     # arm, leg, tail: a soft tube that gets thinner
    Q = curve(P); n = len(Q); A, B = [], []
    for i, (x, y) in enumerate(Q):
        a, b = Q[max(0, i - 1)], Q[min(n - 1, i + 1)]; d = hypot(b[0] - a[0], b[1] - a[1]) or 1; nx, ny = -(b[1] - a[1]) / d, (b[0] - a[0]) / d; w = (wf(i / (n - 1)) if wf else lerp(w0, w1, i / (n - 1))) / 2; A.append((x + nx * w, y + ny * w)); B.append((x - nx * w, y - ny * w))
    if cap: x, y = Q[-1]; a = Q[-2]; d = hypot(x - a[0], y - a[1]) or 1; A.append((x + (x - a[0]) / d * w1 * .42, y + (y - a[1]) / d * w1 * .42)); x, y = Q[0]; a = Q[1]; d = hypot(x - a[0], y - a[1]) or 1; B.append((x + (x - a[0]) / d * w0 * .42, y + (y - a[1]) / d * w0 * .42))
    return blob(A + B[-1:] * (not cap) + B[::-1][(not cap):] if not cap else A + B[:-1][::-1] + B[-1:])
def shape(c, p, col, o=5, sh=14, rim=5, ink=INK, a=1.):                                       # outline, colour, soft cartoon shadow, bright edge
    o and c.drawPath(p, stk(ink, 2 * o * G.ls, a)); c.drawPath(p, fil(col, a))
    if sh or (rim and L.ra):
        c.save(); c.clipPath(p, True)
        if sh: q = PA(p); q.offset(L.d[0] * sh, L.d[1] * sh); q.toggleInverseFillType(); c.drawPath(q, fil(col, a, dark=True))
        if rim and L.ra: q = PA(p); q.offset(-L.d[0] * rim, -L.d[1] * rim); q.toggleInverseFillType(); c.drawPath(q, fil(L.rim, L.ra * a, lit=False))
        c.restore()
line = lambda c, P, col=INK, w=5, a=1., lit=True: c.drawPath(blob(P, False) if len(P) > 2 else poly(P, False), stk(col, w, a, lit))
def grad(p, x0, y0, x1, y1, cols, pos=None, radial=False):
    C = [q.toColor() if isinstance(q, skia.Color4f) else q for q in cols]; p.setShader(skia.GradientShader.MakeRadial((x0, y0), x1, C, pos) if radial else skia.GradientShader.MakeLinear([(x0, y0), (x1, y1)], C, pos)); return p
def glow(c, x, y, r, col, a=.6, mode=PLUS, sy=1., flat=0):                                             # light that shines into the air
    p = skia.Paint(AntiAlias=True); p.setBlendMode(mode); c.save(); c.translate(x, y); sy != 1 and c.scale(1, sy); grad(p, 0, 0, r, 0, [RAW(col, a), RAW(col, a * (.8 if flat else .42)), RAW(col, a * (.36 if flat else .12)), RAW(col, 0)], [0, .34, .66, 1], True); c.drawCircle(0, 0, r, p); c.restore()
def beam(c, pts, col, a0=.5, a1=0., mode=PLUS): p = skia.Paint(AntiAlias=True); p.setBlendMode(mode); x0, y0 = pts[0][0] / 2 + pts[1][0] / 2, pts[0][1] / 2 + pts[1][1] / 2; x1, y1 = pts[2][0] / 2 + pts[3][0] / 2, pts[2][1] / 2 + pts[3][1] / 2; grad(p, x0, y0, x1, y1, [RAW(col, a0), RAW(col, a1)]); c.drawPath(poly(pts), p)
_tf = {}
def face_(name, style='Bold'):
    if (name, style) not in _tf: _tf[name, style] = skia.Typeface(name, dict(Bold=skia.FontStyle.Bold(), Normal=skia.FontStyle.Normal(), Italic=skia.FontStyle.Italic())[style])
    return _tf[name, style]
def text(c, s, x, y, size=60, col=(255, 255, 255), font='Archivo Black', al=.5, o=0, ink=INK, a=1., lit=False, track=0, style='Bold', r=0, fallback='DejaVu Sans'):
    f = skia.Font(face_(font, style), size); f.setSubpixel(True); f.setEdging(skia.Font.Edging.kAntiAlias)
    if any(g == 0 for g in f.textToGlyphs(s)): f = skia.Font(skia.FontMgr().matchFamilyStyleCharacter(fallback, skia.FontStyle.Bold(), ['en'], ord([q for q in s if f.unicharToGlyph(ord(q)) == 0][0])) or face_(fallback), size)
    w = sum(f.getWidths(f.textToGlyphs(s))) + track * max(0, len(s) - 1); c.save(); c.translate(x, y); r and c.rotate(math.degrees(r)); X = -w * al
    def go(p):
        if not track: c.drawString(s, X, 0, f, p); return
        q = X
        for ch in s: c.drawString(ch, q, 0, f, p); q += f.measureText(ch) + track
    o and go(stk(ink, 2 * o, a, lit)); go(fil(col, a, lit)); c.restore(); return w
# ---------- people
def ik(a, b, l1, l2, bend):
    d = hypot(b[0] - a[0], b[1] - a[1]); g = atan2(b[1] - a[1], b[0] - a[0]); m = (l1 + l2) * .999
    if d > m: b = (a[0] + cos(g) * m, a[1] + sin(g) * m); d = m
    d = max(d, abs(l1 - l2) + 1e-3); q = acos(cl((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1)); return (a[0] + cos(g + bend * q) * l1, a[1] + sin(g + bend * q) * l1), b
POSE = dict(x=0, y=0, s=1., f=1, hy=0, lean=0, tilt=0, yaw=0, pitch=0, hx=0, bob=0, al=(-.2, .94), ar=(.2, .94), bl=1, br=-1, hl='fist', hr='fist', hal=0, har=0, ll=(0, 0), lr=(0, 0), kl=1, kr=-1, fl=0, fr=0, front='', behind='', open=1., lx=0, ly=0, low=0, brow=0, by=0, m=.25, mo=0, mw=1., tired=0, blush=.5, tear=0, sweat=0, shut='sleep', wind=0., wv=1., back=0, ear=0, teeth=1, gap=0, isz=1., noblink=0, big=1, look=None, legs=1, squash=0, scarf=1, gl=0)
def pose(*a, **k): d = {}; [d.update(q) for q in a]; d.update(k); return d
def blend(p, q, k):                                                                          # from one pose to another
    if k <= 0: return p
    if k >= 1: return q
    a, b, o = {**POSE, **p}, {**POSE, **q}, {}
    for n in b: u, v = a[n], b[n]; o[n] = lerp(u, v, k) if isinstance(v, (int, float)) and isinstance(u, (int, float)) and n not in ('f', 'back', 'bl', 'br', 'kl', 'kr') else tuple(lerp(i, j, k) for i, j in zip(u, v)) if isinstance(v, tuple) and isinstance(u, tuple) else (u if k < .5 else v)
    return o
def keys(t, *K_):                                                                            # keys(t, (0, pose), (.5, pose, ease), ...)
    for i in range(len(K_) - 1):
        if t < K_[i + 1][0]: e = K_[i + 1][2] if len(K_[i + 1]) > 2 else ease; return blend(K_[i][1], K_[i + 1][1], e(seg(t, K_[i][0], K_[i + 1][0])))
    return K_[-1][1]
def blink(t, k=0): u = (t + k * 1.37) % 3.4; v = (t + k * 1.37) % 7.9; return 1 - (1 - abs(cl(u / .16) * 2 - 1)) * (u < .16) - .0 * v
def person_spec(**k): return {**dict(R=80, T=118, LG=92, sw=44, hw=42, aw=29, lw=33, skin=(248, 200, 164), hair=(72, 42, 44), iris=(126, 74, 34), top=(232, 138, 52), top2=(252, 216, 152), pants=(54, 62, 104), shoe=(244, 240, 232), kind='', hk='short', hat='', glasses=0, beard=0, stache=0, old=0, scarf=None, long=0, eye=1., brow=None, cheek=(255, 120, 110), nose=0, fringe=0, sleeve=None, glove=None), **k}
def ex(R, p, ax, ay): a, b = ax + p['yaw'] * .95, ay + p['pitch'] * .6; return R * .86 * sin(a), R * .92 * sin(b), max(.12, cos(a)) / max(.2, cos(ax))
def eye(c, S, p, side):
    R = S['R']; x, y, kx = ex(R, p, .43 * side, .12); op = p['open'] * (1 if p.get('noblink') else blink(G.t, S.get('bk', 0))); rx, ry = .178 * R * S['eye'], .245 * R * S['eye']; skd = mix(S['skin'], (120, 60, 90), .28)
    with at(c, x, y, 0, kx, 1):
        if op < .13:
            q = [(-rx * 1.05, 0), (0, ry * .38), (rx * 1.05, 0)] if p['shut'] == 'sleep' else [(-rx * 1.05, ry * .25), (0, -ry * .42), (rx * 1.05, ry * .25)]; line(c, q, INK, .062 * R); p['shut'] == 'sleep' and line(c, [(side * rx * 1.02, 0), (side * rx * 1.4, ry * .12)], INK, .045 * R)
        else:
            e = oval(0, 0, rx, ry); c.save(); c.clipPath(e, True); c.drawPath(e, fil((255, 253, 250))); c.drawPath(oval(0, -ry * .95, rx * 1.3, ry * .62), fil((190, 186, 222), .8))
            ix, iy = p['lx'] * rx * .48, p['ly'] * ry * .42; ir = rx * .92 * p['isz']; c.drawPath(oval(ix, iy, ir, ir * 1.24), fil(mix(S['iris'], (20, 10, 30), .5))); c.drawPath(oval(ix, iy + ir * .34, ir * .84, ir * .84), fil(S['iris'])); c.drawPath(oval(ix, iy + ir * .72, ir * .6, ir * .4), fil(mix(S['iris'], (255, 240, 170), .45))); c.drawPath(oval(ix, iy - ir * .02, ir * .54, ir * .68), fil((22, 12, 34)))
            h = .75 + .25 * L.amb[2]; c.drawPath(oval(ix - ir * .32, iy - ir * .52, ir * .34, ir * .4), fil((255, 255, 255), h, False)); c.drawPath(oval(ix + ir * .38, iy + ir * .42, ir * .15), fil((255, 255, 255), .8 * h, False))
            if p['gl']: c.drawPath(oval(ix, iy, ir, ir * 1.12), fil((120, 255, 240), p['gl'], False, mode=PLUS))
            ly = -ry + 2 * ry * (1 - cl(op)); cur = ry * .28 * (1 if op > .5 else .2); lid = PA(); lid.moveTo(-rx * 1.3, -ry * 1.4); lid.lineTo(rx * 1.3, -ry * 1.4); lid.lineTo(rx * 1.3, ly + cur); lid.quadTo(0, ly - cur, -rx * 1.3, ly + cur); lid.close(); op < .97 and c.drawPath(lid, fil(skd))
            if p['low']: q = ry - 2 * ry * p['low'] * .5; lo = PA(); lo.moveTo(-rx * 1.3, ry * 1.4); lo.lineTo(rx * 1.3, ry * 1.4); lo.lineTo(rx * 1.3, q + ry * .25); lo.quadTo(0, q - ry * .3, -rx * 1.3, q + ry * .25); lo.close(); c.drawPath(lo, fil(S['skin'])); c.drawPath(lo, stk(INK, .03 * R))
            if op < .97: q = PA(); q.moveTo(-rx * 1.3, ly + cur); q.quadTo(0, ly - cur, rx * 1.3, ly + cur); c.drawPath(q, stk(INK, .075 * R))
            c.restore(); c.drawPath(e, stk(INK, .032 * R))
            if op >= .97: a = PA(); a.addArc(skia.Rect.MakeLTRB(-rx, -ry, rx, ry), 192, 156); c.drawPath(a, stk(INK, .075 * R))
            S.get('lash') and line(c, [(side * rx * .86, -ry * .5), (side * rx * 1.32, -ry * .82)], INK, .045 * R)
        if p['tired']: line(c, [(-rx * .8, ry * 1.22), (0, ry * 1.42), (rx * .8, ry * 1.22)], mix(S['skin'], (90, 50, 120), .62), .055 * R, .85 * p['tired'])
    if p['tear']:
        u = (G.t * .55 + side * .23) % 1; X = x + side * rx * .4 * kx; Y = y + ry * .9 + u * R * .62; c.drawPath(oval(X, Y, .05 * R, .075 * R), fil((170, 225, 255), .95 * p['tear'])); c.drawPath(oval(x, y + ry * .74, rx * .8 * kx, ry * .2), fil((200, 235, 255), .75 * p['tear']))
def mouth(c, S, p):
    R = S['R']; x, y, kx = ex(R, p, 0, .56 if not S['beard'] else .52); w = .2 * R * p['mw']; m, o = p['m'], p['mo']
    with at(c, x, y, 0, kx, 1):
        if o < .06: line(c, [(-w, -m * w * .55), (0, m * w * .55), (w, -m * w * .55)], mix(INK, (120, 30, 50), .3), .05 * R); return
        h = o * .34 * R; q = PA(); q.moveTo(-w, -m * w * .5); q.quadTo(0, -m * w * .1 - h * .25, w, -m * w * .5); q.cubicTo(w * 1.08, h * .9, -w * 1.08, h * .9, -w, -m * w * .5); q.close(); c.drawPath(q, stk(INK, .055 * R)); c.drawPath(q, fil((112, 26, 48))); c.save(); c.clipPath(q, True); c.drawPath(oval(0, h * .82, w * .72, h * .42), fil((240, 110, 112)))
        if p['teeth'] and o > .16:
            c.drawPath(rr(-w * .86, -m * w * .5 - h * .3, w * 1.72, h * .34 + .03 * R, 4), fil((255, 252, 246)))
            if p['gap']: c.drawPath(rr(w * .02, -h * .5 - w * .5, w * .42, h * .9 + w * .3, 3), fil((112, 26, 48)))
        c.restore()
def features(c, S, p):
    R = S['R']; sk = S['skin']
    for q in (-1, 1): x, y, kx = ex(R, p, .74 * q, .44); p['blush'] and kx > .2 and c.drawPath(oval(x, y, .15 * R * kx, .09 * R), fil(S['cheek'], .42 * p['blush']))
    if S['old']:
        for q in (-1, 1): x, y, kx = ex(R, p, .56 * q, .5); line(c, [(x - q * .06 * R, y - .1 * R), (x, y), (x - q * .02 * R, y + .12 * R)], mix(sk, (110, 50, 60), .5), .03 * R); x, y, kx = ex(R, p, .82 * q, .1); line(c, [(x, y), (x + q * .09 * R, y - .05 * R)], mix(sk, (110, 50, 60), .5), .026 * R); line(c, [(x, y + .05 * R), (x + q * .09 * R, y + .07 * R)], mix(sk, (110, 50, 60), .5), .026 * R)
    eye(c, S, p, -1); eye(c, S, p, 1); x, y, kx = ex(R, p, .02, .34); n = .05 + .05 * S['nose']; c.drawPath(oval(x + p['yaw'] * .05 * R, y, n * R * 1.25, n * R), fil(mix(sk, (226, 96, 80), .42))); mouth(c, S, p)
    bc = S['brow'] or mix(S['hair'], INK, .3); u = ((G.t * .8) % 1)
    for q in (-1, 1):
        x, y, kx = ex(R, p, .43 * q, -.27 - p['by'] * .16); b = p['brow']; w = .17 * R; hh = .1 * R
        with at(c, x, y, 0, kx, 1): line(c, [(-w * q, -b * hh), (0, -.045 * R), (w * q, b * hh)], bc, .068 * R)
    if S['stache']: x, y, kx = ex(R, p, 0, .47); shape(c, blob([(x - .3 * R * kx, y + .06 * R), (x - .12 * R * kx, y - .07 * R), (x, y - .03 * R), (x + .12 * R * kx, y - .07 * R), (x + .3 * R * kx, y + .06 * R), (x, y + .05 * R)]), S['hair'], .02 * R, 4, 0)
    if S['glasses']:
        E = [ex(R, p, .43 * q, .12) for q in (-1, 1)]; [(c.drawPath(oval(a, b, .27 * R * k, .29 * R), fil((200, 235, 255), .16)), c.drawPath(oval(a, b, .27 * R * k, .29 * R), stk((40, 34, 60), .045 * R))) for a, b, k in E]; line(c, [(E[0][0] + .27 * R * E[0][2], E[0][1]), (E[1][0] - .27 * R * E[1][2], E[1][1])], (40, 34, 60), .045 * R)
    if p['sweat']: x, y, kx = ex(R, p, .78, -.3); shape(c, blob([(x, y - .12 * R + u * .2 * R), (x + .07 * R, y + .05 * R + u * .2 * R), (x, y + .1 * R + u * .2 * R), (x - .07 * R, y + .05 * R + u * .2 * R)]), (150, 215, 255), .02 * R, 0, 0, a=p['sweat'])
def hairpoints(R, yw, kind):
    F = dict(short=[(.92, .1), (.74, -.3), (.5, -.12), (.26, -.42), (0, -.2), (-.26, -.44), (-.52, -.14), (-.76, -.32), (-.92, .1)], side=[(.92, .1), (.8, -.24), (.4, -.5), (-.1, -.42), (-.5, -.16), (-.8, -.08), (-.92, .14)], flat=[(.93, .16), (.84, -.18), (.42, -.24), (0, -.22), (-.42, -.24), (-.84, -.18), (-.93, .16)], high=[(.92, .06), (.8, -.42), (.4, -.62), (0, -.66), (-.4, -.62), (-.8, -.42), (-.92, .06)], part=[(.93, .2), (.86, -.12), (.6, -.4), (.16, -.66), (-.2, -.5), (-.62, -.3), (-.86, -.1), (-.93, .2)])[kind]
    return [((q + yw * .2 * (1 - abs(q) ** 2)) * R, y * R) for q, y in F]
def head(c, S, p):
    p = {**POSE, **p}; R = S['R']; yw = p['yaw']; sk = S['skin']; hc = S['hair']; o = 5 * R / 80; sh = 13 * R / 80; e = p['ear']
    with at(c, 0, 0, 0, 1 + p['squash'] * .5, 1 - p['squash'] * .5):
        if S['kind'] == 'bear':
            top = S['top']; dk = mix(top, (60, 14, 50), .62)
            for q in (-1, 1):
                x, y = (q * .84 - yw * .3) * R, (-.92 - abs(e) * .06) * R
                with at(c, x, y, q * .35 + e * .5): shape(c, oval(0, 0, .37 * R, .35 * R), top, o, sh * .7); p['back'] or c.drawPath(oval(yw * .05 * R, .05 * R, .22 * R, .2 * R), fil(S['top2']))
            shape(c, blob([(-1.18 * R, .1 * R), (-1.05 * R, -.62 * R), (-.5 * R, -1.12 * R), (.06 * R, -1.22 * R), (.6 * R, -1.08 * R), (1.08 * R, -.58 * R), (1.18 * R, .12 * R), (.98 * R, .7 * R), (.5 * R, 1.02 * R), (0, 1.08 * R), (-.5 * R, 1.02 * R), (-.98 * R, .7 * R)]), top, o, sh * 1.6, 6)
            if p['back']: line(c, [(0, -1.2 * R), (.05 * R, -.2 * R), (0, .9 * R)], mix(top, INK, .45), .035 * R); return
            ox, oy, rx, ry = yw * .3 * R, .13 * R, (.95 - .2 * abs(yw)) * R, .86 * R; op = oval(ox, oy, rx, ry); c.drawPath(oval(ox, oy, rx + .1 * R, ry + .1 * R), stk(INK, o * 1.1)); c.drawPath(oval(ox, oy, rx + .1 * R, ry + .1 * R), fil(mix(top, (255, 236, 190), .34))); c.drawPath(op, stk(INK, o * 1.5)); c.drawPath(op, fil(dk)); c.save(); c.clipPath(op, True)
            f = oval(yw * .24 * R, .16 * R, .88 * R, .84 * R); shape(c, f, sk, o * .8, sh, 0); c.drawPath(oval(ox, oy - ry * .86, rx * 1.1, ry * .62), fil(mix(sk, (150, 60, 90), .5), .5)); features(c, S, p); b = e * .06 * R
            F = [(-1.1, -.2), (-.86, .02), (-.7, -.26), (-.5, -.1), (-.3, -.34), (-.02, -.12 + .02), (.2, -.36), (.46, -.14), (.62, -.32), (.86, .0), (1.1, -.2)]; hp = PA(); hp.moveTo(-1.3 * R, -1.3 * R)
            Q = [((q + yw * .26) * R + b, y * R) for q, y in F]; hp.lineTo(Q[0][0], Q[0][1])
            for i in range(1, len(Q)): a, d = Q[i - 1], Q[i]; dn = i % 2; hp.quadTo(a[0] + (d[0] - a[0]) * (.25 if dn else .75), (d[1] if dn else a[1]) * (.55 if dn else .55) + (a[1] if dn else d[1]) * .45, d[0], d[1])
            hp.lineTo(1.3 * R, -1.3 * R); hp.close(); shape(c, hp, hc, o * .7, 6, 0); line(c, [((-.55 + yw * .26) * R, -.5 * R), ((-.2 + yw * .26) * R, -.6 * R), ((.2 + yw * .26) * R, -.58 * R)], mix(hc, (255, 210, 180), .4), .05 * R, .8); c.restore(); return
        k = S['hk']; w = sin(G.t * 2.1) * .03
        if k == 'puffs':
            for q in (-1, 1):
                with at(c, (q * .98 - yw * .34) * R, (-.42 + abs(e) * .05) * R, q * (.25 + e * .5) + w): shape(c, blob([(0, -.36 * R), (q * .34 * R, -.24 * R), (q * .44 * R, .08 * R), (q * .24 * R, .38 * R), (-q * .1 * R, .26 * R), (-q * .16 * R, -.1 * R)]), hc, o, sh * .8); c.drawPath(oval(-q * .06 * R, .0, .09 * R, .12 * R), fil(S['top2']))
        elif k == 'bun': shape(c, oval(-yw * .4 * R, -1.0 * R, .4 * R, .36 * R), hc, o, sh * .7); shape(c, oval(-yw * .1 * R, -.1 * R, 1.0 * R, 1.0 * R), hc, o, sh)
        elif k in ('long', 'bob'): b = 1.35 if k == 'long' else .82; shape(c, blob([(-1.02 * R - yw * .1 * R, .1 * R), (-.94 * R, -.6 * R), (0, -1.08 * R), (.94 * R, -.6 * R), (1.02 * R - yw * .1 * R, .1 * R), (1.0 * R, b * R), (.4 * R, (b + .1) * R), (-.4 * R, (b + .1) * R), (-1.0 * R, b * R)]), hc, o, sh)
        elif k == 'pony': shape(c, tube([(-yw * .6 * R - .1 * R, -.8 * R), (-yw * R - .72 * R, -.75 * R), (-yw * R * 1.1 - (1.12 + w) * R, .5 * R)], .44 * R, .12 * R), hc, o, 8); shape(c, oval(-yw * .08 * R, -.12 * R, 1.0 * R, .98 * R), hc, o, sh)
        elif k == 'curly': shape(c, blob([((1.12 + .1 * (i % 2)) * R * cos(a) - yw * .08 * R, (1.08 + .1 * (i % 2)) * R * sin(a) - .16 * R) for i, a in enumerate([pi * .92 + j * pi * 1.16 / 13 for j in range(14)])] + [(.7 * R, .5 * R), (-.7 * R, .5 * R)]), hc, o, sh)
        elif k == 'afro': shape(c, blob([(1.32 * R * cos(a) * (1 + .03 * (i % 2)), 1.26 * R * sin(a) * (1 + .03 * (i % 2)) - .24 * R) for i, a in enumerate([j * pi / 9 for j in range(18)])]), hc, o, sh)
        for q in (-1, 1): x = (q * .93 - yw * .22) * R; abs(yw) * q > -.5 and shape(c, oval(x, .14 * R, .15 * R, .19 * R), sk, o, 5)
        shape(c, blob([(-.93 * R, 0), (-.8 * R, -.62 * R), (0, -.97 * R), (.8 * R, -.62 * R), (.93 * R, 0), (.82 * R + yw * .05 * R, .56 * R), (.4 * R + yw * .1 * R, .9 * R), (yw * .12 * R, .97 * R), (-.4 * R + yw * .1 * R, .9 * R), (-.82 * R + yw * .05 * R, .56 * R)]), sk, o, sh, 5)
        if S['beard']: c.save(); c.clipPath(oval(0, .02 * R, .97 * R, .98 * R), True); shape(c, blob([(-1.0 * R, .1 * R), (-.66 * R, .36 * R), (-.3 * R + yw * .14 * R, .34 * R), (yw * .14 * R, .4 * R), (.3 * R + yw * .14 * R, .34 * R), (.66 * R, .36 * R), (1.0 * R, .1 * R), (1.1 * R, 1.2 * R), (-1.1 * R, 1.2 * R)]), hc, o * .8, 8, 0); c.restore()
        if p['back']: shape(c, blob([(-.96 * R, .1 * R), (-.82 * R, -.64 * R), (0, -1.0 * R), (.82 * R, -.64 * R), (.96 * R, .1 * R), (.7 * R, .76 * R), (0, .9 * R), (-.7 * R, .76 * R)]), hc if k != 'bald' else sk, o, sh)
        else:
            features(c, S, p)
            if k != 'bald':
                fr = S['fringe'] or dict(short='short', puffs='flat', bun='high', long='part', bob='flat', pony='side', curly='short', afro='high').get(k, 'short'); Q = hairpoints(R, yw, fr); h = PA(); h.moveTo(-.95 * R, .1 * R); h.cubicTo(-1.02 * R, -.7 * R, -.5 * R, -1.06 * R, 0, -1.05 * R); h.cubicTo(.5 * R, -1.06 * R, 1.02 * R, -.7 * R, .95 * R, .1 * R)
                for i in range(1, len(Q)): a, d = Q[i - 1], Q[i]; h.quadTo((a[0] + d[0]) / 2, max(a[1], d[1]) if fr == 'short' and i % 2 else (a[1] + d[1]) / 2 - .02 * R, d[0], d[1])
                h.close(); shape(c, h, hc, o * .9, 8, 5); line(c, [(-.5 * R + yw * .1 * R, -.74 * R), (-.16 * R, -.86 * R), (.2 * R, -.84 * R)], mix(hc, (255, 220, 200), .38), .05 * R, .8)
        ht = S['hat']; hcol = S.get('hatc', S['top'])
        if ht == 'cap': shape(c, blob([(-1.0 * R, -.34 * R), (-1.02 * R, -.74 * R), (-.5 * R, -1.16 * R), (.5 * R, -1.16 * R), (1.02 * R, -.74 * R), (1.0 * R, -.34 * R), (0, -.46 * R)]), hcol, o, sh); shape(c, blob([(-.74 * R + yw * .3 * R, -.42 * R), (yw * .4 * R, -.54 * R), (.74 * R + yw * .3 * R, -.42 * R), (.5 * R + yw * .5 * R, -.2 * R), (-.5 * R + yw * .5 * R, -.2 * R)]), mix(hcol, INK, .5), o, 5); shape(c, oval(yw * .4 * R, -.78 * R, .14 * R, .15 * R), (250, 205, 90), o * .6, 3)
        if ht == 'beanie': shape(c, blob([(-1.02 * R, -.3 * R), (-.98 * R, -.86 * R), (-.3 * R, -1.24 * R), (.4 * R, -1.24 * R), (1.0 * R, -.84 * R), (1.02 * R, -.3 * R), (0, -.44 * R)]), hcol, o, sh); shape(c, blob([(-1.06 * R, -.22 * R), (-1.04 * R, -.5 * R), (0, -.66 * R), (1.04 * R, -.5 * R), (1.06 * R, -.26 * R), (0, -.46 * R)]), mix(hcol, (255, 255, 255), .22), o, 5)
        if ht == 'chef': shape(c, blob([(-.72 * R, -.6 * R), (-1.06 * R, -1.1 * R), (-.7 * R, -1.62 * R), (-.1 * R, -1.56 * R), (.3 * R, -1.74 * R), (.86 * R, -1.5 * R), (1.04 * R, -1.04 * R), (.72 * R, -.6 * R)]), (250, 248, 244), o, sh); shape(c, rr(-.76 * R, -.84 * R, 1.52 * R, .32 * R, 8), (255, 255, 255), o, 5)
        if ht == 'beret': shape(c, blob([(-1.0 * R, -.5 * R), (-1.16 * R, -.86 * R), (-.3 * R, -1.24 * R), (.8 * R, -1.1 * R), (1.1 * R, -.66 * R), (.5 * R, -.56 * R)]), hcol, o, sh)
        if ht == 'swim': shape(c, blob([(-.97 * R, -.16 * R), (-.92 * R, -.7 * R), (0, -1.08 * R), (.92 * R, -.7 * R), (.97 * R, -.16 * R), (0, -.34 * R)]), hcol, o, sh)
        if ht == 'band': shape(c, blob([(-.98 * R, -.24 * R), (-.96 * R, -.5 * R), (0, -.66 * R), (.96 * R, -.5 * R), (.98 * R, -.24 * R), (0, -.4 * R)]), hcol, o * .8, 4)
        if ht == 'crown': shape(c, poly([(-.6 * R, -.72 * R), (-.7 * R, -1.3 * R), (-.3 * R, -1.02 * R), (0, -1.44 * R), (.3 * R, -1.02 * R), (.7 * R, -1.3 * R), (.6 * R, -.72 * R)]), (255, 206, 72), o, 6)
def hand(c, x, y, a, kind, sk, r=15, side=1):
    if kind == 'none': return
    with at(c, x, y, a - pi / 2):                                                             # the hand looks along +y
        o = r * .3
        if kind == 'glove': shape(c, blob([(-r * 1.3, 0), (-r * 1.5, r * 1.3), (-r * .4, r * 2.4), (r * .9, r * 2.2), (r * 1.6, r * 1.1), (r * 1.2, -r * .1)]), (214, 48, 56), o, 8); line(c, [(-r * .7, r * 1.5), (0, r * 1.2), (r * .6, r * 1.6)], (120, 20, 40), o * .7); return
        if kind in ('open', 'flat'):
            sp = .34 if kind == 'open' else .1
            for i in range(4): g = (i - 1.5) * sp; shape(c, tube([(sin(-g) * r * .5, r * .6), (sin(-g) * r * 1.2, r * 1.2), (sin(-g) * r * 1.9, r * (1.95 - .12 * abs(i - 1.5)))], r * .62, r * .5), sk, o, 0, 0)
            shape(c, tube([(side * r * .5, r * .3), (side * r * 1.1, r * .7), (side * r * 1.5, r * 1.2)], r * .62, r * .5), sk, o, 0, 0); c.drawPath(oval(0, r * .55, r * .95, r * .9), fil(sk)); return
        if kind == 'point': shape(c, tube([(0, r * .5), (0, r * 1.4), (0, r * 2.4)], r * .66, r * .54), sk, o, 0, 0)
        shape(c, oval(0, r * .62, r * 1.08, r * 1.04), sk, o, r * .4, 3); line(c, [(-side * r * .1, r * .5), (side * r * .5, r * .7), (side * r * .55, r * 1.1)], mix(sk, INK, .6), o * .6)
def shoe(c, x, y, a, col, f=1, big=1.):
    with at(c, x, y, a, f * big, big): shape(c, blob([(-19, -26), (8, -28), (20, -16), (38, -11), (42, 0), (-18, 0), (-23, -10)]), col, 5, 8, 4); c.drawPath(rr(-19, -5, 59, 6, 3), fil(mix(col, (255, 255, 255), .55)))
def ribbon(x, y, n, ln, w, wind, wv, ph, hang=(0, 1)):                                       # one end of the scarf: hangs down, or flies in the wind
    P = [(x, y)]; a0 = atan2(hang[1], hang[0]); a1 = pi if wind < 0 else 0.; k = cl(abs(wind)); ds = ln / n
    for i in range(1, n + 1): u = i / n; g = a0 + (a1 - a0 if a0 <= pi / 2 + .01 or wind < 0 else a1 - a0) * k * (.62 + .38 * u) + (.12 + .5 * k * wv) * u * sin(G.t * (3.2 + 5 * k) - u * 4.2 + ph); P.append((P[-1][0] + cos(g) * ds, P[-1][1] + sin(g) * ds))
    return P
def scarftail(c, S, P, w):
    Q = tube(P, w * .8, w * 1.25, False); shape(c, Q, S['scarf'], 5, 9, 4); C = curve(P); n = len(C); c.save(); c.clipPath(Q, True)
    for f in (.66, .8, .93):
        i = int(f * (n - 1)); a, b = C[i - 1], C[i]; d = hypot(b[0] - a[0], b[1] - a[1]) or 1; nx, ny = -(b[1] - a[1]) / d, (b[0] - a[0]) / d; line(c, [(b[0] + nx * w, b[1] + ny * w), (b[0] - nx * w, b[1] - ny * w)], S['scarf2'], w * .26)
    c.restore(); a, b = C[-3], C[-1]; g = atan2(b[1] - a[1], b[0] - a[0])
    for i in range(4): q = (i - 1.5) * w * .32; X, Y = b[0] - sin(g) * q, b[1] + cos(g) * q; line(c, [(X, Y), (X + cos(g) * w * .5, Y + sin(g) * w * .5)], S['scarf'], w * .2)
def person(c, S, p, t=0):
    p = {**POSE, **p}; R, T, LG, sw, hw, sk = S['R'], S['T'], S['LG'], S['sw'], S['hw'], S['skin']; br = sin(G.t * 2.2 + S.get('bk', 0)) * 1.6; yw = p['yaw']; sq = p['squash']
    with at(c, p['x'], p['y'], 0, p['s'] * p['f'] * (1 + sq * .6), p['s'] * (1 - sq * .6)):
        hx, hy = p['hx'], -LG - 6 + p['hy']; ln = p['lean']; up = (sin(ln), -cos(ln)); rt = (cos(ln), sin(ln)); nk = (hx + up[0] * T, hy + up[1] * (T + br)); q = 1 - .45 * abs(yw)
        sl = (hx + up[0] * (T - 16) - rt[0] * sw * q, hy + up[1] * (T - 16 + br) - rt[1] * sw * q); sr = (hx + up[0] * (T - 16) + rt[0] * sw * q, hy + up[1] * (T - 16 + br) + rt[1] * sw * q); la = T * .52 + 6; ll = LG * .5 - 6; A = 2 * la; slv = S['sleeve'] or S['top']; aw, lw = S['aw'], S['lw']
        def leg(s):
            a = (hx + (s * hw * .5) * q, hy + 4); b = p['ll' if s < 0 else 'lr']; b = (s * hw * .56 * q + b[0] * LG, b[1] * LG - 16); k, b = ik(a, b, ll, ll, p['kl' if s < 0 else 'kr']); shoe(c, b[0], b[1] + 16, p['fl' if s < 0 else 'fr'], S['shoe'], (1 if yw >= .12 else -1 if yw < -.12 else s), .86 * S.get('big', 1)); shape(c, tube([a, k, b], lw * 1.12, lw * .92), S['pants'], 5, 9, 4)
        def arm(s):
            a = sl if s < 0 else sr; r = p['al' if s < 0 else 'ar']; b = (a[0] + r[0] * A, a[1] + r[1] * A); k, b = ik(a, b, la, la, p['bl' if s < 0 else 'br']); g = atan2(b[1] - k[1], b[0] - k[0]); kd = p['hl' if s < 0 else 'hr']; hand(c, b[0], b[1], g + p['hal' if s < 0 else 'har'], 'glove' if S['glove'] and kd != 'none' else kd, sk, aw * .57, -s)
            shape(c, tube([a, k, b], aw * 1.16, aw), slv, 5, 9, 4); d = (cos(g), sin(g)); shape(c, tube([(b[0] - d[0] * 9, b[1] - d[1] * 9), (b[0] - d[0] * 2, b[1] - d[1] * 2), (b[0] + d[0] * 5, b[1] + d[1] * 5)], aw * 1.18, aw * 1.18, False), S.get('cuff', mix(slv, INK, .22)), 4, 5, 0)
        far, near = (1, -1) if yw >= 0 else (-1, 1); fr = p['front'] or ('lr' if abs(yw) < .3 else 'l' if yw > 0 else 'r'); bh = p['behind']; W_ = p['wind']; sc = S['scarf'] and p['scarf']
        if sc: fl = scarftail(c, S, ribbon(nk[0] - 6, nk[1] + R * .25, 9, R * 2.5, R * .3, W_ if abs(W_) > .05 else .0, p['wv'], 0, (-.45, 1)), R * .3) if abs(W_) > .28 else None
        if p['legs']: leg(far); leg(near)
        for s in (far, near): ('l' if s < 0 else 'r') not in fr and arm(s)
        with at(c, hx, hy, ln):
            lg = S['long']; b = S['top']; w0, w1 = sw * (1 - .14 * abs(yw)), hw * (1 - .12 * abs(yw)); bt = 10 + lg; f = 1 + lg * .0035
            body = blob([(-w0 * .62, -T - 2 - br), (-w0 - 6, -T + 16 - br), (-w1 - 9, -T * .42), (-(w1 + 8) * f, bt - 8), (0, bt + 4), ((w1 + 8) * f, bt - 8), (w1 + 9, -T * .42), (w0 + 6, -T + 16 - br), (w0 * .62, -T - 2 - br)]); shape(c, body, b, 5, 17, 6); c.save(); c.clipPath(body, True); X = yw * w0 * .5; k = S['kind']
            if k == 'bear' and not p['back']: c.drawPath(oval(X, -T * .3, w0 * .74, T * .48), fil(S['top2'])); c.drawPath(oval(X + 6, -T * .16, w0 * .72, T * .36), fil(mix(S['top2'], b, .25), .5)); line(c, [(X - w0 * .5, -T * .3), (X - w0 * .58, -T * .06)], mix(b, INK, .45), 4); line(c, [(X + w0 * .5, -T * .3), (X + w0 * .58, -T * .06)], mix(b, INK, .45), 4)
            if k in ('coat', 'suit') and not p['back']: c.drawPath(poly([(X - w0 * .36, -T - 6), (X + w0 * .36, -T - 6), (X + 3, -T * .42)]), fil(S['top2'])); line(c, [(X - w0 * .4, -T), (X, -T * .4), (X, bt + 10)], mix(b, INK, .55), 4); line(c, [(X + w0 * .4, -T), (X, -T * .4)], mix(b, INK, .55), 4); [c.drawPath(oval(X + 11, -T * .28 + i * 24, 4), fil(S.get('btn', (250, 220, 130)))) for i in range(3)]
            if k == 'suit' and not p['back']: shape(c, poly([(X - 6, -T + 4), (X + 6, -T + 4), (X + 9, -T * .56), (X, -T * .46), (X - 9, -T * .56)]), S.get('tie', (190, 40, 60)), 2, 0, 0)
            if k == 'uni' and not p['back']: line(c, [(X, -T), (X, bt)], mix(b, INK, .55), 4); c.drawPath(rr(-90, -14, 180, 15), fil((36, 30, 50))); c.drawPath(rr(X - 11, -16, 22, 19, 3), fil((250, 205, 90))); c.drawPath(oval(X + w0 * .5, -T * .66, 9, 11), fil((250, 205, 90))); [c.drawPath(oval(X + 9, -T * .72 + i * 26, 3.4), fil((250, 205, 90))) for i in range(3)]
            if k == 'apron' and not p['back']: c.drawPath(rr(X - w0 * .66, -T * .72, w0 * 1.32, T * 1.6, 12), fil(S['top2'])); line(c, [(X - w0 * .6, -T * .7), (X - w0 * .4, -T)], S['top2'], 7); line(c, [(X + w0 * .6, -T * .7), (X + w0 * .4, -T)], S['top2'], 7)
            if k == 'stripes': [c.drawPath(rr(-120, -T + 14 + i * 26, 240, 11), fil(S['top2'])) for i in range(9)]
            if k == 'stars': rs = random.Random(4); [c.drawPath(poly([(sx_ + cos(a) * (8 if j % 2 == 0 else 3.6), sy_ + sin(a) * (8 if j % 2 == 0 else 3.6)) for j, a in enumerate([-pi / 2 + i * pi / 5 for i in range(10)])]), fil(S['top2'])) for sx_, sy_ in [((i % 4 - 1.5) * 30 + (i // 4 % 2) * 14, -T + 18 + (i // 4) * 30) for i in range(24)]]
            if k == 'zip' and not p['back']: line(c, [(X, -T), (X, bt)], S['top2'], 5); c.drawPath(rr(-120, -T * .62, 240, 13), fil(S['top2']))
            c.restore()
        if sc: shape(c, blob([(nk[0] - R * .62, nk[1] + 2), (nk[0] - R * .3, nk[1] - R * .16), (nk[0] + R * .3, nk[1] - R * .16), (nk[0] + R * .62, nk[1] + 2), (nk[0] + R * .5, nk[1] + R * .4), (nk[0], nk[1] + R * .54), (nk[0] - R * .5, nk[1] + R * .4)]), S['scarf'], 5, 8, 4); p['back'] or scarftail(c, S, ribbon(nk[0] + (R * .3 if yw <= .1 else -R * .25), nk[1] + R * .36, 7, R * (.95 if abs(W_) > .28 else 1.25), R * .27, W_ * .55, p['wv'], 1.7), R * .27)
        ht = p['tilt'] + ln * .45; hd = (nk[0] + sin(ht) * R * .8, nk[1] - cos(ht) * R * .8 + p['bob'])
        'H' in fr and [arm(s) for s in (far, near) if ('l' if s < 0 else 'r') in fr]
        with at(c, hd[0], hd[1], ht): head(c, S, p)
        'H' in fr or [arm(s) for s in (far, near) if ('l' if s < 0 else 'r') in fr]
def floor(c, x, y, w, a=.35): p = fil((16, 8, 34), a, False); p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, max(1., w * .07))); c.drawPath(oval(x, y, w, w * .17), p)
# ---------- camera, cached pictures, finish
class cam:
    def __init__(s, c, x=0, y=0, z=1., r=0, par=1.): s.a = c, x, y, z, r, par
    def __enter__(s): c, x, y, z, r, par = s.a; c.save(); c.translate(W / 2, H / 2); r and c.rotate(math.degrees(r)); q = 1 + (z - 1) * par; c.scale(q, q); c.translate(-x * par, -y * par); return c
    def __exit__(s, *a): s.a[0].restore()
CACHE = {}
def layer(c, key, fn, x0=-1300, y0=-740, w=2600, h=1480, sc=1.25, a=1., x=0, y=0):               # draws a set once, then only copies it
    if key not in CACHE:
        s = skia.Surface.MakeRaster(skia.ImageInfo.Make(int(w * sc), int(h * sc), skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType)); k = s.getCanvas(); k.clear(0); k.scale(sc, sc); k.translate(-x0, -y0); o = L.__dict__.copy(); fn(k); L.__dict__.update(o); CACHE[key] = s.makeImageSnapshot()
    p = skia.Paint(); p.setAlphaf(a); c.drawImageRect(CACHE[key], skia.Rect.MakeXYWH(x0 + x, y0 + y, w, h), skia.SamplingOptions(skia.FilterMode.kLinear), p)
def _lib():
    so = HERE + '/post.so'; src = HERE + '/post.c'
    if not os.path.exists(so) or os.path.getmtime(so) < os.path.getmtime(src): os.system(f'gcc -O3 -march=native -ffast-math -shared -fPIC -o {so}.{os.getpid()} {src} -lm && mv {so}.{os.getpid()} {so}')
    return ctypes.CDLL(so)
_l = None; _v = {}
def post(rgba, n=0, bloom=.55, thr=150, grain=5, vig=.42, tint=(1, 1, 1), lift=(0, 0, 0), sat=1.06, contrast=1.05):    # light blooms, corners get darker, a little film grain
    global _l; _l = _l or _lib(); s = cv2.resize(rgba, (W // 4, H // 4), interpolation=cv2.INTER_AREA)[:, :, :3]; b = cv2.subtract(s, (thr, thr, thr, 0)); b = cv2.addWeighted(cv2.GaussianBlur(b, (0, 0), 5), 1.1, cv2.GaussianBlur(cv2.resize(b, (W // 16, H // 16), interpolation=cv2.INTER_AREA), (0, 0), 5), 0, 0) if False else cv2.add(cv2.GaussianBlur(b, (0, 0), 4), cv2.resize(cv2.GaussianBlur(cv2.resize(b, (W // 16, H // 16), interpolation=cv2.INTER_AREA), (0, 0), 5), (W // 4, H // 4))); b = cv2.resize(b, (W, H), interpolation=cv2.INTER_LINEAR)
    if 'v' not in _v: y, x = np.mgrid[-1:1:H * 1j, -1:1:W * 1j]; _v['v'] = np.clip((x * x * .9 + y * y * .75), 0, 1.6).astype(np.float32); _v['g'] = np.random.default_rng(3).normal(0, 1, (H + 256, W + 256)).astype(np.float32)
    k = ('q', vig); _v[k] = _v[k] if k in _v else np.clip(256 * (1 - vig * _v['v'] ** 1.5 * .62), 0, 256).astype(np.uint16); g = ('n', grain); _v[g] = _v[g] if g in _v else np.clip(_v['g'] * grain * .8, -40, 40).astype(np.int8); r = random.Random(n); ox, oy = r.randrange(256), r.randrange(256)
    lut = np.stack([np.clip((((np.arange(256) / 255. - .5) * contrast + .5) * tint[i] * 255 + lift[i] * (1 - np.arange(256) / 255.)), 0, 255) for i in range(3)]).astype(np.uint8); out = np.empty((H, W, 3), np.uint8); P = ctypes.c_void_p
    _l.finish(P(rgba.ctypes.data), P(b.ctypes.data), P(_v[k].ctypes.data), P(_v[g].ctypes.data + oy * (W + 256) + ox), W + 256, P(lut.ctypes.data), P(out.ctypes.data), W * H, W, ctypes.c_int(int(bloom * 256)), ctypes.c_int(int(sat * 256))); return out
class Screen:
    def __init__(s): s.a = np.zeros((H, W, 4), np.uint8); s.s = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), s.a, W * 4); s.c = s.s.getCanvas()
    def clear(s, col=(0, 0, 0)): s.c.restoreToCount(1); s.c.resetMatrix(); s.c.clear(skia.Color(*[int(q) for q in col]))

_lm = [None]
def lightmap(c, base, lights=(), cm=None, a=1.):                                              # the light of a scene: everything gets darker except where lamps shine. lights: x, y, radius, colour, strength (, height)
    if _lm[0] is None: _lm[0] = skia.Surface(480, 270)
    k = _lm[0].getCanvas(); k.restoreToCount(1); k.resetMatrix(); k.clear(RAW(mix((255, 255, 255), base, a)).toColor()); k.scale(.25, .25)
    if cm: k.translate(W / 2, H / 2); q = cm[2] if len(cm) > 2 else 1.; len(cm) > 3 and k.rotate(math.degrees(cm[3])); k.scale(q, q); k.translate(-cm[0], -cm[1])
    for l in lights: glow(k, l[0], l[1], l[2], l[3], l[4] * a, PLUS, l[5] if len(l) > 5 else 1., 1)
    p = skia.Paint(); p.setBlendMode(MULT); c.save(); c.resetMatrix(); c.drawImageRect(_lm[0].makeImageSnapshot(), skia.Rect.MakeWH(W, H), skia.SamplingOptions(skia.FilterMode.kLinear), p); c.restore()
def fill(c, col, a=1., mode=None): c.save(); c.resetMatrix(); c.drawRect(skia.Rect.MakeWH(W, H), fil(col, a, False, mode=mode)); c.restore()
def talk(i, t0=0.):                                                                           # how far a mouth is open right now for a spoken line
    if i not in G.amp: return 0.
    s, e = G.amp[i]; n = int((G.t - s) * 100); return float(e[n]) if 0 <= n < len(e) else 0.
