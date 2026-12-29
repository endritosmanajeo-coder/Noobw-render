# fin53.py out.mp4 [still n,n,n sheet.jpg] - pictures + title, meter, words + sound -> the finished Short (1080x1920)
import sys, json, os, subprocess, math, numpy as np, cv2, skia
P = '/home/claude/p53'; TL = json.load(open(P + '/build/timeline.json')); C, D, L, END = TL['cuts'], TL['dur'], TL['lines'], TL['end']; VJ = json.load(open(P + '/build/voices.json'))['lines']; N = int(round(END * 24)); W, H = 1080, 1920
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
TMc, MMc, KID, MOMc, KEV = (190, 236, 190), (240, 150, 255), (255, 214, 60), (255, 143, 196), (255, 176, 84); ROAR = (255, 120, 60)
w0 = lambda k, i: L[k] + VJ[k]['words'][i]['start']; le = lambda k: L[k] + VJ[k]['len']
#        start   end (0 = until the next one)   text   size  x  y  colour  shake
CAP = [(0., C['s0'] + 1.72, 'ROOOAAAR!!!', 210, 540, 1600, ROAR, 11), (L['01'], le('01') + .06, 'WHAT WAS THAT?!', 122, 540, 1400, KID, 0), (L['02'], C['s2'], "THAT WASN'T ME!", 122, 540, 1400, TMc, 0),
       (C['s3'] + .02, C['s3'] + 1.40, 'ROOOAAAR!!!', 210, 540, 1640, ROAR, 13), (L['04'], C['s5'], 'EXCUSE ME?!', 168, 540, 1560, MOMc, 0),
       (L['05'], 0, 'DO YOU HAVE', 112, 540, 1600, MOMc, 0), (w0('05', 3), 0, 'ANY IDEA', 160, 540, 1600, MOMc, 4), (w0('05', 5) - .10, 0, 'WHAT TIME', 160, 540, 1600, MOMc, 4), (w0('05', 7), C['s6'], 'IT IS?!', 190, 540, 1600, MOMc, 4),
       (L['06'], w0('06', 1) - .04, 'UHH...', 120, 540, 1600, KEV, 0), (w0('06', 1), C['s7'], 'THREE?', 150, 540, 1600, KEV, 0),
       (L['07'], 0, "AND WHO'S GONNA", 104, 540, 1500, MOMc, 0), (w0('07', 3), 0, 'CLEAN UP', 150, 540, 1500, MOMc, 3), (w0('07', 5), C['s8'], 'THIS MESS?!', 158, 540, 1500, MOMc, 4),
       (L['09'], 0, 'YOU MISSED', 122, 540, 1600, MOMc, 0), (w0('09', 2), C['s10'], 'A SPOT.', 150, 540, 1600, MOMc, 0),
       (L['10'], 0, 'YOUR MOM', 118, 540, 1450, TMc, 0), (w0('10', 2), le('10') + .06, 'IS SCARY.', 140, 540, 1450, TMc, 0), (L['11'], C['s11'], 'I KNOW.', 140, 540, 1450, KID, 0),
       (L['12'], L['13'] - .06, 'KEVIN!!!', 250, 540, 930, MMc, 12), (L['13'], C['s12'], 'UH-OH.', 140, 540, 1590, KEV, 0),
       (L['14'], 0, 'DO YOU KNOW', 118, 540, 975, MMc, 0), (w0('14', 3), 0, 'WHAT TIME', 160, 540, 975, MMc, 4), (w0('14', 5), C['s13'], 'IT IS?!', 200, 540, 975, MMc, 5),
       (L['15'], C['s14'], 'THANK YOU!', 180, 540, 520, MOMc, 0), (L['16'], L['17'] - .03, 'OW! OW! OW!', 130, 540, 840, KEV, 6), (L['17'], w0('17', 3) - .02, 'LOVE THE HAIR,', 118, 540, 1600, MOMc, 0), (w0('17', 3), END, 'SWEETIE!', 160, 540, 1600, MOMc, 0)]
