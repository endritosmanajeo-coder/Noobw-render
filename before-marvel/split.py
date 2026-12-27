# split.py - S09b: the two small people side by side, with the names everybody knows today
import sys, os, math; sys.path.insert(0, '/home/claude/p44')
D = '/home/claude/p44/f/S09_clean'
def clean():
    import doom_shots as DS
    from ink import cv2, np
    os.makedirs(D, exist_ok=True); DS.cast('j', 'b'); DS.table.hide_render = True
    for n, t0 in (('j', .44), ('w', 1.40)):
        for q in range(5):
            p = f'{D}/{n}{q}.png'
            if os.path.exists(p): continue
            im = DS.p09(int((t0 + q / 12) * 24) // 2 * 2, t0 + q / 12); cv2.imwrite(p, (np.clip(im, 0, 1)[..., ::-1] * 65535).astype(np.uint16)); print(n, q, flush=True)
def make(only=None):
    import ink, letters as LT; globals().update({k: getattr(ink, k) for k in dir(ink) if not k.startswith('__')})
    I = {(n, q): cv2.imread(f'{D}/{n}{q}.png', -1)[..., ::-1].astype(np.float32) / 65535 for n in 'jw' for q in range(5)}; jn, wd = LT.word('JAN', 215, fill='#ffd93b'), LT.word('WANDA', 190, fill='#ffd93b'); b1, b2 = LT.box('MARVEL: THE WASP', 66, fill='#ffffff'), LT.box('MARVEL: SCARLET WITCH', 50, fill='#ffffff'); hd = LT.box('SAME NAMES AS...', 84); h, w = H, W; x, y = grid(h, w)
    def pic(i, t):
        q = (i // 2) % 8; q = q if q < 5 else 8 - q; e = back(t / .20, 1.5); ln = w * .5 + (h * .5 - y) * .17; s = x - ln; a = cam2(I['j', q], out=(w, h), zoom=.98 + .02 * t, dx=-.235 - .55 * (1 - e), dy=-.02); b = cam2(I['w', q], out=(w, h), zoom=.98 + .02 * t, dx=.235 + .55 * (1 - e), dy=.02); m = sm(-1, 1, s)[..., None]; im = a * (1 - m) + b * m; bar = 15 + 60 * max(0, 1 - t / .25); k = sm(bar + 9, bar + 7, np.abs(s))[..., None]; im = im * (1 - k) + rgb('#0a0614') * k; k = sm(bar + 1, bar - 1, np.abs(s))[..., None]; im = im * (1 - k) + rgb('#ffffff') * k
        if t < .06: im = im * .4 + .6
        im = LT.slam(im, jn, t - .06, w * .235, h * .685, rot=5, big=2.4, shake=12, flash=False); im = LT.slam(im, wd, t - .12, w * .725, h * .640, rot=5, big=2.4, shake=12, flash=False); im = LT.slam(im, hd, t - .16, w * .40, h * .135, rot=3, big=1.8, shake=6, flash=False); im = LT.slam(im, b1, t - 1.04, w * .33, h * .775, rot=3, big=2.4, shake=16); im = LT.slam(im, b2, t - 1.70, w * .665, h * .742 if False else h * .565, rot=-3, big=2.4, shake=16); return im
    cm = lambda t: (lambda j: dict(zoom=1 + .035 * j, dx=.012 * j * math.sin(t * 95), dy=.015 * j * math.cos(t * 83)))(sum(math.exp(-(t - a) * 11) * (t >= a) for a in (0, 1.04, 1.70)))
    run('S09b', 79, pic, cm, only=only, on=1)
    if only: sheet('S09b_t', only, '/home/claude/p44/t/S09b.jpg', 430)
if __name__ == '__main__': clean() if sys.argv[1] == 'clean' else make([int(q) for q in sys.argv[2].split(',')] if len(sys.argv) > 2 else None)
