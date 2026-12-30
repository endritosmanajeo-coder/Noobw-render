# sound54.py - IN EVERY PHOTO: every sound, the real orchestra and the mix in one file -> build/mix.wav
import sys, os, json, numpy as np, soundfile as sf
sys.argv = ['x']; os.chdir('/home/claude/p48'); q_ = open('ffx.py').read(); exec(compile(q_[:q_.index('# ================= 1. the roof')], 'ffx', 'exec'))
import re; _s4 = open('/home/claude/p44/sound4.py').read()
for f_ in ('glass', 'grind', 'groan'): exec(compile(re.search(r'^def ' + f_ + r'\(.*?(?=^\S)', _s4, re.S | re.M).group(0), f_, 'exec'), globals())
import importlib.util as iu; sp_ = iu.spec_from_file_location('score', '/home/claude/p48/score.py'); SC = iu.module_from_spec(sp_); sp_.loader.exec_module(SC)
P9 = '/home/claude/p54'; TL9 = json.load(open(P9 + '/build/timeline.json')); CU, DU, LI, END9 = TL9['cuts'], TL9['dur'], TL9['lines'], TL9['end']; VJ = json.load(open(P9 + '/build/voices.json'))['lines']; N9 = int(round(END9 * SR))
w0 = lambda k, i: LI[k] + VJ[k]['words'][i]['start']; le = lambda k: LI[k] + VJ[k]['len']; s = lambda k, q=0.: CU[k] + q; e_ = lambda k, q=0.: CU[k] + DU[k] + q
# ---------- voices
V9 = np.zeros((N9 + SR * 4, 2)); GV = {'07': .55, '08': .50, '01': 1.15, '15': 1.1, '16': 1.15, '22': .7, '23': 1.2}
for k, t in LI.items():
    x = sf.read(f'{P9}/v/final_{k}.wav', dtype='float64')[0]; x = x if x.ndim == 2 else np.stack([x, x], 1); x = x * GV.get(k, 1.0); stop = {'07': CU['s6'] + .06, '08': CU['s6'] + .06, '13': CU['s10c'] + .30, '19': CU['s16'] + .05}.get(k)
    if stop: n = int((stop - t) * SR); x = x[:n].copy(); f = min(len(x), int(.16 * SR)); x[-f:] *= np.linspace(1, 0, f)[:, None]
    i = int(t * SR); V9[i:i + len(x)] += x[:len(V9) - i]
# ---------- effects
b = np.zeros((N9 + SR * 4, 2))
def ev(t, x, g=0., p=0., stop=None):
    x = np.asarray(x, float); x = np.stack([x, x], 1) if x.ndim == 1 else x
    if t < 0: x = x[int(-t * SR):]; t = 0.
    if stop: n = max(400, int((stop - t) * SR)); x = x[:n].copy(); f = min(len(x), int(.05 * SR)); x[-f:] *= np.linspace(1, 0, f)[:, None]
    PU_(t, x, g, p)
def slide_(f0, f1, d, v=.02): n = int(d * SR); t = np.arange(n) / SR; u = t / d; f = f0 * (f1 / f0) ** u * (1 + v * np.sin(2 * np.pi * 7 * t)); y = np.sin(2 * np.pi * np.cumsum(f) / SR) + .18 * np.sin(4 * np.pi * np.cumsum(f) / SR); return y * np.minimum(1, t / .02) * np.minimum(1, (d - t) / .05)
import soxr
def roar(d=1.9, k=0, deep=1.0):
    """a scream of a boy, five times slower: a mountain. Two of them beat against each other, stones roll in it"""
    y, sr = sf.read(f'{P9}/v/take_07_1.wav', dtype='float64'); y = y if y.ndim == 1 else y.mean(1); n = int(d * SR); o = np.zeros(n); t = np.arange(n) / SR
    for sp, g, at in ((.150 * deep, 1.0, .55), (.205 * deep, .75, .80), (.31 * deep, .38, .50)): q = soxr.resample(y[int(at * sr):int((at + d * sp * 1.15) * sr)], sr * sp, SR); q = np.resize(q, n); o += g * q / (np.abs(q).max() + 1e-9)
    env = np.minimum(1, t / .05) * np.minimum(1, (d - t) / (.32 * d)) ** .8 * (1 + .25 * np.sin(2 * np.pi * 1.1 * t)); fl = 1 - .38 * (.5 + .5 * np.sin(2 * np.pi * 27 * t + 3 * np.sin(2 * np.pi * 2.3 * t))); br = noise_(d, 260, 3200, 77 + k)[:n, 0]; br /= np.abs(br).max(); o = np.tanh(2.6 * (o * .62 * fl + .20 * br * fl)) * env; o = filt(o, 55, 6500, 1); return np.stack([o, np.roll(o, int(.007 * SR))], 1) / np.abs(o).max()
