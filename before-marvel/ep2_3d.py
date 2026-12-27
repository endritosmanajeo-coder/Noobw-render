# ep2_3d.py - 27 Dec 2026: the 3D shots of film 2, THE SPIDER QUEEN (E01 E03 E05 E07 E09 E11 E13 E14). Same tools as film 1 (ink, bodies, heroes, spider), own scenes.
#   python3 ep2_3d.py test E01 0,8,16 [out]      small pictures -> t/e2_E01.jpg            python3 ep2_3d.py go E01 [E13 ...]      finished pictures -> f/E01
import sys
sys.path[:0] = ['/home/claude/p44']
from spider import *
import letters as LT
from scipy.interpolate import PchipInterpolator, CubicSpline
from bpy_extras.object_utils import world_to_camera_view as wv
PQ = dict(rim='#ff9ad0', shade='#5a2a80', dark='#1c0c33')
A3 = lambda *v: np.array(v, float)
c3 = lambda h: tuple(float(v) for v in rgb(h))
_b = {}
class G_: pass
g = G_()                                                                                                        # g.S scene, g.cam, g.h, g.w = size of the 3D picture, g.u = scale (1 = 1080 wide on the finished picture)
def begin(w, h):
    g.S, g.cam = start(w=w, h=h, spp=4, over=OV); mat().cycles.emission_sampling = 'NONE'; g.S.cycles.use_light_tree = False; g.h, g.w = g.S.render.resolution_y, g.S.render.resolution_x; g.u = w / 1080; _b.clear()
def proj(p): bpy.context.view_layer.update(); q = wv(g.S, g.cam, Vector([float(v) for v in p])); return np.array([q.x * g.w, (1 - q.y) * g.h, q.z])
def smooth(K):
    """keys [(time, vector)] -> soft curve through all of them"""
    T = np.array([k[0] for k in K], float); X = np.array([np.atleast_1d(k[1]) for k in K], float); f = PchipInterpolator(T, X); return lambda t: (lambda q: q if len(q) > 1 else float(q[0]))(f(np.clip(t, T[0], T[-1])))
def curve(K):
    T = np.array([k[0] for k in K], float); X = np.array([np.atleast_1d(k[1]) for k in K], float); f = CubicSpline(T, X, bc_type='natural'); return lambda t: f(np.clip(t, T[0], T[-1]))
def mx(A, B_, u): return {k: np.asarray(A[k], float) * (1 - u) + np.asarray(B_[k], float) * u for k in A}
def pose(Q, K, t, pos=(0, 0, 0), G=np.eye(3), lean=0, **k):
    """K = directions in her own space (she looks to -y) + tw, nod, bend, side; G turns the whole body"""
    K = dict(K); tw, nd, bd = [float(K.pop(q, 0)) for q in ('tw', 'nod', 'bend')]; sd = float(K.pop('side', 0)); lk = float(K.pop('look', 0)); D = {b: G @ np.asarray(v, float) for b, v in K.items()}
    return Q.pose(D, t, root=G @ HU.rot(lean, 0, 0), rot={'spine04': (bd * .3, sd * .3, tw * .25), 'spine03': (bd * .35, sd * .35, tw * .35), 'spine02': (bd * .35, sd * .35, tw * .4), 'neck01': (nd * .35, 0, (-tw + lk) * .4), 'head': (nd * .65, 0, (-tw + lk) * .6)}, move=pos, **k)
def flash(im, a, col='#fff2f8'): return im * (1 - a) + rgb(col) * a
def over(im, m, col, a=1.0): f = (m.astype(np.float32) / 255 * a)[..., None]; return im * (1 - f) + rgb(col) * f
def poly(im, P, c, lw=6, ink_='#0b0518', a=1.0):
    q = (np.array(P, float) * 8).astype(np.int32); h, w = im.shape[:2]; m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [q], 255, cv2.LINE_AA, 3); im = over(im, m, c, a)
    if lw: m[:] = 0; cv2.polylines(m, [q], True, 255, max(1, int(lw)), cv2.LINE_AA, 3); im = over(im, m, ink_)
    return im
def newline(name='line', n=24): return mesh(name, *tube(np.array([(0, i, 0.) for i in range(n)]), .05, 8), col=rgb('#f7fbff'), emi=.9)
def setline(o, a, b, sag=(0, 0, 0), q=1.0, th=.0062, wave=0.0, t=0.0, n=24):
    """web line from a to b (q = how much of it is there), as thick on the screen everywhere"""
    a, b = np.asarray(a, float), np.asarray(b, float); c = np.array(g.cam.location); P_ = np.array([a + (b - a) * q * s_ + np.asarray(sag, float) * math.sin(s_ * math.pi) + wave * math.sin(s_ * 11 + t * 40) * s_ * (1 - s_) * 4 * A3(1, 0, .5) for s_ in np.linspace(0, 1, n)]); move(o, tube(P_, [float(np.linalg.norm(P_[k] - c)) * (th + th * .5 * math.sin(k * 1.3) ** 2) for k in range(n)], 8)[0])
def star(im, x, y, r, a=1.0, col='#ffffff', n=4, rot=0.0):
    """a glint"""
    h, w = im.shape[:2]; m = np.zeros((h, w), np.uint8); P = []
    for i in range(n * 2): q = rot + i * math.pi / n; k = r * (1.0 if i % 2 == 0 else .13) * (1 if i % 4 == 0 else .72); P.append((x + math.cos(q) * k, y + math.sin(q) * k))
    cv2.fillPoly(m, [(np.array(P) * 8).astype(np.int32)], 255, cv2.LINE_AA, 3); s = cv2.GaussianBlur(cv2.resize(m, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA), (0, 0), max(1, r * .05)); s = cv2.resize(s, (w, h)); im = 1 - (1 - np.clip(im, 0, 1)) * (1 - (s.astype(np.float32) / 255 * a * 1.4).clip(0, 1)[..., None] * rgb(col)); return over(im, m, '#ffffff', a)
