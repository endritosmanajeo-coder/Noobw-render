import sys; sys.path.insert(0, '/home/claude/p39'); from song import *; import soundfile as sf, subprocess
ORDER = (8, 9, 10, 11, 0, 1, 2, 3)                                                  # only the minor bars of his song: no happy turn any more
def dark(semis=-5, loops=2, hi=5200, wetness=.62, strings=.55, heart=.34, tail=3.0, muffle=None):
    q = 2 ** (semis / 12); src = np.load('/dev/shm/song.npy').astype(np.float64); L0 = int(BAR * SR); xf = int(.045 * SR); seq = list(ORDER) * loops; x = np.zeros((len(seq) * L0 + 2 * SR, 2))
    for j in range(0, len(seq), 4):                                                  # blocks of four bars, soft joints
        i = int((T0 + seq[j] * BAR) * SR) - xf; b = src[i:i + 4 * L0 + 2 * xf].copy(); b[:xf] *= np.linspace(0, 1, xf)[:, None]; b[-xf:] *= np.linspace(1, 0, xf)[:, None]; p = max(0, j * L0 - xf); b = b if j else b[xf:]; x[p:p + len(b)] += b
    x = soxr.resample(x, SR * q, SR); x = wow(x, .0038, .42, .0006, 5.7); x = filt(x, 80, hi, 1); bar = BAR / q; D = len(seq) * bar; n = int((D + tail) * SR); d = np.zeros((n, 2)); m = min(n, len(x)); d[:m] = x[:m]; e = int(D * SR); k = int(.5 * SR); d[e:] = 0; d[e - k:e] *= np.linspace(1, 0, k)[:, None]
    R = room(4.6, 9, 3000, .045); w = np.stack([ss.fftconvolve(d[:, c], R[:, c])[:n] for c in (0, 1)], 1); w *= np.sqrt((d ** 2).mean() / (w ** 2).mean()); y = d * (1 - wetness * .5) + w * wetness; lv = np.sqrt((y ** 2).mean())
    S.start(dict(cuts={'a': 0.0}, events={}, lines={}, end=D + tail), {}, cuts=()); c = S.Cue(0, D + .5, .5, 4.0, 2.0); r = np.random.default_rng(3)
    for j, s in enumerate(seq):
        b = BASS[s] + semis; t = j * bar; v = .55 + .15 * (j % 4 == 0); c.n('cb_sus', t, b + (12 if b < 33 else 0), bar * 1.05, v, att=.25, rel=.5, legato=True); c.n('vc_sus', t, b + 12, bar * 1.05, v * .9, att=.3, rel=.5, legato=True)
        if j % 4 == 1: c.n('vla_sus', t, b + 24, bar * 2.0, .32, att=.8, rel=.8)      # a high quiet tone that rubs
    c.ch('vc_trem', D * .5, (42 + semis + 12,), D * .5, .30, att=2.0, rel=1.0); c.hit('gong', 0, .16, k=0); c.hit('gong', D * .5, .20, k=0); z = c.done(-20, None); zz = np.zeros((n, 2)); m = min(n, len(z)); zz[:m] = z[:m]; y += zz * (lv * strings * 1.6 / np.sqrt((zz ** 2).mean()))
    t = np.arange(n) / SR; g = filt(r.normal(0, 1, (n, 2)), 38, 130, 2) * (.6 + .4 * np.sin(2 * np.pi * t / 7.3))[:, None]; y += g * (lv * .35 / np.sqrt((g ** 2).mean()))                       # something breathes under the ground
    for j in range(int(len(seq) * 2)):
        for o, gg in ((0, 1.0), (.29, .6)): h = thud(46, 44, .10, .36); p = int((j * bar / 2 + o) * SR); q_ = min(len(h), n - p); y[p:p + q_] += st(h[:q_] * gg * lv * heart * 4)
    return y
if __name__ == '__main__':
    from song_test import out
    out(dark(), 'Song dark', .02, 2.6)
