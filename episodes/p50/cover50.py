# cover50.py : the picture for the channel page
import sys; sys.path.insert(0, '/home/claude/p50'); import fin50 as F, cv2, numpy as np, skia
u = F.picture(859); a = np.ascontiguousarray(np.dstack([u, np.full((1920, 1080), 255, np.uint8)])); s = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(1080, 1920, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), a); c = s.getCanvas()
F.word(c, "IT'S 8 AM.", 540, 1440, 180, F.WH, -2); F.word(c, 'STILL DARK?', 540, 1630, 178, F.YE, -2); cv2.imwrite('/home/claude/p50/out/Cover The machine knows.jpg', a[:, :, 2::-1], [1, 94])