CAP = [(t0, t1 or CAP[i + 1][0] - .02, *q) for i, (t0, t1, *q) in enumerate(CAP)]
# time, who, value, how long it takes
M_ = [(C['s1'], 'BED MONSTER', 3, .2), (C['s2'] + 1.12, 'BIGGEST MONSTER', 3, .01), (C['s2'] + 1.14, 'BIGGEST MONSTER', 9999, .5), (C['s4'] + .14, 'MOM', 0, .01), (C['s4'] + .16, 'MOM', 99999, .5), (C['s6'], 'BIGGEST MONSTER', 9999, .01), (C['s6'] + .14, 'BIGGEST MONSTER', 0, .8), (C['s7'], 'MOM', 99999, .01), (C['s8'], 'BIGGEST MONSTER', 0, .01), (C['s9'], 'MOM', 99999, .01), (C['s10'], 'BED MONSTER', 0, .01), (L['12'] - .04, 'HIS MOM', 3, .01), (L['12'] - .02, 'HIS MOM', 999999, .5), (C['s13'], 'BOTH MOMS', 999999, .01)]
def meter(c, t):
    if t < M_[0][0]:
        word(c, 'WHEN MOM MEETS', 540, 186, 104, WH, 0, 1, .18); word(c, 'THE BIGGEST MONSTER', 540, 300, 98, YE, 0, 1 + .02 * math.sin(t * 5), .17); return
    if C['s8'] <= t + 1e-3 < C['s8c'] - 1e-3: return                                         # his eyes are up there while he cleans up
    if t >= L['17'] - .06: return                                                            # now everybody looks at her hair
    low = C['s2'] <= t + 1e-3 < C['s4'] - 1e-3; c.save(); c.translate(0, 640 if low else 0)                    # while he looks into the room his eyes need the place at the top
    i = max(j for j, q in enumerate(M_) if q[0] <= t); t0, who, v, slow = M_[i]; pv = M_[i - 1][2] if i and M_[i - 1][1] == who else v; u = ease((t - t0) / slow); val = pv + (v - pv) * u; b = math.exp(-(t - t0) / .10) if pv != v or not i or who != M_[i - 1][1] else 0.; big = val > 100; sh = 4 * math.sin(t * 70) * (1 if val > 95 and t - t0 < .8 else 0)
    word(c, 'SCARY LEVEL', 540 + sh * .4, 196, 62, WH, 0, 1, .19); x0, x1, y0, y1 = 170, 910, 246, 322; full = min(1., val / 100.); col = (255, 70, 60) if val > 80 else (255, 160, 50) if val > 40 else (120, 220, 110); R = lambda a, b_, q, w_: skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(a - w_ + sh, y0 - w_, b_ + w_ + sh, y1 + w_), q, q)
    c.save(); c.translate(540, 284); c.scale(1 + .05 * b, 1 + .10 * b); c.translate(-540, -284); c.drawRRect(R(x0, x1, 46, 9), paint((16, 10, 26))); c.drawRRect(R(x0, x1, 38, 0), paint((70, 58, 92)))
    if full > .015: c.save(); c.clipRRect(R(x0, x1, 38, 0), True); c.drawRect(skia.Rect.MakeLTRB(x0 + sh, y0, x0 + (x1 - x0) * full + sh, y1), paint(col)); c.drawRect(skia.Rect.MakeLTRB(x0 + sh, y0 + 6, x0 + (x1 - x0) * full + sh, y0 + 24), paint((255, 255, 255, 80))); c.restore()
    s_ = f'{who}: {int(round(val))}%'; z = 62 if big else 58; z = z * min(1, 700 / font(z).measureText(s_)); word(c, s_, 540 + sh, 284, z, YE if big else WH, 0, 1 + .10 * b, .20); c.restore(); c.restore()
POPS = [(C['s2'] + .04, .42, 'CRACK!', 540, 560, 150, -6, YE), (C['s4'] + .12, .40, 'BAM!', 800, 560, 140, 9, YE), (C['s8'] + .55, .40, 'CLICK!', 760, 1010, 120, 8, YE), (C['s8b'] + .50, .36, 'BEEP!', 330, 1130, 110, -8, YE), (C['s8c'] + .27, .32, 'SQUEEEAK', 700, 520, 92, -6, WH)]
def draw(img, t):
    a = np.ascontiguousarray(np.dstack([img, np.full(img.shape[:2], 255, np.uint8)])); s = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), a); c = s.getCanvas(); meter(c, t)
    for t0, d, w_, x, y, z, r, col in POPS:
        if t0 <= t < t0 + d: k = back((t - t0) / .10); word(c, w_, x, y, z, col, r, k * (1 - .5 * ease((t - t0 - d + .08) / .08)))
    for t0, t1, w_, z, x, y, col, shk in CAP:
        if t0 - .03 <= t < t1:
            f = font(z).measureText(w_); z = z * min(1, 910 / f); q = back((t - t0 + .03) / .10); q = 1. if t0 <= 0 else q; word(c, w_, x + shk * math.sin(t * 80), y, z, col, 0, .70 + .30 * q)
    return a[:, :, :3]
