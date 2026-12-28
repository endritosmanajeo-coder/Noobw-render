# film.py - the frame of the long film: timeline from the voice, shots, light, render.  python3 film.py look a b | render k n | list
import sys, time, subprocess, json, os; from rooms import *; import fight as FI; from fight import put, tr, pool, giant, fdir, ip, MOON, GP, roof, ROOF, FPS
SH = []; DAYP = ((70, 150, 230), (110, 186, 244), (160, 212, 248), (206, 234, 250), (236, 246, 250)); DAWNP = ((44, 52, 130), (96, 84, 168), (214, 122, 150), (252, 176, 130), (255, 222, 150)); DUSKP = ((30, 28, 84), (72, 50, 130), (166, 78, 140), (240, 130, 110), (255, 190, 120))
def shot(anchor, **kw): return lambda f: (SH.append((anchor, f, kw)), f)[1]
if os.path.exists('amp.json'): T2.G.amp = {k: (v[0], v[1]) for k, v in json.load(open('amp.json')).items()}
SKY2 = dict(sun=lambda: pano_night(moon=(-2.72, .13), mr=300, mcol=(255, 246, 214), mc2=(255, 236, 190), mg=((255, 170, 80), (255, 224, 150)), ccol=((196, 96, 140), (240, 140, 130), (255, 196, 140)), pal=DAWNP, seed=5), gold=lambda: pano_night(moon=(-2.72, .36), mr=430, mcol=(255, 246, 214), mc2=(250, 222, 170), mg=((255, 190, 100), (255, 228, 160)), ccol=((74, 48, 120), (168, 92, 130), (250, 170, 120)), pal=((12, 12, 46), (40, 30, 98), (118, 66, 132), (232, 138, 112), (255, 208, 134))))
class Film:
    def __init__(s, ss=2): s.V = View(ss=ss); s.V.space = space_tex(); s.c = {}; s.cl = None
    def get(s, k, fn):
        if k not in s.c:
            o = s.c[k] = fn()
            if isinstance(o, Actor): o.d0 = dict(hl=getattr(o, 'hl', None), hr=getattr(o, 'hr', None), flash=getattr(o, 'flash', 0.), col=o.col, seed=getattr(o, 'seed', 0))
        return s.c[k]
    def sky(s, T='night'): return s.get(('sky', T), lambda: SKY2[T]() if T in SKY2 else pano_night(moon=(-2.72, .36), mr=400) if T == 'night' else pano_night(moon=(-2.72, .36), mr=430, mcol=(255, 96, 62), mc2=(206, 52, 50), mg=((255, 40, 40), (255, 120, 60)), ccol=((46, 14, 40), (96, 22, 48), (168, 42, 52)), pal=((8, 3, 18), (34, 6, 34), (92, 14, 44), (178, 38, 48), (252, 112, 62))) if T == 'red' else pano_night(moon=(1.2, .9), mr=2, pal=dict(day=DAYP, dawn=DAWNP, dusk=DUSKP)[T], seed=5))
    def who(s, k, i=0, bed=0): return s.get(('who', k, i, bed), lambda: Shade(h=.0165, seed=i) if k == 'shade' else Shade(size=38) if k == 'giant' else Shade(size=66) if k == 'giant2' else Shade(size=24) if k == 'giant3' else Shade(h=.0165, size=.66, seed=i) if k == 'mini' else Who(k, seed=i, bed=bed))
    def goldspace(s):                                                                       # the inside of the big one when it is warm
        a = s.get('sp0', space_tex); y = cv2.cvtColor(a[:, :, :3], cv2.COLOR_RGB2GRAY).astype(np.float32); y = np.clip(y / np.percentile(y, 99.3), 0, 1.2); X_ = [0, .12, .35, .62, .9, 1.2]; r = np.stack([np.interp(y, X_, c) for c in ((150, 178, 226, 250, 255, 255), (82, 104, 150, 200, 236, 252), (92, 88, 84, 112, 170, 236))], -1).astype(a.dtype); return np.ascontiguousarray(np.concatenate([r, a[:, :, 3:]], -1) if a.shape[2] > 3 else r)
    def city(s, lit=1.): c = s.get('city', lambda: [(g, c, sc, 0) for g, c, sc, n, wm in boxes_city()]); return [(g, k, sc * lit, n) for g, k, sc, n in c]
    def roof(s, lit=1.): return [(s.get('roof', roof), ROOF, .3 * lit, 1)] + s.city(lit)
    def set(s, k, fn): return s.get(('set', k), fn)
