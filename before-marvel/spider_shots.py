from spider import *
S, cam = start(spp=4, over=OV); Q = Spider(); hh, ww = S.render.resolution_y, S.render.resolution_x; PQ = dict(rim='#ff9ad0', shade='#5a2a80', dark='#1c0c33')
line = mesh('line', *tube(np.array([(0, i, 0.) for i in range(24)]), .05, 8), col=rgb('#f7fbff'), emi=.9); ledge = Bag().add(superbox(9, 3.2, 1.2, 14, 24, 10), '#3b2452', M=M4(t=(0, .4, -1.2))).add(superbox(9.3, 3.5, .35, 14, 24, 8), '#51306e', M=M4(t=(0, .4, -.35))).obj('ledge', auto=30)
FIST = {**arm('R', (-.50, -.85, .10), (-.02, -.72, .72), (.02, -.70, .72)), **arm('L', (.75, .25, -.70), (.45, -.35, -.85), (.4, -.5, -.8)), **leg('L', (.40, -.30, -1), (.12, .22, -1)), **leg('R', (-.42, .22, -1), (-.15, .30, -1)), 'tw': -10, 'nod': 14, 'bend': 6}
OPEN = {**FIST, **arm('R', (-.52, -.85, .12), (-.02, -.76, .66), (0, -.42, .92))}
PULL = {**FIST, **arm('R', (-.75, .10, .25), (-.10, -.75, .55), (0, -.7, .6)), 'tw': 24, 'nod': 8, 'bend': -4}
def mx(A, B_, u): return {k: np.asarray(A[k], float) * (1 - u) + np.asarray(B_[k], float) * u for k in A}
def setq(K, t, pos=(0, 0, 0), lean=0, **k): K = dict(K); tw, nd, bd = [float(K.pop(q)) for q in ('tw', 'nod', 'bend')]; return Q.pose(K, t, root=HU.rot(lean, 0, 0), rot={'spine04': (bd * .3, 0, tw * .25), 'spine03': (bd * .35, 0, tw * .35), 'spine02': (bd * .35, 0, tw * .4), 'neck01': (nd * .35, 0, -tw * .4), 'head': (nd * .65, 0, -tw * .6)}, move=pos, **k)
_b = {}
def back1(t):
    if 'a' not in _b: _b['a'] = rays(grad(hh, ww, '#1c0a30', '#b0264e', 1.0), .52, .44, '#7a1a5e', 26, 4, amt=.75); _b['a'] = halft(_b['a'], '#e0436a', np.clip((grid(hh, ww)[1] / hh - .55) * 1.1, 0, 1), 18, 30)
    return _b['a']
