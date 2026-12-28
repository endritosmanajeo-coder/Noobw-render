# vert.py - a Short out of the long film: the same scenes, new cameras for an upright picture, subtitles in the picture
#   python3 vert.py look out.jpg | render k n | (then short_mix.py and the join at the end)
import sys, film; from film import *
import f1, f2, f2x, f3, f4, f5; from f5 import *; from film import SH as SH_
VW, VH = 1080, 1920; T2.W, T2.H = VW, VH                                                     # the finishing pass works on an upright picture too
class VView(View):                                                                            # the old cameras, opened up for a tall picture; or a camera of its own (OWN)
    K, B, U, S_, own, tt = 1., 1., 0., 0., None, (0., 1.)
    def cam(s, eye, look, fov=40., roll=0.):
        if s.own: return View.cam(s, *s.own(*s.tt, np.array(eye, float), np.array(look, float), fov, roll))
        eye, look = np.array(eye, float), np.array(look, float); z = nrm(look - eye); x = nrm(np.cross(z, (0, 1, 0))); eye = look - (look - eye) * s.B; look = look + np.array([0, s.U, 0]) + x * s.S_; eye = eye + x * s.S_ + np.array([0, s.U * .5, 0]); return View.cam(s, eye, look, math.degrees(2 * math.atan(math.tan(math.radians(fov / 2)) * s.K)), roll)
V3 = lambda *p: np.array(p, float)
# ---------- scenes that got a new version for the phone
def kick_cam(t, d, e, l, f, r): k = ease(seg(t, 1.0, 1.9)); return V3(lerp(2.35, 2.75, k), lerp(.55, .80, k), lerp(3.0, 3.35, k)) + shake(t, .92, .10), V3(lerp(.42, .62, k), lerp(1.18, 1.30, k), 0), lerp(62, 66, k), lerp(-.06, .02, k)
def v59(w, t, d):                                                                             # they jump at him from all sides - and stand still in the air
    h = w.who('hero'); q, r = put(h, '14_01', 5 + t * .3, (0, 0, 0), .42); h.set(q, r); h.look(glow_=1., iris=(40, 190, 180), brow=.9, m=1.); u = -1.1 * (1 - outc(seg(t, 0, d - .35))); E_ = tens(w, u); e = ease(t / d); g = lerp(.10, .47, e); R = lerp(4.1, 3.25, e); w.V.cam(fdir(g) * R + V3(0, lerp(.45, 1.05, e), 0), (0, lerp(1.45, 1.30, e), 0), lerp(66, 62, e), .07 * (1 - e)); k = seg(t, d - .42, d - .30)
    S = FXX(w, dict(a=[h] + E_, l=night(lw=1.2), ext=5., wind=(2, 1, -2)), t, (), .5 * (1 - k)); S['grey'] = k; S['greykeep'] = (1,); S['zoom'] = (h.p[1], .12 * max(0, 1 - abs(t - (d - .36)) * 8)); return S
def walk_cam(t, d, e, l, f, r): k = ease(t / d); h_ = hh(t, .010); return fdir(lerp(.66, .56, k)) * lerp(5.0, 5.35, k) + V3(0, lerp(.75, 1.20, k), 0) + h_, fdir(.42) * lerp(.55, 2.6, k) + V3(0, lerp(1.42, 1.32, k), 0) + h_ * .6, lerp(56, 54, k), -.03
def v62(w, t, d):                                                                             # he fixes his hair - and we are the mirror
    h = w.who('hero'); E_ = [e for i, e in enumerate(tens(w)) if i not in (0, 1)]; q, r = put(h, '135_01', .5, (0, 0, 0), .42, spine=((1, 0, 0), .12)); u = (t * 1.9) % 1.; k = sin(pi * u); eye = fdir(.40) * 1.95 + V3(0, 1.52, 0); q = bend(look(q, r, eye, .95), head=((0, 0, 1), .10 * sin(t * 5))); p, R = fk(q, r); H_ = p[BI['head']]; x, y, z = R[BI['head']][:, 0], R[BI['head']][:, 1], R[BI['head']][:, 2]
    q = grab(q, r, 'L', H_ + x * (.125 + .03 * k) + y * (.235 + .07 * k) + z * lerp(.115, -.07, ease(u)), 1., (1, -.1, .1)); q = grab(q, r, 'R', r + V3(-.27, .05, -.06), 1., (-1, 0, -.6)); h.hl = 'open'; h.set(q, r); h.look(open=.85, brow=.4, m=1.4)
    e = ease(t / d); w.V.cam(eye * V3(1.05 - .08 * e, 1, 1.05 - .08 * e) + hh(t, .008), (0, 1.38, .02), 54, .03); return dict(a=[h] + E_, w=w.roof(), l=night(lw=1.2), ext=3., wind=(-.2, -1, 0), grey=1., greykeep=(1,))
