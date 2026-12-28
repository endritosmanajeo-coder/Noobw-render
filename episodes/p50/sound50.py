# sound50.py - THE MACHINE: his own song on a tape machine (slow, dark, stops, comes back), every noise, some orchestra for the giant, and the mix -> build/mix.wav
import sys, os, json, numpy as np, soundfile as sf
sys.argv = ['x']; os.chdir('/home/claude/p48'); q_ = open('ffx.py').read(); exec(compile(q_[:q_.index('# ================= 1. the roof')], 'ffx', 'exec'))
import re; _s4 = open('/home/claude/p44/sound4.py').read()
for f_ in ('glass', 'grind', 'groan'): exec(compile(re.search(r'^def ' + f_ + r'\(.*?(?=^\S)', _s4, re.S | re.M).group(0), f_, 'exec'), globals())
import importlib.util as iu; sp_ = iu.spec_from_file_location('score', '/home/claude/p48/score.py'); SC = iu.module_from_spec(sp_); sp_.loader.exec_module(SC)
P5 = '/home/claude/p50'; TL5 = json.load(open(P5 + '/build/timeline.json')); LI, E5 = TL5['lines'], TL5['end']; N5 = int(round(E5 * SR)); W = lambda k, i=0: LI[k]['words'][i][1]; le = lambda k: LI[k]['t'] + LI[k]['len']
_src = open(P5 + '/shots.py').read(); exec(_src[_src.index('CUT = [0'):_src.index("if MODE == 'list'")], dict(W=W, LN=LI, END=E5), G_ := {}); CU = G_['CUT']
# ---------- his song on the tape (the machine of the In This Town parts)
_m = open('/home/claude/noobw-render/episodes/p39/music39.py').read(); K = {}; exec(compile(open(P5 + '/songkit.py').read(), 'songkit', 'exec'), K); K.update(H=480, SONG=np.load('/dev/shm/song.npy').astype(np.float64)); K['rms'] = lambda z: np.sqrt((z ** 2).mean() + 1e-15); K['sm'] = lambda u: u * u * (3 - 2 * u); exec(compile(_m[_m.index('def cv('):_m.index('def boom(')], 'tape', 'exec'), K); cv, tape, BAR = K['cv'], K['tape'], K['BAR']
V5, X5, M5 = np.zeros((N5 + SR * 4, 2)), np.zeros((N5 + SR * 4, 2)), np.zeros((N5 + SR * 4, 2)); b = X5
_v, _ = sf.read(P5 + '/build/v_line.wav'); V5[:len(_v)] = _v[:N5, None]
def ev(t, x, g=0., p=0., stop=None):
    x = np.asarray(x, float); x = np.stack([x, x], 1) if x.ndim == 1 else x
    if t < 0: x = x[int(-t * SR):]; t = 0.
    if stop: n = max(400, int((stop - t) * SR)); x = x[:n].copy(); f = min(len(x), int(.05 * SR)); x[-f:] *= np.linspace(1, 0, f)[:, None]
    PU_(t, x, g, p)
def rain_(d, seed=1):
    r = np.random.default_rng(seed); n = int(d * SR); y = np.stack([r.normal(0, 1, n), r.normal(0, 1, n)], 1); y = filt(y, 1400, 8000, 1) * .05; k = r.integers(0, n - 3000, int(d * 95))
    for i in k: L = 1400; t = np.arange(L) / SR; f = r.uniform(420, 1500); w = np.sin(2 * np.pi * f * t * (1 - t * 5)) * np.exp(-t / .006) * r.uniform(.05, .32); q = r.uniform(.2, .8); y[i:i + L, 0] += w * (1 - q); y[i:i + L, 1] += w * q
    return y * np.minimum(1, np.arange(n) / (.05 * SR))[:, None]