LOOK['k2'] = dict(LOOK['kid'], col=dict(style=1., pal={**LOOK['kid']['col']['pal'], 1: (226, 120, 70), 2: (150, 70, 60), 6: (150, 90, 50), 7: (240, 190, 130)}), face=dict(skin=SK, hair=(150, 90, 50), iris=(80, 140, 70), plaster=0)); LOOK['k3'] = dict(LOOK['mom'], col=dict(style=1., pal={**LOOK['mom']['col']['pal'], 1: (110, 180, 120), 2: (70, 120, 90), 6: (222, 176, 96), 7: (255, 236, 180)}), size=.85, face=dict(skin=(250, 212, 186), hair=(222, 176, 96), iris=(80, 120, 190), plaster=0, brow=-.2))
MO_KIND = {'k2': 'kid', 'k3': 'mom'}
_b = body
def body(kind, h=.0105): return _b(MO_KIND.get(kind, kind), h)
import people as PP; PP.body = body
# ---------- timeline
def times():
    j = json.load(open('times.json')) if os.path.exists('times.json') else None
    if j: return j
    from importlib import import_module; sys.path.insert(0, 'voice'); L_ = import_module('lines48').LINES; t = 1.; o = {}
    for v, i, tx in L_: d = len(tx.split()) / 2.6 + .3; o[i] = [t, t + d, {}]; t += d + .35
    return o
def build():
    T_ = times(); A = []
    for a, f, kw in SH:
        if '>' in a: i, x = a.split('>'); t = T_[i][1] + float(x)
        elif '+' in a: i, x = a.split('+'); t = T_[i][0] + float(x)
        elif ':' in a:
            i, w = a.split(':'); ws = T_[i][2]; t = ws.get(w.lower().split()[-1]); t = t - .06 if t is not None else None
            if t is None: from lines48 import LINES as LL; tx = [x for _, q, x in LL if q == i][0].lower(); t = T_[i][0] + (T_[i][1] - T_[i][0]) * tx.index(w.lower()) / len(tx)
        else: t = T_[a][0] - .12
        A.append([max(0, t), f, kw, a])
    A.sort(key=lambda q: q[0]); A[0][0] = 0; end = max(v[1] for v in T_.values()) + 6.5; F_ = [int(round(q[0] * FPS)) for q in A] + [int(end * FPS)]; return [(F_[i], max(1, F_[i + 1] - F_[i]), *A[i][1:]) for i in range(len(A))]
def draw(w, S, n, k):
    V = w.V; V.space = w.get('sp1', w.goldspace) if S.get('gold') else w.get('sp0', space_tex); lib.camera(ap(np.ascontiguousarray(V.R)), ap(V.eye), C.c_float(V.f)); V.draw(S['l'], S['w'], S['a'], S.get('sky') if S.get('sky') is not None else w.sky(), center=S.get('center', (0, 1, 0)), ext=S.get('ext', 4.5)); m = S.get('imp', {}).get(k); V.c.restoreToCount(1); V.c.resetMatrix()
    if m is not None: impact(V.a, m); S.get('at') is not None and lines(V.c, *V.pt(S['at'])[:2], .9, 70, (16, 8, 28) if m == 0 else (255, 255, 255), 420, seed=k)
    else: S.get('zoom') and zoomblur(V.a, *V.pt(S['zoom'][0])[:2], S['zoom'][1]); S.get('ov') and S['ov'](V)
    if S.get('flip'): V.a[:] = V.a[::-1, :, [2, 1, 0, 3]].copy()
    S.get('split') and split(V.a, S['split']); S.get('grey') and grey(V, S['grey'], S.get('greykeep', ())); S.get('hud') and S['hud'](V.c); return post(V.a, n, **{**dict(bloom=.60, contrast=1.05, sat=1.08), **S.get('post', {})})