def v65(w, t, d):                                                                             # he looks up: the stars never stop rising
    h = w.who('hero'); q, r = put(h, '135_01', .4 + t * .2, (0, 0, 3.2), pi); q = look(q, r, (-1.2, 5.2, -4), .9); h.set(q, r); k = ease(t / d); cam(w, t, d, (.80, .85, 6.3), (.24, 1.62, 0), 64, (.66, 1.5, 6.6), (-.10, 2.9, -4), 66); P_ = ((-2.4, 0), (2.2, -.4), (0, -2.6), (-3.6, -3.4), (3.4, -3.6), (.9, -1.), (-1.2, -4.6), (2.4, -5.4), (-.4, 0), (1.6, -2.4), (-2.8, -5.), (.2, -5.6))
    return FXX(w, dict(a=[h], l=night(lw=1.2), ext=5., wind=(-2.4, 1.2, -1.), ov=lambda V: [stars_up(V, (x, .5, z), t + 1.0 - i * .30, 48, (1.5, 1., 1.5), 20 + i, 4.6, 1.15, 1.5) for i, (x, z) in enumerate(P_)]), t, (), .3)
#         scene, first picture, last picture, length for the scene, K (wider), B (further), U (look higher), S (to the side), own camera, own version
CUT = [(2, 5, 45, None, 1.42, 1.0, .10, 0., kick_cam, None), (3, 0, 19, None, 1.55, 1.05, .10, .28, None, None), (58, 0, 52, None, 1.30, 1.0, -.21, 0., None, None), (59, 0, 57, None, 1., 1.0, 0., 0., None, v59), (60, 0, 76, None, 1., 1., 0., 0., walk_cam, None), (61, 0, 31, None, 1.30, .95, .0, 0., None, None), (62, 0, 28, None, 1., 1., 0., 0., None, v62), (63, 0, 51, None, 1.22, 1.0, -.25, 0., None, None), (64, 0, 109, None, 1.27, .95, .10, 0., None, None), (65, 0, 94, None, 1., 1., 0., 0., None, v65), (66, 0, 98, 98 / 24, 1.17, 1.0, -.06, -.02, None, None)]
SUBY = {58: 1445}
B_ = build(); TOT = sum(b - a for _, a, b, *_ in CUT); OFF = B_[58][0] / 24 - 59 / 24.
def play_v(w, j, sink, only=None):
    i, a, b, dl, w.V.K, w.V.B, w.V.U, w.V.S_, w.V.own, own = CUT[j]; n0, N, f, kw, an = B_[i]; d = dl or N / 24; f = own or f; k0 = sum(q[2] - q[1] for q in CUT[:j]); reset(w)
    for k in range(max(-18, a - 18) if a == 0 else a - 18, b):
        T2.G.t = (n0 + k) / 24; w.V.tt = (max(0, k) / 24, d); S = f(w, max(0, k) / 24, d)
        for _ in range(1):
            for q in S['a']:
                for t in q.tails: [t.step(1 / 48 * S.get('slow', 1.), S.get('wind', (-1.2, .3, .2)), (n0 + k) / 24 + m / 48) for m in range(2)]
        if k >= a and (only is None or k in only):
            S = f(w, k / 24, d); S['hud'] = HUD.get(i, lambda t: None)(k / 24)
            if S['hud'] is None: S.pop('hud')
            o = draw(w, S, n0 + k, k); sink(k0 + k - a, subs(np.asarray(o), (k0 + k - a) / 24, SUBY.get(i, 1330)))