def horn2(k=0): n = int(.22 * SR); t = np.arange(n) / SR; y = sum(np.tanh(2 * np.sin(2 * np.pi * f * t)) for f in (415, 523)); return filt(y, 300, 4200, 1) * np.minimum(1, t / .01) * np.minimum(1, (.22 - t) / .02) / 2
def squeak(d=.30): n = int(d * SR); t = np.arange(n) / SR; f = 620 + 900 * (t / d) ** 1.6 + 60 * np.sin(2 * np.pi * 21 * t); ph = 2 * np.pi * np.cumsum(f) / SR; return (np.sin(ph) + .5 * np.sin(2 * ph) + .3 * np.sin(3 * ph)) * np.minimum(1, t / .03) * np.minimum(1, (d - t) / .04) * (.75 + .25 * np.sin(2 * np.pi * 34 * t))
def rumble(d, k=0): x = noise_(d, 28, 170, 400 + k); u = np.linspace(0, 1, len(x)); return x / np.abs(x).max() * (np.minimum(1, u / .25) * np.minimum(1, (1 - u) / .2))[:, None]
def slurp(d=.34): x = noise_(d, 700, 4800, 510); n = len(x); t = np.arange(n) / SR; return x / np.abs(x).max() * (.55 + .45 * np.sin(2 * np.pi * 31 * t))[:, None] * (np.minimum(1, t / .05) * np.minimum(1, (d - t) / .06))[:, None]

def mb(midi, v=.5, d=1.6, det=0.0, wow=0.0, seed=0):
    """a music box: one steel tooth. det = out of tune (semitones), wow = the spring is tired"""
    n = int(d * SR); t = np.arange(n) / SR; f = 440 * 2 ** ((midi + det - 69) / 12) * (1 + wow * .012 * np.sin(2 * np.pi * 1.7 * t + seed)); ph = 2 * np.pi * np.cumsum(f) / SR; y = sum(a_ * np.sin(ph * r_ + .3 * i) * np.exp(-t / q_) for i, (r_, a_, q_) in enumerate(((1, 1, .75), (2.003, .32, .42), (3.01, .10, .25), (5.43, .10, .09), (8.9, .05, .04)))); y += .10 * noise_(d, 2500, 9000, 900 + seed)[:n, 0] / 3 * np.exp(-t / .004); return y * v * np.minimum(1, t / .0015) * np.minimum(1, (d - t) / .08)
