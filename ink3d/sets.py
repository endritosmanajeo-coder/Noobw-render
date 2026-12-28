# the places of our film, drawn once each
from cast import *
TIME = dict(night=((12, 14, 52), (40, 40, 112), (112, 84, 158), (62, 58, 124), (38, 36, 92), (22, 20, 60)), deep=((8, 10, 40), (22, 26, 84), (66, 58, 130), (44, 44, 104), (28, 28, 76), (16, 16, 50)), dawn=((74, 96, 184), (238, 146, 150), (255, 220, 150), (190, 128, 160), (118, 84, 138), (64, 46, 98)), day=((92, 176, 240), (150, 212, 250), (222, 242, 252), (164, 190, 222), (118, 146, 196), (84, 104, 160)), dusk=((44, 40, 110), (150, 74, 142), (255, 150, 110), (112, 72, 134), (72, 48, 108), (40, 28, 74)), grey=((74, 84, 120), (112, 122, 156), (160, 164, 186), (104, 110, 146), (76, 80, 118), (50, 54, 90)))
bx = lambda k, x, y, w, h, col, r=0, a=1.: k.drawPath(rr(x, y, w, h, r), fil(col, a, False))
def gr(k, x, y, w, h, cols, pos=None, horiz=False): k.drawRect(skia.Rect.MakeXYWH(x, y, w, h), grad(skia.Paint(), x, y, x + w if horiz else x, y if horiz else y + h, [RAW(q) if len(q) < 4 else RAW(q[:3], q[3]) for q in cols], pos))
def sky(k, T, x=-1300, y=-740, w=2600, h=1480, stars=170, hor=.72, seed=1):
    a = TIME[T]; gr(k, x, y, w, h, a[:3] + (a[2],), [0, hor * .6, hor, 1]); rs = random.Random(seed)
    if T in ('night', 'deep'):
        for i in range(stars): X, Y, r = x + rs.random() * w, y + rs.random() ** 1.3 * h * hor * .95, rs.choice([1.2, 1.6, 1.6, 2.4, 3.2]); k.drawPath(oval(X, Y, r), fil((255, 250, 226), rs.uniform(.35, 1), False)); r > 3 and glow(k, X, Y, 16, (190, 200, 255), .5)
    for i in range(7 if T != 'deep' else 4): X, Y, s = x + rs.random() * w, y + h * rs.uniform(.2, .6), rs.uniform(.7, 1.6); cloud(k, X, Y, s, mix(a[1], a[2], .45), .5, rs.random())
def cloud(k, x, y, s, col, a=.8, sd=.5): rs = random.Random(int(sd * 999)); p = PA(); [p.addOval(skia.Rect.MakeXYWH(x + i * 46 * s - 150 * s, y - rs.uniform(16, 62) * s * (1 - abs(i - 3) / 5), 120 * s, 70 * s)) for i in range(7)]; p.addRoundRect(skia.Rect.MakeXYWH(x - 150 * s, y + 4 * s, 390 * s, 38 * s), 20 * s, 20 * s); k.drawPath(p, fil(col, a, False))
def moon(k, x, y, r, halo=1.): glow(k, x, y, r * 4.2, (130, 150, 255), .5 * halo); glow(k, x, y, r * 1.9, (220, 226, 255), .5 * halo); k.drawPath(oval(x, y, r), fil((252, 248, 226), 1, False)); [k.drawPath(oval(x + a * r, y + b * r, q * r), fil((228, 220, 204), .8, False)) for a, b, q in ((-.3, -.24, .2), (.26, .2, .26), (.12, -.46, .1), (-.36, .36, .13), (.52, -.2, .09))]
def skyline(k, seed, y, x0, x1, hh, ww, col, lit=.3, wc=(255, 208, 122), ws=9, detail=1):
    rs = random.Random(seed); x = x0
    while x < x1 - 4:
        w = min(rs.uniform(*ww), x1 - x); w = x1 - x if x1 - x - w < ww[0] * .5 else w; h = rs.uniform(*hh); g = mix(col, (255, 255, 255), rs.uniform(-.02, .07)); g = tuple(max(0, q) for q in g); bx(k, x, y - h, w + 1, h + 900, g); bx(k, x + w * .8, y - h, w * .2, h + 900, mix(g, (0, 0, 20), .16)); bx(k, x - 3, y - h - 7, w + 6, 9, mix(g, (255, 255, 255), .1))
        if detail:
            q = rs.random(); m = mix(g, (0, 0, 20), .12)
            if q < .22: bx(k, x + w * .3, y - h - 34, 40, 34, m); k.drawPath(poly([(x + w * .3 - 4, y - h - 34), (x + w * .3 + 44, y - h - 34), (x + w * .3 + 20, y - h - 56)]), fil(m, 1, False)); [bx(k, x + w * .3 + i, y - h - 4, 4, 10, m) for i in (2, 34)]
            elif q < .5: bx(k, x + w * .6, y - h - 70, 3, 70, m); bx(k, x + w * .6 - 12, y - h - 56, 27, 3, m); bx(k, x + w * .6 - 8, y - h - 44, 19, 3, m)
            elif q < .7: bx(k, x + w * .2, y - h - 24, w * .36, 24, m)
        n = max(1, int((w - 16) / (ws * 2.1))); 
        for i in range(n):
            for j in range(int(min(h + 200, 900) / (ws * 2.9))):
                X, Y = x + 10 + i * (w - 16) / n, y - h + 16 + j * ws * 2.9; on = rs.random() < lit; bx(k, X, Y, ws, ws * 1.5, mix(wc, (255, 150, 90), rs.random() * .5) if on else mix(g, (0, 0, 30), .22), 1, rs.uniform(.65, 1) if on else .8)
        x += w
