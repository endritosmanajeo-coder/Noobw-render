from panther import *
S, cam = start(spp=4, over=OV); Pn = Panther(); hh, ww = S.render.resolution_y, S.render.resolution_x; PP = dict(rim='#ffd94a', shade='#33407e', dark='#0c1030', light='#e6f0ff', rimw=1.0)
chim = Bag().add(superbox(3.9, 2.6, 6, 12, 24, 12), '#3a3550', M=M4(t=(0, 0, -6))).add(superbox(4.4, 3.0, .45, 12, 24, 10), '#4a4466', M=M4(t=(0, 0, -.45))).obj('chim', auto=30)
for i in range(9): pass
CR = {**arm('L', (.42, -.55, -.72), (-.10, -.35, -1), (0, -.7, -.7)), **arm('R', (-.42, -.55, -.72), (.10, -.35, -1), (0, -.7, -.7)), **leg('L', (.62, -.78, .22), (.10, .62, -1), (.25, -1, -.12)), **leg('R', (-.62, -.78, .22), (-.10, .62, -1), (-.25, -1, -.12)), 'lean': 34, 'bend': 26, 'nod': -46}
SINK = {**CR, **leg('L', (.66, -.70, .42), (.10, .80, -.9), (.25, -1, -.12)), **leg('R', (-.66, -.70, .42), (-.10, .80, -.9), (-.25, -1, -.12)), 'lean': 48, 'bend': 34, 'nod': -62}
LP = {**arm('L', (.62, -.80, .18), (.18, -1, .16), (.05, -1, -.05)), **arm('R', (-.62, -.42, .70), (-.55, -.62, .62), (-.3, -.9, .35)), **leg('L', (.52, .20, -.85), (.10, 1.0, -.25), (.1, .9, -.6)), **leg('R', (-.50, -.72, -.45), (-.05, .60, -.85), (-.1, -.3, -1)), 'lean': 34, 'bend': 16, 'nod': -44, 'roll': 13, 'yaw': 14}
ST = {**arm('L', (.55, -.70, .55), (.15, -.80, .60), (0, -1, .25)), **arm('R', (-.35, -1, .10), (.28, -1, -.12), (.45, -1, -.5)), **leg('L', (.45, .80, -.55), (.18, 1.0, -.05), (.2, .8, -.6)), **leg('R', (-.42, -.10, -.90), (-.15, 1.0, -.45), (-.1, .5, -1)), 'lean': 44, 'bend': 14, 'nod': -50, 'roll': -8, 'yaw': -16}
CR.update(roll=0, yaw=0); SINK.update(roll=0, yaw=0)
def mixp(A, B_, u): return {k: np.asarray(A[k], float) * (1 - u) + np.asarray(B_[k], float) * u for k in A}
def setp(K, t, pos, **k):
    K = dict(K); ln, bd, nd, rl, yw = [float(K.pop(q)) for q in ('lean', 'bend', 'nod', 'roll', 'yaw')]; Pn.pose(K, t, root=turn((0, 1, 0), rl) @ turn((0, 0, 1), yw) @ HU.rot(ln, 0, 0), rot={'spine04': (bd * .3, 0, 0), 'spine03': (bd * .35, 0, 0), 'spine02': (bd * .35, 0, 0), 'neck01': (nd * .35, 0, 0), 'head': (nd * .65, 0, 0)}, move=pos, **k)