# ---------------------------------------------------------------- the city
def boxes(C, H):
    """many boxes in one go: C = middles (n, 3), H = half sizes (n, 3)"""
    C, H = np.atleast_2d(np.asarray(C, float)), np.atleast_2d(np.asarray(H, float)); q = np.array([(-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)], float); f = np.array([(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); return (C[:, None] + q[None] * H[:, None]).reshape(-1, 3), (f[None] + np.arange(len(C))[:, None, None] * 8).reshape(-1, 4)
def canyon(half=62, y0=-1500, y1=700, zg=-340, seed=1, tops=(90, 300), on=.34, cols=('#3c2a6b', '#33235e', '#4a3076'), lit=('#ffc45a', '#ffd98a', '#ff9d5c'), street=True, roof=True, fit=False):
    """two rows of tall houses along y with windows, sills, ledges, fire stairs, water tanks; the street with lamps and cars far below"""
    rs = np.random.RandomState(seed); b = Bag(); W1, W2, W3, WC, WE, CC = [], [], [], [], [], []
    for sd in (-1, 1):
        y = y0 + rs.uniform(0, 60); k = 0; ws = None
        if fit: ws = list(np.random.RandomState(seed + 7 * sd).uniform(95, 165, int((y1 - y0) / 130))); y = y1 - sum(ws)
        while (k < len(ws) if fit else y < y1):
            wd = ws[k] if fit else rs.uniform(95, 165); top = rs.uniform(*tops); c = rgb(cols[(k + (sd > 0)) % len(cols)]) * rs.uniform(.92, 1.10); set_ = rs.uniform(0, 5); f = sd * (half + set_); dp = 90; b.add(boxes([(f + sd * dp, y + wd / 2, (top + zg) / 2)], [(dp, wd / 2 - .4, (top - zg) / 2)]), c)
            for z_, h_, o_ in ((top - 3, 3.2, 5), (top - 16, 1.2, 2.2), (zg + 46, 2.0, 3)): b.add(boxes([(f - sd * o_ / 2, y + wd / 2, z_)], [(o_ / 2 + .5, wd / 2 + .6, h_)]), c * 1.35)
            n = max(3, int(wd / 25)); ys = y + (np.arange(n) + .5) * wd / n; zs = np.arange(zg + 66, top - 24, 34.0); ph = rs.rand()
            Y, Z = [q.ravel() for q in np.meshgrid(ys, zs)]; m = len(Y); o_ = np.ones(m); l_ = rs.rand(m) < on * (.7 + .6 * ph); b.add(boxes(np.stack([f - sd * o_ * .3, Y, Z], 1), np.tile((.9, 7.4, 12.0), (m, 1))), c * 1.5); b.add(boxes(np.stack([f - sd * o_ * 1.4, Y, Z - 13.2], 1), np.tile((1.8, 8.6, 1.0), (m, 1))), c * 1.7)
            pc = np.where(l_[:, None], np.array([rgb(lit[i]) for i in rs.randint(0, len(lit), m)]), rgb('#120a2c')[None]); V = np.stack([np.stack([f - sd * o_ * 1.35, Y + a * 6.0, Z + e * 10.6], 1) for a, e in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 1).reshape(-1, 3); b.add((V, np.arange(m * 4).reshape(-1, 4)), np.repeat(pc, 4, 0), np.repeat(np.where(l_, .82, 0), 4)); b.add(boxes(np.stack([f - sd * o_ * 1.5, Y, Z + 1], 1), np.tile((.25, 6.0, .7), (m, 1))), c * 1.2)
            if rs.rand() < .5:                                                                                  # fire stairs
                yy = y + wd * rs.uniform(.25, .75); zz = np.arange(zg + 84, top - 30, 34.0); m = len(zz); b.add(boxes(np.stack([np.full(m, f - sd * 6), np.full(m, yy), zz - 19], 1), np.tile((5.5, 15, .7), (m, 1))), '#1b1238'); b.add(boxes(np.stack([np.full(m, f - sd * 11), np.full(m, yy), zz - 12], 1), np.tile((.4, 15, .5), (m, 1))), '#1b1238')
                for q in range(m): s_ = 1 if q % 2 else -1; a_ = A3(f - sd * 9, yy - s_ * 11, zz[q] - 18); b.add(tube([a_, a_ + A3(0, s_ * 22, 33)], .8, 5), '#1b1238')
            if roof and rs.rand() < .45: t0 = A3(f + sd * 26, y + wd * .5, top); b.add(tube([t0 + (0, 0, 10), t0 + (0, 0, 40)], 13, 14), '#6a3a3e'); b.add(tube([t0 + (0, 0, 40), t0 + (0, 0, 52)], [14.5, 1], 14), '#452a55'); [b.add(tube([t0 + (a, e, 0), t0 + (a, e, 11)], .9, 5), '#1b1238') for a in (-9, 9) for e in (-9, 9)]
            if rs.rand() < .22: zz = zg + rs.uniform(150, 260); cl = ('#ff4f8b', '#4fe0ff', '#ffb02e')[rs.randint(3)]; b.add(boxes([(f - sd * 14, y + wd * .15, zz)], [(8, 2.4, 40)]), '#1b1238'); b.add(boxes([(f - sd * 14, y + wd * .15 + e * 2.6, zz + a * 13) for a in (-2, -1, 0, 1, 2) for e in (-1, 1)], [(5, .5, 4.6)] * 10), cl, .9)
            y += wd; k += 1
    if street:
        b.add(boxes([(0, (y0 + y1) / 2, zg - 1)], [(half + 10, (y1 - y0) / 2, 1)]), '#2a1d4e'); [b.add(boxes([(s_ * (half - 9), (y0 + y1) / 2, zg + .8)], [(10, (y1 - y0) / 2, .9)]), '#5b4488') for s_ in (-1, 1)]; yy = np.arange(y0, y1, 44.0); m = len(yy); b.add(boxes(np.stack([yy * 0, yy, yy * 0 + zg + .5], 1), np.tile((1.2, 11, .3), (m, 1))), '#cdb8e8')
        for s_ in (-1, 1): yy = np.arange(y0 + 30 * (s_ > 0), y1, 92.0); m = len(yy); b.add(boxes(np.stack([yy * 0 + s_ * (half - 17), yy, yy * 0 + zg + 24], 1), np.tile((.8, .8, 24), (m, 1))), '#1b1238'); b.add(boxes(np.stack([yy * 0 + s_ * (half - 21), yy, yy * 0 + zg + 48], 1), np.tile((4.5, 2.2, 1.6), (m, 1))), '#fff0b8', 1.0)
        for i in range(44):
            s_ = 1 if i % 2 else -1; yy = rs.uniform(y0, y1); x = s_ * rs.uniform(14, 28); cc = ('#c23a4e', '#e0b23a', '#3c6fb8', '#5a4a80', '#e8d9c0')[rs.randint(5)]; b.add(boxes([(x, yy, zg + 6), (x, yy + 1, zg + 13)], [(8.5, 20, 4.5), (7.4, 10, 4)]), cc); b.add(boxes([(x + e * 5.5, yy - s_ * 20.4, zg + 7) for e in (-1, 1)], [(1.7, .5, 1.5)] * 2), '#fff6d0', 1.1); b.add(boxes([(x + e * 5.5, yy + s_ * 20.4, zg + 7) for e in (-1, 1)], [(1.7, .5, 1.3)] * 2), '#ff3a4a', 1.0)
    o = b.obj('canyon', auto=30); o.visible_shadow = False; return o
def fog(im, P, z0, z1, col, p=1.0, amt=1.0, keep=.55):
    """far things sink into coloured air, lit windows stay longer"""
    f = np.clip((P['z'] - z0) / (z1 - z0), 0, 1) ** p * P['a'] * amt; f = f * (1 - keep * np.clip(P['e'].max(-1) * 1.4, 0, 1)); f = f[..., None]; c = rgb(col) if isinstance(col, str) else col; return im * (1 - f) + c * f
FIST_ = dict(curl=(80, 80), thumb=(50, 50))
import spider as SPM
_mitt = SPM.mitt
def queen():
    """the heroine of film 1 with rounder boots and a skirt that keeps clear of the legs"""
    SPM.mitt = lambda B, it=26: _mitt(B, 95); Q = Spider(); SPM.mitt = _mitt; c = Q.kV[:72].mean(0); q = Q.kq[:, None]; Q.kV[:, :2] = c[:2] + (Q.kV[:, :2] - c[:2]) * (1.035 + .085 * q); return Q
def rope(im, p0, p1, w0, w1, col='#f7fbff', ink_='#0b0a18', bow=(0, 0), wave=0.0, t=0.0):
    """a web line on the picture, thin far away and thick near us (points in pixels)"""
    h, w = im.shape[:2]; p0, p1 = np.asarray(p0, float), np.asarray(p1, float); d = nrm(p1 - p0); nn = np.array((-d[1], d[0])); s_ = np.linspace(0, 1, 26)[:, None]; C = p0 + (p1 - p0) * s_ + np.asarray(bow, float) * np.sin(s_ * math.pi) + nn * wave * np.sin(s_ * 13 + t * 40) * s_ * (1 - s_) * 4; wd = w0 + (w1 - w0) * s_ ** 1.6
    for e_, c_ in ((1, ink_), (0, col)): m = np.zeros((h, w), np.uint8); q = wd + e_ * (4 + wd * .22); cv2.fillPoly(m, [(np.concatenate([C + nn * q / 2, (C - nn * q / 2)[::-1]]) * 8).astype(np.int32)], 255, cv2.LINE_AA, 3); im = over(im, m, c_)
    for k in (-.18, .20): m = np.zeros((h, w), np.uint8); L = C + nn * wd * (k + .12 * np.sin(s_ * 30 + k * 9)); cv2.polylines(m, [(L * 8).astype(np.int32)], False, 255, max(1, int(w1 * .07)), cv2.LINE_AA, 3); im = over(im, m, '#9aa6d8')
    return im
def at(px, py, d):
    """point in the world that is seen at (px, py) of the picture, d away from the camera"""
    f = 12.0 / g.cam.data.lens; R = np.array(g.cam.matrix_world)[:3, :3]; return np.array(g.cam.matrix_world)[:3, 3] + R @ np.array(((px - .5) * 2 * d * f, -(py - .5) * 2 * d * f * g.h / g.w, -d))
def camdir(x, y, z): return nrm(np.array(g.cam.matrix_world)[:3, :3] @ np.array((x, y, z), float))                       # x right, y up, z to us
def ik(a, b, L1, L2, pole):
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; D = min(np.linalg.norm(d), (L1 + L2) * .995); u = nrm(d); x = (L1 ** 2 - L2 ** 2 + D * D) / (2 * D); h = math.sqrt(max(L1 ** 2 - x * x, 1e-9)); p = np.asarray(pole, float); p = nrm(p - u * (p @ u)); return a + u * x + p * h, a + u * D
def reach(B, side, target, pole, G=np.eye(3), hand=None, wrist=0.0):
    """directions of an arm so that the wrist is at the target (call it after a first pose of the same body)"""
    a = B.J['upperarm01.' + side][0]; e = B.J['lowerarm01.' + side][0]; w = B.J['wrist.' + side][0]; el, en = ik(a, target, np.linalg.norm(e - a), np.linalg.norm(w - e), pole); return arm(side, G.T @ (el - a), G.T @ (en - el), None if hand is None else G.T @ np.asarray(hand, float))
def aim(K, head, to, G=np.eye(3), lean=0, amt=1.0, lim=(62, 60)):
    """turns the face to a point"""
    d = G.T @ (np.asarray(to, float) - np.asarray(head, float)); yw = math.degrees(math.atan2(d[0], -d[1])); el = math.degrees(math.asin(d[2] / np.linalg.norm(d))); K = dict(K); K['look'] = float(np.clip(yw, -lim[0], lim[0])) * amt + float(K.get('look', 0)) * (1 - amt); K['nod'] = float(np.clip(-(lean + float(K.get('bend', 0))) - el, -lim[1], 45)) * amt + float(K.get('nod', 0)) * (1 - amt); return K
def soft(P, col=YEL, lo=.15, k=.85):
    """a part of this colour never gets quite black"""
    m = np.abs(P['col'] - rgb(col)).max(-1) < .12; q = P['k']; q[m] = np.maximum(q[m] * k + lo, lo); return P
# ================================================================ E01: she swings through the street, past us, falls and shoots
SWING = {**arm('R', (-.42, -.42, 1), (.10, -.30, 1), (.05, -.2, 1)), **arm('L', (.50, -1, .02), (.16, -1, .16), (0, -.62, .80)), **leg('L', (.42, -.95, -.15), (.02, .35, -1), (0, -.35, -1)), **leg('R', (-.28, .70, -.70), (-.10, 1.0, -.25), (0, .9, -.5)), 'tw': 14, 'nod': -26, 'bend': -8, 'look': 0}
AWAY = {**arm('R', (-.35, -.30, 1), (.05, -.12, 1), (.05, 0, 1)), **arm('L', (.90, .10, -.25), (.70, -.10, .35), (.6, -.1, .5)), **leg('L', (.30, -.55, -.85), (.05, .60, -.80), (0, .5, -.9)), **leg('R', (-.25, .30, -1), (-.10, .80, -.60), (0, .8, -.6)), 'tw': 6, 'nod': -10, 'bend': -6, 'look': 0}
SPIN = {**arm('R', (-.45, -.60, -.5), (.45, -.75, .35), (.5, -.5, .5)), **arm('L', (.45, -.60, -.5), (-.45, -.75, .25), (-.5, -.5, .4)), **leg('L', (.22, -.85, -.55), (.02, .35, -1), (0, 0, -1)), **leg('R', (-.22, -.80, -.60), (-.02, .45, -1), (0, 0, -1)), 'tw': 0, 'nod': 10, 'bend': 14, 'look': 0}
FALL0 = {**arm('R', (-.80, .25, .20), (-.15, -.60, .85), (-.1, -.5, .9)), **arm('L', (.95, .05, .30), (.80, -.35, .55), (.7, -.4, .6)), **leg('L', (.52, -.30, -.90), (.12, .55, -1), (.1, .2, -1)), **leg('R', (-.40, .02, -1), (-.22, .25, -1), (-.1, .1, -1)), 'tw': 22, 'nod': 4, 'bend': -4, 'look': 0}
FALL1 = {**FALL0, **arm('R', (-.30, -1, .16), (-.02, -1, .20), (0, -.52, .86)), **arm('L', (1, .30, .15), (.85, .25, .60), (.7, .1, .7)), 'tw': -7, 'nod': 6, 'bend': 0}
def E01(w, h):
    begin(w, h); Q = queen(); B = Q.B; Fc = face(Q); city = canyon(half=66, y0=-1500, y1=1500, zg=-330, seed=4, tops=(70, 330)); ln1, ln2 = newline('l1'), newline('l2'); FIRE, YANK = 2.28, 2.78
    P_ = smooth([(0, (1.2, 10.4, -.9)), (.42, (3.4, 4.4, .6)), (.62, (5.2, -.8, 1.2)), (.85, (4.4, -10, 2.4)), (1.25, (.5, -25, 7.0)), (1.60, (-1.0, -33, 10.5)), (2.0, (-.6, -37.0, 6.0)), (2.3, (0, -38.4, 1.0)), (2.75, (0, -39.4, -5.5)), (3.4, (0, -41, -13))])
    C_ = smooth([(0, (0, 0, 0)), (.62, (0, .4, .4)), (1.0, (-.5, -.5, 5)), (1.45, (-1.0, -13, 16)), (2.0, (0, -28.5, 20.5)), (2.3, (.3, -32.2, 13.8)), (2.75, (.3, -33, 7.6)), (3.4, (.3, -34, 0))]); L_ = smooth([(0, 18.5), (.6, 18), (1.0, 21), (1.6, 25), (2.1, 24), (2.4, 21.5), (3.4, 22)]); R_ = smooth([(0, -14), (.5, -6), (.8, 14), (1.3, 8), (2.0, -9), (3.4, 7)])
    def pic(i, t):
        ps = P_(t); s1 = sm(.60, .95, t); fall = t > 1.5; K = mx(SWING, AWAY, s1); K = mx(K, SPIN, sm(1.30, 1.50, t)); K = mx(K, FALL0, sm(1.78, 2.02, t)); f = np.clip((t - FIRE + .06) / .09, 0, 1); K = mx(K, FALL1, back(f, 2.2) if f > 0 else 0); rec = math.exp(-max(0, t - FIRE) * 9) * math.sin(max(0, t - FIRE) * 36) * (t > FIRE); K['bend'] = float(K['bend']) - 6 * rec
        psi = 180 * 3 * sm(1.32, 1.98, t); phi = 58 * sm(1.45, 2.02, t); G = turn((1, 0, 0), phi) @ turn((0, 0, 1), psi) @ turn((0, 1, 0), 10 * (1 - s1) - 4 * s1); lean = 34 * (1 - sm(1.25, 1.55, t)); y = ein((t - YANK) / .40, 1.7); cp = C_(t) + np.array((.25 * math.sin(t * 9), 0, .2 * math.cos(t * 7))) * (t < 1.2); ps = ps + (cp - ps) * .50 * y
        wa, wb = np.array((.12, .75, .10)) * (1 - s1) + np.array((.10, .40, -.02)) * s1, np.array((.10 * math.sin(t * 5), .50, .08)); u = sm(1.3, 1.7, t); wind = wa * (1 - u) + wb * u; cu = (10 + 40 * sm(.6, .9, t) * (1 - sm(1.8, 2.0, t)), 84 * (1 - f) + 6 * f)
        kw = dict(G=G, lean=lean, wind=wind, gust=1.15 + .2 * math.sin(t * 11), flare=3.0 + .4 * math.sin(t * 6) - 1.2 * sm(1.3, 1.45, t) * (1 - sm(1.7, 1.95, t)), clen=10.0, curl=cu, thumb=(8, 50 * (1 - f)), spread=(13, 12 * f)); pose(Q, K, t, pos=tuple(ps), **kw)
        ch = B.J['spine01'][0]; hd = B.J['head'][0]; k = 1 - sm(.45, .75, t); tg = (hd * .62 + ch * .38) * k + (ch * .75 + B.J['spine05'][0] * .25) * (1 - k); q = sm(1.95, 2.25, t); tg = tg + np.array((.2, .8, 0)) * q; look(g.cam, cp, tg, L_(t), roll=R_(t))
        # the face looks at us, one hand reaches for the lens
        am = (1 - sm(.55, .72, t)) + sm(1.80, 2.0, t); K = aim(K, hd, cp, G, lean + 0, amt=float(am))
        if t < .5: r_ = 1 - sm(.28, .5, t); T_ = at(.87, .735, 3.05 - 1.2 * t); L = reach(B, 'L', T_, camdir(.7, -.8, -.2), G, hand=camdir(-.22, .90, .22)); K.update({b_: nrm(K[b_]) * (1 - r_) + nrm(L[b_]) * r_ for b_ in L})
        if f > 0: T_ = at(.20, .665, 4.3 + 2.2 * (1 - f) + .5 * abs(rec)); L = reach(B, 'R', T_, camdir(-.7, -.6, -.2), G, hand=camdir(.06, .90, .36)); K.update({b_: nrm(K[b_]) * (1 - f) + nrm(L[b_]) * f for b_ in L})
        pose(Q, K, t, pos=tuple(ps), **kw); Fc.set(True)
        sun('key', (-.28, -.92, .30) if t < .70 else ((-.55, .62, .55) if not fall else (-.55, .35, .80))); sun('rim', (.85, .45, .25) if t < .70 else (.80, -.55, .10) if not fall else (.72, -.50, -.48)); sun('fill', (.4, -1, -.2) if t < .70 else (.3, 1, .1))
        hR = B.J['finger3-1.R'][0]; ln1.hide_render = bool(t > 1.42); setline(ln1, hR - np.array((0, 0, 1.2)), hR + np.array((4 + 6 * s1, -26 - 30 * s1, 120.)) * 6, th=.0050)
        ln2.hide_render = True
        P = soft(shoot(g.S)); im = ink(P, sky(t), i, PQ); im = fog(im, P, 120, 1250, '#c23f78' if t < 1.3 else '#8a3a86', .8, .92)
        if t < .62: van = proj((0, 1400, -20)); im = speed(im, van[0] / g.w, van[1] / g.h, i, 46, '#ffd3e6', .50, .42)
        elif .62 <= t < .92: d_ = int(110 * g.u * math.sin((t - .62) / .30 * math.pi)) | 1; im = cv2.blur(im.astype(np.float32), (max(3, d_), 1))
        elif t > 2.0 and t < FIRE: im = speed(im, .5, .5, i, 40, '#e8c6ff', .5, .40)
        elif y > .02: im = speed(im, .5, .46, i, 80, '#ffe3f0', .85 * sm(0, .4, y), .30)
        if t > FIRE + .01: p = proj(Q.noz['R'][0])[:2]; q = np.clip((t - FIRE) / .08, 0, 1); im = rope(im, p, p + (np.array((.665 * g.w, .62 * g.h)) - p) * q, 9 * g.u, 34 * g.u * q, bow=(0, 46 * g.u * (1 - y)), wave=8 * g.u * (1 - y) * math.exp(-(t - FIRE) * 3), t=t); im = star(im, p[0], p[1], 110 * g.u * math.exp(-(t - FIRE) * 7) + 1, 1.0, '#cfe8ff')
        if FIRE <= t < FIRE + .05: im = flash(im, .5)
        return im
    def sky(t):
        if 's' not in _b: s = rays(grad(g.h, g.w, '#1a0a36', '#e0467c', .8), .5, .52, '#7a1f6a', 26, 4, amt=.7); _b['s'] = halft(s, '#ff7a96', np.clip((grid(g.h, g.w)[1] / g.h - .40) * 1.3, 0, 1), 18, 30)
        return _b['s']
    def post(im, i, t):
        s_ = FIRE + .085
        if t >= s_: im = web2d(im, .665, .62, 960 * im.shape[1] / 1080 * (1 + .5 * ein((t - YANK) / .4, 2)), np.clip((t - s_) / .13, 0, 1), 4, 9, arms=11, rings=7)
        return im
    def cm(t): s_ = FIRE + .085; k = math.exp(-max(0, t - s_) * 9) * (t >= s_); j = .010 * (t < 1.0); return dict(zoom=1.02 + .02 * t + .07 * k, dx=.03 * k * math.sin(t * 95) + j * math.sin(t * 31), dy=.03 * k * math.cos(t * 83) + j * math.cos(t * 27), rot=1.4 * k * math.sin(t * 70))
    return dict(n=78, pic=pic, cam=cm, post=post)
# ================================================================ E13 + E14: the highest roof, the moon, her name
STAND = {**leg('L', (.36, -.30, -1), (.12, .24, -1), (.35, -1, -.15)), **leg('R', (-.38, .12, -1), (-.16, .20, -1), (-.45, -1, -.15)), **arm('R', (-.62, .10, -1), (-.28, -.30, -1), (-.15, -.35, -1)), **arm('L', (.80, .35, -.62), (-.42, -.52, -.74), (-.6, -.6, -.4)), 'tw': 6, 'nod': -4, 'bend': -5, 'look': 0}
POINT = {**STAND, **arm('R', (-.40, -1, .02), (-.02, -1, .10), (0, -.98, .20)), 'tw': -14, 'nod': 2, 'bend': -2}
def alpha_web(h, w, cx, cy, R, seed, lw, arms, rings, prog=1.0):
    z = np.zeros((h, w, 3), np.float32); m = web2d(z, cx, cy, R, prog, seed, lw, '#ffffff', '#ffffff', arms, rings)[..., :1]; l = web2d(z, cx, cy, R, prog, seed, lw, '#ffffff', '#000000', arms, rings)[..., :1]; return np.concatenate([l * rgb('#f7fbff') + (m - l).clip(0, 1) * rgb('#1a0f33'), m], -1).astype(np.float32)
def nightsky(h, w, moonc=(.5, .485), mr=.475):
    im = grad(h, w, '#0d0828', '#8a2a72', 1.15); rs = np.random.RandomState(12); u = w / 1210
    for _ in range(110): cv2.circle(im, (int(rs.uniform(0, w)), int(rs.uniform(0, h * .7))), max(1, int(rs.uniform(1, 4) * u)), (.95, .88, 1.), -1, cv2.LINE_AA)
    c = (int(w * moonc[0]), int(h * moonc[1])); R = int(w * mr); x, y = grid(h, w); d = np.hypot(x - c[0], y - c[1]); im = halft(im, '#b8468c', np.clip(1.42 - d / R * .74, 0, 1), 20, 45); m = sm(1.2, -1.2, d - R - 9 * u)[..., None]; im = im * (1 - m) + rgb('#12082a') * m; m = sm(1.2, -1.2, d - R)[..., None]; mo = np.zeros_like(im) + rgb('#ffe9c4'); mo = halft(mo, '#ffc27a', np.clip((d / R) ** 3 * .55 + .35 * sm(.05, .5, noise(h, w, 210 * u, 5, 2)), 0, 1), 15, 30)
    for q in range(10): a = rs.uniform(0, 6.28); r = R * rs.uniform(.25, .88); k = R * rs.uniform(.05, .15); cv2.circle(mo, (int(c[0] + math.cos(a) * r), int(c[1] + math.sin(a) * r)), int(k), c3('#f2b06a'), -1, cv2.LINE_AA); cv2.circle(mo, (int(c[0] + math.cos(a) * r + k * .15), int(c[1] + math.sin(a) * r + k * .15)), int(k * .8), c3('#ffdca6'), -1, cv2.LINE_AA)
    return (im * (1 - m) + mo * m).astype(np.float32)
def skyline(h, w, y0, y1, col, seed=3, wmin=.07, wmax=.17, win='#ffc15a', n=170, ink_='#0b0518', lw=7):
    """houses far away as a picture with alpha"""
    rs = np.random.RandomState(seed); m = np.zeros((h, w), np.uint8); X = -.02 * w; P = [(X, h)]; u = w / 1210
    while X < w * 1.02:
        w_ = rs.uniform(wmin, wmax) * w; h_ = rs.uniform(y0, y1) * h; P += [(X, h_), (X + w_, h_)]
        if rs.rand() < .35: xm = X + w_ * rs.uniform(.3, .7); P[-1:] = [(xm - 8 * u, h_), (xm - 8 * u, h_ - 60 * u), (xm, h_ - 85 * u), (xm + 8 * u, h_ - 60 * u), (xm + 8 * u, h_), (X + w_, h_)]
        X += w_
    P += [(w * 1.05, h)]; cv2.fillPoly(m, [np.array(P, np.int32)], 255, cv2.LINE_AA); e = cv2.dilate(m, np.ones((lw, lw), np.uint8)); im = np.zeros((h, w, 3), np.float32) + rgb(ink_); f = (m.astype(np.float32) / 255)[..., None]; im = im * (1 - f) + rgb(col) * f; W_ = []
    for _ in range(n * 6):
        x0, yy = int(rs.uniform(0, w)), int(rs.uniform(y0, 1) * h)
        if len(W_) >= n: break
        if yy + 26 < h and x0 + 16 < w and m[yy - 14, x0] and m[yy - 14, x0 + 15] and m[yy, x0]: W_.append((x0, yy))
    if win:
        for x0, yy in W_: cv2.rectangle(im, (x0, yy), (x0 + int(13 * u), yy + int(21 * u)), c3(win), -1)
    return np.concatenate([im, (e.astype(np.float32) / 255)[..., None]], -1), W_
def lay(im, L, zoom=1.0, dx=0.0, dy=0.0):
    """puts a layer with alpha on the picture (its own 2D camera: depth)"""
    if zoom != 1.0 or dx or dy: L = cam2(L, zoom, dx, dy)
    a = L[..., 3:]; return im * (1 - a) + L[..., :3] * a
NAME_T = 2.58
def name(im, t):
    """THE SPIDER QUEEN in the upper third"""
    if t < NAME_T - .13: return im
    h, w = im.shape[:2]; k = w / 1080; sp = LT.word('SPIDER\nQUEEN', 300, fill='#ffe04a', low='#ff8a1f', shadow='#a5123f', skew=.10, arc=.05, lead=.86); f = .80 * w / sp.shape[1]; a = t - NAME_T + .13; g_ = 1 + .012 * max(0, a); im = LT.slam(im, sp, a, .480 * w, .195 * h, scale=f * g_, rot=3, dur=.13, big=3.6, shake=22 * k); b = LT.box('THE', 92); return LT.slam(im, b, a - .20, .205 * w, .068 * h, scale=k, rot=5, dur=.10, big=2.2, shake=8 * k, flash=False)
def QUEEN(w, h, T0, n):
    begin(w, h); Q = queen(); B = Q.B; Fc = face(Q); bl = Bag().add(superbox(26, 9, 3.0, 14, 28, 12), '#3b2452', M=M4(t=(0, 7.0, -3.4))).add(superbox(27, 10, .55, 14, 28, 8), '#51306e', M=M4(t=(0, 7.0, -.55)))
    for x_ in np.linspace(-24, 24, 13): bl.add(superbox(.9, .8, 1.1, 8, 14, 8), '#51306e', M=M4(t=(x_, -2.4, -2.1)))
    for s_ in (-1, 1): bl.add(tube([(s_ * 9.4, 6, -.2), (s_ * 9.4, 6, 9)], .42, 10), '#3b2452'); bl.add(tube([(s_ * 9.4, 6, 9), (s_ * 9.4, 6, 9.7)], [.9, .5], 12), '#51306e')
    bl = bl.obj('roof', auto=30); line = newline(); SHOT = 5.02; HIT = SHOT + .075
    sky_ = nightsky(g.h, g.w); web_ = alpha_web(g.h, g.w, .5, .47, .74 * g.w, 11, 6.5, 16, 10); far, _ = skyline(g.h, g.w, .70, .80, '#5a2668', 5, n=90); near, _ = skyline(g.h, g.w, .80, .90, '#2a1445', 8, .10, .22, n=60)
    kw0 = dict(clen=10.5)
    def pic(i, t):
        T = t + T0; u = sm(0, 2.5, T) + .10 * max(0, T - 2.5); tr = sm(1.72, 2.12, T); pt = back((T - 4.10) / .26, 1.6) if T > 4.10 else 0; f = np.clip((T - SHOT + .05) / .08, 0, 1); rec = math.exp(-max(0, T - SHOT) * 9) * math.sin(max(0, T - SHOT) * 38) * (T > SHOT)
        K = mx(STAND, POINT, min(pt, 1.0)); yaw = -34 * (1 - tr) + 10 * tr - 6 * pt; G = turn((0, 0, 1), yaw); K['tw'] = float(K['tw']) + 7 * tr * math.sin((T - 1.72) * 5) * math.exp(-(T - 1.72) * 1.5) * (T > 1.72); K['bend'] = float(K['bend']) - 5 * rec + 1.2 * math.sin(T * 2.3)
        gu = .62 + .20 * math.sin(T * 2.6) + .10 * math.sin(T * 6.1 + 1) + .45 * math.exp(-abs(T - NAME_T - .06) * 6); kw = dict(G=G, wind=(.95, .42, .34), gust=gu, flare=2.3 + .35 * math.sin(T * 1.9), curl=(82, 84 * (1 - f) + 6 * f if pt > 0 else 78), thumb=(48, 50 * (1 - f)), spread=(0, 12 * f), **kw0)
        K['look'] = -46 * (1 - tr); pose(Q, K, T, **kw); z0 = min(B.J['foot.L'][1][2], B.J['foot.R'][1][2], B.X[B.u][:, 2].min() + .25) - .30; ps = (0, 0, -z0); hd = B.J['head'][0] - (0, 0, z0)
        dz = sm(4.02, 4.62, T); d = 33.0 - 13.5 * u; k_ = 1 - .30 * dz; look(g.cam, (-3.2 + 3.0 * u, -d * k_, 12.55 - (12.55 - 3.4 - .6 * u) * k_), (.15, 0, 11.4 + 1.15 * u), 34 * k_, roll=-4 + 4 * u); cp = np.array(g.cam.location)
        pose(Q, K, T, pos=ps, **kw); K2 = aim(K, hd, cp, G, 0, amt=float(tr)); K2['look'] = float(K2['look']); 
        if pt > 0: L = reach(B, 'R', at(.40, .56, (cp[1] * -1) - 5.4 + .4 * abs(rec)), camdir(-.8, -.6, .1), G, hand=(camdir(-.05, .93, .33) if f > .5 else camdir(.12, .02, 1))); p_ = min(1.0, max(0, pt)); K2.update({b_: nrm(np.asarray(K[b_], float)) * (1 - p_) + nrm(L[b_]) * p_ for b_ in L})
        pose(Q, K2, T, pos=ps, **kw); Fc.set(True); sun('key', (-.36, -.86, .40)); sun('rim', (.72, .62, .30)); sun('fill', (.4, -1, -.2))
        line.hide_render = True
        im = lay(sky_, web_, 1.0 + .16 * u, .012 * math.sin(T * 1.3) * .3, 0); im = lay(im, far, 1.0 + .06 * u, 0, .02 * u); im = lay(im, near, 1.0 + .16 * u, 0, .05 * u); P = soft(shoot(g.S), lo=.13); im = ink(P, im, i, PQ)
        if T > SHOT + .01: p = proj(Q.noz['R'][0])[:2]; q = np.clip((T - SHOT) / .07, 0, 1); im = rope(im, p, p + (np.array((.50 * g.w, .50 * g.h)) - p) * q, 12 * g.u, 60 * g.u * q, t=T); im = star(im, p[0], p[1], 150 * g.u * math.exp(-(T - SHOT) * 7) + 1, 1.0, '#cfe8ff')
        if SHOT <= T < SHOT + .05: im = flash(im, .4)
        return im
    def post(im, i, t):
        T = t + T0; im = name(im, T); k = im.shape[1] / 1080
        if T >= HIT:
            u = np.clip((T - HIT) / .40, 0, 1); im = web2d(im, .50, .50, 950 * k * (1 + .5 * u), min(1, u * 3.4), 4, 10 + 26 * ein(u, 2))
            for j, (x_, y_) in enumerate(((.16, .22), (.86, .30), (.20, .82), (.84, .80), (.5, .10), (.5, .93))):
                v = (T - HIT - .09 - .035 * j) / .14
                if v > 0: im = web2d(im, x_, y_, 620 * k * (1 + .3 * u), min(1, v), 20 + j, 9 + 26 * ein(u, 2), arms=11, rings=7)
            im = flash(im, float(.94 * sm(.72, 1.0, u)), '#f7fbff')
        return im
    def cm(t):
        T = t + T0; a = math.exp(-max(0, T - NAME_T) * 8) * (T >= NAME_T); b = math.exp(-max(0, T - HIT) * 8) * (T >= HIT); return dict(zoom=1.02 + .05 * a + .05 * b, dx=(.022 * a + .02 * b) * math.sin(T * 95), dy=(.028 * a + .02 * b) * math.cos(T * 83), rot=(1.0 * a + b) * math.sin(T * 70))
    return dict(n=n, pic=pic, cam=cm, post=post)
def E13(w, h): return QUEEN(w, h, 0.0, 102)
def E14(w, h): return QUEEN(w, h, 4.0, 42)
# ================================================================ E07: two bracelets, the mask, the jump
def face(Q):
    """the clean mask strip (instead of the painted one) for all shots"""
    s = Bare(Q); s.set(True); return s
class Bare:
    """her own face: eyes with a pupil, brows, and a mask that she can pull over the eyes"""
    def __init__(s, Q):
        B = s.B = Q.B; s.Q = Q; me = Q.o.data; n = len(me.vertices); s.R6 = np.zeros(n, np.float32); me.attributes['R6'].data.foreach_get('value', s.R6); V = B.rest; J = lambda b: B.R.h[B.R.i[b]]; hv = V[B.w('head') > .5]; s.ax = np.array((0, J('head')[1] + .25)); ez = Q.ez; s.ez = ez
        r_ = np.hypot(hv[:, 0] - s.ax[0], hv[:, 1] - s.ax[1]); ph = np.arctan2(hv[:, 0], -(hv[:, 1] - s.ax[1])); keep = r_ > .45; r_, ph, hz = r_[keep], ph[keep], hv[keep][:, 2]
        def surf(p, z, off=0.0, k=6):
            p, z = np.atleast_1d(p).astype(float), np.atleast_1d(z).astype(float); d = np.hypot((p[:, None] - ph[None]) * 1.0, z[:, None] - hz[None]); i = np.argsort(d, 1)[:, :k]; w = 1 / (np.take_along_axis(d, i, 1) + .02) ** 2; w /= w.sum(1, keepdims=True); r = (r_[i] * w).sum(1) + off; return np.stack([s.ax[0] + np.sin(p) * r, s.ax[1] - np.cos(p) * r, z], 1)
        s.surf = surf; E_ = [B.V0[q] for q in B.eye]; s.ec = [np.array((q[:, 0].mean(), q[:, 1].min(), q[:, 2].mean())) for q in E_]; b = Bag()
        for q in B.eye: f = B.M.f[np.isin(B.M.f, q).all(1)]; u, F = HU.compact(B.V0, f); b.add((B.V0[u], F), '#fff7f0')
        for c in s.ec:
            for r, col, o in ((.118, '#1a1016', .006), (.100, '#7a4a22', -.006), (.055, '#0c0810', -.016)): a = np.arange(20) / 20 * 6.2832; P = np.concatenate([[(c[0], c[1] - .012 + o * 1.0, c[2])], np.stack([c[0] + np.cos(a) * r, np.full(20, c[1] + .012 + o), c[2] + np.sin(a) * r * 1.05], 1)]); b.add((P, np.array([(0, 1 + (j + 1) % 20, 1 + j, 1 + j) for j in range(20)])), col)
            b.add(superbox(.028, .012, .030, 2, 10, 8), '#ffffff', M=M4(t=(c[0] - .040, c[1] - .030, c[2] + .045)))
        s.eyes = b.obj('eyes2'); s.eV = b.V.copy(); b = Bag()
        for sg in (-1, 1):
            u = np.linspace(0, 1, 12); p = sg * (.14 + .52 * u); z = ez + .30 + .13 * np.sin(u * 2.3) - .06 * u; P = surf(p, z, .035); b.add(tube(P, [.055 * (1 - .75 * abs(q - .3) ** 1.2) * (1 if 0 < q < 1 else .4) for q in u], 8), '#1b1018')
            u = np.linspace(-1, 1, 14); c = s.ec[0 if (s.ec[0][0] > 0) == (sg > 0) else 1]; p0 = math.atan2(c[0], -(c[1] - s.ax[1])); P = surf(p0 + sg * .235 * u, c[2] + .125 - .115 * u ** 2 + .02 * u, .03); b.add(tube(P, [.026 * (1.25 - .5 * abs(q)) for q in u], 6), '#120a12')
        s.brow = b.obj('brows'); s.bV = b.V.copy()
        # the mask: a strip that fits her face, with two holes
        nx, nz = 150, 34; p = np.linspace(-1.72, 1.72, nx); v = np.linspace(-1, 1, nz); PH, VV = np.meshgrid(p, v); X_ = np.abs(np.sin(PH)) * 1.0; Z = ez + .02 + .10 * X_ + VV * (.275 - .05 * np.clip(np.abs(PH) - 1.0, 0, 1)); P = surf(PH.ravel(), Z.ravel(), .070, 8).reshape(nz, nx, 3); hole = np.zeros((nz, nx), bool)
        for c in s.ec: p0 = math.atan2(c[0], -(c[1] - s.ax[1])); hole |= ((PH - p0) / .27) ** 2 + ((Z - c[2]) / .125) ** 2 < 1
        F = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(nz - 1) for i in range(nx - 1) if not (hole[j, i] or hole[j, i + 1] or hole[j + 1, i] or hole[j + 1, i + 1])]; s.mV = P.reshape(-1, 3); s.mask = mesh('mask', s.mV, np.array(F), col=rgb(RED)); s.end = {q: s.mV[np.argmin(np.abs(s.mV[:, 0] - sg * 9) + 3 * np.abs(s.mV[:, 2] - ez - .1))] for q, sg in (('L', 1), ('R', -1))}
        s.on = None
    def set(s, on, off=(0, 0, 0), tilt=0.0, show=True, look_=(0, 0)):
        """call after pose. on = the mask sits on the skin; else the strip hangs at off (in head space)"""
        B = s.B; Q = s.Q
        if s.on is None: Q.o.data.attributes['R6'].data.foreach_set('value', np.full(len(s.R6), -1, np.float32)); Q.o.data.update()
        s.on = on
        hasattr(B.R, 'A') or B.pose({}); rg = lambda X: X @ B.R.A[B.R.i['head']][:, :3].T + B.R.A[B.R.i['head']][:, 3]; Q.eyes.hide_render = not bool(on); s.eyes.hide_render = bool(on); s.brow.hide_render = bool(on); s.mask.hide_render = not bool(show); X = s.eV.copy(); k = len(X); X[:, 0] += look_[0]; X[:, 2] += look_[1]; ne = sum(len(q) for q in B.eye); X[:ne] = s.eV[:ne]; move(s.eyes, rg(X)); move(s.brow, rg(s.bV)); c = np.array((0, s.ax[1], s.ez)); T = lambda q: rg((q - c) @ turn((1, 0, 0), tilt).T + c + np.asarray(off, float)); s.T = T; move(s.mask, T(s.mV)); return T
class Cuff:
    """her left bracelet in two halves with a hinge"""
    def __init__(s, Q):
        s.Q = Q; b = bracelet(); V, F, C, E = np.concatenate(b.V), np.concatenate(b.F), np.concatenate(b.C), np.concatenate(b.E); s.o = []; ring_ = np.arange(len(V)) < 40 * 6 + 40 * 4 * 2; s.hinge = np.array((-.55, 0, 0)); c = V[F].mean(1); top = c[:, 1] > .001
        for k, sel in ((0, ~top), (1, top)): f = F[sel]; u, inv = np.unique(f.ravel(), return_inverse=True); s.o.append((mesh(f'cuff{k}', V[u], inv.reshape(f.shape), col=C[u], emi=E[u], auto=35), V[u]))
        a, b_, p, e, pl = Q.br['L']; s.idx = (a, b_); wr, el = Q.B.R.h[Q.B.R.i['wrist.L']], Q.B.R.h[Q.B.R.i['lowerarm01.L']]; s.e = nrm(wr - el); q = Q.B.pal0['L']; s.pl = nrm(q - s.e * (q @ s.e)); s.xx = np.cross(s.pl, s.e); s.c = wr - s.e * .42
    def set(s, open_, show=True):
        """open_ in degrees, 0 = closed"""
        B = s.Q.B; A = B.R.A[B.R.i['lowerarm02.L']]
        for k, (o, V) in enumerate(s.o): o.hide_render = not bool(show); X = V if k == 0 else (V - s.hinge) @ turn((0, 0, 1), open_).T + s.hinge; X = X * .94 @ np.stack([s.xx, s.pl, s.e], 1).T + s.c; move(o, X @ A[:, :3].T + A[:, 3])
        if show: X = np.zeros((len(s.Q.brac.data.vertices), 3), np.float32); s.Q.brac.data.vertices.foreach_get('co', X.ravel()) if False else None
    def hideleft(s):
        me = s.Q.brac.data; X = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', X); X = X.reshape(-1, 3); X[s.idx[0]:s.idx[1]] = (0, 500, -500); move(s.Q.brac, X)
CLICK, CLANG, CB, MASK, FLASH, CC, LEAP, WEB2 = .54, 1.04, 1.42, 2.02, 2.12, 2.58, 2.80, 3.66
HOLD = {**leg('L', (.30, -.10, -1), (.05, .10, -1)), **leg('R', (-.30, .06, -1), (-.05, .12, -1)), **arm('R', (-.55, -.45, -.8), (.45, -.80, .25), (.6, -.7, .2)), **arm('L', (.60, -.40, -.8), (-.55, -.75, .45), (-.6, -.6, .5)), 'tw': 0, 'nod': 20, 'bend': 2, 'look': 0}
EDGE = {**leg('L', (.34, -.80, -.55), (.12, .62, -.80), (.2, -1, -.2)), **leg('R', (-.32, -.35, -.95), (-.10, .75, -.70), (-.2, -1, -.25)), **arm('R', (-.45, .75, -.60), (-.25, .55, -.70), (-.2, .3, -1)), **arm('L', (.45, .75, -.60), (.25, .55, -.70), (.2, .3, -1)), 'tw': 0, 'nod': -20, 'bend': 22, 'look': 0}
FLY = {**leg('L', (.34, .30, -.95), (.10, .55, -.85), (.1, .5, -1)), **leg('R', (-.42, -.55, -.75), (-.10, .75, -.70), (-.1, .5, -1)), **arm('R', (-1, -.10, .32), (-.90, -.30, .45), (-.8, -.3, .5)), **arm('L', (1, -.05, .30), (.90, -.35, .40), (.8, -.3, .5)), 'tw': 0, 'nod': -28, 'bend': -10, 'look': 0}
THROW = {**FLY, **arm('R', (-.80, -.65, .45), (-.75, -.70, .45), (-.5, -.5, 1)), 'tw': 14}
def E07(w, h):
    begin(w, h); Q = queen(); B = Q.B; Fc, Cf = Bare(Q), Cuff(Q); city = canyon(half=70, y0=-1700, y1=-4, zg=-420, seed=9, tops=(-130, 30), on=.42, fit=True); roof = Bag().add(superbox(75, 40, 3.0, 14, 30, 12), '#3b2452', M=M4(t=(0, 41.0, -3.6))).add(superbox(76, 41, .55, 14, 30, 8), '#51306e', M=M4(t=(0, 41.0, -.55))).obj('roof', auto=30)
    def wall(): 
        if 'w' not in _b: im = rays(grad(g.h, g.w, '#2a0f45', '#8a2456', 1.0), .5, .42, '#4f1a5e', 24, 6, amt=.65); _b['w'] = halft(im, '#c23a68', np.clip((grid(g.h, g.w)[1] / g.h - .5) * 1.1, 0, 1), 18, 30)
        return _b['w']
    def sky():
        if 's' not in _b: im = rays(grad(g.h, g.w, '#1a0a36', '#e0467c', .8), .5, .30, '#7a1f6a', 26, 4, amt=.7); _b['s'] = halft(im, '#ff7a96', np.clip((grid(g.h, g.w)[1] / g.h - .2) * 1.3, 0, 1), 18, 30)
        return _b['s']
    def pa(i, t):
        """the bracelets"""
        city.hide_render = roof.hide_render = True; Q.cape.hide_render = True; c1 = np.clip((t - CLICK + .10) / .10, 0, 1); go = sm(CLICK + .10, CLICK + .34, t); up = back((t - CLANG + .16) / .18, 1.6) if t > CLANG - .16 else 0; up = float(np.clip(up, 0, 1.1)); K = dict(HOLD); G = turn((0, 0, 1), 6); kw = dict(G=G, wind=(.4, .3, -.1), gust=.16, curl=(70 - 10 * (1 - c1), 34 * (1 - go) + 82 * go), thumb=(46, 14 + 34 * go)); pose(Q, K, t, **kw); hd = B.J['head'][0].copy()
        wl = np.array((.55, -4.1, 4.55)) * (1 - up) + np.array((.92, -4.35, 3.95)) * up; wr_ = np.array((-1.95, -4.55, 5.15)) * (1 - c1) + np.array((-1.35, -4.30, 5.15)) * c1; wr_ = wr_ * (1 - go) + np.array((-2.4, -3.9, 3.6)) * go; wr_ = wr_ * (1 - up) + np.array((-.92, -4.35, 3.95)) * up; wl = wl + np.array((.06 * math.sin(t * 9), 0, .05 * math.cos(t * 8)))
        hl = np.array((-.75, -.35, .60)) * (1 - up) + np.array((-.10, -.25, 1)) * up; hr = np.array((.85, .10, -.05)) * (1 - go) + np.array((.1, -.4, .9)) * go; K.update(reach(B, 'L', wl, (1, .2, -.8), G, hand=hl)); K.update(reach(B, 'R', wr_, (-1, .2, -.8), G, hand=hr)); K['nod'] = 24 - 8 * up; pose(Q, K, t, **kw); Fc.set(False, show=False, look_=(0, -.035)); Cf.set(78 * (1 - c1) if c1 < 1 else 5 * math.exp(-(t - CLICK) * 14) * math.sin((t - CLICK) * 60)); Cf.hideleft()
        m = (B.J['wrist.L'][0] + B.J['wrist.R'][0] * .55) / 1.55; tg = np.array((-.05, -1.5, 5.6)) * .40 + m * .60; look(g.cam, (1.3 - 1.3 * t, -13.6 + .9 * t, 5.6), tg, 42 + 1.5 * t, roll=5 - 6 * t); sun('key', (-.42, -.80, .55)); sun('rim', (.85, .35, .25)); sun('fill', (.4, -1, -.2)); im = ink(shoot(g.S), wall(), i, PQ)
        for a, sd in ((CLICK, 1), (CLANG, 2)):
            if a <= t < a + .30: p = proj(Q.noz['L'][0])[:2] if sd == 1 else (proj(Q.noz['L'][0])[:2] + proj(Q.noz['R'][0])[:2]) / 2; u = (t - a) / .30; im = spark(im, p[0], p[1], g.w * (.16 + .34 * eout(u, 2)), u, sd); im = star(im, p[0], p[1], g.w * (.34 if sd == 1 else .46) * (1 - u) ** 1.5 + 1, 1.0, '#ffe9a8', rot=.3 * sd)
            if a <= t < a + .045: im = flash(im, .45, '#fff4d8')
        return im
    def pb(i, t):
        """the mask"""
        city.hide_render = roof.hide_render = True; Q.cape.hide_render = False; [setattr(o, 'hide_render', True) for o, _ in Cf.o]; u = sm(CB - .10, MASK, t); on = t >= MASK; aft = sm(MASK + .05, MASK + .30, t); K = dict(HOLD); G = turn((0, 0, 1), -8); nd = 16 * (1 - sm(MASK - .1, FLASH + .08, t)) - 4; K['nod'] = nd; K['bend'] = 0; kw = dict(G=G, wind=(.9, .5, .25), gust=.45 + .5 * math.exp(-abs(t - FLASH) * 6), flare=2.4, clen=8, curl=(40 - 10 * aft, 40 - 10 * aft), thumb=(30, 30)); pose(Q, K, t, **kw); off = np.array((0, -.80 * (1 - u) ** .7, 1.25 * (1 - min(1.0, u * 1.18)) ** 1.3)); T = Fc.set(on, off, tilt=-18 * (1 - u), look_=(0, .02 - .05 * u))
        for sd, sg in (('L', 1), ('R', -1)):
            p = T(Fc.end[sd][None])[0]; hv = nrm(np.array((-sg * .42, -.10, .90))); wt = p - hv * 1.62 + np.array((sg * .22, -.10, 0)); wt = wt + (np.array((sg * 2.6, -1.2, -2.8)) * aft); K.update(reach(B, sd, wt, (sg, -.1, -.75), G, hand=hv))
        pose(Q, K, t, **kw); Fc.set(on, off, tilt=-18 * (1 - u), look_=(0, .02 - .05 * u)); e_ = B.J['head'][0] + G @ np.array((0, 0, .75)); z = sm(MASK, CC, t); look(g.cam, e_ + np.array((.9 - 1.2 * (t - CB), -9.6 + .5 * (t - CB) - 1.9 * 0 + 1.5 * z, -.55)), e_ + np.array((.02, 0, .10)), 47 + 5 * z, roll=-7 + 8 * (t - CB)); sun('key', (-.45, -.82, .42)); sun('rim', (.85, .35, .25)); sun('fill', (.4, -1, -.2))
        lv = 0.0 if t < FLASH else 1.0; Q.eyes.data.attributes['Emi'].data.foreach_set('value', np.full(len(Q.eyes.data.vertices), .10 + 1.2 * lv, np.float32)); Q.eyes.data.update(); im = ink(shoot(g.S), wall(), i, PQ)
        if t >= FLASH - .01:
            v = np.clip((t - FLASH) / .42, 0, 1); pe = [proj(B.X[q].mean(0) + G @ np.array((0, -.25, 0)))[:2] for q in B.eye]
            for q in pe: im = star(im, q[0], q[1], g.w * (.40 * (1 - v) ** 2 + .05), 1.0 * (1 - .4 * v), '#cfe4ff')
            if t < FLASH + .05: im = flash(im, .35)
            im = speed(im, .5, .44, i, 60, '#ffd3e6', .7 * (1 - v), .30)
        return im
    def pc(i, t):
        """the jump"""
        city.hide_render = roof.hide_render = False; Q.cape.hide_render = False; [setattr(o, 'hide_render', True) for o, _ in Cf.o]; Q.eyes.data.attributes['Emi'].data.foreach_set('value', np.full(len(Q.eyes.data.vertices), 1.2, np.float32)); q = max(0.0, t - LEAP); cr = sm(CC - .1, CC + .12, t) * (1 - sm(LEAP - .05, LEAP + .12, t)); f = sm(LEAP - .04, LEAP + .22, t); K = mx(EDGE, FLY, f); th = back((t - WEB2 + .08) / .14, 1.8) if t > WEB2 - .08 else 0; K = mx(K, THROW, min(1.0, th)); ln = 26 * (1 - f) + (44 + 26 * sm(.1, .8, q)) * f; op = back((t - 3.02) / .30, 1.6) if t > 3.02 else 0; op = max(0.0, op)
        kw = dict(lean=ln, wind=np.array((.10, .60, .15)) * (1 - f) + np.array((.12 * math.sin(t * 7), .55, .55)) * f, gust=.8 + .3 * math.sin(t * 9) * f, flare=1.2 + 2.3 * op, clen=9.0 + .8 * op, curl=(60 * (1 - f) + 10 * f, 60 * (1 - f) + 10 * f), thumb=(20, 20), spread=(12 * f, 12 * f)); pose(Q, K, t, **kw); Fc.set(True)
        z0 = min(B.J['foot.L'][1][2], B.J['foot.R'][1][2], B.X[B.u][:, 2].min() + .25) - .30; yf = min(B.J['foot.L'][1][1], B.J['foot.R'][1][1])
        if '_z' not in _b: pose(Q, EDGE, LEAP, **{**kw, 'lean': 26}); _b['_z'] = (min(B.J['foot.L'][1][2], B.J['foot.R'][1][2]) - .30, min(B.J['foot.L'][1][1], B.J['foot.R'][1][1]))
        a, b_ = _b['_z']; gp = np.array((0, .9 - yf, -z0)); lp = np.array((.6 * q, .9 - b_ - 15.5 * q, -a + 9.0 * q - 21.0 * q * q)); ps = gp if t < LEAP else lp; pose(Q, K, t, pos=tuple(ps), **kw); ch = B.J['spine01'][0]
        k = sm(LEAP - .05, 3.7, t); cp = np.array((3.6, 15.5, 16.0)) * (1 - k) + np.array((1.0, 5.5, 21.0)) * k + np.array((0, -4, -10.0)) * sm(3.1, 4.25, t); tg = ch * .80 + (ch + np.array((0, -16, -26))) * .20; look(g.cam, cp, tg, 23 - 1.5 * k, roll=-10 + 15 * k); sun('key', (-.55, .45, .75)); sun('rim', (.80, -.50, -.10)); sun('fill', (.3, 1, .2)); P = soft(shoot(g.S)); im = ink(P, sky(), i, PQ); im = fog(im, P, 90, 1300, '#a03a80', .8, .9)
        if t > WEB2: p = proj(Q.noz['R'][0])[:2]; a_ = proj((-70, -70, 26))[:2]; im = rope(im, p, p + (a_ - p) * np.clip((t - WEB2) / .10, 0, 1), 12 * g.u, 7 * g.u, bow=(0, 30 * g.u * (1 - sm(WEB2, WEB2 + .2, t))), t=t); im = star(im, p[0], p[1], 120 * g.u * math.exp(-(t - WEB2) * 8) + 1, 1.0, '#cfe8ff')
        if q > .02: im = speed(im, .5, .62, i, 50, '#e8c6ff', .50 * min(1, q * 4), .40)
        return im
    def pic(i, t): return pa(i, t) if t < CB else pb(i, t) if t < CC else pc(i, t)
    def cm(t):
        k = sum(a * math.exp(-(t - s_) * 10) * (t >= s_) for s_, a in ((CLICK, .7), (CLANG, 1.0), (FLASH, .6))) * (t < CC); j = .006 * (t > LEAP); return dict(zoom=1.02 + .035 * k + (.05 * (t - CB) if CB <= t < CC else 0), dx=.018 * k * math.sin(t * 95) + j * math.sin(t * 40), dy=.020 * k * math.cos(t * 83) + j * math.cos(t * 33), rot=.9 * k * math.sin(t * 70))
    return dict(n=102, pic=pic, cam=cm, post=None)
def spark(im, x, y, r, u, seed=0, col='#ffe27a', n=16):
    """flying sparks around a hit"""
    h, w = im.shape[:2]; rs = np.random.RandomState(seed + 40); m = np.zeros((h, w), np.uint8); m2 = m.copy()
    for i in range(n): a = i / n * 6.283 + rs.uniform(-.2, .2); L = rs.uniform(.55, 1.15); r1, r0 = r * L, r * L * (.35 + .6 * u); wd = max(1.0, (1 - u) * 13 * w / 1210 * rs.uniform(.6, 1.2)); e = np.array((math.cos(a), math.sin(a))); q = np.array((-e[1], e[0])); c = np.array((x, y)); P = np.array([c + e * r0 - q * wd * .3, c + e * (r0 + (r1 - r0) * .7) - q * wd, c + e * r1, c + e * (r0 + (r1 - r0) * .7) + q * wd, c + e * r0 + q * wd * .3]); cv2.fillPoly(m, [(P * 8).astype(np.int32)], 255, cv2.LINE_AA, 3)
    m2 = cv2.dilate(m, np.ones((5, 5), np.uint8)); return over(over(im, m2, '#1a0f0a', .9), m, col)
SHOTS = dict(E01=E01, E13=E13, E14=E14, E07=E07)
def test(name, ids, out=None, w=540, h=960, cols=6):
    t0 = time.time(); d = SHOTS[name](w, h); print('built', round(time.time() - t0, 1), flush=True); ims = []; key = None
    for i in ids:
        j = i // 2 * 2
        if j != key: last = d['pic'](j, j / FPS); key = j
        im = cam2(last.astype(np.float32), out=(w, h), **{**dict(zoom=1.0, dx=0.0, dy=0.0, rot=0.0), **(d['cam'](i / FPS) or {})}); im = d['post'](im, i, i / FPS) if d.get('post') else im; ims.append(paper(im, i)); print(i, round(time.time() - t0, 1), flush=True)
    while len(ims) % cols and len(ims) > cols: ims.append(np.zeros_like(ims[0]))
    r = [np.hstack(ims[a:a + cols]) for a in range(0, len(ims), cols)]; s = np.vstack(r); k = min(1.0, 2000 / s.shape[1]); cv2.imwrite(out or f'/home/claude/p44/t/e2_{name}.jpg', cv2.resize(s, None, fx=k, fy=k, interpolation=cv2.INTER_AREA), [1, 88])
if __name__ == '__main__':
    if sys.argv[1] == 'test': test(sys.argv[2], [int(q) for q in sys.argv[3].split(',')], *(sys.argv[4:5]))
    else:
        for n in sys.argv[2:]: d = SHOTS[n](W, H); run(n, d['n'], d['pic'], d['cam'], d.get('post'))
