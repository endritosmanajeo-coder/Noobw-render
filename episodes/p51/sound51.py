# sound51.py - NEW YEAR'S EVE: every sound, the real orchestra and the mix in one file -> build/mix.wav
import sys, os, json, numpy as np, soundfile as sf
sys.argv = ['x']; os.chdir('/home/claude/p48'); q_ = open('ffx.py').read(); exec(compile(q_[:q_.index('# ================= 1. the roof')], 'ffx', 'exec'))
import re; _s4 = open('/home/claude/p44/sound4.py').read()
for f_ in ('glass', 'grind', 'groan'): exec(compile(re.search(r'^def ' + f_ + r'\(.*?(?=^\S)', _s4, re.S | re.M).group(0), f_, 'exec'), globals())
import importlib.util as iu; sp_ = iu.spec_from_file_location('score', '/home/claude/p48/score.py'); SC = iu.module_from_spec(sp_); sp_.loader.exec_module(SC)
P9 = '/home/claude/p51'; TL9 = json.load(open(P9 + '/build/timeline.json')); CU, DU, LI, END9 = TL9['cuts'], TL9['dur'], TL9['lines'], TL9['end']; VJ = json.load(open(P9 + '/build/voices.json'))['lines']; N9 = int(round(END9 * SR))
w0 = lambda k, i: LI[k] + VJ[k]['words'][i]['start']; le = lambda k: LI[k] + VJ[k]['len']; s = lambda k, q=0.: CU[k] + q; e_ = lambda k, q=0.: CU[k] + DU[k] + q
# ---------- voices
V9 = np.zeros((N9 + SR * 3, 2)); GV = {'20': .95, '08': .85, '04': 1.1, '07': 1.15, '14': 1.05}
for k, t in LI.items():
    x = sf.read(f'{P9}/v/final_{k}.wav', dtype='float64')[0]; x = x if x.ndim == 2 else np.stack([x, x], 1); x = x * GV.get(k, 1.0); stop = {'20': LI['08'] + .02, '08': CU['s7'] + .05}.get(k)
    if stop: n = int((stop - t) * SR); x = x[:n].copy(); f = min(len(x), int(.06 * SR)); x[-f:] *= np.linspace(1, 0, f)[:, None]
    i = int(t * SR); V9[i:i + len(x)] += x[:len(V9) - i]
# ---------- effects
b = np.zeros((N9 + SR * 4, 2)); Z = LI['07']; NUM = {n: LI[f'n{n}'] for n in range(1, 11)}
def ev(t, x, g=0., p=0., stop=None):
    x = np.asarray(x, float); x = np.stack([x, x], 1) if x.ndim == 1 else x
    if t < 0: x = x[int(-t * SR):]; t = 0.
    if stop: n = max(400, int((stop - t) * SR)); x = x[:n].copy(); f = min(len(x), int(.05 * SR)); x[-f:] *= np.linspace(1, 0, f)[:, None]
    PU_(t, x, g, p)
def horn_(d=.5, f0=392., k=0):
    """a paper party horn"""
    n = int(d * SR); t = np.arange(n) / SR; r = np.random.default_rng(60 + k); f = f0 * (1 + .10 * np.exp(-t / .05) + .012 * np.sin(2 * np.pi * 27 * t)); ph = 2 * np.pi * np.cumsum(f) / SR; y = np.tanh(2.2 * (np.sin(ph) + .7 * np.sin(2 * ph) + .55 * np.sin(3 * ph) + .3 * np.sin(5 * ph))) * (.8 + .2 * np.sign(np.sin(2 * np.pi * 52 * t))) + r.normal(0, .06, n); y = filt(y, 350, 5200, 1); return y * np.minimum(1, t / .02) * np.clip((d - t) / .05, 0, 1) * .35