def reset(w): [(q.__dict__.update({k: v for k, v in q.d0.items() if v is not None}), 'g_full' in q.__dict__ and q.__dict__.update(g=q.g_full)) for q in w.c.values() if isinstance(q, Actor)]; [setattr(t, 'x', None) for q in w.c.values() if isinstance(q, Actor) for t in q.tails]
HUD = {60: lambda t: (lambda c: cap_(c, 'THE EXTRA HOUR', 540, 290, seg(t, .25, .5), 84, bg=(255, 206, 90)))}
# ---------- subtitles: at most three words, the word that is spoken is yellow
W = json.load(open('words.json')); T_ = json.load(open('times.json')); SHOW = {'16': 'sixteen', '3': 'three', '10': 'ten', '16,': 'sixteen'}
A0, GAP = .04, .17                                                                                      # the voice starts here
def words():
    o = []; SCR = dict(a02='You haven\'t slept in three years.', x01='You have more hours than anybody. So in the middle of a fight, you just take one.', x02='The world stops. And you don\'t.', x03='You eat a sandwich. You fix your hair. You turn all ten of them around.', x04='And then, you give the hour back.', g03='Every night, you win. Every night, they fall apart into stars. And you never ask where the stars go.')
    for i, s in SCR.items():
        L_ = [(T_[i][0] + a, T_[i][0] + b) for w, a, b in W[i]['w']]; ws = s.split()
        if i == 'a02': L_ = [(a - 5.68 + A0 + GAP * (k_ > 2), b - 5.68 + A0 + GAP * (k_ > 2)) for k_, (a, b) in enumerate(L_[2:8])]
        else: L_ = [(a - OFF, b - OFF) for a, b in L_[-len(ws):]]
        assert len(L_) == len(ws), (i, len(L_), len(ws)); o += [(a, b, w) for (a, b), w in zip(L_, ws)]
    return o
WS = words(); TE = WS[-1][1] + .22; GR = []; g = []
for q in WS:
    g.append(q)
    if q[2][-1] in '.,' or len(g) == 3: GR.append(g); g = []
g and GR.append(g)
k = 1
while k < len(GR):                                                                            # no tiny word alone
    if len(GR[k]) == 1 and len(GR[k][0][2]) < 6 and GR[k - 1][-1][2][-1] not in '.,' and len(GR[k - 1]) == 3: GR[k].insert(0, GR[k - 1].pop())
    k += 1