def paper(k=0, d=.32): x = noise_(d, 900, 8200, 610 + k); u = np.linspace(0, 1, len(x)); r = np.random.default_rng(k); g = np.interp(u, np.linspace(0, 1, 14), r.uniform(.25, 1, 14)); return x / np.abs(x).max() * (np.sin(np.pi * u ** .8) ** 1.2 * g)[:, None]
def marker(d=.42, k=0): n = int(d * SR); t = np.arange(n) / SR; f = 1500 + 420 * np.sin(2 * np.pi * (1.0 / d) * t + k) + 60 * np.sin(2 * np.pi * 31 * t); y = np.sin(2 * np.pi * np.cumsum(f) / SR) * (.4 + .6 * np.abs(np.sin(2 * np.pi * 15 * t))); return (.35 * y + .9 * noise_(d, 1400, 5200, 640 + k)[:n, 0] / 3) * np.minimum(1, t / .02) * np.minimum(1, (d - t) / .05)
def shutter(): z = np.zeros(int(.5 * SR)); a_ = tick(0, .8); b_ = relay(2); b_ = b_ if np.ndim(b_) == 1 else np.asarray(b_).mean(1); z[:len(a_)] += a_; i = int(.05 * SR); z[i:i + len(b_)] += .9 * b_[:len(z) - i]; return z
def flashz(d=.9): n = int(d * SR); t = np.arange(n) / SR; f = 2600 + 6200 * (t / d) ** .7; return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .5) * .5
def plink(k=0): n = int(.5 * SR); t = np.arange(n) / SR; f = 1250 + 500 * np.exp(-t / .02) + 120 * k; return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .10)
def pant(k=0, d=.20): x = noise_(d, 500, 3400, 700 + k); u = np.linspace(0, 1, len(x)); return x / np.abs(x).max() * (np.sin(np.pi * u) ** 1.4)[:, None]
def sniff(k=0, d=.26): x = noise_(d, 1500, 6800, 720 + k); u = np.linspace(0, 1, len(x)); return x / np.abs(x).max() * (u ** 1.6 * (1 - u) ** .4 * 1.8)[:, None]
def drips(a, z, dens, g, seed=3): r = np.random.default_rng(seed); [ev(t, plink(int(r.integers(0, 6))) * .5, g + r.uniform(-5, 2), r.uniform(-.7, .7)) for t in np.sort(r.uniform(a, z, int(dens * (z - a))))]
WC = {2: LI['02'] - .03, 3: LI['03'] + .03, 4: LI['04'] + .03}
# s0 the first photo
ev(0, boom(38, 2.2, 3), -7, 0); ev(0, shutter(), -13, .2); ev(0, whoosh(1.2, 2600, 240, .4, .8, 21), -15, 0); t = w0('01', 2); ev(t - .02, marker(.40, 0), -15, .15); ev(t, boom(50, .8, 5), -10, 0); nite(.0, CU['s5'], -36, 5); ev(1.2, whoosh(.95, 160, 1400, .8, .8, 22), -15, 0)
# s1, s2, s3 the pages
q = s('s1'); [ev(q + .06 + .30 * i, heart(), -9, 0) for i in range(2)]; ev(q + .12, giant_breath(.35, True, 3) * .5, -21, 0)
for i, t in enumerate((LI['02'] - .34, LI['03'] - .36, LI['04'] - .36, s('s3'))): ev(t, paper(i, .36 if i < 3 else .5), -9 - (i == 3), .3 - .15 * i); ev(t + .30, knock(1, 0), -21, 0); ev(t + .32, boom((52, 48, 44, 38)[i], 1.0 + .4 * (i == 3), 30 + i), -9 + i * .5, 0)
[ev(WC[k], marker(.30, k), -15, .2 * (k - 3)) for k in WC]; [ev(s('s2', .5) + .62 * i, heart(), -11 + i * .6, 0) for i in range(5)]; ev(LI['05'] + .72, boom(34, 2.4, 40), -6, 0); ev(LI['05'] + .60, whoosh(.9, 120, 900, .9, .8, 23), -13, 0)
# s4 behind you
q = s('s4'); [ev(q + .05 + .46 * i, heart(), -8 + i, 0) for i in range(3)]; ev(q + .28, groan(1, .14, .7), -13, -.4); ev(q + .33, tick(0, .6), -20, -.4); ev(q + .37, tick(1, .6), -20, -.35); ev(q + .55, giant_breath(.45, False, 5), -14, -.3)
# s5 both scream
q = s('s5'); ev(q, boom(46, 1.2, 50), -5, 0); ev(q, slam(0, .9), -9, 0); ev(q + .05, whoosh(.55, 400, 4200, .4, 1., 24), -9, .3); ev(q + .10, paper(9, .5), -12, .3); [ev(q + .28 + .24 * i, spring(i), -13 - i, .2) for i in range(3)]; ev(q + .86, slam(1, .8), -10, .5); ev(q + .02, rumble(1.1, 6), -14, 0)
# s6 it is not what it looks like
q = s('s6'); [ev(q + .06 + .15 * i, whoosh(.13, 500, 2600, .5, .7, 60 + i), -19, (-.5, .5)[i % 2]) for i in range(9)]; q = s('s6b'); ev(q + .05, cloth(.2, 5), -20, .3); [ev(q + .16 + .16 * i, knock(1, 0), -11, .2) for i in range(2)]; ev(q + .34, whoosh(.56, 240, 5200, .85, 1., 25), -7, 0)
# s7 first steps
q = s('s7'); ev(q, shutter(), -14, 0); ev(q + .5, whoosh(.3, 600, 2000, .4, .6, 26), -17, 0); ev(q + .82, pop(300), -7, .1); ev(q + .84, cloth(.16, 11), -15, .1); [ev(q + 1.40 + .11 * i, pop(700 + 120 * i), -21, .1) for i in range(2)]; ev(q + 1.55, whoosh(.45, 1500, 260, .4, .8, 27), -15, .4); [ev(q + 1.86 + .13 * i, step(i, .8), -14, -.5 + .1 * i) for i in range(4)]; [ev(q + 2.30 + .24 * i, pop(420 + 60 * (i % 2)), -19, -.1 * i) for i in range(5)]; ev(q + 1.0, sf.read(f'{P9}/v/final_22.wav', dtype='float64')[0][:int(.7 * SR)] * .9, -4, .1)
# s8 rain
q = s('s8'); r_ = rain_(DU['s8'] + .25, 3); r_ = r_ / np.abs(r_).max(); g_ = np.interp(np.arange(len(r_)) / SR, (0, .08, .5, DU['s8'], DU['s8'] + .25), (0, .5, 1, 1, 0)); ev(q, r_ * g_[:, None], -12.5, 0); ev(q, shutter(), -14, 0); ev(q + .1, boom(33, 2.6, 60), -15, -.4); drips(q + .6, q + 3.3, 16, -15, 4); ev(q + 1.2, cloth(.25, 12), -21, .2); ev(q + 1.95, pop(520), -14, .2); ev(q + 3.05, groan(2, .2, .35), -20, -.4)
# s9 the bike
q = s('s9'); birds(q, e_('s9'), -29, 7); ev(q, shutter(), -14, 0); ev(q + .52, bell_(.5), -13, .3); ev(q + .72, bell_(.5), -14, .3); ev(q + .5, wind(3.9, 21, 520), -22, 0); [ev(q + .55 + .2417 * i, step(i, 1.), -11 - (i % 2), -.3) for i in range(16)]; [ev(q + 1.55 + .30 * i, pant(i, .19), -15 + .4 * i, -.3) for i in range(9)]; [ev(q + .5 + .115 * i, tick(i % 2, .5), -30, .2) for i in range(33)]
def lid(k=0):
    """a wet eyelid opens: a handful of tiny sticky clicks"""
    n = int(.18 * SR); y = np.zeros(n); r = np.random.default_rng(500 + k)
    for j in range(8):
        i = int((.008 + .12 * (j / 8) ** 1.3 + r.uniform(0, .008)) * SR); m = int(.024 * SR); t = np.arange(m) / SR; f = r.uniform(420, 860) * (1 + .02 * k); x = np.sin(2 * np.pi * (f * t + f * 16 * t * t)) * np.exp(-t / .006) * r.uniform(.4, 1) + .6 * filt(r.normal(0, 1, m), 1500, 6000) * np.exp(-t / .004); y[i:i + m] += x[:n - i]
    return y / np.abs(y).max()
