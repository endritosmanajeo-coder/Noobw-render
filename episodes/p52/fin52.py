# fin52.py out.mp4 [still n,n,n sheet.jpg] - pictures + title, meter, words + sound -> the finished Short (1080x1920)
import sys, json, os, subprocess, math, numpy as np, cv2, skia
P = '/home/claude/p52'; TL = json.load(open(P + '/build/timeline.json')); C, D, L, END = TL['cuts'], TL['dur'], TL['lines'], TL['end']; VJ = json.load(open(P + '/build/voices.json'))['lines']; N = int(round(END * 24)); W, H = 1080, 1920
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
TMc, MMc, KID, MOMc = (190, 236, 190), (208, 170, 255), (255, 214, 60), (255, 143, 196)
SH2 = C['s2'] + .60; SH9 = L['08'] + VJ['08']['len'] + .14; w0 = lambda k, i: L[k] + VJ[k]['words'][i]['start']; HP = w0('03', 1)
#        start            end (0 = next one / end of the line)  text  size  x  y  colour  shake
CAP = [(L['01'] - .06, C['s0'] + .84, 'MOM!!!', 250, 540, 1605, TMc, 9), (w0('01', 1), 0, "THERE'S A HUMAN", 104, 540, 1085, TMc, 0), (w0('01', 4), C['s1'], 'UNDER MY BED!', 122, 540, 1085, TMc, 0),
       (L['02'], C['s2'], 'AGAIN?', 132, 318, 1560, MMc, 0), (SH2, SH2 + .56, 'SHHH!', 118, 760, 1420, KID, 0),
       (L['03'], HP - .10, 'SWEETIE...', 126, 560, 1420, MMc, 0), (HP, C['s4'], "HUMANS AREN'T REAL.", 96, 540, 412, MMc, 0),
       (L['04'], w0('04', 3) - .06, "HUMANS AREN'T REAL.", 80, 540, 1075, TMc, 0), (w0('04', 3), C['s5'], "HUMANS AREN'T REAL...", 80, 540, 1075, TMc, 0),
       (L['05'] - .03, C['s6'], 'BOO!', 270, 540, 1500, KID, 6), (L['09'], C['s6'] + .74, 'AAAAAAH!', 170, 540, 1500, TMc, 13),
       (L['06'], w0('06', 1) - .02, 'OH!', 150, 540, 1640, MMc, 0), (w0('06', 1), C['s8'], 'HI, SWEETIE!', 132, 540, 1640, MMc, 0),
       (L['07'], w0('07', 2) - .02, 'YOU CAN', 118, 540, 1520, TMc, 0), (w0('07', 2), C['s9'], 'SEE HIM?!', 170, 540, 1520, TMc, 0),
       (L['08'], L['08'] + .62, 'HELLO.', 118, 560, 1500, MOMc, 0), (w0('08', 1), w0('08', 4) - .02, 'HAVE YOU SEEN', 104, 560, 1500, MOMc, 0), (w0('08', 4), SH9 - .04, 'MY SON?', 136, 560, 1500, MOMc, 0), (SH9, SH9 + .56, 'SHHH!!', 130, 800, 1240, KID, 8)]
CAP = [(t0, t1 or CAP[i + 1][0] - .02, *q) for i, (t0, t1, *q) in enumerate(CAP)]
# time, who, value
M_ = [(C['s1'], 'HUMAN', 9), (C['s2'], 'HUMAN', 35), (C['s3'], 'HUMAN', 35), (HP + .02, 'HUMAN', 0), (C['s4'], 'HUMAN', 0), (C['s4'] + .55, 'HUMAN', 48), (C['s4'] + 1.5, 'HUMAN', 72), (C['s5'], 'HUMAN', 72), (L['05'] - .03, 'HUMAN', 100), (C['s6'] + .88, 'HUMAN', 1000), (C['s9'], 'HUMAN', 1000), (C['s9'] + .34, "HUMAN'S MOM", 9999)]
def meter(c, t):
    if t < M_[0][0]:
        k = 1 + .02 * math.sin(t * 5); word(c, 'WHEN THE MONSTER HAS', 540, 196, 80, WH, 0, 1, .18); word(c, 'A HUMAN UNDER HIS BED', 540, 296, 94, YE, 0, k, .17); return
    i = max(j for j, q in enumerate(M_) if q[0] <= t); t0, who, v = M_[i]; pv = M_[i - 1][2] if i and M_[i - 1][1] == who else v; slow = .85 if t0 in (C['s4'] + .55, C['s4'] + 1.5) else .22; u = ease((t - t0) / slow); val = pv + (v - pv) * u; b = math.exp(-(t - t0) / .10) if pv != v or who != M_[i - 1][1] else 0.; b = 0. if slow > .5 or not i else b; big = val > 100; sh = (4 if big else 5) * math.sin(t * 70) * (1 if val > 95 and t - t0 < .6 else 0)
    word(c, 'SCARY LEVEL', 540 + sh * .4, 196, 62, WH, 0, 1, .19); x0, x1, y0, y1 = 170, 910, 246, 322; full = min(1., val / 100.); col = (255, 70, 60) if val > 80 else (255, 160, 50) if val > 40 else (120, 220, 110); R = lambda a, b_, q, w_: skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(a - w_ + sh, y0 - w_, b_ + w_ + sh, y1 + w_), q, q)
    c.save(); c.translate(540, 284); c.scale(1 + .05 * b, 1 + .10 * b); c.translate(-540, -284); c.drawRRect(R(x0, x1, 46, 9), paint((16, 10, 26))); c.drawRRect(R(x0, x1, 38, 0), paint((70, 58, 92)))
    if full > .015: c.save(); c.clipRRect(R(x0, x1, 38, 0), True); c.drawRect(skia.Rect.MakeLTRB(x0 + sh, y0, x0 + (x1 - x0) * full + sh, y1), paint(col)); c.drawRect(skia.Rect.MakeLTRB(x0 + sh, y0 + 6, x0 + (x1 - x0) * full + sh, y0 + 24), paint((255, 255, 255, 80))); c.restore()
    word(c, f'{who}: {int(round(val))}%', 540 + sh, 284, 66 if big else 60, YE if big else WH, 0, 1 + .10 * b, .20); c.restore()
