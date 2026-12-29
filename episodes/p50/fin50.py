# fin50.py out.mp4 [still n,n,n sheet.jpg] - THE MACHINE: light (bloom, sun rays, white-out), day label, subtitles, comic words, sound -> 1080x1920
import sys, json, os, subprocess, math, numpy as np, cv2, skia
P = '/home/claude/p50'; TL = json.load(open(P + '/build/timeline.json')); L, END = TL['lines'], TL['end']; N = int(round(END * 24)); W, H = 1080, 1920; wd = lambda k, i=0: L[k]['words'][i][1]; le = lambda k: L[k]['t'] + L[k]['len']
_src = open(P + '/shots.py').read(); G_ = {}; exec(_src[_src.index('CUT = [0'):_src.index("if MODE == 'list'")], dict(W=wd, LN=L, END=END), G_); CU = G_['CUT']
TF = skia.Typeface.MakeFromFile('/root/.fonts/LuckiestGuy-Regular.ttf'); _f = {}
def font(z): return _f.setdefault(int(z), skia.Font(TF, int(z)))
def cl(x): return max(0., min(1., x))
def back(u, s=1.9): u = cl(u) - 1; return u * u * ((s + 1) * u + s) + 1
def ease(u): u = cl(u); return u * u * (3 - 2 * u)
def paint(col, stroke=0): p = skia.Paint(AntiAlias=True, Color=skia.Color(*col)); (p.setStyle(skia.Paint.kStroke_Style), p.setStrokeWidth(stroke), p.setStrokeJoin(skia.Paint.kRound_Join)) if stroke else None; return p
def word(c, s, x, y, z, col, rot=0., k=1., ink=.17, a=255):
    f = font(z); w = f.measureText(s); c.save(); c.translate(x, y); c.rotate(rot); c.scale(k, k); q = z * ink; c.drawString(s, -w / 2 + z * .03, z * .36 + z * .055, f, paint((10, 6, 18, int(a * .55)), q)); c.drawString(s, -w / 2, z * .36, f, paint((16, 10, 26, a), q)); c.drawString(s, -w / 2, z * .36, f, paint((*col, a))); c.restore(); return w
WH, YE, RE, BL = (255, 255, 255), (255, 214, 60), (255, 96, 84), (140, 210, 255)
CAP = [('a1', 0, 'IN THIS TOWN,', 116, WH), ('a1', 3, 'THIS MACHINE', 122, YE), ('a1', 5, 'GIVES YOU', 130, WH), ('a1', 7, "WHAT YOU'LL NEED", 104, WH), ('a2', 0, 'ON MONDAY,', 120, WH), ('a2', 2, 'IT GAVE ME', 118, WH), ('a2', 5, 'AN UMBRELLA.', 132, YE), ('a3', 0, 'ON TUESDAY,', 118, WH), ('a3', 2, 'A BAND-AID.', 142, YE), ('a4', 0, 'IT IS', 120, WH), ('a4', 2, 'NEVER WRONG.', 134, RE), ('a5', 0, 'SO EVERY NIGHT,', 108, WH), ('a5', 3, 'THE WHOLE TOWN', 108, WH), ('a5', 6, 'STANDS IN LINE.', 114, YE), ('b1', 0, 'BUT LAST NIGHT...', 104, WH), ('b1', 3, 'MOM GOT A', 118, WH), ('b1', 6, 'FLASHLIGHT.', 134, YE), ('b2', 0, 'DAD GOT A', 118, WH), ('b2', 3, 'FLASHLIGHT.', 134, YE), ('b3', 0, 'EVERYBODY GOT A', 104, WH), ('b3', 3, 'FLASHLIGHT.', 134, YE), ('b4', 0, 'AND ME?', 160, WH), ('b5', 0, 'I GOT...', 130, WH), ('b5', 2, 'SUNGLASSES.', 142, YE),
       ('c1', 0, 'THIS MORNING,', 116, WH), ('c1', 2, 'IT WAS', 116, WH), ('c1', 4, "EIGHT O'CLOCK.", 124, YE), ('c2', 0, 'AND IT WAS', 112, WH), ('c2', 3, 'STILL DARK.', 142, BL), ('c3', 0, 'SO THE WHOLE TOWN', 98, WH), ('c3', 4, 'POINTED THEIR', 110, WH), ('c3', 6, 'FLASHLIGHTS UP.', 114, YE), ('c4', 0, 'AND THE SKY', 116, WH), ('c4', 3, 'WAS...', 120, WH), ('c4', 4, 'BREATHING.', 156, RE), ('c5', 0, 'THE SUN', 122, WH), ('c5', 2, 'DID COME UP.', 124, YE), ('c6', 0, 'SOMETHING IS JUST', 98, WH), ('c6', 3, 'STANDING', 130, WH), ('c6', 4, 'IN FRONT OF IT.', 116, RE), ('d1', 0, 'OH!', 170, WH), ('d1', 1, "THAT'S WHY!", 146, YE), ('e1', 0, 'AND TONIGHT?', 122, WH), ('e2', 0, 'EVERYBODY GOT...', 104, WH), ('e2', 2, 'RUNNING SHOES.', 124, YE)]
