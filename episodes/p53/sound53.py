# sound53.py - WHEN MOM MEETS THE BIGGEST MONSTER: every sound, the real orchestra and the mix in one file -> build/mix.wav
import sys, os, json, numpy as np, soundfile as sf
sys.argv = ['x']; os.chdir('/home/claude/p48'); q_ = open('ffx.py').read(); exec(compile(q_[:q_.index('# ================= 1. the roof')], 'ffx', 'exec'))
import re; _s4 = open('/home/claude/p44/sound4.py').read()
for f_ in ('glass', 'grind', 'groan'): exec(compile(re.search(r'^def ' + f_ + r'\(.*?(?=^\S)', _s4, re.S | re.M).group(0), f_, 'exec'), globals())
import importlib.util as iu; sp_ = iu.spec_from_file_location('score', '/home/claude/p48/score.py'); SC = iu.module_from_spec(sp_); sp_.loader.exec_module(SC)
P9 = '/home/claude/p53'; TL9 = json.load(open(P9 + '/build/timeline.json')); CU, DU, LI, END9 = TL9['cuts'], TL9['dur'], TL9['lines'], TL9['end']; VJ = json.load(open(P9 + '/build/voices.json'))['lines']; N9 = int(round(END9 * SR))
w0 = lambda k, i: LI[k] + VJ[k]['words'][i]['start']; le = lambda k: LI[k] + VJ[k]['len']; s = lambda k, q=0.: CU[k] + q; e_ = lambda k, q=0.: CU[k] + DU[k] + q
# ---------- voices
V9 = np.zeros((N9 + SR * 4, 2)); GV = {'10': 1.2, '03': .36, '12': 1.0, '16': .80}
for k, t in LI.items():
    x = sf.read(f'{P9}/v/final_{k}.wav', dtype='float64')[0]; x = x if x.ndim == 2 else np.stack([x, x], 1); x = x * GV.get(k, 1.0); stop = {'03': CU['s4'] + .04, '12': LI['13'] + .10, '13': LI['14'] + .05, '16': LI['17'] + .25}.get(k)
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
    y, sr = sf.read(f'{P9}/v/take_03_{1 + k % 2}.wav', dtype='float64'); y = y if y.ndim == 1 else y.mean(1); n = int(d * SR); o = np.zeros(n); t = np.arange(n) / SR
    for sp, g, at in ((.150 * deep, 1.0, .55), (.205 * deep, .75, .80), (.31 * deep, .38, .50)): q = soxr.resample(y[int(at * sr):int((at + d * sp * 1.15) * sr)], sr * sp, SR); q = np.resize(q, n); o += g * q / (np.abs(q).max() + 1e-9)
    env = np.minimum(1, t / .05) * np.minimum(1, (d - t) / (.32 * d)) ** .8 * (1 + .25 * np.sin(2 * np.pi * 1.1 * t)); fl = 1 - .38 * (.5 + .5 * np.sin(2 * np.pi * 27 * t + 3 * np.sin(2 * np.pi * 2.3 * t))); br = noise_(d, 260, 3200, 77 + k)[:n, 0]; br /= np.abs(br).max(); o = np.tanh(2.6 * (o * .62 * fl + .20 * br * fl)) * env; o = filt(o, 55, 6500, 1); return np.stack([o, np.roll(o, int(.007 * SR))], 1) / np.abs(o).max()
