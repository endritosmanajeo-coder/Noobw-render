from thor import *
S, cam = start(spp=4, over=OV); T = Thor(); hh, ww = S.render.resolution_y, S.render.resolution_x; PT = dict(rim='#86e4ff', shade='#3a3f9a', dark='#10133a')
def flash(im, a, col='#eaf6ff'): return im * (1 - a) + rgb(col) * a
def negative(im): g = im.mean(-1, keepdims=True); g = np.clip((1 - g) * 1.5 - .25, 0, 1); return g * rgb('#dff0ff') + (1 - g) * rgb('#05060f')
def proj(p, w=None, h=None):
    """3D point -> pixel of the picture"""
    from bpy_extras.object_utils import world_to_camera_view as wv
    bpy.context.view_layer.update(); q = wv(bpy.context.scene, cam, Vector(p)); return np.array([q.x * (w or ww), (1 - q.y) * (h or hh)]), q.z
LOW = {**arm('R', (-.55, .35, -.75), (-.35, -.55, -.65), (-.2, -.7, -.6)), **arm('L', (.75, .1, -.8), (.45, -.65, -.45), (.4, -.8, -.4)), **leg('L', (.42, -.45, -1), (.10, .45, -1)), **leg('R', (-.47, -.15, -1), (-.15, .50, -1)), 'tw': -14, 'nod': 16, 'bend': 14, 'z': -.9}
UP = {**arm('R', (-.70, .05, .85), (.12, -.02, 1), (.15, .05, 1)), **arm('L', (.82, -.15, -.62), (.55, -.62, .10), (.35, -.9, .2)), **leg('L', (.40, -.35, -1), (.12, .25, -1)), **leg('R', (-.45, .25, -1), (-.2, .30, -1)), 'tw': -10, 'nod': 24, 'bend': -4, 'z': 0}
def setpose(K, t, wind, gust, **k):
    K = dict(K); tw, nod, bd, z = [float(K.pop(q)) for q in ('tw', 'nod', 'bend', 'z')]; rt = {'spine04': (bd * .3, 0, tw * .25), 'spine03': (bd * .35, 0, tw * .35), 'spine02': (bd * .35, 0, tw * .4), 'neck01': (nod * .3, 0, -tw * .35), 'head': (nod * .7, 0, -tw * .45)}; rt.update(k.pop('rot', {})); return T.pose(K, t, wind=wind, gust=gust, rot=rt, move=(0, 0, z), **k)
SKY = {}
def sky(cx, cy, seed, tone=0.0, t=0.0):
    k = (cx, cy, seed, tone)
    if k not in SKY: SKY[k] = rays(grad(hh, ww, '#0a1038', '#2c78da', 1.2), cx, cy, '#3b8af0', 24, seed, amt=.5)
    im = SKY[k]; im = cumulus(im, .70, ('#101c4e', '#1b3585', '#2f5fc0'), 3, (120, 260), 12, t, 90); return cumulus(im, .83, ('#0a1236', '#14235f', '#24479c'), 8, (110, 240), 14, t, -140)
def a05(i, t):
    """he lifts the hammer, the lightning comes down on it"""
    u = back((t - .02) / .34, 2.2); K = {k: np.asarray(LOW[k], float) * (1 - u) + np.asarray(UP[k], float) * u for k in UP}; K['tw'] += 3 * math.sin(t * 3); K['nod'] -= 2 * math.sin(t * 2.2); setpose(K, t, (.9, .5, .25), .30 + .9 * max(0, 1 - abs(t - .40) / .25), curl=(70, 88), thumb=(40, 60))
    look(cam, (2.4 - .5 * t, -19.5 + .6 * t, -3.2), (.15, 0, 5.2), 32.5, roll=-2 + 1.5 * t); hit = t > .33; sun('key', (-.75, -.65, .28) if not hit or int(t * 24) % 10 > 1 else (-.2, -.5, .9)); sun('rim', (.85, .45, .15)); sun('fill', (.5, -1, -.3)); P = shoot(S); hp, _ = proj(T.ham.data.vertices[0].co); hd = T.grip('R'); hp, _ = proj((hd @ np.array((0, 0, 4.6, 1)))[:3]); bg = sky(.27, .20, 5, t=t); sd = i // 2
    if hit: bg = bolt(bg, (hp[0] + 420 * math.sin(sd * 1.9), -60), hp, 30 + sd, 34 if t < .6 else 20, amt=1 if t < .6 or sd % 3 else .25)
    im = ink(P, bg, i, {**PT, **(dict(light='#ffffff') if hit else {})})
    if hit:
        rs = np.random.RandomState(sd)
        for q in range(3): a = rs.uniform(0, 6.28); im = bolt(im, hp + 60 * np.array((math.cos(a), math.sin(a))), hp + rs.uniform(240, 420) * np.array((math.cos(a), math.sin(a))), sd * 7 + q, 9, branch=1, jag=.26)
    if .33 < t < .37: im = negative(im)
    elif .37 <= t < .50: im = flash(im, .55 * (1 - (t - .37) / .13))
    if 1.20 < t < 1.25: im = flash(im, .4)
    return im
