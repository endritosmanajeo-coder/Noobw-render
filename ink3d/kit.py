# what many shots share: the bed, the stage, book pages, chess, light moods
from places import *
SH = []
def shot(anchor, tr=None, **kw): return lambda f: (SH.append((anchor, f, tr, kw)), f)[1]
def P(c, S, x, y, s=1., **k): person(c, S, dict(x=x, y=y, s=s, **k))
def LN(ra=.9, d=(.5, -.86)): L.set(amb=(.88, .87, 1.03), sh=(.58, .52, .84), rim=(200, 218, 255), ra=ra, d=d)
def LW(d=(-.8, -.6), ra=.7): L.set(rim=(255, 220, 150), ra=ra, d=d)
def LD(ra=.3): L.set(rim=(255, 255, 240), ra=ra, sh=(.72, .66, .86))
def LS(ra=.9): L.set(amb=(1, .95, 1.02), rim=(255, 220, 255), ra=ra, d=(0, -1))
hh = lambda t, a=6., k=0: (noise(t * .7, k) * a, noise(t * .63, k + 5) * a)                       # a hand holds the camera
def go(t, d, a, b, e=ease): k = e(t / d) if d else 1.; return tuple(lerp(p, q, k) for p, q in zip(a, b))   # camera from a to b
def inb(S, x, ny=104, s=1.12, **k): return S, dict(x=x, y=ny + (S['LG'] + 6 + S['T']) * s, s=s, legs=0, **{**dict(hl='none', hr='none', al=(.02, .55), ar=(-.02, .55)), **k})
def bookhands(c, x, y, a, b, w=98, r=16): [hand(c, x + q * w, y + 12, pi / 2 - q * 1.3, 'fist', s, r, q) for q, s in ((-1, a), (1, b)) if s]
def bedroom(c, cm=(0, 0, 1), T='night', season=None, papers=4, bread=0, bear=None, mimi=None, by=150, lump=(), book=(-10, 186, -.02, 1.), lamp=1., hour=21., stop=0, clk=1, front=None, behind=None, after=None, on=1., bcol=(92, 138, 196), base=None, hands=1, ls=1., mood=1., order=0, w=900, lights=None):
    with cam(c, *cm): layer(c, ('room', T, season, papers, bread), lambda k: room(k, T, season, papers, bread), x0=-1400, y0=-800, w=2800, h=1600, sc=1.15)
    day = T in ('dawn', 'day', 'dusk', 'grey'); L.set(rim=(255, 220, 150) if lamp > .3 or T in ('dawn', 'dusk') else (170, 195, 255) if not day else (255, 252, 240), ra=.75, d=(-.8, -.6) if lamp > .3 else (.8, -.6)); G.ls = ls
    with cam(c, *cm):
        behind and behind(c); [person(c, q[0], q[1]) for q in ((bear, mimi) if not order else (mimi, bear)) if q]
        blanket(c, y=by, lump=lump, col=bcol, w=w)
        if clk:
            with at(c, 600, 62, 0, .31): clock(c, 1, hour, mini=1, stop=stop)
        if book:
            with at(c, *book): book_cover(c)
            hands and bookhands(c, book[0], book[1], bear[0]['skin'] if bear and hands != 2 else mimi[0]['skin'], mimi[0]['skin'] if hands == 2 or hands == 3 else bear[0]['skin'] if bear else None, 98 * book[3], 16 * book[3])
        front and front(c)
    G.ls = 1.; B_, LL = dict(night=((92, 88, 156), [(750, -130, 640, (110, 130, 225), .5)]), deep=((78, 80, 150), [(750, -130, 760, (120, 145, 235), .6)]), dawn=((168, 142, 178), [(750, -130, 1500, (255, 196, 150), .8)]), day=((226, 222, 236), [(750, -130, 1200, (255, 250, 230), .5)]), dusk=((140, 104, 150), [(750, -130, 1300, (255, 160, 120), .8)]), grey=((150, 152, 186), [(750, -130, 1200, (200, 210, 240), .5)]))[T]
    LL = lights if lights is not None else LL + [(-600, -10, 1050, (255, 196, 128), .92 * lamp), (0, 30, 760, (255, 206, 150), .5 * lamp)] ; lightmap(c, base or B_, LL, cm, mood)
    with cam(c, *cm): lamp > .02 and not (T == 'day') and (c.drawPath(blob([(-684, 24), (-654, -80), (-546, -80), (-516, 24)], k=.5), fil((255, 232, 170), .8 * lamp, False)), glow(c, -600, -20, 330, (255, 184, 96), .55 * lamp)); on and T != 'day' and fairy(c, on=on); after and after(c)