def click(k=0): return relay(k)
s = lambda i, q=0.: CU[i] + q
# 0-1 the machine
ev(0., boom(48, 1.2, 3), -9); ev(0., relay(1), -10, -.1); ev(.05, relay(4), -14, .1); ev(0., hum(CU[2] - .02, 100, 3), -33, -.2); ev(0., hum(CU[2] - .02, 151, 4), -40, .2); nite(-.1, CU[2], -38, 5)
ev(s(1, .0), relay(2), -9, .1); ev(s(1, .02), grind(.22, 3, .8), -20, 0); ev(s(1, .10), whoosh(.3, 300, 1800, .5, .8, 8), -17); ev(s(1, .44), knock(1, 1), -10); ev(s(1, .46), cloth(.2, 4), -18); tm = W('a1', 10); ev(tm - .26, whoosh(.30, 400, 2600, .8, .8, 9), -16); ev(tm + .02, bell_(.9), -13)
# 2 Monday
ta, tr = W('a2', 3) - .06, W('a2', 6) + .02; [ev(s(2, .10 + .31 * i), chirp(i), -26, .6 - .4 * i) for i in range(3)]; ev(ta - .02, whoosh(.18, 300, 2400, .4, .9, 11), -12, .2); ev(ta, pop(210), -7, .1); ev(ta + .02, cloth(.3, 6), -9, .1); ev(tr - .04, rain_(CU[3] - tr + .06, 3), -8, 0, CU[3] + .02); ev(tr - .06, whoosh(.3, 700, 6000, .4, .8, 13), -14)
# 3 Tuesday
tb = W('a3', 3) + .03; [ev(tb - 3.14159 / 9.5 * (i + .35), step(i, .5), -15, .4 - .1 * i) for i in range(3)]; ev(tb - .005, knock(2, 1), -3); ev(tb, clink(), -9, -.1); ev(tb, bell_(.55), -13, -.1); ev(tb + .02, spring(2), -11, .1); [ev(tb + .10 + .09 * i, chirp(4 + i), -23, .5 - .3 * i) for i in range(5)]; ev(tb + .30, pop(640), -11)
# 4 never wrong
w3 = W('a4', 3); ev(s(4), hum(CU[5] - CU[4], 62, 7), -25); ev(s(4, .22), relay(5), -16, -.2); ev(s(4, .36), relay(6), -16, .2); ev(s(4, .46), relay(7), -18, .1); ev(w3 - .06, boom(40, 1.6, 9), -9); ev(w3 - .1, groan(1, .38, 1.4), -21, 0, CU[5] + .1)
# 5 the line
nite(s(5), CU[9], -33, 7); [ev(s(5, .15 + .41 * i), step(i, .3), -30, .5 * (-1) ** i) for i in range(7)]; ev(s(5, .1), cloth(.4, 8), -28, -.4); bl = W('a5', 6) + .02; ev(bl - .02, groan(3, .30, 1.0), -27, 0); ev(bl, pop(120), -20)
# 6-8 flashlights
t6, t7, t8 = W('b1', 6) + .02, W('b2', 3) + .05, W('b3', 0) + .10; ev(s(6, .02), whoosh(.24, 300, 1700, .5, .8, 15), -20); [ev(t, relay(k), -6, p) for t, k, p in ((t6, 8, .3), (t7, 9, -.3))]; ev(t6 + .01, hum(.5, 240, 9), -35, .3); ev(t7 + .01, hum(.4, 260, 10), -34, -.3); [ev(t8 + .13 * i, relay(10 + i), -7, -.6 + .2 * i) for i in range(7)]; [ev(t8 + .13 * i + .01, whoosh(.22, 500, 2600, .3, .5, 30 + i), -24, -.6 + .2 * i) for i in range(7)]
# 9 and me
t9 = W('b5', 2); ev(s(9, .10), relay(2), -11, 0); ev(s(9, .12), grind(.2, 5, .8), -23); ev(t9 - .30, cloth(.3, 11), -14); ev(t9 - .03, clink(), -10); ev(t9 + .02, bell_(1.5), -21); ev(t9 + .78, spring(3), -24, .2)
# 10-11 eight o'clock, dark
nite(s(10), CU[13], -36, 9); [ev(s(10, .05 + .5 * i), relay(3), -21 if i % 2 else -18, -.3) for i in range(5)]; e8 = W('c1', 4); ev(e8, far(bell_(.30), .5), -10, -.3); ev(e8 + .55, far(bell_(.30), .6), -14, -.3); ev(s(11), wind(CU[13] - CU[11] + .6, 5, 320), -25); ev(s(11, .3), far(groan(2, .30, 2.0), .8), -25)
# 12 up
t12 = W('c3', 4) - .10; [ev(t12 + .115 * i, relay(10 + i), -8 - .3 * i, -.6 + .14 * i) for i in range(9)]; [ev(t12 + .115 * i, whoosh(.3, 400, 3000, .3, .5, 50 + i), -23, -.6 + .14 * i) for i in range(9)]; ev(s(12, .1), whoosh(CU[13] - CU[12] - .1, 120, 1600, .95, .7, 71), -18)
# 13 it breathes
tb3 = W('c4', 4); ev(s(13) - .02, boom(34, 2.4, 13), -10); ev(s(13), wind(3.2, 11, 180), -24); ev(s(13, .1), giant_breath(1.4, False, 3), -19, 0); ev(tb3 - .16, giant_breath(1.25, True, 5), -3.5, 0, CU[14] + .25); ev(tb3 - .12, cloth(.9, 15), -16, .3); ev(tb3 + .05, boom(30, 2.2, 15), -8)
# 14-15 the sun and what stands in front of it
te = le('c6') + .12; ev(s(14), wind(CU[16] - CU[14], 13, 240), -26); ev(s(14, .0), boom(33, 2.6, 17), -9); shim(s(14, .2), CU[15] + .4, -27, 14, 33, 1800, 5200); ev(s(14, 1.1), groan(1, .24, 2.6), -17); ev(s(15, .3), giant_breath(1.7, False, 7), -15); ev(te - .08, groan(2, .34, 1.2), -9); ev(te, whoosh(CU[16] - te, 200, 7000, .96, 1., 81), -6); ev(te + .10, boom(38, 2.0, 19), -3); shim(te + .1, CU[16] + .3, -15, 26, 35, 3000, 9000)
# 16 sunglasses
ev(s(16), whoosh(.5, 900, 7000, .1, .8, 83), -13); ev(s(16, .24), clink(), -8); ev(s(16, .25), pop(480), -10); shim(s(16), CU[17], -27, 16, 37, 2600, 6200); ev(s(16, .55), chirp(3), -24, .4)
# 17 tonight
nite(s(17), E5, -33, 11); ev(s(17, .02), whoosh(.24, 300, 1500, .4, .8, 85), -17); [ev(s(17, .20 + .17 * i), chirp(9 + i), -29, -.3 + .3 * i) for i in range(2)]; r2, r3 = W('e2', 2), W('e2', 3); ev(r2 + .02, groan(4, .30, 1.6), -13, 0, E5); ev(r2 + .18, pop(95), -7, -.2); ev(r2 + .24, pop(88), -7, .2); ev(r2 + .20, boom(36, 1.8, 21), -8, 0, E5); ev(r3 + .16, cloth(.35, 17), -16); ev(E5 - .42, giant_breath(.42, False, 9), -8, 0, E5)
# ---------- music
def sect(a, z, bar0, sp, dirt, cut, wet, lev, **kw):
    n = int((z - a) * SR); y, p, v = tape(n, cv(n, *[(t - a, q) for t, q in sp]), cv(n, *[(t - a, q) for t, q in dirt]), cv(n, *[(t - a, q) for t, q in cut]), cv(n, *[(t - a, q) for t, q in wet]), cv(n, *[(t - a, q) for t, q in lev]), bar0=bar0, **kw); i = int(a * SR); f = int(.012 * SR); y[:f] *= np.linspace(0, 1, f)[:, None]; y[-f:] *= np.linspace(1, 0, f)[:, None]; M5[i:i + n] += y; print('song', round(a, 2), round(z, 2), 'bars', round((p[0] - K['T0']) / BAR, 2), round((p[-1] - K['T0']) / BAR, 2), flush=True); return (p[-1] - K['T0']) / BAR
