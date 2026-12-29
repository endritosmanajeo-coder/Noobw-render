# sound52.py - A HUMAN UNDER HIS BED: every sound, the real orchestra and the mix in one file -> build/mix.wav
import sys, os, json, numpy as np, soundfile as sf
sys.argv = ['x']; os.chdir('/home/claude/p48'); q_ = open('ffx.py').read(); exec(compile(q_[:q_.index('# ================= 1. the roof')], 'ffx', 'exec'))
import re; _s4 = open('/home/claude/p44/sound4.py').read()
for f_ in ('glass', 'grind', 'groan'): exec(compile(re.search(r'^def ' + f_ + r'\(.*?(?=^\S)', _s4, re.S | re.M).group(0), f_, 'exec'), globals())
import importlib.util as iu; sp_ = iu.spec_from_file_location('score', '/home/claude/p48/score.py'); SC = iu.module_from_spec(sp_); sp_.loader.exec_module(SC)
P9 = '/home/claude/p52'; TL9 = json.load(open(P9 + '/build/timeline.json')); CU, DU, LI, END9 = TL9['cuts'], TL9['dur'], TL9['lines'], TL9['end']; VJ = json.load(open(P9 + '/build/voices.json'))['lines']; N9 = int(round(END9 * SR))
w0 = lambda k, i: LI[k] + VJ[k]['words'][i]['start']; le = lambda k: LI[k] + VJ[k]['len']; s = lambda k, q=0.: CU[k] + q; e_ = lambda k, q=0.: CU[k] + DU[k] + q
# ---------- voices
V9 = np.zeros((N9 + SR * 3, 2)); GV = {'04': 1.25, '05': 1.0, '06': 1.0, '08': 1.1, '09': .85}; SH2 = CU['s2'] + .60; SH9 = LI['08'] + VJ['08']['len'] + .14
def shh(d=.5, seed=1, lo=2300, hi=8200): x = noise_(d, lo, hi, 300 + seed) + .5 * noise_(d, 3000, 4600, 310 + seed); u = np.linspace(0, 1, len(x)); return x * (np.minimum(1, u / .16) * np.minimum(1, (1 - u) / .35) ** 1.2)[:, None] / np.abs(x).max()
for k, t in LI.items():
    x = sf.read(f'{P9}/v/final_{k}.wav', dtype='float64')[0]; x = x if x.ndim == 2 else np.stack([x, x], 1); x = x * GV.get(k, 1.0); stop = {'09': CU['s7'] + .02}.get(k)
    if stop: n = int((stop - t) * SR); x = x[:n].copy(); f = min(len(x), int(.10 * SR)); x[-f:] *= np.linspace(1, 0, f)[:, None]
    i = int(t * SR); V9[i:i + len(x)] += x[:len(V9) - i]
mo = sf.read(f'{P9}/v/final_01.wav', dtype='float64')[0]; mo = mo if mo.ndim == 2 else np.stack([mo, mo], 1); mo = mo[:int(.62 * SR)].copy(); mo[-int(.12 * SR):] *= np.linspace(1, 0, int(.12 * SR))[:, None]
# ---------- effects
b = np.zeros((N9 + SR * 4, 2))
def ev(t, x, g=0., p=0., stop=None):
    x = np.asarray(x, float); x = np.stack([x, x], 1) if x.ndim == 1 else x
    if t < 0: x = x[int(-t * SR):]; t = 0.
    if stop: n = max(400, int((stop - t) * SR)); x = x[:n].copy(); f = min(len(x), int(.05 * SR)); x[-f:] *= np.linspace(1, 0, f)[:, None]
    PU_(t, x, g, p)