def firework(k=0): r = np.random.default_rng(80 + k); return far(boom(44 + 6 * (k % 3), 1.3, 90 + k), .6)
for n, t in NUM.items(): ev(t - .02, relay(n), -9 + (10 - n) * .3, .25 * (-1) ** n); ev(t - .02, clink(), -22, .2); ev(t, heart(.7 + .05 * (10 - n)), -12 + .4 * (10 - n), 0)
ev(0, wind(3.8, 5, 260), -30, .2); ev(0., groan(1, .28, 1.6), -17, -.2); ev(0, hum(3.8, 58, 3), -31, 0); ev(s('s1', .05), cloth(.9, 3), -21, -.3); [ev(s('s1', .2 + .42 * i), knock(i, 0), -25, -.4 + .8 * (i % 2)) for i in range(4)]
ev(s('s2', .02), pop(420), -8, .2); ev(s('s2', .05), horn_(.34, 440, 1), -15, .3); ev(LI['04'], spring(1), -20, -.3)
d = s('s3'); ev(d - .10, slam(1, .9), -5, -.4); [ev(d + .12 + .36 * i, horn_(.28, 370 + 40 * (i % 2), 2 + i), -17, -.5 + .3 * i) for i in range(4)]; [ev(d + .1 + .42 * i, step(i, .7), -13, -.4) for i in range(4)]
f = s('s4'); [ev(f + .1 + .42 * i, step(4 + i, .6), -17, -.5) for i in range(4)]; [ev(f + .2 + .5 * i, horn_(.24, 392 + 30 * i, 8 + i), -20, -.5) for i in range(3)]
g = s('s5'); ev(g, whoosh(Z - g, 180, 5200, .96, 1., 41), -8, 0); ev(g + .1, groan(2, .30, .7), -10, 0, Z - .1); ev(g + .05, giant_breath(.55, False, 4), -11, 0)
ev(Z - .16, boom(46, 1.6, 3), -3, 0); ev(Z - .14, giant_breath(.9, True, 6), -9, .1); ev(Z + .18, pop(150), -3, -.5); ev(Z + .21, pop(140), -3, .5); ev(Z + .20, whoosh(.9, 900, 6500, .1, .9, 43), -9, 0); [ev(Z + .22 + .11 * i, horn_(.55, 370 + 52 * (i % 4), 20 + i), -14, -.7 + .28 * i) for i in range(6)]; [ev(Z + .6 + .23 * i, chirp(i), -22, -.5 + .2 * i) for i in range(5)]
[ev(Z + 1.0 + 1.35 * i + .3 * (i % 3), firework(i), -19 - (i % 3) * 2, .6 - .3 * (i % 4)) for i in range(int((CU['s12'] - Z - 1.4) / 1.35))]
h = s('s7'); ev(h + .02, cloth(.3, 9), -17, -.4); ev(h + .42, pop(300), -7, -.2); ev(h + .43, spring(2), -15, -.2)
m = s('s8'); ev(m - .02, grind(.14, 7, 1.3), -13, .5); ev(m + .13, slam(2, 1.), -3, .5); ev(m + .15, boom(42, 1.8, 12), -5, .3); ev(m + .18, giant_breath(1.0, True, 9), -13, .3)
k_ = s('s9'); ev(k_, whoosh(DU['s9'], 160, 3200, .97, 1., 47), -5, 0); [ev(k_ + .12 + .2 * i, heart(.9), -10 + i, 0) for i in range(4)]; ev(s('s10', -.05), pop(260), -1, 0); ev(s('s10', -.03), pop(820), -6, 0); ev(s('s10', -.02), chirp(7), -9, 0); ev(s('s10', .0), cloth(.2, 13), -12, 0)
[ev(s('s10', .5 + .27 * i), chirp(10 + i), -21, .4) for i in range(8)]
ph = LI['15'] + VJ['15']['len'] + .02; ev(ph, relay(3), -4, .1); ev(ph + .02, whoosh(.25, 1800, 8000, .1, .8, 51), -9, .1); ev(ph + .06, bell_(1.8), -22, 0)
q9 = s('s12'); nite(q9, END9 + .2, -31, 5); ev(q9 + .1, groan(1, .30, 1.4), -20, -.2); ev(END9 - .28, relay(1), -5, .1); ev(END9 - .28, clink(), -14, .1); ev(q9, hum(END9 - q9, 58, 7), -32, 0); X9 = b
# ---------- music: a count-down, a big hit, then the old New Year song (Auld Lang Syne, traditional) for a whole family
def count(c):
    for i, n in enumerate(range(10, 0, -1)):
        t = NUM[n]; r = 38 + (i // 2); c.n('cb_sus', t, r - 12, .55, .45 + .05 * i, att=.03); c.n('vc_trem', t, (r, r + 1), .7, .35 + .06 * i, att=.05); c.n('vln_pizz', t + .30, 62 + i, .2, .35 + .05 * i); c.n('vln_pizz', t + .60, 63 + i, .2, .30 + .05 * i); c.war(t, .35 + .065 * i, i)
        if n <= 5: c.n('bsn_stac', t, r, .16, .6); c.n('tbn_stac', t, (r + 7, r + 12), .16, .5 + .06 * i); c.n('vln_trem', t, (74 + i, 75 + i), .75, .35 + .06 * i, att=.05)
    c.swell(Z - .16, 1.3, -7)
def hit(c): SC.tutti(c, Z - .16, 26, .6, 1., 3); c.n('tbn_sus', Z - .16, (26, 33, 39), .55, 1., att=.02); c.n('vln_trem', Z - .16, (82, 83, 89, 90), .55, 1., att=.02); t = Z + .20; SC.tutti(c, t, 29, .8, 1., 4); c.n('tpt_sus', t, (65, 69, 72, 77), .9, 1., att=.02); c.n('hrn_sus', t, (53, 57, 60, 65), .9, 1., att=.02); c.n('tuba_sus', t, 29, .9, 1., att=.02); [c.n('xylo', t + .05 * i, m_, .1, .7) for i, m_ in enumerate((77, 81, 84, 89, 93, 96))]
AULD = [(0, 1, 60), (1, 1.5, 65), (2.5, .5, 65), (3, 1, 65), (4, 1, 69), (5, 1.5, 67), (6.5, .5, 65), (7, 1, 67), (8, 1, 69), (9, 1.5, 65), (10.5, .5, 65), (11, 1, 69), (12, 1, 72), (13, 3, 74), (16, 1, 74), (17, 1.5, 72), (18.5, .5, 69), (19, 1, 69), (20, 1, 65), (21, 1.5, 67), (22.5, .5, 65), (23, 1, 67), (24, 1, 69), (25, 1.5, 65), (26.5, .5, 62), (27, 1, 62), (28, 1, 60), (29, 3, 65)]
CH = [(1, 41, (57, 60, 65)), (5, 36, (55, 60, 64)), (9, 41, (57, 60, 65)), (13, 34, (58, 62, 65)), (17, 41, (57, 60, 65)), (21, 36, (55, 58, 64)), (25, 38, (57, 62, 65)), (27, 36, (55, 58, 64)), (29, 41, (57, 60, 65))]
def song(c):
    t0 = CU['s7'] + .02; end = CU['s12'] - .05; e = (end - t0 - .5) / 30.4                                         # the last long note falls on the photo
    for p, d_, m_ in AULD:
        t = t0 + p * e; big_ = t > CU['s8'] - .05; L_ = d_ * e * .98
        if not big_: c.n('glock', t, m_ + 12, .6, .30); c.n('harp', t, m_, .7, .55); c.n('cl_stac', t, m_, .14, .45)
        else: c.n('vln_sus', t, m_ + 12, L_, .70, att=.05); c.n('hrn_sus', t, m_, L_, .62, att=.05); c.n('glock', t, m_ + 12, .5, .16); (c.n('tpt_sus', t, m_, L_, .55, att=.04) if t > CU['s10'] - .1 else None)
    for p, lo, up in CH:
        t = t0 + p * e; big_ = t > CU['s8'] - .05
        for j in range(4 if p not in (25, 27) else 2): u = t + j * e; (c.n('vc_sus' if big_ else 'bsn_stac', u, lo if j % 2 == 0 else lo + 7, e * .8 if big_ else .16, .55, **(dict(att=.03) if big_ else {}))); (c.n('vln_pizz', u + e * .5, up, .2, .34) if j % 1 == 0 else None)
        if big_: c.n('vla_sus', t, up[:2], 3.6 * e if p not in (25, 27) else 1.8 * e, .45, att=.1)
    [c.war(t0 + p * e, .5, i) for i, p in enumerate((9, 13, 17, 21, 25, 29)) if t0 + p * e > CU['s8']]
def mommy(c): t = CU['s8'] + .13; SC.tutti(c, t, 29, .7, .95, 3); c.n('tuba_sus', t, 29, .9, 1., att=.02); c.n('tbn_sus', t, (41, 48, 53), .8, .95, att=.02)
def creep(c): t = CU['s12'] + .12; [c.n('glock', t + i * .34, m_ + 12, .7, .24) for i, m_ in enumerate((60, 65, 65, 65, 68))]; c.n('cb_sus', t, 29, END9 - t - .02, .55, att=.3); c.n('vln_trem', t + .5, (80, 81), END9 - t - .55, .30, att=.5); c.swell(END9 - .02, .8, -14)
Q9 = [('A', count, 0, Z - .1, .02, -18, [(Z - .16, Z + .1, .03)]), ('B', hit, Z - .2, s('s7'), .30, -15.5, []), ('C', song, s('s7'), s('s12'), .5, -17.5, [(s('s12', -.02), s('s12', .7), .15)]), ('D', mommy, s('s8'), s('s8', 1.2), .4, -17.5, []), ('E', creep, s('s12'), END9, .0, -26, [])]
M9 = np.zeros((N9 + SR * 4, 2))
for i, (n_, f_, a, z_, ring, lv, stops) in enumerate(Q9):
    c = SC.Cue(a, z_, 20 + i, ring); f_(c); y, a0 = c.done(lv, stops=stops, verb=.24, secs=1.8, drums=3 if n_ in 'ABD' else 0); i0 = int(round(a0 * SR)); j = max(0, -i0); i0 = max(0, i0); n = min(len(y) - j, len(M9) - i0); f = min(n, int(.02 * SR)); y = y[j:j + n].copy(); y[-f:] *= np.linspace(1, 0, f)[:, None]; M9[i0:i0 + n] += y; print(n_, round(a, 2), 'peak', round(float(np.abs(y).max()), 2), flush=True)
V9, M9, X9 = V9[:N9], M9[:N9], X9[:N9]; sf.write(P9 + '/build/v.wav', V9, SR); sf.write(P9 + '/build/m.wav', M9, SR); sf.write(P9 + '/build/x.wav', X9, SR)
src = open('mixdown.py').read().replace("\nmain_()\n", "\n").replace("V, _ = sf.read('voice.wav', dtype='float32'); M, _ = sf.read('music.wav', dtype='float32'); X, _ = sf.read('fx.wav', dtype='float32');", "V, M, X = [np.asarray(q, np.float32) for q in VMX];").replace("'stems.npy'", "'/home/claude/p51/build/stems.npy'").replace("'mix.wav'", "'/home/claude/p51/build/mix.wav'").replace("e = int(.6 * SR)", "e = int(.02 * SR)")
assert 'VMX' in src; g_ = dict(VMX=(V9.mean(1), M9, X9), __name__='mixs'); exec(compile(src, 'mixs', 'exec'), g_); g_['main_']()