def city(c, T='night', x=0, y=0, z=1., far=True, seed=3, mn=(420, -330, 74), scroll=0., near=True, lit=1., hor=200):      # sky and three rows of houses behind each other; scroll moves the camera past them
    a = TIME[T]
    with cam(c, x, y, z, 0, .12): layer(c, ('sky', T, seed), lambda k: (sky(k, T, seed=seed), mn and T in ('night', 'deep') and moon(k, *mn)), sc=1.)
    for i, (par, hh, ww, l, ws, col, dy) in enumerate(((.2, (120, 330), (60, 130), .34, 6, a[3], 0), (.42, (90, 330), (90, 190), .3, 9, a[4], 70), (.72, (40, 260), (150, 300), .24, 14, a[5], 170))):
        if i == 2 and not near: break
        with cam(c, x, y, z, 0, par):
            f = lambda k, i=i, hh=hh, ww=ww, l=l, ws=ws, col=col, dy=dy: (skyline(k, seed * 10 + i, hor + dy, -1300, 1300, hh, ww, col, l * lit * (.12 if T == 'day' else .5 if T in ('dawn', 'grey') else 1), ws=ws), gr(k, -1300, hor + dy - 60, 2600, 420, [a[2] + (0,), a[2] + (.34 if i < 2 else .12,)]))
            o = (scroll * par) % 2600; layer(c, ('city', T, seed, i, lit), f, sc=1.1, x=-o); o > 1 and layer(c, ('city', T, seed, i, lit), f, sc=1.1, x=2600 - o)
def paper(k, x, y, w, h, r=0, i=0):                                                           # a child's drawing on the wall
    with at(k, x, y, r): bx(k, -w / 2, -h / 2, w, h, (250, 246, 232), 3); bx(k, -16, -h / 2 - 7, 32, 13, (255, 226, 140), 1, .8); rs = random.Random(i); q = i % 5; o = lambda P, col, wd=4: k.drawPath(blob(P, False), stk(col, wd, 1, False)); u = w / 100
    with at(k, x, y, r, u):
        if q in (0, 3): k.drawPath(oval(0, 6, 24, 22), fil((196, 120, 62), 1, False)); [k.drawPath(oval(s * 18, -13, 8), fil((196, 120, 62), 1, False)) for s in (-1, 1)]; [k.drawPath(oval(s * 8, 2, 2.6), fil((40, 26, 40), 1, False)) for s in (-1, 1)]; o([(-6, 13), (0, 17), (6, 13)], (40, 26, 40), 2.4)
        elif q == 1: o([(-34, 26), (-34, -4), (0, -30), (34, -4), (34, 26), (-34, 26)], (220, 80, 70)); o([(-8, 26), (-8, 6), (8, 6), (8, 26)], (70, 120, 200))
        elif q == 2: k.drawPath(oval(14, -12, 13), fil((255, 196, 60), 1, False)); o([(-34, 24), (-10, 4), (8, 20), (34, 2)], (70, 160, 90), 5)
        else: [(k.drawPath(oval(s * 16, -8, 9), fil(cc, 1, False)), o([(s * 16, 0), (s * 16, 20)], cc), o([(s * 16 - 9, 8), (s * 16 + 9, 8)], cc)) for s, cc in ((-1, (232, 138, 52)), (1, (246, 196, 70)))]
