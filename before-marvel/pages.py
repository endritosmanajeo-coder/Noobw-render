# pages.py - the shots with the REAL old comic pages (all public domain). Clean paper, figures cut out, paper depth, camera over the paper.
import sys, os, math; sys.path[:0] = ['/home/claude/p44']
import numpy as np, cv2
IA = '/home/claude/p44/ia/'; CC = '/home/claude/p44/cut/'; os.makedirs(CC, exist_ok=True)
def clean(f, box=None, up=2.0, black=.10, white=.93, sat=1.35, warm=(1.0, .985, .95), den=5):
    """old scan -> clean printed page: the colour of the paper becomes warm white, black becomes black, bigger and sharp. box = (x0, y0, x1, y1) in the scan"""
    a = cv2.imread(IA + f)
    s = cv2.resize(a, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA).astype(np.float32); hi = np.array([np.percentile(s[..., c], 93) for c in range(3)]); lum = s.min(-1); q = s[(s.sum(-1) > np.percentile(s.sum(-1), 86))]; pap = np.median(q, 0) if len(q) else hi; bl = np.array([np.percentile(s[..., c], 1.2) for c in range(3)]) / np.maximum(pap, 30); bl = np.clip(bl, .02, .42)
    if box: a = a[box[1]:box[3], box[0]:box[2]]
    if den: a = cv2.bilateralFilter(a, 0, den * 3.2, 1.6)
    x = a.astype(np.float32) / np.maximum(pap, 30); lo = bl * 1.12 + black * .25; x = np.clip((x - lo) / (white - lo), 0, 1.0); g = x.mean(-1, keepdims=True); x = np.clip(g + (x - g) * sat, 0, 1); x = cv2.resize(x, None, fx=up, fy=up, interpolation=cv2.INTER_LANCZOS4); b = cv2.GaussianBlur(x, (0, 0), 1.1 * up); x = np.clip(x + (x - b) * .95, 0, 1); l = x.min(-1, keepdims=True); x = np.clip(x, 0, 1) * np.array(warm[::-1], np.float32); return (x * 255 + .5).astype(np.uint8)
def gridview(f, box, k, out, step=50, **q):
    """a part of a page, enlarged, with numbers: to draw outlines by hand"""
    a = clean(f, box, up=k, **q); x0, y0, x1, y1 = box
    for x in range((x0 // step + 1) * step, x1, step): X = int((x - x0) * k); cv2.line(a, (X, 0), (X, a.shape[0]), (255, 0, 255), 1); cv2.putText(a, str(x), (X + 2, 12), 0, .42, (255, 0, 255), 1, cv2.LINE_AA)
    for y in range((y0 // step + 1) * step, y1, step): Y = int((y - y0) * k); cv2.line(a, (0, Y), (a.shape[1], Y), (255, 0, 255), 1); cv2.putText(a, str(y), (2, Y - 3), 0, .42, (255, 0, 255), 1, cv2.LINE_AA)
    cv2.imwrite(out, a, [1, 90]); print(out, a.shape)
# ---------------------------------------------------------------- the figures. Outlines drawn by hand on the grid pictures, then snapped to the ink by GrabCut
P_HAND = [(662,163),(725,169),(764,180),(806,182),(841,192),(863,211),(854,217),(832,211),(829,214),(847,235),(855,249),(846,250),(825,236),(808,225),(806,240),(810,268),(829,280),(854,286),(858,295),(845,304),(825,303),(803,294),(806,310),(822,323),(845,337),(860,346),(887,342),(900,350),(890,357),(921,373),(922,380),(902,375),(860,368),(845,369),(835,383),(806,378),(791,373),(773,381),(760,369),(725,346),(706,312),(696,296),(675,284),(648,292),(610,300),(599,288),(593,270),(580,252),(582,233),(589,218),(563,220),(563,142),(582,125),(584,106),(580,88),(588,78),(601,78),(615,101),(634,132),(655,143),(661,155)]
P_SQ = [(725,56),(760,55),(766,80),(762,127),(769,152),(787,164),(802,190),(827,229),(853,249),(878,290),(908,349),(953,414),(983,475),(995,545),(998,610),(989,727),(971,712),(958,671),(924,655),(913,630),(887,622),(901,635),(897,690),(922,725),(941,743),(930,755),(900,757),(874,740),(858,727),(859,695),(843,647),(824,598),(760,592),(690,602),(671,607),(666,640),(658,685),(647,757),(606,755),(608,730),(625,695),(615,645),(618,622),(590,643),(532,711),(530,620),(537,520),(557,437),(570,404),(553,408),(565,380),(580,344),(608,279),(648,169),(657,140),(677,115),(692,90),(708,64)]
P_PAN = [(142,342),(166,352),(177,384),(204,418),(213,402),(224,367),(250,350),(246,319),(284,306),(282,282),(299,278),(309,286),(316,267),(351,254),(377,264),(391,262),(404,276),(402,304),(431,306),(456,326),(486,326),(518,349),(552,369),(610,398),(618,428),(631,448),(620,460),(626,482),(640,517),(630,551),(593,553),(566,524),(563,494),(571,468),(559,449),(566,434),(564,422),(528,425),(493,405),(482,394),(474,426),(465,455),(457,489),(461,516),(503,570),(520,602),(549,665),(565,692),(604,721),(633,749),(662,761),(671,790),(680,819),(702,864),(742,887),(763,922),(748,954),(724,960),(703,924),(675,879),(646,822),(625,829),(609,807),(601,799),(555,766),(526,725),(492,703),(457,668),(424,620),(400,618),(382,638),(374,678),(354,729),(357,768),(363,797),(341,820),(312,799),(286,776),(288,743),(286,689),(294,637),(308,594),(313,563),(309,530),(284,513),(243,457),(225,501),(214,535),(211,569),(195,593),(160,576),(159,546),(174,511),(166,489),(168,466),(187,463),(200,431),(166,399),(151,381),(143,358)]
H_PAN = [[(258,424),(276,424),(292,452),(312,472),(320,494),(300,490),(272,457)]]
P_ROB = [(349,806),(380,803),(434,784),(452,817),(477,822),(461,850),(446,866),(455,896),(449,940),(455,990),(452,1032),(502,1019),(503,990),(500,928),(519,876),(565,859),(610,866),(643,895),(655,946),(646,1001),(678,998),(717,1016),(748,1050),(803,1065),(895,1062),(925,1038),(934,1013),(958,996),(993,1020),(1007,1065),(999,1122),(967,1155),(903,1193),(834,1202),(741,1202),(690,1212),(674,1265),(649,1360),(630,1440),(633,1502),(668,1565),(690,1622),(248,1622),(262,1571),(275,1527),(284,1477),(274,1427),(284,1340),(293,1252),(315,1159),(299,1121),(318,1088),(325,996),(337,939),(362,871),(346,831)]
P_GLOVE = [(573,112),(933,112),(1004,208),(1037,343),(1017,452),(934,488),(812,468),(796,470),(812,557),(792,652),(740,692),(727,743),(766,795),(839,848),(846,892),(792,962),(700,1000),(613,1082),(601,1012),(527,945),(474,839),(424,776),(349,856),(254,930),(181,887),(174,835),(361,636),(314,598),(281,530),(327,488),(334,436),(388,398),(463,331),(573,304),(622,330),(640,300),(574,212)]
P_THOR = [(1567,150),(1647,110),(2020,110),(2086,237),(2099,357),(2059,410),(2106,530),(2106,850),(2506,850),(2506,1740),(2080,1740),(1880,1560),(1820,1460),(1700,1390),(1560,1180),(1420,1110),(1080,1300),(860,1480),(780,1450),(590,1200),(560,1120),(840,960),(876,915),(941,831),(1076,776),(1196,756),(1222,697),(1355,643),(1490,636),(1587,556),(1546,450),(1513,383),(1472,310),(1540,235)]
P_THROW = [(x + 90, y + 300) for x, y in [(330,93),(400,86),(470,108),(492,176),(522,178),(557,225),(562,318),(600,328),(630,323),(640,366),(665,288),(680,266),(692,298),(727,308),(737,390),(717,425),(792,468),(852,550),(832,612),(760,624),(723,570),(713,500),(700,472),(657,560),(612,660),(592,698),(620,708),(692,768),(672,795),(732,870),(792,1000),(832,1060),(960,1128),(985,1118),(1060,1095),(1117,1108),(1124,1180),(1122,1262),(1080,1312),(1000,1337),(958,1312),(933,1200),(872,1190),(887,1270),(882,1330),(897,1400),(907,1452),(813,1452),(798,1380),(768,1290),(723,1230),(708,1180),(718,1110),(698,1072),(640,1052),(560,1002),(515,967),(475,972),(465,1012),(400,1102),(345,1192),(260,1177),(208,1177),(213,1040),(238,920),(250,892),(230,882),(248,850),(298,780),(328,762),(343,732),(308,702),(258,652),(223,580),(183,500),(178,430),(203,360),(243,290),(266,272),(258,225),(282,200),(287,150),(318,133)]]
def cut(name, f, box, poly, up, band=6, holes=(), seed=20, it=5, new=False, key=(), tol=70, allkey=False, **q):
    """-> rgba 8 bit (h, w, 4), enlarged; kept on the disk"""
    p = f'{CC}{name}.png'
    if os.path.exists(p) and not new: return cv2.imread(p, -1)
    a = clean(f, box, up=1.0, **q); h, w = a.shape[:2]; o = np.array(box[:2]); P = (np.array(poly) - o).astype(np.int32); f0 = np.zeros((h, w), np.uint8); cv2.fillPoly(f0, [P], 1); k = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * n + 1,) * 2); m = np.full((h, w), cv2.GC_BGD, np.uint8); m[cv2.dilate(f0, k(band)) > 0] = cv2.GC_PR_BGD; m[f0 > 0] = cv2.GC_PR_FGD; m[cv2.erode(f0, k(seed)) > 0] = cv2.GC_FGD
    for H_ in holes: cv2.fillPoly(m, [(np.array(H_) - o).astype(np.int32)], cv2.GC_BGD)
    b_, g_ = np.zeros((1, 65)), np.zeros((1, 65)); cv2.grabCut(a, m, None, b_, g_, it, cv2.GC_INIT_WITH_MASK); r = ((m == 1) | (m == 3)).astype(np.uint8); inner = cv2.erode(f0, k(3))
    if not holes: r = np.maximum(r, inner)
    else:
        hh = np.zeros_like(r); [cv2.fillPoly(hh, [(np.array(H_) - o).astype(np.int32)], 1) for H_ in holes]; r = np.maximum(r, inner * (1 - cv2.dilate(hh, k(6))))
    if key:                                                                                                    # left over background that touches the outside goes away
        z = a[..., ::-1].astype(np.int32); like = np.zeros((h, w), np.uint8)
        for c_ in key: like |= (np.abs(z - np.array(c_)).max(-1) < tol).astype(np.uint8)
        q_ = cv2.connectedComponentsWithStats(cv2.morphologyEx(like, cv2.MORPH_OPEN, k(1)) * f0)
        for i_ in range(1, q_[0]):
            if allkey and q_[2][i_, 4] > 120: r[cv2.dilate((q_[1] == i_).astype(np.uint8), k(1)) > 0] = 0
        g0 = cv2.copyMakeBorder(((r == 0) | (like > 0)).astype(np.uint8), 1, 1, 1, 1, cv2.BORDER_CONSTANT, value=1); n, l = cv2.connectedComponents(g0, connectivity=4); r = ((l != l[0, 0])[1:-1, 1:-1] & (r > 0)).astype(np.uint8)
    r = cv2.morphologyEx(r, cv2.MORPH_OPEN, k(1)); n, l, st, _ = cv2.connectedComponentsWithStats(r); r = (l == 1 + np.argmax(st[1:, 4])).astype(np.float32); A = clean(f, box, up=up, **q); al = cv2.GaussianBlur(cv2.resize(r, (A.shape[1], A.shape[0]), interpolation=cv2.INTER_CUBIC), (0, 0), .8 * up); al = np.clip((al - .40) / .22, 0, 1); o_ = np.dstack([A, (al * 255).astype(np.uint8)]); cv2.imwrite(p, o_); return o_
BX = dict(throw=(255, 370, 1230, 1760), hand=(560, 60, 940, 392), sq=(520, 45, 1012, 765), pan=(130, 240, 780, 965), rob=(240, 770, 1020, 1622), glove=(150, 100, 1060, 1100), thor=(540, 100, 2512, 1745))
def figure(n, new=False):
    if n == 'hand': return cut('hand', 'eagle2/p54.jpg', BX['hand'], P_HAND, 4.0, band=4, seed=9, new=new, key=[(255, 60, 20)])
    if n == 'sq': return cut('sq', 'eagle2/p53.jpg', BX['sq'], P_SQ, 2.6, band=4, seed=8, new=new, key=[(252, 248, 236)], tol=40)
    if n == 'pan': return cut('pan', 'stars3/p27.jpg', BX['pan'], P_PAN, 2.6, band=5, seed=9, holes=H_PAN, new=new, sat=1.2, key=[(255, 250, 85)], tol=58, allkey=True)
    if n == 'rob': return cut('rob', 'smash1/p00.jpg', BX['rob'], P_ROB, 2.0, band=4, seed=10, new=new, sat=1.15, key=[(255, 110, 50)], tol=60)
    if n == 'glove': return cut('glove', 'weird4/p02.jpg', BX['glove'], P_GLOVE, 1.0, band=8, seed=24, new=new, sat=1.15, key=[(0, 90, 220), (240, 110, 80), (0, 60, 150)], tol=62)
    if n == 'throw': return cut('throw', 'weird4/p04.jpg', BX['throw'], P_THROW, 1.0, band=8, seed=20, new=new, sat=1.15, key=[(95, 140, 170), (40, 70, 110), (130, 170, 190)], tol=48)
    if n == 'letters':                                                                                        # the red letters THOR with their ink line
        p = f'{CC}letters.png'
        if os.path.exists(p) and not new: return cv2.imread(p, -1)
        b = (90, 880, 2360, 1570); a = clean('weird4/p02.jpg', b, up=1.0, sat=1.15); z = a.astype(int); m = ((z[..., 2] > 170) & (z[..., 1] < 95) & (z[..., 0] < 110)).astype(np.uint8); m = cv2.morphologyEx(cv2.medianBlur(m, 9), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)); c, l, st, _ = cv2.connectedComponentsWithStats(m); m = np.isin(l, [i for i in range(1, c) if st[i, 4] > 30000]).astype(np.uint8); m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (49, 49))); al = np.clip((cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.5) - .4) / .2, 0, 1); o_ = np.dstack([a, (al * 255).astype(np.uint8)]); cv2.imwrite(p, o_); return o_
    if n == 'thor': return cut('thor', 'weird4/p02.jpg', BX['thor'], P_THOR, .8, band=8, seed=26, new=new, sat=1.15, key=[(0, 90, 220), (0, 60, 150)], tol=62)