FONT = lambda z: T2.font('Anton', z) if hasattr(T2, 'font') else None
def subs(o, t, yb=1330):
    gi = [g for g in GR if g[0][0] - .045 <= t]; end = t > TE
    if not gi and not end: return o
    a = np.ascontiguousarray(np.dstack([o, np.full(o.shape[:2], 255, np.uint8)])); s = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(VW, VH, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), a); c = s.getCanvas(); L_ = T2.L.__dict__.copy(); T2.L.set()
    if gi and not end:
        g = gi[-1]; nx = GR[GR.index(g) + 1][0][0] if GR.index(g) + 1 < len(GR) else 99
        if t < min(g[-1][1] + .40, nx):
            z = 132; ln = [[]]; wd = lambda s_: txw(s_, z)
            for q in g: (ln.append([]) if ln[-1] and sum(wd(x[2].upper()) for x in ln[-1]) + wd(q[2].upper()) + 34 * len(ln[-1]) > 820 else None); ln[-1].append(q)
            k = back(cl((t - g[0][0] + .04) / .12), 1.8) if g is not GR[0] else 1.; y0 = yb - (len(ln) - 1) * 78
            with T2.at(c, 540, y0, 0, .82 + .18 * k):
                for li, L in enumerate(ln):
                    tw = sum(wd(x[2].upper()) for x in L) + 34 * (len(L) - 1); x = -tw / 2
                    for q in L: on = q[0] - .03 <= t and (q is g[-1] or t < g[g.index(q) + 1][0] - .03); s_ = q[2].upper().strip('.,'); w_ = wd(s_); text(c, s_, x + w_ / 2 + 5, li * 156 + 8, z, (14, 8, 28), 'Anton', o=26); text(c, s_, x + w_ / 2, li * 156, z, (255, 222, 60) if on else (255, 255, 255), 'Anton', o=20); x += wd(q[2].upper()) + 34
    if end:                                                                                   # where the rest of the story is (left of the buttons, above the title)
        u = t - TE; cap_(c, 'THE FULL STORY', 500, 1160, seg(u, 0, .22), 80, bg=(255, 206, 90)); cap_(c, 'IS ON MY CHANNEL', 500, 1288, seg(u, .16, .38), 68, .012); y = 1420 + 18 * abs(sin(u * 5)); k = back(cl((u - .36) / .2), 2.)
        if k > .02:
            with T2.at(c, 500, y, 0, k): p = poly([(-34, -50), (34, -50), (34, 10), (78, 10), (0, 88), (-78, 10), (-34, 10)]); c.drawPath(p, T2.stk((14, 8, 28), 26, 1, False)); c.drawPath(p, T2.fil((255, 222, 60), 1, False))
    T2.L.__dict__.update(L_); return a[:, :, :3]
_F = {}
def txw(s, z):
    f = _F.setdefault(z, skia.Font(_tf(), z)); return f.measureText(s) * 1.0
def _tf():
    import subprocess as sp; p = sp.run(['fc-match', '-f', '%{file}', 'Anton'], capture_output=True, text=True).stdout; return skia.Typeface.MakeFromFile(p)
if __name__ == '__main__':
    m = sys.argv[1]; w = Film.__new__(Film); w.V = VView(VW, VH, ss=1 if m == 'look' else 2); w.V.space = space_tex(); w.c = {}; w.cl = None
    if m == 'look':
        us = [float(x) for x in sys.argv[3].split(',')]; js = [int(x) for x in sys.argv[4].split(',')] if len(sys.argv) > 4 else range(len(CUT)); O = []
        for j in js: i, a, b = CUT[j][:3]; ks = [a + int(u * (b - a - 1)) for u in us]; P_ = []; play_v(w, j, lambda n, o: P_.append((n, o.copy())), only=ks); O += [cv2.putText(cv2.resize(o[:, :, ::-1], (270, 480), interpolation=cv2.INTER_AREA), f'{i} {n / 24:.1f}', (6, 470), 0, .5, (255, 255, 255), 1) for n, o in P_]
        O += [np.zeros_like(O[0])] * (-len(O) % 7); cv2.imwrite(sys.argv[2], np.vstack([np.hstack(O[i:i + 7]) for i in range(0, len(O), 7)]), [1, 88])
    if m == 'render':
        k, n = int(sys.argv[2]), int(sys.argv[3]); os.makedirs('vg', exist_ok=True)
        for j in range(len(CUT)):
            fn = f'vg/{j:02d}.mkv'
            if os.path.exists(fn) or os.path.exists(fn + '.lock'): continue
            open(fn + '.lock', 'w').close(); p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{VW}x{VH}', '-r', '24', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '13', '-pix_fmt', 'yuv420p', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-f', 'matroska', fn + '.part'], stdin=subprocess.PIPE)
            play_v(w, j, lambda n_, o: p.stdin.write(np.ascontiguousarray(o).tobytes())); p.stdin.close(); p.wait(); os.rename(fn + '.part', fn); os.remove(fn + '.lock'); print(j, 'ok', flush=True)
        print('DONE', flush=True)