HITS = [(0., .03), (C['s2'] + 1.04, .05), (C['s3'], .04), (C['s4'] + .14, .05), (w0('05', 5) - .08, .025), (C['s8'] + .56, .025), (C['s8b'] + .36, .02), (L['12'], .045)]; yy, xx = np.mgrid[0:H, 0:W]; VIG = (1 - .16 * np.clip(((xx - 540) / 540) ** 2 * .6 + ((yy - 960) / 960) ** 2 * .5, 0, 1.3)); VIG = cv2.merge([(VIG * 255).astype(np.uint8)] * 3)
def clean(im, n):
    """a small black slip of the ink line on Mom's sleeve (scene 9): painted over. Only small dark spots with pink all round them"""
    if not C['s9'] * 24 - 1 <= n < C['s10'] * 24: return im
    h, w = im.shape[:2]; x0, x1, y0, y1 = int(.425 * w), int(.66 * w), int(.52 * h), int(.70 * h); r = im[y0:y1, x0:x1]; m = (r.max(2) < 92).astype(np.uint8); pk = ((r[:, :, 2] > 120) & (r[:, :, 2].astype(int) - r[:, :, 1] > 35) & (r[:, :, 0].astype(int) - r[:, :, 1] > 5)).astype(np.uint8); k, lb, st_, _ = cv2.connectedComponentsWithStats(m, connectivity=8); q = np.zeros_like(m)
    for i in range(1, k):
        if 4 <= st_[i][4] <= 420 and max(st_[i][2], st_[i][3]) < 60:
            c_ = (lb == i).astype(np.uint8); ring = cv2.dilate(c_, np.ones((9, 9), np.uint8)) - cv2.dilate(c_, np.ones((3, 3), np.uint8)); q[lb == i] = 255 if pk[ring > 0].mean() > .86 else 0
    if q.any(): q = cv2.dilate(q, np.ones((7, 7), np.uint8)); im = im.copy(); im[y0:y1, x0:x1] = cv2.inpaint(r, q, 5, cv2.INPAINT_TELEA)
    return im
def picture(n, src=None):
    t = n / 24.; im = clean(cv2.imread(src or f'{P}/out/fr/g_{n:04d}.jpg'), n); u = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4); u = cv2.addWeighted(u, 1.32, cv2.GaussianBlur(u, (0, 0), 1.4), -.32, 0); z = 1 + sum(g * math.exp(-(t - t0) / .13) for t0, g in HITS if t >= t0)
    if z > 1.002: u = cv2.warpAffine(u, np.float32([[z, 0, 540 * (1 - z)], [0, z, 900 * (1 - z)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    u = cv2.multiply(u, VIG, scale=1 / 255.); return draw(cv2.cvtColor(u, cv2.COLOR_BGR2RGB), t + .004)
if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[2] == 'still':
        O = [cv2.resize(picture(int(q.split(':')[0]), (q.split(':') + [None])[1])[:, :, ::-1], (288, 512), interpolation=cv2.INTER_AREA) for q in sys.argv[3].split(',')]; O += [np.zeros_like(O[0])] * (-len(O) % 8); cv2.imwrite(sys.argv[1], np.vstack([np.hstack(O[i:i + 8]) for i in range(0, len(O), 8)]), [1, 88]); sys.exit()
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-i', P + '/build/mix.wav', '-map', '0:v', '-map', '1:a', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-g', '48', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-movflags', '+faststart', '-shortest', sys.argv[1]], stdin=subprocess.PIPE)
    for n in range(N): p.stdin.write(np.ascontiguousarray(picture(n)).tobytes())
    p.stdin.close(); p.wait(); print('film', N, 'pictures', os.path.getsize(sys.argv[1]) // 10 ** 6, 'MB')