# ---------------------------------------------------------------- the paper world: flat pictures standing in real space, seen by a camera
from ink import grad, rays, halft, speed, rain, noise, dots, sm, eout, ein, back, lerp, wob, run, sheet, grid, rgb, bolt, FPS, OUT
import letters as LT
W, H = 1080, 1920
def tex(a, edge=0, col=(255, 252, 244), pad=0):
    """bgr / bgra 8 bit -> premultiplied rgba 8 bit. edge = white paper border around a cut-out (pixels)"""
    if a.shape[2] == 3: a = np.dstack([a, np.full(a.shape[:2], 255, np.uint8)])
    if edge: m = edge + 3; a = cv2.copyMakeBorder(a, m, m, m, m, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0)); al = a[..., 3]; big = cv2.GaussianBlur(cv2.dilate(al, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * edge + 1,) * 2)), (0, 0), 1.2); f = al[..., None].astype(np.float32) / 255; c = a[..., :3] * f + np.array(col[::-1], np.float32) * (1 - f); a = np.dstack([c.astype(np.uint8), big])
    f = a[..., 3:].astype(np.uint16); c = (a[..., :3].astype(np.uint16) * f // 255).astype(np.uint8)[..., ::-1]; return np.ascontiguousarray(np.dstack([c, a[..., 3]]))
_t = {}
def T(name, fn):
    if name not in _t: _t[name] = [fn()]
    return name
def mip(name, k):
    """smaller copies of a texture, so far away pages do not flicker"""
    L = _t[name]
    while len(L) <= k: q = L[-1]; L.append(cv2.resize(q, (max(2, q.shape[1] // 2), max(2, q.shape[0] // 2)), interpolation=cv2.INTER_AREA))
    return L[k]
def R3(yaw=0, pitch=0, roll=0):
    a, b, c = [math.radians(v) for v in (yaw, pitch, roll)]; Y = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]); X = np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]]); Z = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]]); return Y @ X @ Z
class View:
    """camera at pos looking to -z (yaw, pitch, roll in degrees). 1 unit = the width of the screen at distance f/1080"""
    def __init__(s, pos=(0, 0, 1.4), yaw=0, pitch=0, roll=0, f=1512): s.p = np.array(pos, float); s.R = R3(yaw, pitch, roll); s.f = f
    def px(s, P): q = (np.asarray(P, float) - s.p) @ s.R; d = -q[:, 2]; return np.stack([W / 2 + s.f * q[:, 0] / np.maximum(d, 1e-3), H / 2 - s.f * q[:, 1] / np.maximum(d, 1e-3)], 1), d