def horn2(k=0): n = int(.22 * SR); t = np.arange(n) / SR; y = sum(np.tanh(2 * np.sin(2 * np.pi * f * t)) for f in (415, 523)); return filt(y, 300, 4200, 1) * np.minimum(1, t / .01) * np.minimum(1, (.22 - t) / .02) / 2
def squeak(d=.30): n = int(d * SR); t = np.arange(n) / SR; f = 620 + 900 * (t / d) ** 1.6 + 60 * np.sin(2 * np.pi * 21 * t); ph = 2 * np.pi * np.cumsum(f) / SR; return (np.sin(ph) + .5 * np.sin(2 * ph) + .3 * np.sin(3 * ph)) * np.minimum(1, t / .03) * np.minimum(1, (d - t) / .04) * (.75 + .25 * np.sin(2 * np.pi * 34 * t))
def rumble(d, k=0): x = noise_(d, 28, 170, 400 + k); u = np.linspace(0, 1, len(x)); return x / np.abs(x).max() * (np.minimum(1, u / .25) * np.minimum(1, (1 - u) / .2))[:, None]
def slurp(d=.34): x = noise_(d, 700, 4800, 510); n = len(x); t = np.arange(n) / SR; return x / np.abs(x).max() * (.55 + .45 * np.sin(2 * np.pi * 31 * t))[:, None] * (np.minimum(1, t / .05) * np.minimum(1, (d - t) / .06))[:, None]
# s0
ev(0, roar(2.05, 0), -3.5, 0); ev(0, boom(40, 1.8, 3), -5, 0); ev(0, groan(1, .30, 1.8), -12, -.2); ev(0, rumble(2.0, 1), -9, 0); ev(.05, whoosh(1.9, 260, 3400, .35, 1., 51), -11, 0); [ev(.12 + .24 * i, step(i, 1.), -16, -.5 + .33 * (i % 4)) for i in range(7)]; [ev(.30 + .62 * i, horn2(i), -23, (-.6, .6, -.3)[i]) for i in range(3)]; [ev(.25 + .09 * i, chirp(i), -27, .6 - .1 * i) for i in range(12)]; ev(1.55, cloth(.5, 3), -16, .3)
# s1
q = s('s1'); ev(q - .05, far(roar(.9, 0), .8), -15, 0); ev(q, rumble(1.1, 2), -11, 0); [ev(q + .05 + .10 * i, clink(), -22 - i, -.5 + .2 * i) for i in range(6)]; ev(q + .05, knock(1, 0), -14, .5); ev(q + .30, pop(520), -20, .2); ev(LI['02'] - .30, whoosh(.24, 260, 1500, .6, .9, 52), -14, -.4); ev(LI['02'] - .20, spring(1), -15, -.4); ev(e_('s1', -.34), groan(2, .22, .9), -13, 0)
# s2
q = s('s2'); ev(q + .02, grind(.34, 5, 1.0), -9, 0); ev(q + .06, slam(0, .8), -8, 0); ev(q + .30, grind(.8, 7, .8), -8, .1); ev(q + .32, groan(0, .26, 1.0), -9, 0); ev(q + 1.00, whoosh(.55, 160, 3600, .7, 1., 53), -4, 0); ev(q + 1.02, boom(38, 1.5, 9), -6, 0); ev(q + 1.05, slam(2, 1.), -7, .3); ev(q + 1.25, wind(1.0, 9, 420), -15, 0); ev(q + 1.45, giant_breath(.62, False, 4), -5, 0)
# s3
q = s('s3'); ev(q - .02, roar(1.58, 0, 1.14), -1.5, 0); ev(q, boom(44, 1.4, 12), -5, 0); ev(q, whoosh(1.4, 300, 5200, .3, 1., 54), -8, 0); ev(q, rumble(1.5, 3), -11, 0); [ev(q + .1 + .17 * i, cloth(.2, 30 + i), -13, -.6 + .2 * i) for i in range(7)]
# s4
q = s('s4'); ev(q + .10, slam(1, 1.), -1, -.4); ev(q + .11, boom(46, 1.0, 14), -6, -.3); ev(q + .72, relay(3), -17, .4); ev(q + .84, clink(), -19, .4)
# s5
q = s('s5'); ev(q, wind(2.8, 11, 300), -28, 0); ev(q + .06, whoosh(1.6, 180, 1500, .6, .7, 55), -16, 0); [ev(w0('05', i), knock(1, 0), -13, 0) for i in (3, 5)]
# s6
q = s('s6'); ev(q + .12, slide_(520, 240, .52), -19, 0); ev(q + .22, cloth(.4, 41), -20, -.4); ev(q + .34, cloth(.4, 42), -20, .4); [ev(q + .9 + .13 * i, chirp(20 + i), -27, .3) for i in range(4)]
# s7
q = w0('07', 5); ev(q - .16, whoosh(.28, 300, 2400, .5, .9, 56), -13, 0)
# s8
q = s('s8'); ev(q, whoosh(.36, 1800, 240, .5, .9, 57), -9, 0); ev(q + .34, slam(0, .9), -4, 0); ev(q + .34, boom(50, .7, 21), -8, 0); ev(q + .56, pop(210), -3, -.2); ev(q + .56, relay(1), -6, -.2); ev(q + .66, clink(), -18, .2)
q = s('s8b'); ev(q + .02, slide_(900, 420, .32), -21, -.2); ev(q + .36, spring(2), -9, -.2); ev(q + .37, step(2, 1.), -9, -.2); ev(q + .52, horn2(1), -13, -.2); ev(q + .66, horn2(2) * .7, -16, -.2)
q = s('s8c'); ev(q + .26, squeak(.30), -13, .4); ev(q + .57, bell_(1.2), -15, .4); ev(q + .57, pop(900), -11, .4)
# s9
q = s('s9'); ev(q + .02, slurp(.32), -11, -.1); ev(LI['09'] + VJ['09']['len'] + .06, giant_breath(.5, True, 9), -13, .2)
# s10
q = s('s10'); nite(q, s('s11', .1), -34, 5)
# s11
q = s('s11'); ev(q, rumble(1.5, 5), -5, 0); ev(q + .05, grind(1.0, 9, .5), -9, 0); ev(q + .1, groan(3, .18, 1.2), -9, 0); ev(q + .3, whoosh(.8, 90, 1200, .8, 1., 58), -8, 0); [ev(q + .15 + .12 * i, chirp(30 + i), -26, -.4 + .1 * i) for i in range(6)]; ev(LI['12'] - .02, boom(36, 2.0, 22), -4, 0); ev(LI['12'], whoosh(1.0, 300, 4200, .3, .9, 59), -11, 0)
# s12
[ev(w0('14', i) - .01, boom(48, .8, 30 + i), -12, 0) for i in (0, 3, 6)]; ev(s('s12'), wind(2.0, 13, 380), -24, 0)
# s13
ev(LI['15'] - .06, whoosh(.2, 500, 3600, .5, .9, 60), -13, 0); ev(LI['15'] + .10, clink(), -13, .3); shim(LI['15'] + .1, LI['15'] + .9, -24, 9, 3)
# s14
q = s('s14'); ev(q + .02, squeak(.34) * .8, -17, .3); [ev(q + .06 + .35 * i, step(3 + i, 1.), -10, .3) for i in range(4)]; ev(q, rumble(1.6, 7), -14, .3); shim(LI['17'] + .9, END9 - .1, -23, 9, 5); X9 = b
# ---------- music
def kaiju(c):
    c.n('tuba_sus', 0, 26, .9, 1., att=.02); SC.tutti(c, 0, 38, .5, 1., 4); [c.n('tbn_sus', t_, m_, .34, 1., att=.02) for t_, m_ in ((0, (38, 45, 50)), (.42, (39, 46, 51)), (.84, (38, 45, 50)), (1.26, (41, 48, 53)))]; [c.n('hrn_sus', t_, m_, .36, .95, att=.02) for t_, m_ in ((.42, (58, 63)), (.84, (57, 62)), (1.26, (60, 65)))]; c.n('vln_trem', 0, (74, 75, 81, 82), 1.9, .85, att=.02); [c.war(t_, .95 if i % 2 == 0 else .6, i) for i, t_ in enumerate(np.arange(0, 1.7, .21))]