def book_cover(c, w=210, h=150, back=0):                                                       # The Winter Bear, our own picture book
    shape(c, rr(-w / 2, -h / 2, w, h, 8), (44, 74, 140), 5, 8, 4); bx(c, -5, -h / 2, 10, h, (32, 54, 108)); 
    with at(c, w * .26, 6, 0, w / 210): c.drawPath(oval(0, 14, 33, 22), fil((240, 246, 255))); c.drawPath(oval(-3, 6, 25, 18), fil((168, 104, 62))); c.drawPath(oval(-19, 0, 12), fil((168, 104, 62))); [c.drawPath(oval(x, -10, 4.6), fil((168, 104, 62))) for x in (-26, -13)]; line(c, [(-26, 1), (-23, 3), (-20, 1)], INK, 2.2); text(c, 'THE WINTER', 0, -42, 12, (255, 236, 170), 'Comic Relief'); text(c, 'BEAR', 0, -26, 16, (255, 236, 170), 'Comic Relief'); [c.drawPath(oval(x, y, 1.8), fil((255, 255, 255))) for x, y in ((-34, -20), (30, -12), (36, 4), (-38, 2), (20, -20))]
def bookbear(c, eyes=0., x=0, y=0, s=1., lying=1, breathe=1):
    b = sin(G.t * 1.6) * 2.4 * breathe; col, lt = (172, 108, 64), (222, 172, 122)
    with at(c, x, y, 0, s):
        if lying:
            c.drawPath(blob([(-60, 40), (-52, -14 - b), (10, -48 - b), (74, -30 - b), (104, 20), (96, 46), (0, 52)]), fil(col)); c.drawPath(oval(94, 34, 14, 11), fil(col)); c.drawPath(blob([(-60, 46), (-20, 30), (40, 34), (50, 48), (0, 56)]), fil(mix(col, INK, .16)))
            X, Y = -70, 10
        else: c.drawPath(oval(0, 40, 52, 58), fil(col)); c.drawPath(oval(0, 52, 34, 40), fil(lt)); [c.drawPath(oval(s_ * 46, 30, 15, 26), fil(col)) for s_ in (-1, 1)]; [c.drawPath(oval(s_ * 28, 92, 20, 13), fil(col)) for s_ in (-1, 1)]; X, Y = 0, -36
        [c.drawPath(oval(X + q * 28, Y - 32, 13), fil(col)) for q in (-1, 1)]; [c.drawPath(oval(X + q * 28, Y - 31, 7), fil(lt)) for q in (-1, 1)]; c.drawPath(oval(X, Y, 42, 38), fil(col)); c.drawPath(oval(X, Y + 13, 20, 15), fil(lt)); c.drawPath(oval(X, Y + 6, 7, 5), fil(INK)); line(c, [(X - 7, Y + 17), (X, Y + 20), (X + 7, Y + 17)], INK, 3)
        for q in (-1, 1):
            if eyes < .1: line(c, [(X + q * 18 - 7, Y - 5), (X + q * 18, Y - 1), (X + q * 18 + 7, Y - 5)], INK, 3.6)
            else: c.drawPath(oval(X + q * 18, Y - 4, 6, 7.5 * eyes), fil(INK)); eyes > .5 and c.drawPath(oval(X + q * 18 - 2, Y - 7, 2.2), fil((255, 255, 255)))
