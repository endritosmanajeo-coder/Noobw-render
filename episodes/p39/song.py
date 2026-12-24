# song.py: the user's own song, slowed down, with a big room and a deep bass that it does not have yet.   slow(semis) -> stereo 48 kHz
import sys; sys.path.insert(0, '/home/claude/bl'); sys.dont_write_bytecode = True
import numpy as np, soxr, scipy.signal as ss, soundkit as S; from soundkit import filt, pk, db, T, st, thud, lay
SR = 48000; T0, E8 = .21426, .3197272; BAR = 4 * E8                                 # the first beat, one eighth, one bar (his loop: 16 bars = 20.46 s)
BASS = (37, 38, 42, 37, 42, 40, 42, 38, 42, 38, 42, 37, 42, 35, 42, 42)             # what the bass plays under every bar (MIDI, before slowing)
def room(d=3.4, seed=5, hi=4200, pre=.028):
    r = np.random.default_rng(seed); n = int(d * SR); t = np.arange(n) / SR; y = np.stack([r.normal(0, 1, n), r.normal(0, 1, n)], 1) * np.exp(-t / (d / 6.9 * 1.9))[:, None] * np.minimum(1, t / .02)[:, None]; y = filt(y, 180, hi, 1); y = np.concatenate([np.zeros((int(pre * SR), 2)), y]); return y / np.sqrt((y ** 2).sum(0).mean())
def wow(x, a=.0022, f=.55, b=.0004, g=6.3):
    n = len(x); t = np.arange(n) / SR; i = np.arange(n) + SR * (a / (2 * np.pi * f) * np.sin(2 * np.pi * f * t) + b / (2 * np.pi * g) * np.sin(2 * np.pi * g * t)); i = np.clip(i, 0, n - 2); k = i.astype(int); u = (i - k)[:, None]; return x[k] * (1 - u) + x[k + 1] * u
def slow(semis=-2, a=0.0, bars=16, wetness=.42, hi=8000, bass=.30, heart=0.0, tail=2.5):
    """a = start in bars of the original"""
    q = 2 ** (semis / 12); x = np.load('/dev/shm/song.npy').astype(np.float64); i = int((T0 + a * BAR) * SR); x = x[i:i + int((bars * BAR + .4) * SR)]; x = soxr.resample(x, SR * q, SR); x = wow(x); x = filt(x, 90, hi, 1); bar = BAR / q; n = int((bars * bar + tail) * SR); d = np.zeros((n, 2)); m = min(n, len(x)); f = np.ones(m); k = int(.35 * SR); e = int(bars * bar * SR); f[e:] = 0; f[max(0, e - k):e] = np.linspace(1, 0, min(k, e)); d[:m] = x[:m] * f[:, None]
    R = room(); w = np.stack([ss.fftconvolve(d[:, c], R[:, c])[:n] for c in (0, 1)], 1); w *= np.sqrt((d ** 2).mean() / (w ** 2).mean()); y = d * (1 - wetness * .45) + w * wetness; lv = np.sqrt((y ** 2).mean()); b = np.zeros(n)
    for j in range(bars):
        nt = BASS[int(a + j) % 16] + semis; L = int((bar * 1.04) * SR); t = np.arange(L) / SR; fr = 440 * 2 ** ((nt - 69) / 12); v = np.sin(2 * np.pi * fr * t) + .42 * np.sin(4 * np.pi * fr * t + .4) + .16 * np.sin(6 * np.pi * fr * t); v = np.tanh(1.3 * v) * np.minimum(1, t / .05) * np.clip((bar * 1.04 - t) / .10, 0, 1) * (1 - .35 * t / t[-1]); p = int(j * bar * SR); q_ = min(L, n - p); b[p:p + q_] += v[:q_]
    b = filt(b, 32, 420, 1); y += st(b / np.sqrt((b ** 2).mean() + 1e-12) * lv * bass * 2.2)
    if heart:
        for j in range(int(bars * 2)):
            for o, g in ((0, 1.0), (.26, .62)): h = thud(50, 46, .085, .32); p = int((j * bar / 2 + o) * SR); q_ = min(len(h), n - p); y[p:p + q_] += st(h[:q_] * g * lv * heart * 4)
    return y
