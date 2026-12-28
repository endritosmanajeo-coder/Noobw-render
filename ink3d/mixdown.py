# mixdown.py - voice first, everything else makes room.  python3 mixdown.py -> mix.wav
s0 = open('/home/claude/p44/sound4.py').read(); exec(compile(s0[:s0.index('\ndef m_A():')], 'tools', 'exec')); import numpy as np, soundfile as sf, sys
filt0, bell0, soft0 = filt, bell, soft
def chunks(f, x, sec=40, ov=1.5):                                                             # long sound in pieces, so it fits into the memory
    n, C, O = len(x), int(sec * SR), int(ov * SR); o = np.empty((n, 2), np.float32) if x.ndim > 1 else np.empty(n, np.float32)
    for i in range(0, n, C): a, b = max(0, i - O), min(n, i + C + O); y = f(x[a:b].astype(np.float64)); j = min(n, i + C); o[i:j] = y[i - a:j - a]; del y
    return o
def filt(x, *a): return chunks(lambda q: filt0(q, *a), x)
def bell(x, *a): return chunks(lambda q: bell0(q, *a), x)
def soft(x, *a): return chunks(lambda q: soft0(q, *a), x, 20, .5)
def main_():
    V, _ = sf.read('voice.wav', dtype='float32'); M, _ = sf.read('music.wav', dtype='float32'); X, _ = sf.read('fx.wav', dtype='float32'); n = min(len(M), len(X)); V = np.pad(V, (0, max(0, n - len(V))))[:n]; M, X = M[:n], X[:n]
    V = filt(V[:, None].repeat(2, 1), 75); V = bell(bell(V, 260, -1.8, .8), 3300, 2.4, .8); e0 = follow(V[:, 0], .003, .12); g0 = -np.clip(e0 + 17, 0, 12) * .5; V = V * db(up(g0, n)).astype(np.float32)[:, None]
    band = lambda x: filt(x.mean(1)[:, None].repeat(2, 1), 180, 5200)[:, 0]; ev = follow(band(V), .004, .10); act = np.clip((ev + 46) / 14, 0, 1); k = np.ones(260) / 260; act = np.convolve(np.maximum.reduce([np.roll(act, -q) for q in (0, 60, 120, 180)]), k, 'same'); m_ = len(act)
    def under(x, T, att=.05, rel=.35, top=14): e = follow(band(x), att, rel)[:m_]; return -act * np.clip(e - T, 0, top)
    gm = under(M, -34.5); gx = under(X, -29., .01, .25, 12); ex = follow(band(X), .004, .20)[:m_]; gm = gm - (1 - act) * np.clip(ex + 20, 0, 9) * .35
    sm = lambda g: np.convolve(np.pad(g, 60, 'edge'), np.ones(121) / 121, 'valid'); M2 = M * db(up(sm(gm), n)).astype(np.float32)[:, None]; X2 = X * db(up(gx, n)).astype(np.float32)[:, None]; del M, X
    np.save('stems.npy', np.stack([q.mean(1)[::48].astype(np.float32) for q in (V, M2, X2)])); V += M2 * np.float32(db(3.0)); V += X2 * np.float32(db(-3.0)); del M2, X2; Z = filt(V, 27); del V; pre = level(Z[::1][: 200 * SR], 60); Z = Z * np.float32(db(-14.5 - pre)); Z = soft(filt(Z, 27, 17500), -3.2, 7.); e = int(.6 * SR); Z[-e:] *= np.linspace(1, 0, e)[:, None] ** 1.3; sf.write('mix.wav', Z.astype(np.float32), SR, subtype='PCM_24'); print('peak', round(20 * np.log10(np.abs(Z).max()), 2))
main_()