def slide_(f0, f1, d, v=.02): n = int(d * SR); t = np.arange(n) / SR; u = t / d; f = f0 * (f1 / f0) ** u * (1 + v * np.sin(2 * np.pi * 7 * t)); y = np.sin(2 * np.pi * np.cumsum(f) / SR) + .18 * np.sin(4 * np.pi * np.cumsum(f) / SR); return y * np.minimum(1, t / .02) * np.minimum(1, (d - t) / .05)
def chatter(a, z, g): [ev(t_, relay(i % 5) * (.8 + .4 * ((i * 7) % 3) / 2), g, .12 * (-1) ** i) for i, t_ in enumerate(np.arange(a, z, 1 / 13.))]
# s0: MOM! (the house answers), the camera flies back, his teeth clap, the spikes come up
[ev(LI['01'] + q, lowpass(mo, fc), g, p) for q, fc, g, p in ((.42, 2600, -11, -.5), (.66, 1700, -16, .5), (.90, 1100, -21, -.2))]; ev(0, boom(48, 1.2, 3), -9, 0); t1 = w0('01', 1); ev(t1 - .36, whoosh(.50, 260, 4200, .55, .9, 21), -10, 0); chatter(t1 + .02, CU['s1'] - .1, -21); ev(t1 + .16, cloth(.35, 4), -14, -.3); ev(t1 + .20, pop(190), -11, -.3); ev(t1 + .55, whoosh(1.4, 240, 1500, .5, .8, 22), -17, .1)
# s1: the door
d = s('s1'); ev(d + .06, slam(1, 1.), -3, -.4); ev(d + .08, boom(44, 1.3, 5), -6, -.2); ev(d + .12, whoosh(.40, 200, 2600, .6, .9, 23), -11, -.3); ev(d + .16, clink(), -20, .4)
# s2: under the bed
u_ = s('s2'); ev(u_ + .02, groan(1, .30, .9), -15, .3); ev(u_ + .05, whoosh(.34, 180, 1300, .6, .8, 24), -13, .5); [ev(u_ + .08 + .36 * i, heart(1.), -8, 0) for i in range(4)]; ev(u_ + .46, slide_(420, 520, .16), -27, .5); ev(SH2, shh(.52, 1), -13, -.2)
# s3: humans aren't real. Pop!
h = s('s3'); hp_ = h + w0('03', 1) - LI['03'] + (LI['03'] - h); hp_ = w0('03', 1); ev(h, cloth(.4, 6), -19, -.3); ev(hp_ - .10, pop(300), -5, .1); ev(hp_ - .10, spring(1), -15, .1); ev(CU['s4'] - .32, whoosh(.26, 1500, 300, .4, .8, 25), -15, .1)
# s4: lights out. Something swims past the bed
q4 = s('s4'); ev(q4, relay(2), -7, -.3); ev(q4, wind(3.3, 7, 240), -27, .2); chatter(q4 + .1, s('s5') - .5, -29); ev(q4 + .45, whoosh(2.1, 200, 1250, .5, .9, 26), -12, .5); ev(q4 + .5, groan(2, .24, 1.8), -19, .4); ev(s('s5', -.45), cloth(.30, 8), -17, -.3)
# s5: under the blanket ... click ... BOO
q5 = s('s5'); ev(q5 + .14, cloth(.26, 9), -11, -.3); ev(q5 + .17, pop(240), -10, -.2); ev(q5 + .38, relay(1), -3, -.2); ev(LI['05'], boom(60, .8, 9), -8, 0)
# s6: up he goes
q6 = s('s6'); z0 = q6 + .72; ev(z0 - .16, spring(3), -8, .3); ev(z0 - .04, whoosh(.24, 300, 6500, .8, 1., 27), -5, .3); ev(z0 + .16, slam(2, 1.), -1, .3); ev(z0 + .17, boom(42, 1.5, 11), -3, .2); [ev(z0 + .24 + .05 * i, clink() * .5, -27 - i, .5 - .1 * i) for i in range(8)]; ev(z0 + .30, slide_(1500, 480, .42), -17, 0); ev(z0 + .74, pop(330), -6, -.1); ev(z0 + .75, cloth(.16, 12), -13, -.1)
# s7: angry ... oh!
q7 = s('s7'); ev(q7 - .02, whoosh(.26, 220, 3000, .6, 1., 28), -6, -.3); ev(q7 + .10, boom(46, .9, 12), -8, -.3); ev(q7 + .12, step(1, 1.), -9, -.3)
# s8: like a bat
q8 = s('s8'); ev(q8 - .02, whoosh(.22, 3200, 500, .5, .9, 29), -9, .3); ev(q8 + .14, spring(2), -11, .3); ev(q8 + .3, groan(1, .26, 1.0), -20, .3)
# s9: dark again
q9 = s('s9'); ev(q9, relay(3), -7, -.3); nite(q9, END9 + .2, -31, 5); ev(q9 + .16, groan(1, .30, .7), -17, -.5); ev(q9 + .18, cloth(.42, 14), -17, -.5); chatter(q9 + .75, END9 - .1, -28); ev(SH9, shh(.46, 2), -11, .5); [ev(SH9 + .02 + .12 * i, cloth(.12, 20 + i), -17, .5) for i in range(4)]; X9 = b
# ---------- music
def scare(c):
    SC.tutti(c, .0, 38, .5, 1., 3); c.n('vln_trem', .0, (81, 82, 87, 88), .9, .9, att=.01); c.n('tbn_sus', .0, (38, 45, 51), .6, .95, att=.02); c.n('vc_trem', .6, (38, 39), .7, .5, att=.05); c.swell(t1 - .05, .5, -12)
    for i, m_ in enumerate((50, 57, 53, 56, 50, 57, 54, 58, 51, 58)): c.n('vln_pizz', t1 + .02 + .19 * i, m_ + 12, .16, .42 + .02 * i); (c.n('bsn_stac', t1 + .02 + .19 * i, m_ - 12, .13, .55) if i % 2 == 0 else None)
    c.n('cb_sus', t1 + .2, 38, 1.8, .5, att=.4); c.n('vln_trem', t1 + .5, (86, 87), 1.45, .42, att=.8); c.swell(CU['s1'] + .05, .8, -10)