def inbed(c):
    a = CU['s1']; c.n('vc_trem', a, (38, 39), 1.2, .5, att=.02); [c.n('vln_pizz', a + .36 + .20 * i, m_, .14, .45) for i, m_ in enumerate((62, 65, 61, 64, 60, 63, 59, 62))]; [c.n('bsn_stac', a + .36 + .40 * i, m_, .14, .6) for i, m_ in enumerate((38, 37, 36, 35))]; c.n('vln_trem', LI['02'] + 1.0, (80, 81), .6, .4, att=.2)
def roof(c):
    a = CU['s2']; z_ = CU['s3']; c.n('cb_sus', a, 33, 1.0, .8, att=.05); c.n('vc_trem', a, (39, 40, 45), 1.0, .7, att=.05); [c.n('vln_trem', a + .28 * i, (68 + 3 * i, 69 + 3 * i), .32, .45 + .06 * i, att=.03) for i in range(4)]; t = a + 1.05; SC.tutti(c, t, 33, .45, 1., 3); c.n('hrn_sus', t, (57, 64, 69), .95, .95, att=.05); c.n('tpt_sus', t + .45, (69, 76), .55, .85, att=.08); c.n('tbn_sus', t, (45, 52), .95, .9, att=.05); [c.war(a + .30 + .175 * i, .35 + .05 * i, i) for i in range(10)]; c.swell(z_, .8, -5)
