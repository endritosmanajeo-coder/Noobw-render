# fin51.py out.mp4 [still n,n,n sheet.jpg] - pictures + rule, meter, numbers, photo + sound -> the finished Short (1080x1920)
import sys, json, os, subprocess, math, numpy as np, cv2, skia
P = '/home/claude/p51'; TL = json.load(open(P + '/build/timeline.json')); C, D, L, END = TL['cuts'], TL['dur'], TL['lines'], TL['end']; VJ = json.load(open(P + '/build/voices.json'))['lines']; N = int(round(END * 24)); W, H = 1080, 1920
TF = skia.Typeface.MakeFromFile('/root/.fonts/LuckiestGuy-Regular.ttf'); _f = {}
def font(z): return _f.setdefault(int(z), skia.Font(TF, int(z)))
def cl(x): return max(0., min(1., x))
def back(u, s=1.9): u = cl(u) - 1; return u * u * ((s + 1) * u + s) + 1
def ease(u): u = cl(u); return u * u * (3 - 2 * u)
def paint(col, stroke=0): p = skia.Paint(AntiAlias=True, Color=skia.Color(*col)); (p.setStyle(skia.Paint.kStroke_Style), p.setStrokeWidth(stroke), p.setStrokeJoin(skia.Paint.kRound_Join)) if stroke else None; return p
def word(c, s, x, y, z, col, rot=0., k=1., ink=.17, a=255):
    """centred word with a thick dark line around it and a small shadow"""
    f = font(z); w = f.measureText(s); c.save(); c.translate(x, y); c.rotate(rot); c.scale(k, k); q = z * ink; c.drawString(s, -w / 2 + z * .03, z * .36 + z * .055, f, paint((10, 6, 18, int(a * .55)), q)); c.drawString(s, -w / 2, z * .36, f, paint((16, 10, 26, a), q)); c.drawString(s, -w / 2, z * .36, f, paint((*col, a))); c.restore(); return w
WH, YE, PK, VI, GR = (255, 255, 255), (255, 214, 60), (255, 143, 196), (200, 160, 255), (190, 236, 190)
RB = [(255, 96, 84), (255, 170, 50), (255, 224, 70), (120, 220, 110), (110, 190, 255), (200, 150, 255)]
WHO = {'04': GR, '09': PK, '10': VI, '13': GR, '14': GR, '15': PK, 'mw': (255, 120, 170)}; Z = L['07']; PH = L['15'] + VJ['15']['len'] + .02
CAP = [('04', 0, 'HUH?', 130), ('09', 0, 'THERE.', 130), ('09', 1, "NOW YOU'RE CUTE.", 118), ('10', 0, 'WHERE IS', 128), ('10', 2, 'MY BABY?', 170), ('13', 0, 'MOM!', 210), ('13', 1, 'NOT IN FRONT OF', 108), ('13', 5, 'THE HUMAN!', 140), ('15', 0, 'EVERYBODY SMILE!', 116), ('14', 0, 'NEXT YEAR,', 116), ('14', 2, "I'M GONNA BE", 112), ('14', 5, 'SO SCARY.', 136)]
CAP = [(L[k] + VJ[k]['words'][i]['start'], k, s, z) for k, i, s, z in CAP]; CAP.append((C['s10'] - .42, 'mw', 'MWAAAH!', 230)); CAP.sort(key=lambda q: q[0]); CAP = [(t, min(CAP[j + 1][0] - .03 if j + 1 < len(CAP) else 99, (L[k] + VJ[k]['len'] + .22) if k in L else C['s10'] + .10, *[c for c in C.values() if c > max(t, 0) + .12 and k != 'mw'][:1] or [END]), k, s, z) for j, (t, k, s, z) in enumerate(CAP)]
NUMS = [(L[f'n{n}'], str(n), GR if n > 6 else YE if n > 1 else (255, 96, 84), 300 + 16 * (10 - n)) for n in range(10, 0, -1)]
w0 = lambda k, i: L[k] + VJ[k]['words'][i]['start']
M_ = [(Z - .18, 'MONSTER', 100, 0), (Z + .42, 'MONSTER', 0, 0), (C['s7'], 'MONSTER', 3, 1), (C['s7'] + .44, 'MONSTER', 100, 1), (C['s8'] + .14, 'HIS MOM', 9999, 1), (C['s10'], 'MONSTER', 1000, 1), (C['s12'], 'MONSTER ', 1, 0)]
def meter(c, t):
    if C['s6'] - 1e-3 <= t < C['s7'] - 1e-3: return                                    # his eyes need the place
    if t < M_[0][0]:
        word(c, 'MONSTERS ONLY COME OUT', 540, 200, 78, WH, 0, 1, .18); word(c, 'AT MIDNIGHT', 540, 306, 124, YE, 0, 1 + .02 * math.sin(t * 5), .17); return
    i = max(j for j, q in enumerate(M_) if q[0] <= t); t0, who, v, cu = M_[i]; pv = M_[i - 1][2] if i and M_[i - 1][1] == who else v; u = ease((t - t0) / .22); val = pv + (v - pv) * u; b = math.exp(-(t - t0) / .10) if i else 0.; sh = 5 * math.sin(t * 70) if val > 95 else 0; big = val > 100
    word(c, 'CUTE LEVEL' if cu else 'SCARY LEVEL', 540 + sh * .4, 196, 62, WH, 0, 1, .19); x0, x1, y0, y1 = 170, 910, 246, 322; full = min(1., val / 100.); col = (255, 120, 180) if cu else (255, 70, 60) if val > 80 else (255, 160, 50) if val > 40 else (120, 220, 110); R = lambda a, b_, q, w_: skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(a - w_ + sh, y0 - w_, b_ + w_ + sh, y1 + w_), q, q)
    c.save(); c.translate(540, 284); c.scale(1 + .05 * b, 1 + .10 * b); c.translate(-540, -284); c.drawRRect(R(x0, x1, 46, 9), paint((16, 10, 26))); c.drawRRect(R(x0, x1, 38, 0), paint((70, 58, 92)))
    if full > .015: c.save(); c.clipRRect(R(x0, x1, 38, 0), True); c.drawRect(skia.Rect.MakeLTRB(x0 + sh, y0, x0 + (x1 - x0) * full + sh, y1), paint(col)); c.drawRect(skia.Rect.MakeLTRB(x0 + sh, y0 + 6, x0 + (x1 - x0) * full + sh, y0 + 24), paint((255, 255, 255, 80))); c.restore()
    word(c, f'{who.strip()}: {int(round(val))}%', 540 + sh, 284, 60 if not big else 66, YE if big else WH, 0, 1 + .10 * b, .20); c.restore()