PAGES = {1: ('In autumn the bear', 'ate everything he saw.'), 2: ('Then he found a cave.', 'It was just his size.'), 3: ('The first snow fell.', 'Good night, said the bear.'), 4: ('And he slept', 'and slept and slept.'), 5: ('And when the snow was gone,', 'the bear opened his eyes.')}
def page(c, n, w=520, h=600, eyes=0., txt=1., num=None, sn=0.):                                   # one double page of the book
    for s in (-1, 1): p = PA(); p.moveTo(0, -h / 2 + 12); p.quadTo(s * w * .4, -h / 2 - 22, s * w, -h / 2 + 6); p.lineTo(s * w, h / 2 + 6); p.quadTo(s * w * .4, h / 2 - 22, 0, h / 2 + 12); p.close(); shape(c, p, (252, 244, 224), 6, 0, 0); c.save(); c.clipPath(p, True); c.drawRect(skia.Rect.MakeXYWH(min(0, s * w), -h, w, 2 * h), grad(skia.Paint(), 0, 0, s * 90, 0, [RAW((120, 80, 60), .34), RAW((120, 80, 60), 0)])); c.restore()
    c.save(); c.clipPath(rr(-w + 34, -h / 2 + 40, w - 74, h - 96, 18), True); X, Y = -w / 2 - 4, 0
    if n in (1, 2, 5): c.drawPaint(fil({1: (252, 222, 160), 2: (206, 226, 236), 5: (190, 232, 244)}[n])); c.drawPath(oval(X, h * .52, w * .9, h * .3), fil({1: (216, 160, 84), 2: (150, 170, 160), 5: (134, 200, 110)}[n]))
    else: c.drawPaint(fil((66, 92, 150))); c.drawPath(oval(X, h * .52, w * .9, h * .3), fil((236, 244, 255)))
    if n == 1: [c.drawPath(oval(X + a * w, b * h, 17), fil(q)) for a, b, q in ((-.36, -.3, (214, 80, 60)), (-.28, -.36, (236, 150, 60)), (.3, -.33, (214, 80, 60)), (.36, -.24, (236, 150, 60)))]; bookbear(c, 1, X, 70, 1.35, 0); [c.drawPath(oval(X + 56 + i * 15, 100 - i * 8, 10), fil((180, 40, 80))) for i in range(3)]
    if n == 2: c.drawPath(blob([(X - 60, 180), (X - 20, -40), (X + 90, -110), (X + 210, -30), (X + 230, 200)]), fil((128, 130, 150))); c.drawPath(blob([(X + 30, 190), (X + 40, 50), (X + 100, 10), (X + 160, 60), (X + 168, 190)]), fil((52, 44, 74))); bookbear(c, 1, X - 100, 90, 1.05, 0)
    if n >= 3:
        if n == 5: c.drawPath(oval(X + 120, -170, 50), fil((255, 214, 90)))
        else: [c.drawPath(oval(X - w * .45 + (i * 97) % (w * .9), -h / 2 + ((i * 61 + G.t * (26 + i % 5 * 7)) % (h * .9)), 3 + i % 4), fil((255, 255, 255), .95)) for i in range(46)]
        c.drawPath(blob([(X - 210, 190), (X - 190, 20), (X - 60, -100), (X + 80, -96), (X + 200, 30), (X + 214, 190)]), fil((236, 244, 255) if n < 5 else (128, 130, 150))); c.drawPath(blob([(X - 160, 176), (X - 140, 40), (X - 20, -44), (X + 110, -20), (X + 158, 176)]), fil((56, 44, 74))); bookbear(c, eyes if n != 3 else (1 if num == 3.5 else .45), X + 4, 110, 1.18, 1)
        n == 5 and [(line(c, [(X + a, 200), (X + a + 3, 160)], (70, 150, 80), 6), [c.drawPath(oval(X + a + 3 + cos(j * 1.257) * 11, 152 + sin(j * 1.257) * 11, 8), fil(q)) for j in range(5)], c.drawPath(oval(X + a + 3, 152, 7), fil((255, 226, 110)))) for a, q in ((-180, (250, 120, 150)), (-140, (255, 255, 255)), (170, (250, 120, 150)), (206, (255, 180, 90)))]
        if n == 4: [text(c, 'z', X - 60 + i * 34 + sin(G.t * 2 + i) * 6, -10 - i * 38, 40 + i * 14, (255, 240, 190), 'Comic Relief') for i in range(3)]; c.drawPath(blob([(X - 230, 210), (X - 160, 150), (X, 160), (X + 160, 148), (X + 230, 210)]), fil((236, 244, 255)))
    c.restore(); a, b = PAGES[n]
    for i, s in enumerate((a, b)): text(c, s, w / 2 + 14, -40 + i * 66, 38 if n != 5 else 33, (70, 48, 62), 'Comic Relief', a=cl(txt * 2 - i))
    text(c, str(num if num and num != 3.5 else {5: 24}.get(n, n)), w / 2 + 14, h / 2 - 46, 46, (190, 110, 84), 'Comic Relief')