g = lambda d: 10 ** (d / 20)
A = CU[13] + .10; sect(0, A, 0, [(0, .84), (CU[2] - .04, .84), (CU[2] + .05, 1.), (tb - .02, 1.), (tb + .05, .02), (tb + .34, .05), (tb + .46, .92), (CU[4], .84), (w3, .62), (CU[5] + .1, .80), (CU[9], .80), (CU[9] + .20, .02), (t9 - .06, .02), (t9 + .10, .86), (CU[10] - .05, .70), (CU[10], .66), (CU[12], .62), (A - .5, .74), (A, .01)],
     [(0, .25), (CU[2] - .04, .25), (CU[2] + .04, .0), (CU[4] - .1, .05), (CU[4] + .1, .5), (w3, .8), (CU[5] + .4, .35), (CU[9], .35), (CU[10], .5), (CU[12], .55), (A, .9)], [(0, 3600), (CU[2] - .02, 3600), (CU[2] + .02, 12000), (CU[4] - .05, 12000), (CU[4] + .1, 1800), (CU[5] + .3, 2300), (CU[6], 1900), (CU[9], 1900), (t9, 3600), (CU[10], 900), (CU[11], 700), (CU[12], 900), (A, 3600)],
     [(0, .30), (CU[2] - .02, .30), (CU[2] + .02, .08), (CU[4], .10), (CU[5], .5), (CU[9], .45), (CU[10], .8), (A, .7)], [(0, g(4)), (.3, g(1.5)), (CU[2], g(-1)), (CU[4], g(-1)), (CU[5], g(1)), (CU[6], g(-1)), (CU[9], g(-2)), (t9 + .1, g(-4.5)), (CU[10] - .3, g(-1)), (CU[10], g(-2)), (CU[12], g(-1)), (A - .2, g(3)), (A, g(-6))])