POPS = [(C['s7'] + .42, .40, 'POP!', 330, 620, 130, -10, YE), (C['s8'] + .12, .45, 'SLAM!', 262, 700, 140, -9, YE), (C['s3'] - .04, .42, 'BANG!', 800, 545, 128, 8, YE)]
def draw(img, t):
    a = np.ascontiguousarray(np.dstack([img, np.full(img.shape[:2], 255, np.uint8)])); s = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), a); c = s.getCanvas(); meter(c, t)
    for t0, d, w_, x, y, z, r, col in POPS:
        if t0 <= t < t0 + d: k = back((t - t0) / .10); word(c, w_, x, y, z, col, r, k * (1 - .5 * ease((t - t0 - d + .08) / .08)))
    for j, (t0, n_, col, z) in enumerate(NUMS):
        t1 = NUMS[j + 1][0] if j < 9 else Z - .16; t1 = min(t1, L['04'] - .02) if n_ == '6' else t1
        if t0 - .02 <= t < t1 - .02: q = back((t - t0 + .02) / .12, 2.6); f_ = cl((t - t1 + .12) / .10); word(c, {'10': 'TEN...', '9': 'NINE...'}.get(n_, n_), 540, 1625 if j < 2 else 1575 if n_ == '6' else 1480, 150 if j < 2 else z, col, 0 if j < 2 else -4 if j % 2 else 4, (.35 + .65 * q) * (1 - .25 * f_), .12)
    if Z + .12 <= t < C['s7']:
        for y, tx, z in ((1330, 'HAPPY', 250), (1550, 'NEW YEAR!', 210)):
            f = font(z); x = 540 - f.measureText(tx) / 2
            for i, ch in enumerate(tx): w = f.measureText(ch); q = back((t - Z - .12 - .035 * (i + (5 if z == 210 else 0))) / .14, 2.4); (word(c, ch, x + w / 2, y + 14 * math.sin(t * 9 + i * .8), z, RB[(i + (3 if z == 210 else 0)) % 6], 5 * math.sin(t * 7 + i), max(.01, q), .13) if q > .02 and ch != ' ' else None); x += w
    for t0, t1, k, w_, z in CAP:
        if t0 - .03 <= t < t1:
            f = font(z).measureText(w_); z = z * min(1, 880 / f); q = back((t - t0 + .03) / .10); sh = 7 * math.sin(t * 80) if k in ('10', 'mw') else 0; word(c, w_, 540 + sh, YC.get(k, 1392), z, WHO[k], 0, .70 + .30 * q)
    return a[:, :, :3]