_b = {}
def moon(t):
    if 'm' not in _b:
        im = grad(hh, ww, '#070b26', '#1d2f74', 1.0); rs = np.random.RandomState(2)
        for _ in range(90): cv2.circle(im, (int(rs.uniform(0, ww)), int(rs.uniform(0, hh * .75))), int(rs.uniform(1, 4)), (.85, .9, 1.), -1, cv2.LINE_AA)
        c = (int(ww * .5), int(hh * .43)); R = int(ww * .455); x, y = grid(hh, ww); d = np.hypot(x - c[0], y - c[1]); im = halft(im, '#2f55b8', np.clip(1.35 - d / R * .72, 0, 1), 20, 45); m = sm(1.2, -1.2, d - R - 9)[..., None]; im = im * (1 - m) + rgb('#0a0a18') * m; m = sm(1.2, -1.2, d - R)[..., None]; mo = np.zeros_like(im) + rgb('#ffd93b'); mo = halft(mo, '#ffb01f', np.clip((d / R) ** 3 * .55 + .35 * sm(.05, .5, noise(hh, ww, 210, 5, 2)), 0, 1), 15, 30)
        for q in range(9): a = rs.uniform(0, 6.28); r = R * rs.uniform(.2, .85); k = R * rs.uniform(.05, .16); cv2.circle(mo, (int(c[0] + math.cos(a) * r), int(c[1] + math.sin(a) * r)), int(k), tuple(float(v) for v in rgb('#f2a51c')), -1, cv2.LINE_AA); cv2.circle(mo, (int(c[0] + math.cos(a) * r + k * .15), int(c[1] + math.sin(a) * r + k * .15)), int(k * .8), tuple(float(v) for v in rgb('#ffcf33')), -1, cv2.LINE_AA)
        im = im * (1 - m) + mo * m; _b['m'] = im; rf = np.zeros((hh, ww), np.uint8); X = 0; P = [(0, hh)]
        while X < ww: w_ = rs.uniform(.08, .20) * ww; h_ = rs.uniform(.80, .90) * hh; P += [(X, h_), (X + w_ * .5, h_ - rs.uniform(0, .04) * hh), (X + w_, h_)]; X += w_
        P += [(ww, hh)]; cv2.fillPoly(rf, [np.array(P, np.int32)], 255, cv2.LINE_AA); _b['r'] = rf.astype(np.float32)[..., None] / 255; win = np.zeros_like(im)
        for _ in range(46): x0, y0 = int(rs.uniform(0, ww)), int(rs.uniform(.89, .99) * hh); cv2.rectangle(win, (x0, y0), (x0 + 14, y0 + 22), tuple(float(v) for v in rgb('#ffb347')), -1)
        _b['w'] = win
    im = _b['m'] * (1 - _b['r']) + rgb('#0a0d22') * _b['r']; w = _b['w'] * _b['r']; return np.maximum(im, w)
SL = 1.90
def pic(i, t):
    if 'mv' not in _b: setp(SINK, .44, (0, 0, 0), open_=1, curl=(16, 16), thumb=(6, 6), spread=(10, 10)); B = Pn.B; _b['mv'] = (0, -(B.J['foot.L'][1][1] + B.J['foot.R'][1][1]) / 2 - .3, -(min(B.J['foot.L'][1][2], B.J['foot.R'][1][2]) - .35))
    tl_ = max(0, t - .48); u = np.interp(tl_, (0, .22, .95, 1.42), (0, .40, .68, 1.0)); vel = (0, .9, .25 - .5 * u)
    if t < .48: a = sm(.26, .44, t); K = mixp(CR, SINK, a); pos = np.zeros(3); op = sm(.10, .24, t); yaw = 0
    else: a = sm(0, .20, u); b = sm(.62, 1.0, u); K = mixp(mixp(SINK, LP, a), ST, b); pos = np.array((.5 * math.sin(u * 3.1), -21.0 * u ** 1.15, 2.4 * math.sin(min(1, u * 1.12) * 2.6) - 1.2 * u)); op = 1; yaw = 0
    setp(K, t, (0, 0, 0), vel=vel, open_=op, curl=(16 + 18 * (t > .5),) * 2, thumb=(6, 6), spread=(10, 10)); B = Pn.B
    if t < .48: z0 = min(B.J['foot.L'][1][2], B.J['foot.R'][1][2]) - .35; mv = (0, -(B.J['foot.L'][1][1] + B.J['foot.R'][1][1]) / 2 - .3, -z0); _b['mv'] = mv
    mv = np.array(_b.get('mv', (0, 0, 8.0))) + pos + np.array((-.9 * sm(0, .3, u), 0, 0))
    if u > .60: cp = np.array((0, -27, 4.2 + 1.2 * u)); tg = cp + np.array((.15, 3.0, .1)); hp = B.J['finger3-2.R'][0] - 0; mv = mv + (tg - (hp + mv)) * sm(.60, .97, u)
    setp(K, t, tuple(mv), vel=vel, open_=op, curl=(16 + 18 * (t > .5),) * 2, thumb=(6, 6), spread=(10, 10)); chim.hide_render = False
    cp_ = np.array((0, -27, 4.2 + 1.2 * u)); ch = B.J['spine01'][0]; di = nrm(ch + np.array((.6, 0, -.6)) - cp_); d0_ = nrm(np.array((0, 0, 7.6)) - cp_); k_ = .72 * sm(.18, .55, u) * (1 - sm(.62, .95, u)); d1_ = nrm(np.array((0, 0, 6.2)) - cp_); dd = d0_ * (1 - sm(.6, .95, u)) + d1_ * sm(.6, .95, u); look(cam, cp_, cp_ + (dd * (1 - k_) + di * k_) * 27, 27, roll=0); sun('key', (-.62, -.80, .35)); sun('rim', (.45, .85, .35), 1.15); sun('fill', (.4, -1, -.1)); P = shoot(S); im = ink(P, moon(t), i, PP)
    if u > .72: im = speed(im, .5, .45, i, 60, '#fff3b0', .75 * sm(.72, .9, u), .36)
    return im