def mouth(c):
    a = CU['s3']; SC.tutti(c, a, 31, .5, 1., 4); [c.n('tbn_sus', a + .38 * i, (43 + i, 50 + i, 55 + i), .34, 1., att=.02) for i in range(4)]; c.n('tuba_sus', a, 31, 1.4, 1., att=.02); c.n('vln_trem', a, (86, 87, 92, 93), 1.5, .95, att=.01); c.n('tpt_sus', a + .38, (67, 68), 1.05, .9, att=.03); [c.war(a + .19 * i, .9 if i % 2 == 0 else .6, i) for i in range(8)]
def silence(c): c.n('vln_pizz', LI['04'] + VJ['04']['len'] + .03, (50, 56), .2, .7)
def strict(c, a=None, z_=None, hits=None, lo=38, g=0):
    a = CU['s5'] if a is None else a; z_ = CU['s6'] if z_ is None else z_; st = .236
    for i, t in enumerate(np.arange(a, z_ - .12, st)): c.n('bsn_stac', t, (lo, lo + 7)[i % 2], .13, .72); c.n('vc_sus', t, (lo, lo + 7)[i % 2], .12, .6, att=.01); c.war(t, .55 if i % 2 == 0 else .28, i); (c.n('tuba_sus', t, lo - 12 + (0, 7)[i % 2], .14, .55 + g, att=.01) if g else None)
    for i, t in enumerate(hits if hits is not None else [w0('05', i) for i in (3, 5, 7)]): c.n('tbn_sus', t, (lo + 8 + i, lo + 15 + i, lo + 20 + i), .20, .72, att=.02); c.n('vln_pizz', t, (lo + 32 + i, lo + 39 + i), .2, .8)