def crackle(k=0, d=.5):
    """the first tearing crack of a lightning that is very near"""
    n = int(d * SR); t = np.arange(n) / SR; r = np.random.default_rng(700 + k); e = np.exp(-t / .045) + .5 * np.exp(-((t - .10) / .03) ** 2) + .35 * np.exp(-((t - .21) / .05) ** 2); x = filt(r.normal(0, 1, n), 900, 9500) * e; return np.tanh(2.2 * x / np.abs(x).max()) * .9
def gasp(k=0): x = giant_breath(.55, True, 9 + k); x = x if x.ndim == 1 else x.mean(1); i = np.arange(0, len(x) - 1, 1.75); return np.interp(i, np.arange(len(x)), x)
# s10 something is at the window
q = s('s10'); ev(q, shutter(), -14, 0); nite(q, s('s10b'), -33, 8); ev(q + .55, wind(3.6, 31, 330), -15, .4); ev(q + .80, squeak(.4) * .6, -21, .5); [ev(q + 1.28 + .052 * i, lid(i), -12, .35 + .02 * i) for i in range(15)]; tb = w0('23', 3); ev(tb + .09, crackle(1), -6, .4); ev(tb + .11, slam(1, 1.), -5, .35); ev(tb + .13, rumble(2.2, 21), -7, .2); ev(tb + .27, crackle(2, .35), -15, .5); ev(tb, groan(4, .20, .9), -11, .4); ev(tb + .10, boom(38, 1.6, 91), -8, .2); ev(q + 1.0, boom(30, 2.6, 70), -9, .2)
# s10b not this one
q = s('s10b'); t1 = LI['13'] + VJ['13']['words'][-1]['end'] + .10; ev(q + .08, slam(1, 1.), -8, .3); ev(q + .10, rumble(2.4, 9), -9, 0); ev(q, groan(0, .16, .9), -11, 0); [ev(w0('13', i) - .01, boom(44, 1.0, 80 + i), -7, 0) for i in range(3)]; ev(t1 - .28, giant_breath(.3, True, 6), -9, 0); ev(t1, roar(.98, 0, 1.0), -2.5, 0); ev(t1, slam(0, 1.), -5, 0); ev(t1, boom(36, 1.8, 90), -4, 0); ev(t1 + .05, whoosh(.9, 3400, 260, .2, 1., 28), -8, .4); ev(t1 + .27, gasp(), -5, 0); [ev(t1 + .27 + .034 * i, tick(i % 2, .9), -13, .1 * (i % 3 - 1)) for i in range(7)]; ev(t1 + .47, whoosh(.30, 5200, 500, .25, 1., 34), -5, 0); ev(t1 + 1.02, slam(1, .8), -17, .3); ev(t1 + 1.10, clink(), -24, .4)
# s10c he tucks him in
q = s('s10c'); nite(q, s('s11'), -34, 9); ev(q + .12, cloth(.55, 13), -15, .1); [ev(q + .78 + .19 * i, pop(170), -17, .1) for i in range(3)]; ev(q + 1.52, shutter(), -9, -.3); ev(q + 1.52, flashz(.7), -25, -.3); ev(q + 1.50, pop(1400), -14, -.3)
# s11, s12
q = s('s11'); nite(q, s('s13'), -37, 11); ev(q + .10, sniff(1), -17, 0); ev(LI['15'] - .30, sniff(2, .22), -17, 0); ev(q + 2.0, plink(1), -27, .1); ev(s('s12', .12), giant_breath(.55, True, 8) * .6, -18, -.2); ev(LI['16'] + VJ['16']['len'] - .1, plink(0), -24, .1)
# s13 the first birthday
q = s('s13'); ev(q, shutter(), -14, 0); [ev(q + .66 + .13 * i, knock(1, 0), -24, .1) for i in range(5)]; ev(q + 1.35, whoosh(1.1, 180, 2600, .45, .9, 29), -10, 0); ev(q + 2.02, wind(5.3, 41, 300), -19, 0); ev(LI['17'] - .35, cloth(.2, 14), -22, 0); ev(q + 4.0, cloth(.35, 15), -21, .2); q = s('s13b'); ev(q + .62, knock(1, 0), -13, .1); ev(q + .62, plink(2), -21, .1); shim(q + .7, q + 1.7, -27, 8, 4)
# s14, s14b, s15
q = s('s14'); [ev(q + .32 + .22 * i, cloth(.14, 16 + i), -23, .3) for i in range(4)]; ev(q + .1, sniff(3, .2), -20, 0); q = s('s14b'); ev(q + .02, whoosh(.3, 400, 1900, .5, .8, 31), -15, .2); ev(q + .33, cloth(.35, 20), -9, 0); ev(q + .34, pop(130), -8, 0); ev(q + .36, spring(1), -15, .1); ev(q + .85, cloth(.45, 21), -13, 0); ev(q + 1.3, plink(0), -23, -.1); q = s('s15'); ev(q + .2, cloth(.3, 22), -18, .3); t = e_('s15', -.20); ev(t, shutter(), -5, 0); ev(t, pop(1500), -9, 0); ev(t, flashz(1.0), -21, 0); ev(t, whoosh(.4, 5200, 800, .1, .8, 32), -15, 0)
# s16, s16b
q = s('s16'); ev(q + .05, paper(20, .3), -15, 0); ev(q + .32, marker(.40, 5), -15, -.1); ev(q + .70, marker(.40, 7), -15, .1); t = w0('20', 3); ev(t - .02, marker(.36, 9), -14, 0); ev(t, pop(240), -12, 0); ev(w0('20', 0), slide_(700, 300, .2), -21, 0); q = s('s16b'); ev(q - .25, whoosh(.34, 300, 4600, .8, 1., 33), -9, 0); ev(q + .02, slam(1, .6), -13, 0); [ev(q + .30 + .22 * i, knock(1, 0), -13, .1) for i in range(5)]; X9 = b
# ---------- music: one little lullaby (Brahms, 1868). First a broken music box, then everybody plays it
MBX = np.zeros((N9 + SR * 4, 2))
def box(notes, det=0., wow=0., g=.5, p=0.):
    for i, (t, m_, d) in enumerate(notes):
        y = mb(m_, g, d, det + (.10 * math.sin(i * 2.1) if wow else 0), wow, i); i0 = int(t * SR); y = y[:max(0, len(MBX) - i0)]; MBX[i0:i0 + len(y), 0] += y * (1 - .3 * p); MBX[i0:i0 + len(y), 1] += y * (1 + .3 * p)
