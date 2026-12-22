#!/usr/bin/env python3
"""trendsound.py - ORIGINAL dreamcore / backrooms / liminal music toolkit for Noob W ("In This Town" rule stories).

Style only (instruments, textures, effects, tempo, mood). Every melody in this file was written for this file; nothing
is copied, transcribed or imitated from any song or recording. 48 kHz, float32 stereo numpy arrays of shape (n, 2).
Piano, strings and harp come from orch.py (VSCO 2 Community Edition samples, CC0).

CLI   nice -n 15 python3 trendsound.py STYLE SECONDS KEY BPM SEED OUT.wav
      STYLE: dream_box | burning_ballroom | comfort_pad | backrooms | slowed      KEY: Em, Am, Dm, C, F#m, Bb ...
      -> 48 kHz stereo float WAV, about -18 LUFS integrated, true peak below -1.5 dBTP, soft start, 1.5 s fade-out
      python3 trendsound.py check FILE [FILE ...]     peak / loudness / silence / DC / centroid / >18 kHz numbers
      python3 trendsound.py demos OUTDIR [STYLE ...]  the 45 s demo MP3s (-16 LUFS, 192 kbps) + 800x300 spectrograms
      python3 trendsound.py selftest                  music-box aliasing + tape_wobble depth (dream_box 8 s with/without)
"""
import os
import sys
sys.dont_write_bytecode = True                        # never leave .pyc files next to the toolkit
import numpy as np
import scipy.signal as ss
from scipy.interpolate import CubicSpline
from scipy.ndimage import minimum_filter1d, uniform_filter1d

SR = 48000
STYLES = ('dream_box', 'burning_ballroom', 'comfort_pad', 'backrooms', 'slowed')
_HERE = os.path.dirname(os.path.abspath(__file__))


# ------------------------------------------------------------------------------------------------------ small helpers
def _st(x):
    """Any array -> float32 stereo (n, 2)."""
    x = np.asarray(x, dtype=np.float32)
    return np.stack([x, x], 1) if x.ndim == 1 else x


def _fit(x, n):
    """Pad with silence or cut to exactly n frames."""
    x = _st(x)
    return x[:n] if len(x) >= n else np.pad(x, ((0, n - len(x)), (0, 0)))


def _pan(mono, pan):
    """Equal-power pan of a mono signal; pan -1 (left) .. +1 (right), scalar or per-sample array."""
    a = (np.clip(pan, -1, 1) + 1) * np.pi / 4
    return np.stack([mono * np.cos(a), mono * np.sin(a)], 1)


def _sos(kind, f, order=2):
    """Butterworth sections: kind 'low' / 'high' (f in Hz) or 'bp' (f = (lo, hi))."""
    if kind == 'bp':
        return ss.butter(order, [f[0] / (SR / 2), f[1] / (SR / 2)], 'bandpass', output='sos')
    return ss.butter(order, f / (SR / 2), kind, output='sos')


def _filt(x, kind, f, order=2):
    """Butterworth low / high / band-pass along time (axis 0)."""
    return ss.sosfilt(_sos(kind, f, order), x, axis=0)


def _snoise(n, rate, rng, sr=SR):
    """Smooth random curve of n samples (unit RMS) that wanders about `rate` times per second (cubic spline)."""
    k = max(4, int(np.ceil(n / sr * rate)) + 3)
    c = CubicSpline(np.linspace(-1.0, n + 1.0, k), rng.normal(0, 1, k))(np.arange(n))
    return c / (np.sqrt(np.mean(c ** 2)) + 1e-12)


def _mtof(m):
    """MIDI note -> Hz."""
    return 440.0 * 2.0 ** ((np.asarray(m, dtype=float) - 69) / 12)


def _conv(x, ir):
    """Stereo convolution, channel by channel, cut to len(x)."""
    return np.stack([ss.fftconvolve(x[:, c], ir[:, c])[:len(x)] for c in range(2)], 1)


def _place(buf, y, i):
    """Add y into buf starting at frame i (clipped at both ends)."""
    if i >= len(buf):
        return
    if i < 0:
        y, i = y[-i:], 0
    m = min(len(y), len(buf) - i)
    if m > 0:
        buf[i:i + m] += y[:m]


def _level(x):
    """Robust RMS of the louder (active) part of x - noise layers are set relative to it."""
    p = (_st(x).astype(np.float64) ** 2).mean(1)
    h = int(0.1 * SR)
    k = len(p) // h
    if k < 2:
        return float(np.sqrt(p.mean() + 1e-20))
    fr = np.sort(p[:k * h].reshape(k, h).mean(1))
    return float(np.sqrt(fr[int(0.4 * k):].mean() + 1e-20))


# ---------------------------------------------------------------------------------------------- loudness and peaks
_K1 = ([1.53512485958697, -2.69169618940638, 1.19839281085285], [1.0, -1.69065929318241, 0.73248077421585])
_K2 = ([1.0, -2.0, 1.0], [1.0, -1.99004745483398, 0.99007225036621])


def lufs(x):
    """Integrated loudness in LUFS (ITU-R BS.1770-4: K-weighting, 400 ms blocks, absolute + relative gating), 48 kHz."""
    x = _st(x).astype(np.float64)
    y = ss.lfilter(*_K2, ss.lfilter(*_K1, x, axis=0), axis=0)
    p = (y ** 2).sum(1)
    blk, hop = int(0.4 * SR), int(0.1 * SR)
    if len(p) < blk:
        return -70.0
    c = np.concatenate([[0.0], np.cumsum(p)])
    s = np.arange(0, len(p) - blk + 1, hop)
    z = (c[s + blk] - c[s]) / blk
    lv = -0.691 + 10 * np.log10(z + 1e-20)
    g = z[lv > -70]
    if not len(g):
        return -70.0
    g2 = z[(lv > -70) & (lv > -0.691 + 10 * np.log10(g.mean()) - 10)]
    return float(-0.691 + 10 * np.log10(g2.mean()))


def true_peak_db(x):
    """True peak in dBTP (4x oversampled, like a loudness meter)."""
    x = _st(x)
    pk = max(np.abs(ss.resample_poly(x[:, c].astype(np.float64), 4, 1)).max() for c in range(2))
    return float(20 * np.log10(pk + 1e-12))


def _to_lufs(x, target):
    """Scale x to an integrated loudness of `target` LUFS (silence is left alone)."""
    lv = lufs(x)
    return x if lv <= -69 else (x * 10 ** ((target - lv) / 20)).astype(np.float32)


def _limit(x, ceil_db, look=0.003):
    """Look-ahead peak limiter: the gain is never above what keeps every sample under the ceiling, and moves smoothly."""
    c = 10 ** (ceil_db / 20)
    w = int(look * SR)
    need = np.minimum(1.0, c / np.maximum(np.abs(x).max(1), 1e-9))
    g = uniform_filter1d(minimum_filter1d(need, 2 * w + 1), 2 * w + 1)
    g = np.minimum(g, uniform_filter1d(minimum_filter1d(need, 8 * w + 1), 8 * w + 1))
    return x * g[:, None]