def quad(c, w, asp, yaw=0, pitch=0, roll=0, ax=(.5, .5)):
    """corners (top left, top right, bottom right, bottom left) of a picture of width w, height w * asp; ax = the point of the picture that sits at c (0..1 from top left)"""
    h = w * asp; q = np.array([(-ax[0] * w, ax[1] * h, 0), ((1 - ax[0]) * w, ax[1] * h, 0), ((1 - ax[0]) * w, -(1 - ax[1]) * h, 0), (-ax[0] * w, -(1 - ax[1]) * h, 0)]); return q @ R3(yaw, pitch, roll).T + np.array(c, float)
def asp(name): q = _t[name][0]; return q.shape[0] / q.shape[1]
def _warp(name, C, v, part=None):
    p, d = v.px(C)
    if d.min() < .03: return None
    x0, y0 = np.floor(p.min(0)).astype(int) - 1; x1, y1 = np.ceil(p.max(0)).astype(int) + 2; x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    if x1 <= x0 or y1 <= y0: return None
    a = _t[name][0]; pw = max(np.linalg.norm(p[1] - p[0]), np.linalg.norm(p[2] - p[3])); u0, u1 = part or (0, 1); r = a.shape[1] * (u1 - u0) / max(pw, 1); k = max(0, min(6, int(math.floor(math.log2(max(r, 1)) + .35)))); a = mip(name, k); h, w = a.shape[:2]; S = np.float32([(u0 * w, 0), (u1 * w, 0), (u1 * w, h), (u0 * w, h)]); M = cv2.getPerspectiveTransform(S, np.float32(p - (x0, y0))); return cv2.warpPerspective(a, M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0)), x0, y0, x1, y1
def draw(im, name, C, v, shade=1.0, alpha=1.0, tint=None, part=None):
    q = _warp(name, C, v, part)
    if q is None: return im
    a, x0, y0, x1, y1 = q; r = im[y0:y1, x0:x1]; f = a.astype(np.float32) * (alpha / 255); c = f[..., :3] * shade
    if tint is not None: c = c * np.asarray(tint, np.float32)
    im[y0:y1, x0:x1] = r * (1 - f[..., 3:]) + c; return im
def shadow(im, name, C, v, off=(.03, -.045, 0), blur=22, dark=.55, part=None):
    """soft shadow of a cut-out on what is behind it"""
    q = _warp(name, C + np.array(off, float), v, part)
    if q is None: return im
    a, x0, y0, x1, y1 = q; m = int(blur * 2.2); X0, Y0, X1, Y1 = max(0, x0 - m), max(0, y0 - m), min(W, x1 + m), min(H, y1 + m); b = np.zeros((Y1 - Y0, X1 - X0), np.uint8); b[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0] = a[..., 3]; s_ = cv2.resize(b, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA); s_ = cv2.resize(cv2.GaussianBlur(s_, (0, 0), max(.6, blur / 4)), (X1 - X0, Y1 - Y0)); im[Y0:Y1, X0:X1] *= 1 - (s_.astype(np.float32) * (dark / 255))[..., None]; return im
def sheet3(im, name, c, w, v, bend=.0, yaw=0, pitch=0, roll=0, n=9, light=(-.5, .5, 1), shade=1.0, curl=0.0, amb=.62):
    """a page of paper that is not flat: bend = belly in the middle, curl = the right edge comes up"""
    a = asp(name); h = w * a; Rm = R3(yaw, pitch, roll); L = np.array(light, float); L /= np.linalg.norm(L); u = np.linspace(0, 1, n + 1); z = bend * w * np.sin(math.pi * u) + curl * w * np.maximum(0, (u - .55) / .45) ** 2; P = np.stack([(u - .5) * w, np.zeros(n + 1), z], 1)
    for i in range(n):
        e = .0025; q = np.array([P[i] + (0, h / 2, 0), P[i + 1] + (0, h / 2, 0), P[i + 1] - (0, h / 2, 0), P[i] - (0, h / 2, 0)]); q[1:3, 0] += e * w * (i < n - 1); t_ = P[i + 1] - P[i]; nn = Rm @ np.array([-t_[2], 0, t_[0]]); nn /= np.linalg.norm(nn); k = amb + (1 - amb) * max(0, float(nn @ L)) * 1.15; im = draw(im, name, q @ Rm.T + np.array(c, float), v, shade=shade * k, part=(u[i], u[i + 1] + (e if i < n - 1 else 0)))
    return im