def post(im, i, t):
    """three claws rip the picture: the paper of the old page is behind it"""
    if t < SL: return im
    u = (t - SL) / .40; h, w = im.shape[:2]; x, y = grid(h, w); e = eout(u, 2.2); d = np.array((.42, 1.0)); d = d / np.hypot(*d); nx, ny = d[1], -d[0]; s = (x - w / 2) * nx + (y - h / 2) * ny; al = ((x - w / 2) * d[0] + (y - h / 2) * d[1]) / h; m = np.zeros((h, w), np.float32); rg = .5 + .5 * noise(h, w, 34, 21, 2)
    for k, off in enumerate((-.27, 0, .27)):
        q = np.clip((u * 5.5 - k * .22) * 1.0, 0, 1); wd = (.012 + .33 * ein(np.clip(u - .12, 0, 1), 1.4)) * w * np.clip((q * 1.3 - .65 - al) * 6, 0, 1) * (1 - .35 * (al * 2) ** 2); m = np.maximum(m, sm(1.5, -1.5, np.abs(s - off * w) - wd - (rg - .5) * 26 * (wd > 1)))
    ed = cv2.dilate(m, np.ones((9, 9), np.uint8)); pc = rgb('#f4ecd6') * (1 + .03 * noise(h, w, 3, 2)[..., None]); im = im * (1 - ed[..., None]) + rgb('#0a0a18') * ed[..., None]; im = im * (1 - m[..., None]) + pc * m[..., None]
    if u < .10: im = im * .4 + .6
    return im
def cm(t): k = math.exp(-max(0, t - SL) * 9) * (t >= SL); j = math.exp(-max(0, t - .48) * 9) * (t >= .48); return dict(zoom=1.0 + .035 * t + .05 * k, dx=.02 * k * math.sin(t * 90) + .008 * j * math.sin(t * 80), dy=.02 * k * math.cos(t * 77) + .012 * j * math.cos(t * 70), rot=.8 * k * math.sin(t * 60))
if __name__ == '__main__':
    w = sys.argv[1]
    if w == 'test': ids = [int(q) for q in sys.argv[2].split(',')]; run('S06a', 62, pic, cm, post, only=ids); sheet('S06a_t', ids, 't/s06a.jpg', int(sys.argv[3]))
    else: run('S06a', 62, pic, cm, post)