def master(x, target=-18.0, tp=-1.5, fade_in=0.35, fade_out=1.5):
    """Finish a bed: DC / sub-rumble and >17 kHz cleanup, soft start, fade-out, loudness to `target` LUFS, true peak < `tp`."""
    x = _st(x).astype(np.float64)
    x = ss.sosfilt(_sos('high', 22.0, 2), x - x.mean(0), axis=0)
    x = ss.sosfilt(ss.ellip(8, 0.1, 90, 17000 / (SR / 2), output='sos'), x, axis=0)
    n = len(x)
    k = min(n, int(fade_in * SR))
    if k > 1:
        x[:k] *= np.sin(np.linspace(0, np.pi / 2, k))[:, None] ** 2
    k = min(n, int(fade_out * SR))
    if k > 1:
        x[n - k:] *= np.cos(np.linspace(0, np.pi / 2, k))[:, None] ** 2
    ceil = tp - 0.6
    for _ in range(6):
        x *= 10 ** ((target - lufs(x)) / 20)
        pk = true_peak_db(x)
        if pk <= tp - 0.1:
            break
        x = _limit(x, ceil)
        ceil -= 0.3
    pk = true_peak_db(x)
    if pk > tp - 0.1:
        x *= 10 ** ((tp - 0.1 - pk) / 20)
    return x.astype(np.float32)


# --------------------------------------------------------------------------------------------------------- music box
_RAT = np.array([1.0, 2.76, 5.40, 8.93])    # free-bar (comb tooth) partial ratios
_AMP = np.array([1.0, 0.45, 0.22, 0.10])    # their starting levels
_DIE = np.array([1.0, 6.0, 15.0, 32.0])     # how many times faster each partial dies than the fundamental


def _click_bank(rng, k=12):
    """Tiny pluck clicks: 6 ms noise bursts band-passed to 1.8-7 kHz (nothing near Nyquist)."""
    sos = _sos('bp', (1800, 7000), 4)
    L = int(0.006 * SR)
    t = np.arange(L) / SR
    env = np.exp(-t / 0.0009) * (1 - np.exp(-t / 0.0002))
    out = []
    for _ in range(k):
        c = ss.sosfilt(sos, rng.normal(0, 1, L + 512))[512:] * env
        out.append(c / (np.abs(c).max() + 1e-12))
    return out


def _tine(f0, vel, nmax, bank, rng):
    """One plucked comb tooth: decaying inharmonic partials (upper ones die much faster), slow beating, tiny click; mono."""
    t60 = float(np.clip(5.5 * (262.0 / f0) ** 0.55, 0.9, 6.0))
    tau = t60 / 6.91
    n = max(64, int(min(nmax, t60 * SR)))
    t = np.arange(n) / SR
    y = np.zeros(n)
    bright = 0.55 + 0.45 * vel
    for k in range(4):
        f = f0 * _RAT[k] * (1 + (rng.normal(0, 0.0012) if k else 0.0))
        g = _AMP[k] * bright ** k * float(np.clip((16000.0 - f) / 4000.0, 0, 1))   # nothing above 16 kHz
        if g <= 0:
            continue
        m = min(n, int(9.2 * tau / _DIE[k] * SR) + 1)
        y[:m] += g * np.exp(-t[:m] * _DIE[k] / tau) * np.sin(2 * np.pi * f * t[:m])
    y += 0.12 * np.exp(-t / tau) * np.sin(2 * np.pi * (f0 + rng.uniform(0.7, 1.8)) * t)   # 2nd vibration plane: shimmer
    a = min(n, int(0.0006 * SR))
    y[:a] *= np.sin(np.linspace(0, np.pi / 2, a)) ** 2
    r = min(n, int(0.012 * SR))
    y[n - r:] *= np.cos(np.linspace(0, np.pi / 2, r)) ** 2
    c = bank[rng.integers(len(bank))]
    m = min(n, len(c))
    y[:m] += c[:m] * (0.05 + 0.08 * vel)
    return y * vel


def _box_render(events, bpm, seed=0, tick=0.0, wind_down=0.0, length=None):
    """Render comb events [(beat, midi, vel), ...]: uneven mechanism timing, re-plucked teeth damped, small wooden box."""
    rng = np.random.default_rng(seed + 11)
    ev = sorted([e for e in events if e[1] is not None], key=lambda e: e[0])
    spb = 60.0 / bpm
    last = max([e[0] for e in ev], default=0.0)
    grid = np.arange(0.0, last + 16.0, 1 / 16)
    drift = 0.012 * np.tanh(_snoise(len(grid), 0.3, rng, sr=16))          # +-1.2 % spring / governor wander
    if wind_down > 0:
        drift = drift + wind_down * np.clip((grid - (last - 8)) / 8, 0, 1) ** 2
    tg = np.concatenate([[0.0], np.cumsum((1 + drift[:-1]) * spb / 16)])
    beats = np.array([e[0] for e in ev], float)
    midis = np.array([e[1] for e in ev], float)
    vels = np.clip(np.array([e[2] for e in ev], float) * (1 + rng.normal(0, 0.07, len(ev))), 0.05, 1.0)
    times = np.maximum(np.interp(beats, grid, tg) + np.clip(rng.normal(0, 0.006, len(ev)), -0.018, 0.018) + 0.03, 0)
    total = length if length is not None else (float(times.max()) + 6.0 if len(ev) else 1.0)
    n = int(total * SR)
    out = np.zeros((n, 2))
    bank = _click_bank(rng)
    nxt, seen = np.full(len(ev), np.inf), {}
    for i in np.argsort(times)[::-1]:                                       # a re-plucked tooth is damped by the pin
        nxt[i] = seen.get(midis[i], np.inf)
        seen[midis[i]] = times[i]
    for i in range(len(ev)):
        if times[i] >= total:
            continue
        f0 = _mtof(midis[i]) * 2 ** (rng.choice([-1.0, 1.0]) * rng.uniform(3, 6) / 1200)   # +-3..6 cents per note
        nmax = int((min(nxt[i], total) - times[i] + 0.015) * SR)
        y = _tine(float(f0), vels[i], nmax, bank, rng)
        _place(out, _pan(y, float(np.clip((midis[i] - 76) / 40, -0.35, 0.35))), int(times[i] * SR))
    if tick > 0:                                                            # faint gear ticks + governor whirr
        csos = _sos('bp', (2500, 6000), 4)
        L = int(0.004 * SR)
        for t1 in np.interp(np.arange(0, last + 1, 0.5), grid, tg) + 0.03:
            if t1 >= total:
                break
            c = ss.sosfilt(csos, rng.normal(0, 1, L + 256))[256:] * np.exp(-np.arange(L) / (0.0006 * SR))
            _place(out, _pan(c * 0.01 * tick * rng.uniform(0.5, 1.0), rng.uniform(-0.2, 0.2)), int(t1 * SR))
        wh = _filt(rng.normal(0, 1, n), 'bp', (900, 2600), 2) * (0.6 + 0.4 * np.abs(np.sin(np.pi * 23 * np.arange(n) / SR)))
        out += _pan(wh * 0.0015 * tick, 0.1)
    L = int(0.05 * SR)
    ir = _filt(rng.normal(0, 1, L) * np.exp(-np.arange(L) / SR / 0.007), 'bp', (250, 5000), 1)
    ir /= np.sqrt((ir ** 2).sum()) + 1e-12
    out = out + 0.35 * np.stack([ss.oaconvolve(out[:, c], ir)[:n] for c in range(2)], 1)
    return (0.35 * out).astype(np.float32)                                  # one note peaks around -8 dBFS


def music_box(notes, bpm, seed=0, tick=0.0, wind_down=0.0):
    """Synthesised music-box comb: notes = [(midi | [midis] | None, beats[, vel]), ...] -> stereo float32."""
    ev, b = [], 0.0
    for it in notes:
        m, d = it[0], float(it[1])
        v = float(it[2]) if len(it) > 2 else 0.8
        if m is not None:
            for mm in (m if isinstance(m, (list, tuple)) else [m]):
                ev.append((b, mm, v))
        b += d
    return _box_render(ev, bpm, seed, tick, wind_down, length=b * 60.0 / bpm + 6.0)