def flash(im, a, col='#fff2f8'): return im * (1 - a) + rgb(col) * a
FIRE, YANK = .72, 2.12
from mathutils import Vector
def p01(i, t):
    f = np.clip((t - FIRE) / .07, 0, 1); K = mx(FIST, OPEN, back(f, 2.4) if f > 0 else 0); y = np.clip((t - YANK) / .22, 0, 1); K = mx(K, PULL, eout(y, 2)); rec = math.exp(-max(0, t - FIRE) * 10) * math.sin(max(0, t - FIRE) * 40) * (t > FIRE); K['bend'] = float(K['bend']) - 5 * rec
    c = (88 * (1 - f) + 6 * f) * (1 - y) + 85 * y; setq(K, t, wind=(.8, .6, .15), gust=.55 + .9 * math.exp(-max(0, t - FIRE) * 5) * (t > FIRE), curl=(60, c), thumb=(40, 55 * (1 - f) + 2 * f + 50 * y), spread=(0, 13 * f * (1 - y))); ledge.hide_render = True
    if 'c' not in _b: setq(OPEN, 0, curl=(60, 6)); p, e, pl = Q.noz['R']; _b['c'] = (p + e * 3.1 + pl * 3.9 + np.array((-.25, 0, -.35)), p + e * .30 + np.array((.80, 0, -.30))); setq(K, t, wind=(.8, .6, .15), gust=.55, curl=(60, c), thumb=(40, 55 * (1 - f) + 2 * f + 50 * y), spread=(0, 13 * f * (1 - y)))
    a, b = _b['c']; p, e, pl = Q.noz['R']; z_ = math.exp(-t * 11); a = a + (b - a) * (.06 * t); look(cam, a, b * (1 - z_) + (p - e * .35) * z_, 31 + 62 * z_, roll=9 - 2 * t - 16 * z_); sun('key', (-.62, -.80, .42)); sun('rim', (.8, .5, .3)); sun('fill', (.4, -1, -.2)); line.hide_render = not (t > FIRE + .02)
    if t > FIRE + .02:
        q = np.clip((t - FIRE - .02) / .07, 0, 1); bpy.context.view_layer.update(); fr_ = [np.array(v) for v in cam.data.view_frame(scene=S)]; v_ = fr_[3] + (fr_[0] - fr_[3]) * .53 + (fr_[2] - fr_[3]) * .445; tg = np.array(cam.matrix_world @ Vector([float(k_) for k_ in v_ / abs(v_[2]) * .7])); en = p + (tg - p) * q; P_ = np.array([p + (en - p) * s_ + np.array((0, 0, -.035)) * math.sin(s_ * math.pi) * (1 - y) + .016 * math.sin(s_ * 9 + t * 40) * np.array((1, 0, .5)) * s_ * (1 - s_) * 4 for s_ in np.linspace(0, 1, 24)]); move(line, tube(P_, [float(np.linalg.norm(P_[k] - np.array(cam.location))) * (.0032 + .0042 * k / 23 + .0016 * math.sin(k * 1.3) ** 2) for k in range(24)], 8)[0])
    P = shoot(S); bg = back1(t); im = ink(P, bg, i, PQ)
    if FIRE <= t < FIRE + .06: im = flash(im, .55)
    if y > 0: im = speed(im, .5, .45, i, 70, '#ffd3e6', .9 * y, .26)
    return im
def pp1(im, i, t):
    s_ = FIRE + .085
    if t >= s_: u = np.clip((t - s_) / .13, 0, 1); y = np.clip((t - YANK) / .30, 0, 1); im = web2d(im, .53, .44 + .012 * eout((t - s_) / 1.2), 860 * (1 + .9 * ein(y, 2)), u, 4, 10)
    y = np.clip((t - 2.62) / .28, 0, 1)
    return im * (1 - y) + rgb('#12061f') * y
def c01(t): k = math.exp(-max(0, t - FIRE - .08) * 9) * (t > FIRE + .08); j = math.exp(-t * 14); y = np.clip((t - YANK) / .75, 0, 1); return dict(zoom=1.0 + .03 * t + .06 * k + .55 * ein(y, 2.2), dx=.03 * k * math.sin(t * 95) + .02 * j * math.sin(t * 80), dy=.03 * k * math.cos(t * 83) + .03 * j * math.cos(t * 70), rot=1.2 * k * math.sin(t * 70) + 5 * ein(y, 2))
LAND = {**leg('L', (.52, -.88, -.02), (.12, .38, -1), (.15, -1, -.12)), **leg('R', (-.55, .05, -.90), (-.22, .95, -.42), (-.1, .55, -1)), **arm('R', (-.45, -.55, -.85), (-.05, -.45, -1), (0, -.8, -.6)), **arm('L', (.85, .55, .25), (.55, .60, .45), (.4, .5, .6)), 'tw': -8, 'nod': -34, 'bend': 30}
HEROQ = {**leg('L', (.36, -.42, -1), (.10, .30, -1), (.35, -1, -.15)), **leg('R', (-.40, .16, -1), (-.16, .22, -1), (-.45, -1, -.15)), **arm('R', (-.62, -.72, -.10), (.06, -1, .22), (.10, -1, .12)), **arm('L', (.80, .35, -.62), (-.42, -.52, -.74), (-.6, -.6, -.4)), 'tw': 12, 'nod': 6, 'bend': -5}
def back2(t):
    if 'b' not in _b:
        im = rays(grad(hh, ww, '#1c0a30', '#c22c50', 1.0), .5, .36, '#8a1f62', 24, 8, amt=.7); rs = np.random.RandomState(7); m = np.zeros((hh, ww), np.uint8); X = 0; P = [(0, hh)]
        while X < ww: w_ = rs.uniform(.07, .16) * ww; h_ = rs.uniform(.50, .74) * hh; P += [(X, h_), (X + w_, h_)]; X += w_
        P += [(ww, hh)]; cv2.fillPoly(m, [np.array(P, np.int32)], 255, cv2.LINE_AA); f = m.astype(np.float32)[..., None] / 255; e = cv2.dilate(m, np.ones((7, 7), np.uint8)).astype(np.float32)[..., None] / 255; im = im * (1 - e) + rgb('#0b0518') * e; im = im * (1 - f) + rgb('#2a1140') * f
        for _ in range(150):
            x0, y0 = int(rs.uniform(0, ww)), int(rs.uniform(.53, 1) * hh)
            if m[min(hh - 1, y0), min(ww - 1, x0)] and m[max(0, y0 - 30), min(ww - 1, x0)]: cv2.rectangle(im, (x0, y0), (x0 + 15, y0 + 24), tuple(float(v) for v in rgb('#ffc15a')), -1)
        _b['b'] = im
    return _b['b']