import math
box([(.04, 88, 1.6), (.50, 88, 1.6), (.96, 91, 2.2), (1.92, 88, 1.6), (2.42, 88, 1.6), (2.95, 91, 2.0), (3.95, 88, 1.4), (4.50, 91, 1.4), (5.10, 96, 1.6), (5.72, 95, 1.6), (6.42, 92, 2.4)], -.22, 1., .42); box([(8.75, 88, 1.4), (9.12, 87, 1.6)], -.45, 1., .34)
z_ = CU['s16']; box([(z_ + .10, 88, 1.2), (z_ + .38, 88, 1.2), (z_ + .66, 91, 1.0)], 0, 0, .46); box([(CU['s16b'] + .80 + .13 * i, m_, .8) for i, m_ in enumerate((88, 91, 96, 100))], 0, 0, .40)
def creepy(c):
    c.n('cb_sus', 0, 28, 3.2, .75, att=.05); c.n('vc_trem', 0, (40, 41), 2.1, .5, att=.05); t = w0('01', 2); c.n('piano', t, (33, 34), 1.6, .85); c.n('vln_trem', t, (87, 88), 1.2, .45, att=.05); c.n('cb_sus', 3.0, 29, 3.4, .8, att=.3)
    for i, k in enumerate((2, 3, 4)): t = WC[k] - .06; c.n('piano', t, (34 + i, 35 + i), 1.2, .9); c.n('vc_trem', t, (46 + 2 * i, 47 + 2 * i, 52 + 2 * i), .75, .65 + .1 * i, att=.02); c.n('vln_trem', t, (76 + 3 * i, 77 + 3 * i), .8, .45 + .15 * i, att=.03); c.n('hrn_stac', t, (46 + 2 * i, 47 + 2 * i), .2, .8)
    c.n('vln_trem', CU['s3'] - .5, (84, 85, 90), .55, .75, att=.35); t = LI['05'] + .74; c.n('cb_sus', t, 25, 1.5, .9, att=.04); c.n('piano', t, (25, 37), 2.0, .9); c.n('vln_sus', t + .1, 97, 1.3, .22, att=.5)
def behind(c): a = CU['s4']; c.n('cb_sus', a, 28, 1.6, .6, att=.5); c.n('vln_sus', a, (94, 95), 1.6, .22, att=.9); c.n('vc_trem', a + .5, (40, 41), 1.1, .5, att=.6)
def shriek(c): t = CU['s5']; SC.tutti(c, t, 28, .55, 1., 4); c.n('vln_trem', t, (88, 89, 94, 95), .95, .95, att=.01); c.n('tpt_sus', t, (75, 76, 82), .6, .9, att=.02); c.n('tbn_sus', t, (40, 46), .8, 1., att=.02); [c.war(t + .12 * i, .9 - .08 * i, i) for i in range(6)]; [c.n('xylo', t + .72 + .06 * i, 84 - 3 * i, .08, .5) for i in range(8)]
def oops(c): a = CU['s6']; [c.n('vln_pizz', a + .02 + .17 * i, m_, .14, .55) for i, m_ in enumerate((60, 63, 66, 63, 59, 62, 65, 62, 58))]; [c.n('bsn_stac', a + .02 + .34 * i, m_, .15, .75) for i, m_ in enumerate((36, 42, 35, 41, 34))]; c.n('cl_stac', a + 1.20, 70, .1, .5); c.n('cl_stac', a + 1.32, 66, .1, .5)
def dive(c): a = CU['s6b']; SC.gliss(c, a + .16, (55, 57, 59, 60, 62, 64, 65, 67, 69, 71, 72, 74, 76, 77, 79, 81, 83, 84), .040, .5, 1.2); c.swell(CU['s7'] + .02, .7, -7); c.n('vln_sus', a + .1, (67, 71, 74), .80, .35, att=.5)
def bars(t0, b, L):
    """L = list of (beat, midi, beats)"""
    return [(t0 + q * b, m_, d * b) for q, m_, d in L]
