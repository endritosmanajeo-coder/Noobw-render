# cover49.py : the picture for the channel page (upright, everything important in the middle 2:3)
import sys; sys.path.insert(0, '/home/claude/p49'); import fin49 as F, cv2, numpy as np, skia
def cover(n, lines, out, y0=330, zoom=1.0, cx=.5, cy=.5):
    im = F.calm(cv2.imread(f'/home/claude/p49/out/fr/g_{n:04d}.jpg'), n); u = cv2.resize(im, (1080, 1920), interpolation=cv2.INTER_LANCZOS4); u = cv2.addWeighted(u, 1.32, cv2.GaussianBlur(u, (0, 0), 1.4), -.32, 0); u = cv2.warpAffine(u, np.float32([[zoom, 0, 540 - 1080 * cx * zoom], [0, zoom, 960 - 1920 * cy * zoom]]), (1080, 1920), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT); u = cv2.multiply(u, F.VIG, scale=1 / 255.); a = np.ascontiguousarray(np.dstack([cv2.cvtColor(u, cv2.COLOR_BGR2RGB), np.full((1920, 1080), 255, np.uint8)])); s = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(1080, 1920, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), a); c = s.getCanvas()
    for t, y, z, col, r in lines: w = F.font(z).measureText(t); F.word(c, t, 540, y, z * min(1, 960 / w), col, r)
    cv2.imwrite(out, a[:, :, 2::-1], [1, 94])
cover(478, [('SHE CALLED', 1490, 190, F.WH, -2), ('HIS MOM!', 1665, 230, F.YE, -2)], '/home/claude/p49/out/Cover Mom calls his Mom.jpg', zoom=1.0)