# ------------------------------------------------------------------------------------------------- tape and records
def tape_wobble(x, depth=1.0, seed=0, return_cents=False):
    """Cassette wow (0.4-0.8 Hz) + flutter (5-7 Hz) + slow drift as pitch modulation via a modulated fractional delay."""
    x = _st(x)
    n = len(x)
    if depth <= 0 or n < 8:
        return (x.copy(), np.zeros(n)) if return_cents else x.copy()
    rng = np.random.default_rng(seed + 101)
    t = np.arange(n) / SR
    wow = 5.0 * (1 + 0.2 * np.tanh(_snoise(n, 0.15, rng))) * np.sin(2 * np.pi * rng.uniform(0.4, 0.8) * t + rng.uniform(0, 6.283))
    flut = 1.2 * (0.75 + 0.25 * np.tanh(_snoise(n, 2.0, rng))) * np.sin(2 * np.pi * rng.uniform(5.0, 7.0) * t + rng.uniform(0, 6.283))
    drift = 2.5 * np.tanh(_snoise(n, 0.12, rng) / 1.5)
    cents = depth * (wow + flut + drift)                                   # at depth 1: never more than ~10 cents
    p = np.concatenate([[0.0], np.cumsum(2.0 ** (cents[:-1] / 1200))])
    p -= np.linspace(0.0, p[-1] - (n - 1), n)                              # no net speed error: stays in sync
    i = np.floor(p).astype(np.int64)
    f = (p - i)[:, None].astype(np.float32)
    i = np.clip(i, -1, n - 1)
    xp = np.pad(x, ((2, 3), (0, 0)), mode='edge')
    y0, y1, y2, y3 = xp[i + 1], xp[i + 2], xp[i + 3], xp[i + 4]           # x[i-1], x[i], x[i+1], x[i+2]
    y = y1 + f * (0.5 * (y2 - y0) + f * ((y0 - 2.5 * y1 + 2 * y2 - 0.5 * y3) + f * (0.5 * (y3 - y0) + 1.5 * (y1 - y2))))
    y = y.astype(np.float32)
    if return_cents:
        return y, 1200 * np.log2(np.maximum(np.diff(p, append=p[-1] + 1), 1e-9))
    return y


def vinyl(x, amount=1.0, seed=0):
    """Record surface noise on top of x: sparse crackle (tiny decaying clicks), soft hiss, rare pops; band-limited."""
    x = _st(x)
    n = len(x)
    if amount <= 0 or n < 8:
        return x.copy()
    rng = np.random.default_rng(seed + 202)
    ref = _level(x)
    k = rng.poisson((25 + 35 * amount) * n / SR)                           # crackle: Poisson clicks, heavy-tailed sizes
    pos = rng.integers(0, n, k)
    amp = np.clip(rng.pareto(2.0, k) + 0.25, 0, 10) * rng.choice([-1.0, 1.0], k)
    both = rng.random(k) < 0.65
    side = rng.integers(0, 2, k)
    imp = np.zeros((n, 2))
    for c in range(2):
        m = both | (side == c)
        np.add.at(imp[:, c], pos[m], amp[m] * np.where(both[m], rng.uniform(0.6, 1.0, int(m.sum())), 1.0))
    r, w = np.exp(-1.0 / (0.00035 * SR)), 2 * np.pi * 3200 / SR
    cr = _filt(ss.lfilter([1.0], [1.0, -2 * r * np.cos(w), r * r], imp, axis=0), 'bp', (450, 8000), 2)
    cr *= ref * 10 ** (-31 / 20) * amount / (np.sqrt(np.mean(cr ** 2)) + 1e-12)
    kp = rng.poisson(0.22 * amount * n / SR)                               # pops: rare, bigger, duller
    pimp = np.zeros(n)
    np.add.at(pimp, rng.integers(0, n, kp), rng.uniform(0.4, 1.0, kp) * rng.choice([-1.0, 1.0], kp))
    r, w = np.exp(-1.0 / (0.003 * SR)), 2 * np.pi * 700 / SR
    pop = _filt(ss.lfilter([1.0], [1.0, -2 * r * np.cos(w), r * r], pimp), 'low', 2500, 2)
    pop *= ref * 0.8 * amount / (np.abs(pop).max() + 1e-12) if kp else 0.0
    hs = _filt(rng.normal(0, 1, (n, 2)), 'bp', (900, 7500), 1)             # hiss
    hs *= ref * 10 ** (-43 / 20) * amount / (np.sqrt(np.mean(hs ** 2)) + 1e-12)
    return (x + cr + hs + pop[:, None]).astype(np.float32)


def old_record(x, drive=1.8, seed=0):
    """1930s 78 rpm colour: almost mono, band-pass ~300-3000 Hz with a horn bump, gentle tanh saturation, volume flutter."""
    x = _st(x).astype(np.float64)
    rng = np.random.default_rng(seed + 303)
    m, s = x.mean(1), 0.5 * (x[:, 0] - x[:, 1])
    y = _filt(np.stack([m + 0.1 * s, m - 0.1 * s], 1), 'bp', (300, 3000), 2)
    y = y + 0.6 * _filt(y, 'bp', (800, 1600), 1)
    pk = np.percentile(np.abs(y), 99.5) + 1e-12
    y = _filt(np.tanh(drive * y / pk) * pk / np.tanh(drive), 'low', 3800, 2)
    t = np.arange(len(y)) / SR
    g = 1 + 0.035 * np.sin(2 * np.pi * rng.uniform(0.55, 0.9) * t + rng.uniform(0, 6.283)) \
        + 0.025 * np.tanh(_snoise(len(y), 4.0, rng))
    return (y * g[:, None]).astype(np.float32)


# ------------------------------------------------------------------------------------------------------ rooms, reverb
_IRS = {}


def _ir(secs, seed, predelay, hicut):
    """Synthetic decaying-noise IR, stereo decorrelated: lows decay a little faster, highs much faster; unit energy."""
    key = (round(secs, 3), seed, round(predelay, 4), hicut)
    if key in _IRS:
        return _IRS[key]
    rng = np.random.default_rng(seed + 505)
    pd, m = int(predelay * SR), int(secs * 1.15 * SR)
    t = np.arange(m) / SR
    ir = np.zeros((pd + m, 2))
    for c in range(2):
        nz = rng.normal(0, 1, m)
        s = (_filt(nz, 'low', 600, 2) * np.exp(-6.91 * t / (0.85 * secs))
             + _filt(nz, 'bp', (600, 4000), 1) * np.exp(-6.91 * t / secs)
             + 0.7 * _filt(nz, 'high', 4000, 2) * np.exp(-6.91 * t / (0.4 * secs)))
        s *= 1 - np.exp(-t / 0.03)                                         # diffuse build-up
        ir[pd:, c] = _filt(s, 'low', hicut, 2) if hicut else s
    ir /= np.sqrt((ir ** 2).sum(0, keepdims=True)) + 1e-12
    if len(_IRS) > 12:
        _IRS.clear()
    _IRS[key] = ir.astype(np.float32)
    return _IRS[key]


def big_reverb(x, secs=3.5, wet=0.4, seed=0, predelay=0.03, hicut=None, locut=120):
    """Big lush reverb: convolution (scipy fftconvolve) with a synthetic decaying-noise IR, stereo decorrelated; wet 0..1."""
    x = _st(x)
    ir = _ir(secs, seed, predelay, hicut)
    src = _filt(x, 'high', locut, 2) if locut else x
    w = np.stack([ss.fftconvolve(src[:, c], ir[:, c])[:len(x)] for c in range(2)], 1)
    return ((1 - wet) * x + wet * w).astype(np.float32)