def play(w, i, B_, sink, every=1, pre=18, only=None):
    n0, N, f, kw, a = B_[i]; d = N / FPS; [(q.__dict__.update({k: v for k, v in q.d0.items() if v is not None}), 'g_full' in q.__dict__ and q.__dict__.update(g=q.g_full)) for q in w.c.values() if isinstance(q, Actor)]; [setattr(t, 'x', None) for q in w.c.values() if isinstance(q, Actor) for t in q.tails]; cut = None
    for k in range(-pre, N):
        T2.G.t = (n0 + k) / FPS; S = f(w, max(0, k) / FPS, d); 
        if S.get('cut') != cut and k > 0: [setattr(t, 'x', None) for q in S['a'] for t in q.tails]
        r = 12 if S.get('cut') != cut and k > 0 else 1; cut = S.get('cut')
        for _ in range(r):
            for q in S['a']:
                for t in q.tails: [t.step(1 / FPS / 2 * S.get('slow', 1.), S.get('wind', (-1.2, .3, .2)), (n0 + k) / FPS + j / FPS / 2) for j in range(2)]
        if k >= 0 and (k in only if only is not None else k % every == 0): S = f(w, k / FPS, d); sink(n0 + k, draw(w, S, n0 + k, k))
# ---------- things many shots need
hh = lambda t, a=.012, k=0: np.array([noise(t * .8, k), noise(t * .7, k + 4), noise(t * .6, k + 8)]) * a
def cam(w, t, d, e0, l0, f0, e1=None, l1=None, f1=None, roll=0., e=ease, sh=.010, off=0): k = e(t / d) if d else 1.; p = lambda a, b: np.array(a, float) if b is None else np.array(a, float) * (1 - k) + np.array(b, float) * k; h_ = hh(t, sh); w.V.cam(p(e0, e1) + h_ + off, p(l0, l1) + h_ * .6 + off, lerp(f0, f1 if f1 is not None else f0, k), roll)
def cap_(c, s, x, y, k=1., size=54, r=-.02, bg=(255, 246, 214), col=INK):                       # a box with words, like in a comic
    if k <= .01: return
    w_ = skia.Font(T2.face_('Archivo Black'), size).measureText(s) + size * 1.1; z = back(cl(k), 1.5)
    with T2.at(c, x, y, r, max(.01, z)): c.drawPath(rr(-w_ / 2 + 9, -size * .78 + 10, w_, size * 1.55, 4), T2.fil((20, 10, 34), .85, False)); c.drawPath(rr(-w_ / 2, -size * .78, w_, size * 1.55, 4), T2.fil(bg, 1, False)); c.drawPath(rr(-w_ / 2, -size * .78, w_, size * 1.55, 4), T2.stk(INK, 6, 1, False)); text(c, s, 0, size * .36, size, col, 'Archivo Black')
def big(c, s, x, y, k=1., size=190, col=(255, 236, 150), r=-.03, font='Anton', a=1.):
    if k <= .01: return
    with T2.at(c, x, y, r, max(.01, back(cl(k), 2.2))): text(c, s, 9, 11, size, (20, 10, 34), font, o=13, a=a); text(c, s, 0, 0, size, col, font, o=11, a=a)
def red(S, w, k=1.):                                                                          # the night of the big one: the moon turns red
    l = S['l']; S['sky'] = w.sky('red'); L_ = lambda n, c, q=1.: setattr(l, n, A3(*[lerp(getattr(l, n)[i], c[i], q * k) for i in range(3)])); L_('suncol', (1.10, .86, .92)); L_('amb', (.74, .44, .66)); L_('shade', (.50, .46, .72)); L_('rim', (1., .52, .40)); L_('fog', (.42, .08, .20)); return S
def grey(V, k, keep=()):                                                                       # time stands still: the world becomes a pencil drawing, only he keeps his colours
    ids = np.ctypeslib.as_array(C.cast(C.c_void_p.in_dll(lib, 'ID_').value, C.POINTER(C.c_uint16)), (V.h * V.ss, V.w * V.ss))[::V.ss, ::V.ss] >> 5; m = np.isin(ids, np.array(keep, np.uint16)); g = cv2.cvtColor(V.a[:, :, :3], cv2.COLOR_RGB2GRAY); g = cv2.LUT(g, np.clip((np.arange(256) / 255.) ** .72 * 235 + 18, 0, 255).astype(np.uint8)); p = np.stack([cv2.multiply(g, np.full_like(g, 255), scale=q / 255.) for q in (.95, .97, 1.06)], -1); a = V.a[:, :, :3]; o = cv2.addWeighted(a, 1 - k, p, k, 0); o[m] = a[m]; V.a[:, :, :3] = o
def split(a, k):                                                                            # the colours of the print slip apart when it hits hard
    k = int(k)
    if k < 1: return
    r_ = a[:, :, 0].copy(); b_ = a[:, :, 2].copy(); a[:, k:, 0] = r_[:, :-k]; a[:, :-k, 2] = b_[:, k:]
