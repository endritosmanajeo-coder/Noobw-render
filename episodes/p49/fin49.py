# fin49.py out.mp4 [still n,n,n sheet.jpg] - pictures + scary meter + subtitles + sound -> the finished Short (1080x1920)
import sys, json, os, subprocess, math, numpy as np, cv2, skia
P = '/home/claude/p49'; TL = json.load(open(P + '/build/timeline.json')); C, D, L, END = TL['cuts'], TL['dur'], TL['lines'], TL['end']; VJ = json.load(open(P + '/build/voices.json'))['lines']; N = int(round(END * 24)); W, H = 1080, 1920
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
WHO = {'01': GR, '02': WH, '03': GR, '04': WH, '05': GR, '06': PK, '07': PK, '08': GR, '09': VI, '10': GR, '11': VI, '12': GR, '13': VI, '14': PK, '15': GR}
# what is on the screen together: (line, first word, text, size)
WHO['20'] = WHO['22'] = GR
CAP = [('20', 0, 'RAAAAAH!', 210), ('01', 0, 'WAIT.', 150), ('01', 1, 'DID YOU GET', 120), ('01', 4, 'HAIR?', 190), ('02', 0, 'YEAH...', 130), ('02', 1, 'YOU LIKE IT?', 124), ('03', 0, "IT'S REALLY", 118), ('03', 2, 'NICE.', 150), ('04', 0, 'OH, THANKS!', 134), ('05', 0, 'ANYWAY...', 130), ('22', 0, 'RAAAAAH!', 230), ('06', 0, 'MM-HM.', 124), ('06', 1, 'YEAH.', 130), ('06', 2, "HE'S DOING", 118), ('06', 4, 'IT AGAIN.', 126), ('07', 0, "IT'S FOR", 126), ('07', 2, 'YOU.', 170), ('08', 0, '...HELLO?', 122), ('09', 0, 'TURN.', 150), ('09', 1, 'AROUND.', 176), ('10', 0, 'MOM?!', 230), ('11', 0, 'HOME.', 190), ('11', 1, 'NOW!', 260), ('12', 0, 'OW! OW! OW!', 150), ('13', 0, 'LOVE THE', 124), ('13', 2, 'HAIR,', 170), ('13', 3, 'SWEETIE!', 160), ('14', 0, 'GO TO SLEEP.', 122), ('15', 0, '...IS SHE', 100), ('15', 2, 'GONE?', 116)]
CAP = [(L[k] + VJ[k]['words'][i]['start'] - (1. if k == '20' else 0), k, s, z) for k, i, s, z in CAP]; CAP = [(t, min(CAP[j + 1][0] - .03 if j + 1 < len(CAP) else 99, L[k] + VJ[k]['len'] + (.22 if k != '20' else -.45), *[c for c in C.values() if c > max(t, 0) + .12][:1] or [END]), k, s, z) for j, (t, k, s, z) in enumerate(CAP)]
w0 = lambda k, i: L[k] + VJ[k]['words'][i]['start']; ta, tn, r2 = w0('09', 1), w0('11', 1), L['22']
# the meter: (time, whose, percent, colour of the name)
M_ = [(0, 'MONSTER', 100), (w0('01', 1), 'MONSTER', 61), (w0('01', 4), 'MONSTER', 38), (w0('02', 1), 'MONSTER', 30), (w0('03', 0), 'MONSTER', 12), (w0('04', 1), 'MONSTER', 4), (r2, 'MONSTER', 100), (C['s5'] + .25, 'MONSTER', 93), (w0('06', 3), 'MONSTER', 71), (w0('07', 2), 'MONSTER', 45), (L['08'], 'MONSTER', 9), (ta + .55, 'MONSTER', 1), (C['s9'], 'MONSTER', 0), (C['s10'], 'HIS MOM', 9999), (C['s11'], 'MONSTER', 0), (C['s12'] + .1, 'HIS MOM', 0), (C['s14'] + .35, 'MONSTER', 1), (END - .42, 'MONSTER', 47), (END - .20, 'MONSTER', 99)]
def meter(c, t):
    i = max(j for j, q in enumerate(M_) if q[0] <= t); t0, who, v = M_[i]; pv = M_[i - 1][2] if i and M_[i - 1][1] == who else v; u = ease((t - t0) / .22); val = pv + (v - pv) * u; b = math.exp(-(t - t0) / .10) if i else 0.; sh = 5 * math.sin(t * 70) if val > 95 else 0; big = val > 100
    word(c, 'SCARY LEVEL', 540 + sh * .4, 196, 62, WH, 0, 1, .19); x0, x1, y0, y1 = 170, 910, 246, 322; full = min(1., val / 100.); col = (255, 70, 60) if val > 80 else (255, 160, 50) if val > 40 else (120, 220, 110); R = lambda a, b_, q, w_: skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(a - w_ + sh, y0 - w_, b_ + w_ + sh, y1 + w_), q, q)
    c.save(); c.translate(540, 284); c.scale(1 + .05 * b, 1 + .10 * b); c.translate(-540, -284); c.drawRRect(R(x0, x1, 46, 9), paint((16, 10, 26))); c.drawRRect(R(x0, x1, 38, 0), paint((70, 58, 92)))
    if full > .015: c.save(); c.clipRRect(R(x0, x1, 38, 0), True); c.drawRect(skia.Rect.MakeLTRB(x0 + sh, y0, x0 + (x1 - x0) * full + sh, y1), paint(col)); c.drawRect(skia.Rect.MakeLTRB(x0 + sh, y0 + 6, x0 + (x1 - x0) * full + sh, y0 + 24), paint((255, 255, 255, 80))); c.restore()
    word(c, f'{who}: {int(round(val))}%', 540 + sh, 284, 60 if not big else 66, YE if big else WH, 0, 1 + .10 * b, .20); c.restore()