POPS = [(C['s1'] + .13, .42, 'BAM!', 800, 560, 140, 9, YE), (C['s6'] + .86, .48, 'BONK!', 690, 520, 150, -8, YE), (C['s6'] + 1.46, .30, 'PLOP', 760, 1010, 96, 8, WH)]
def draw(img, t):
    a = np.ascontiguousarray(np.dstack([img, np.full(img.shape[:2], 255, np.uint8)])); s = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), a); c = s.getCanvas(); meter(c, t)
    for t0, d, w_, x, y, z, r, col in POPS:
        if t0 <= t < t0 + d: k = back((t - t0) / .10); word(c, w_, x, y, z, col, r, k * (1 - .5 * ease((t - t0 - d + .08) / .08)))
    for t0, t1, w_, z, x, y, col, shk in CAP:
        if t0 - .03 <= t < t1:
            f = font(z).measureText(w_); z = z * min(1, 900 / f); q = back((t - t0 + .03) / .10); q = 1. if t0 <= 0 else q; word(c, w_, x + shk * math.sin(t * 80), y, z, col, 0, .70 + .30 * q)
    return a[:, :, :3]
HITS = [(0., .03), (C['s1'] + .16, .045), (HP - .08, .02), (L['05'], .05), (C['s6'] + .88, .06), (C['s7'] + .10, .03)]; yy, xx = np.mgrid[0:H, 0:W]; VIG = (1 - .16 * np.clip(((xx - 540) / 540) ** 2 * .6 + ((yy - 960) / 960) ** 2 * .5, 0, 1.3)); VIG = cv2.merge([(VIG * 255).astype(np.uint8)] * 3)
def picture(n, src=None):
    t = n / 24.; im = cv2.imread(src or f'{P}/out/fr/g_{n:04d}.jpg'); u = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4); u = cv2.addWeighted(u, 1.32, cv2.GaussianBlur(u, (0, 0), 1.4), -.32, 0); z = 1 + sum(g * math.exp(-(t - t0) / .13) for t0, g in HITS if t >= t0)
    if z > 1.002: u = cv2.warpAffine(u, np.float32([[z, 0, 540 * (1 - z)], [0, z, 900 * (1 - z)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    u = cv2.multiply(u, VIG, scale=1 / 255.); return draw(cv2.cvtColor(u, cv2.COLOR_BGR2RGB), t + .004)
if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[2] == 'still':
        O = [cv2.resize(picture(int(q.split(':')[0]), (q.split(':') + [None])[1])[:, :, ::-1], (288, 512), interpolation=cv2.INTER_AREA) for q in sys.argv[3].split(',')]; O += [np.zeros_like(O[0])] * (-len(O) % 8); cv2.imwrite(sys.argv[1], np.vstack([np.hstack(O[i:i + 8]) for i in range(0, len(O), 8)]), [1, 88]); sys.exit()
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-i', P + '/build/mix.wav', '-map', '0:v', '-map', '1:a', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-g', '48', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-movflags', '+faststart', '-shortest', sys.argv[1]], stdin=subprocess.PIPE)
    for n in range(N): p.stdin.write(np.ascontiguousarray(picture(n)).tobytes())
    p.stdin.close(); p.wait(); print('film', N, 'pictures', os.path.getsize(sys.argv[1]) // 10 ** 6, 'MB')