def again(c):
    t = CU['s1'] + .07; SC.tutti(c, t, 31, .35, 1., 3); c.n('tuba_sus', t, 31, .5, .95, att=.02); [c.n('tbn_sus', LI['02'] + .10 + .36 * i, m_, .40, .62, att=.05) for i, m_ in enumerate((53, 52, 51))]; [c.n('bsn_stac', LI['02'] + .10 + .36 * i, m_ - 24, .3, .6) for i, m_ in enumerate((53, 52, 51))]
def under(c):
    a = CU['s2']; c.n('vc_trem', a, (38, 39), 1.55, .42, att=.12); c.n('cb_sus', a, 26 + 12, 1.55, .5, att=.1); [c.n('vln_pizz', a + .10 + .14 * i, m_, .12, .42) for i, m_ in enumerate((62, 65, 68))]; c.n('glock', SH2 + .56, 86, .5, .42); c.n('glock', SH2 + .66, 93, .5, .36)
BR = [(0, 69), (.5, 69), (1, 72), (2.5, 69), (3, 69), (4, 72), (5.5, 69), (6, 72), (6.5, 77), (7.5, 76), (9, 74), (9.5, 74), (10.5, 72)]                 # Brahms, Wiegenlied (1868)
def lullaby(c):
    a = CU['s3'] + .06; e = (hp_ - .12 - a) / 5.1; [(c.n('glock', a + p * e, m_ + 12, .7, .40), c.n('harp', a + p * e, m_, .8, .50)) for p, m_ in BR if p < 5]; [c.n('harp', a + p * e, m_, 1., .42) for p, m_ in ((1, (53, 57, 60)), (3, (53, 57)), (4, (53, 57, 60)))]; c.n('vla_sus', a + .1, (53, 57, 60), hp_ - a - .25, .30, att=.3)
def notreal(c): c.n('vln_pizz', hp_ - .09, (61, 66, 67), .2, .85); c.n('xylo', hp_ - .09, (85, 91), .12, .75); c.n('bsn_stac', hp_ + .34, 44, .2, .80); c.n('bsn_stac', hp_ + .60, 43, .2, .75); c.n('tuba_sus', hp_ + .60, 31, .55, .6, att=.04); c.n('cl_stac', CU['s4'] - .34, 70, .1, .5); c.n('cl_stac', CU['s4'] - .24, 64, .1, .5)
def dark(c):
    a, z_ = CU['s4'] + .06, CU['s5'] - .02; c.n('cb_sus', a, 38, z_ - a, .60, att=.5); c.n('vln_trem', a + .2, (80, 81), z_ - a - .2, .30, att=1.2); [c.n('bsn_stac', a + .30 + .26 * i, m_, .15, .50 + .03 * i) for i, m_ in enumerate((38, 45, 41, 44, 39, 46, 42, 45, 40, 47, 43)) if a + .30 + .26 * i < z_ - .1]; [c.n('vln_pizz', a + .43 + .26 * i, m_ + 24, .13, .32 + .03 * i) for i, m_ in enumerate((45, 41, 44, 39, 46, 42, 45, 40, 47, 43)) if a + .43 + .26 * i < z_ - .1]; c.n('vc_trem', a + 1.5, (39, 40), z_ - a - 1.5, .5, att=1.); c.swell(z_, 1.3, -8)
def boo(c):
    t = LI['05'] - .01; SC.tutti(c, t, 32, .45, 1., 4); c.n('vln_trem', t, (83, 84, 89, 90), .5, 1., att=.01); a = CU['s6']; c.n('vln_trem', a, (86, 87, 92), .68, .95, att=.01); c.n('vc_trem', a, (44, 45, 50), .68, .95, att=.01); c.n('hrn_sus', a, (56, 62), .66, .9, att=.02); z0_ = a + .72; [c.n('xylo', z0_ - .03 + .022 * i, 65 + 3 * i, .08, .8) for i in range(9)]; [c.n('harp', z0_ - .03 + .022 * i, 65 + 3 * i, .3, .7) for i in range(9)]; t = z0_ + .16; SC.tutti(c, t, 29, .4, 1., 4); [c.n('fl_sus', z0_ + .32 + .055 * i, 90 - 2 * i, .07, .4, att=.01) for i in range(7)]; c.n('vln_pizz', z0_ + .74, (60, 64, 67), .2, .85); c.n('xylo', z0_ + .74, 84, .1, .6)
