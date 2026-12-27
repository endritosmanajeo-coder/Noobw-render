from PIL import Image, ImageDraw, ImageFont, ImageFilter; import numpy as np, cv2
G = '/usr/share/fonts/truetype/google-fonts/ofl/'
def word(img, txt, cx, cy, size, col=(255, 255, 255), rot=0, font='anton/Anton-Regular.ttf', sh=.55):
    """one big word with a soft shadow, centre at cx, cy"""
    f = ImageFont.truetype(G + font, size); W, H = img.shape[1], img.shape[0]; b = f.getbbox(txt); w, h = b[2] - b[0], b[3] - b[1]; L = Image.new('L', (w + 80, h + 80), 0); ImageDraw.Draw(L).text((40 - b[0], 40 - b[1]), txt, 255, font=f); L = L.rotate(rot, Image.BICUBIC, expand=True); m = np.zeros((H, W), np.float32); a = np.asarray(L, np.float32) / 255; x, y = int(cx - a.shape[1] / 2), int(cy - a.shape[0] / 2); x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + a.shape[1]), min(H, y + a.shape[0]); m[y0:y1, x0:x1] = a[y0 - y:y1 - y, x0 - x:x1 - x]
    s = cv2.GaussianBlur(np.roll(m, (int(size * .05), int(size * .03)), (0, 1)), (0, 0), size * .06) * sh; o = img.astype(np.float32) * (1 - s[..., None]); o = o * (1 - m[..., None]) + np.array(col[::-1], np.float32) * m[..., None]; return np.clip(o, 0, 255).astype(np.uint8)