def rain3(V, a=.55, n=170): ST.L.set(); K2D.rain(V.c, a, n, ang=.14)
def outside(V, kind, t, n=90, seed=1):                                                       # snow or leaves behind the window
    rs = np.random.default_rng(seed)
    for i in range(n):
        x, y, z = rs.uniform(-.6, 3.6), rs.uniform(0, 3.4), rs.uniform(-6., -2.6); v = .55 if kind == 'snow' else .42; p = np.array([x + .25 * sin(t * 1.1 + i), (y - t * v * (1 + .5 * (i % 3))) % 3.4, z]); q = V.pt(p)
        if q[2] < .2 or not V.see(p, .02): continue
        r_ = (.018 if kind == 'snow' else .035) * V.f / q[2]
        if kind == 'snow': V.c.drawPath(oval(q[0], q[1], r_), T2.fil((250, 252, 255), 1, False))
        else:
            with T2.at(V.c, q[0], q[1], t * 2 + i): V.c.drawPath(oval(0, 0, r_ * 1.5, r_ * .7), T2.stk(INK, 2.5, 1, False)); V.c.drawPath(oval(0, 0, r_ * 1.5, r_ * .7), T2.fil((((236, 128, 52), (248, 180, 66), (210, 80, 50)) if kind == 'leaves' else ((255, 178, 206), (255, 214, 228), (255, 240, 244)))[i % 3], 1, False))
def chair(a, x, z, yaw=0., y=.50, lean=0., thigh=-1.48, shin=1.48, **b): q, r = rest(); q = bend(q, thiL=((1, 0, 0), thigh), thiR=((1, 0, 0), thigh)); q = bend(q, shiL=((1, 0, 0), shin), shiR=((1, 0, 0), shin)); lean and (q := bend(q, spine=((1, 0, 0), lean * .5), chest=((1, 0, 0), lean * .5))); q = bend(q, **b) if b else q; return place(q, np.array([0, 0, 0.]), (x, y, z), yaw)
def stand(a, x, z, yaw=0., y=0., br=0., clip=None, t=0., **b): q, r = rest(); r = np.array([x, r[1] * a.size + y, z]); q, _ = place(q, r, (0, 0, 0), yaw); q = bend(q, chest=((1, 0, 0), .02 * sin(T2.G.t * 2.1 + br))); return (bend(q, **b) if b else q), r
def walk_(a, clip, t, p0, p1, d, spd=1.): K_ = Clip(clip); d_ = np.array(p1, float) - np.array(p0, float); f = atan2(d_[0], d_[2]); u = cl(t / d); tc = (t * spd) % (K_.dur - .05); q, r = K_.at(tc); q, r = place(q, r, (0, 0, 0), f - K_.yaw(tc), size=a.size); return q, r + np.array(p0, float) + d_ * u
def bedroom(w, lamp_=1., on=1., clock_=(9., 1), lumps=((-.92, .14, -1.5, -.3), (-.22, .10, -1.5, -.7)), papers=5, book_=None, rise=.02, bc=(96, 142, 204), top=-1.70, extra=(), T='night', door=0., ck=1, wallc=None): return w.set(('room', papers, door), lambda: room3(papers, door=door)) + lampset(lamp_) + fairy3(on=on) + [obj(blanket(lumps, top=top, rise=rise), {3: bc})] + (clock3((.72, .665, -1.95), rot(.12), 1., clock_[0], stop=clock_[1], words=1. if clock_[1] >= 0 else 0) if ck else []) + (book(*book_) if book_ else []) + list(extra) + w.city(1. if T == 'night' else .12)
B0, RB = np.array([-.60, .93, -1.33]), rot(pi, .38)
def reading(w, t, big_='kid', n=1, asleep=0., m_open=1., mimi_sleep=0., talk_=1., bx_=B0, mk={}, kk={}, mh=.0):   # the two of them with the book
    a, m = w.who(big_, 0, 1), w.who('mimi', 0, 1); s = a.size; q, r = sit(a, -.92, turn_=-.10, head=.06 + .42 * asleep, lean=-.16 + .06 * asleep); q = bend(q, neck=((1, 0, 0), .16 + .32 * asleep)); q = grab(q, r, 'L', bx_ + np.array([.095, -.128, -.058]), s); q = grab(q, r, 'R', bx_ + np.array([-.225, -.06, .0]), s); a.set(q, r); q, r = sit(m, -.22, turn_=.16, head=-.04 + .55 * mimi_sleep + mh, y=.63, z=-1.78); q = bend(q, neck=((1, 0, 0), .10 + .22 * mimi_sleep)); q = grab(q, r, 'R', bx_ + np.array([.22, -.07, .0]), m.size) if mimi_sleep < .5 else q; m.set(q, r)
    b_ = 1 - (((T2.G.t + .3) % 3.1) < .12); a.look(**{**dict(open=(.62 if big_ == 'kid' else .92) * b_ * (1 - asleep), tired=1. if big_ == 'kid' else 0, brow=-.4, ly=-.7, lx=.15, m=.1, mo=.25 * abs(sin(t * 9)) * talk_ * (1 - asleep)), **kk}); b_ = 1 - (((T2.G.t + 1.3) % 3.7) < .12); m.look(**{**dict(open=1. * b_ * (1 - mimi_sleep), m=.6, lx=-.35, ly=-.55, mo=.0), **mk}); return [a, m]