def p02(i, t):
    d = np.clip(t / .16, 0, 1); r = sm(.34, .78, t); K = mx(LAND, HEROQ, back((t - .34) / .46, 1.3) if t > .34 else 0); gust = .5 + 1.0 * math.exp(-abs(t - .16) * 4); lean = 22 * (1 - r); line.hide_render = True; ledge.hide_render = False
    kw = dict(wind=(.55, .75, .25 + .9 * math.exp(-abs(t - .14) * 5)), gust=gust, flare=2.9, clen=9.5, curl=(80 * r + 20, 8 + 78 * r), thumb=(45 * r, 10 + 40 * r), spread=(0, 10 * (1 - r)), lean=lean); setq(K, t, **kw); B = Q.B; z0 = min(B.J['foot.L'][1][2], B.J['foot.R'][1][2], B.X[B.u][:, 2].min() + .25) - .30; setq(K, t, pos=(0, 0, -z0 + 13 * (1 - d) ** 1.0), **kw)
    look(cam, (-3.0 + .5 * t, -20.5 + .5 * t, 1.6), (.25, 0, 7.7 - 1.4 * (1 - r)), 33, roll=-3); sun('key', (-.34, -.88, .42)); sun('rim', (.85, .45, .30)); sun('fill', (.4, -1, -.2)); P = shoot(S); im = ink(P, back2(t), i, PQ)
    from bpy_extras.object_utils import world_to_camera_view as wv; g0 = wv(S, cam, Vector((0, -1.5, -.1)))
    if .15 < t < .75:
        u = (t - .15) / .6; C = []
        for q in range(26): rs = np.random.RandomState(q + 5); sg = -1 if q % 2 else 1; C.append((ww * (g0.x + sg * (.03 + .52 * eout(u, 2.4) * rs.uniform(.25, 1))), hh * (1 - g0.y - .040 * u * rs.uniform(.1, 1) - .006), ww * rs.uniform(.022, .062) * (1 - u) ** .7 * 1.35))
        for k, c, o_ in ((6, '#0b0518', 0), (0, '#8f6aa8', 0), (-.22, '#dcbbe8', -.22)):
            for x, yy, rr in C: cv2.circle(im, (int(x + rr * o_ * .6), int(yy + rr * o_)), max(1, int(rr + (k if k > 0 else rr * k))), tuple(float(v) for v in rgb(c)), -1, cv2.LINE_AA)
    return im
def c02(t): k = math.exp(-max(0, t - .16) * 8) * (t > .16); return dict(zoom=1.0 + .045 * t + .03 * k, dx=.02 * k * math.sin(t * 95), dy=.035 * k * math.cos(t * 83) + .0, rot=.8 * k * math.sin(t * 70))
if __name__ == '__main__':
    w = sys.argv[1]
    if w in ('S01', 'S02'):
        f = dict(S01=(78, p01, c01, pp1), S02=(58, p02, c02, None))[w]
        if len(sys.argv) > 2: ids = [int(q) for q in sys.argv[2].split(',')]; run(w, *f, only=ids); sheet(w + '_t', ids, f't/{w}.jpg', int(sys.argv[3]))
        else: run(w, *f)
