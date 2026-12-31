# cover55.py : the cover, 1080x1920, everything important between y 150 and 1770
import sys; sys.argv = ['fin55.py', 'none']; exec(open('/home/claude/p55/fin55.py').read().split("if __name__ == '__main__':")[0])
im = cv2.cvtColor(cv2.imread(P + '/out/cov/c0_0000.jpg'), cv2.COLOR_BGR2RGB).astype(np.float32) / 255; im = cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
big_ = cv2.resize(im, None, fx=1.045, fy=1.045, interpolation=cv2.INTER_CUBIC); x0 = (big_.shape[1] - W) // 2 - 10; im = big_[-H:, x0:x0 + W]
def look(a, dark=.0):
    g = a.mean(2, keepdims=True); a = g + (a - g) * 1.12; a = np.clip(a, 0, 1) ** .90; a = np.clip((a - .5) * 1.10 + .53, 0, 1); bl = cv2.GaussianBlur(np.clip(a - .72, 0, 1), (0, 0), 22); a = np.clip(a + .7 * bl, 0, 1); r = np.hypot((xx - 520) / 780, (yy - 900) / 1120); return np.clip(a * (1.06 - .62 * np.clip(r - .52, 0, 1.0) ** 1.3)[..., None], 0, 1)
def cover(v, fn):
    a = look(im); a = (a * 255).astype(np.uint8); b = np.dstack([a, np.full((H, W), 255, np.uint8)]).copy(); c = skia.Canvas(b); RED = (255, 74, 62)
    if v == 0: word(c, 'ONE IS', 540, 1520, 176, WH, -2, 1); word(c, 'MISSING', 540, 1690, 206, RED, -2, 1)
    if v == 1: word(c, 'ONE IS MISSING', 540, 236, 128, WH, -2, 1)
    if v == 3: word(c, 'ONE IS', 540, 1606, 118, WH, -2, 1); word(c, 'MISSING', 540, 1728, 172, RED, -2, 1)
    if v == 2: word(c, '999 BONES.', 540, 1520, 158, WH, -2, 1); word(c, 'ONE IS MISSING', 540, 1684, 132, RED, -2, 1)
    cv2.imwrite(fn, b[:, :, 2::-1], [1, 93]); return b
if __name__ == '__main__': cover(3, P + '/out/Cover One is missing.jpg')