def other_room(x, distance=1.0, seed=0):
    """Music from another room / an empty mall: low-pass ~1-1.8 kHz, early reflections, long dark tail, mostly wet, quieter."""
    x = _st(x)
    d = max(0.3, float(distance))
    rng = np.random.default_rng(seed + 404)
    fc = float(np.clip(1800.0 / d ** 0.6, 650, 2600))
    y = _filt(_filt(x, 'low', fc, 4), 'high', 70, 2)
    er = np.zeros((int(0.1 * SR), 2))
    for c in range(2):
        for _ in range(10):
            dt = rng.uniform(0.005, 0.09)
            er[int(dt * SR), c] += rng.uniform(0.3, 0.7) * np.exp(-dt / 0.045) * rng.choice([-1.0, 1.0])
    tail = big_reverb(y, secs=1.6 + 0.8 * d, wet=1.0, seed=seed + 1, predelay=0.015 + 0.01 * d, hicut=fc * 0.75, locut=90)
    out = (0.32 / d) * y + 0.55 * _conv(y, er) + tail
    return (out * 10 ** (-6 * d / 20)).astype(np.float32)


def slowed_reverb(x, rate=0.82, wet=0.45, seed=0):
    """TikTok 'slowed + reverb': resample so pitch AND tempo drop by `rate`, then a big 3.6 s reverb, 40 ms pre-delay, dark tail."""
    import soxr
    y = soxr.resample(_st(x), SR, SR / rate)
    return big_reverb(y, secs=3.6, wet=wet, seed=seed + 7, predelay=0.04, hicut=5000, locut=100)


# ------------------------------------------------------------------------------------------------------ pad, ambience
def _osc(freq, rng):
    """Phase accumulator for a per-sample frequency array -> (PolyBLEP saw, triangle)."""
    dt = freq / SR
    ph = (np.cumsum(dt) + rng.random()) % 1.0
    saw = 2 * ph - 1
    m = ph < dt
    u = ph[m] / dt[m]
    saw[m] -= u + u - u * u - 1
    m = ph > 1 - dt
    u = (ph[m] - 1) / dt[m]
    saw[m] -= u * u + u + u + 1
    return saw, 1 - 4 * np.abs(ph - 0.5)


def lofi_pad(chords, bpm, seed=0, att=None, rel=2.2, bright=1.0):
    """Warm detuned pad: 3 detuned saws + a triangle per note, low-passed, slow attack/release; chords = [([midis], beats)]."""
    rng = np.random.default_rng(seed + 606)
    spb = 60.0 / bpm
    n = int((sum(b for _, b in chords) * spb + rel + 0.5) * SR)
    out = np.zeros((n, 2))
    t0 = 0.0
    for notes, beats in chords:
        dur = beats * spb
        i0 = int(t0 * SR)
        if notes and i0 < n:
            L = min(int((dur + rel) * SR), n - i0)
            env = np.ones(L)
            a = max(2, min(L, int(min(att if att is not None else min(1.4, 0.45 * dur), dur) * SR)))
            env[:a] = np.sin(np.linspace(0, np.pi / 2, a)) ** 2
            s = int(dur * SR)
            if s < L:
                env[s:] *= np.cos(np.linspace(0, np.pi / 2, L - s)) ** 2
            buf = np.zeros((L, 2))
            for m in notes:
                f = float(_mtof(m))
                for det, pan, tri in ((-7.0, -0.6, False), (7.0, 0.6, False), (0.0, 0.0, False), (0.0, 0.0, True)):
                    cents = det + rng.normal(0, 1.5) + 2.0 * np.tanh(_snoise(L, 0.3, rng))
                    saw, tw = _osc(f * 2 ** (cents / 1200), rng)
                    buf += _pan(0.9 * tw if tri else 0.5 * saw, pan)
            out[i0:i0 + L] += buf * env[:, None] / np.sqrt(len(notes))
        t0 += dur
    tt = np.arange(n) / SR
    mv = (0.5 + 0.5 * np.sin(2 * np.pi * tt / rng.uniform(9, 13) + rng.uniform(0, 6.283)))[:, None]   # slow filter drift
    y = _filt(out, 'low', 600 * bright, 2) * (1 - 0.55 * mv) + _filt(out, 'low', 1600 * bright, 2) * 0.55 * mv
    y = _filt(y, 'high', 55, 2)
    return (0.25 * y / (np.abs(y).max() + 1e-9)).astype(np.float32)


def hush(seconds, seed=0, density=1.0):
    """Breathy whisper texture made of shaped filtered noise ('hhhh... shhhh' breaths, no words), panned, very quiet."""
    rng = np.random.default_rng(seed + 707)
    n = int(seconds * SR)
    out = np.zeros((n, 2))
    forms = [(_sos('bp', (420, 800), 2), 1.0), (_sos('bp', (950, 1500), 2), 0.6), (_sos('bp', (2200, 3000), 2), 0.35)]
    s_sh, s_air = _sos('bp', (1900, 5200), 2), _sos('bp', (250, 6000), 1)
    t = rng.uniform(1.0, 3.5)
    while t < seconds - 1.2:
        d = rng.uniform(1.1, 2.6)
        L = int(d * SR)
        nz = rng.normal(0, 1, L + 4096)
        h = sum(g * ss.sosfilt(s, nz)[4096:] for s, g in forms) + 0.3 * ss.sosfilt(s_air, nz)[4096:]
        sh = ss.sosfilt(s_sh, nz)[4096:]
        h /= np.sqrt(np.mean(h ** 2)) + 1e-12
        sh /= np.sqrt(np.mean(sh ** 2)) + 1e-12
        u = np.linspace(0, 1, L)
        mo = (np.zeros(L), np.clip((u - 0.3) / 0.35, 0, 1) ** 1.5, np.ones(L))[rng.choice(3, p=[0.35, 0.4, 0.25])]
        v = h * (1 - mo) + 0.75 * sh * mo                                  # 'hhh', 'hhh-shhh' or 'shhh'
        pk = rng.uniform(0.2, 0.45)
        env = np.where(u < pk, np.sin(np.pi / 2 * u / pk) ** 2, np.cos(np.pi / 2 * np.clip((u - pk) / (1 - pk), 0, 1)) ** 1.6)
        env *= 1 + 0.25 * np.tanh(_snoise(L, 7.0, rng))                    # breath turbulence
        pan = np.clip(rng.uniform(-0.85, 0.85) + rng.choice([-1.0, 1.0]) * 0.3 * (u - 0.5), -1, 1)
        _place(out, _pan(v * env * rng.uniform(0.5, 1.0), pan), int(t * SR))
        t += d + rng.uniform(2.5, 7.0) / max(density, 0.05)
    out = big_reverb(_filt(out, 'low', 8000, 4), secs=1.3, wet=0.3, seed=seed + 3, predelay=0.012)
    return (0.03 * out).astype(np.float32)