YC = {'04': 1560, '13': 1470, 'mw': 1400, '14': 1650, '10': 1500}
HITS = [(L[f'n{n}'], .010 + .003 * (10 - n)) for n in range(1, 11)] + [(Z - .14, .05), (Z + .22, .05), (C['s8'] + .14, .06), (C['s10'] - .04, .06), (C['s3'], .03)]; yy, xx = np.mgrid[0:H, 0:W]; VIG = (1 - .16 * np.clip(((xx - 540) / 540) ** 2 * .6 + ((yy - 960) / 960) ** 2 * .5, 0, 1.3)); VIG = cv2.merge([(VIG * 255).astype(np.uint8)] * 3)
_ph = {}
def photo(n, src):
    """the picture of the camera: a paper photo that falls onto the screen"""
    t = n / 24.; n0 = int(math.ceil(PH * 24)); u = _ph.get('u')
    if u is None: im = cv2.imread(src or f'{P}/out/fr/g_{n0:04d}.jpg'); h, w = im.shape[:2]; y0, y1 = int(h * .235), int(h * .235) + int(w * 1.02); u = _ph['u'] = cv2.resize(im[y0:y1], (900, int(900 * 1.02)), interpolation=cv2.INTER_LANCZOS4)
    bg = np.zeros((H, W, 3), np.uint8); bg[:] = (92, 40, 38); rr = np.random.default_rng(3)
    for i in range(90): x, y = int(rr.integers(0, W)), int((rr.integers(0, H) + t * 130 * rr.uniform(.4, 1.2)) % H); cv2.ellipse(bg, (x, y), (int(rr.integers(7, 15)), int(rr.integers(4, 9))), float(rr.integers(0, 180)) + t * 200, 0, 360, tuple(int(q) for q in RB[i % 6][::-1]), -1, cv2.LINE_AA)
    pw, ph_ = 1000, 1290; card = np.full((ph_, pw, 3), 250, np.uint8); card[50:50 + u.shape[0], 50:950] = u; k = back((t - PH) / .16, 1.6); r = math.radians(-4 + 8 * (1 - k)); sc = 1.14 - .24 * k; c_, s_ = math.cos(r) * sc, math.sin(r) * sc; Mx = np.float32([[c_, -s_, 540 - c_ * pw / 2 + s_ * ph_ / 2], [s_, c_, 985 - s_ * pw / 2 - c_ * ph_ / 2]]); m = cv2.warpAffine(np.full((ph_, pw), 255, np.uint8), Mx, (W, H), flags=cv2.INTER_LINEAR); sd = cv2.GaussianBlur(cv2.warpAffine(np.full((ph_, pw), 255, np.uint8), Mx + np.float32([[0, 0, 16], [0, 0, 26]]), (W, H)), (0, 0), 16); bg = (bg * (1 - .5 * sd[:, :, None] / 255.)).astype(np.uint8); w_ = cv2.warpAffine(card, Mx, (W, H), flags=cv2.INTER_AREA); u2 = np.where(m[:, :, None] > 127, w_, bg); a = np.ascontiguousarray(np.dstack([cv2.cvtColor(u2, cv2.COLOR_BGR2RGB), np.full((H, W), 255, np.uint8)])); s = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), a); c = s.getCanvas(); c.save(); c.translate(540, 985); c.rotate(-4 + 8 * (1 - k)); c.scale(sc, sc)
    f = font(104); x = -f.measureText('HAPPY NEW YEAR') / 2; [(c.drawString(ch, x + f.measureText('HAPPY NEW YEAR'[:i]), 460, f, paint(RB[i % 6]))) for i, ch in enumerate('HAPPY NEW YEAR')]; f = font(150); c.drawString('2027', -f.measureText('2027') / 2, 600, f, paint((40, 30, 60))); c.restore(); fl = cl(1 - (t - PH) / .22); o = a[:, :, :3].astype(np.float32); return np.clip(o * (1 - fl) + 255 * fl, 0, 255).astype(np.uint8)
def picture(n, src=None):
    t = n / 24.; 
    if PH <= t + 1e-3 < C['s12'] - .001: return photo(n, src)
    im = cv2.imread(src or f'{P}/out/fr/g_{n:04d}.jpg'); u = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4); u = cv2.addWeighted(u, 1.32, cv2.GaussianBlur(u, (0, 0), 1.4), -.32, 0); z = 1 + sum(g * math.exp(-(t - t0) / .13) for t0, g in HITS if t >= t0) + (.95 * ease((t - C['s10'] + .27) / .26) ** 2 if C['s10'] - .27 < t < C['s10'] - 1e-3 else 0)
    if z > 1.002: u = cv2.warpAffine(u, np.float32([[z, 0, 540 * (1 - z)], [0, z, 900 * (1 - z)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    u = cv2.multiply(u, VIG, scale=1 / 255.); return draw(cv2.cvtColor(u, cv2.COLOR_BGR2RGB), t + .004)
if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[2] == 'still':
        O = [cv2.resize(picture(int(q.split(':')[0]), (q.split(':') + [None])[1])[:, :, ::-1], (288, 512), interpolation=cv2.INTER_AREA) for q in sys.argv[3].split(',')]; O += [np.zeros_like(O[0])] * (-len(O) % 8); cv2.imwrite(sys.argv[1], np.vstack([np.hstack(O[i:i + 8]) for i in range(0, len(O), 8)]), [1, 88]); sys.exit()
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-i', P + '/build/mix.wav', '-map', '0:v', '-map', '1:a', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-g', '48', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-movflags', '+faststart', '-shortest', sys.argv[1]], stdin=subprocess.PIPE)
    for n in range(N): p.stdin.write(np.ascontiguousarray(picture(n)).tobytes())
    p.stdin.close(); p.wait(); print('film', N, 'pictures', os.path.getsize(sys.argv[1]) // 10 ** 6, 'MB')