def clock(c, s=1., hour=0., back=0, stop=0, key=0., shake=0., words=1., glowa=0., mini=0):                       # the old alarm clock. back=1: the other side
    with at(c, noise(G.t * 40, 1) * shake * 5, noise(G.t * 43, 2) * shake * 4, noise(G.t * 37, 3) * shake * .05, s):
        br, bd = (214, 158, 66), (150, 96, 44)
        for q in (-1, 1): shape(c, tube([(q * 62, 88), (q * 78, 108), (q * 88, 128)], 17, 13), bd, 6, 3)
        for q in (-1, 1):
            with at(c, q * 60, -106, q * .5 + noise(G.t * 50, q) * shake * .14): shape(c, blob([(-44, 14), (-36, -20), (0, -36), (36, -20), (44, 14), (0, 20)]), br, 6, 9, 5); c.drawPath(oval(-12, -14, 9, 5), fil((255, 240, 190), .8))
        q = cos(key); shape(c, rr(112, -9, 34, 18, 4), bd, 6, 3, 0); shape(c, blob([(142, 0), (150, -34 * abs(q) - 7), (176, -40 * abs(q) - 7), (186, 0), (176, 40 * abs(q) + 7), (150, 34 * abs(q) + 7)]), (236, 192, 100) if q > 0 else (206, 156, 78), 6, 5, 4); c.drawPath(oval(163, 0, 6), fil(bd))
        shape(c, tube([(-34, -128), (0, -164), (34, -128)], 9, 9), bd, 5, 0); shape(c, oval(0, 0, 122), br, 7, 16, 7); c.drawPath(oval(0, 0, 100), stk(mix(bd, INK, .3), 6))
        if back:
            c.drawPath(oval(0, 0, 97), fil((176, 124, 58))); c.drawPath(oval(0, 0, 88), stk((120, 78, 48), 2.5)); [(c.drawPath(oval(cos(a) * 80, sin(a) * 80, 6), fil((110, 72, 48))), line(c, [(cos(a) * 80 - 3, sin(a) * 80 - 3), (cos(a) * 80 + 3, sin(a) * 80 + 3)], (60, 36, 36), 2)) for a in (1.1, 2.04, 4.24, 5.18)]
            for i, (q, z) in enumerate((('Someone', 24), ('who loves you', 24), ('will sleep it', 24), ('for you.', 24))): text(c, q, 0, -30 + i * 27, z, (52, 28, 38), 'Crimson Text', a=cl(words * 4 - i)); text(c, q, .9, -28.8 + i * 27, z, (255, 220, 150), 'Crimson Text', a=.3 * cl(words * 4 - i))
        else:
            c.drawPath(oval(0, 0, 97), fil((250, 240, 214))); glowa and c.drawPath(oval(0, 0, 97), fil((120, 255, 240), glowa * .5, False)); [line(c, [(sin(i * pi / 6) * 88, -cos(i * pi / 6) * 88), (sin(i * pi / 6) * (74 if i % 3 else 66), -cos(i * pi / 6) * (74 if i % 3 else 66))], INK, 7 if i % 3 == 0 else 4) for i in range(12)]
            if not mini: text(c, 'TAKE THE', 0, 28, 20, (150, 60, 60), 'Comic Relief', a=words); text(c, 'NIGHT', 0, 50, 24, (150, 60, 60), 'Comic Relief', a=words)
            m = hour % 1 * 2 * pi; hh = hour / 12 * 2 * pi; line(c, [(0, 0), (sin(hh) * 44, -cos(hh) * 44)], INK, 11); line(c, [(0, 0), (sin(m) * 70, -cos(m) * 70)], INK, 7); sc = (int(G.t * 2) / 2 if not stop else 0) * 2 * pi / 8; line(c, [(0, 0), (sin(sc) * 76, -cos(sc) * 76)], (214, 60, 60), 3); c.drawPath(oval(0, 0, 9), fil((214, 60, 60))); c.drawPath(blob([(-70, -56), (-30, -84), (-20, -76), (-62, -46)]), fil((255, 255, 255), .5))
def trophy(c, s=1.):
    with at(c, 0, 0, 0, s): gold = (250, 196, 66); [c.drawPath(tube([(q * 44, -120), (q * 92, -100), (q * 40, -56)], 13, 11), stk(INK, 10)) or c.drawPath(tube([(q * 44, -120), (q * 92, -100), (q * 40, -56)], 13, 11), fil(gold)) for q in (-1, 1)]; shape(c, blob([(-56, -146), (56, -146), (50, -76), (18, -34), (-18, -34), (-50, -76)], k=.6), gold, 6, 13, 6); shape(c, poly([(-10, -36), (10, -36), (16, -10), (-16, -10)]), gold, 5, 5, 0); shape(c, rr(-40, -12, 80, 26, 5), (92, 56, 60), 6, 6, 0); text(c, '10', 0, -78, 44, (170, 104, 30), 'Anton')
