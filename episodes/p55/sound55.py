# sound55.py - ONE IS MISSING: every sound, the real orchestra and the mix in one file -> build/mix.wav
import sys, os, json, numpy as np, soundfile as sf
sys.argv = ['x']; os.chdir('/home/claude/p48'); q_ = open('ffx.py').read(); exec(compile(q_[:q_.index('# ================= 1. the roof')], 'ffx', 'exec'))
import re; _s4 = open('/home/claude/p44/sound4.py').read()
for f_ in ('glass', 'grind', 'groan'): exec(compile(re.search(r'^def ' + f_ + r'\(.*?(?=^\S)', _s4, re.S | re.M).group(0), f_, 'exec'), globals())
import importlib.util as iu; sp_ = iu.spec_from_file_location('score', '/home/claude/p48/score.py'); SC = iu.module_from_spec(sp_); sp_.loader.exec_module(SC)
P9 = '/home/claude/p55'; TL9 = json.load(open(P9 + '/build/timeline.json')); CU, DU, LI, END9 = TL9['cuts'], TL9['dur'], TL9['lines'], TL9['end']; VJ = json.load(open(P9 + '/build/voices.json'))['lines']; N9 = int(round(END9 * SR))
w0 = lambda k, i: LI[k] + VJ[k]['words'][i]['start']; le = lambda k: LI[k] + VJ[k]['len']; s = lambda k, q=0.: CU[k] + q; e_ = lambda k, q=0.: CU[k] + DU[k] + q
# ---------- voices
V9 = np.zeros((N9 + SR * 4, 2)); GV = {'01': 1.15, '02': 1.15, '03': 1.2, '04': 1.0, '05': 1.05, '06': 1.15, '07': 1.15, '08': 1.0, '09': 1.05, '10': .95, '11': 1.15, '12a': 1.0, '12b': 1.1, '13': 1.05, '15': 1.1}
for k, t in LI.items():
    x = sf.read(f'{P9}/v/final_{k}.wav', dtype='float64')[0]; x = x if x.ndim == 2 else np.stack([x, x], 1); x = x * GV.get(k, 1.0); stop = {'12b': CU['s18'] + .10, '18': CU['s20'] - .1}.get(k)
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
    y, sr = sf.read('/home/claude/p54/v/take_07_1.wav', dtype='float64'); y = y if y.ndim == 1 else y.mean(1); n = int(d * SR); o = np.zeros(n); t = np.arange(n) / SR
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
import math
def clack(k=0, f=1.0, d=.16, hard=1.0):
    """bone on bone: a few very short dry tones and a click"""
    n = int(d * SR); t = np.arange(n) / SR; r = np.random.default_rng(3000 + k); y = np.zeros(n)
    for m, a, q in ((430, .55, .030), (985, 1.0, .018), (1720, .8, .012), (2650, .55, .008), (4100, .35, .005)): y += a * np.sin(2 * np.pi * m * f * r.uniform(.90, 1.12) * t + r.uniform(0, 6)) * np.exp(-t / (q * r.uniform(.8, 1.3)))
    y += .8 * hard * filt(r.normal(0, 1, n), 1800, 9000, 1) * np.exp(-t / .0028); return y / np.abs(y).max()