def stagebg(c, cm=(0, 0, 1), up=0., cr=1, lt=.35, sw=.25, a=.28, ty=330):
    x, y, z = cm[:3]
    with cam(c, x * .8, y * .8, z): layer(c, 'stage', stage, x0=-1400, y0=-800, w=2800, h=1600, sc=1.); spots(c, a=a, sw=sw, ty=ty)
def stagefront(c, cm=(0, 0, 1), up=0., lt=.35, y=470):
    x, y_, z = cm[:3]
    with cam(c, x * 1.25, y_ * 1.2, 1 + (z - 1) * 1.3): crowd(c, y, up, lights=lt)
ARC = [(-800, 330, 1.12), (-560, 300, 1.02), (560, 300, 1.02), (800, 330, 1.12), (-350, 276, .94), (350, 276, .94), (-170, 262, .9), (170, 262, .9), (-990, 372, 1.22), (990, 372, 1.22)]
def ten(c, stare=1, order=None, **k):
    for i in sorted(range(10), key=lambda i: ARC[i][1]): x, y, s = ARC[i]; floor(c, x, y, 70 * s, .3); P(c, TEN[i], x, y, s, yaw=-x / 1500 if stare else 0, lx=-x / 2600, brow=-.75, m=-.25, open=.82, al=(-.24, .9), ar=(.24, .9), **k)
def turn(c, a, b, k, **kw):                                                                   # one page turns over
    e = kw.pop('ea', 0.), kw.pop('eb', 0.); na, nb = kw.pop('na', None), kw.pop('nb', None)
    def half(n, s, ey, nn): c.save(); c.clipRect(skia.Rect.MakeLTRB(-900 if s < 0 else 0, -500, 0 if s < 0 else 900, 500)); page(c, n, eyes=ey, num=nn, **kw); c.restore()
    if k <= 0: page(c, a, eyes=e[0], num=na, **kw); return
    if k >= 1: page(c, b, eyes=e[1], num=nb, **kw); return
    half(a, -1, e[0], na); half(b, 1, e[1], nb); q = cos(pi * k)
    if abs(q) > .01:
        with at(c, 0, -26 * sin(pi * k), 0, abs(q), 1): half(a if q > 0 else b, 1 if q > 0 else -1, e[0] if q > 0 else e[1], na if q > 0 else nb); bx(c, 0 if q > 0 else -530, -310, 530, 620, (60, 30, 60), 0, .3 * sin(pi * k))