if __name__ == '__main__':
    import f1, f2, f2x, f3, f4, f5; from film import SH as SH_; m = sys.argv[1]; SH[:] = SH_; B_ = build()
    if m == 'list': [print(i, q[0], q[1], q[4], q[2].__name__) for i, q in enumerate(B_)]; print(sum(q[1] for q in B_) / 24)
    if m == 'look':
        a, b = int(sys.argv[2]), int(sys.argv[3]); out = sys.argv[4]; us = [float(x) for x in (sys.argv[5] if len(sys.argv) > 5 else '.2,.8').split(',')]; w = Film(1); O = []
        for i in range(a, min(b, len(B_))):
            N = B_[i][1]; ks = [min(N - 1, int(u * N)) for u in us]; t0 = time.time()
            try: P_ = {}; play(w, i, B_, lambda n, o: P_.__setitem__(n, o), only=ks); L_ = [P_[k] for k in sorted(P_)]
            except Exception as e: import traceback; tb = traceback.format_exc().split('File'); print('SHOT', i, B_[i][4], B_[i][2].__name__, repr(e)[:200], tb[-1][:200].replace('\n', ' '), [x.split('\n')[0][-40:] for x in tb[-4:-1]]); L_ = []
            while len(L_) < len(us): L_.append(np.zeros((1080, 1920, 3), np.uint8))
            for o in L_: o = cv2.resize(o[:, :, ::-1], (480, 270), interpolation=cv2.INTER_AREA); s = f'{i} {B_[i][4]} {N / 24:.1f}s'; cv2.putText(o, s, (6, 262), 0, .45, (0, 0, 0), 3); cv2.putText(o, s, (6, 262), 0, .45, (255, 255, 255), 1); O.append(o)
        O += [np.zeros_like(O[0])] * (-len(O) % 4); cv2.imwrite(out, np.vstack([np.hstack(O[i:i + 4]) for i in range(0, len(O), 4)]), [1, 87])
    if m == 'render':
        k, n = int(sys.argv[2]), int(sys.argv[3]); os.makedirs('sg', exist_ok=True); w = Film(2); g_ = sys.argv[4] if len(sys.argv) > 4 else f'0-{len(B_) - 1}'; force = '-' not in g_; todo = [int(x) for x in g_.split(',')] if force else list(range(int(g_.split('-')[0]), int(g_.split('-')[1]) + 1))
        for i in todo:
            fn = f'sg/{i:03d}_{B_[i][0]}_{B_[i][1]}.mkv'
            if not force and (os.path.exists(fn) or os.path.exists(fn + '.lock')): continue
            open(fn + '.lock', 'w').close(); t0 = time.time(); p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', '24', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', '-pix_fmt', 'yuv420p', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-f', 'matroska', fn + '.part'], stdin=subprocess.PIPE)
            try: play(w, i, B_, lambda n_, o: p.stdin.write(o.tobytes())); p.stdin.close(); p.wait(); os.rename(fn + '.part', fn)
            except Exception as e: import traceback; print('FAILED', i, traceback.format_exc()[-400:], flush=True); p.kill()
            os.remove(fn + '.lock'); print(i, B_[i][4], B_[i][1], 'pictures', round(time.time() - t0), 's', flush=True)
        print('DONE', flush=True)