FIRST = [(-1, 76, .5), (-.5, 76, .5), (0, 79, 2), (2, 76, .5), (2.5, 76, .5), (3, 79, 2), (5, 76, .5), (5.5, 79, .5), (6, 84, 1), (7, 83, 1.5), (8.5, 81, .5), (9, 81, 1), (10, 79, 1), (11, 74, .5), (11.5, 76, .5), (12, 77, 2), (14, 74, .5), (14.5, 76, .5), (15, 77, 2), (17, 74, .5), (17.5, 77, .5)]
def childhood(c):
    t0 = CU['s7'] + .50; b = (CU['s10'] - t0) / 18.0; N_ = bars(t0, b, FIRST); H_ = ((48, (64, 67, 72)), (48, (64, 67, 72)), (45, (64, 69, 72)), (48, (64, 67, 72)), (43, (62, 65, 71)), (43, (62, 65, 71)))
    for t, m_, d in N_:
        k = 0 if t < CU['s8'] - .05 else 1 if t < CU['s9'] - .05 else 2
        if k == 0: c.n('glock', t, m_, .9, .80); c.n('fl_sus', t, m_, d * .98, .85, att=.04); c.n('harp', t, m_ - 12, 1.0, .55)
        if k == 1: c.n('vln_sus', t, m_, d * 1.02, .80, att=.06, legato=True); c.n('fl_sus', t, m_, d * .98, .60, att=.04); c.n('harp', t, m_, 1.0, .5)
        if k == 2: c.n('vln_sus', t, (m_, m_ + 12), d * 1.02, .62, att=.04, legato=True); c.n('hrn_sus', t, m_ - 24, d * .98, .48, att=.05); c.n('glock', t, m_, .8, .40)
    for i, (lo, ch) in enumerate(H_):
        t = t0 + 3 * b * i; k = 0 if i < 2 else 1 if i < 4 else 2; [c.n('harp', t + b * .5 * j, (lo, ch[0], ch[1], ch[2], ch[1], ch[0])[j] + (0 if j else 0), .9, .36) for j in range(6)]; c.n('vc_sus', t, lo, 3 * b, .38 + .12 * k, att=.12); c.n('vla_sus', t, ch[:2], 3 * b, .28 + .12 * k, att=.18); [c.n('vln_pizz', t + b * (j + 1), ch, .16, .30 + .12 * k) for j in range(2)]
        if k: c.n('cb_sus', t, lo - 12, 1.2 * b, .5, att=.03)
        if k == 2: [(c.n('vc_sus', t + b * .5 * j, lo + (0, 12, 7, 12, 7, 12)[j], b * .45, .5, att=.02), c.war(t + b * .5 * j, .34 if j % 2 else .5, j)) for j in range(6)]
    SC.gliss(c, CU['s9'] - .30, (67, 69, 71, 72, 74, 76, 77, 79), .035, .4, 1.0)
def window(c):
    a, z = CU['s10'], CU['s10b']; tb = w0('23', 3); c.n('vln_trem', tb + .10, (87, 88, 93, 94), .55, .95, att=.01); c.n('tbn_stac', tb + .10, (38, 39, 44), .3, 1.); c.n('tpt_sus', tb + .10, (75, 76, 81), .35, .85, att=.01); c.drum('timp', tb + .10, -5, midi=38, vel=1.); c.n('cb_sus', a + .3, 26, z - a - .2, .75, att=.6); c.n('vc_trem', a + .5, (38, 39), z - a - .4, .55, att=.7); c.n('vln_trem', a + .9, (81, 82, 87), z - a - .8, .42, att=1.2); [c.n('vln_pizz', a + 1.0 + .21 * i, 86 - (i * 5) % 7, .1, .30) for i in range(8)]; c.n('glock', a + .55, 88, 1.2, .25); c.n('glock', a + .85, 87, 1.2, .25)
def shield(c):
    a = CU['s10b']; t1 = LI['13'] + VJ['13']['words'][-1]['end'] + .10; c.n('cb_sus', a, 26, t1 - a, .9, att=.1); [c.n('hrn_sus', w0('13', i), ch, w_, .75 + .1 * i, att=.05) for i, (ch, w_) in enumerate((((50, 57), .32), ((53, 58), .34), ((55, 62), .9)))]; [c.n('tbn_sus', w0('13', i), (38, 39, 43)[i], .3 + .5 * (i == 2), .9, att=.03) for i in range(3)]; [c.drum('timp', w0('13', i), -9, midi=38, vel=.8) for i in range(3)]; c.n('vln_trem', a + .6, (74, 77, 81), t1 - a - .6, .6, att=.9); [c.war(a + .3 + .11 * i, .3 + .04 * i, i) for i in range(int((t1 - a - .3) / .11))]; c.swell(t1, 1.0, -6)
    SC.tutti(c, t1, 26, .8, 1., 5); c.n('hrn_sus', t1, (50, 57, 62, 65), .85, 1., att=.02); c.n('tbn_sus', t1, (38, 45, 50), .85, 1., att=.02); c.n('tpt_sus', t1, (74, 77), .8, .9, att=.03); c.n('vln_trem', t1, (86, 89, 93), .8, .9, att=.02); [c.war(t1 + .13 * i, .95 - .05 * i, i) for i in range(6)]