def blurx(im, r, ang=0):
    """motion blur of the camera (r pixels)"""
    r = int(r)
    if r < 3: return im
    k = np.zeros((r, r), np.float32); c = (r - 1) / 2; a = math.radians(ang); cv2.line(k, (int(round(c - c * math.cos(a))), int(round(c - c * math.sin(a)))), (int(round(c + c * math.cos(a))), int(round(c + c * math.sin(a)))), 1.0, 1); k /= k.sum(); s_ = cv2.resize(im, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA); k2 = cv2.resize(k, (max(3, r // 2 | 1),) * 2, interpolation=cv2.INTER_AREA); k2 /= k2.sum(); return cv2.resize(cv2.filter2D(s_, -1, k2), (W, H))
def zoomblur(im, amt, cx=.5, cy=.5, n=5):
    if amt < .004: return im
    s_ = cv2.resize(im, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA); h, w = s_.shape[:2]; o = s_.copy()
    for i in range(1, n): k = 1 + amt * i / (n - 1); o += cv2.warpAffine(s_, np.float32([[k, 0, w * cx * (1 - k)], [0, k, h * cy * (1 - k)]]), (w, h), borderMode=cv2.BORDER_REPLICATE)
    return cv2.resize(o / n, (W, H))
def lamp(im, x, y, r, dark=.25, col=(1.0, .95, .84)):
    """light of a lamp on the scene (x, y, r in parts of the width / height)"""
    X, Y = grid(H, W); d = ((X / W - x) / r) ** 2 + ((Y / W - y * H / W) / r) ** 2; g = (dark + (1 - dark) * np.exp(-d * .9))[..., None].astype(np.float32); return im * g * np.array(col, np.float32)
def dust(im, t, n=60, seed=1, amt=.55, v=(.02, -.03)):
    r = np.random.RandomState(seed); P = r.rand(n, 4)
    for x, y, z, k in P:
        X = ((x + v[0] * t * (1 + z)) % 1) * W + 18 * math.sin(t * 1.7 + k * 9); Y = ((y + v[1] * t * (1 + z)) % 1) * H; q = 1.5 + 5 * z ** 3; im = cv2.circle(im, (int(X), int(Y)), int(q), tuple(float(c) for c in np.array((1, .96, .86)) * (.35 + amt * k)), -1, cv2.LINE_AA)
    return im
def sweep(im, u, wd=.16, amt=.35, ang=22):
    """band of light that runs over the picture, u 0..1"""
    X, Y = grid(H, W); d = (X / W + (Y / H - .5) * math.tan(math.radians(ang)) * 1.6 - (-.5 + 2.0 * u)) / wd; g = (amt * np.exp(-d * d))[..., None]; return im + (1 - im) * g * .55 + im * g * .35
def web(im, pts, wd=9, col='#ffffff', fr=0, seed=0):
    """a thick thread with thin side threads, ink on both sides. pts in pixels"""
    p = np.array(pts, float); r = np.random.RandomState(seed); m = np.zeros((H, W), np.uint8); m2 = np.zeros((H, W), np.uint8); q = (p * 8).astype(np.int32); cv2.polylines(m, [q], False, 255, int(wd * 2.0), cv2.LINE_AA, 3); cv2.polylines(m2, [q], False, 255, max(1, int(wd)), cv2.LINE_AA, 3); L = np.linspace(0, 1, 60); X = np.interp(L * (len(p) - 1), range(len(p)), p[:, 0]); Y = np.interp(L * (len(p) - 1), range(len(p)), p[:, 1])
    for k in range(3): ph = r.uniform(0, 6); a = wd * (1.3 + k * .5); s_ = np.stack([X + a * np.sin(L * (9 + 3 * k) + ph + fr * .4), Y + a * np.cos(L * (11 + 2 * k) + ph)], 1); cv2.polylines(m, [(s_ * 8).astype(np.int32)], False, 255, 5, cv2.LINE_AA, 3); cv2.polylines(m2, [(s_ * 8).astype(np.int32)], False, 255, 2, cv2.LINE_AA, 3)
    a, b = [(z.astype(np.float32) / 255)[..., None] for z in (m, m2)]; im = im * (1 - a) + np.float32((.03, .02, .06)) * a; return im * (1 - b) + rgb(col) * b
def inq(C, u, v): """point of a flat picture, u v = 0..1"""; return (C[0] * (1 - u) + C[1] * u) * (1 - v) + (C[3] * (1 - u) + C[2] * u) * v
def sub(C, u0, v0, u1, v1): return np.array([inq(C, u0, v0), inq(C, u1, v0), inq(C, u1, v1), inq(C, u0, v1)])
def lift(C, d, k=1.0, at=None): """the same picture closer to the viewer (d) and bigger (k)"""; m = C.mean(0) if at is None else at; n = np.cross(C[1] - C[0], C[0] - C[3]); n = n / np.linalg.norm(n); return m + (C - m) * k + n * d
def marker(im, C, u0, v0, u1, v1, k, v, col='#ffe600'):
    """yellow text marker over a line of the page, k = how far it is"""
    if k <= 0: return im
    p, d = v.px(sub(C, u0, v0, u0 + (u1 - u0) * min(1, k), v1)); m = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(m, (p * 8).astype(np.int32), 255, cv2.LINE_AA, 3); f = (m.astype(np.float32) / 255 * .92)[..., None]; return im * (1 - f) + im * f * np.float32(rgb(col))
def label(text, size=120, w=None, seed=2):
    """stamp on a torn piece of white paper"""
    k = ('lab', text, size)
    if k not in _t:
        st = LT.stamp(text, size, seed=seed); h, w_ = st.shape[:2]; m = 26; r = np.random.RandomState(seed); Hh, Ww = h + 2 * m, w_ + 2 * m; pts = [(x, m * .35 + r.uniform(-4, 4)) for x in np.linspace(6, Ww - 6, 40)] + [(Ww - 6 + r.uniform(-4, 4), y) for y in np.linspace(m * .4, Hh - m * .4, 14)] + [(x, Hh - m * .35 + r.uniform(-4, 4)) for x in np.linspace(Ww - 6, 6, 40)] + [(6 + r.uniform(-4, 4), y) for y in np.linspace(Hh - m * .4, m * .4, 14)]
        a = np.zeros((Hh, Ww), np.uint8); cv2.fillPoly(a, [np.int32(np.array(pts) * 8)], 255, cv2.LINE_AA, 3); al = (a.astype(np.float32) / 255)[..., None]; base = np.ones((Hh, Ww, 3), np.float32) * np.float32((1, .985, .94)); q = st[..., 3:]; base[m:m + h, m:m + w_] = base[m:m + h, m:m + w_] * (1 - q) + st[..., :3]; sh = np.zeros((Hh + 40, Ww + 40), np.float32); sh[24:24 + Hh, 24:24 + Ww] = al[..., 0]; sh = cv2.GaussianBlur(sh, (0, 0), 8) * .55; o = np.zeros((Hh + 40, Ww + 40, 4), np.float32); o[..., 3] = sh; o[12:12 + Hh, 12:12 + Ww] = o[12:12 + Hh, 12:12 + Ww] * (1 - al) + np.dstack([base * al, al]); _t[k] = o
    return _t[k]
PAGE = lambda f, box=None, up=2.0, **q: (lambda: tex(clean(f, box, up=up, **q)))
CUT = lambda n, e=12: (lambda: tex(figure(n), edge=e))
def flat(c, h=H, w=W): return np.broadcast_to(np.float32(rgb(c)), (h, w, 3)).copy()
_b = {}
def keep(k, fn):
    if k not in _b: _b[k] = fn().astype(np.float32)
    return _b[k].copy()
# ================================================================ P02: in 1941, 21 years before Spider-Man
A2, B2 = .66, 1.20
def P02(i, t):
    if t < A2:
        bg = keep('p02a', lambda: halft(rays(grad(H, W, '#ff6a24', '#c9170f'), .40, .42, '#ff9a34', 24, 4, 0, .55), '#a30d12', np.clip(grid(H, W)[1] / H * 1.3 - .62, 0, 1), 22)); im = LT.place(bg * 0, np.dstack([bg, np.ones((H, W), np.float32)]), W / 2, H / 2, 1.08 + .10 * t, t * 9)
        T('hand', CUT('hand', 16)); T('capt', PAGE('eagle2/p54.jpg', (564, 391, 981, 473), 2.8)); v = View((.03 * math.sin(t * 3), .01, 1.4 - .16 * t), yaw=-3 + 5 * t); e = back(t / .24, 1.1); C = quad((-.60 - 1.25 * (1 - e), .16, .16), 1.20, asp('hand'), yaw=-16 + 14 * t, pitch=4, roll=-5 + 5 * e + 2 * t, ax=(0, .5)); im = shadow(im, 'hand', C, v, (.07, -.09, -.16), 34, .55); im = draw(im, 'hand', C, v)
        k = np.clip((t - .20) / .10, 0, 1)
        if k > 0:
            p, _ = v.px(np.array([inq(C, .435, .53)])); a = p[0]; b = np.array([W * 1.25, H * .02]); u = np.linspace(0, k, 12); pts = a + (b - a) * u[:, None]; pts[:, 1] += 46 * np.sin(u * math.pi) * (1 + .3 * math.sin(t * 40)); im = web(im, pts, 11, fr=i); im = LT.place(im, LT.word('FSSHT!', 168, fill='#ffffff', low='#bfe9ff', shadow='#3a1a8c'), W * .60, H * .205, 1.0 + .5 * math.exp(-(t - .20) * 22), 22)
        q = eout((t - .10) / .20); D = quad((.045, -.43 - .9 * (1 - q), .20), .82, asp('capt'), yaw=5, pitch=-6, roll=-2.5 + 5 * (1 - q)); im = shadow(im, 'capt', D, v, (.02, -.03, -.05), 16, .5); im = draw(im, 'capt', D, v); im = marker(im, D, .02, .33, .97, .55, (t - .30) / .16, v); im = marker(im, D, .02, .10, .97, .32, (t - .22) / .12, v)
        im = LT.slam(im, label('SEPT 1941', 118), t - .34, W * .62, H * .085 + 60, rot=5, big=2.6, shake=18)
        return zoomblur(im, 0) if t < A2 - .085 else blurx(im, 90 + 900 * (t - A2 + .085), 8)
    if t < B2:
        u = t - A2; im = keep('p02b', lambda: rays(grad(H, W, '#0b3a86', '#04122e'), .5, .3, '#1862c4', 20, 7)); T('glue', PAGE('eagle2/p54.jpg', (313, 45, 556, 474), 4.2)); e = eout(u / .16); z = 1.36 - .14 * eout(u / .3); v = View((-.085 + .03 * u, .22 - .10 * sm(.10, .54, u), z), yaw=-5 + 8 * u, pitch=2 - 4 * u, roll=2 - 4 * u); C = quad((.9 * (1 - e), 0, 0), .98, asp('glue'), roll=1.5); im = shadow(im, 'glue', C, v, (.05, -.06, -.1), 30, .7); im = draw(im, 'glue', C, v); im = marker(im, C, .05, .112, .93, .155, (u - .10) / .10, v); im = marker(im, C, .05, .155, .93, .200, (u - .18) / .10, v); im = marker(im, C, .30, .200, .62, .243, (u - .27) / .06, v); im = sweep(im, u / .5, amt=.25)
        return blurx(im, 120 * (1 - e) ** 2 + (900 * (t - B2 + .07) if t > B2 - .07 else 0), 0)
    u = t - B2; bg = keep('p02c', lambda: halft(rays(grad(H, W, '#3b0f66', '#b01244'), .46, .30, '#6a1a8c', 26, 9, 0, .7), '#25063f', np.clip(grid(H, W)[1] / H * 1.5 - .85, 0, 1), 24)); im = LT.place(bg * 0, np.dstack([bg, np.ones((H, W), np.float32)]), W / 2, H / 2, 1.10 + .06 * u, -5 * u); T('sq', CUT('sq', 12)); v = View((0, 0, 1.4 - .10 * u)); e = back(u / .22, 1.4); C = quad((-.135, -.95 - .9 * (1 - e), .10), .84, asp('sq'), yaw=12 - 14 * u, pitch=-3, roll=2 * math.sin(u * 5), ax=(.5, 1)); im = shadow(im, 'sq', C, v, (.09, -.03, -.12), 40, .6); im = draw(im, 'sq', C, v)
    yr = 1941 + int(round(21 * sm(.10, .62, u))); im = LT.place(im, LT.word(str(yr), 330, fill='#ffffff', low='#ffd22e', shadow='#d11a2a', skew=.08), W * .46, H * .15, 1 + .06 * math.sin(u * 70) * (u < .62) + .14 * math.exp(-max(0, u - .62) * 16) * (u >= .62), 3); im = LT.slam(im, LT.boom('+21 YEARS', 104, seed=6), u - .60, W * .685, H * .283, rot=6, big=2.6, shake=20); im = LT.slam(im, LT.box('MARVEL: 1962', 66, fill='#ffffff'), u - .80, W * .665, H * .372, rot=-3, big=2.0, shake=8, flash=False); return blurx(im, 110 * (1 - eout(u / .12)) ** 2, 0) if u < .12 else im
# ================================================================ P03: she is not the only one - a tunnel of old comics
COV = ['covers/f03.jpg', 'covers/f13.jpg', 'covers/f16.jpg', 'yankee1/p43.jpg', 'covers/f12.jpg', 'yankee1/p18.jpg', 'stars3/p58.jpg', 'stars3/p27.jpg', 'stars3/p36.jpg', 'stars3/p44.jpg', 'covers/f03.jpg', 'stars3/p20.jpg', 'stars3/p03.jpg', 'stars3/p33.jpg', 'eagle2/p53.jpg', 'weird4/p02.jpg', 'covers/f16.jpg']
def P03(i, t):
    r = np.random.RandomState(12); N = 46; dur = 1.75
    for k, f in enumerate(COV): T('c%d' % k, PAGE(f, None, .30 if f.startswith('weird') else .62, den=0))
    q = t / dur; z = 1.4 - 1.2 * q - 13.5 * ein(q, 2.3); sp = 1.2 + 13.5 * 2.3 * q ** 1.3; v = View((.10 * math.sin(q * 5), .06 * math.cos(q * 4), z), yaw=4 * math.sin(q * 6), roll=26 * q * q); X, Y = grid(H, W); im = keep('p03', lambda: flat('#0a0612') + rgb('#5a1a6a') * np.exp(-(((X / W - .5) * 2.2) ** 2 + ((Y / H - .5) * 2.2) ** 2))[..., None] * .8); L = []
    for k in range(N): a = k * 2.399 + r.uniform(-.3, .3); R = r.uniform(.62, .92); zz = .35 - k * .30 + r.uniform(-.1, .1); L.append((zz, a, R, k))
    for zz, a, R, k in sorted(L):
        d = z - zz
        if d < .10 or d > 9: continue
        x, y = R * math.cos(a) * .82, R * math.sin(a) * 1.25; w = .62 + .16 * (k % 3); C = quad((x, y, zz), w, asp('c%d' % (k % len(COV))), yaw=-math.cos(a) * 42 + 8 * math.sin(t * 5 + k), pitch=math.sin(a) * 34, roll=r.uniform(-1, 1) * 14 + 6 * math.sin(k + t * 4)); im = draw(im, 'c%d' % (k % len(COV)), C, v, shade=min(1.06, .10 + 1.35 * math.exp(-d * .42)))
    im = zoomblur(im, .03 + .15 * q ** 2, .5, .5, 11); im = dust(im, t * 6, 50, 4, .7, (.0, .0)); f = sm(.86, 1.02, q); return im * (1 - f) * (1 + .10 * math.exp(-t * 18))
if __name__ == '__main__' and sys.argv[1:] == ['look']:
    A = clean('eagle2/p54.jpg', up=1.0); B = clean('eagle2/p51.jpg', up=1.0); C = clean('eagle2/p53.jpg', up=1.0); D = clean('eagle2/p57.jpg', up=1.0); h = 1400; cv2.imwrite('/home/claude/p44/t/pages_a.jpg', np.hstack([cv2.resize(q, (1020, h)) for q in (A, B)]), [1, 90]); cv2.imwrite('/home/claude/p44/t/pages_b.jpg', np.hstack([cv2.resize(q, (1020, h)) for q in (C, D)]), [1, 90])
    A = clean('smash1/p00.jpg', up=1.0); B = clean('stars3/p27.jpg', up=1.0); C = clean('weird4/p02.jpg', up=.42); D = clean('weird4/p04.jpg', up=.42); print([q.shape for q in (A, B, C, D)]); cv2.imwrite('/home/claude/p44/t/pages_c.jpg', np.hstack([cv2.resize(q, (1020, h), interpolation=cv2.INTER_AREA) for q in (A, B)]), [1, 90]); cv2.imwrite('/home/claude/p44/t/pages_d.jpg', np.hstack([cv2.resize(q, (1020, h), interpolation=cv2.INTER_AREA) for q in (C, D)]), [1, 90])
# ================================================================ P04: Iron Man 1939, the cover with the robot and the gorilla
RB = (287, 590, 1192, 1628)                                                                                      # the part of the cover without the round portraits
def hole(f, box, up, figs, r=9):
    """page with the figure taken out (paper behind it filled), for the moment when it leans out"""
    a = clean(f, box, up=up, **figs[1]); m = np.zeros(a.shape[:2], np.uint8)
    for n in figs[0]: al = figure(n)[..., 3]; b = BX[n]; x0, y0 = int((b[0] - box[0]) * up), int((b[1] - box[1]) * up); w, h = int((b[2] - b[0]) * up), int((b[3] - b[1]) * up); q = cv2.resize(al, (w, h)); X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(a.shape[1], x0 + w), min(a.shape[0], y0 + h); m[Y0:Y1, X0:X1] = np.maximum(m[Y0:Y1, X0:X1], q[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0])
    k = .2; s_ = cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); ms = (cv2.dilate(cv2.resize(m, (s_.shape[1], s_.shape[0])), np.ones((5, 5), np.uint8)) > 20).astype(np.uint8) * 255; f_ = cv2.resize(cv2.inpaint(s_, ms, 4, cv2.INPAINT_TELEA), (a.shape[1], a.shape[0]), interpolation=cv2.INTER_CUBIC); g = cv2.GaussianBlur(cv2.dilate(m, np.ones((r, r), np.uint8)), (0, 0), 2).astype(np.float32)[..., None] / 255; return (a * (1 - g) + f_ * g).astype(np.uint8), m
def onpage(C, n, box): b = BX[n]; return sub(C, (b[0] - box[0]) / (box[2] - box[0]), (b[1] - box[1]) / (box[3] - box[1]), (b[2] - box[0]) / (box[2] - box[0]), (b[3] - box[1]) / (box[3] - box[1]))
def P04(i, t):
    A = .42; T('desk', lambda: tex((np.clip(noise(700, 500, 60, 3, 4)[..., None] * 14 + np.float32((52, 40, 24)), 0, 255)).astype(np.uint8)))
    if t < A:
        T('smtop', PAGE('smash1/p00.jpg', (0, 0, 1200, 588), 1.9, sat=1.2)); im = keep('p04a', lambda: rays(grad(H, W, '#141b3a', '#05060e'), .5, .42, '#233066', 20, 3)); e = eout(t / .14); u = t / A; v = View((.02 * u, .08 - .30 * ein(u, 3), 1.38 - .14 * u), yaw=7 - 9 * u, pitch=7 - 9 * u, roll=-5 + 5 * u); C = quad((0, .12 + 1.0 * (1 - e), 0), .97, asp('smtop'), roll=-3); im = shadow(im, 'smtop', C, v, (.04, -.06, -.1), 34, .7); im = sheet3(im, 'smtop', (0, .12 + 1.0 * (1 - e), 0), .97, v, bend=.05 * (1.4 - u), roll=-3, amb=.7)
        c1 = .955 - .5; im = sweep(im, u * 1.2, amt=.3); im = LT.slam(im, label('10 CENTS', 92, seed=4), t - .13, W * .60, H * .745, rot=-6, big=2.2, shake=12); return blurx(im, 700 * (t - A + .07) if t > A - .07 else 0, 90)
    u = t - A
    if 'smh' not in _t: _t['smh'] = [tex(hole('smash1/p00.jpg', RB, 1.6, (('rob',), dict(sat=1.15)))[0])]
    T('rob', CUT('rob', 9)); im = keep('p04b', lambda: rays(grad(H, W, '#5a1408', '#170504'), .5, .45, '#a5300e', 22, 5)); e = eout(u / .16); g = back((u - .05) / .30, 1.3); w = 1.24; v = View((-.15 + .05 * u, -.02 + .05 * u, 1.40 - .16 * u - .30 * ein((u - .95) / .45, 2)), yaw=9 - 14 * sm(0, 1.0, u), pitch=-3 + 5 * u, roll=-3 + 4 * u); C = quad((.02, .02 - .5 * (1 - e), 0), w, asp('smh'), roll=1.5); im = sheet3(im, 'smh', (.02, .02 - .5 * (1 - e), 0), w, v, bend=.03, roll=1.5, amb=.72, shade=.92); R_ = lift(onpage(C, 'rob', RB), .02 + .20 * g + .03 * math.sin(u * 6), 1.0 + .07 * g); im = shadow(im, 'rob', R_, v, (.07, -.05, -.15), 34, .62 * g); im = draw(im, 'rob', R_, v, shade=1.0 + .10 * g); im = sweep(im, (u - .2) / .8, amt=.30); im = LT.name_card(im, u - .06, 'IRON MAN', 'AUG 1939', '1963', t2=.50, y=.56); return blurx(im, 160 * (1 - e) ** 2, 90)
# ================================================================ P05: Thor 1940
def P05(i, t):
    T('glove', CUT('glove', 11)); T('letters', CUT('letters', 10))
    if 'bust' not in _t: a = figure('thor').copy(); y = int((852 - BX['thor'][1]) * .8); a[y:, :, 3] = 0; a = a[:y + 4]; a[:, int((2104 - BX['thor'][0]) * .8):, 3] = 0; a = a[:, :int((2110 - BX['thor'][0]) * .8)]; _t['bust'] = [tex(a, edge=9)]
    fl = 1.0 if i in (0, 1, 7, 8, 13) else 0.0; im = keep('p05', lambda: halft(rays(grad(H, W, '#0a5ae0', '#062a86'), .52, .30, '#f0714a', 13, 21, 0, 1.0, .04), '#04184f', np.clip(grid(H, W)[1] / H * 1.6 - .80, 0, 1), 26)); im = LT.place(im * 0, np.dstack([im, np.ones((H, W), np.float32)]), W / 2, H / 2, 1.10 + .10 * t, 8 * t); im = im * (1 - .55 * fl) + .55 * fl if fl else im; e = back(t / .16, 1.5); v = View((0, 0, 1.4 - .12 * t), roll=1.5 * math.sin(t * 9))
    B = quad((.045, -.05 - .6 * (1 - e), .06), 1.08, asp('bust'), yaw=-10 + 12 * t, ax=(.60, 1)); im = shadow(im, 'bust', B, v, (.05, -.05, -.06), 30, .55); im = draw(im, 'bust', B, v); g = back((t - .04) / .18, 1.8); G = quad((-.255 - .5 * (1 - g), .30 - .9 * (1 - g), .20 + .10 * t), .60, asp('glove'), yaw=10, roll=-14 + 14 * g + 5 * math.sin(t * 8)); L = quad((-.01, -.16, .14), .86, asp('letters'), roll=2.5); q = np.clip((t - .10) / .12, 0, 1); im = shadow(im, 'glove', G, v, (.05, -.07, -.10), 30, .55); im = draw(im, 'glove', G, v)
    if q > 0: L = lift(L, .9 * (1 - q) ** 2, 1 + 1.4 * (1 - q) ** 2); im = shadow(im, 'letters', L, v, (.03, -.04, -.04), 18, .6); im = draw(im, 'letters', L, v)
    im = LT.slam(im, LT.box('1940', 96), t - .20, W * .20, H * .505, rot=4, big=2.2, shake=12); im = LT.slam(im, LT.box('MARVEL: 1962', 66, fill='#ffffff'), t - .42, W * .60, H * .672, rot=-3, big=2.0, shake=10, flash=False); return blurx(im, 200 * (1 - eout(t / .10)) ** 2, 90)
# ================================================================ P06: Black Panther 1941 - one story, then he was gone
PP = (40, 40, 1005, 1470); GONE = 1.98
def P06(i, t):
    if 'ppage' not in _t:
        a, m = hole('stars3/p27.jpg', PP, 1.5, (('pan',), dict(sat=1.2))); _t['ppage'] = [tex(clean('stars3/p27.jpg', PP, up=1.5, sat=1.2))]; wh = np.float32((244, 250, 253)); q = cv2.GaussianBlur(cv2.dilate(m, np.ones((5, 5), np.uint8)), (0, 0), 1.2).astype(np.float32)[..., None] / 255; ed = cv2.GaussianBlur(cv2.morphologyEx((m > 127).astype(np.uint8) * 255, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)), (0, 0), 2.2).astype(np.float32)[..., None] / 255; full = clean('stars3/p27.jpg', PP, up=1.5, sat=1.2); _t['pempty'] = [tex((full * (1 - q) + wh * (1 - .16 * ed) * q).astype(np.uint8))]
    T('pan', CUT('pan', 0)); T('pan2', CUT('pan', 11)); w = .98; gone = sm(GONE - .02, GONE + .42, t); im = keep('p06', lambda: flat('#1a1420') + rgb('#3c2a4a') * np.exp(-((grid(H, W)[0] / W - .5) ** 2 * 5 + (grid(H, W)[1] / H - .4) ** 2 * 5))[..., None]); u = t
    v = View((.02 - .05 * u + .02 * math.sin(u * 2), -.07 + .09 * sm(0, 1.0, u) + .10 * sm(GONE + .15, 3.75, t), 1.30 - .05 * u - .36 * sm(GONE + .15, 3.75, t)), yaw=-6 + 8 * sm(0, 1.2, u) - 3 * gone, pitch=4 - 4 * sm(0, 1.0, u), roll=4 - 5 * sm(0, 1.2, u) + 2.5 * gone); e = eout(u / .16); c = (0, -.02 - .18 * (1 - e), 0); C = quad(c, w, asp('ppage'), roll=-1.5); im = shadow(im, 'ppage', C, v, (.05, -.05, -.08), 36, .7); im = sheet3(im, 'ppage' if t < .12 else 'pempty', c, w, v, bend=.035, roll=-1.5, amb=.74, shade=1.0 - .16 * gone)
    if t >= .12:
        F = onpage(C, 'pan', PP); g = back((t - .12) / .34, 1.2); P_ = lift(F, .02 + (.17 + .02 * math.sin(t * 5)) * g, 1 + .10 * g)
        if gone < 1:
            q = _warp('pan2', P_, v)
            if q is not None:                                                                                   # he turns to ink and flakes that are blown away to the right
                a, x0, y0, x1, y1 = q; h_, w_ = a.shape[:2]; X, Y = grid(h_, w_); n = noise(h_, w_, 30, 8, 3); front = gone * 1.55 - .28; k = (X / w_ * .8 + Y / h_ * .15 + n * .16); al = sm(front - .02, front + .05, 1 - k) if False else sm(front, front + .06, k + .0); d = np.clip(front + .10 - k, 0, .3) * (gone > 0); mx = (X - d * 520 * (1 + n)).astype(np.float32); my = (Y + d * 260 * n).astype(np.float32); b = cv2.remap(a, mx, my, cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0)); b = (b.astype(np.float32) * al[..., None]); im = shadow(im, 'pan2', P_, v, (.05, -.07, -.13), 34, .60 * g * (1 - gone)) if gone < .5 else im; r = im[y0:y1, x0:x1]; f = b / 255; im[y0:y1, x0:x1] = r * (1 - f[..., 3:]) + f[..., :3]
            if gone > 0:
                p, _ = v.px(P_); rs = np.random.RandomState(4); N = 260; U = rs.rand(N, 5); bx, by = p.min(0), p.max(0)
                for a_, b_, z, s_, ph in U:
                    t0 = GONE + .36 * a_; dt = t - t0
                    if 0 < dt < .75: x = bx[0] + a_ * (by[0] - bx[0]) + dt * (420 + 900 * z) + 40 * math.sin(ph * 9 + dt * 9); y = bx[1] + (.12 + .7 * b_) * (by[1] - bx[1]) - dt * 190 * (s_ - .2) + 420 * dt * dt * (ph - .5); q_ = (2 + 11 * s_ ** 2) * (1 - dt / .75); an = ph * 6 + dt * 12; pts = np.array([(math.cos(an + j * 2.1) * q_ * (1 + .7 * (j == 0)), math.sin(an + j * 2.1) * q_) for j in range(3)]) + (x, y); cv2.fillConvexPoly(im, (pts * 8).astype(np.int32), (.03, .03, .05) if s_ < .72 else (.72, .10, .10) if s_ < .86 else (.20, .42, .66), cv2.LINE_AA, 3)
    im = LT.slam(im, LT.box('JULY 1941', 92), t - .16, W * .285, H * .565, rot=4, big=2.4, shake=14, out=GONE - .20); im = LT.slam(im, LT.box('MARVEL: 1966', 70, fill='#ffffff'), t - .62, W * .60, H * .655, rot=-3, big=2.0, shake=10, flash=False, out=GONE - .54); dk = sm(GONE + .1, 3.10, t); im = lamp(im, .46, .40, .66 - .16 * dk, 1 - .80 * dk) if dk > 0 else im; im = dust(im, t, 40, 5, .4) if dk > .2 else im; return blurx(im, 60 * (1 - e) ** 2, 90)