def sorry(c): a = CU['s6'] + .18; [c.n('vln_sus', a + .42 * i, m_, .46, .50, att=.08) for i, m_ in enumerate((81, 79, 77, 76))]; [c.n('harp', a + .42 * i, m_, .8, .42) for i, m_ in enumerate(((57, 62), (55, 60), (53, 58), (52, 57)))]; c.n('vc_sus', a, 50, 1.6, .34, att=.2)
def mess(c): strict(c, CU['s7'], CU['s8'] - .04, [w0('07', i) for i in (2, 4, 6)], 40)
CAN = [(0, 2, 72), (2, .5, 74), (2.5, .5, 77), (3, .5, 76), (3.5, .5, 74), (4, 1, 79), (5, 1, 79), (6, .5, 79), (6.5, .5, 81), (7, .5, 76), (7.5, .5, 77), (8, 1, 74), (9, 1, 74), (10, .5, 74), (10.5, .5, 77), (11, .5, 76), (11.5, .5, 74), (12, .5, 72), (12.5, .5, 84), (13, .5, 83), (13.5, .5, 81), (14, .5, 79), (14.5, .5, 77), (15, .5, 76), (15.5, .5, 74), (16, 1.2, 72)]        # Offenbach 1858
def clean(c):
    a = CU['s8']; e = (CU['s9'] - a - .10) / 17.2; ch = ((36, (64, 67)), (43, (65, 71)), (36, (64, 67)), (36, (64, 67)), (43, (65, 71)), (43, (65, 71)), (36, (64, 67)), (43, (65, 71)))
    for p, d_, m_ in CAN: t = a + p * e; c.n('xylo', t, m_ + 12, .1, .62); c.n('vln_pizz', t, m_, .12, .70); c.n('tpt_stac', t, m_, .10, .42); (c.n('glock', t, m_ + 12, .3, .26) if p >= 12 else None)
    for i, (lo, up) in enumerate(ch): t = a + 2 * i * e; c.n('bsn_stac', t, lo, .11, .75); c.n('tuba_sus', t, lo, .10, .6, att=.01); c.n('hrn_stac', t + e, up, .10, .55); c.war(t, .5, i); c.war(t + e, .25, i + 1)
    SC.tutti(c, a + 16 * e, 36, .2, .8, 2)
def spot(c): t = LI['09'] + VJ['09']['len'] + .02; [c.n('bsn_stac', t + .13 * i, m_, .11, .7) for i, m_ in enumerate((48, 45, 41))]; c.n('tuba_sus', t + .30, 29, .3, .7, att=.02)
def whisper(c): a = CU['s10']; [c.n('bsn_stac', a + .16 + .31 * i, m_, .14, .46) for i, m_ in enumerate((38, 45, 41, 44, 38, 45, 41, 44))]; [c.n('vln_pizz', a + .315 + .31 * i, m_, .13, .34) for i, m_ in enumerate((62, 65, 68, 62, 65, 68, 62))]; c.n('vln_pizz', LI['11'] + .72, (50, 57), .2, .6)
def horizon(c):
    a = CU['s11']; t = LI['12'] - .02; c.n('cb_sus', a, 26 + 12, t - a, .8, att=.15); c.n('tuba_sus', a + .05, 26, t - a, .9, att=.2); c.n('vc_trem', a, (38, 39, 44), t - a, .7, att=.2); [c.war(a + .02 + .11 * i, .25 + .10 * i, i) for i in range(5)]; SC.tutti(c, t, 26 + 12, .7, 1., 4); c.n('tbn_sus', t, (38, 44, 50, 56), .95, 1., att=.02); c.n('hrn_sus', t, (56, 62, 68), .95, 1., att=.02); c.n('tpt_sus', t, (68, 74), .8, .95, att=.02); c.n('vln_trem', t, (80, 86, 92), 1.2, .9, att=.02); c.n('vln_pizz', LI['13'] + .02, (54, 60), .2, .7); c.n('vln_pizz', LI['13'] + .34, (51, 57), .2, .7)