def tuck(c): a = CU['s10c']; c.n('vln_sus', a + .05, (72, 76), 1.7, .26, att=.35); c.n('vla_sus', a + .05, (60, 67), 1.7, .28, att=.35); c.n('vc_sus', a + .05, 48, 1.7, .32, att=.3); [c.n('harp', a + .30 + .27 * i, m_, 1.4, .42) for i, m_ in enumerate((76, 76, 79))]; [c.n('glock', a + .30 + .27 * i, m_, 1.2, .26) for i, m_ in enumerate((76, 76, 79))]
def tears(c):
    a, z = CU['s11'], CU['s13']; b = .62; [c.n('piano', a + .10 + q * b, m_, d * b + .8, .44) for q, m_, d in ((0, 76, .5), (.5, 76, .5), (1, 79, 2), (3, 76, .5), (3.5, 76, .5), (4, 81, 2.2))]; [c.n('piano', a + .10 + q * b, m_, 2.4, .30) for q, m_ in ((1, (45, 57, 60)), (4, (41, 53, 57)))]; c.n('vc_sus', a + .7, 45, 1.9, .30, att=.5); c.n('vla_sus', a + .7, (60, 64), 1.9, .24, att=.6); c.n('vc_sus', a + 2.55, 41, 1.8, .32, att=.4); c.n('vla_sus', a + 2.55, (57, 60), 1.8, .26, att=.5)
    t = CU['s12'] + .25; c.n('piano', t, (43, 55), 2.6, .32); c.n('piano', t + .02, 74, 2.0, .36); c.n('vla_sus', t, (59, 62), 2.4, .26, att=.5); c.n('vln_sus', t + .3, 86, 2.2, .20, att=1.0); c.n('vc_sus', t, 43, 2.4, .30, att=.4)
D9, D10, D13, D14, D15, D16 = CU['s13'] + 2.45, CU['s13'] + 4.62, CU['s14'] + .40, CU['s14b'] + .84, CU['s15'] + 1.12, CU['s16'] - .16
def love(c):
    a = CU['s13']; c.n('vla_sus', a + .5, (60, 64, 67), D9 - a - .5, .30, att=.6); c.n('vc_sus', a + .5, 48, D9 - a - .5, .34, att=.6); [c.n('glock', a + .72 + .16 * i, m_, 1., .28) for i, m_ in enumerate((84, 88, 91, 96, 91))]; c.n('harp', a + .6, (48, 55, 60), 1.6, .32)
    M_ = [(D9 - .82, 72, .42, .5), (D9 - .40, 72, .42, .55), (D9, 84, (D10 - D9) * .66, .82), (D9 + (D10 - D9) * .66, 81, (D10 - D9) * .17, .6), (D9 + (D10 - D9) * .83, 77, (D10 - D9) * .17, .6), (D10, 79, (D13 - D10) * .60, .72), (D13 - .72, 72, .36, .62), (D13 - .36, 72, .36, .7), (D13, 84, (D14 - D13) * .66, .95), (D13 + (D14 - D13) * .66, 81, (D14 - D13) * .17, .85), (D13 + (D14 - D13) * .83, 77, (D14 - D13) * .17, .85), (D14, 79, (D15 - D14) * .66, .9), (D14 + (D15 - D14) * .66, 76, (D15 - D14) * .17, .75), (D14 + (D15 - D14) * .83, 72, (D15 - D14) * .17, .75), (D15, 77, (D16 - D15) / 3, .66), (D15 + (D16 - D15) / 3, 76, (D16 - D15) / 3, .6), (D15 + (D16 - D15) * 2 / 3, 74, (D16 - D15) / 3, .55), (D16, 72, 1.0, .55)]
    for t, m_, d, v in M_:
        c.n('vln_sus', t, m_, d * 1.04, v, att=.06, legato=True); c.n('vln_sus' if t >= D13 - .8 else 'fl_sus', t, m_ + (12 if t >= D13 - .8 else 0), d * 1.02, v * .55, att=.06); c.n('vc_sus' if t < D13 - .8 else 'hrn_sus', t, m_ - 12, d * 1.02, v * .62, att=.07)
        if d > .5: c.n('harp', t, m_, 1.6, .4)
    for t, z, lo, ch in ((D9, D10, 41, (57, 60, 65)), (D10, D13, 40, (55, 60, 67)), (D13, D14, 41, (57, 60, 65)), (D14, D15, 45, (57, 60, 64)), (D15, D15 + (D16 - D15) * .5, 38, (57, 60, 65)), (D15 + (D16 - D15) * .5, D16, 43, (55, 59, 65)), (D16, D16 + .9, 36, (55, 60, 64))):
        big_ = t >= D13 - .1; c.n('vla_sus', t, ch[:2], z - t, .40 + .2 * big_, att=.12); c.n('vc_sus', t, lo + (12 if lo < 40 else 0), z - t, .48 + .15 * big_, att=.10); c.n('cb_sus', t, lo - 12 if lo - 12 >= 28 else lo, z - t, .50 + .15 * big_, att=.08); n_ = max(3, int(round((z - t) / .30))); [c.n('harp', t + (z - t) * j / n_, (lo, ch[0], ch[1], ch[2], ch[2] + 7 if False else ch[1] + 12, ch[2])[j % 6], 1.0, .34) for j in range(n_)]
        if big_ and t < D15: c.n('hrn_sus', t, ch[:2], z - t, .42, att=.2)
    c.swell(D9, .9, -13); c.swell(D13, 1.1, -7); c.drum('timp', D13, -9, midi=41, vel=.8); c.drum('timp', D14, -12, midi=45, vel=.7); SC.gliss(c, D16 - .02, (60, 64, 67, 72, 76, 79, 84, 88, 91, 96), .055, .42, 1.6)