def c05(t): k = max(0, 1 - max(0, t - .33) / .35) * (t > .33); return dict(zoom=1.0 + .05 * t, dx=.016 * k * math.sin(t * 90), dy=.020 * k * math.cos(t * 77) - .01, rot=.5 * k * math.sin(t * 60))
# ------------------------------------------------ the throw
WIND = {**arm('R', (-.70, .75, .30), (-.05, .55, 1), (0, .5, 1)), **arm('L', (.35, -1, .05), (.05, -1, .10), (0, -1, .1)), **leg('L', (.30, -.85, -1), (.05, -.05, -1)), **leg('R', (-.40, .45, -1), (-.15, .75, -1)), 'tw': 38, 'nod': 6, 'bend': -10, 'z': -.6}
THR = {**arm('R', (-.10, -1, .28), (.10, -1, .02), (.1, -1, -.1)), **arm('L', (.85, .55, -.35), (.55, .65, -.6), (.5, .6, -.6)), **leg('L', (.32, -.80, -1), (.05, .55, -1)), **leg('R', (-.40, .75, -1), (-.15, .95, -1)), 'tw': -34, 'nod': -8, 'bend': 18, 'z': -.9}
REL = .42
def burst(im, cx, cy, r, cols, n=22, seed=0, ink_='#0a0a18', lw=9):
    h, w = im.shape[:2]; rs = np.random.RandomState(seed); a = np.sort(np.linspace(0, 2 * math.pi, n * 2, endpoint=False) + rs.uniform(-.07, .07, n * 2)); q = np.where(np.arange(n * 2) % 2, rs.uniform(.52, .62, n * 2), rs.uniform(.88, 1.25, n * 2)); out = im
    for j, (k, c) in enumerate(cols):
        m = np.zeros((h, w), np.uint8); p = np.stack([cx + np.cos(a + .05 * j) * q * r * k, cy + np.sin(a + .05 * j) * q * r * k], 1); cv2.fillPoly(m, [(p * 8).astype(np.int32)], 255, cv2.LINE_AA, 3)
        if j == 0: e = cv2.dilate(m, np.ones((lw, lw), np.uint8)).astype(np.float32)[..., None] / 255; out = out * (1 - e) + rgb(ink_) * e
        f = m.astype(np.float32)[..., None] / 255; out = out * (1 - f) + rgb(c) * f
    return out