POPS = [(w0('01', 4) + .02, .42, 'BOING!', 700, 640, 120, -12, YE), (tn - .06, .50, 'SLAM!', 262, 640, 150, -9, YE), (C['s11'] + .04, .50, 'YOINK!', 300, 700, 170, -10, YE), (C['s9'] + .33, .40, 'CLONK', 760, 1180, 90, 14, WH)]
def draw(img, t):
    a = np.ascontiguousarray(np.dstack([img, np.full(img.shape[:2], 255, np.uint8)])); s = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), a); c = s.getCanvas(); meter(c, t)
    for t0, d, w_, x, y, z, r, col in POPS:
        if t0 <= t < t0 + d: k = back((t - t0) / .10); word(c, w_, x, y, z, col, r, k * (1 - .5 * ease((t - t0 - d + .08) / .08)))
    for t0, t1, k, w_, z in CAP:
        if t0 - .03 <= t < t1:
            f = font(z).measureText(w_); z = z * min(1, 880 / f); q = back((t - t0 + .03) / .10); sh = 7 * math.sin(t * 80) if k in ('10', '11', '20', '22') else 0; word(c, w_, 540 + sh, YC.get(k, 1392), z, WHO[k], -2 if k in ('10', '11') else 0, .70 + .30 * q)
    return a[:, :, :3]
YC = {'20': 1545, '10': 1560, '08': 1560, '22': 1500, '01': 1490, '02': 1535}
HITS = [(0.02, .05), (r2, .06), (ta - .04, .05), (tn - .04, .07), (C['s9'], .04)]; yy, xx = np.mgrid[0:H, 0:W]; VIG = (1 - .16 * np.clip(((xx - 540) / 540) ** 2 * .6 + ((yy - 960) / 960) ** 2 * .5, 0, 1.3)); VIG = cv2.merge([(VIG * 255).astype(np.uint8)] * 3)
def clean(im, n):
    """a small black cross on Mom's sleeve (a slip of the ink line): painted over"""
    if not 226 <= n <= 292: return im
    x1, y0, y1 = 150, 1010, 1170; r = im[y0:y1, :x1]; m = (r.max(2) < 78).astype(np.uint8); k, lb, st_, _ = cv2.connectedComponentsWithStats(m, connectivity=8); q = np.zeros_like(m)
    for i in range(1, k):
        x, y, w, h, a = st_[i]
        if a > 12 and x + w < 100 and y > 2 and y + h < y1 - y0 - 2 and x < 90: q[lb == i] = 255
    if q.any(): q = cv2.dilate(q, np.ones((7, 7), np.uint8)); im = im.copy(); im[y0:y1, :x1] = cv2.inpaint(r, q, 5, cv2.INPAINT_TELEA)
    return im
