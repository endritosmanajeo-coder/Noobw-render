# sound37.py (p37, NEVER PULL THE ROPE): every effect, the music and the mix of the film in one file.
#   python3 sound37.py          build/timeline.json + build/voices.json + v/final_*.wav  ->  build/mix.wav (48 kHz stereo, as long as the film, loops) + build/marks.json
#   python3 sound37.py check    the same, plus measurements of every sound (who hides whom on a phone speaker, silence, loop point)
#   All times come from the timeline: change it, run this again. Takes about 40 s on one core.
#   Real recordings: CC0 clips of FSD50K (v/real/ID.wav, list in v/real/src.json). Orchestra: VSCO 2 CE (CC0) through bl/orch.py. Everything else is made here.
#   Music: written for this story. One lullaby of five notes, B C B G A#, "NE-ver PULL the ROPE". It belongs to the rope and is in every cue.
import sys, os, json, subprocess
sys.dont_write_bytecode = True
for _k in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS'): os.environ.setdefault(_k, '2')
sys.path.insert(0, '/home/claude/bl')
import numpy as np, soundfile as sf, scipy.signal as ss, scipy.fft as sfft, soxr
from scipy.ndimage import minimum_filter1d, uniform_filter1d
import orch
from numpy import pi
P = '/home/claude/p37'; B = P + '/build'; V = P + '/v'; SR = 48000; FPS = 24

# ================================================================ 1. TOOLKIT
def db(v): return 10 ** (v / 20)
def T(d): return np.arange(int(round(d * SR))) / SR
def st(x): return np.stack([x, x], 1) if x.ndim == 1 else x                    # mono -> stereo
def mono(x): return x if x.ndim == 1 else x.mean(1)
def pk(x, g=1.0): return x * (g / (np.abs(x).max() + 1e-12))
def rng(seed): return np.random.default_rng(seed)
def filt(x, lo=None, hi=None, o=2):
    """high-pass at lo, low-pass at hi (Hz)"""
    if lo: x = ss.sosfilt(ss.butter(o, lo / (SR / 2), 'high', output='sos'), x, axis=0)
    if hi and hi < 23000: x = ss.sosfilt(ss.butter(o, hi / (SR / 2), 'low', output='sos'), x, axis=0)
    return x
def bell(x, f0, gain, q=1.0):
    """parametric equaliser: lift or cut around f0"""
    A = 10 ** (gain / 40); w = 2 * pi * f0 / SR; al = np.sin(w) / (2 * q); b = np.array([1 + al * A, -2 * np.cos(w), 1 - al * A]); a = np.array([1 + al / A, -2 * np.cos(w), 1 - al / A]); return ss.lfilter(b / a[0], a / a[0], x, axis=0)
def fade(x, a=.003, b=.012):
    x = x.copy(); n = len(x); k = min(n, max(2, int(a * SR))); w = np.sin(np.linspace(0, pi / 2, k)) ** 2; x[:k] = (x[:k].T * w).T; k = min(n, max(2, int(b * SR))); w = np.cos(np.linspace(0, pi / 2, k)) ** 2; x[-k:] = (x[-k:].T * w).T; return x
def env(x, *pts):
    """volume curve: (second, gain), (second, gain) ..."""
    g = np.interp(np.arange(len(x)) / SR, [p[0] for p in pts], [p[1] for p in pts]); return (x.T * g).T
def sat(x, drive=2.0): return np.tanh(drive * pk(x)) / np.tanh(drive)
def curve(*pts):
    """smooth function of 0..1 through (u, value) points, blended on a log scale"""
    x = [p[0] for p in pts]; v = np.log(np.maximum([p[1] for p in pts], 1e-5)); return lambda u: np.exp(np.interp(u, x, v))
def wander(n, rate, r):
    """slow random curve, `rate` turns per second, unit RMS"""
    k = max(5, int(n / SR * rate) + 5); from_ = np.linspace(1, k - 3, n); c = r.normal(0, 1, k); i = from_.astype(int); u = from_ - i; a, b, c2, d = c[i - 1], c[i], c[i + 1], c[i + 2]
    y = b + .5 * u * (c2 - a + u * (2 * a - 5 * b + 4 * c2 - d + u * (3 * (b - c2) + d - a))); return y / (y.std() + 1e-9)
def lay(d, *parts):
    """layer sounds: (sound, start in s, gain). Stereo if one of them is."""
    n = int(d * SR); two = any(p[0].ndim == 2 for p in parts); z = np.zeros((n, 2)) if two else np.zeros(n)
    for y, t, g in parts:
        y = st(y) if two else y; i = int(t * SR); y = y[-i:] if i < 0 else y; i = max(0, i); m = min(len(y), n - i)
        if m > 0: z[i:i + m] += y[:m] * g
    return z
def pan(x, p):
    """place a sound: -1 left ... +1 right. A stereo sound keeps half of its own width"""
    a = (np.clip(p, -1, 1) + 1) * pi / 4; m = mono(x); s = (x[:, 0] - x[:, 1]) * .5 if x.ndim == 2 else 0; return np.stack([m * np.cos(a) * 1.41 + s * .6, m * np.sin(a) * 1.41 - s * .6], 1)
def sweep_pan(x, p0, p1):
    """a sound that travels from p0 to p1"""
    m = mono(x); a = (np.linspace(p0, p1, len(m)) + 1) * pi / 4; return np.stack([m * np.cos(a) * 1.41, m * np.sin(a) * 1.41], 1)
def bend(x, *pts):
    """tape speed: (share of the length, semitones). Glissandi, dives, things that lose power"""
    n = len(x); u = np.linspace(0, 1, n); r = 2 ** (np.interp(u, [p[0] for p in pts], [p[1] for p in pts]) / 12); pos = np.concatenate([[0], np.cumsum(r)[:-1]]); pos = pos[pos < n - 2]; i = pos.astype(int); f = pos - i
    if x.ndim == 2: f = f[:, None]
    return x[i] * (1 - f) + x[i + 1] * f
