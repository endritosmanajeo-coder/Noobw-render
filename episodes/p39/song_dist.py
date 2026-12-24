import sys; sys.path.insert(0, '/home/claude/p39'); from song import *; import soundfile as sf
from song_test import out
def drift(x, depth, seed=2):
    """an old tape: the speed swims slowly, sometimes it sinks for a moment"""
    n = len(x); r = np.random.default_rng(seed); k = 480; m = n // k + 2; t = np.arange(m) * k / SR; v = depth * (np.sin(2 * np.pi * .31 * t) * .6 + np.sin(2 * np.pi * .83 * t + 1) * .3 + np.sin(2 * np.pi * 6.1 * t) * .10); z = r.normal(0, 1, m); z = ss.lfilter([.02], [1, -.98], z); v += z / (np.abs(z).max() + 1e-9) * depth * .8
    for c in np.arange(5.2, t[-1], 6.4): v -= depth * 2.6 * np.exp(-((t - c) / .22) ** 2)                 # the tape sinks
    p = np.cumsum(np.interp(np.arange(n), np.arange(m) * k, 1 + v)); p = np.clip(p, 0, n - 2); i = p.astype(int); u = (p - i)[:, None]; return x[i] * (1 - u) + x[i + 1] * u
def crush(x, rate, bits):
    """a cheap old speaker: fewer steps, fewer samples"""
    h = int(SR / rate); y = np.repeat(x[::h], h, 0)[:len(x)]; q = 2 ** (bits - 1); y = np.round(pk(y) * q) / q * np.abs(x).max(); return np.concatenate([y, np.zeros((len(x) - len(y), 2))]) if len(y) < len(x) else y
def distorted(semis=-7, bars=12, drive=3.0, dirt=.35, rate=12000, bits=9, depth=.006, wetness=.55, hi=5000, bass=.30, heart=.22, tail=3.0):
    q = 2 ** (semis / 12); src = np.load('/dev/shm/song.npy').astype(np.float64); i = int(T0 * SR); x = src[i:i + int((bars * BAR + .5) * SR)]; x = soxr.resample(x, SR * q, SR); x = drift(x, depth); bar = BAR / q; n = int((bars * bar + tail) * SR); d = np.zeros((n, 2)); m = min(n, len(x)); d[:m] = x[:m]; e = int(bars * bar * SR); k = int(.6 * SR); d[e:] = 0; d[e - k:e] *= np.linspace(1, 0, k)[:, None]; d = filt(d, 90, 9000, 1); lv0 = np.sqrt((d ** 2).mean())
    u = d / lv0; hot = np.tanh(drive * (u * .5 + .12)) - np.tanh(drive * .12); hot = filt(hot, 160, hi, 2); cr = filt(crush(hot, rate, bits), 200, hi * 1.2, 1); rms = lambda z: np.sqrt((z ** 2).mean()); y = d / rms(d) * (1 - dirt) + hot / rms(hot) * dirt * .75 + cr / rms(cr) * dirt * .45
    R = room(4.2, 9, 3000, .04); w = np.stack([ss.fftconvolve(y[:, c], R[:, c])[:n] for c in (0, 1)], 1); y = y / rms(y) * (1 - wetness * .45) + np.tanh(w / rms(w) * .9) * wetness; r = np.random.default_rng(4); t = np.arange(n) / SR; b = np.zeros(n)
    for j in range(bars):
        nt = BASS[j % 16] + semis; nt += 12 if nt < 30 else 0; L = int(bar * 1.04 * SR); tt = np.arange(L) / SR; fr = 440 * 2 ** ((nt - 69) / 12); v = np.tanh(2.4 * (np.sin(2 * np.pi * fr * tt) + .3 * np.sin(4 * np.pi * fr * tt))) * np.minimum(1, tt / .06) * np.clip((bar * 1.04 - tt) / .12, 0, 1); p = int(j * bar * SR); q_ = min(L, n - p); b[p:p + q_] += v[:q_]
    b = filt(b, 34, 500, 1); y += st(b / rms(b) * bass)
    cr_ = np.zeros(n); k = r.integers(0, n, int(n / SR * 9)); cr_[k] = r.uniform(-1, 1, len(k)) * r.uniform(.2, 1, len(k)) ** 2; cr_ = filt(cr_, 900, 7000, 1); hs = filt(r.normal(0, 1, (n, 2)), 500, 6000, 1); y += st(cr_ / (np.abs(cr_).max() + 1e-9) * .35) + hs / rms(hs) * .035                                                                          # old record
    for j in range(int(bars * 2)):
        for o, g in ((0, 1.0), (.31, .6)): h = thud(47, 44, .10, .36); p = int((j * bar / 2 + o) * SR); q_ = min(len(h), n - p); y[p:p + q_] += st(h[:q_] * g * heart * 4)
    return y
if __name__ == '__main__':
    out(distorted(-6, 12, 2.6, .42, 13000, 9, .0055), 'Song distorted 1', .02, 2.4); out(distorted(-9, 10, 4.2, .62, 9000, 8, .0095, .60, 4200, .34, .26), 'Song distorted 2', .02, 2.4)