_mt = {}
def mountain(t):
    """the hammer hits a mountain (like on the real page of 1940)"""
    h, w = hh, ww
    if 'bg' not in _mt:
        im = rays(grad(h, w, '#0a1038', '#3a86e0', 1.1), .5, .40, '#2f6fd0', 20, 9, amt=.5); im = cumulus(im, .60, ('#14235f', '#1f3f95', '#3a6fd0'), 5, (130, 240), 10); rs = np.random.RandomState(4)
        def poly(P, c, lw=7): nonlocal im; m = np.zeros((h, w), np.uint8); q = (np.array(P) * (w, h) * 8).astype(np.int32); cv2.fillPoly(m, [q], 255, cv2.LINE_AA, 3); f = m.astype(np.float32)[..., None] / 255; im = im * (1 - f) + rgb(c) * f; e = np.zeros((h, w), np.uint8); cv2.polylines(e, [q], True, 255, lw, cv2.LINE_AA, 3); f = e.astype(np.float32)[..., None] / 255; im = im * (1 - f) + rgb('#0a0a18') * f
        poly([(-.1, .92), (.12, .66), (.30, .80), (.45, 1.1), (-.1, 1.1)], '#22305f'); poly([(1.1, .90), (.88, .62), (.70, .82), (.6, 1.1), (1.1, 1.1)], '#22305f'); poly([(-.05, 1.1), (.22, .78), (.36, .60), (.50, .37), (.62, .56), (.80, .76), (1.05, 1.1)], '#5a4668'); poly([(.50, .37), (.62, .56), (.80, .76), (1.05, 1.1), (.60, 1.1), (.54, .80), (.58, .62)], '#2c2147')
        poly([(.50, .37), (.42, .50), (.46, .53), (.48, .49), (.52, .57), (.55, .51), (.60, .55), (.62, .56)], '#dfe9ff')
        for _ in range(26): x = rs.uniform(.15, .55); y = .95 - rs.uniform(0, .28) * (1 - abs(x - .45) * 1.5); cv2.line(im, (int(x * w), int(y * h)), (int((x + .03) * w), int((y + rs.uniform(.03, .08)) * h)), (.04, .04, .09), int(rs.uniform(3, 8)), cv2.LINE_AA)
        _mt['bg'] = im
    im = _mt['bg'].copy(); q = t / .12
    if t < .12: p0, p1 = np.array((1.05 * w, .02 * h)), np.array((.505 * w, .375 * h)); e = p0 + (p1 - p0) * q; s_ = p0 + (p1 - p0) * max(0, q - .5); im = bolt(im, s_, e, 3, 60, '#ffffff', '#6fd0ff', 0, jag=.01); return im
    u = t - .12
    if u < .05: return negative(im)
    im = burst(im, .50 * w, .40 * h, (.30 + .75 * eout(u / .40, 2)) * w, [(1.25, '#e0332a'), (1.0, '#ff8a1f'), (.76, '#ffd23a'), (.48, '#fffbe6')], 20, int(u * 12)); rs = np.random.RandomState(6)
    for j in range(34):
        a = rs.uniform(0, 6.28); v = rs.uniform(.5, 1.7); r = v * u * 1.25; x, y = .5 * w + math.cos(a) * r * w, .42 * h + (math.sin(a) * r - .25 * u + 1.2 * u * u) * w; z = rs.uniform(16, 64) * (1 + 1.6 * u * v) * w / 1080; k = 6; b = np.sort(rs.uniform(0, 6.28, k)) + u * rs.uniform(-8, 8); P = np.stack([x + np.cos(b) * z * rs.uniform(.6, 1.2, k), y + np.sin(b) * z * rs.uniform(.6, 1.2, k)], 1).astype(np.int32); cv2.fillConvexPoly(im, cv2.convexHull(P), tuple(float(v_) for v_ in rgb('#4a3a5c')), cv2.LINE_AA); cv2.polylines(im, [cv2.convexHull(P)], True, (.03, .03, .08), max(2, int(6 * w / 1080)), cv2.LINE_AA)
    return im