def sweet(c):
    a = CU['s7']; SC.tutti(c, a + .02, 36, .25, .9, 2); c.n('tbn_sus', a + .02, (48, 54), .3, .9, att=.02); t = LI['06'] + .30; SC.gliss(c, t, (60, 64, 67, 72, 76, 79, 84, 88), .035, .6, 1.); c.n('vln_sus', t + .12, (72, 76, 79), 1.25, .5, att=.12); c.n('vla_sus', t + .12, (60, 64), 1.25, .5, att=.12); c.n('vc_sus', t + .12, 48, 1.25, .5, att=.1); [c.n('glock', t + .45 + .17 * i, m_, .5, .42) for i, m_ in enumerate((84, 88, 91))]
def seehim(c): a = CU['s8']; c.n('vln_pizz', a + .10, (54, 60), .2, .8); c.n('tuba_sus', a + .10, 30, .3, .7, att=.02); t = w0('07', 2); c.n('hrn_sus', t, (54, 60, 63), .7, .66, att=.04); c.n('vln_trem', t, (78, 84), .72, .6, att=.03); c.n('vln_pizz', LI['07'] + VJ['07']['len'] + .02, (54, 60, 66), .2, .9); c.n('xylo', LI['07'] + VJ['07']['len'] + .02, 78, .1, .6)
def night(c):
    a = CU['s9'] + .10; e = .30; MIN = {69: 68, 72: 72, 77: 77, 76: 75, 74: 73}; [(c.n('glock', a + p * e, MIN[m_] + 12, .9, .34), c.n('harp', a + p * e, MIN[m_], .9, .34)) for p, m_ in BR if a + p * e < SH9 - .1]; c.n('cb_sus', a, 41, SH9 - a, .50, att=.4); c.n('vc_sus', a, (53, 56), SH9 - a, .28, att=.6); c.n('vln_trem', SH9 + .30, (85, 86, 91), END9 - SH9 - .32, .6, att=.25); c.n('vc_trem', SH9 + .30, (41, 42), END9 - SH9 - .32, .6, att=.25); c.swell(END9 + .02, .75, -7)
Q9 = [('A', scare, 0, CU['s1'], .05, -17, []), ('A', again, CU['s1'], CU['s2'], .15, -18, []), ('C', under, CU['s2'], CU['s3'], .10, -21.5, [(SH2 - .06, SH2 + .54, .05)]), ('D', lullaby, CU['s3'], hp_ - .10, .03, -20, []), ('E', notreal, hp_ - .12, CU['s4'], .10, -19, []), ('H', dark, CU['s4'], CU['s5'], .02, -20.5, []), ('F', boo, CU['s5'], CU['s7'], .10, -15.5, []), ('G', sweet, CU['s7'], CU['s8'], .15, -18, []), ('I', seehim, CU['s8'], CU['s9'], .12, -18.5, []), ('J', night, CU['s9'], END9, .0, -22, [(SH9 - .05, SH9 + .28, .05)])]
M9 = np.zeros((N9 + SR * 4, 2))
for i, (n_, f_, a, z_, ring, lv, stops) in enumerate(Q9):
    c = SC.Cue(a, z_, 20 + i, ring); f_(c); y, a0 = c.done(lv, stops=stops, verb=.24, secs=1.8, drums=3 if n_ in 'AFG' else 0); i0 = int(round(a0 * SR)); j = max(0, -i0); i0 = max(0, i0); n = min(len(y) - j, len(M9) - i0); f = min(n, int(.02 * SR)); y = y[j:j + n].copy(); y[-f:] *= np.linspace(1, 0, f)[:, None]; M9[i0:i0 + n] += y; print(n_, round(a, 2), 'peak', round(float(np.abs(y).max()), 2), flush=True)
V9, M9, X9 = V9[:N9], M9[:N9], X9[:N9]; sf.write(P9 + '/build/v.wav', V9, SR); sf.write(P9 + '/build/m.wav', M9, SR); sf.write(P9 + '/build/x.wav', X9, SR)
src = open('mixdown.py').read().replace("\nmain_()\n", "\n").replace("V, _ = sf.read('voice.wav', dtype='float32'); M, _ = sf.read('music.wav', dtype='float32'); X, _ = sf.read('fx.wav', dtype='float32');", "V, M, X = [np.asarray(q, np.float32) for q in VMX];").replace("'stems.npy'", "'/home/claude/p52/build/stems.npy'").replace("'mix.wav'", "'/home/claude/p52/build/mix.wav'").replace("e = int(.6 * SR)", "e = int(.02 * SR)")
assert 'VMX' in src; g_ = dict(VMX=(V9.mean(1), M9, X9), __name__='mixs'); exec(compile(src, 'mixs', 'exec'), g_); g_['main_']()