def pages(c, t, d, a, b=None, at_=.5, z=(1.05, 1.16), ls=1., col=(92, 138, 196), warm=1., bgz=1., finger=None, **kw):   # we look into the open book on the blanket
    fill(c, mix(col, (20, 10, 60), .5)); k = lerp(z[0], z[1], ease(t / d)); hx, hy = hh(t, 8)
    with cam(c, hx, hy, k):
        [c.drawPath(oval(-1000 + (i % 13) * 170 + (i // 13 % 2) * 85, -560 + (i // 13) * 130, 24), fil(mix(col, (255, 255, 255), .1), .5, False)) for i in range(130)]
        fl = fil((10, 4, 30), .5, False); fl.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 26)); c.drawPath(rr(-560, -300, 1120, 660, 20), fl)
        turn(c, a, b, seg(t, at_, at_ + .55), **kw) if b else page(c, a, **{('eyes' if q == 'ea' else 'num' if q == 'na' else q): v for q, v in kw.items() if q in ('ea', 'na', 'txt')}); finger and finger(c)
    lightmap(c, (120, 104, 158), [(700, 260, 1300, (255, 206, 140), 1.0 * warm), (960, 540, 900, (255, 230, 180), .4 * warm)])
def piece(c, kind, x, y, s, col, r=0, o=5):                                                      # chess pieces
    with at(c, x, y, r, s):
        shape(c, blob([(-30, 0), (-32, -14), (-20, -20), (20, -20), (32, -14), (30, 0)], k=.7), col, o, 7, 4)
        if kind == 'p': shape(c, poly([(-16, -18), (16, -18), (8, -54), (-8, -54)]), col, o, 7, 4); shape(c, oval(0, -66, 17), col, o, 8, 4)
        elif kind == 'n': shape(c, blob([(-20, -18), (-20, -52), (-30, -74), (-12, -100), (8, -112), (24, -84), (22, -48), (20, -18)], k=.8), col, o, 9, 4); c.drawPath(oval(-4, -84, 4), fil(INK))
        elif kind == 'r': shape(c, poly([(-18, -18), (18, -18), (14, -76), (-14, -76)]), col, o, 8, 4); shape(c, poly([(-24, -74), (24, -74), (26, -104), (12, -104), (12, -94), (-12, -94), (-12, -104), (-26, -104)]), col, o, 6, 4)
        else:
            shape(c, blob([(-19, -18), (-11, -70), (-24, -104), (24, -104), (11, -70), (19, -18)], k=.8), col, o, 9, 4)
            if kind == 'q': shape(c, poly([(-24, -102), (-30, -134), (-13, -118), (0, -142), (13, -118), (30, -134), (24, -102)]), col, o, 6, 4); c.drawPath(oval(0, -146, 7), fil(col))
            else: shape(c, blob([(-22, -102), (-28, -120), (0, -130), (28, -120), (22, -102)]), col, o, 6, 4); shape(c, rr(-5, -164, 10, 36, 2), col, o * .8, 0, 0); shape(c, rr(-15, -154, 30, 10, 2), col, o * .8, 0, 0)
Wp, Bp = (250, 240, 222), (74, 56, 92)
def board(c, x, y, w, h, top=.72, thick=26):                                                    # a chessboard lying in front of us; gives back where a square is
    f = lambda i, j: (x + (i / 8 - .5) * w * lerp(top, 1, j / 8), y + h * (j / 8) ** 1.18)
    shape(c, poly([f(-.3, -.2) if 0 else (x - w * top / 2 - 14, y - 10), (x + w * top / 2 + 14, y - 10), (x + w / 2 + 20, y + h + 12), (x + w / 2 + 20, y + h + 12 + thick), (x - w / 2 - 20, y + h + 12 + thick), (x - w / 2 - 20, y + h + 12)]), (134, 82, 64), 6, 10, 0)
    for i in range(8):
        for j in range(8): c.drawPath(poly([f(i, j), f(i + 1, j), f(i + 1, j + 1), f(i, j + 1)]), fil((240, 220, 182) if (i + j) % 2 == 0 else (156, 100, 78)))
    return lambda i, j: (f(i + .5, j + .7)[0], f(i + .5, j + .7)[1], w / 8 / 74 * lerp(top, 1, (j + .5) / 8))
def note(c, x, y, s, col=(255, 236, 170), a=1., r=0):
    with at(c, x, y, r, s): q = fil(col, a, False); c.drawPath(oval(0, 0, 13, 10), q); c.drawPath(rr(10, -52, 5, 52, 2), q); c.drawPath(blob([(12, -54), (34, -38), (30, -18), (26, -34), (12, -40)]), q)
def chip(c, s, x, y, size=46, col=(255, 255, 255), bg=(26, 18, 60), k=1., a=.92):                # a small sign with words
    if k <= .01: return
    f = skia.Font(face_('Archivo Black'), size); w = f.measureText(s) + size * 1.3
    with at(c, x, y, 0, max(.01, k)): c.drawPath(rr(-w / 2, -size * .86, w, size * 1.62, size * .5), fil(bg, a, False)); text(c, s, 0, size * .32, size, col, 'Archivo Black')
def chalk(c, s, x, y, size, k=1., col=(236, 242, 255), al=.5): n = int(round(len(s) * cl(k))); f = skia.Font(face_('Comic Relief'), size); w = f.measureText(s); n and text(c, s[:n], x - w * al, y, size, col, 'Comic Relief', 0)
def void(c, t=0, col=((10, 10, 40), (34, 30, 92), (60, 44, 120)), n=1): layer(c, ('void', col), lambda k: (gr(k, -960, -540, 1920, 1080, col), [k.drawPath(oval(-960 + (i * 577.7) % 1920, -540 + (i * 311.3) % 1080, 1 + i % 3 * .8), fil((220, 226, 255), .3 + (i % 5) * .12, False)) for i in range(150)]), x0=-960, y0=-540, w=1920, h=1080, sc=1., x=960, y=540)
def zzz(c, x, y, t, s=1., col=(200, 220, 255)):
    for i in range(3): u = (t * .5 + i / 3) % 1; text(c, 'z', x + u * 70 * s + sin(u * 6 + i) * 9, y - u * 120 * s, (24 + 34 * u) * s, col, 'Comic Relief', a=sin(pi * u) * .9, o=3 * s)
def bubble(c, x, y, r, a=.8): c.drawPath(oval(x, y, r), fil((200, 235, 255), .45 * a, False)); c.drawPath(oval(x, y, r), stk((235, 248, 255), 3, a, False)); c.drawPath(oval(x - r * .35, y - r * .35, r * .18), fil((255, 255, 255), a, False))
def flash(c, a, col=(255, 255, 255)): a > .003 and fill(c, col, a)
def bars(c, k): k > 0 and [c.drawRect(skia.Rect.MakeXYWH(0, y, W, 120 * k), fil((0, 0, 0), 1, False)) for y in (0, H - 120 * k)]
def run(t, f=2.5, A=.6, B=.44, lean=.3, yaw=.78, arm=.5, bob=16):
    p = 2 * pi * f * t; a, b = cos(p), sin(p); return dict(ll=(A * a, -B * max(0, -b) - .02), lr=(-A * a, -B * max(0, b) - .02), fl=1.1 * max(0, -b) - .25 * max(0, a), fr=1.1 * max(0, b) - .25 * max(0, -a), kl=-1, kr=-1, lean=lean, yaw=yaw, hy=-bob * abs(b) + 10, al=(-arm * a + .1, .5 - .2 * abs(a)), ar=(arm * a + .1, .5 - .2 * abs(a)), bl=1, br=1, bob=2 * b)
def walk(t, f=1.5, A=.34, yaw=.6, **k): return {**run(t, f, A, .16, .05, yaw, .22, 6), 'al': (-.24 * cos(2 * pi * f * t), .9), 'ar': (.24 * cos(2 * pi * f * t), .9), **k}
def violin(c, x, y, r=0, s=1., bow=0.):
    with at(c, x, y, r, s):
        shape(c, blob([(-52, 0), (-44, -26), (-20, -24), (0, -15), (22, -21), (40, -15), (46, 0), (40, 15), (22, 21), (0, 15), (-20, 24), (-44, 26)]), (178, 88, 44), 5, 8, 4); shape(c, rr(40, -5, 74, 10, 3), (60, 36, 40), 4, 3, 0); shape(c, oval(118, 0, 9, 8), (178, 88, 44), 4, 3, 0); [line(c, [(-34, q), (112, q)], (250, 240, 220), 1.5) for q in (-3, 0, 3)]; [line(c, [(-6, q * 9), (6, q * 12)], INK, 2.6) for q in (-1, 1)]
        with at(c, 8 , -2, 1.45): line(c, [(-150 + bow * 70, 0), (110 + bow * 70, 0)], (250, 244, 230), 4); line(c, [(-150 + bow * 70, -9), (110 + bow * 70, -5)], (120, 66, 46), 6)
def track(k):                                                                                   # the sports field
    gr(k, -1300, -740, 2600, 1100, [(92, 176, 240), (170, 220, 250), (226, 242, 252)]); [cloud(k, -1000 + i * 520, -400 + (i % 2) * 110, 1.3, (255, 255, 255), .9, i / 6) for i in range(5)]; skyline(k, 15, 60, -1300, 1300, (60, 200), (90, 170), TIME['day'][3], .05, ws=8); [k.drawPath(oval(-1300 + i * 130, 56, 100, 62), fil(((104, 176, 110), (90, 160, 104))[i % 2], 1, False)) for i in range(21)]
    bx(k, -1300, 70, 2600, 90, (124, 192, 112)); bx(k, -1300, 160, 2600, 330, (214, 106, 82)); [bx(k, -1300, 160 + i * 82, 2600, 6, (255, 240, 230)) for i in range(5)]; bx(k, -1300, 494, 2600, 300, (124, 192, 112))
def scrolled(c, key, f, x, sc=1., w=2600): o = x % w; layer(c, key, f, sc=sc, x=-o); layer(c, key, f, sc=sc, x=w - o)
def roofline(c, X, items, y=330, T='night', seed=7):                                              # roofs we run over; X: how far we are; items: start, end, height
    col = TIME[T][5]
    for a, b, h in items:
        if b - X < -1500 or a - X > 1500: continue
        x0, x1 = a - X, b - X; Y = y - h; shape(c, rr(x0, Y, x1 - x0, 900, 0), mix(col, (120, 110, 190), .12), 0, 0, 0); bx(c, x0 - 14, Y, x1 - x0 + 28, 30, mix(col, (170, 160, 230), .42)); bx(c, x0 - 14, Y + 30, x1 - x0 + 28, 7, mix(col, (0, 0, 20), .5)); rs = random.Random(int(a) + seed)
        for i in range(int((x1 - x0) / 90)): [bx(c, x0 + 40 + i * 90, Y + 90 + j * 104, 40, 58, (255, 208, 122) if rs.random() < .3 else mix(col, (0, 0, 20), .4), 3) for j in range(5)]
        u = x0 + (x1 - x0) * .3; q = rs.random(); m = mix(col, (90, 84, 160), .2)
        if q < .4: bx(c, u, Y - 70, 100, 70, m, 4); bx(c, u + 8, Y - 60, 84, 34, mix(m, INK, .3), 4); [bx(c, u + 14 + i * 14, Y - 54, 5, 22, mix(m, (255, 255, 255), .15)) for i in range(6)]
        elif q < .7: bx(c, u, Y - 170, 5, 170, m); [bx(c, u - 24 + i * 5, Y - 160 + i * 20, 54 - i * 10, 5, m) for i in range(4)]
        else: bx(c, u, Y - 96, 54, 96, mix(col, (120, 70, 90), .5)); bx(c, u - 6, Y - 104, 66, 14, mix(col, (150, 90, 110), .5))
def trail(c, x, y, t, col=(255, 200, 110), n=9, v=900): [c.drawPath(oval(x - (i + 1) * v / 60 - 20 * sin(t * 9 + i), y - 60 * sin(i * 1.9 + t * 7) , 9 - i * .8), fil(col, .5 * (1 - i / n), False, mode=PLUS)) for i in range(n)]