sect(CU[16], CU[17] + .02, 4, [(0, 1.0), (99, 1.0)], [(0, 0), (99, 0)], [(0, 12000), (99, 12000)], [(0, .12), (99, .12)], [(0, g(2)), (99, g(2))], seed=5)
L17 = E5 - CU[17]; B17 = 16 - .80 * L17 / BAR; e17 = sect(CU[17], E5, B17, [(0, .80), (99, .80)], [(CU[17], .30), (r2, .35), (E5, .65)], [(CU[17], 2300), (r2, 1700), (E5, 3400)], [(0, .45), (99, .45)], [(CU[17], g(0)), (E5, g(2.5))], seed=7); print('the last bar ends at', round(e17, 3), '(16 = the first picture again)')
def giant(c):                                                                          # low brass and strings grow with the sun; the hit when the eyes open
    t = CU[14] - .02; c.n('cb_sus', t, 26, te - t, .8, att=.5); c.n('tuba_sus', t + .2, 26, te - t - .2, .75, att=.9); c.n('vc_trem', t, (33, 38), te - t, .6, att=.8); c.n('tbn_sus', t + .9, (38, 45), te - t - 1.0, .75, att=1.0); c.n('hrn_sus', CU[15], (45, 50, 53), te - CU[15], .8, att=.9); c.n('vla_sus', CU[15], (57, 62), te - CU[15], .6, att=.8); c.n('vln_trem', CU[15] + .5, (74, 77), te - CU[15] - .5, .55, att=.9); [c.war(q, .55, i) for i, q in enumerate(np.arange(CU[14] + .05, te - .3, .92))]
    c.swell(te + .10, 1.4, -8); SC.tutti(c, te + .10, 26, 1.2, 1., 3); T_ = te + .10; Q_ = CU[16] - T_; c.n('tbn_sus', T_, (38, 45, 50), Q_, 1., att=.03); c.n('hrn_sus', T_, (50, 53, 57, 62), Q_, 1., att=.05); c.n('tuba_sus', T_, 26, Q_, 1., att=.03); c.n('tpt_sus', T_ + .1, (62, 65, 69), Q_ - .1, .95, att=.2); c.n('vln_trem', T_, (74, 77, 81, 86), Q_, 1., att=.05)
def breath(c): t = CU[13] + .05; c.n('cb_sus', t, 24, 2.9, .55, att=.6); c.n('vc_trem', t + .6, (36, 37), 2.2, .35, att=.9)
def wrong(c): c.n('tuba_sus', w3 - .04, 26, .75, .8, att=.05); c.n('tbn_sus', w3 - .04, (33, 39), .75, .7, att=.05); c.n('vln_trem', w3 - .04, (80, 81), .8, .5, att=.1)
def moons(c): c.n('tuba_sus', r2 + .15, 26, E5 - r2 - .2, .9, att=.08); c.n('tbn_sus', r2 + .15, (33, 39), E5 - r2 - .2, .85, att=.08); c.n('vln_trem', r2 + .15, (80, 81, 87), E5 - r2 - .2, .8, att=.15); c.swell(r2 + .16, .5, -12)
for i, (n_, f_, a, z_, ring, lv, stops, dr) in enumerate([('wrong', wrong, CU[4], CU[5], .3, -21, [], 0), ('breath', breath, CU[13], CU[14], .3, -24, [], 0), ('giant', giant, CU[14], CU[16], .06, -14.5, [(CU[16] - .02, CU[16] + .4, .05)], 3), ('moons', moons, CU[17], E5, .0, -23.5, [], 0)]):
    c = SC.Cue(a, z_, 40 + i, ring); f_(c); y, a0 = c.done(lv, stops=stops, verb=.26, secs=2.2, drums=dr); i0 = int(round(a0 * SR)); j = max(0, -i0); i0 = max(0, i0); n = min(len(y) - j, len(M5) - i0); f = min(n, int(.02 * SR)); y = y[j:j + n].copy(); y[-f:] *= np.linspace(1, 0, f)[:, None]; M5[i0:i0 + n] += y; print(n_, 'peak', round(float(np.abs(y).max()), 2), flush=True)
V5, M5, X5 = V5[:N5], M5[:N5], X5[:N5]; [sf.write(f'{P5}/build/{n_}.wav', q, SR) for n_, q in (('v', V5), ('m', M5), ('x', X5))]; rm = lambda q: round(20 * np.log10(np.sqrt((q ** 2).mean()) + 1e-9), 1); print('levels v m x', rm(V5), rm(M5), rm(X5))
src = open('mixdown.py').read().replace("\nmain_()\n", "\n").replace("V, _ = sf.read('voice.wav', dtype='float32'); M, _ = sf.read('music.wav', dtype='float32'); X, _ = sf.read('fx.wav', dtype='float32');", "V, M, X = [np.asarray(q, np.float32) for q in VMX];").replace("'stems.npy'", "'/home/claude/p50/build/stems.npy'").replace("'mix.wav'", "'/home/claude/p50/build/mix.wav'").replace("e = int(.6 * SR)", "e = int(.02 * SR)")
assert 'VMX' in src; g_ = dict(VMX=(V5.mean(1), M5, X5), __name__='mixs'); exec(compile(src, 'mixs', 'exec'), g_); g_['main_']()