CATCH = {**arm('R', (-.80, -.62, .28), (-.70, -.62, .42), (-.65, -.55, .55)), **arm('L', (.80, .1, -.8), (.45, -.55, -.6), (.4, -.7, -.5)), **leg('L', (.40, -.35, -1), (.12, .25, -1)), **leg('R', (-.45, .25, -1), (-.2, .30, -1)), 'tw': 6, 'nod': 8, 'bend': -2, 'z': 0}
B1, B2, HIT = .75, 1.36, 1.84
def b05(i, t):
    if t < B1:
        u = back(t / .22, 1.2) if t < .26 else 1.0; e = np.clip((t - .27) / (REL - .27), 0, 1) ** 1.7; K = {k: np.asarray(UP[k], float) * (1 - u) + np.asarray(WIND[k], float) * u for k in WIND}; K = {k: K[k] * (1 - e) + np.asarray(THR[k], float) * e for k in K}; fl = t > REL
        setpose(K, t, (.5, .9, .2) if t < .3 else (.1, .3, 1.0), .5 + .9 * e, curl=(30 + 40 * e, 88 if not fl else 25), thumb=(30, 60 if not fl else 10), hamM=False if fl else None); look(cam, (1.6, -21, 1.2), (-.3, 0, 4.2), 33, roll=4 * e - 2)
        sun('key', (-.75, -.62, .30)); sun('rim', (.85, .45, .15)); sun('fill', (.5, -1, -.3))
        if fl:
            G = T.grip('R'); q = (t - REL) / (B1 - REL); p0 = G[:3, 3]; c = np.array(cam.location); p = p0 + (c + np.array((-.4, 1.2, -.9)) - p0) * q ** 1.25; R = turn((1, .15, 0), -t * 900) @ turn((0, 0, 1), 25); T.ham.hide_render = False; move(T.ham, (s_hV()) @ R.T + p)
        P = shoot(S); bg = sky(.30, .28, 5, t=t); bg = speed(bg, .5, .42, i, 60, '#dff1ff', .8 * max(e, .0) if t > .27 else 0, .32) if t > .27 else bg; im = ink(P, bg, i, PT); return im
    if t < B2: return mountain(t - B1)
    k = t - B2; hit = t >= HIT; u = np.clip((t - HIT) / .08, 0, 1) * (t >= HIT); rec = math.exp(-max(0, t - HIT) * 9) * math.sin(max(0, t - HIT) * 34) if hit else 0; K = dict(CATCH); K['tw'] = 6 + 9 * rec; K = {**K, **arm('R', np.array((-.80, -.62, .28)) + np.array((.25, .30, -.05)) * rec, np.array((-.70, -.62, .42)) + np.array((.30, .30, .1)) * rec, (-.65, -.55, .55))}
    setpose(K, t, rot={'neck01': (4, 0, -26), 'head': (6, 0, -34)}, wind=(.8, .6, .2) if not hit else (.9, 1.0, .5), gust=.35 if not hit else .5 + 1.4 * math.exp(-(t - HIT) * 5), curl=(70, 12 + 76 * u), thumb=(40, 8 + 52 * u), hamM=False); hd = np.mean([T.B.J[f'finger{q}-1.R'][0] for q in (2, 3, 4, 5)], 0); G = T.grip('R')
    c = hd + np.array((3.4, -13.0, -2.6)); look(cam, c + np.array((0, 0, .3 * k)), hd + np.array((2.7, 0, .25)), 31, roll=3); T.ham.hide_render = False
    if hit: move(T.ham, T.hV @ G[:3, :3].T + G[:3, 3])
    else: q = (t - B2) / (HIT - B2); p = G[:3, 3] + np.array((-26, 34, 16)) * (1 - q) ** 1.1; R = G[:3, :3] @ turn((1, 0, 0), (1 - q) * 1150); move(T.ham, T.hV @ R.T + p)
    sun('key', (-.62, -.72, .32) if not hit else (-.75, -.30, .55)); sun('rim', (.8, .55, .2)); sun('fill', (.5, -1, -.3)); P = shoot(S); pp, _ = proj(G[:3, 3] + G[:3, 2] * 3); bg = sky(.22, .34, 11, t=t); sd = i // 2
    if hit: bg = speed(bg, pp[0] / ww, pp[1] / hh, i, 80, '#e9f6ff', .95, .20); bg = bolt(bg, (pp[0] + 300, -40), pp, 50 + sd, 30)
    im = ink(P, bg, i, PT)
    if hit:
        rs = np.random.RandomState(sd + 90)
        for q in range(4): a = rs.uniform(0, 6.28); im = bolt(im, pp + 90 * np.array((math.cos(a), math.sin(a))), pp + rs.uniform(300, 620) * np.array((math.cos(a), math.sin(a))), sd * 5 + q, 13, branch=2, jag=.24)
        if t < HIT + .045: im = negative(im)
        elif t < HIT + .16: im = flash(im, .5 * (1 - (t - HIT - .045) / .115))
    return im
def s_hV(): return T.hV
def cb05(t):
    if t < B1: return dict(zoom=1.0 + .06 * t)
    if t < B2: u = t - B1 - .12; k = math.exp(-max(0, u) * 5) * (u > 0); return dict(zoom=1.02 + .10 * eout(max(0, u) / .5) , dx=.03 * k * math.sin(t * 95), dy=.03 * k * math.cos(t * 83), rot=1.2 * k * math.sin(t * 70))
    k = math.exp(-max(0, t - HIT) * 6) * (t >= HIT); return dict(zoom=1.0 + .05 * (t - B2) + .07 * k, dx=.026 * k * math.sin(t * 95), dy=.026 * k * math.cos(t * 83), rot=1.0 * k * math.sin(t * 70))
if __name__ == '__main__':
    w = sys.argv[1]
    if w == 'test': run('S05a', 50, a05, c05, only=[14]); run('S05b', 64, b05, cb05, only=[40, 52]); sheet('S05b_t', [40, 52], 't/s05b.jpg', 700)
    if w in ('a', 'all'): run('S05a', 50, a05, c05)
    if w in ('b', 'all'): run('S05b', 64, b05, cb05)