SHAKE = json.load(open(P + '/build/shake.json')) if os.path.exists(P + '/build/shake.json') else {}; KEEP = .36; ZOOM = {}
for _a, _z in (('s8', 1.045), ('s9', 1.085), ('s10', 1.075), ('s11', 1.03)): ZOOM[_a] = _z
def calm(im, n):
    """takes most of the camera shake out again (the shake was a pure turn of the camera, so this is exact)"""
    q = SHAKE.get(str(n))
    if not q: return im
    sh, lens, a, b, c = q; h, w = im.shape[:2]; f = lens / 36 * h; shot = max((k for k in ZOOM if C[k] <= n / 24 + 1e-3), key=lambda k: C[k]); Z = ZOOM[shot]
    def R(k): x, y, z = sh * k * a, sh * k * b, sh * k * .5 * c; X = np.array([[1, 0, 0], [0, math.cos(x), -math.sin(x)], [0, math.sin(x), math.cos(x)]]); Y = np.array([[math.cos(y), 0, math.sin(y)], [0, 1, 0], [-math.sin(y), 0, math.cos(y)]]); Q = np.array([[math.cos(z), -math.sin(z), 0], [math.sin(z), math.cos(z), 0], [0, 0, 1]]); return X @ Y @ Q
    K = np.array([[f, 0, -w / 2], [0, -f, -h / 2], [0, 0, -1.]]); H_ = K @ (R(KEEP).T @ R(1.)) @ np.linalg.inv(K); ZM = np.array([[Z, 0, w / 2 * (1 - Z)], [0, Z, h / 2 * (1 - Z)], [0, 0, 1]]); return cv2.warpPerspective(im, ZM @ H_, (w, h), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)
def picture(n, src=None):
    t = n / 24.; im = calm(clean(cv2.imread(src or f'{P}/out/fr/g_{n:04d}.jpg'), n), n); u = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4); u = cv2.addWeighted(u, 1.32, cv2.GaussianBlur(u, (0, 0), 1.4), -.32, 0); z = 1 + sum(g * math.exp(-(t - t0) / .13) for t0, g in HITS if t >= t0)
    if z > 1.002: u = cv2.warpAffine(u, np.float32([[z, 0, 540 * (1 - z)], [0, z, 900 * (1 - z)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    u = cv2.multiply(u, VIG, scale=1 / 255.); return draw(cv2.cvtColor(u, cv2.COLOR_BGR2RGB), t + .004)
if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[2] == 'still':
        O = [cv2.resize(picture(int(n))[:, :, ::-1], (360, 640), interpolation=cv2.INTER_AREA) for n in sys.argv[3].split(',')]; O += [np.zeros_like(O[0])] * (-len(O) % 5); cv2.imwrite(sys.argv[1], np.vstack([np.hstack(O[i:i + 5]) for i in range(0, len(O), 5)]), [1, 88]); sys.exit()
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-i', P + '/build/mix.wav', '-map', '0:v', '-map', '1:a', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-g', '48', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-movflags', '+faststart', '-shortest', sys.argv[1]], stdin=subprocess.PIPE)
    for n in range(N): p.stdin.write(np.ascontiguousarray(picture(n)).tobytes())
    p.stdin.close(); p.wait(); print('film', N, 'pictures', os.path.getsize(sys.argv[1]) // 10 ** 6, 'MB')