def rb(x, tempo=1.0, semis=0.0, formant=False):
    """rubberband: speed and pitch apart from each other; formant=False: the body gets bigger too"""
    c = 1 if x.ndim == 1 else 2; q = subprocess.run(['ffmpeg', '-loglevel', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', str(c), '-i', '-', '-af', f"apad=pad_dur=0.3,rubberband=tempo={tempo}:pitch={2 ** (semis / 12):.6f}:pitchq=quality:transients=smooth:window=short:formant={'preserved' if formant else 'shifted'}", '-f', 'f32le', '-'], input=x.astype(np.float32).tobytes(), capture_output=True)
    y = np.frombuffer(q.stdout, np.float32).astype(np.float64); y = y if c == 1 else y.reshape(-1, 2); return y[:int(len(x) / tempo)]
_REC = {}
def rec(cid, a=0.0, b=None, speed=1.0, lo=60, hi=None, fi=.003, fo=.02):
    """a piece of a real recording: seconds a..b of clip cid. speed < 1: slower and deeper like tape, small things become giants"""
    if cid not in _REC: x, sr = sf.read(f'{V}/real/{cid}.wav', dtype='float64'); _REC[cid] = (mono(x), sr, json.load(open(f'{V}/real/src.json'))[cid].get('from', 0.0))
    x, sr, o = _REC[cid]; a -= o; b = len(x) / sr if b is None else b - o; y = x[max(0, int(a * sr)):int(b * sr)]; y = soxr.resample(y, sr * speed, SR, quality='HQ'); y = np.concatenate([np.zeros(1200), y]); return pk(fade(filt(y, lo, hi)[1200:], fi, fo))
def modal(exc, modes, tail=.4):
    """things that ring: an excitation through a bank of resonances (Hz, ring time T60 in s, gain)"""
    x = np.concatenate([exc, np.zeros(int(tail * SR))]); y = np.zeros(len(x))
    for f, t60, g in modes: r = 10 ** (-3 / (t60 * SR)); w = 2 * pi * f / SR; y += ss.lfilter([g * np.sin(w)], [1, -2 * r * np.cos(w), r * r], x)
    return y
def burst(ms, r, lo=200, hi=12000): n = max(8, int(ms / 1000 * SR)); return pk(filt(np.concatenate([r.normal(0, 1, n) * np.hanning(n), np.zeros(240)]), lo, hi, 1))   # a contact
def thud(f0, drop, tau, d=.4, at=.003, k=30): t = T(d); return np.sin(2 * pi * np.cumsum(f0 + drop * np.exp(-t * k)) / SR) * np.exp(-t / tau) * np.minimum(1, t / at)   # a deep hit whose pitch falls
def air(d, shape, seed=0, width=.8, nfft=2048):
    """moving air: noise whose spectrum changes. shape(u, f) -> gain, u = 0..1 along the sound (column), f = Hz (row). Stereo, the lows stay in the middle"""
    r = rng(seed); n = int(d * SR); hop = nfft // 4; k = n // hop + 5; f = np.arange(nfft // 2 + 1) * SR / nfft; u = np.clip((np.arange(k) - 2) * hop / n, 0, 1)[:, None]; G = shape(u, f[None]); w = np.hanning(nfft + 1)[:-1]; wd = width * np.clip((f - 90) / 300, 0, 1)[None]; out = np.zeros((n + 4 * nfft, 2))
    q = lambda: r.normal(0, 1, G.shape) + 1j * r.normal(0, 1, G.shape); com = q() * np.sqrt(1 - wd ** 2 / 1.0001)
    for c in range(2):
        y = sfft.irfft((com + q() * wd) * G, nfft, axis=1) * w
        for j in range(4): z = y[j::4].reshape(-1); out[j * hop:j * hop + len(z), c] += z
    return out[2 * hop:2 * hop + n]
def band(f, f0, octs): return np.exp(-(np.log2(np.maximum(f, 20) / f0) / octs) ** 2)      # a soft band around f0 for air()
def stick(d, rate, modes, amp, seed, jit=.10, sharp=.4, grit=.3):
    """stick-slip: rope, wood, skin and metal under load stick, slip, stick ... rate(u) slips per second, amp(u) loudness"""
    r = rng(seed); n = int(d * SR); ex = np.zeros(n + 400); t = .002
    while t < d - .002:
        u = t / d; f = max(2.0, rate(u)); q = np.clip(60 / f, .12, 1); w = max(3, int(SR * min(.0014, .22 / f) * r.uniform(.7, 1.3))); s = np.concatenate([np.linspace(0, 1, w), -np.linspace(1, 0, max(2, int(w * sharp)))]) * r.uniform(1 - .7 * q, 1 + .5 * q) * amp(u); i = int(t * SR); ex[i:i + len(s)] += s[:len(ex) - i]; t += np.exp(r.normal(0, jit * q)) / f
    ex = np.diff(ex, prepend=0); y = pk(modal(ex, modes, .25)); return pk(np.tanh(1.6 * (y + grit * pk(filt(np.concatenate([ex, np.zeros(len(y) - len(ex))]), 700, 7000, 1)))))
def bubbles(d, dens, lo, hi, seed, amp=lambda u: 1.0, up=1.2):
    """wet: many small bubbles and strings of slime that pop"""
    r = rng(seed); z = np.zeros(int(d * SR) + 6000)
    for t in np.sort(r.uniform(0, d, r.poisson(dens * d))): q = np.exp(r.uniform(np.log(.004), np.log(.030))); s = T(q); f = np.exp(r.uniform(np.log(lo), np.log(hi))); y = np.sin(2 * pi * np.cumsum(f * (1 + up * (s / q) ** 2)) / SR) * np.sin(pi * s / q) ** .7 * np.exp(-2 * s / q) * min(4, r.pareto(2.2) + .15) * amp(t / d); i = int(t * SR); z[i:i + len(y)] += y
    return z
def strands(d, dens, lo, hi, seed, amp):
    """hair, fibres, rope over stone: thousands of tiny ticks whose number and loudness follow the movement"""
    r = rng(seed); n = int(d * SR); x = np.zeros((n, 2))
    for c in range(2): k = r.poisson(dens * d); p = (r.random(k) * n).astype(int); g = amp(p / n); on = r.random(k) < np.clip(g, 0, 1); np.add.at(x[:, c], p[on], (r.pareto(2.6, k) * r.choice([-1, 1], k) * g)[on].clip(-6, 6))
    return filt(x, lo, hi, 1)
_IR = {}
def space(name):
    """rooms (stereo echo of a single click): street, sky, cloud, throat"""
    if name in _IR: return _IR[name]
    lo, hi, pre, build, cut, slaps = dict(street=(1.25, .55, .012, .010, 5200, (.043, .071, .098, .139, .187, .243)), sky=(6.5, 1.7, .070, .16, 3000, (.31, .52)), cloud=(2.2, .5, .02, .05, 1400, ()), throat=(.9, .5, .004, .006, 2600, (.011, .019, .031)))[name]
    r = rng(sum(map(ord, name))); n = int(lo * 1.05 * SR); t = np.arange(n) / SR; ir = np.zeros((n, 2))
    for c in range(2):
        x = r.normal(0, 1, n); a = filt(x, 70, 500, 1) * np.exp(-6.9 * t / lo) * 1.2; b = filt(x, 500, 2000, 1) * np.exp(-6.9 * t / (lo * .5 + hi * .5)); e = filt(x, 2000, cut, 1) * np.exp(-6.9 * t / hi); y = (a + b + e) * np.clip(t / build, 0, 1); k = int(pre * SR); ir[k:, c] = y[:n - k]
        for j, s in enumerate(slaps): i = int((s * (1 + .04 * (c - .5))) * SR); g = .75 ** j * (1.25 if (j + c) % 2 else .55) * np.sqrt((y ** 2).sum()) * .5; h = burst(1.2, r, 200, cut); m = min(len(h), n - i); ir[i:i + m, c] += h[:m] * g
    ir /= np.sqrt((ir ** 2).sum(0)).mean(); _IR[name] = ir; return ir
def wet(x, name, amount, dry=1.0, tail=None):
    """a sound in a room, as its own file (for things that need their own tail)"""
    ir = space(name); ir = ir[:int(tail * SR)] if tail else ir; x = st(x); y = np.stack([ss.oaconvolve(x[:, c], ir[:, c]) for c in range(2)], 1); y *= amount; y[:len(x)] += x * dry; return y

# ================================================================ 2. THE EFFECTS (each returns stereo or mono, its action starts at its first sample unless the note says otherwise)
def duo(cid, a, a2, d, speed=1.0, lo=60, hi=None, **k):
    """two different moments of one recording, left and right: a wide sound without tricks"""
    x, y = rec(cid, a, a + d, speed, lo, hi, **k), rec(cid, a2, a2 + d, speed, lo, hi, **k); n = min(len(x), len(y)); return np.stack([x[:n] + .35 * y[:n], y[:n] + .35 * x[:n]], 1)
def thunder():
    """lightning right above us: razor sharp in the first millisecond, then it tears the sky and rolls away over the town"""
    crack = rec('186907', 5.318, 8.6, 1.0, 45, 13000, fi=.0008, fo=1.4); tear = duo('195738', .20, 1.15, 1.75, .95, 110, 8000, fi=.002, fo=1.0); body = duo('361772', 8.68, 9.35, 1.6, .80, 70, 5000, fi=.002, fo=.9); late = duo('195738', 1.5, .6, 1.3, .62, 70, 3200, fi=.25, fo=1.1)
    x = lay(3.6, (st(sat(crack, 1.5)), 0, 1.0), (pk(tear), 0, .90), (pk(body), .16, .80), (pk(late), .75, .75), (st(thud(58, 120, .22, 1.0, .001, 14)), 0, .45)); g = 1 + .35 * wander(len(x), 5.5, rng(6)) * np.clip(np.arange(len(x)) / SR / .5, 0, 1); return x * np.clip(g, .25, 2)[:, None]
def twang(f0=62, up=7, d=1.6, seed=4):
    """a rope as thick as an arm goes tight: the tone climbs while it tightens and hums on, up into the clouds"""
    t = T(d); f = f0 * 2 ** (up / 12 * (1 - np.exp(-t / .09))); y = 0
    for k in range(1, 22): y = y + np.sin(2 * pi * np.cumsum(f * k * np.sqrt(1 + .0016 * k * k)) / SR + k * k) * np.exp(-t * (3.0 + .75 * k)) / k ** .55 * (.4 + 1.2 * abs(np.sin(k * .83)))      # stiff string: the overtones are a little too high, so it is a rope and not a guitar
    return pk(pk(y) + .5 * pk(filt(rng(seed).normal(0, 1, len(t)) * np.exp(-t / .05), 150, 2600, 1)))
ROPE = [(196, .10, 1.), (342, .08, 1.), (587, .06, .9), (905, .045, .8), (1420, .03, .6), (2350, .018, .35)]
def rope_creak(d, r0, r1, seed=1, wetness=.5):
    """wet rope under load: r0 -> r1 slips per second (more load = faster), water is pressed out"""
    a = stick(d, curve((0, r0), (.5, (r0 * r1) ** .5), (1, r1)), ROPE, lambda u: .35 + .65 * np.sin(pi * min(1, u * 1.05)) ** .6, seed, .16); b = stick(d, curve((0, r0 * .4), (1, r1 * .5)), [(f * .61, q, g) for f, q, g in ROPE], lambda u: .4 + .6 * u, seed + 1, .25); w = bubbles(d, 90, 500, 3200, seed + 2, lambda u: np.sin(pi * u) ** .8); return pk(lay(d + .25, (a, 0, 1.), (b, .01, .8), (pk(w), 0, .35 * wetness)))
def rope_pull(gap):
    """two small hands take the wet rope (gap seconds before the pull), it creaks and goes tight. The pull itself is at `gap`"""
    leather = rec('127555', 4.40, 4.62, .62, 150, 7000, fo=.05); knock = rec('95264', 14.90, 15.55, 1.05, 320, 6000, fo=.1); sq = rec('148972', .17, .44, .85, 500, 9000, fo=.06)
    return lay(gap + 2.2, (sq, gap - .20, .45), (leather, gap - .16, .5), (rope_creak(.62, 11, 62, 5), gap - .03, .95), (knock, gap + .02, .45), (twang(52, 6), gap + .05, .85), (thud(88, 90, .09, .4), gap + .04, .5))
def sky_groan(d=2.4, seed=2):
    """the whole sky groans: a chair, an iron gate and a roar, all of them as slow as a mountain"""
    a = rec('175410', .04, 1.05, .30, 45, 2600, fi=.35, fo=1.2); b = rec('410343', 1.6, 4.4, .55, 45, 1800, fi=.5, fo=1.5); c = duo('172407', .8, 2.6, 1.3, .24, 60, 2200, fi=.8, fo=1.6); e = duo('399453', .1, 1.3, 1.6, .33, 60, 1600, fi=.7, fo=1.6)
    x = lay(5.0, (sweep_pan(a, -.35, .25), 0, 1.), (sweep_pan(b, .4, -.2), .1, .8), (pk(c), .1, .5), (pk(e), .25, .55)); n = int(d * SR); x = fade(x[:n], .02, d * .55); return bell(bell(x, 210, 4, .8), 520, 3, .8)
def drip(f=1150, seed=1, size=1.0):
    """one drop: plip. The bubble under the water sings and rises"""
    r = rng(seed); q = .034 * size; s = T(q); a = np.sin(2 * pi * np.cumsum(f / size * (1 + .9 * (s / q) ** 1.6)) / SR) * np.sin(pi * np.minimum(1, s / q * 1.02)) ** .6 * np.exp(-1.2 * s / q); q2 = .016 * size; s2 = T(q2); b = np.sin(2 * pi * np.cumsum(f * 1.9 / size * (1 + .5 * s2 / q2)) / SR) * np.sin(pi * s2 / q2); real = rec('166950', .10, .34, 1.15 / size ** .5, 250, 12000, fi=.001, fo=.08)
    return lay(.45, (pk(burst(.7, r, 1500, 11000)), 0, .28), (a, .006, 1.), (b, .030, .35), (real, .0, .55), (bubbles(.10, 60, 1500, 6000, seed + 9, lambda u: 1 - u), .04, .10))
def small_drips(d, every, seed=1):
    r = rng(seed); z = np.zeros((int((d + .5) * SR), 2)); t = r.uniform(.05, every)
    while t < d: y = pan(drip(r.uniform(900, 2300), int(r.integers(1e6)), r.uniform(.6, 1.0)), r.uniform(-.8, .8)) * r.uniform(.15, .8) ** 1.5; i = int(t * SR); m = min(len(y), len(z) - i); z[i:i + m] += y[:m]; t += r.exponential(every) + .05
    return z
def flight(up, cloud):
    """the camera shoots up along the rope: `up` seconds through the air, `cloud` seconds inside the cloud, then it stops dead. Zip line + wind + things that rush past"""
    d = up + cloud; k = up / d; r = rng(7); n = int(d * SR); u = np.arange(n) / n
    wind = air(d, lambda q, f: (band(f, 260 * 7 ** (q ** 1.2), .9) + .5 * band(f, 95, .6) + .22 * band(f, 5200, .8) * q) * (.16 + .84 * q ** 1.5), 8, .9, 1024)
    zipper = stick(d, curve((0, 38), (k, 210), (1, 330)), [(260, .03, .9), (520, .025, 1.), (990, .02, .9), (1720, .014, .7), (3100, .01, .4)], lambda q: .5 + .5 * q, 11, .05, grit=.4)[:n]
    past = np.zeros((n + SR, 2)); t = .10; gap = .23; i = 0
    while t < up - .02:                                                    # roof, chimney, wires, lamps ... each one a short whoosh that falls in pitch, faster and faster
        q = .20 - .10 * t / up; w = air(q, lambda v, f: band(f, 2300 * .28 ** v, .55) * np.sin(pi * v) ** 1.6, 20 + i, .3, 512); j = int(t * SR); past[j:j + len(w)] += pan(pk(w), (-.75, .7, -.4, .55)[i % 4]) * (.55 + .5 * t / up); t += gap; gap = max(.055, gap * .84); i += 1
    x = pk(wind) * 1.0 + st(zipper) * .30 * (.4 + .6 * u)[:, None] + past[:n] * .62
    m = int(up * SR); inside = filt(x, 40, 620, 2) * 1.25 + pk(air(d, lambda q, f: band(f, 330, 1.1), 31, 1.0)) * .30; g = np.clip((np.arange(n) - m) / (.09 * SR), 0, 1)[:, None]; x = x * (1 - g) + inside * g; x[-int(.022 * SR):] *= np.linspace(1, 0, int(.022 * SR))[:, None]; return x
def high_wind(d, seed=0):
    """above the clouds: a real whistling wind, nothing else in the world"""
    x = duo('45642', .3 + seed, 6.6 - seed, min(d * .8, 6.8), .80, 160, 5200, fi=.03, fo=.3); return pk(x)
def eyelid(d=.62):
    """an eyelid as big as a barn door, glued with slime, comes off a wet ball"""
    a = rec('148972', .15, .50, .40, 300, 11000, fi=.01, fo=.25); e = rec('365844', 1.02, 1.75, .62, 300, 9000, fi=.01, fo=.1); e2 = rec('365844', 8.0, 8.6, .55, 300, 9000, fi=.01, fo=.1); s = rec('361030', 0, .4, .5, 90, 5000, fi=.01, fo=.3); g = rec('418853', 6.68, 7.02, .55, 140, 5000, fi=.004, fo=.1); w = bubbles(d, 320, 420, 3400, 3, lambda u: np.sin(pi * u ** .6) ** 1.2, .9)
    suck = air(d, lambda u, f: band(f, 240 * 5 ** u, .7) * np.sin(pi * u ** 1.4) ** 1.2, 15, .4, 1024); return lay(d + .9, (pan(a, -.25), 0, 1.), (pan(e, .3), 0, .55), (pan(e2, -.1), .10, .5), (s, .05, .5), (g, .16, .6), (pk(w), .02, .8), (pk(suck), 0, .45), (thud(58, 60, .14, .6, .02), .05, .6))
def pinprick(d=.30):
    """the pupil shrinks to a needle hole: a tight little muscle, then glass"""
    s = stick(d * .7, curve((0, 120), (1, 760)), [(900, .02, .8), (1650, .02, 1.), (2900, .015, .8), (4700, .01, .5)], lambda u: np.sin(pi * u) ** .7, 21, .03); r = rng(22); g = modal(burst(.5, r, 2500, 16000), [(3136, .9, 1.), (4186, .7, .6), (6272, .5, .5), (7902, .35, .3)], 1.2); return lay(d + 1.2, (s, 0, .7), (pk(g), d * .62, .55), (pk(bubbles(.12, 120, 1800, 6000, 5)), .05, .25))
STROKES = [('420061', .20, .46), ('420061', .48, .74), ('420061', .76, 1.02), ('420061', 1.03, 1.28), ('420061', 1.30, 1.53), ('420061', 1.56, 1.79), ('420061', 2.05, 2.38), ('420061', 3.05, 3.45)]
def strokes(d, speed, every, seed, lo=160, hi=7000, amp=lambda u: 1.0):
    """something long and rough is pulled over stone: single strokes of a real rub, slowed down, each one moves to the side"""
    r = rng(seed); z = np.zeros((int((d + 1.2) * SR), 2)); t = 0
    while t < d: c, a, b = STROKES[int(r.integers(len(STROKES)))]; y = rec(c, a, b, speed * r.uniform(.85, 1.2), lo, hi, fi=.045 / speed, fo=.055 / speed); q = r.uniform(-.7, .9); y = sweep_pan(y, q, max(-1, q - .6)) * r.uniform(.5, 1) * amp(min(1, t / d)); i = int(t * SR); m = min(len(y), len(z) - i); z[i:i + m] += y[:m]; t += every * r.uniform(.7, 1.3)
    return z
def ropes_dragged(d, seed=5):
    """170 wet ropes are pulled sideways over the street at once: one big yank, then stroke after stroke"""
    yank = air(.60, lambda u, f: band(f, 320 + 1500 * u ** .6, 1.1) * np.sin(pi * u ** .55) ** 1.5, seed + 3, .8, 1024); w = duo('431627', 4.0, 7.2, min(2.6, d * .8), .8, 250, 5000, fi=.05, fo=.5); c = rec('280205', 2.30, 3.55, .55, 150, 5000, fi=.05, fo=.4)
    return lay(d + .4, (pk(strokes(d, .50, .27, seed, 170, 7500, lambda u: 1 - .4 * u)), 0, 1.), (sweep_pan(pk(yank), .8, -.8), 0, .9), (pk(w), 0, .28), (sweep_pan(c, .6, -.6), .05, .35), (pan(rope_creak(.55, 26, 80, 31), .5), .02, .45), (pan(rope_creak(.45, 34, 70, 33), -.6), .20, .35))
def tag_tear(k):
    """a red cardboard tag is torn off its rope"""
    a = [rec('397451', .02, .30, .95, 260, 11000, fo=.05), rec('397449', .28, .62, 1.1, 260, 11000, fo=.05), rec('221678', 1.98, 2.20, .9, 260, 9000, fo=.05), rec('390864', 1.55, 1.95, 1.15, 260, 11000, fo=.08), rec('397451', .30, .62, 1.2, 260, 11000, fo=.05)][k % 5]; return lay(.6, (a, 0, 1.), (burst(1.2, rng(50 + k), 300, 6000), len(a) / SR - .02, .7))
RELAY_HIT = .07                                                                # from the start of relay() to its CLACK
def relay(near, k=0):
    """a street light dies: a heavy switch falls, the metal box answers, the lamp loses its voice. near: 0 = far down the street, 1 = above your head. The CLACK is at RELAY_HIT"""
    r = rng(60 + k); cl = rec('117556', (.685, 2.605)[k % 2], (.86, 2.78)[k % 2], .80 * r.uniform(.94, 1.06), 60, 10000, fi=.001, fo=.10); sw = rec('386195', .14, .32, .70, 200, 10000, fi=.001, fo=.08); th = rec('349267', .905, 1.2, .75 * r.uniform(.93, 1.07), 70, 6000, fi=.001, fo=.12); b = rec('96137', .025, .30, .8, 100, 9000, fi=.001, fo=.12); pre = rec('94133', .09, .14, .8, 300, 12000, fi=.001, fo=.03)
    t = T(.45); f = 60 + 330 * np.exp(-t / .09); buzz = pk(filt(np.tanh(4 * np.sin(2 * pi * np.cumsum(f) / SR)) * np.exp(-t / .10), 120, 2600, 1)); h = RELAY_HIT; y = lay(1.0, (pre, 0, .35), (sat(cl, 2.), h, 1.), (sw, h, .55), (sat(th, 1.6), h + .002, .8), (b, h + .005, .6), (thud(118, 100, .05, .25), h, .5 + .3 * near), (buzz, h + .02, .30)); return filt(y, None, 1400 + 9500 * near ** 1.3, 1) if near < .97 else y
def shutter():
    """two wooden shutters bang shut, then the hook"""
    a = rec('406625', 1.16, 1.75, 1.12, 90, 9000, fo=.15); b = rec('406628', 1.505, 2.0, 1.2, 90, 9000, fo=.12); r = rng(71); w = modal(burst(2.2, r, 100, 6000), [(172, .10, 1.), (289, .09, 1.), (468, .07, .9), (742, .05, .7), (1260, .035, .5)], .3); w2 = modal(burst(2.0, r, 100, 6000), [(196, .10, 1.), (331, .08, 1.), (530, .06, .9), (850, .05, .6)], .3); hook = modal(burst(.8, r, 900, 9000), [(1720, .05, 1.), (2960, .04, .8), (4500, .025, .5)], .15)
    return lay(1.0, (sat(a, 1.6), 0, .9), (b, .028, .8), (sat(pk(w), 2), 0, .9), (sat(pk(w2), 2), .030, .8), (thud(112, 90, .06, .3), 0, .6), (pk(hook), .19, .42), (pk(hook), .255, .25))
def rubble(d, dens, seed, lo=260, hi=1500, amp=lambda u: (1 - u) ** 1.6):
    """roof tiles that slide and fall and break: clay plates, first many, then a few"""
    r = rng(seed); z = np.zeros((int((d + .5) * SR), 2))
    for q in np.sort(r.uniform(0, 1, max(1, int(dens * d))) ** 1.5): f = np.exp(r.uniform(np.log(lo), np.log(hi))); y = pk(modal(burst(r.uniform(.5, 1.4), r, 300, 9000), [(f, .045, 1.), (f * 1.83, .035, .8), (f * 2.71, .025, .7), (f * 4.3, .015, .5)], .12)); i = int(q * d * SR); y = pan(y, r.uniform(-.85, .85)) * r.uniform(.25, 1) ** 1.4 * amp(q); m = min(len(y), len(z) - i); z[i:i + m] += y[:m]
    return z
def tok(near, k=0):
    """a fingertip as big as a car lands on a roof: TOK (hollow roof beams), clay tiles burst, the ground answers. near 0..1. 120-400 Hz carry the blow: that is what a phone can shake"""
    r = rng(80 + k); f = (.96, 1.0, .90, 1.04, .86)[k % 5]; door = rec('389798', (.062, .495)[k % 2], (.40, .84)[k % 2], .50 * f, 55, 7000, fi=.0008, fo=.2); bang = rec('422640', .395, .95, .62 * f, 45, 6000, fi=.0008, fo=.3); wood = rec('349267', (.49, .905)[k % 2], (.80, 1.25)[k % 2], .55 * f, 60, 7000, fi=.001, fo=.15)
    knock = modal(burst(3.2, r, 70, 4200), [(124 * f, .16, 1.), (187 * f, .14, 1.), (268 * f, .12, 1.), (382 * f, .09, .9), (560 * f, .07, .7), (880 * f, .045, .5), (1420 * f, .03, .35)], .4); blow = rec('388329', .075, 1.5, .70 * f, 45, 2600, fi=.03, fo=.9); vase = rec(('194684', '194685', '430702')[k % 3], (.335, .432, .515)[k % 3], (1.7, 1.7, 1.9)[k % 3], .72 * f, 400, 12000, fi=.0008, fo=.5); deep = thud(41 * f, 110, .30, 1.0, .0015, 22)
    t = T(1.4); quake = pk(filt(rng(5 + k).normal(0, 1, len(t)), 60, 330) * np.exp(-t / .38) * (1 + .6 * np.sin(2 * pi * 13 * t)) * np.clip(t / .03, 0, 1))                      # the ground shakes 13 times a second
    x = lay(2.8, (st(sat(door, 2.4)), 0, 1.), (st(sat(pk(knock), 2.)), 0, .8), (st(sat(bang, 1.8)), 0, .6), (st(wood), .004, .5), (st(blow), .04, .20), (st(quake), .02, .50), (st(deep), 0, .75), (pan(vase, .4 if k % 2 else -.4), .05, .45 + .2 * near), (pk(rubble(1.1 + .6 * near, 44 + 40 * near, 90 + k, 320, 1900)), .12, .45 + .2 * near)); return x if near > .97 else filt(x, None, 2200 + 9500 * near ** 1.2, 1)
NAIL = [(410, .03, .7), (720, .028, 1.), (1180, .022, 1.), (1900, .016, .9), (2900, .012, .7), (4300, .008, .4)]
def scrape(d, seed=1, near0=.3, near1=1.0):
    """a fingernail as big as a car bonnet is pulled slowly over wet asphalt and comes nearer (one clean recording at half speed says it best)"""
    q = .28 + .30 * (seed % 2); a = rec('390858', q, min(1.72, q + d * .5), .5, 150, 9000, fi=.05, fo=.05); a = np.concatenate([a, a[::-1]])[:int(d * SR)]; low = pk(air(d, lambda u, f: band(f, 200, .9), seed + 41, .3)); x = fade(lay(d, (a, 0, 1.), (low, 0, .10)), .04, .05); return env(x, (0, near0), (d, near1))
def lamp_bend(d=.85):
    """a cast-iron street lamp is bent like a straw: it cries, then its glass cracks"""
    a = rec('274085', .47, 1.46, .99 / d, 90, 9000, fi=.02, fo=.10); a2 = rec('274085', .47, 1.46, .55 / d, 90, 6000, fi=.02, fo=.10)[:int(d * SR)]; b = rec('175410', .05, .05 + d * .55, .55, 90, 6000, fi=.04, fo=.15); glass = rec('147867', .0, .8, .95, 700, 13000, fi=.001, fo=.3)
    return lay(d + .9, (sat(a, 1.8), 0, 1.), (sat(a2, 1.8), 0, .45), (b, 0, .4), (thud(74, 40, .2, .6, .02), d * .75, .4), (glass, d * .78, .45), (rec('396240', .1, .4, 1.1, 900, 12000, fo=.2), d * .80, .12))
def grit_stop():
    """the fingertip stops: a few small stones crunch"""
    a = rec('390858', 1.30, 1.55, .9, 300, 9000, fo=.10); return lay(.5, (a, 0, 1.), (pk(rubble(.25, 60, 7, 900, 4000)), .03, .5), (thud(70, 60, .06, .3), 0, .5))
def heart():
    """lub-dub, heard from the inside (real thumps, driven until a phone can play their overtones)"""
    a = rec('401126', .10, .50, 1.12, 34, 900, fi=.004, fo=.2); b = rec('401126', .10, .42, 1.34, 34, 900, fi=.004, fo=.2); return sat(lay(.80, (a, 0, 1.), (b, .29, .72)), 3.0)
def finger_away(d=.65):
    """it lets go of the ground (skin on wet asphalt) and floats off"""
    a = rec('148972', .17, .40, .55, 350, 8000, fi=.01, fo=.15); b = air(d, lambda u, f: band(f, 260 + 160 * u, .8) * np.sin(pi * u ** .7) ** 1.4, 23, .8, 1024); c = stick(d * .8, curve((0, 16), (1, 9)), [(180, .1, 1.), (310, .08, .8), (560, .05, .5)], lambda u: 1 - u * .7, 24, .3); return lay(d + .4, (a, 0, .8), (pk(b), .02, .8), (c, .05, .45))
def snap_back():
    """the finger jumps back into the sky like a whip. The crack is at .07"""
    w1, w2 = rec('394099', .06, .75, 1.0, 180, 15000, fo=.3), rec('394099', .06, .62, .72, 130, 11000, fo=.3); up = air(.75, lambda u, f: (band(f, 420 * 6 ** u, .7) + .3 * band(f, 170, .7) * (1 - u)) * np.sin(pi * u ** .5) ** 1.5, 25, .9, 512); k = rec('402759', .02, .09, .55, 150, 9000, fo=.05); k2 = rec('402759', .245, .33, .5, 150, 9000, fo=.05); r = rng(26); crack = pk(filt(r.normal(0, 1, 1200) * np.exp(-np.arange(1200) / 70), 1500, 16000, 1))
    return lay(1.6, (st(w1), .0, 1.), (pan(w2, .3), .0, .7), (st(crack), .085, .45), (st(thud(96, 160, .06, .4, .001)), .08, .38), (pan(k, -.2), .09, .35), (pan(k2, .2), .13, .3), (pk(up), .08, .50), (pk(rubble(.5, 60, 27, 700, 3600)), .18, .22))
def hair_curtain(d=1.5):
    """tons of wet hair fall down like a curtain: a heavy rush, strands that slap and slide, water that runs out"""
    fall = lambda u: np.sin(pi * np.clip(u / .35, 0, 1) / 2) ** 1.3 * np.exp(-max(0, u - .35) * 2.2); b = air(d, lambda u, f: (band(f, 380, 1.1) + .7 * band(f, 150, .7)) * np.sin(pi * u ** .6) ** 1.5, 62, 1.); w = duo('431627', 3.7, 7.4, d * .55, .55, 200, 5000, fi=.10, fo=.5); z = lay(d + .5, (pk(strokes(d, .30, .10, 9, 120, 4800, fall)), 0, 1.), (pk(w), .12, .32), (pk(b), 0, .28)); r = rng(63)
    for i in range(6): z = lay(d + .5, (z, 0, 1.), (pan(rec('361030', 0, .3, r.uniform(.5, .9), 160, 4500, fi=.004, fo=.2), r.uniform(-.8, .8)), d * (.25 + .06 * i), .15))
    return z
def breath(d=1.0, out=False, k=0):
    """the giant breathes: a throat like a railway tunnel. in: the air is pulled past us; out: warm and rough"""
    q = (.62, .70, .66)[k % 3]
    if out: a = rec('426229', (1.62, 4.62, 7.05)[k % 3], (1.62, 4.62, 7.05)[k % 3] + min(1.25, d * q), q, 70, 6500, fi=.15, fo=.3); b = rec('398944', .30, .30 + min(1.3, d * q), q, 70, 6500, fi=.12, fo=.35); c = rec('396048', .42, .42 + min(1.9, d * q), q * .85, 60, 2600, fi=.2, fo=.35)
    else: a = rec('426229', (.30, 3.12, 5.82)[k % 3], (.30, 3.12, 5.82)[k % 3] + min(1.25, d * q), q, 70, 6500, fi=.18, fo=.15); b = rec('394732', .36, .36 + min(2.2, d * q), q, 70, 6500, fi=.10, fo=.15); c = rec('396048', .42, .42 + min(1.9, d * q), q * .85, 60, 2600, fi=.25, fo=.2)
    x = lay(d + .3, (pan(a, -.3), 0, 1.), (pan(b, .3), .02, .55 if out else .30), (c, 0, .55)); return bell(bell(x, 190, 5, .7), 2600, 3, .8)
def teeth(d, rate=13, seed=81):
    """a small boy's teeth"""
    r = rng(seed); z = np.zeros(int((d + .1) * SR)); t = 0; k = 0
    while t < d: q = 1.1 * (1.0 if k % 2 else 1.15) * r.uniform(.96, 1.04); y = pk(modal(burst(.4, r, 900, 14000), [(1480 * q, .02, 1), (2360 * q, .016, .9), (3720 * q, .012, .6), (5600 * q, .008, .35)], .05)); i = int(t * SR); m = min(len(y), len(z) - i); z[i:i + m] += y[:m] * r.uniform(.5, 1) * (.6 + .4 * np.sin(2 * pi * 1.7 * t)); k += 1; t += np.exp(r.normal(0, .10)) / rate
    return z
def eye_roll(d=.5):
    """an eyeball as big as a house turns in its wet socket"""
    a = rec('148972', .16, .46, .30 / d, 260, 9000, fi=.05, fo=.15); b = rec('369083', .1, .1 + d * .45, .45, 120, 5000, fi=.05, fo=.1); w = bubbles(d, 200, 300, 2200, 83, lambda u: np.sin(pi * u) ** .8, .6); e = rec('365844', 4.15, 4.15 + d * .5, .5, 220, 7000, fi=.05, fo=.1); low = air(d, lambda u, f: band(f, 130 + 70 * np.sin(pi * u), .6) * np.sin(pi * u), 84, .3); return lay(d + .5, (sweep_pan(a, -.6, .1), 0, 1.), (sweep_pan(b, -.5, .1), 0, .55), (pk(w), 0, .7), (e, .03, .5), (pk(low), 0, .8), (thud(92, 40, .07, .3, .01), d * .92, .7))
def grab():
    """five fingers close around us: air, soft heavy skin, one knuckle after the other, dark"""
    z = lay(1.8, (pk(air(.75, lambda u, f: (band(f, 300 + 600 * u, .8) + .5 * band(f, 130, .6)) * np.sin(pi * u ** .8) ** 1.5, 87, .9, 1024)), 0, .8), (rec('425704', .10, .60, .7, 60, 5000, fo=.25), .02, .6), (rec('280205', 2.30, 2.75, .55, 150, 5000, fi=.05, fo=.2), .05, .35))
    for i, t in enumerate((.10, .17, .23, .28, .36)): f = 1 - .06 * i; p = (-.7, .6, -.4, .35, 0)[i]; z = lay(1.8, (z, 0, 1.), (pan(rec('401198', .13, .55, 1.15 * f, 50, 4000, fo=.2), p), t, .40 + .08 * i), (pan(rec('332668', .04, .30, .8 * f, 60, 3500, fo=.1), p), t, .40), (pan(rec('402759', (.02, .245, .90, 1.05, 1.13)[i], (.02, .245, .90, 1.05, 1.13)[i] + .08, .45, 200, 8000, fo=.06), p), t + .02, .50))
    return z
def lift(up, cloud, after=.5):
    """the pull upwards: the town falls away under us. `up` seconds of wind, `cloud` seconds inside the cloud, then the open sky"""
    d = up + cloud + after; n = int(d * SR); b = (up + cloud) / d; w = air(d, lambda u, f: (band(f, 230 * 6 ** np.minimum(1, u / b), 1.3) + .8 * band(f, 110, .7) + .35 * band(f, 5200, .9) * u) * np.where(u < b, .25 + .75 * (u / b) ** 1.3, np.exp(-np.maximum(0, u - b) * 9)), 91, .95, 1024)
    r = bend(duo('45642', 1.0, 7.0, min(6, d * 1.5), 1.0, 250, 9000, fi=.2, fo=.05), (0, -10), (.6, 7), (1, 9))[:n]; r = np.pad(r, ((0, n - len(r)), (0, 0))); r = (r.T * np.interp(np.arange(n) / n, [0, b, min(1, b + .1), 1], [.3, 1, .2, .1])).T; s = rec('402192', .02, 1.1, .55, 120, 9000, fi=.2, fo=.4); x = lay(d, (pk(w), 0, 1.), (pk(r), 0, .35), (sweep_pan(s, -.6, .6), 0, .6))
    i, j = int(up * SR), int((up + cloud) * SR); m = np.interp(np.arange(n), [i - 2400, i + 2400, j - 1200, j + 1200], [0, 1, 1, 0])[:, None]; return x * (1 - m) + (filt(x, 40, 560) * 1.5 + pk(air(d, lambda u, f: band(f, 330, 1.0), 95, 1.0)) * .30) * m
def jaw():
    """a jaw as wide as a street unlocks: two joints, wet strings that stretch"""
    a = rec('160828', 1.25, 1.75, .30, 60, 5000, fi=.005, fo=.3); b = rec('402759', 1.05, 1.24, .30, 90, 7000, fo=.15); k = rec('349267', .90, 1.3, .45, 60, 6000, fi=.001, fo=.2); s = rec('148972', .15, .5, .38, 300, 9000, fi=.01, fo=.25); w = bubbles(1.0, 170, 260, 2300, 97, lambda u: np.sin(pi * u) ** .7, .7); return lay(1.7, (pan(b, -.3), 0, .7), (pan(b, .35), .13, .5), (a, .04, .4), (pk(w), .10, .45), (sat(k, 1.8), 0, 1.), (s, .12, .65), (thud(52, 80, .18, .6), 0, .4))
def swallow_wind(d):
    """the mouth breathes in: everything is sucked towards it, louder and louder, until the black"""
    q = .6; a = rec('426229', .30, .30 + min(1.25, d * q), q, 60, 7000, fi=.15, fo=.004); a2 = rec('426229', 5.82, 5.82 + min(1.25, d * q), q, 60, 7000, fi=.15, fo=.004); m = min(len(a), len(a2)); c = rec('396048', .42, .42 + min(1.9, d * q), q, 60, 5000, fi=.2, fo=.004); g = rec('410343', 1.55, 1.55 + d * .62, .62, 45, 2600, fi=.15, fo=.004)
    w = air(d, lambda u, f: (band(f, 1300 * .3 ** u, 1.4) + .8 * band(f, 150, .8) + .3 * band(f, 4800, .9) * u) * (.05 + .95 * u ** 2.0), 98, 1., 1024); return env(lay(d, (np.stack([a[:m], a2[:m]], 1), 0, 1.), (c, 0, .6), (g, 0, .55), (pk(w), 0, .6)), (0, .3), (d * .5, .55), (d, 1.))
# ================================================================ 3. THE CLOCK AND THE BUSES
D = json.load(open(B + '/timeline.json')); C, EV, L = D['cuts'], D['events'], D['lines']; END = D['end']; N = int(round(END * SR))
W = json.load(open(B + '/voices.json'))['lines'] if os.path.exists(B + '/voices.json') else {}
def word(k, i): return L[k] + W[k]['words'][min(i, len(W[k]['words']) - 1)]['start']   # when a word begins in the film
def said(k): return L[k] + W[k]['len']                                       # when a line is over
_PH = np.concatenate([ss.butter(2, 280 / (SR / 2), 'high', output='sos'), ss.butter(2, 9000 / (SR / 2), 'low', output='sos')])
def phone(x): return ss.sosfilt(_PH, mono(x))                                # what a phone speaker can play (from about 200 Hz)
def loud(x, win=.05):
    """the loudest `win` seconds on a phone speaker, in dB"""
    n = int(win * SR); p = phone(np.concatenate([st(x), np.zeros((n, 2))])) ** 2; c = np.cumsum(np.concatenate([[0], p])); return 10 * np.log10((c[n:] - c[:-n]).max() / n + 1e-12)
def add(buf, x, t, g=1.0):
    """mix x into buf at time t. The film is a loop: what rings on after the end comes back at the start"""
    n = len(buf); i = int(round(t * SR)); x = x * g
    while len(x): i %= n; m = min(len(x), n - i); buf[i:i + m] += x[:m]; x = x[m:]; i += m
FX, MUS = np.zeros((N, 2)), np.zeros((N, 2)); LOG = []                       # effects, music
CUTS = (0.0, EV['clouds_out'] - .07, EV['nose'] + .05, EV['black'])          # at these moments the world falls silent, echoes included
SEND = {(k, i): np.zeros((N, 2)) for k in ('street', 'sky') for i in range(3)}  # the echoes: every silence starts new ones
def ev(name, t, x, lv, hit=0.0, p=None, street=0.0, sky=0.0, until=None, cut=.03):
    """an effect whose action (hit = seconds after its first sample) sits exactly on t. lv = loudness on a phone in dB. street / sky = how much goes into the echo. until = it has to be gone by then"""
    x = st(x); x = x * db(lv - loud(x)); x = pan(x, p) if p is not None else x; t0 = t - hit
    if until is not None: n = max(400, int((until - t0) * SR)); x = fade(x[:n], .0005, cut)
    add(FX, x, t0); LOG.append((name, t, t0, x))
    g = max(0, sum(t >= c - .001 for c in CUTS[:3]) - 1)
    if street: add(SEND['street', g], x, t0, street)
    if sky: add(SEND['sky', g], x, t0, sky)

# ================================================================ 4. THE MUSIC
E8 = (EV['ow'] - EV['pull']) / 3                                             # one eighth note: "PULL" falls on the pull and "ROPE" on the "Ow"
MOTIF = (83, 84, 83, 79, 82); BEAT = (0, 2, 3, 5, 6)                         # B C B G A#, long short long short long. The last note is wrong by a semitone, it wants to go back to the first one: a lullaby that can not stop
CHORDS = (dict(cb=(40,), vc=(47, 52), vla=(59, 64), vln=(67, 71)), dict(cb=(36,), vc=(48, 55), vla=(60, 64), vln=(67, 72)), dict(cb=(43,), vc=(47, 55), vla=(59, 64), vln=(67, 71)), dict(cb=(36,), vc=(48, 55), vla=(60, 63), vln=(67, 72)), dict(cb=(39,), vc=(46, 51), vla=(58, 63), vln=(67, 75)))      # Em  C  Em/G  Cm  E flat: from the dark into something much too beautiful
class Cue:
    """a piece of music from a to b (seconds in the film), played by the sampled orchestra; `ring` = how long it may sound on after b"""
    def __init__(s, a, b, verb=.30, secs=2.4, ring=1.2): s.a, s.b, s.verb, s.secs, s.ring = a, b, verb, secs, ring; s.d = b - a + ring + .3; s.S = orch.Score(s.d, seed=int(a * 100) + 3); s.x = np.zeros((int(s.d * SR), 2)); s.used = False; s.shape = None
    def n(s, inst, t, m, dur, vel, **k): s.used = True; k.setdefault('human', .002); s.S.note(inst, max(0, t - s.a), m, max(.03, dur), float(np.clip(vel, .03, 1)), **k)
    def ch(s, inst, t, ms, dur, vel, **k): [s.n(inst, t, m, dur, vel, **k) for m in ms]
    def put(s, y, t, g=1.0):
        y = st(y); i = int((t - s.a) * SR); y, i = (y[-i:], 0) if i < 0 else (y, i); m = min(len(y), len(s.x) - i)
        if m > 0: s.x[i:i + m] += y[:m] * g
    def hit(s, name, t, g, **k): s.put(soxr.resample(orch.hit(name, **k), orch.SR, SR), t, g)
    def swell(s, te, d, g, name='crash', k=0):
        """a real cymbal played backwards: it grows and stops exactly at te"""
        y = soxr.resample(orch.hit(name, k=k), orch.SR, SR)[:int(d * SR)][::-1].copy(); y = env(y, (0, 0), (d * .5, .18), (d, 1)); s.put(fade(y, .01, .008), te - d, g)
    def expr(s, inst, *pts): s.S.expr(inst, [(t - s.a, v) for t, v in pts])
    def slide(s, parts, a, b, pts, vel, g=1.0, shape=None):
        """a slow glissando of real players: parts = (instrument, notes); pts = (share, semitones)"""
        d = b - a; top = max(p[1] for p in pts); S = orch.Score(d * 2 ** (max(0, top) / 12) + .6, seed=int(a * 50) + 9)
        for inst, ms in parts:
            for m in ms: S.note(inst, 0, m, d * 2 ** (max(0, top) / 12) + .2, vel, att=.06, human=.001)
        y = soxr.resample(S.render(verb=.35, verb_secs=2.2, comp=False), orch.SR, SR).astype(np.float64); y = bend(y, *pts)[:int(d * SR)]; y = env(y, *[(q * d, v) for q, v in (shape or ((0, 0), (.15, 1), (1, 1)))]); s.put(fade(y, .01, .03), a, g)
    def lullaby(s, t, e, g=1.0, which=range(5), octave=0, glock=True, harp=True, piano=True, ring=1.4):
        """the rope's own tune"""
        for i in which:
            q = t + BEAT[i] * e; m = MOTIF[i] + 12 * octave
            if glock: s.n('glock', q, m + 12, ring, .80 * g)
            if harp: s.n('harp', q, m, ring, .85 * g)
            if piano: s.n('piano', q, m - 12, ring * .8, .42 * g)
    def done(s, level, cutoff=None, win=.2, bright=1.0, comp=True):
        """level = its loudest 0.2 s on a phone, in dB. cutoff = the music stops dead at b"""
        y = s.x
        if s.used: q = soxr.resample(s.S.render(verb=s.verb, verb_secs=s.secs, bright=bright, comp=comp), orch.SR, SR); m = min(len(q), len(y)); y[:m] += q[:m]
        n = int((s.b - s.a + (0 if cutoff else s.ring)) * SR); y = fade(y[:n], .002, cutoff or s.ring * .8); y = env(y, *s.shape) if s.shape else y; y = y * db(level - loud(y, win)); add(MUS, y, s.a); return y
def cluster(c, t, dur, v, low=40):
    """E minor and E flat major at the same time, the whole brass: this is the giant"""
    c.ch('tuba_sus', t, (low, low - 1 + 7), dur, v, att=.004, rel=.18); c.ch('tbn_sus', t, (low, low + 7, low + 11), dur, v, att=.004, rel=.18); c.ch('hrn_sus', t, (low + 12, low + 15, low + 18), dur, v, att=.006, rel=.22); c.ch('tpt_sus', t, (low + 23, low + 27), dur, v * .8, att=.006, rel=.18); c.ch('cb_sus', t, (low - 12, low - 11), dur, v, att=.005, rel=.2); c.ch('vc_sus', t, (low, low + 1, low + 7), dur, v, att=.005, rel=.2); c.ch('piano', t, (low - 12, low - 11, low, low + 11), dur + .3, v)
def ticks(c, a, b, step, v0, v1, seed=1, holes=0.0):
    """the wood of the bows on the strings (col legno, here the rim of a drum): a clock that hurries"""
    r = rng(seed); n = max(1, int((b - a) / step))
    for i in range(n):
        if r.random() < holes: continue
        c.hit('march', a + i * step + r.normal(0, .002), (v0 + (v1 - v0) * i / n) * (1 if i % 4 == 0 else .62) * r.uniform(.8, 1), k=i % 2, speed=1.18 if i % 4 == 0 else 1.45)
def music():
    e = E8; w = lambda k, i: word(k, i)
    # 1 the rope: notes two to five of the lullaby (the first one rings over from the last second of the film)
    ow, pull = EV['ow'], EV['pull']; b = C['s2']; c = Cue(0, b, .34, 2.8, 1.0); c.lullaby(pull - 3 * e, e, 1.0, (1, 2, 3, 4)); c.ch('cb_sus', 0, (28, 40), b + .2, .55, att=.05); c.n('vc_sus', 0, 47, ow, .45, att=.2); c.ch('vln_trem', .10, (76, 77), ow - .05, .40, att=.35); c.expr('vln_trem', (0, .3), (ow, 1.0), (ow + .3, .5), (b, .2)); c.ch('piano', 0, (28, 29), 1.2, .8)
    c.n('tuba_sus', ow + .06, 39, b - ow + .3, .62, att=.22); c.n('tbn_sus', ow + .06, 46, b - ow + .3, .55, att=.25); c.ch('hrn_sus', ow + .06, (51, 55, 58), b - ow + .3, .55, att=.28); c.hit('gong', 0, .20, k=0); c.done(-15.5)
    # 2 this is hair: two violins a semitone apart, one drop, then everybody slides upwards
    r_, h = EV['ride'], w('hair', 2); c = Cue(b, r_, .36, 2.6, .05); c.ch('vln_sus', b, (82, 83), h - b + .25, .30, att=.3, legato=True); c.n('glock', EV['drip'], 95, 1.2, .55); c.n('harp', EV['drip'], 83, 1.2, .55); c.ch('vc_trem', b + .1, (40, 41), r_ - b, .34, att=.5); c.expr('vc_trem', (b, .6), (h, .7), (r_, 1.4)); c.slide((('vln_sus', (76, 77, 82)), ('vla_sus', (64, 65))), h, r_, ((0, -5), (.35, -4), (1, 9)), .70, .9, ((0, 0), (.35, .35), (1, 1))); c.hit('timp_roll', h - .1, .30, k=1, secs=r_ - h + .1); c.swell(r_, min(.9, r_ - h), .35); c.done(-17, .03)
    # 3 the flight: the five notes climb over each other, faster than the camera; inside the cloud everything is wrapped in wool (see mix)
    o = EV['clouds_out']; z = o - .075; c = Cue(r_, z, .26, 1.8, .0); s = (z - r_) / 20
    for i in range(20):
        t = r_ + i * s; m = MOTIF[i % 5] - 24 + 3 * (i // 5) + (12 if i >= 15 else 0); v = .62 + .36 * i / 20; c.n('vln_sus', t, m + 7 if m < 55 else m, s * 1.05, v, att=.006, rel=.05); c.n('harp', t, m, .4, v); c.n('vla_sus', t, m - 12 if m >= 60 else m, s, v * .8, att=.006, rel=.05)
        if i >= 8: c.n('xylo', t, min(100, m + 12), .15, v * .6); c.n('fl_sus', t, min(94, m + 12), s, v * .7, att=.008, rel=.04)
        if i % 5 == 0: c.ch('tbn_stac', t, (40 + i // 5, 47 + i // 5), .2, v); c.n('tuba_sus', t, 40 + i // 5, s * 4.6, v, att=.01); c.hit('timp', t, .5 * v, midi=40 + i // 5)
    c.ch('hrn_sus', r_ + .5, (52, 55, 59), z - r_ - .5, .85, att=1.0); c.ch('cb_sus', r_, (28, 40), z - r_, .7); c.hit('timp_roll', r_, .40, k=0, secs=z - r_); c.swell(z, 1.5, .9); c.swell(z, .8, .5, 'gong', 3); c.done(-12.0, .012)
    # 4 the head: the giant's chord, as loud as we can; then nothing but wind and the lullaby, all alone up there. Its last note is the eye
    ey = EV['eye_open']; c = Cue(o, ey - .02, .40, 4.2, .0); cluster(c, o, .58, 1.0); c.hit('bass', o, 1.0, k=0); c.hit('gong', o - .02, .8, k=3); c.hit('timp', o, .9, midi=40); c.hit('crash', o, .35, k=0); c.shape = ((0, 1), (.60, 1), (.80, .30), (1.15, .10), (1.7, .04)); c.done(-6.5, .02, .1)      # it hits, and the echo runs away over the clouds
    c = Cue(o + .3, ey - .01, .5, 4.5, .0); c.lullaby(ey - 6 * e, e, .85, (0, 1, 2, 3), piano=False); c.ch('vln_sus', o + .45, (83, 88), ey - o - .45, .28, att=.5, legato=True); c.done(-17.5, .02)
    # 5 the eye: every violin at once; then the pupil pulls them up into a needle point
    pu, dr = EV['pupil'], EV['drag']; c = Cue(ey, dr, .30, 1.8, .05); c.ch('vln_sus', ey, (82, 83, 84, 87), .30, 1.0, att=.003, rel=.10); c.ch('vla_sus', ey, (70, 71, 72), .30, 1.0, att=.003, rel=.1); c.ch('tpt_stac', ey, (82, 83), .25, 1.0); c.ch('hrn_stac', ey, (58, 59, 64), .25, 1.0); c.ch('tbn_stac', ey, (39, 40, 46), .25, 1.0); c.ch('piano', ey, (82, 83, 84, 27, 28), .5, 1.0); c.ch('xylo', ey, (94, 95), .3, .9); c.hit('bass', ey, .7, k=7); c.hit('snare', ey, .35, k=5)
    c.slide((('vln_trem', (82, 83, 84)),), ey + .16, dr - .03, ((0, 0), ((pu - ey - .16) / (dr - ey - .19), 0), (min(.99, (pu - ey + .12) / (dr - ey - .19)), 14), (1, 15)), .85, .75, ((0, .9), ((pu - ey) / (dr - ey), .55), (1, .28))); c.done(-9.0, .03, .1)
    # 6 the lights: low strings run on the spot, the wood ticks, every lamp takes one note with it, one semitone lower each time
    lo, sh = EV['lights_off'], EV['shutter']; end = lo[-1]; c = Cue(dr, sh, .22, 1.4, .0); q = .1; pat = (40, 40, 41, 40, 46, 40, 41, 40)
    for i in range(int((end - dr) / q)): t = dr + i * q; v = .52 + .40 * i * q / (end - dr); m = pat[i % 8]; c.n('vc_sus', t, m, q * .8, v, att=.006, rel=.05); c.n('cb_sus', t, m - 12, q * .8, v, att=.006, rel=.05) if i % 2 == 0 else None; c.n('bsn_stac', t, m, q, v * .8) if i % 2 == 0 else None
    ticks(c, dr, end, q, .10, .30, 6)
    for i, t in enumerate(lo): v = .55 + .45 * i / len(lo); m = 83 - i; c.n('piano', t, m, .30, v * .8); c.n('vln_pizz', t, m, .2, v); c.n('xylo', t, min(100, m + 12), .15, v * .55)
    c.ch('piano', end, (28, 29, 40), .5, .95); c.hit('timp', end, .7, midi=40); c.hit('bass', end, .4, k=7); c.ch('tbn_stac', end, (40, 41, 47), .25, .8); c.ch('vln_trem', end + .05, (82, 83), sh - end - .05, .40, att=.1); c.done(-14.0, .02)
    # 7 five fingers = the five notes of the lullaby, now as heavy as houses
    hi, tk, sl = EV['hand_in'], EV['tok'], EV['slide']; c = Cue(hi, sl, .34, 2.2, .25); c.ch('vc_trem', hi, (40, 41), tk[0] - hi, .6, att=.15); c.ch('cb_sus', hi, (28, 29), tk[0] - hi, .6, att=.15)
    for i, t in enumerate(tk):
        m = MOTIF[i % 5] - 36; nx = tk[i + 1] if i + 1 < len(tk) else sl; d = min(.34, (nx - t) * .8) if i + 1 < len(tk) else .55; v = .80 + .05 * i; c.n('tuba_sus', t, m, d, v, att=.003, rel=.12); c.ch('tbn_sus', t, (m, m + 12), d, v, att=.003, rel=.12); c.n('tbn_stac', t, m, .2, v); c.n('hrn_sus', t, m + 12, d, v * .9, att=.004, rel=.12); c.n('cb_sus', t, m - 12, d, v, att=.004, rel=.12); c.n('vc_sus', t, m, d, v, att=.004, rel=.12); c.ch('piano', t, (m - 12, m, m - 11), .7, v); c.hit('timp', t, .6 * v, midi=m); c.hit('bass', t, .55 * v, k=(0, 4, 5, 0, 5)[i % 5])
        c.ch('vln_trem', t + .06, (76 + i, 77 + i, 82 + i), nx - t - .06, .42 + .10 * i, att=.05, rel=.05)
    c.ch('hrn_sus', tk[-1], (51, 55, 58), sl - tk[-1] - .05, .85, att=.02, rel=.3); c.ch('tuba_sus', tk[-1], (39,), sl - tk[-1] - .05, .9, att=.01, rel=.3); c.done(-9.0, None, .1)
    # 8 the finger feels its way: everybody slides down with it, very slowly, the wood ticks like an insect. At the nose the world stops
    lb, no = EV['lamp_bend'], EV['nose']; c = Cue(sl, no, .36, 2.4, .0); r = rng(77)
    for i, (inst, m) in enumerate((('vln_sus', 86), ('vln_sus', 83), ('vln_trem', 79), ('vln_sus', 76), ('vla_sus', 74), ('vla_sus', 70), ('vc_sus', 65), ('vc_sus', 58))): q = np.cumsum(r.uniform(-3.2, 1.6, 5)); c.slide(((inst, (m,)),), sl, no, tuple((j / 5, 1.5 + (q[j - 1] if j else 0)) for j in range(6 - 1)) + ((1, 1.5 + q[4]),), .60, .42, ((0, 0), (.10 + .06 * (i % 4), .5 + .3 * r.random()), (.55, r.uniform(.4, 1)), (1, .9)))      # every player slides on his own way, so it is a swarm and not a siren
    c.ch('vc_trem', sl, (40, 41), no - sl, .45, att=.3); c.slide((('hrn_sus', (52, 53)), ('tbn_sus', (46,))), lb, min(no, lb + .8), ((0, 0), (1, -4)), .75, .45, ((0, 0), (.3, 1), (1, .1))); ticks(c, sl + .1, no - .05, .085, .05, .22, 8, .45); c.done(-16.5, .045)
    # ... nothing at all from the nose to the hiccup ...
    # 9 the whip
    sn, fi = EV['snap'], EV['face_in']; c = Cue(sn, fi, .30, 1.8, .4); cluster(c, sn, .10, .95); c.ch('tpt_stac', sn, (75, 82, 83), .2, 1.0); c.hit('snare', sn, .6, k=6); c.hit('bass', sn, .8, k=8); c.hit('crash', sn, .35, k=2, secs=.45); c.done(-8.0, None, .1)
    # 10 who pulled my hair: the lullaby at last with its chords, slow and sad and wide. Every word gets its note: pulled = PULL, hair = ROPE
    T4 = [fi - .02] + [w('who', i) - .04 for i in range(4)]; e10 = EV['point']; c = Cue(fi - .1, e10 - .1, .50, 4.2, .9)
    for i, t in enumerate(T4):
        nx = T4[i + 1] if i < 4 else e10 - .5; d = nx - t; H = CHORDS[i]; a = .30 if i else .55
        for sec, inst, v in (('cb', 'cb_sus', .50), ('vc', 'vc_sus', .52), ('vla', 'vla_sus', .55), ('vln', 'vln_sus', .50)): c.ch(inst, t, H[sec], d + .10, v, att=a, rel=.55, legato=True)
        c.n('vln_sus', t, MOTIF[i], d + .06, .62, att=a * .6, rel=.5, legato=True); c.n('vln_sus', t, MOTIF[i] - 12, d + .06, .55, att=a * .6, rel=.5, legato=True); c.n('harp', t + .02, MOTIF[i], 1.6, .55); c.n('harp', t + .02, H['cb'][0] + 12, 1.6, .45)
    c.done(-15.0, None, .3)
    # 11 left, right, at us: the same five notes on tiptoe. Then nobody plays, he has to say it alone
    s10, po = C['s10'], EV['point']; c = Cue(s10, po, .16, .9, .25); u = (po - .10 - (s10 + .16)) / 6
    for i in range(5): t = s10 + .16 + BEAT[i] * u; c.n('vln_pizz', t, MOTIF[i] - 12, .15, .75); c.n('bsn_stac', t, MOTIF[i] - 24, .12, .55); c.n('cl_stac', t, MOTIF[i], .1, .35)
    c.done(-20.5)
    # 12 the eye turns to us: it swells and swells and is cut off for one whispered word
    ro, yo, gr = EV['eyeroll'], L['you'], EV['grab']; c = Cue(C['s11'], yo - .06, .30, 2.0, .0); c.ch('cb_sus', C['s11'], (28, 29), yo - C['s11'], .6, att=.1); c.ch('vc_trem', C['s11'], (40, 41, 46), yo - C['s11'], .7, att=.2); c.ch('hrn_sus', ro, (46, 47, 52), yo - ro, .8, att=.4); c.slide((('vln_trem', (76, 77, 82)), ('vla_sus', (64, 65))), ro - .1, yo - .06, ((0, -3), (1, 4)), .7, .9, ((0, 0), (1, 1)))
    for i in ('cb_sus', 'vc_trem', 'hrn_sus'): c.expr(i, (C['s11'], .10), (ro, .30), (yo, 1.3))
    c.swell(yo - .06, .6, .3); c.done(-13.0, .025)
    # 13 the hand closes, the lift: a wave that starts under the street and breaks above the clouds, there the whole orchestra sings the lullaby
    li, ci, co, bo, mo, bl = EV['lift'], EV['clouds2_in'], EV['clouds2_out'], EV['body'], EV['mouth'], EV['black']; c = Cue(gr, li + .02, .30, 1.8, .3); t = gr + .36; cluster(c, t, .26, .9); c.hit('bass', t, .8, k=7); c.hit('timp', gr + .10, .25, midi=40); c.hit('timp', gr + .23, .35, midi=40); c.done(-11.0, None, .1)
    c = Cue(li, bo, .30, 2.0, .25); n = 15; s = (bo - li) / n
    for i in range(n):
        t = li + i * s; m = MOTIF[i % 5] - 24 + 4 * (i // 5) + (12 if i >= 10 else 0); v = .66 + .34 * i / n; c.n('vln_sus', t, max(55, m), s * 1.05, v, att=.006, rel=.05); c.n('vla_sus', t, max(48, min(84, m - 12)), s, v, att=.006, rel=.05); c.n('harp', t, m, .4, v); c.n('fl_sus', t, max(60, min(94, m + 12)), s, v * .7, att=.008, rel=.04)
        if i % 5 == 0: c.ch('tbn_sus', t, (43 + i // 5 * 2, 50 + i // 5 * 2), s * 4.8, v, att=.02); c.n('tuba_sus', t, 36 + i // 5 * 2, s * 4.8, v, att=.02); c.hit('timp', t, .5 * v, midi=43)
    c.ch('hrn_sus', li, (52, 55, 60), bo - li, .9, att=.9); c.hit('timp_roll', li, .5, k=0, secs=bo - li); c.swell(bo, 1.45, 1.0); c.done(-11.5)
    c = Cue(bo, mo + .02, .44, 4.0, .35); e2 = min(e, (mo - bo) / 8.6); TT = [bo + BEAT[i] * e2 for i in range(5)] + [mo + .05]; c.hit('crash', bo, .8, k=1); c.hit('gong', bo - .02, .6, k=3); c.hit('crash', TT[4], .7, k=2)
    for i in range(5):
        t, d = TT[i], TT[i + 1] - TT[i]; H = CHORDS[i]; m = MOTIF[i]; k = dict(att=.008, rel=.12); c.ch('tpt_sus', t, (m, m - 12), d, 1.0, **k); c.ch('hrn_sus', t, (m - 24, m - 12 if m - 12 <= 72 else m - 24), d, 1.0, **k); c.ch('vln_sus', t, (m, min(88, m + 5)), d, .95, **k); c.ch('vla_sus', t, H['vla'], d, .95, **k); c.ch('tbn_sus', t, H['vc'], d, .95, **k); c.n('tuba_sus', t, H['cb'][0], d, 1.0, **k); c.ch('cb_sus', t, (H['cb'][0] - 12, H['cb'][0]), d, 1.0, **k); c.ch('vc_sus', t, H['vc'], d, .95, **k); c.n('piano', t, H['cb'][0] - 12, d + .3, .95); c.n('glock', t, m + 12, .8, .9); c.hit('timp', t, .7, midi=H['cb'][0]); c.hit('bass', t, .6 if i in (0, 4) else .3, k=0)
    c.done(-7.5, None, .15)
    # 14 the mouth: the beautiful chord slides open into a scream, and somebody switches the world off
    c = Cue(mo, bl, .30, 2.0, .0); c.slide((('vln_trem', (75, 79, 82)), ('vla_sus', (63, 67)), ('vc_trem', (51, 55, 58))), mo, bl, ((0, 0), (.35, 1), (1, 13)), .9, 1.0, ((0, .4), (1, 1.2))); d = bl - mo; c.ch('hrn_sus', mo, (51, 52, 58), d, .95, att=.5); c.ch('tuba_sus', mo, (39, 40), d, .9, att=.4); c.ch('cb_sus', mo, (27, 28), d, .9, att=.2)
    for i in range(int(d / .075)): c.ch('tbn_stac', mo + i * .075, (39, 40, 46), .1, .45 + .5 * i * .075 / d)
    for i in ('hrn_sus', 'tuba_sus', 'cb_sus'): c.expr(i, (mo, .35), (bl, 1.3))
    c.hit('timp_roll', mo, .55, k=1, secs=d); c.swell(bl, d, 1.0); c.swell(bl, d, .7, 'gong', 3); c.done(-8.0, .006, .1)
    # 15 black. One note, the first of the lullaby. It rings into the first picture, and there the tune goes on
    c = Cue(END - max(.10, min(.27, (END - bl) * .8)), END, .45, 3.6, 1.6); c.lullaby(c.a, e, 1.0, (0,), ring=1.8); c.done(-15.5)

# ================================================================ 5. EVERY SOUND IN ITS PLACE
def hand_in(d):
    """something as big as a street comes down through the clouds: the air has to get out of its way"""
    a = air(d + .25, lambda u, f: (band(f, 150 + 330 * u, .9) + .6 * band(f, 90, .6)) * np.sin(pi * u ** 1.5) ** 1.2, 101, 1.0); k = lay(d + .3, (pan(rec('402759', .02, .10, .40, 130, 6000, fo=.05), -.4), d * .35, .6), (pan(rec('402759', .245, .33, .42, 130, 6000, fo=.05), .4), d * .62, .55), (pan(rec('402759', .90, .97, .40, 130, 6000, fo=.05), 0), d * .85, .5)); return lay(d + .3, (pk(a), 0, 1.), (k, 0, .8), (rec('431390', .2, .2 + d * 1.1, 1.0, 45, 900, fi=.1, fo=.1), 0, .6))
def lips():
    """two wet lips open, directly at the ear"""
    a = rec('418853', 3.72, 3.84, 1.05, 500, 9000, fi=.002, fo=.03); return lay(.18, (a, 0, 1.), (pk(bubbles(.09, 90, 1300, 4200, 103)), .015, .35))
def effects():
    s = lambda k, q: C[k] + q; at = lambda t, *a, **k: None
    # s1 the first picture is a lightning strike; he pulls; the rope hums up into the sky; the sky answers
    ev('thunder', 0.0, thunder(), -5.5, sky=.10); ev('rope', EV['pull'], rope_pull(.35), -12.5, hit=.35, p=-.10, sky=.35); ev('drips', .2, small_drips(C['s3'] - .5, .42, 2), -30, street=.15)
    ev('sky groans', EV['ow'] + .30, sky_groan(2.7), -14.5, sky=.45, until=EV['drip'] + .75, cut=.7)
    # s2 hair
    ev('drop', EV['drip'], drip(1050, 1, 1.15), -13.5, hit=.006, p=.12, street=.12); ev('drop', EV['drip'] + .62, drip(1500, 5, .8), -21, p=-.25, street=.12); ev('drop', EV['drip'] + 1.28, drip(1250, 9, .9), -20, p=.3, street=.12); ev('wet rope', s('s2', .10), rope_creak(.55, 7, 13, 41, 1.0), -23, p=.05); ev('he lets go', min(EV['ride'] - .12, said('hair') + .02), rec('148972', .17, .40, .95, 500, 9000, fo=.05), -20, p=-.1)
    # s3 the flight and the emptiness
    z = EV['clouds_out'] - .075; ev('flight', EV['ride'], flight(EV['clouds_in'] - EV['ride'], z - EV['clouds_in']), -8.5, hit=0, until=z, cut=.012); w = high_wind(EV['drag'] - EV['clouds_out'] + .1); ev('wind above the clouds', EV['clouds_out'] + .02, env(w, (0, 0), (.35, .8), (.9, 1.), (EV['eye_open'] - EV['clouds_out'], .8), (EV['pupil'] - EV['clouds_out'], .45)), -19.5, until=EV['drag'], cut=.04); ev('it breathes', s('s4', -.10), breath(EV['eye_open'] - C['s4'], False, 2), -23.5, sky=.5)
    # s4 the eye
    ev('eyelid', EV['eye_open'], eyelid(), -9.0, hit=.03, sky=.12); ev('pupil', EV['pupil'], pinprick(), -14.5, sky=.20, until=EV['drag'], cut=.06)
    # s5 ropes, tags, lamps, Dad, shutter
    dr, lo, sh = EV['drag'], EV['lights_off'], EV['shutter']; ev('ropes dragged', dr, ropes_dragged(sh - dr), -12.0, until=sh - .02, cut=.10, street=.10)
    for i, (q, p) in enumerate(((.15, -.55), (.40, .5), (.66, -.2), (.97, .65), (1.32, -.6))): (ev('tag', dr + q, tag_tear(i), -15.0 - .8 * i, p=p, street=.12) if dr + q < sh - .3 else None)
    for i, t in enumerate(lo): n = i / max(1, len(lo) - 1); ev(f'light {i + 1}', t, relay(n, i), -20.5 + 12.0 * n ** 1.3, hit=RELAY_HIT, p=(-1 if i % 2 else 1) * (.18 + .62 * n) if i < len(lo) - 1 else 0.0, street=.30 * (1 - n) + .08)
    ev('window', L['dad'] - .16, rec('274085', 1.02, 1.40, 1.5, 300, 9000, fi=.02, fo=.08), -23, p=.35, street=.15); ev('shutter', sh, shutter(), -7.0, p=.35, street=.30)
    # s6 five fingertips
    tk = EV['tok']; ev('hand comes down', EV['hand_in'], hand_in(max(.25, tk[0] - EV['hand_in'])), -14.5, sky=.2)
    for i, t in enumerate(tk): n = i / max(1, len(tk) - 1); ev(f'TOK {i + 1}', t, tok(.30 + .70 * n, i), -8.5 + 4.0 * n, p=(-.55, .5, -.35, .3, 0)[i % 5], street=.22 * (1 - n) + .08, sky=.10)
    # s7 the finger looks for him
    sl, lb, no, hc = EV['slide'], EV['lamp_bend'], EV['nose'], EV['hic']; ev('fingertip', sl, lay(.5, (rec('332668', .04, .30, .7, 60, 3500, fo=.1), 0, 1.), (grit_stop(), .02, .4)), -16, p=.25, street=.15); ev('nail', sl + .06, sweep_pan(scrape(lb - sl - .02, 1, .45, .75), .45, .15), -14.5, street=.14); d2 = max(.2, no - lb - .42); ev('nail', no - d2, sweep_pan(scrape(d2, 2, .6, 1.0), .15, 0), -13.0, street=.10); ev('lamp', lb, lamp_bend(no - lb), -10.5, p=-.45, street=.22, until=no + .10, cut=.10); ev('it stops', no, grit_stop(), -16.5, street=.10)
    t = no + .16
    while t < hc - .30: ev('heart', t, heart(), -17.0); t += .80
    ev('one drop', EV['drop'], drip(1180, 3, 1.05), -14.0, hit=.006, street=.45); ev('it moves away', EV['away'], finger_away(), -22.5, p=.15, street=.12)
    # s8 the hiccup gets an echo and one hand on the mouth; then the whip
    ev('hand on mouth', hc + .19, rec('389170', .15, .30, 1.2, 250, 7000, fo=.05), -25, p=-.05); ev('SNAP', EV['snap'], snap_back(), -5.5, hit=.085, sky=.28, street=.22); ev('stones', EV['snap'] + .30, rubble(.7, 26, 105, 600, 3000), -25, street=.15); ev('drops', EV['snap'] + .45, small_drips(1.0, .24, 6), -27, street=.2)
    # s9 the hair comes down, it breathes in, and asks
    fi, wh = EV['face_in'], L['who']; ev('hair falls', fi - .20, hair_curtain(1.35), -12.5, street=.06); ev('it breathes in', wh - .86, breath(.82, False, 1), -15.0, sky=.22); ev('it breathes out', said('who') + .06, breath(max(.45, EV['point'] - said('who') - .35), True, 1), -19.5, sky=.22); ev('hair slides', wh + .3, strokes(max(.5, C['s10'] - wh - .5), .28, .55, 12, 170, 3800), -27)
    # s10 he trembles and looks around
    a, b = C['s10'], EV['point']; ev('teeth', a + .08, env(teeth(b - a - .15), (0, .6), (.3, 1), (b - a - .15, .35)), -24.5, p=-.05)
    for q in (.16, .46, .76): ev('he looks', a + q * (b - a) / 1.0, rec('280205', 2.35 + q, 2.55 + q, 1.35, 400, 9000, fi=.03, fo=.06), -26.5, p=(q - .45))
    ev('he points', b + .02, rec('280205', 2.9, 3.3, 1.1, 350, 8000, fi=.08, fo=.15), -25.5, p=.05)
    # s11 the eye
    ro, yo = EV['eyeroll'], L['you']; ev('eye rolls', ro - .03, eye_roll(max(.3, min(.5, yo - ro - .1))), -12.0, sky=.10); ev('at the ear', yo - .40, breath(.36, False, 0), -18.5, p=.3); ev('lips', yo - .075, lips(), -18.5, p=.35)
    # s12 the hand, the lift, the whole body
    gr, li, ci, co, bo, mo, bl = (EV[k] for k in ('grab', 'lift', 'clouds2_in', 'clouds2_out', 'body', 'mouth', 'black')); ev('hand closes', gr, grab(), -8.5); ev('lift', li, lift(ci - li, co - ci), -9.5); w = high_wind(bl - co + .05, 1.2); ev('wind', co + .02, env(w, (0, 0), (.3, 1), (mo - co, .9), (bl - co, 1.0)), -20, until=bl, cut=.008); ev('the body', bo - .05, sky_groan(mo - bo + .4, 5), -14.5, sky=.30)
    # s13 the mouth, the black
    ev('jaw', mo, jaw(), -8.5, hit=.02, sky=.15); ev('it sucks us in', mo + .02, swallow_wind(bl - mo - .02), -6.0, until=bl, cut=.006)
def night_bed():
    """the air of a wet street at night, very quiet; it holds its breath when the finger is there"""
    x = duo('45642', .2, 6.5, 7.0, .72, 110, 1100, fi=.01, fo=.01); k = int(.9 * SR); w = np.linspace(0, 1, k)[:, None]; y = x[:-k].copy(); y[:k] = y[:k] * w + x[-k:] * (1 - w); y = np.tile(y, (N // len(y) + 2, 1))[:N]; y = y * db(-41) / (np.sqrt((phone(y) ** 2).mean()) + 1e-9); t = np.arange(N) / SR; pts = [(0, 1), (EV['clouds_out'] - .10, 1), (EV['clouds_out'] - .07, 0), (EV['drag'] - .01, 0), (EV['drag'], 1), (EV['nose'], 1), (EV['nose'] + .15, .30), (EV['snap'], .30), (EV['snap'] + .3, 1), (EV['black'] - .01, 1), (EV['black'], 0), (END, 0)]; return y * np.interp(t, *zip(*pts))[:, None]

# ================================================================ 6. THE MIX
SPEECH = dict(ow=-13.0, hair=-12.0, dad=-9.5, hic=-8.5, who=-8.5, them=-13.0, you=-9.0)        # loudness of a line on a phone, dB
DUCK = dict(ow=(-3, -6), hair=(-4, -5), dad=(-8, -7), hic=(0, 0), who=(-3, -9), them=(-8, -5), you=(-8, -9))   # what music and effects give way while somebody speaks
def talk(x): p = phone(x); n = 960; e = np.sort((p[:len(p) // n * n].reshape(-1, n) ** 2).mean(1)); return 10 * np.log10(e[int(len(e) * .4):].mean() + 1e-12)
def smooth_db(x, a=.05, r=.16):
    """volume curve in dB: goes down a little before the voice comes, comes back slowly"""
    k = 480; y = x[::k]; y = minimum_filter1d(y, int(a * 100) * 2 + 1, mode='wrap'); o = y.copy(); c = o[0]; g = np.exp(-1 / (r * 100)); g2 = np.exp(-1 / (.022 * 100))
    for _ in range(2):
        for i in range(len(y)): c = (g if y[i] > c else g2) * c + (1 - (g if y[i] > c else g2)) * y[i]; o[i] = c
    return np.interp(np.arange(len(x)), np.arange(len(o)) * k, o)
def gate(a, b, rise=.004, fall=.02):
    t = np.arange(N) / SR; return np.clip((t - a) / rise, 0, 1) * np.clip((b - t) / fall, 0, 1) if a > 0 else np.clip((b - t) / fall, 0, 1)
def echoes():
    out = np.zeros((N, 2))
    for (k, i), b in SEND.items():
        if not np.abs(b).max() > 0: continue
        a, e = CUTS[i], CUTS[i + 1]; i0 = max(0, int((a - .1) * SR)); i1 = min(N, int((e + .2) * SR)); ir = space(k); y = np.stack([ss.oaconvolve(b[i0:i1, c], ir[:, c])[:i1 - i0] for c in range(2)], 1); z = np.zeros((N, 2)); z[i0:i1] = y; out += filt(z, 110 if k == 'street' else 90) * gate(0, e, fall=(.012, .10, .008)[i])[:, None]
    return out
def woolen(x):
    """inside a cloud everybody hears through wool"""
    t = np.arange(N) / SR; m = np.zeros(N)
    for a, b in ((EV['clouds_in'], EV['clouds_out'] - .075), (EV['clouds2_in'], EV['clouds2_out'])): m = np.maximum(m, np.clip((t - a) / .08 + .5, 0, 1) * np.clip((b - t) / .04 + .5, 0, 1))
    return x * (1 - m)[:, None] + filt(x, None, 520) * db(4.5) * m[:, None]
def lufs(x):
    y = ss.lfilter([1.0, -2.0, 1.0], [1.0, -1.99004745483398, 0.99007225036621], ss.lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1.0, -1.69065929318241, 0.73248077421585], x, axis=0), axis=0); c = np.concatenate([[0], np.cumsum((y ** 2).sum(1))]); n, h = int(.4 * SR), int(.1 * SR); i = np.arange(0, len(y) - n + 1, h); z = (c[i + n] - c[i]) / n; lv = -.691 + 10 * np.log10(z + 1e-20); g = z[lv > -70]; g = z[(lv > -70) & (lv > -.691 + 10 * np.log10(g.mean()) - 10)]; return float(-.691 + 10 * np.log10(g.mean()))
def true_peak(x): return float(20 * np.log10(max(np.abs(ss.resample_poly(x[:, c], 4, 1)).max() for c in (0, 1)) + 1e-12))
def limit(x, top, look=.002):
    c = db(top); w = int(look * SR); need = np.minimum(1, c / np.maximum(np.abs(x).max(1), 1e-9)); g = uniform_filter1d(minimum_filter1d(need, 2 * w + 1, mode='wrap'), 2 * w + 1, mode='wrap'); w2 = 24 * w; g2 = uniform_filter1d(minimum_filter1d(np.sqrt(need), 2 * w2 + 1, mode='wrap'), 2 * w2 + 1, mode='wrap'); return x * np.minimum(g, g2)[:, None]
def master(x, target=-14.0, tp=-1.5):
    x = ss.sosfiltfilt(ss.butter(2, 30 / (SR / 2), 'high', output='sos'), np.concatenate([x[-SR:], x, x[:SR]]), axis=0)[SR:-SR]; top = tp - .2
    for _ in range(9):
        x = x * db(target - lufs(x)); p = true_peak(x)
        if p <= tp and abs(lufs(x) - target) < .08: break
        x = limit(x, top); top -= max(0, true_peak(x) - tp)
    x = x * db(min(0, tp - true_peak(x))); return x.astype(np.float32), lufs(x), true_peak(x)
def curve24(x, t0=0.0):
    """loudness of a voice for every picture of the film, 0..1, ready for a mouth"""
    p = np.zeros(N); i = int(t0 * SR); m = min(len(x), N - i); p[i:i + m] = filt(mono(x[:m]), 90, 7000, 1); h = SR // FPS; n = N // h; e = np.sqrt((p[:n * h].reshape(n, h) ** 2).mean(1)); return e / (np.percentile(e[e > e.max() * .1], 92) + 1e-9)
def marks():
    """build/marks.json: real start and end of every line, its words, and how far a mouth is open in every picture"""
    n = N // (SR // FPS); J = dict(fps=FPS, pictures=n, note='open: 0..1 per picture of the film (index = picture number). giant = ow + who + you, hic = the hiccup, noob = hair + them, dad', lines={}, open={k: np.zeros(n) for k in ('giant', 'hic', 'noob', 'dad')})
    for k, t in L.items():
        x = sf.read(f'{V}/final_{k}.wav', dtype='float64')[0]; c = curve24(x[:int((W[k]['len'] + .10) * SR)], t); c = np.clip(c, 0, 1) ** .8; c[c < .06] = 0; who_ = 'giant' if k in ('ow', 'who', 'you') else 'hic' if k == 'hic' else 'dad' if k == 'dad' else 'noob'; J['open'][who_] = np.maximum(J['open'][who_], c); on = np.where(c > 0)[0]
        J['lines'][k] = dict(start=round(t + W[k]['words'][0]['start'], 3), end=round(t + W[k]['len'], 3), first_picture=int(on[0]), last_picture=int(on[-1]), words=[dict(word=q['word'], start=round(t + q['start'], 3), end=round(t + q['end'], 3)) for q in W[k]['words']])
    J['open'] = {k: [round(float(v), 3) for v in a] for k, a in J['open'].items()}; json.dump(J, open(B + '/marks.json', 'w')); return J
def main(check=False):
    effects(); music(); voice, md, fd = np.zeros((N, 2)), np.zeros(N), np.zeros(N)
    for k, t in L.items():
        x = sf.read(f'{V}/final_{k}.wav', dtype='float64')[0]; n = W[k]['len']; g = db(SPEECH[k] - talk(x[:int(n * SR)])); add(voice, x, t, g); i, j = int(t * SR), min(N, int((t + n) * SR)); md[i:j] = np.minimum(md[i:j], DUCK[k][0]); fd[i:j] = np.minimum(fd[i:j], DUCK[k][1])
        if k == 'hic': add(SEND['street', 2], x[:int(.35 * SR)], t, g * .40)
    md, fd = smooth_db(md), smooth_db(fd); fx = FX + echoes() + night_bed(); mus = woolen(MUS); fx, mus = fx * db(fd)[:, None], mus * db(md)[:, None]; low = ss.butter(1, 110 / (SR / 2), output='sos'); fx, mus = (x - .40 * ss.sosfiltfilt(low, x, axis=0) for x in (fx, mus))      # the deepest part only costs loudness on a phone
    y, lu, tp = master(fx + mus + voice); sf.write(B + '/mix.wav', y, SR, subtype='PCM_24'); print(f'mix.wav {len(y) / SR:.3f} s (film {END:.3f}), {lu:.2f} LUFS, true peak {tp:.2f} dB, {len(LOG)} effects'); marks()
    if check: import importlib; sys.path.insert(0, P); report(y, voice, fx, mus)
    return y, voice, fx, mus
def report(y, voice, fx, mus):
    pv, po, pf, pm, pa = phone(voice), phone(fx + mus), phone(fx), phone(mus), phone(y)
    for k, t in sorted(L.items(), key=lambda q: q[1]): i, j = int(t * SR), min(N, int(said(k) * SR)); m = 960; q = lambda x: (x[i:j][:(j - i) // m * m].reshape(-1, m) ** 2).mean(1); a, b = q(pv), q(po); on = a > a.max() * .05; print(f'  {k:5s}{t:6.2f}-{said(k):5.2f}  voice {10 * np.log10(a[on].mean() / (b[on].mean() + 1e-12)):+5.1f} dB over everything else on a phone')
    for name, t, t0, x in sorted(LOG, key=lambda q: q[1]):
        i = max(0, int(t0 * SR)); px = phone(np.concatenate([x, np.zeros((SR, 2))]))[max(0, -int(t0 * SR)):][:int(.8 * SR)]; j = min(N, i + len(px)); px = px[:j - i]; m = 2400; e = np.convolve(px ** 2, np.ones(m) / m, 'same'); p = int(np.argmax(e)); rest = po[i:j] + pv[i:j] - px; q = 10 * np.log10(e[p] / (np.convolve(rest ** 2, np.ones(m) / m, 'same')[p] + 1e-12)); print(f'  {t:6.2f} {name:22s}{q:+5.0f} dB against the rest' + ('   <- hidden' if q < -9 else ''))
    z = np.concatenate([y[-4800:], y[:4800]]).mean(1); d = np.abs(np.diff(z)); print(f'  loop point: step {d[4799]:.4f}, normal steps before it {np.percentile(d[4300:4799], 95):.4f}, after it {np.percentile(d[4800:5300], 95):.4f}')
if __name__ == '__main__': main('check' in sys.argv)