# ================================================================ P10: not Marvel, every page is real, almost nobody knows
WALL = ['stars3/p%02d.jpg' % k for k in (3, 4, 5, 6, 7, 8, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 22, 23, 24, 25, 27, 28, 29, 30, 31, 32, 36, 37, 38, 39, 41, 43, 44, 45, 46, 47, 53, 55, 58, 59, 63, 64, 65, 66)] + ['smash1/p%02d.jpg' % k for k in (15, 16, 17, 18, 27, 36, 37, 38, 41, 43, 44, 60, 61, 62, 63, 64, 65, 66)] + ['eagle2/p%02d.jpg' % k for k in (52, 53, 54, 55, 56, 57)] + ['covers/%s.jpg' % k for k in ('f03', 'f12', 'f13', 'f16')] + ['weird4/p02.jpg', 'yankee1/p18.jpg', 'yankee1/p19.jpg', 'yankee1/p24.jpg', 'yankee1/p43.jpg', 'yankee1/p44.jpg']
NC, NR, PWX = 13, 15, .43
def wall():
    p = CC + 'wall.jpg'
    if os.path.exists(p): return cv2.imread(p)
    tw, th = 190, 262; cw, ch = 186, 256; r = np.random.RandomState(5); im = np.full((NR * ch, NC * cw, 3), (26, 18, 20), np.uint8); th_ = []
    for f in WALL:
        a = cv2.imread(IA + f, cv2.IMREAD_REDUCED_COLOR_2)
        if a is None: continue
        q = cv2.resize(a, (tw, th), interpolation=cv2.INTER_AREA).astype(np.float32); pw = np.array([np.percentile(q[..., c], 96) for c in range(3)]); q = np.clip(q / np.maximum(pw, 60) * (238, 247, 252), 0, 255); g = q.mean(-1, keepdims=True); th_.append(np.clip(g + (q - g) * 1.15, 0, 255).astype(np.uint8))
    o = []
    while len(o) < NC * NR: o += list(r.permutation(len(th_)))
    for k in range(NC * NR):
        x, y = (k % NC) * cw + cw / 2 + r.uniform(-4, 4), (k // NC) * ch + ch / 2 + r.uniform(-4, 4); M = cv2.getRotationMatrix2D((tw / 2, th / 2), r.uniform(-2.6, 2.6), .97); M[:, 2] += (x - tw / 2, y - th / 2); a = cv2.warpAffine(np.full((th, tw), 255, np.uint8), M, (im.shape[1], im.shape[0])); X0, Y0, X1, Y1 = int(max(0, x - tw)), int(max(0, y - th)), int(min(im.shape[1], x + tw)), int(min(im.shape[0], y + th)); b = cv2.warpAffine(th_[o[k]], M, (im.shape[1], im.shape[0]), flags=cv2.INTER_AREA)[Y0:Y1, X0:X1]; a = a[Y0:Y1, X0:X1]; sh = cv2.GaussianBlur(cv2.warpAffine(a, np.float32([[1, 0, 5], [0, 1, 7]]), (a.shape[1], a.shape[0])), (0, 0), 6).astype(np.float32)[..., None] / 255 * .7; R_ = im[Y0:Y1, X0:X1].astype(np.float32) * (1 - sh); f = a.astype(np.float32)[..., None] / 255; im[Y0:Y1, X0:X1] = (R_ * (1 - f) + b * f).astype(np.uint8)
    cv2.imwrite(p, im, [1, 95]); return im
def ground(im, name, v, xr, zr, shade):
    """the table: only the part in front of the camera, so nothing is behind it"""
    a = _t[name][0]; h, w = a.shape[:2]; zn = min(zr[1], v.p[2] - .46); P = np.array([(xr[0], FY, zr[0]), (xr[1], FY, zr[0]), (v.p[0] + 1.25, FY, zn), (v.p[0] - 1.25, FY, zn)]); p, d = v.px(P)
    if d.min() < .03: return im
    S = np.float32([((x - xr[0]) / (xr[1] - xr[0]) * w, (z - zr[0]) / (zr[1] - zr[0]) * h) for x, _, z in P]); y0 = int(max(0, p[:, 1].min() - 1))
    if y0 >= H: return im
    q = cv2.warpPerspective(a[..., :3], cv2.getPerspectiveTransform(S, np.float32(p - (0, y0))), (W, H - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32) / 255 * shade; Y = np.linspace(0, 1, H - y0, dtype=np.float32)[:, None, None]; m = np.zeros((H - y0, W), np.uint8); cv2.fillConvexPoly(m, np.int32(np.clip(p - (0, y0), -30000, 30000)), 1); m = m[..., None].astype(np.float32); im[y0:] = im[y0:] * (1 - m) + q * (1.12 - .5 * Y) * m; return im
STAND = [('sq', -.60, .02, 1.16, 6), ('rob', -.10, -.34, 1.04, -4), ('throw', .46, .06, 1.12, 4), ('pan', 1.00, -.26, 1.10, -6)]
FY = -.74
def stand(im, n, x, z, h, yaw, v, t, light=1.0, wob_=0.0, fly=1.0):
    """a paper figure on the table: shadow on the table, a small paper foot, the figure"""
    T(n, CUT(n, 12)); a = asp(n); w = h / a; C = quad((x, FY + (1 - fly) * 1.6, z), w, a, yaw=yaw + wob_, roll=1.2 * math.sin(t * 2.3 + x * 5) * .6, ax=(.5, 1)); G = C.copy(); k = (C[0] - C[3]); G[0] = C[3] + np.array((.30, 0, -.62)) * h * .8; G[1] = C[2] + np.array((.30, 0, -.62)) * h * .8; G[:, 1] = FY + .004; q = _warp(n, G, v)
    if q is not None and fly > .5: b, x0, y0, x1, y1 = q; m = cv2.GaussianBlur(b[..., 3], (0, 0), 7).astype(np.float32)[..., None] / 255; im[y0:y1, x0:x1] *= 1 - .62 * m * fly
    f = np.array([(x - w * .16, FY + .10, z - .012), (x + w * .16, FY + .10, z - .012), (x + w * .20, FY, z + .10), (x - w * .20, FY, z + .10)]); return draw(im, n, C, v, shade=light)
def P10(i, t):
    if 'wall' not in _t: _t['wall'] = [tex(wall())]
    if 'floor' not in _t: q = np.clip(noise(1200, 900, 160, 9, 3)[..., None] * 6 + np.float32((34, 40, 62)), 0, 255); q *= (1 - .55 * (np.abs((np.arange(900) % 150) - 75) > 73))[None, :, None]; _t['floor'] = [tex(q.astype(np.uint8))]
    a = sm(0, 1.72, t); b = sm(1.66, 3.05, t); c = sm(3.6, 5.6, t); x = lerp(-.62, .86, a) * (1 - b) + .20 * b; z = lerp(1.18, 1.42, sm(0, .5, t)) * (1 - b) + 5.35 * b - 1.25 * c; y = lerp(-.16, -.10, a) * (1 - b) + 2.55 * b - .95 * c; v = View((x, y, z), yaw=lerp(-9, 9, a) * (1 - b), pitch=0 * b - 3.0 * b, roll=(2.5 - 5 * a) * (1 - b)); im = flat('#0a0710'); ww = NC * PWX; wh = NR * PWX * 256 / 186; wz = -1.35; C = np.array([(.2 - ww / 2, FY + wh - .12, wz), (.2 + ww / 2, FY + wh - .12, wz), (.2 + ww / 2, FY - .12, wz), (.2 - ww / 2, FY - .12, wz)]); im = draw(im, 'wall', C, v, shade=1.0)
    r = np.random.RandomState(8); col, row = np.meshgrid(np.arange(NC), np.arange(NR)); px = (col - NC / 2 + .5) * PWX; py = (NR - row - .5) * PWX * 1.376; d = np.hypot(px * 1.25, py); rk = np.argsort(np.argsort(-(d + r.uniform(-.8, .8, d.shape)).ravel())).reshape(d.shape) / d.size; off = 3.12 + 1.62 * rk ** 1.15; e = t - off; g = np.where(e < 0, 1.0, np.where(e < .05, 1.65, .045)); g = g * np.where((e > .09) & (e < .13), 5.0, 1.0); amb = .46 + .34 * b; p, _ = v.px(C); M = cv2.getPerspectiveTransform(np.float32([(0, 0), (NC, 0), (NC, NR), (0, NR)]), np.float32(p)); gm = cv2.warpPerspective(cv2.resize(g.astype(np.float32), (NC * 8, NR * 8), interpolation=cv2.INTER_NEAREST), M @ np.diag([1 / 8, 1 / 8, 1]), (W, H), flags=cv2.INTER_LINEAR, borderValue=.05); im = im * (gm * amb)[..., None]
    dark = sm(3.1, 4.7, t); im = ground(im, 'floor', v, (-3.4, 3.8), (wz, 1.9), 1.15 - .45 * dark)
    fl = 1.0 if t < 4.92 else (.40 if i % 5 in (0, 1) else 1.0) if t < 5.22 else 1.0
    for k, (n, X, Z, h_, yw) in sorted(enumerate(STAND), key=lambda q: q[1][2]): im = stand(im, n, X, Z, h_, yw, v, t, light=(1.04 + .22 * dark) * fl, wob_=3 * math.sin(t * 1.9 + k))
    if dark > 0: q, _ = v.px(np.array([(.20, FY + .45, 0)])); im = lamp(im, q[0, 0] / W, q[0, 1] / H, .50, 1 - .95 * dark, (1.05, 1.05 - .06 * dark, 1.05 - .26 * dark)) * (1 if fl > .9 else .4 + .6 * fl)
    if dark > .05: cx, cy = q[0, 0], q[0, 1] + H * .055; X_, Y_ = grid(H, W); hw = 46 + (Y_ / cy) * W * .40; bm = np.clip(1 - np.abs(X_ - cx) / hw, 0, 1) ** .8 * np.clip((cy - Y_) / 90, 0, 1) * (.35 + .65 * Y_ / cy); im = im + (bm * .15 * dark * fl)[..., None] * np.float32((1.0, .88, .62))
    im = dust(im, t, 50, 3, .35); im = LT.slam(im, label('NOT MARVEL', 124, seed=7), t - 1.26, W * .475, H * .158, rot=6, big=3.0, shake=26, out=.92); dx, dy = LT.quake(t, 1.39, .016); im = np.roll(im, (int(dy * W), int(dx * W)), (0, 1)) if dx or dy else im; sp = 60 * math.sin(math.pi * np.clip((t - 1.7) / 1.2, 0, 1)) if 1.7 < t < 2.9 else 0; im = zoomblur(im, .0009 * sp, .5, .55, 7) if sp > 5 else im; return blurx(im, 200 * (1 - eout(t / .12)) ** 2, 0) if t < .12 else im
# ================================================================ P11: who copied who?
def sil(kind):
    """a dark shape of somebody nobody can recognise, with a question mark"""
    k = 'sil%d' % kind
    if k not in _t:
        w, h = 700, 980; S_ = LT.C.ImageSurface(LT.C.FORMAT_ARGB32, w, h); c = LT.C.Context(S_); c.set_line_join(LT.C.LINE_JOIN_ROUND)
        def body():
            c.new_path(); c.arc(350, 175, 112, 0, 6.2832); c.new_sub_path(); q = (.0, .10, -.06)[kind]; c.move_to(300, 262); c.curve_to(300, 330, 200 - 60 * q, 330, 120 - 200 * q, 372); c.curve_to(40 - 200 * q, 412, 30, 560, 18, 980); c.line_to(682, 980); c.curve_to(670, 560, 660 + 200 * q, 412, 580 + 200 * q, 372); c.curve_to(500 + 60 * q, 330, 400, 330, 400, 262); c.close_path()
        body(); c.set_source_rgb(1, 1, 1); c.set_line_width(40); c.stroke_preserve(); c.fill(); body(); g = LT.C.LinearGradient(0, 80, 0, 980); g.add_color_stop_rgb(0, .16, .07, .30); g.add_color_stop_rgb(1, .05, .02, .12); c.set_source(g); c.fill(); q = LT._np(S_); q = LT.place(q[..., :4].copy()[..., :3] * 1.0, LT.word('?', 470, fill='#ffe23a', low='#ff9d1c', shadow='#c4162a', rim=None), 350, 560) if False else q; m = LT.word('?', 430, fill='#ffe23a', low='#ff9d1c', shadow='#c4162a', rim=None); hh, ww = m.shape[:2]; y0, x0 = 600 - hh // 2, 350 - ww // 2; al = m[..., 3:]; y1 = min(h, y0 + hh); m, al = m[:y1 - y0], al[:y1 - y0]; q[y0:y1, x0:x0 + ww] = q[y0:y1, x0:x0 + ww] * (1 - al) + m; _t[k] = [np.ascontiguousarray((np.clip(q, 0, 1) * 255).astype(np.uint8))]
    return k
W1, W2, W3 = .60, .92, 1.34
def P11(i, t):
    X, Y = grid(H, W); end = 2.62; L_ = keep('p11l', lambda: halft(rays(grad(H, W, '#ffb21e', '#f2540f'), .22, .42, '#ffd75a', 22, 4, 0, .8), '#b32a0a', np.clip(Y / H * 1.5 - .85, 0, 1), 24)); R_ = keep('p11r', lambda: halft(rays(grad(H, W, '#2b1470', '#12062e'), .80, .42, '#4a22a8', 22, 8, 0, .8), '#07021a', np.clip(Y / H * 1.5 - .85, 0, 1), 24)); s_ = .5 + .30 * (1 - eout(t / .22)); cut_ = (X / W - (s_ + .10 * (.5 - Y / H) * 2)); m = sm(-.0012, .0012, cut_)[..., None]; im = L_ * (1 - m); im += R_ * m; hit = .045 * math.exp(-max(0, t - W1) * 9) * (t >= W1) + .045 * math.exp(-max(0, t - W2) * 9) * (t >= W2) + .06 * math.exp(-max(0, t - W3) * 8) * (t >= W3); v = View((.0, .0, 1.4 - .12 * t / 2.6 - hit * 1.6), roll=1.2 * math.sin(t * 2)); LF = im.copy()
    for k, (n, x, y, h_, r_) in enumerate((('rob', -.27, .30, .62, -5), ('throw', -.36, -.36, .74, 4), ('sq', -.10, -.44, .80, 5), ('pan', -.30, -.86, .78, -4))):
        T(n, CUT(n, 12)); e = back((t - .05 * k) / .24, 1.3); C = quad((x - 1.0 * (1 - e), y + .012 * math.sin(t * 5 + k), .04 + .05 * k), h_ / asp(n), asp(n), roll=r_ + 2 * math.sin(t * 3 + k), ax=(.5, .5)); LF = shadow(LF, n, C, v, (.03, -.03, -.03), 20, .5); LF = draw(LF, n, C, v)
    RF = im
    for k, (q, x, y, h_, r_) in enumerate(((0, .28, .34, .62, 5), (1, .34, -.24, .70, -4), (2, .24, -.80, .72, 4))): n = sil(q); e = back((t - .08 - .05 * k) / .24, 1.3); C = quad((x + 1.0 * (1 - e), y + .012 * math.sin(t * 4 + k * 2), .04 + .05 * k), h_ / asp(n), asp(n), roll=r_ + 2 * math.sin(t * 2.6 + k)); RF = shadow(RF, n, C, v, (.03, -.03, -.03), 20, .5); RF = draw(RF, n, C, v)
    im = LF * (1 - m) + RF * m; ln = np.exp(-(cut_ / .0065) ** 2)[..., None]; im = im * (1 - ln) + ln; bl = np.exp(-((cut_ - .013) / .004) ** 2)[..., None]; im = im * (1 - bl)
    im = LT.slam(im, LT.word('WHO', 330, fill='#ffffff', low='#ffe04a', shadow='#d11a2a'), t - W1 + .13, W * .43, H * .255, rot=5, big=3.4, shake=26); im = LT.slam(im, LT.word('COPIED', 268, fill='#ffe04a', low='#ff8a1f', shadow='#8a0f3a'), t - W2 + .13, W * .475, H * .425, scale=min(1, .90 * W / LT.word('COPIED', 268, fill='#ffe04a', low='#ff8a1f', shadow='#8a0f3a').shape[1]), rot=-3, big=3.0, shake=26); im = LT.slam(im, LT.word('WHO?', 330, fill='#ffffff', low='#ffe04a', shadow='#d11a2a'), t - W3 + .13, W * .475, H * .60, scale=min(1, .86 * W / LT.word('WHO?', 330, fill='#ffffff', low='#ffe04a', shadow='#d11a2a').shape[1]), rot=5, big=3.4, shake=34)
    if t > end - .30:                                                                                          # a thread shoots over the picture and pulls everything into the dark red of the first shot
        k = np.clip((t - end + .30) / .10, 0, 1); u = np.linspace(0, k, 14); A_, B_ = np.array([-60.0, H * 1.02]), np.array([W * 1.10, H * -.06]); pts = A_ + (B_ - A_) * u[:, None]; pts[:, 0] += 60 * np.sin(u * math.pi); q = sm(end - .16, end + .14, t); im = im * (1 - q) + (rgb('#4a0620') * (1 - Y / H)[..., None] + rgb('#1c0530') * (Y / H)[..., None] + im * .18) * q; im = web(im, pts, 15 + 26 * q, fr=i); im = zoomblur(im, .55 * q ** 1.5, .5, .5, 9)
    return blurx(im, 220 * (1 - eout(t / .12)) ** 2, 0) if t < .12 else im

SH = dict(P02=(P02, 56), P03=(P03, 50), P04=(P04, 42), P05=(P05, 26), P06=(P06, 72), P10=(P10, 136), P11=(P11, 78))
if __name__ == '__main__' and sys.argv[1:] and sys.argv[1] in ('test', 'go'):
    import time
    for n in sys.argv[2].split(','):
        fn, N = SH[n]
        if sys.argv[1] == 'test': ids = [int(v) for v in sys.argv[3].split(',')] if len(sys.argv) > 3 else list(range(1, N, max(1, N // 8)))[:9]; run(n, N, fn, on=1, only=ids); import ink; [cv2.imread(f'{OUT}/{n}_t/{q:04d}.jpg') is None for q in ids]; ink.sheet(n + '_t', ids, f'/home/claude/p44/t/pages_{n}.jpg', w=420 if len(ids) <= 6 else 300)
        else: run(n, N, fn, on=1)