CAP = [(L[k]['words'][i][1], k, s, z, c) for k, i, s, z, c in CAP]; CAP = [(t, min(CAP[j + 1][0] if j + 1 < len(CAP) else END, le(k) + .16, *[q for q in CU if q > t + .12][:1]), k, s, z, c) for j, (t, k, s, z, c) in enumerate(CAP)]
te = le('c6') + .12; tb = wd('a3', 3) + .03
CHIP = [(CU[2], 'MONDAY', None), (CU[3], 'TUESDAY', None), (CU[4], 'EVERY NIGHT', None), (CU[6], 'LAST NIGHT', None), (CU[10], 'THIS MORNING, 8:00', None), (CU[17], 'TONIGHT', None)]; COL = {'MONDAY': (74, 163, 224), 'TUESDAY': (228, 87, 46), 'EVERY NIGHT': (96, 72, 170), 'LAST NIGHT': (96, 72, 170), 'THIS MORNING, 8:00': (235, 150, 40), 'TONIGHT': (200, 45, 45)}
def label(c, t):
    if t < CU[2]:                                                                       # the title of the first picture
        k = 1.0 if t < .2 else 1 + .02 * math.sin(t * 5); word(c, 'IT KNOWS WHAT', 540, 196, 92, WH, 0, k, .18); word(c, "YOU'LL NEED TOMORROW", 540, 290, 82, YE, 0, k, .18); return
    i = max(j for j, q in enumerate(CHIP) if q[0] <= t + 1e-6); t0, s, _ = CHIP[i]
    if CU[14] <= t < CU[17]: return
    u = back((t - t0) / .16); f = font(76); w = f.measureText(s); c.save(); c.translate(540, 236); c.scale(1, .25 + .75 * u); r = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-w / 2 - 46, -62, w / 2 + 46, 62), 30, 30); r2 = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-w / 2 - 36, -52, w / 2 + 36, 52), 24, 24); c.drawRRect(r, paint((16, 10, 26))); c.drawRRect(r2, paint(COL[s])); c.drawString(s, -w / 2, 27, f, paint((16, 10, 26), 12)); c.drawString(s, -w / 2, 27, f, paint(WH)); c.restore()
POPS = [(tb - .01, .42, 'BONK!', 330, 690, 190, -10, YE), (wd('b1', 6) + .02, .34, 'CLICK', 250, 1120, 92, -8, WH), (wd('b2', 3) + .05, .34, 'CLICK', 800, 1130, 92, 8, WH)]
def draw(img, t):
    a = np.ascontiguousarray(np.dstack([img, np.full(img.shape[:2], 255, np.uint8)])); s = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), a); c = s.getCanvas(); label(c, t)
    for t0, d, w_, x, y, z, r, col in POPS:
        if t0 <= t < t0 + d: k = back((t - t0) / .10); word(c, w_, x, y, z, col, r, k * (1 - .5 * ease((t - t0 - d + .08) / .08)))
    for t0, t1, k, w_, z, col in CAP:
        if t0 - .03 <= t < t1: f = font(z).measureText(w_); z = z * min(1, 900 / f); q = back((t - t0 + .03) / .10); sh = 6 * math.sin(t * 80) if w_ in ('BREATHING.', 'NEVER WRONG.') else 0; word(c, w_, 540 + sh, 1515 if k in ('e2', 'b5') else 1420, z, col, 0, .72 + .28 * q)
    return a[:, :, :3]