def bones(d, dens, seed=0, f=1.0, env=None, wood=.3):
    """many bones: dens per second, env = list of (time, how much)"""
    n = int(d * SR); y = np.zeros((n + SR // 2, 2)); r = np.random.default_rng(4000 + seed); t = 0.0
    while t < d:
        e = float(np.interp(t, *zip(*env))) if env else 1.0; t += r.exponential(1 / max(1, dens * max(.05, e)))
        if t >= d: break
        x = clack(int(r.integers(0, 60)), f * r.uniform(.62, 1.75), .12) * r.uniform(.25, 1) * (.35 + .65 * e); i = int(t * SR); p = r.uniform(-.8, .8); y[i:i + len(x), 0] += x * (1 - p) / 2 * 1.4; y[i:i + len(x), 1] += x * (1 + p) / 2 * 1.4
    return np.tanh(y * .9)
def cracks(k=0, d=.20):
    """a neck that turns too far"""
    y = np.zeros(int((d + .2) * SR)); r = np.random.default_rng(4500 + k)
    for j in range(9): i = int(d * SR * (j / 9) ** 1.4); x = clack(70 + k * 9 + j, r.uniform(.45, 1.1), .10) * r.uniform(.5, 1); y[i:i + len(x)] += x
    return np.tanh(1.6 * y)
def creak(k=0, d=.45, f0=120, f1=210):
    """an old joint turns slowly: little sticks and slips"""
    n = int(d * SR); t = np.arange(n) / SR; f = f0 + (f1 - f0) * (t / d) ** 1.5; ph = np.cumsum(f) / SR; y = np.zeros(n); q = np.nonzero(np.diff(np.floor(ph * .35)))[0]
    for j, i in enumerate(q): x = clack(20 + (j + k) % 12, .75, .05) * (.5 + .5 * math.sin(j * 1.3) ** 2); y[i:i + len(x)] += x[:n - i]
    return y * np.minimum(1, t / .03) * np.minimum(1, (d - t) / .05)
def lid(k=0):
    n = int(.18 * SR); y = np.zeros(n); r = np.random.default_rng(500 + k)
    for j in range(8):
        i = int((.008 + .12 * (j / 8) ** 1.3 + r.uniform(0, .008)) * SR); m = int(.024 * SR); t = np.arange(m) / SR; f = r.uniform(420, 860) * (1 + .02 * k); x = np.sin(2 * np.pi * (f * t + f * 16 * t * t)) * np.exp(-t / .006) * r.uniform(.4, 1) + .6 * filt(r.normal(0, 1, m), 1500, 6000) * np.exp(-t / .004); y[i:i + m] += x[:n - i]
    return y / np.abs(y).max()
def crackle(k=0, d=.5): n = int(d * SR); t = np.arange(n) / SR; r = np.random.default_rng(700 + k); e = np.exp(-t / .045) + .5 * np.exp(-((t - .10) / .03) ** 2) + .35 * np.exp(-((t - .21) / .05) ** 2); x = filt(r.normal(0, 1, n), 900, 9500) * e; return np.tanh(2.2 * x / np.abs(x).max()) * .9
CK = w0('01', 3); CN_ = dict(arms=[1.50, 1.78, 2.00, 2.17], head=2.95, eyes=3.18)
# s0 nine hundred ninety-nine
ev(0, boom(36, 2.4, 3), -6, 0); ev(0, lid(1), -9, .2); ev(.02, lid(4), -10, .3); ev(.0, wind(9.2, 31, 210), -25, 0); ev(.24, whoosh(.95, 2400, 200, .35, .9, 21), -11, 0); ev(.30, bones(.9, 26, 1, .8, [(0, .2), (.5, 1), (.9, .2)]), -17, 0)
[ev(t, clack(i, .9), -21, -.5 + .1 * (i % 4)) for i, t in enumerate(np.concatenate([1.15 + .62 * j + np.arange(4) * .075 for j in range(2)]))]; ev(CK, clack(33, .8, .2), -3.5, .25); ev(CK, knock(1, 0), -6, .25); ev(CK, boom(48, .9, 5), -9, .1)
# s1 the empty place
q = s('s1'); [ev(q + x, clack(40 + i, .62, .18), -6 - 1.5 * i, .3) for i, x in enumerate((.18, .42))]; [ev(q + x, knock(1, 0), -9, .3) for x in (.18, .42)]; ev(q + .60, whoosh(.45, 300, 1300, .5, .7, 22), -17, 0); ev(q + .76, creak(0, .4), -15, -.2); ev(w0('02', 2) - .02, boom(33, 2.0, 40), -6, 0)
# s2 the eyes look at each other
q = s('s2'); ev(q + .04, creak(3, .22, 200, 330), -9, -.35); ev(q + .07, creak(5, .22, 230, 360), -10, .35); ev(q + .54, creak(7, .20, 260, 420), -8, -.3); ev(q + .56, creak(9, .20, 240, 400), -9, .3); [ev(q + .15 + .02 * i, lid(i), -17, (-.3, .3)[i % 2]) for i in range(3)]; ev(LI['03'] + .1, boom(30, 2.4, 41), -7, 0)
# s3 the foot
q = s('s3'); nite(q, s('s5'), -33, 8); [ev(q + .06 + .50 * i, heart(), -9 + i * .9, 0) for i in range(5)]; [ev(q + .30 + .27 * i, clack(50 + i, 1.2, .1), -19 + i, .5 - .08 * i) for i in range(7)]; ev(q + .3, whoosh(2.0, 120, 620, .9, .6, 23), -17, 0)
# s4 tap
q = s('s4'); ev(q + .24, clack(61, 1.35, .12), -9, 0); ev(q + .24, pop(240), -15, 0); ev(q + .33, plink(1), -23, 0)
# s5 zip, clack
q = s('s5'); ev(q + .02, whoosh(.19, 500, 5600, .75, 1., 24), -5, .2); ev(q + .04, cloth(.18, 12), -8, .3); ev(q + .24, boom(42, .9, 55), -8, 0); ev(q + .30, creak(17, .40, 150, 90), -15, -.3); [ev(q + .235 + .012 * i, clack(70 + i, .8 + .1 * i, .18), -4 - i, -.2) for i in range(4)]; ev(q + .24, slam(1, .7), -8, -.2); ev(q + .40, bones(.35, 30, 5, 1.2, [(0, 1), (.35, .1)]), -17, -.2)
# s6 it builds itself (times as in the shot: t / .9)
q = s('s6'); B6 = lambda x: q + x * .9; ev(q, rumble(3.2, 9), -14, 0); ev(B6(.15), bones(3.2 * .9, 95, 7, .95, [(0, .12), (.4, .5), (1.2, .9), (2.4, 1), (2.75, 1), (2.88, .25)]), -9, 0); [ev(B6(.62 + .055 * i), clack(80 + i, .62 + .035 * i, .14), -9, .1 * (-1) ** i) for i in range(12)]; [ev(B6(1.12 + .028 * i), clack(95 + i, 1.0 + .02 * i, .10), -12, .4 * (-1) ** i) for i in range(18)]
[(ev(B6(t), slam(i % 2, 1.), -6, (-.6, .6)[i % 2]), ev(B6(t), clack(120 + i, .45, .25), -5, (-.6, .6)[i % 2]), ev(B6(t), boom(44 - 3 * i, 1.0, 60 + i), -8, 0)) for i, t in enumerate(CN_['arms'])]; [ev(B6(2.10 + .085 * i), cracks(i, .07), -13, .5 * (-1) ** i) for i in range(7)]; ev(B6(2.35), whoosh(.52, 200, 3800, .92, 1., 25), -8, 0)
t = B6(2.95); ev(t, clack(130, .38, .3), -2, 0); ev(t, slam(0, 1.), -4, 0); ev(t, boom(32, 2.6, 66), -3.5, 0); ev(t + .03, crackle(1), -7, .4); ev(t + .06, rumble(2.0, 21), -8, .2); ev(t + .27, crackle(2, .35), -13, .5); ev(B6(3.10), bones(.45, 60, 9, 1.5, [(0, 1), (.45, .1)]), -13, 0); [ev(B6(3.18) + .05 * i, lid(5 + i), -9, (-.3, .3)[i % 2]) for i in range(4)]; ev(B6(3.62), roar(.60, 3, 1.25), -8, 0)
# s7 upside down
q = s('s7'); ev(q, whoosh(.5, 1800, 160, .3, .9, 26), -9, 0); ev(q + .10, bones(.5, 24, 11, .8, [(0, 1), (.5, .2)]), -16, 0); ev(q, wind(6.8, 33, 240), -23, 0); [(ev(q + x, cracks(20 + i, .11), -4 - i * .4, 0), ev(q + x, boom(52 - 4 * i, .7, 70 + i), -10, 0)) for i, x in enumerate((.60, .84, 1.08))]; ev(q + 1.22, giant_breath(.5, True, 5), -16, 0)
# s8 tap, tap, tap
q = s('s8'); [ev(q + .06 + .115 * (i + .5), clack(140 + i, 1.0 + .06 * i, .12), -8, .15 * (-1) ** i) for i in range(7)]
# s9 we only need one
q = s('s9'); nite(q, e_('s9'), -38, 9); ev(LI['06'] + .02, creak(12, .16, 180, 300), -13, -.2); ev(LI['07'] - .06, cracks(31, .10), -9, .1); ev(w0('06', 4) - .02, boom(34, 1.6, 71), -9, 0); o0 = LI['07'] + VJ['07']['len'] + .02; ev(w0('07', 3), boom(30, 2.2, 72), -5, 0); ev(o0 - .02, cracks(33, .5), -7, 0); ev(o0, bones(.9, 48, 13, 1.1, [(0, .2), (.9, 1)]), -10, 0); ev(o0, whoosh(.90, 180, 3600, .95, 1., 27), -6, 0); ev(o0 + .06, roar(.86, 5, 1.0), -4.5, 0, stop=e_('s9')); ev(o0 + .30, boom(30, 1.2, 73), -6, 0, stop=e_('s9')); ev(o0 + .34, giant_breath(.52, True, 7), -8, 0, stop=e_('s9')); ev(o0, creak(15, .8, 90, 260), -9, 0)
# s10, s11
q = s('s10'); ev(q + .02, plink(0), -25, .1); ev(q + 1.0, clack(150, 1.3, .1), -27, -.4); q = s('s11'); ev(q + .06, creak(21, .20, 230, 360), -8, -.35); ev(q + .08, creak(23, .20, 210, 340), -9, .35); ev(q + .62, creak(25, .16, 280, 430), -9, -.3); ev(q + .64, creak(27, .16, 260, 410), -10, .3)
# s12 mom is coming
q = s('s12'); [(ev(q + x, slam(1, 1.), -6.5, -.6), ev(q + x, boom(46, .8, 80 + i), -7, -.4), ev(q + x + .02, bones(.22, 40, 30 + i, 1.1, [(0, 1), (.22, .1)]), -17, 0)) for i, x in enumerate((.04, .36, .68))]; ev(q + .10, cracks(40, .06), -5, -.2); [ev(q + .10 + .006 * i, clack(160 + i, 1.1, .1), -11, .6 * (-1) ** i) for i in range(12)]; ev(LI['11'] - .16, cracks(44, .08), -9, 0)
# s13 everything falls
q = s('s13'); ev(q + .03, bones(1.35, 150, 40, .85, [(0, .35), (.25, .7), (.45, 1), (.75, .9), (1.0, .35), (1.35, .06)]), -3.5, 0); ev(q + .52, slam(0, 1.), -6, .2); ev(q + .60, boom(38, 1.4, 90), -5, 0); [ev(q + .40 + .07 * i, clack(180 + i, .42, .22), -7 - i, .3 * (-1) ** i) for i in range(6)]; [ev(q + 1.10 + .30 * (1 - .82 ** i) / .18 * .20, clack(200 + i, 1.25, .1), -13 - 1.2 * i, -.4) for i in range(8)]
# s14 the door, s15 silence
q = s('s14'); ev(q + .08, squeak(.16) * .5, -20, -.5); ev(q + .24, slam(1, 1.), -5, -.5); [ev(q + .40 + .15 * i, step(i, 1.), -10, -.5) for i in range(2)]; ev(q + 1.02, clack(210, 1.5, .1), -13, .3); ev(q + 1.10, clack(211, 1.7, .1), -19, .3); q = s('s15'); ev(q, wind(1.5, 36, 300), -30, 0); [ev(q + .06 + .30 * i, chirp(3), -31, .6) for i in range(4)]; ev(q + .50, creak(31, .12, 300, 460), -12, .3); ev(q + .52, lid(3), -13, .3); ev(q + 1.0, pop(900), -15, .3)
# s16, s17
q = s('s17'); [ev(w0('12b', i) - .01, boom(50 - 4 * i, .9, 95 + i), -8, 0) for i in range(4) if i != 2]; ev(q, whoosh(.25, 500, 3200, .6, 1., 28), -13, 0); ev(q + .1, bones(1.4, 12, 50, 1.3, [(0, 1), (1.4, .3)]), -21, 0)
# s18 ooh, pretty
q = s('s18'); ev(q + .24, clack(220, 1.1, .1), -13, .3); ev(q + .25, whoosh(.3, 500, 1700, .5, .7, 29), -20, .3); shim(q + .55, q + 1.25, -25, 8, 4); ev(q + 1.30, whoosh(.34, 700, 2600, .6, .8, 30), -17, .2); ev(q + 1.69, pop(620), -7, .1); ev(q + 1.70, clack(221, 1.4, .1), -11, .1); ev(q + 1.72, slide_(880, 440, .26), -17, 0); ev(q + 1.72, plink(3), -20, 0)
# s19 good night
q = s('s19'); e9 = LI['18'] + VJ['18']['len']; ev(e9 - .12, squeak(.30) * .35, -23, -.5); ev(e9 + .22, slam(1, 1.), -5, -.5); ev(e9 + .24, bones(.4, 26, 55, 1.2, [(0, 1), (.4, .1)]), -16, .1)
# s20 just ask her
q = s('s20'); nite(q, END9, -34, 11); ev(q + .08, creak(41, .3, 120, 190), -17, .4); ev(LI['15'] - .28, creak(43, .16, 240, 380), -9, .4); ev(e_('s20', -.42), whoosh(.44, 1600, 130, .75, 1., 31), -9, 0); ev(e_('s20', -.40), cloth(.3, 22), -13, 0); X9 = b
# ---------- music: xylophones and bones, low strings, brass when it stands up
def count_(c):
    c.n('cb_sus', 0, 26, 3.0, .85, att=.02); c.n('vc_trem', 0, (38, 39), 3.0, .45, att=.05); c.n('vln_trem', .3, (86, 87), 2.6, .32, att=1.0); [c.n('xylo', w0('01', i), m_, .10, .55) for i, m_ in enumerate((62, 63, 68, 69))]; [c.n('piano', w0('01', i), m_ - 24, .8, .6) for i, m_ in enumerate((62, 63, 68, 69))]; a = CU['s1']; c.n('cb_sus', a, 25, 2.8, .85, att=.1); c.n('vln_sus', a + .5, (92, 93), 2.2, .20, att=.8)
    [c.n('piano', w0('02', i), (37 - i, 38 - i), 1.0, .7) for i in range(3)]; a = CU['s2']; c.n('vc_trem', a, (40, 41, 46), 2.5, .5, att=.3); c.n('vln_trem', a + .55, (87, 88, 93), 2.0, .55, att=.5); c.n('hrn_sus', LI['03'], (44, 50), 1.6, .6, att=.2); c.n('tbn_sus', w0('03', 1), (33, 38), 1.3, .7, att=.1); [c.n('xylo', a + .06 + .07 * i, m_, .06, .4) for i, m_ in enumerate((80, 81))]; [c.n('xylo', a + .55 + .07 * i, m_, .06, .45) for i, m_ in enumerate((84, 85))]
def foot_(c): a, z = CU['s3'], CU['s4']; c.n('vc_trem', a, (41, 42), z - a, .5, att=.2); c.n('vln_trem', a, (82, 83, 88), z - a, .50, att=1.2); c.n('cb_sus', a, 28, z - a, .7, att=.2); [c.n('vln_pizz', a + .10 + .125 * i, 62 + (i * 7) % 12 + i // 2, .08, .30 + .015 * i) for i in range(18)]; c.n('bsn_stac', LI['05'] + .02, 43, .16, .7); c.n('bsn_stac', LI['05'] + .48, 36, .3, .8)
def build_(c):
    a = CU['s6']; q = lambda x: a + x * .9; t1 = q(2.95); n = int((t1 - q(.55)) / .1125); M_ = (50, 51, 57, 56, 50, 53, 58, 57)
    for i in range(n): t = q(.55) + .1125 * i; u = i / n; c.n('xylo', t, M_[i % 8] + 12 + 12 * (i // 8 % 2), .08, .40 + .5 * u); (c.n('vc_sus', t, M_[i % 8] - 12, .09, .4 + .45 * u, att=.01), c.n('vln_stac' if False else 'vln_pizz', t, M_[i % 8] + 24, .08, .3 + .5 * u)); (c.war(t, .25 + .6 * u, i) if i % 2 == 0 else None)
    c.n('cb_sus', a + .1, 26, t1 - a - .1, .85, att=.5); c.n('vln_trem', q(1.2), (74, 75, 81), t1 - q(1.2), .7, att=1.0); [(c.n('tbn_stac', q(t), (38, 44, 45) if i % 2 else (37, 43, 44), .22, .95), c.n('hrn_stac', q(t), (50, 56, 57), .2, .9), c.drum('timp', q(t), -6, midi=38 + i, vel=.95)) for i, t in enumerate(CN_['arms'])]; [c.n('tpt_stac', q(2.35 + .12 * i), (62 + i, 68 + i), .10, .6 + .08 * i) for i in range(5)]; c.swell(t1, .9, -5)
    SC.tutti(c, t1, 26, .9, 1., 5); c.n('tbn_sus', t1, (38, 44, 50), 1.0, 1., att=.02); c.n('hrn_sus', t1, (50, 56, 62), 1.0, 1., att=.02); c.n('tpt_sus', t1, (74, 80), .9, .95, att=.02); c.n('vln_trem', t1, (86, 87, 92), 1.1, .95, att=.02); [c.war(t1 + .13 * i, .95 - .05 * i, i) for i in range(7)]
def face_(c):
    a = CU['s7']; c.n('cb_sus', a, 25, CU['s10'] - a, .85, att=.1); [(c.n('vln_trem', a + x, (80 + 2 * i, 81 + 2 * i, 86 + 2 * i), .22, .8, att=.01), c.n('piano', a + x, (30 - i, 31 - i), .6, .9), c.n('xylo', a + x, 70 + 5 * i, .08, .7)) for i, x in enumerate((.60, .84, 1.08))]; [c.n('xylo', CU['s8'] + .06 + .115 * (i + .5), m_, .08, .85) for i, m_ in enumerate((62, 65, 68, 71, 74, 77, 80))]; [c.n('vln_pizz', CU['s8'] + .06 + .115 * (i + .5), m_, .08, .5) for i, m_ in enumerate((74, 77, 80, 83, 86, 89, 92))]
    a = CU['s9']; o = LI['07'] + VJ['07']['len'] + .02; c.n('vln_sus', a, (90, 91), o - a, .18, att=1.2); c.n('vc_trem', a, (37, 38), o - a, .4, att=.6); c.n('piano', w0('06', 4), (26, 38), 1.2, .8); c.n('piano', w0('07', 3), (25, 31, 37), 1.4, .95); c.n('tbn_sus', w0('07', 3), (31, 37), .9, .7, att=.15); [c.n('vln_trem', o + .11 * i, (70 + 3 * i, 71 + 3 * i, 76 + 3 * i), .14, .5 + .06 * i, att=.02) for i in range(8)]; c.n('hrn_sus', o, (49, 50, 55), .88, .8, att=.6); c.n('tpt_sus', o + .2, (67, 68), .68, .8, att=.5); [c.war(o + .10 * i, .4 + .07 * i, i) for i in range(8)]
def small_(c): t = w0('08', 1); [c.n('vln_pizz', t + .02 + .19 * i, m_, .1, .35) for i, m_ in enumerate((72, 71, 72, 68, 67))]; c.n('cl_stac', e_('s10', -.12), 60, .1, .4)
def no_(c): a = CU['s11']; [c.n('xylo', a + x, m_, .06, .45) for x, m_ in ((.07, 77), (.14, 78), (.63, 82), (.70, 83))]; c.n('piano', LI['09'], (24, 25, 36), 1.0, .95); c.n('tbn_stac', LI['09'], (36, 42), .3, .8); c.n('cb_sus', LI['09'], 24, .8, .8, att=.02)
def panic(c):
    a, z = CU['s12'], CU['s13']; [(c.n('tuba_sus', a + x, 31 + i, .2, .95, att=.01), c.drum('timp', a + x, -5, midi=36 + i, vel=1.)) for i, x in enumerate((.04, .36, .68))]; n = int((z - a - .8) / .085); [c.n('xylo', a + .80 + .085 * i, (74, 80, 77, 83)[i % 4] + i // 4, .06, .5 + .02 * i) for i in range(n)]; c.n('vln_trem', a + .8, (86, 87, 92), z - a - .8, .55, att=.7); c.n('tpt_stac', LI['11'], (75, 81, 82), .25, .95); t = z + .02; SC.gliss(c, t, (88, 86, 83, 80, 77, 74, 71, 68, 65, 62, 59, 56, 53, 50), .042, .7, .4); [c.n('xylo', t + .055 * i, 92 - 4 * i + (i * 5) % 3, .06, .75) for i in range(14)]; c.n('tuba_sus', z + .60, 29, .5, .9, att=.01); c.n('bsn_stac', z + 1.22, 41, .1, .5)
def mom_(c): a = CU['s14']; [c.n('tuba_sus', a + .40 + .15 * i, (31, 36)[i], .12, .9, att=.01) for i in range(2)]; c.n('bsn_stac', a + .40, 43, .12, .8); a = CU['s15']; c.n('vln_pizz', a + .55, 79, .1, .4); c.n('vln_pizz', a + 1.0, 72, .1, .45); a = CU['s16']; [c.n('vc_sus' if False else 'bsn_stac', a + .10 + .32 * i, m_, .14, .55 + .05 * i) for i, m_ in enumerate((38, 39, 40, 41, 42, 43))]; c.n('vln_trem', a + .6, (69, 70, 75), CU['s17'] - a - .6, .4, att=1.0); c.swell(CU['s17'] + .02, .7, -8)
def shout_(c): [(SC.tutti(c, w0('12b', i), (31, 32, 32, 36)[i], .3, 1., 3) if i != 2 else None, c.n('tpt_stac', w0('12b', i), ((67, 71, 74), (68, 72, 75), (69, 73, 76), (71, 74, 79))[i], .2, .95), c.n('tbn_stac', w0('12b', i), ((43, 47), (44, 48), (45, 49), (43, 50))[i], .25, 1.)) for i in range(4)]
def pretty(c): a = CU['s18']; SC.gliss(c, a + .50, (72, 74, 76, 77, 79, 81, 83, 84, 86, 88, 91), .045, .5, 1.4); c.n('vln_sus', a + .62, (72, 76, 79), 1.0, .32, att=.3); [c.n('glock', a + .80 + .16 * i, m_, .9, .4) for i, m_ in enumerate((84, 88, 91, 96))]; c.n('fl_sus', a + .8, 88, .7, .35, att=.1); [c.n('bsn_stac', a + 1.74 + .16 * i, m_, .12, .6) for i, m_ in enumerate((50, 48, 43))]
def night(c): a = CU['s19']; [c.n('glock', a + .08 + .19 * i, m_, 1.0, .42) for i, m_ in enumerate((88, 88, 91, 88, 88, 91))]; c.n('vla_sus', a, (64, 67), 1.2, .24, att=.2); c.n('vc_sus', a, 48, 1.2, .28, att=.2); c.n('harp', a + .1, (60, 64, 67), 1.4, .4)
def ask_(c): a, z = CU['s20'], END9; L_ = [(LI['13'] - .02, 38), (LI['14'] - .05, 45), (LI['15'] - .05, 44), (LI['16'] + .30, 38)]; [c.n('bsn_stac', t, m_, .16, .6) for t, m_ in L_]; [c.n('vln_pizz', a + .15 + .24 * i, (62, 65, 69, 68)[i % 4], .09, .26) for i in range(int((z - a - .7) / .24))]; [c.n('xylo', LI['15'] + x, m_, .06, .45) for x, m_ in ((-.24, 76), (-.18, 80))]; c.n('vln_pizz', LI['16'] + .36, (57, 62), .1, .5); c.n('vln_pizz', LI['16'] + .50, (50, 57), .1, .55); c.n('cb_sus', z - .42, 26, .42, .8, att=.3); c.n('vln_trem', z - .40, (86, 87), .40, .4, att=.3)
Q9 = [('A', count_, 0, CU['s3'] - .04, .05, -17.0, []), ('B', foot_, CU['s3'], CU['s5'] + .05, .05, -21, []), ('C', build_, CU['s6'] + .02, CU['s7'] + .05, .15, -12.5, []), ('D', face_, CU['s7'] + .02, CU['s10'] + .02, .0, -16.0, []), ('E', small_, CU['s10'] + .3, CU['s11'], .0, -25, []), ('F', no_, CU['s11'] + .02, CU['s12'] - .02, .05, -18.5, []), ('G', panic, CU['s12'], CU['s14'] - .05, .10, -14.5, []), ('H', mom_, CU['s14'] + .3, CU['s17'], .0, -20, []), ('I', shout_, CU['s17'], CU['s18'] + .1, .10, -14.0, []), ('J', pretty, CU['s18'] + .4, CU['s19'] + .02, .15, -19, []), ('K', night, CU['s19'] + .02, CU['s20'] - .3, .10, -21, []), ('L', ask_, CU['s20'] + .05, END9, .0, -20.5, [])]
M9 = np.zeros((N9 + SR * 4, 2))
for i, (n_, f_, a, z_, ring, lv, stops) in enumerate(Q9):
    c = SC.Cue(a, z_, 20 + i, ring); f_(c); y, a0 = c.done(lv, stops=stops, verb=.24, secs=1.8, drums=3 if n_ in 'CDGI' else 0); i0 = int(round(a0 * SR)); j = max(0, -i0); i0 = max(0, i0); n = min(len(y) - j, len(M9) - i0); f = min(n, int(.02 * SR)); y = y[j:j + n].copy(); y[-f:] *= np.linspace(1, 0, f)[:, None]; M9[i0:i0 + n] += y; print(n_, round(a, 2), 'peak', round(float(np.abs(y).max()), 2), flush=True)
import scipy.signal as sg_
MBX = np.zeros((N9 + SR * 4, 2)); ir = np.random.default_rng(5).normal(0, 1, (int(1.4 * SR), 2)) * np.exp(-np.arange(int(1.4 * SR)) / SR / .32)[:, None]; ir = filt(ir, 300, 6000, 1); ir /= np.sqrt((ir ** 2).sum(0)).max(); wet = np.stack([sg_.fftconvolve(MBX[:, k], ir[:, k])[:len(MBX)] for k in (0, 1)], 1); M9 += .20 * MBX + .16 * wet
V9, M9, X9 = V9[:N9], M9[:N9], X9[:N9]; sf.write(P9 + '/build/v.wav', V9, SR); sf.write(P9 + '/build/m.wav', M9, SR); sf.write(P9 + '/build/x.wav', X9, SR)
src = open('mixdown.py').read().replace("\nmain_()\n", "\n").replace("V, _ = sf.read('voice.wav', dtype='float32'); M, _ = sf.read('music.wav', dtype='float32'); X, _ = sf.read('fx.wav', dtype='float32');", "V, M, X = [np.asarray(q, np.float32) for q in VMX];").replace("'stems.npy'", "'/home/claude/p55/build/stems.npy'").replace("'mix.wav'", "'/home/claude/p55/build/mix.wav'").replace("e = int(.6 * SR)", "e = int(.02 * SR)")
assert 'VMX' in src; g_ = dict(VMX=(V9.mean(1), M9, X9), __name__='mixs'); exec(compile(src, 'mixs', 'exec'), g_); g_['main_']()