def cheeky(c): t = w0('20', 2); [c.n('bsn_stac', t - .02 + .20 * i, m_, .13, .7) for i, m_ in enumerate((43, 47, 50, 53, 55))]; [c.n('vln_pizz', t + .08 + .20 * i, m_, .12, .5) for i, m_ in enumerate((67, 71, 74, 77, 79))]
def hello(c): t = CU['s16b']; c.n('tuba_sus', t, 36, .18, .9, att=.01); c.n('tbn_stac', t, (48, 52, 55), .16, .9); c.n('tpt_stac', t, (72, 76, 79), .16, .8); [c.n('xylo', t + .30 + .11 * i, m_, .08, .55) for i, m_ in enumerate((84, 86, 88, 91, 88, 91, 96))]; c.n('tuba_sus', t + .33, 43, .16, .8, att=.01); c.n('tuba_sus', t + .66, 36, .16, .8, att=.01); [c.n('hrn_stac', t + .50 + .33 * i, (64, 67), .1, .6) for i in range(2)]
Q9 = [('A', creepy, 0, CU['s4'] - .15, .25, -17.5, []), ('B', behind, CU['s4'] + .02, CU['s5'] - .03, .02, -24, []), ('C', shriek, CU['s5'], CU['s6'] + .02, .05, -13.0, []), ('D', oops, CU['s6'], CU['s6b'], .06, -21, []), ('E', dive, CU['s6b'] + .05, CU['s7'] + .30, .3, -18, []), ('F', childhood, CU['s7'] + .02, CU['s10'] - .02, .10, -17.0, []), ('G', window, CU['s10'] + .28, CU['s10b'] + .02, .10, -20, []), ('H', shield, CU['s10b'], CU['s10c'] + .02, .30, -13.5, []), ('I', tuck, CU['s10c'] + .05, CU['s11'] + .25, .4, -23, []), ('J', tears, CU['s11'] + .08, CU['s13'] + .45, .5, -21.5, []), ('K', love, CU['s13'] + .5, CU['s16'] + .70, .7, -14.5, []), ('M', cheeky, w0('20', 2) - .05, CU['s16b'] - .05, .05, -21, []), ('N', hello, CU['s16b'], END9, .0, -16.5, [])]
M9 = np.zeros((N9 + SR * 4, 2))
for i, (n_, f_, a, z_, ring, lv, stops) in enumerate(Q9):
    c = SC.Cue(a, z_, 20 + i, ring); f_(c); y, a0 = c.done(lv, stops=stops, verb=.24, secs=1.8, drums=3 if n_ in 'CHKN' else 0); i0 = int(round(a0 * SR)); j = max(0, -i0); i0 = max(0, i0); n = min(len(y) - j, len(M9) - i0); f = min(n, int(.02 * SR)); y = y[j:j + n].copy(); y[-f:] *= np.linspace(1, 0, f)[:, None]; M9[i0:i0 + n] += y; print(n_, round(a, 2), 'peak', round(float(np.abs(y).max()), 2), flush=True)
import scipy.signal as sg_
w_ = far(MBX, .35) if False else MBX; ir = np.random.default_rng(5).normal(0, 1, (int(1.4 * SR), 2)) * np.exp(-np.arange(int(1.4 * SR)) / SR / .32)[:, None]; ir = filt(ir, 300, 6000, 1); ir /= np.sqrt((ir ** 2).sum(0)).max(); wet = np.stack([sg_.fftconvolve(MBX[:, k], ir[:, k])[:len(MBX)] for k in (0, 1)], 1); M9 += .20 * MBX + .16 * wet
V9, M9, X9 = V9[:N9], M9[:N9], X9[:N9]; sf.write(P9 + '/build/v.wav', V9, SR); sf.write(P9 + '/build/m.wav', M9, SR); sf.write(P9 + '/build/x.wav', X9, SR)
src = open('mixdown.py').read().replace("\nmain_()\n", "\n").replace("V, _ = sf.read('voice.wav', dtype='float32'); M, _ = sf.read('music.wav', dtype='float32'); X, _ = sf.read('fx.wav', dtype='float32');", "V, M, X = [np.asarray(q, np.float32) for q in VMX];").replace("'stems.npy'", "'/home/claude/p54/build/stems.npy'").replace("'mix.wav'", "'/home/claude/p54/build/mix.wav'").replace("e = int(.6 * SR)", "e = int(.02 * SR)")
assert 'VMX' in src; g_ = dict(VMX=(V9.mean(1), M9, X9), __name__='mixs'); exec(compile(src, 'mixs', 'exec'), g_); g_['main_']()