def bigmom(c): strict(c, CU['s12'], CU['s13'] - .04, [w0('14', i) for i in (3, 4, 6)], 33, .3)
def thanks(c): t = LI['15']; c.n('tpt_sus', t, (72, 76, 79), .75, .85, att=.02); c.n('hrn_sus', t, (60, 64, 67), .8, .8, att=.02); c.n('tuba_sus', t, 36, .8, .8, att=.02); c.n('glock', t + .1, 96, .6, .4); SC.gliss(c, t + .05, (72, 76, 79, 84, 88, 91), .035, .6, .9)
def home(c):
    a = CU['s14'] + .02; e = (END9 - a - .42) / 16.2
    for p, d_, m_ in CAN:
        t = a + p * e; big_ = t > LI['17'] - .05; c.n('vln_sus' if big_ else 'xylo', t, m_ + 12, d_ * e * .95 if big_ else .1, .6, **(dict(att=.02) if big_ else {})); c.n('glock', t, m_ + 12, .3, .30); c.n('tpt_stac', t, m_, .10, .55)
    for i in range(8): t = a + 2 * i * e; lo = (36, 43, 36, 36, 43, 43, 36, 43)[i]; c.n('tuba_sus', t, lo, .11, .7, att=.01); c.n('bsn_stac', t, lo, .11, .7); c.n('hrn_stac', t + e, (64, 67) if lo == 36 else (65, 71), .1, .6); c.war(t, .55, i)
    t = a + 16 * e; SC.tutti(c, t, 36, .30, 1., 3); c.n('tpt_sus', t, (72, 76, 79, 84), .3, .9, att=.01)
Q9 = [('A', kaiju, 0, CU['s1'] - .08, .06, -15.5, []), ('B', inbed, CU['s1'], CU['s2'], .10, -21, []), ('C', roof, CU['s2'], CU['s3'], .02, -16.5, []), ('D', mouth, CU['s3'], CU['s4'] + .02, .03, -14.5, []), ('E', silence, LI['04'] + VJ['04']['len'] + .01, CU['s5'] + .10, .12, -24, []), ('F', strict, CU['s5'], CU['s6'], .05, -25.5, []), ('G', sorry, CU['s6'], CU['s7'], .06, -20.5, []), ('H', mess, CU['s7'], CU['s8'], .04, -21, []), ('K', clean, CU['s8'], CU['s9'], .10, -16.5, []), ('I', spot, LI['09'] + VJ['09']['len'], CU['s10'] + .24, .14, -23, []), ('J', whisper, CU['s10'] + .14, CU['s11'], .05, -27, []), ('M', horizon, CU['s11'], CU['s12'], .05, -15.5, []), ('N', bigmom, CU['s12'], CU['s13'], .05, -19.5, []), ('O', thanks, CU['s13'], CU['s14'], .10, -18, []), ('P', home, CU['s14'], END9, .0, -15.5, [])]
M9 = np.zeros((N9 + SR * 4, 2))
for i, (n_, f_, a, z_, ring, lv, stops) in enumerate(Q9):
    c = SC.Cue(a, z_, 20 + i, ring); f_(c); y, a0 = c.done(lv, stops=stops, verb=.24, secs=1.8, drums=3 if n_ in 'ACDKMFHNP' else 0); i0 = int(round(a0 * SR)); j = max(0, -i0); i0 = max(0, i0); n = min(len(y) - j, len(M9) - i0); f = min(n, int(.02 * SR)); y = y[j:j + n].copy(); y[-f:] *= np.linspace(1, 0, f)[:, None]; M9[i0:i0 + n] += y; print(n_, round(a, 2), 'peak', round(float(np.abs(y).max()), 2), flush=True)
V9, M9, X9 = V9[:N9], M9[:N9], X9[:N9]; sf.write(P9 + '/build/v.wav', V9, SR); sf.write(P9 + '/build/m.wav', M9, SR); sf.write(P9 + '/build/x.wav', X9, SR)
src = open('mixdown.py').read().replace("\nmain_()\n", "\n").replace("V, _ = sf.read('voice.wav', dtype='float32'); M, _ = sf.read('music.wav', dtype='float32'); X, _ = sf.read('fx.wav', dtype='float32');", "V, M, X = [np.asarray(q, np.float32) for q in VMX];").replace("'stems.npy'", "'/home/claude/p53/build/stems.npy'").replace("'mix.wav'", "'/home/claude/p53/build/mix.wav'").replace("e = int(.6 * SR)", "e = int(.02 * SR)")
assert 'VMX' in src; g_ = dict(VMX=(V9.mean(1), M9, X9), __name__='mixs'); exec(compile(src, 'mixs', 'exec'), g_); g_['main_']()