HITS = [(tb, .05), (wd('a1', 10), .03), (te + .1, .06), (wd('c4', 4), .03), (wd('e2', 2) + .2, .03)]; yy, xx = np.mgrid[0:H, 0:W]; r_ = np.clip(((xx - 540) / 540) ** 2 * .6 + ((yy - 960) / 960) ** 2 * .5, 0, 1.3); VIG = cv2.merge([((1 - .17 * r_) * 255).astype(np.uint8)] * 3); EDGE = cv2.merge([(np.clip(r_ * .9 - .10, 0, 1) * 255).astype(np.uint8)] * 3); WARM = np.array((214, 244, 255), np.float32)
def light(im, t, rays):
    """glow around everything that shines, and sun rays around the giant"""
    s = cv2.resize(im, (270, 480), interpolation=cv2.INTER_AREA).astype(np.float32); lu = s.max(2); m = np.clip((lu - 222) / 33, 0, 1)[:, :, None]; b = s * m; q0 = .22 if CU[16] <= t < CU[17] else .62 if t < CU[14] else 1.0; g = (cv2.GaussianBlur(b, (0, 0), 3.2) * .26 + cv2.GaussianBlur(b, (0, 0), 14) * .40) * q0
    if rays > 0:
        top = b.copy(); top[330:] = 0; w = top.sum(2); cx, cy = (float((w.sum(0) * np.arange(270)).sum() / (w.sum() + 1e-6)), float((w.sum(1) * np.arange(480)).sum() / (w.sum() + 1e-6))) if w.sum() > 1e4 else (135., 170.); q = top; k = 1.0
        for _ in range(5): k_ = 1 + .055 * 2 ** _; q = .5 * q + .5 * cv2.warpAffine(q, np.float32([[k_, 0, cx * (1 - k_)], [0, k_, cy * (1 - k_)]]), (270, 480), flags=cv2.INTER_LINEAR)
        g += cv2.GaussianBlur(q, (0, 0), 1.2) * .55 * rays
    return cv2.resize(np.clip(g, 0, 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_CUBIC)
def clean(im, n):
    """small black triangles of the ink line in the bend of his sleeve: painted over (only spots that lie fully in the red cloth)"""
    if n > 36: return im
    h, w = im.shape[:2]; x0, x1, y0, y1 = int(w * .22), int(w * .52), int(h * .53), int(h * .74); r = im[y0:y1, x0:x1]; m = (r.max(2) < 74).astype(np.uint8); k, lb, st_, _ = cv2.connectedComponentsWithStats(m, connectivity=4); q = np.zeros_like(m); red = ((r[:, :, 2] > 95) & (r[:, :, 1] < 85) & (r[:, :, 0] < 85)).astype(np.uint8)
    for i in range(1, k):
        if not 10 < st_[i][4] < 2600: continue
        c = (lb == i).astype(np.uint8); ring = cv2.dilate(c, np.ones((7, 7), np.uint8)) - cv2.dilate(c, np.ones((3, 3), np.uint8))
        if (red * ring).sum() > .62 * ring.sum(): q |= c
    if q.any(): q = cv2.dilate(q, np.ones((5, 5), np.uint8)) * 255; im = im.copy(); im[y0:y1, x0:x1] = cv2.inpaint(r, q, 5, cv2.INPAINT_TELEA)
    return im
def picture(n, src=None):
    t = n / 24.; im = clean(cv2.imread(src or f'{P}/out/fr/g_{n:04d}.jpg'), n); u = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4); u = cv2.addWeighted(u, 1.36, cv2.GaussianBlur(u, (0, 0), 1.5), -.36, 0); ry = ease((t - CU[14]) / 1.6) if CU[14] <= t < CU[16] else 0.; u = cv2.add(u, light(im, t, ry)); z = 1 + sum(g * math.exp(-(t - t0) / .13) for t0, g in HITS if t >= t0)
    if z > 1.002: u = cv2.warpAffine(u, np.float32([[z, 0, 540 * (1 - z)], [0, z, 900 * (1 - z)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    if CU[16] <= t < CU[17]: u = cv2.add(u, cv2.multiply(EDGE, np.array((150, 190, 205, 0), np.float64), scale=1 / 255.) if False else (EDGE.astype(np.float32) * (np.array((95, 135, 150), np.float32) / 255.)).astype(np.uint8))
    else: u = cv2.multiply(u, VIG, scale=1 / 255.)
    wh = cl((t - te - .40) / (CU[16] - te - .42)) ** 2 if te < t < CU[16] else (1 - ease((t - CU[16]) / .40)) if CU[16] <= t < CU[16] + .4 else 0.
    if wh > .01: u = np.clip(u * (1 - wh) + WARM * wh, 0, 255).astype(np.uint8)
    return draw(cv2.cvtColor(u, cv2.COLOR_BGR2RGB), t)
if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[2] == 'still':
        O = []
        for q in sys.argv[3].split(','): n, src = (q.split(':') + [None])[:2]; O.append(cv2.resize(picture(int(n), src)[:, :, ::-1], (324, 576), interpolation=cv2.INTER_AREA))
        c_ = int(os.environ.get('N', 6)); O += [np.zeros_like(O[0])] * (-len(O) % c_); cv2.imwrite(sys.argv[1], np.vstack([np.hstack(O[i:i + c_]) for i in range(0, len(O), c_)]), [1, 88]); sys.exit()
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-i', P + '/build/mix.wav', '-map', '0:v', '-map', '1:a', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-g', '48', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-movflags', '+faststart', '-shortest', sys.argv[1]], stdin=subprocess.PIPE)
    for n in range(N): p.stdin.write(np.ascontiguousarray(picture(n)).tobytes())
    p.stdin.close(); p.wait(); print('film', N, 'pictures', os.path.getsize(sys.argv[1]) // 10 ** 6, 'MB')
