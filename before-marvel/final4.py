# final.py - pictures + subtitles + sound -> the film
import sys, os, json, subprocess, time; sys.path.insert(0, '/home/claude/p44')
import numpy as np, cv2, cut4 as cut, letters as LT
D = '/home/claude/p44/f'; FPS = 24; H_ = json.load(open('/home/claude/p44/hear4.json'))
NOCAP = set()
HIDE = [(6.65, 7.55), (26.05, 27.1), (29.5, 30.5), (39.1, 41.85)]                                          # these words are already in the picture as big letters
FIX = {'1.': 'won.', 'peace.': 'piece.', 'doom': 'Doom', 'doom,': 'Doom,', 'doom.': 'Doom.', 'thing.': 'Thing.', 'Zombies?': 'Zombies.', 'Forever?': 'Forever.', 'friend,': 'friend.', 'so': 'So'}
def words():
    """list of phrases, each a list of (word, start, end) in film time"""
    P = []
    for f, a, b, t0 in cut.VOICE:
        if (f, a) in NOCAP: continue
        L = []
        for w, s, e, p in H_[f'vo/{f}.wav']:
            m = (s + e) / 2
            if not a <= m <= b: continue
            w = FIX.get(w, w); w = w.rstrip('.,')
            if w.startswith('-') and L: L[-1] = (L[-1][0] + w, L[-1][1], t0 + e - a); continue
            if any(x0 <= t0 + m - a <= x1 for x0, x1 in HIDE): continue
            L.append((w, t0 + max(s, a) - a, t0 + e - a))
        if L: P.append(L)
    return P
def thunder(im, q):
    """two flashes of lightning behind the window in the dark beginning of the Doom shot (q: seconds since its start): his shape stands black in front of the light"""
    if not .40 <= q <= 1.05: return im
    a = max(np.exp(-(q - .42) * 11) * (q >= .415), .85 * np.exp(-(q - .625) * 7) * (q >= .62)); y = im.astype(np.float32) / 255
    if 'win' not in _T: g = cv2.GaussianBlur(cv2.resize(y, (270, 480), interpolation=cv2.INTER_AREA), (0, 0), 3); _T['win'] = 1
    l = y.max(2, keepdims=True); hi = np.clip((l - .035) / .22, 0, 1); y = y + a * hi * np.array((1.0, .92, .80), np.float32) * (.30 + 1.9 * l) + a * y * 1.2; return (np.clip(y, 0, 1) * 255 + .5).astype(np.uint8)
_T = {}
def frame(i, W_):
    """picture i of the film with subtitles"""
    a = 0
    for n, k, f in cut.CUT:
        if i < a + k: q = i - a; q = f(q) if f else q; break
        a += k
    p = f'{D}/{n}/{q:04d}.jpg'; im = cv2.imread(p)
    if im is None: return None, n, q
    im[:3] = im[3]; im[-3:] = im[-4]; im[:, :3] = im[:, 3:4]; im[:, -3:] = im[:, -4:-3]                    # no coloured line at the edges
    t = i / FPS; act = [L for L in W_ if L[0][1] - .06 <= t <= L[-1][2] + .22]
    if act:
        y0, y1 = 1180, 1620; z = im[y0:y1, :, ::-1].astype(np.float32) / 255; full = np.zeros((1920, 1080, 3), np.float32); full[y0:y1] = z; full = LT.caption(full, act[-1], t, y=.792 if 17.6 < t < 19.21 else .728); im[y0:y1] = (np.clip(full[y0:y1], 0, 1) * 255 + .5).astype(np.uint8)[..., ::-1]
    if .08 <= t < 2.08:                                                                                    # fair warning, and it makes curious
        if 'sp' not in _T: _T['sp'] = LT.box('SPOILER: DOOMSDAY', 64, fill='#ff4a2e')
        u = min(1, (t - .08) / .13); k = 1.7 - .7 * u ** 2.2; z = np.zeros((1920, 1080, 3), np.float32); z[:420] = im[:420, :, ::-1].astype(np.float32) / 255; z = LT.place(z, _T['sp'], 1080 * .44, 1920 * .082, k, 2.5, min(1, .35 + u)); im[:420] = (np.clip(z[:420], 0, 1) * 255 + .5).astype(np.uint8)[..., ::-1]
    return im, n, q
if __name__ == '__main__':
    W_ = words()
    if sys.argv[1] == 'words': [print(' '.join(f'{w}[{a:.2f}-{b:.2f}]' for w, a, b in L)) for L in W_]
    if sys.argv[1] == 'test':
        ims = []
        for i in [int(q) for q in sys.argv[2].split(',')]:
            im, n, q = frame(i, W_)
            if im is None: print('missing', n, q); continue
            ims.append(cv2.resize(im, (324, 576), interpolation=cv2.INTER_AREA))
        cv2.imwrite('/home/claude/p44/t/final4_t.jpg', np.hstack(ims), [1, 92])
    if sys.argv[1] == 'go':
        out, wav = sys.argv[2], sys.argv[3]; ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1080x1920', '-r', '24', '-i', '-', '-i', wav, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-maxrate', '17M', '-bufsize', '26M', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-t', f'{cut.DUR:.4f}', out], stdin=subprocess.PIPE); t0 = time.time(); last = None
        for i in range(cut.TOTAL):
            im, n, q = frame(i, W_)
            if im is None: print('MISSING', n, q); im = last if last is not None else np.zeros((1920, 1080, 3), np.uint8)
            ff.stdin.write(im.tobytes()); last = im
            if i % 200 == 0: print(i, round(time.time() - t0), 's', flush=True)
        ff.stdin.close(); ff.wait(); print('film', out, flush=True)