def fluoro_hum(seconds, seed=0):
    """Backrooms ambience: 60/120/180 Hz mains hum, a buzzing ballast with slow flicker dips and starter ticks, room air."""
    rng = np.random.default_rng(seed + 808)
    n = int(seconds * SR)
    t = np.arange(n) / SR
    k = np.arange(800) / SR                                                # one exact 60 Hz period at 48 kHz
    cyc = sum(a * np.sin(2 * np.pi * f * k + rng.uniform(0, 6.283)) for f, a in
              ((60, 0.55), (120, 1.0), (180, 0.6), (240, 0.3), (300, 0.2), (360, 0.12), (420, 0.07), (480, 0.05)))
    hum = np.tile(cyc, n // 800 + 1)[:n]
    hum /= np.sqrt(np.mean(hum ** 2)) + 1e-12
    H = np.arange(1, 38)                                                   # ballast: 120 Hz harmonics up to 4.4 kHz
    amp = H ** -1.0 * (1 + 2.5 * np.exp(-((H * 120.0 - 1700) / 650) ** 2))  # + a casing resonance near 1.7 kHz
    kb = np.arange(400) / SR
    bc = (amp[:, None] * np.sin(2 * np.pi * 120 * H[:, None] * kb[None] + rng.uniform(0, 6.283, (len(H), 1)))).sum(0)
    buzz = np.tile(bc, n // 400 + 2)
    buzz /= np.sqrt(np.mean(buzz ** 2)) + 1e-12
    grit = _filt(rng.normal(0, 1, n), 'bp', (1200, 5000), 2) * np.abs(np.sin(2 * np.pi * 60 * t)) ** 10
    grit /= np.sqrt(np.mean(grit ** 2)) + 1e-12
    lamp, ticks, tt = np.ones(n), [], rng.uniform(2.5, 6.0)
    while tt < seconds - 1.0:                                              # flicker: 1-3 quick dips, then a starter tick
        for _ in range(int(rng.integers(1, 4))):
            d = rng.uniform(0.04, 0.2)
            a, b = int(tt * SR), min(n, int((tt + d) * SR))
            if b - a > 8:
                lamp[a:b] *= 1 - rng.uniform(0.5, 0.92) * np.hanning(b - a)
            tt += d + rng.uniform(0.03, 0.14)
        ticks.append(tt)
        tt += rng.uniform(5.0, 12.0)
    lamp *= 1 + 0.1 * np.tanh(_snoise(n, 0.25, rng))
    air = _filt(rng.normal(0, 1, (n, 2)), 'low', 900, 1) + 2.0 * _filt(rng.normal(0, 1, (n, 2)), 'low', 160, 2)
    air /= np.sqrt(np.mean(air ** 2)) + 1e-12
    out = np.repeat((hum * (0.93 + 0.07 * lamp))[:, None], 2, 1)
    out[:, 0] += 10 ** (-9 / 20) * buzz[:n] * lamp + 10 ** (-21 / 20) * grit * lamp
    out[:, 1] += 10 ** (-9 / 20) * buzz[37:37 + n] * lamp + 10 ** (-21 / 20) * np.roll(grit, 61) * lamp
    out += 10 ** (-30 / 20) * air
    csos = _sos('bp', (2000, 6500), 4)
    L = int(0.006 * SR)
    for t1 in ticks:
        c = ss.sosfilt(csos, rng.normal(0, 1, L + 512))[512:] * np.exp(-np.arange(L) / (0.0012 * SR))
        _place(out, _pan(10 ** (-24 / 20) * c / (np.abs(c).max() + 1e-12), rng.uniform(-0.5, 0.5)), int(t1 * SR))
    out = _filt(out, 'low', 10000, 4)
    k = min(n, int(1.2 * SR))
    out[:k] *= np.sin(np.linspace(0, np.pi / 2, k))[:, None] ** 2
    return (0.05 * out).astype(np.float32)


def _splice(pieces, xf):
    """Join audio pieces with short equal-power crossfades."""
    pieces = [p for p in pieces if len(p)]
    out = pieces[0].astype(np.float64)
    fo, fi = np.cos(np.linspace(0, np.pi / 2, xf))[:, None], np.sin(np.linspace(0, np.pi / 2, xf))[:, None]
    for p in pieces[1:]:
        if len(p) <= xf or len(out) <= xf:
            out = np.concatenate([out, p])
        else:
            out = np.concatenate([out[:-xf], out[-xf:] * fo + p[:xf] * fi, p[xf:]])
    return out


def skip_loop(x, seed=0, bpm=70.0, beats_per_bar=3, offset=0.0, skips=None, dropouts=1, fade_db=5.0):
    """'Broken memory' edit: a few half-bar stutters (the record skips), a short muffled dropout, a slow fade in and out."""
    x = _st(x)
    n = len(x)
    secs = n / SR
    rng = np.random.default_rng(seed + 909)
    half = beats_per_bar * 60.0 / bpm / 2
    L, xf = int(half * SR), int(0.008 * SR)
    skips = max(1, int(round(secs / 15))) if skips is None else skips
    grid = offset + half * np.arange(max(0, int((secs - offset) / half)))
    cand = list(grid[(grid > 4.0) & (grid < secs - 6.0)])
    rng.shuffle(cand)
    pick = []
    for c in cand:
        if len(pick) >= skips:
            break
        if all(abs(c - p) > 4 * half for p in pick):
            pick.append(c)
    pieces, cur = [], 0
    for s in sorted(pick):
        a = int(s * SR)
        b = a + L
        if a <= cur or b > n:
            continue
        pieces.append(x[cur:b])
        pieces += [x[a:b]] * int(rng.integers(1, 3))                        # the same half bar again (1-2 times)
        cur = b
    pieces.append(x[cur:])
    y = _fit(_splice(pieces, xf), n).astype(np.float64)
    tt = np.arange(n) / SR
    for _ in range(dropouts if secs >= 12 else 0):                          # the memory goes muffled for a moment
        c0, d = rng.uniform(5.0, secs - 6.0), rng.uniform(0.18, 0.45)
        m = uniform_filter1d(((tt > c0) & (tt < c0 + d)).astype(float), int(0.03 * SR))
        y = y * (1 - m[:, None]) + 0.07 * _filt(y, 'low', 450, 2) * m[:, None]
    ph = np.pi + rng.uniform(-0.4, 0.4)                                     # starts faded, swells in, recedes, ...
    g = 10 ** (-fade_db * (0.5 - 0.5 * np.cos(2 * np.pi * tt / rng.uniform(12, 18) + ph)) / 20)
    return (y * g[:, None]).astype(np.float32)


# ------------------------------------------------------------------------------------------------------ keys, scales
_PC = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
AEOLIAN, HARMONIC = (0, 2, 3, 5, 7, 8, 10), (0, 2, 3, 5, 7, 8, 11)
IONIAN, LYDIAN = (0, 2, 4, 5, 7, 9, 11), (0, 2, 4, 6, 7, 9, 11)


def parse_key(key):
    """'Em' -> (4, True), 'F#' -> (6, False), 'Bbm' -> (10, True): tonic pitch class and whether the key is minor."""
    k = str(key).strip()
    pc, r = _PC[k[0].upper()], k[1:]
    if r[:1] == '#':
        pc, r = pc + 1, r[1:]
    elif r[:1] == 'b':
        pc, r = pc - 1, r[1:]
    return pc % 12, r.lower().startswith('m') and not r.lower().startswith('maj')


def _tonic(pc, lo):
    """MIDI note of pitch class pc inside [lo, lo + 11]."""
    return lo + (pc - lo) % 12


def _deg(d, scale):
    """Scale degree (0 = tonic; negative or > 6 wrap by octaves; 'lt' = leading tone) -> semitones above the tonic."""
    if d == 'lt':
        return -1
    o, i = divmod(int(d), 7)
    return 12 * o + scale[i]


# ------------------------------------------------------------------------------------------------------------- beds
# dream_box motif - ORIGINAL, written for this toolkit. 4 bars of 4/4 in scale degrees (0 = tonic, 7 = octave up,
# 'lt' = leading tone). Phrase A falls back and ends open on the dominant; phrase B climbs instead and comes home.
_DB_A = [[(4, 1.5), (3, .5), (2, 1), (4, 1)],
         [(7, .5), (6, .5), (4, .5), (2, .5), (4, 2)],
         [(3, 1.5), (2, .5), (1, 1), (3, 1)],
         [(1, 2), (0, 1), ('lt', 1)]]
_DB_B = _DB_A[:2] + [[(5, 1.5), (4, .5), (3, 1), (5, 1)],
                     [(4, 1), (3, .5), (1, .5), (0, 2)]]
# chords per bar: [(root degree, beats, scale or None = the key's own scale)]; minor keys: i VI iv V (harmonic minor V),
# major keys use the lydian scale: I vi II V (the bright raised 4th).
_DB_CH = {True: ([[(0, 4, None)], [(5, 4, None)], [(3, 4, None)], [(4, 4, HARMONIC)]],
                 [[(0, 4, None)], [(5, 4, None)], [(3, 4, None)], [(4, 2, HARMONIC), (0, 2, None)]]),
          False: ([[(0, 4, None)], [(5, 4, None)], [(1, 4, None)], [(4, 4, None)]],
                  [[(0, 4, None)], [(5, 4, None)], [(1, 4, None)], [(4, 2, None), (0, 2, None)]])}


def _dream_events(seconds, key, bpm, seed, lead=0.8):
    """dream_box score: comb events [(beat, midi, vel)] + pad chords; intro bar, then phrases A, B, A2 (thirds), B2 (worn)."""
    pc, minor = parse_key(key)
    sc = AEOLIAN if minor else LYDIAN
    rng = np.random.default_rng(seed + 21)
    T = _tonic(pc, 72)                                                     # melody tonic in C5..B5
    spb = 60.0 / bpm
    lb = lead / spb
    nbars = int(np.ceil(max(0.0, seconds - lead) / (4 * spb))) + 1
    chA, chB = _DB_CH[minor]
    ev, pad = [], [([], lb)]
    seq = [('intro', 0)] + [(('A', 'B', 'A2', 'B2')[(j // 4) % 4], j % 4) for j in range(nbars)]
    for k, (kind, bi) in enumerate(seq[:nbars]):
        b0 = lb + 4 * k
        segs = [(0, 4, None)] if kind == 'intro' else (chB if kind in ('B', 'B2') else chA)[bi]
        sb, spans = 0.0, []
        for root, L, ov in segs:                                           # pad chord + comb accompaniment
            s = ov or sc
            r = _deg(root, s)
            third, fifth = _deg(root + 2, s) - r, _deg(root + 4, s) - r
            sev, ninth = _deg(root + 6, s) - r, _deg(root + 8, s) - r
            pr = _tonic((T + r) % 12, 47)
            pad.append(([pr, pr + third, pr + fifth, pr + sev] + ([pr + ninth] if root in (0, 3) else []), L))
            low = _tonic((T + r) % 12, 48)
            pat = ([(0, 0, .55), (1, fifth, .42), (1.5, 12, .4), (2, 12 + third, .42), (3, fifth, .4)] if L >= 4
                   else [(0, 0, .5), (1, fifth, .4), (1.5, 12, .38)])
            for pb, iv, v in pat:
                ev.append((b0 + sb + pb, low + iv, v))
            spans.append((sb, sb + L, s))
            sb += L
        if kind == 'intro':
            continue
        mel = (_DB_B if kind in ('B', 'B2') else _DB_A)[bi]
        drop = int(rng.integers(1, len(mel))) if kind == 'B2' and bi < 3 and rng.random() < 0.6 else -1
        mb = 0.0
        for j, (d, L) in enumerate(mel):
            s = next(sp[2] for sp in spans if sp[0] <= mb < sp[1])
            if j != drop:                                                  # B2: a worn tooth simply doesn't sound
                ev.append((b0 + mb, T + _deg(d, s), 0.9 if mb == 0 else 0.8))
                if kind == 'A2' and L >= 1 and d != 'lt':
                    ev.append((b0 + mb, T + _deg(d - 2, s), 0.45))            # a soft third below
            mb += L
        if kind == 'A2' and bi == 1:
            ev.append((b0 - 0.12, T + _deg(8, sc), 0.35))                  # grace note into the high bar
        if kind == 'B2' and bi == 3:
            ev.append((b0 + 3.0, T + 12, 0.35))                            # the last note echoes an octave up
    return ev, pad


def _bed_dream(seconds, key, bpm, seed, wobble=1.0):
    """dream_box: the original comb motif + soft lofi pad, light vinyl, big reverb, then the whole thing on tape."""
    n = int(seconds * SR)
    ev, chords = _dream_events(seconds + 2, key, bpm, seed)
    box = _fit(_box_render(ev, bpm, seed, tick=0.35, length=seconds + 0.5), n)
    pad = _fit(lofi_pad(chords, bpm, seed, bright=0.85), n)
    mix = vinyl(_to_lufs(box, -20) + _to_lufs(pad, -27), 0.35, seed)
    mix = big_reverb(mix, 3.2, 0.38, seed)
    return tape_wobble(mix, wobble, seed) if wobble else mix


def _bed_backrooms(seconds, key, bpm, seed):
    """backrooms: fluorescent hum + the dream_box motif heard through walls far away + an occasional hush."""
    n = int(seconds * SR)
    rng = np.random.default_rng(seed + 61)
    ev, _ = _dream_events(seconds + 2, key, bpm * 0.9, seed + 1, lead=2.5)
    ev = [e for e in ev if e[2] >= 0.6 or rng.random() < 0.35]              # the tune + a few comb notes
    box = _fit(_box_render(ev, bpm * 0.9, seed + 1, length=seconds + 0.5), n)
    far = other_room(tape_wobble(box, 1.0, seed + 2), 2.4, seed)
    t = np.arange(n) / SR                                                  # it comes and goes, like passing doors
    far = far * (10 ** (-8 * (0.5 - 0.5 * np.cos(2 * np.pi * t / rng.uniform(17, 23) + rng.uniform(0, 6.283))) / 20))[:, None]
    return _to_lufs(fluoro_hum(seconds, seed), -25) + _to_lufs(far, -26.5) + _to_lufs(hush(seconds, seed, 0.7), -34)


# burning_ballroom waltz - ORIGINAL, written for this toolkit. 16 bars of slow 3/4 in a MAJOR key (minor keys play it
# in their relative major), 1930s salon harmony. Melody: (bar, beat, semitones from the tonic, beats).
_BW_MEL = [(1, 0, 7, 2), (1, 2, 4, 1), (2, 0, 7, 2), (2, 2, 10, 1), (3, 0, 9, 3), (4, 0, 5, 1), (4, 1, 2, 1), (4, 2, -1, 1),
           (5, 0, 0, 2), (5, 2, 4, 1), (6, 0, 7, 2), (6, 2, 10, 1), (7, 0, 9, 2), (7, 2, 5, 1), (8, 0, 2, 3),
           (9, 0, 7, 2), (9, 2, 4, 1), (10, 0, 7, 2), (10, 2, 10, 1), (11, 0, 9, 2), (11, 2, 14, 1),
           (12, 0, 12, 1), (12, 1, 11, 1), (12, 2, 9, 1), (13, 0, 12, 2), (13, 2, 9, 1), (14, 0, 8, 2), (14, 2, 5, 1),
           (15, 0, 4, 2), (15, 2, 7, 1), (16, 0, 2, 2), (16, 2, 5, 1)]
# (bass, chord tones) per bar: I6 #Idim7 ii7 V7 | I6/5 VI7b9 ii7 V7 | I6 #Idim7 ii7 V7 | IVmaj7 iv6 I/5 V7
_BW_CH = [(-24, (-8, -5, -3)), (-23, (-8, -5, -2)), (-22, (-7, -3, 0)), (-17, (-10, -7, -1)),
          (-17, (-8, -5, -3)), (-15, (-11, -5, -2)), (-22, (-7, -3, 0)), (-17, (-10, -7, -1)),
          (-24, (-8, -5, -3)), (-23, (-8, -5, -2)), (-22, (-7, -3, 0)), (-17, (-10, -7, -1)),
          (-19, (-8, -3, 0)), (-19, (-10, -4, 0)), (-17, (-8, -5, 0)), (-17, (-10, -7, -1))]


def _orch():
    """Import orch.py (the VSCO 2 CE sampler) from the toolkit's folder."""
    if _HERE not in sys.path:
        sys.path.insert(0, _HERE)
    import orch
    return orch


def _bed_ballroom(seconds, key, bpm, seed):
    """burning_ballroom: an original slow waltz (piano, far strings, harp) on a worn 78, skipping, from another room."""
    import soxr
    orch = _orch()
    pc, minor = parse_key(key)
    T = _tonic((pc + 3) % 12 if minor else pc, 62)
    spb = 60.0 / bpm
    bar, t0 = 3 * spb, 0.7
    S = orch.Score(seconds + 3.0, seed=seed + 31)
    for k in range(int(np.ceil((seconds - t0) / bar)) + 1):               # bar 0 = intro, then the 16 bars, looping
        tb = t0 + k * bar
        if tb > seconds:
            break
        i = (k - 1) % 16 if k else 0
        bass, tones = _BW_CH[i]
        S.note('piano', tb, T + bass, bar * 0.85, 0.42)                    # oom ...
        for b in (1, 2):
            S.chord('piano', tb + b * spb, [T + u for u in tones], spb * 0.7, 0.26)   # ... pah pah
        S.note('cb_sus', tb, T + bass, spb * 1.1, 0.32, att=0.03)
        S.note('vc_sus', tb, T + bass + 12, bar + 0.1, 0.12, att=0.45)    # far, soft string glow
        S.note('vla_sus', tb, T + tones[1], bar + 0.1, 0.14, att=0.5)
        if k and i % 4 == 3:
            S.arp('harp', tb, [T + bass + 12] + [T + u + 12 for u in tones], 0.08, 1.6, 0.36)
    S.note('piano', t0 + 2 * spb, T + 4, spb, 0.5)                         # pickup into bar 1
    p = 0
    while t0 + 16 * bar * p < seconds:
        base = t0 + 16 * bar * p
        for bi, beat, semi, d in _BW_MEL:
            t = base + bi * bar + beat * spb
            if t > seconds:
                break
            S.note('piano', t, T + semi, d * spb * 0.95, 0.56 if beat == 0 else 0.5)
            if p or bi >= 9:                                               # far violins join on the second half
                S.note('vln_sus', t, T + semi, d * spb + 0.05, 0.36, legato=True)
        p += 1
    y = soxr.resample(S.render(verb=0.2, verb_secs=1.8), orch.SR, SR)
    y = tape_wobble(vinyl(old_record(y, seed=seed), 0.9, seed), 0.6, seed + 3)
    y = skip_loop(y, seed, bpm=bpm, beats_per_bar=3, offset=t0 + bar)
    return other_room(y, 1.15, seed)


# comfort_pad - ORIGINAL. Major-centred (minor keys use their relative major): IVmaj9 V6/9 iii7 vi9 IVmaj9 V6/9 Imaj9 Imaj9,
# two bars each; (bass, upper tones) in semitones from the tonic, and a sparse piano line (beat, semitones).
_CP = [(-19, (-3, 0, 4, 7)), (-17, (-1, 2, 4, 9)), (-20, (-5, -1, 2, 4)), (-15, (-5, -1, 0, 4)),
       (-19, (-3, 0, 4, 7)), (-17, (-1, 2, 4, 9)), (-12, (-5, -1, 2, 4)), (-12, (-5, -1, 2, 7))]
_CP_MEL = [((1, 9), (2.5, 7), (4, 4), (6, 0)), ((1, 11), (2.5, 9), (4, 7), (6.5, 2)), ((1, 7), (2.5, 4), (4, 11)),
           ((1, 12), (3, 11), (4.5, 4), (6, 7)), ((1, 9), (2, 12), (3.5, 14), (5, 9)), ((1, 11), (2.5, 14), (4, 7)),
           ((1, 4), (2.5, 7), (4, 11), (6, 14)), ((1, 12), (5, 7))]


def _bed_comfort(seconds, key, bpm, seed):
    """comfort_pad: slow maj7 / add9 pad, a few soft felt-piano notes, gentle reverb, tape and vinyl."""
    import soxr
    orch = _orch()
    pc, minor = parse_key(key)
    M = (pc + 3) % 12 if minor else pc
    T, Tp = _tonic(M, 59), _tonic(M, 64)
    spb, L, lead = 60.0 / bpm, 8, 0.5
    n = int(seconds * SR)
    rng = np.random.default_rng(seed + 42)
    nch = int(np.ceil(seconds / (L * spb))) + 1
    chords = [([], lead / spb)] + [([T + _CP[i % 8][0]] + [T + u for u in _CP[i % 8][1]], L) for i in range(nch)]
    pad = _fit(lofi_pad(chords, bpm, seed, att=2.0, rel=3.0), n)
    S = orch.Score(seconds + 3.0, seed=seed + 41)
    for i in range(1, nch):                                                # the piano waits one chord, then answers
        for b, s in _CP_MEL[i % 8]:
            t = lead + (i * L + b) * spb
            if t < seconds - 1.0:
                S.note('piano', t, Tp + s, 2.5 * spb, 0.3 + 0.06 * rng.random())
    pno = _fit(_filt(soxr.resample(S.render(verb=0.1, comp=False), orch.SR, SR), 'low', 3000, 2), n)
    mix = big_reverb(_to_lufs(pad, -21) + _to_lufs(pno, -23), 2.8, 0.32, seed)
    return vinyl(tape_wobble(mix, 0.8, seed), 0.55, seed)


def _bed_slowed(seconds, key, bpm, seed, rate=0.82):
    """slowed: the dream_box bed through slowed_reverb(0.82)."""
    return _fit(slowed_reverb(_bed_dream(seconds * rate + 1.0, key, bpm, seed), rate, 0.45, seed), int(seconds * SR))


_RAW = {'dream_box': _bed_dream, 'burning_ballroom': _bed_ballroom, 'comfort_pad': _bed_comfort,
        'backrooms': _bed_backrooms, 'slowed': _bed_slowed}


def make_bed(style, seconds, key='Em', bpm=70, seed=0, target=-18.0, tp=-1.5):
    """Full bed: dream_box | burning_ballroom | comfort_pad | backrooms | slowed -> stereo float32 (target=None: raw mix)."""
    if style not in _RAW:
        raise ValueError(f'unknown style {style!r}; use one of {STYLES}')
    raw = _fit(_RAW[style](float(seconds), key, float(bpm), int(seed)), int(round(seconds * SR)))
    return raw if target is None else master(raw, target, tp)


# ------------------------------------------------------------------------------------------------------ self-checks
def analyse(x):
    """Self-check numbers: sample / true peak, LUFS, longest silence (<-60 dBFS), DC, spectral centroid, energy >18 kHz."""
    x = _st(x).astype(np.float64)
    hop = int(0.05 * SR)
    nf = len(x) // hop
    fr = 10 * np.log10((x[:nf * hop] ** 2).mean(1).reshape(nf, hop).mean(1) + 1e-20)
    d = np.diff(np.concatenate([[0], (fr < -60).astype(int), [0]]))
    runs = np.where(d == -1)[0] - np.where(d == 1)[0]
    f, P = ss.welch(x.mean(1), SR, nperseg=8192)
    return dict(seconds=round(len(x) / SR, 2), peak_dbfs=round(20 * np.log10(np.abs(x).max() + 1e-12), 2),
                true_peak_dbtp=round(true_peak_db(x), 2), lufs=round(lufs(x), 2),
                longest_silence_s=round(float(runs.max()) * 0.05 if len(runs) else 0.0, 2),
                dc=[float('%.1e' % v) for v in x.mean(0)], centroid_hz=int((f * P).sum() / P.sum()),
                above_18k_db=round(float(10 * np.log10(P[f > 18000].sum() / P.sum() + 1e-30)), 1))


def spectrogram_png(x, path, title=''):
    """Save an 800x300 log-frequency spectrogram PNG (dashed line at 18 kHz) for a quick visual check."""
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    f, t, Z = ss.stft(_st(x).mean(1).astype(np.float64), SR, nperseg=4096, noverlap=2048)
    P = np.abs(Z) ** 2
    edges = np.geomspace(30, 24000, 241)
    idx = np.searchsorted(f, edges)
    D = 10 * np.log10(np.array([P[a:max(b, a + 1)].mean(0) for a, b in zip(idx[:-1], idx[1:])]) + 1e-14)
    fig = plt.figure(figsize=(8, 3), dpi=100)
    ax = fig.add_axes([0.075, 0.16, 0.91, 0.74])
    ax.imshow(D, aspect='auto', origin='lower', extent=[t[0], t[-1], 0, len(edges) - 1], vmin=D.max() - 90, vmax=D.max(),
              cmap='magma', interpolation='nearest')
    pos = lambda hz: float(np.interp(np.log(hz), np.log(edges), np.arange(len(edges))))
    ticks = [50, 100, 250, 500, 1000, 2500, 5000, 10000, 18000]
    ax.set_yticks([pos(v) for v in ticks])
    ax.set_yticklabels(['50', '100', '250', '500', '1k', '2.5k', '5k', '10k', '18k'], fontsize=7)
    ax.axhline(pos(18000), color='c', ls='--', lw=0.8)
    ax.tick_params(axis='x', labelsize=7)
    ax.set_xlabel('seconds', fontsize=7)
    ax.set_ylabel('Hz', fontsize=7)
    ax.set_title(title, fontsize=8)
    fig.savefig(path)
    plt.close(fig)


def _decode(path):
    """Read any audio file through ffmpeg as 48 kHz stereo float32."""
    import subprocess
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


DEMOS = [('1_dream_box', 'dream_box', 'Em', 70, 3), ('2_burning_ballroom', 'burning_ballroom', 'Em', 84, 5),
         ('3_comfort_pad', 'comfort_pad', 'Em', 64, 7), ('4_backrooms', 'backrooms', 'Em', 70, 9),
         ('5_slowed', 'slowed', 'Em', 70, 3)]


def demo(outdir, name, style, key, bpm, seed, secs=45.0):
    """Render one demo: -16 LUFS bed -> 192 kbps MP3 -> decode it again -> self-check numbers + spectrogram PNG."""
    import subprocess
    import soundfile as sf
    x = make_bed(style, secs, key, bpm, seed, target=-16.0, tp=-2.0)        # margin for MP3 overshoot
    tmp = os.path.join(outdir, '_tmp_' + name + '.wav')
    sf.write(tmp, x, SR, subtype='FLOAT')
    mp3 = os.path.join(outdir, name + '.mp3')
    try:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-c:a', 'libmp3lame', '-b:a', '192k', mp3], check=True)
    finally:
        os.remove(tmp)
    y = _decode(mp3)
    a = analyse(y)
    spectrogram_png(y, os.path.join(outdir, name + '.png'),
                    f'{name}  ({style}, {key}, {bpm:g} bpm)  {a["lufs"]} LUFS  centroid {a["centroid_hz"]} Hz')
    return a


def _warp_cents(a, b, win=2048, hop=480, maxlag=800):
    """Pitch deviation (cents) of b against a, from the local time-warp found by band-limited PHAT cross-correlation."""
    am = _filt(_st(a).mean(1).astype(np.float64), 'bp', (300, 6000), 2)
    bm = _filt(_st(b).mean(1).astype(np.float64), 'bp', (300, 6000), 2)
    st = np.arange(maxlag, len(am) - win - maxlag, hop)
    idx = st[:, None] + np.arange(win)[None]
    w = np.hanning(win)
    A, B = am[idx] * w, bm[idx] * w
    nfft = 2 * win
    X = np.fft.rfft(B, nfft) * np.conj(np.fft.rfft(A, nfft))
    fq = np.fft.rfftfreq(nfft, 1 / SR)
    X = np.where((fq > 300) & (fq < 6000), X / (np.abs(X) + 1e-12), 0)
    cc = np.fft.irfft(X, nfft)
    cc = np.concatenate([cc[:, -maxlag:], cc[:, :maxlag + 1]], 1)
    k = np.clip(cc.argmax(1), 1, 2 * maxlag - 1)
    r = np.arange(len(k))
    y0, y1, y2 = cc[r, k - 1], cc[r, k], cc[r, k + 1]
    lag = k - maxlag + 0.5 * (y0 - y2) / (y0 - 2 * y1 + y2 - 1e-12)
    e = (A ** 2).sum(1)
    ok = e > 1e-3 * e.max()
    lag = np.interp(np.arange(len(lag)), np.where(ok)[0], lag[ok])
    dl = ss.savgol_filter(lag, 9, 2, deriv=1) / hop
    return (1200 * np.log2(1 - dl))[4:-4]


def selftest():
    """Music-box aliasing check (raw comb up to C8) + tape_wobble depth on dream_box's first 8 s (with vs without)."""
    out = {}
    box = music_box([(m, 0.5, 0.9) for m in range(60, 109, 2)], 120, seed=1)
    out['music_box_raw_above_18k_db'] = analyse(box)['above_18k_db']
    ev, _ = _dream_events(47, 'Em', 70, 3)
    out['dream_box_comb_raw_above_18k_db'] = analyse(_box_render(ev, 70, 3, tick=0.35, length=45.5))['above_18k_db']
    dry = _bed_dream(8.0, 'Em', 70, 3, wobble=0)
    wet = _bed_dream(8.0, 'Em', 70, 3, wobble=1.0)
    _, design = tape_wobble(dry, 1.0, 3, return_cents=True)
    c = _warp_cents(dry, wet)
    out['wobble_design_peak_cents'] = round(float(np.abs(design).max()), 2)
    out['wobble_measured_peak_cents'] = round(float(np.abs(c).max()), 2)
    out['wobble_measured_rms_cents'] = round(float(np.sqrt(np.mean(c ** 2))), 2)
    return out


def main(argv):
    """Command line: STYLE SECONDS KEY BPM SEED OUT.wav | check FILE... | demos OUTDIR [STYLE...] | selftest."""
    import json
    if len(argv) >= 3 and argv[1] == 'check':
        for p in argv[2:]:
            print(os.path.basename(p), json.dumps(analyse(_decode(p))))
        return 0
    if len(argv) >= 3 and argv[1] == 'demos':
        os.makedirs(argv[2], exist_ok=True)
        for d in DEMOS:
            if len(argv) == 3 or d[1] in argv[3:] or d[0] in argv[3:]:
                print(d[0], json.dumps(demo(argv[2], *d)), flush=True)
        return 0
    if len(argv) == 2 and argv[1] == 'selftest':
        print(json.dumps(selftest()))
        return 0
    if len(argv) != 7 or argv[1] not in STYLES:
        print(__doc__)
        return 2
    import soundfile as sf
    style, secs, key, bpm, seed, path = argv[1], float(argv[2]), argv[3], float(argv[4]), int(argv[5]), argv[6]
    x = make_bed(style, secs, key, bpm, seed)
    sf.write(path, x, SR, subtype='FLOAT')
    print(path, json.dumps(analyse(x)))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
