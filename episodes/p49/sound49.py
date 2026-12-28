# sound49.py - WHEN MOM CALLS THE MONSTER'S MOM: every sound, the real orchestra and the mix in one file -> build/mix.wav
import sys, os, json, numpy as np, soundfile as sf
sys.argv = ['x']; os.chdir('/home/claude/p48'); q_ = open('ffx.py').read(); exec(compile(q_[:q_.index('# ================= 1. the roof')], 'ffx', 'exec'))
import re; _s4 = open('/home/claude/p44/sound4.py').read()
for f_ in ('glass', 'grind', 'groan'): exec(compile(re.search(r'^def ' + f_ + r'\(.*?(?=^\S)', _s4, re.S | re.M).group(0), f_, 'exec'), globals())
import importlib.util as iu; sp_ = iu.spec_from_file_location('score', '/home/claude/p48/score.py'); SC = iu.module_from_spec(sp_); sp_.loader.exec_module(SC)
P9 = '/home/claude/p49'; TL9 = json.load(open(P9 + '/build/timeline.json')); CU, DU, LI, END9 = TL9['cuts'], TL9['dur'], TL9['lines'], TL9['end']; VJ = json.load(open(P9 + '/build/voices.json'))['lines']; N9 = int(round(END9 * SR))
w0 = lambda k, i: LI[k] + VJ[k]['words'][i]['start']; le = lambda k: LI[k] + VJ[k]['len']; s = lambda k, q=0.: CU[k] + q; e_ = lambda k, q=0.: CU[k] + DU[k] + q
# ---------- voices
V9 = np.zeros((N9 + SR * 3, 2)); GV = {'20': 1.0, '21': .55, '22': 1.0, '12': .8, '15': 1.1, '08': 1.35, '09': 1.15}
for k, t in LI.items():
    x = sf.read(f'{P9}/v/final_{k}.wav', dtype='float64')[0]; x = x if x.ndim == 2 else np.stack([x, x], 1); x = x * GV.get(k, 1.0); stop = {'20': e_('s0', -.16), '21': e_('s0', -.20), '22': e_('s4', .05), '12': e_('s11', .10)}.get(k)
    if stop: n = int((stop - t) * SR); x = x[:n].copy(); f = min(len(x), int(.06 * SR)); x[-f:] *= np.linspace(1, 0, f)[:, None]
    i = int(t * SR); V9[i:i + len(x)] += x[:len(V9) - i]
# ---------- effects
b = np.zeros((N9 + SR * 4, 2))
def ev(t, x, g=0., p=0., stop=None):
    x = np.asarray(x, float); x = np.stack([x, x], 1) if x.ndim == 1 else x
    if stop: n = max(400, int((stop - t) * SR)); x = x[:n].copy(); f = min(len(x), int(.05 * SR)); x[-f:] *= np.linspace(1, 0, f)[:, None]
    PU_(t, x, g, p)
ev(0.0, boom(46, 1.6, 3), -5, 0, e_('s0', -.14)); ev(0.0, groan(1, .42, 1.6), -9, -.2, e_('s0', -.14)); ev(0.0, giant_breath(1.5, True, 2), -8, .1, e_('s0', -.10)); ev(.02, whoosh(.5, 300, 2600, .3, 1.0, 5), -9, .3); ev(.05, cloth(.5, 3), -15, .4)
t = s('s1'); [ev(t + .18 + i * .13, chirp(i), -27, .5) for i in range(2)]; hw = w0('01', 4); ev(hw - .40, relay(1), -17, -.4); ev(hw - .30, relay(2), -18, -.3); ev(hw - .22, whoosh(.2, 500, 1800, .7, .8, 8), -20, -.3); ev(hw + .0, spring(1), -5, .1); ev(hw + .14, spring(2), -13, .15); ev(hw + .27, spring(3), -20, .2)
ev(s('s2', .02), pop(520), -21, .2); ev(s('s2', .72), pop(760), -23, .2); a3 = le('04'); [ev(a3 + .16 + i * .10 + .22 * (i > 2), chirp(i), -21, -.5 + .2 * (i % 2)) for i in range(6)]; ev(LI['04'] + .05, pop(900), -22, .3)
r2 = LI['22']; ev(r2 - .30, giant_breath(.34, False, 4), -12, -.2); ev(r2 - .03, boom(50, 1.4, 7), -4, 0, e_('s4', .03)); ev(r2 - .03, groan(2, .45, 1.4), -9, -.2, e_('s4', .02)); ev(r2 - .02, whoosh(.5, 300, 3000, .3, 1.0, 11), -8, .2); ev(r2 + .02, giant_breath(1.0, True, 6), -9, .2, e_('s4', .02))
d = s('s5'); ev(d - .12, slam(1, .8), -9, -.4); ev(d - .06, groan(0, .9, .6), -20, -.4); ev(d + .02, hum(DU['s5'] + DU['s6'], 100, 3), -39, -.5); [ev(d + .10 + i * .30, step(i, .5), -24, -.4) for i in range(2)]; [ev(d + .30 + i * .66, relay(3 + i), -36, -.3) for i in range(3)]
ev(s('s6', .02), whoosh(.26, 400, 2600, .6, .9, 12), -14, -.1); ev(s('s6', .20), pop(1100), -17, 0); ev(s('s7', .02), cloth(.25, 7), -22, .2); ev(s('s7', .18), clink(), -20, .3); ev(s('s7', .26), hum(1.1, 180, 5), -40, .3)
ta = w0('09', 1); [ev(ta - 1.02 + i * .34, heart(.8 + .1 * i), -9 + i, 0) for i in range(3)]; ev(ta - .06, pop(170), -9, .3); ev(ta - .10, boom(36, 2.2, 9), -7, .1); ev(ta + .0, grind(.5, 4, .6), -22, .4); ev(ta + .30, relay(5), -17, -.2); ev(ta + .42, relay(6), -18, -.2)
m = s('s9'); ev(m + .02, whoosh(.24, 600, 4200, .5, .9, 15), -11, 0); ev(m + .30, knock(1, 1), -13, .3); ev(m + .42, knock(2, 1), -18, .3); ev(m + .50, clink(), -16, .3)
tn = w0('11', 1); ev(s('s10', .0), wind(1.6, 5, 380), -27, .5); ev(tn - .19, grind(.16, 7, 1.4), -12, .5); ev(tn - .05, slam(2, 1.0), -4, .5); ev(tn + .02, boom(44, 1.6, 12), -4, .2); ev(tn + .05, glass(2, .6), -19, .5); ev(tn + .02, giant_breath(.9, True, 9), -13, .3); ev(s('s10', .01), boom(52, .9, 14), -10, .3)
g = s('s11'); ev(g + .0, chew(1), -9, .1); ev(g + .02, cloth(.4, 9), -14, .1); ev(g + .06, whoosh(.36, 250, 1100, .8, .9, 21), -13, .1); [ev(g + .36 + i * .24, relay(7 + i), -21, -.2 + .4 * (i % 2)) for i in range(3)]; fl = e_('s11', -.46); ev(fl, whoosh(.46, 300, 6000, .85, 1.0, 25), -4, .5); ev(fl + .30, cloth(.5, 12), -11, .6); ev(fl + .34, slam(0, .5), -14, .7)
h = s('s12'); ev(h + .10, far(boom(48, 1.0, 17), .8), -13, .6); ev(h + .02, whoosh(.24, 300, 1500, .6, .9, 27), -15, .4); hq = w0('13', 2); shim(hq, hq + .9, -24, 12, 31, 2200, 5200); wk = e_('s12', -.49); ev(wk, bell_(.9), -15, .3); ev(h + .2, wind(1.8, 8, 420), -34, .6)
z = s('s13'); [ev(z + i * .16, step(i, .4), -24, -.5) for i in range(2)]; off = e_('s13', -.13); ev(off, relay(9), -9, -.4); ev(off + .01, knock(3, 0), -22, -.4)
q = s('s14'); nite(q - .1, END9 + .2, -31, 5); [ev(q + .24 + i * .15, relay(10 + i), -24 + i, -.4) for i in range(3)]; ev(q + .20, groan(4, 1.3, .7), -27, -.4); ev(END9 - .12, giant_breath(.3, False, 11), -17, -.2); X9 = b
# ---------- music: small talk between a monster and a kid, a very cool Mom, a very big Mom
def mA(c): c.n('tbn_sus', 0, (26, 33, 39), 1.3, 1., att=.02); c.n('tuba_sus', 0, 26, 1.3, 1., att=.02); c.n('vln_trem', 0, (82, 83, 89, 90), 1.3, 1., att=.02); c.n('vc_trem', 0, (38, 39), 1.3, 1., att=.02); SC.tutti(c, .0, 26, .5, 1., 3)
def talk_(c):
    e = .215; t0 = CU['s1'] + .06
    [c.n('vln_pizz', t0 + .02 + i * e * 2, m_, .3, .42) for i, m_ in enumerate((57, 60, 63))]; c.n('bsn_stac', t0, 38, .2, .5); c.n('bsn_stac', t0 + 4 * e, 37, .2, .5)
    c.n('xylo', w0('01', 4) + .02, (84, 90), .2, .6); t = CU['s2'] + .02                         # oom pah, a shy little dance in F
    for i, (lo, up) in enumerate(((41, (60, 65)), (36, (60, 64)), (41, (60, 65)), (38, (57, 65)), (34, (58, 65)), (36, (58, 64)), (41, (60, 65)))):
        u = t + i * 2 * e * 1.16
        if u > le('04') + .12: break
        c.n('bsn_stac', u, lo, .16, .62); c.n('harp', u, lo + 12, .5, .30); c.n('vln_pizz', u + e * 1.16, up, .2, .42)
    M_ = ((0, 77), (1, 76), (2, 77), (3, 81), (5, 79), (6, 77), (7, 74), (8, 76), (9, 77))
    for i, m_ in M_:
        u = t + i * e * 1.16 + .0
        if u < le('04') + .05: c.n('cl_stac', u, m_, .16, .55); c.n('glock', u, m_, .3, .16)
def mC(c): t = CU['s4']; r = LI['22']; c.n('bsn_stac', t + .10, 41, .2, .6); c.n('bsn_stac', t + .42, 40, .2, .6); c.swell(r, .5, -8); c.n('tbn_sus', r, (26, 33, 39), .9, 1., att=.02); c.n('tuba_sus', r, 26, .9, 1., att=.02); c.n('vln_trem', r, (82, 83, 89, 90), .9, 1., att=.02); SC.tutti(c, r, 26, .5, 1., 3)
def cool(c):
    e = .232; t = CU['s5'] + .10; BL_ = (38, 41, 43, 44, 45, 48, 45, 43, 38, 36, 33, 36, 38, 41, 43, 44, 45)
    for i, m_ in enumerate(BL_):
        u = t + i * e
        if u > CU['s7'] - .05: break
        c.n('harp', u, m_, .32, .85); c.n('bsn_stac', u, m_ - 0, .14, .30)
        if i % 2: c.put(u, snap_(), -9, .35 * (-1) ** (i // 2))
    [c.n('hrn_stac', t + i * e, (57, 60, 63), .12, .34) for i in (3, 7, 11)]; c.n('xylo', CU['s6'] + .20, 86, .2, .35)
def mE(c): c.n('vln_trem', CU['s7'] + .02, (86, 87), 1.3, .30, att=.25); c.n('vln_pizz', LI['08'] + .30, 63, .3, .4); c.n('vln_pizz', LI['08'] + .62, 69, .3, .45)
def mF(c): t = CU['s8']; c.n('cb_sus', t, 26, ta - t - .10, .55, att=.4); c.n('vc_trem', t + .5, (38, 39), ta - t - .62, .5, att=.7); c.n('vln_trem', t + 1.0, (80, 81), ta - t - 1.12, .45, att=.6); c.swell(ta - .10, 1.1, -11); SC.tutti(c, ta - .09, 26, .9, .9, 3); c.n('tbn_sus', ta, (38, 44, 50), 1.1, 1., att=.03); c.n('hrn_sus', ta + .02, (50, 56, 62), 1.1, 1., att=.05); c.n('tuba_sus', ta, 26, 1.1, 1., att=.03); c.n('vln_trem', ta, (74, 80, 86), 1.1, .9, att=.05)
def mG(c): t = CU['s9']; [c.n('xylo', t + .02 + i * .045, m_, .1, .7) for i, m_ in enumerate((74, 77, 80, 83, 86, 89, 92))]; c.n('vln_trem', t + .3, (92, 93), .75, .8, att=.03); c.n('tpt_stac', t + .32, (74, 80), .15, .9)
def mH(c): a = w0('11', 0); SC.tutti(c, a, 34, .55, .95, 4); c.n('tbn_sus', a, (46, 50, 53), .6, .95, att=.02); c.swell(tn, .45, -8); SC.tutti(c, tn, 26, 1.0, 1., 3); c.n('tbn_sus', tn, (38, 45, 50), .8, 1., att=.02); c.n('hrn_sus', tn, (53, 57, 62), .8, 1., att=.03); c.n('tuba_sus', tn, 26, .8, 1., att=.02)
def chase(c):
    t = CU['s11'] + .02; n = int((fl + .34 - t) / .085); S_ = (62, 64, 65, 67, 69, 70, 73, 74)
    for i in range(n): m_ = S_[i % 8] + 12 * min(2, i // 8); c.sp('vln_sus', t + i * .085, m_, .55 + .02 * i); (c.n('bsn_stac', t + i * .085, 38 if i % 4 == 0 else 45, .1, .7) if i % 2 == 0 else None); (c.war(t + i * .085, .6, i) if i % 4 == 0 else None)
    c.swell(fl + .36, .5, -5); c.drum('crash', fl + .36, -9) if False else None; c.n('tpt_stac', fl + .36, (74, 77, 81), .15, .8); c.n('xylo', fl + .36, (86, 93), .2, .7)
def sweet(c):
    t = CU['s12'] + .12; c.n('harp', t, 41, 1.6, .6); [c.n('harp', t + i * .055, m_, 1.2, .5) for i, m_ in enumerate((53, 57, 60, 65, 69, 72, 77, 81, 84))]; c.n('vc_sus', t, 41, .95, .5, att=.15); c.n('vla_sus', t, (57, 60), .95, .45, att=.2); c.n('vln_sus', t + .30, 84, .50, .62, att=.12); c.n('vln_sus', t + .78, 81, .28, .58, att=.08); c.n('vln_sus', t + 1.04, 82, .30, .58, att=.08); c.n('vln_sus', t + 1.32, 81, .75, .6, att=.08); c.n('vc_sus', t + .95, 36, .95, .5, att=.12); c.n('vla_sus', t + .95, (58, 64), .95, .45, att=.12); [c.n('glock', t + .30 + i * .24, m_, .5, .28) for i, m_ in enumerate((84, 89, 93, 89, 91, 93))]
def bedtime(c): t = CU['s13'] + .05; [c.n(i_, t + k_ * .26, m_, .6, v_) for k_, m_ in enumerate((77, 76, 74, 72)) for i_, v_ in (('glock', .28), ('harp', .5))]; c.n('harp', t, 41, 1., .5)
def sneaky(c): t = CU['s14'] + .22; [c.n('vln_pizz', t + k_ * .30, m_, .25, .5 + .05 * k_) for k_, m_ in enumerate((57, 58, 60, 63, 64))]; [c.n('bsn_stac', t + k_ * .60, m_, .15, .5) for k_, m_ in enumerate((38, 39, 40))]; c.n('cb_sus', END9 - .50, 26, .46, .7, att=.35)
Q9 = [('A', mA, 0, e_('s0'), .05, -15.5, [(e_('s0', -.30), e_('s0', .4), .04)]), ('B', talk_, s('s1'), s('s4'), .5, -23, []), ('C', mC, s('s4'), s('s5'), .1, -17, [(s('s5', -.04), s('s5', .5), .05)]), ('D', cool, s('s5'), s('s7'), .35, -21, [(s('s7', .02), s('s7', .8), .12)]), ('E', mE, s('s7'), s('s8'), .4, -28, []), ('F', mF, s('s8'), s('s9'), .2, -19.5, []), ('G', mG, s('s9'), s('s10'), .15, -18.5, []), ('H', mH, s('s10'), s('s11'), .3, -16, []), ('I', chase, s('s11'), s('s12'), .5, -18, []), ('J', sweet, s('s12'), s('s13'), .7, -20.5, []), ('K', bedtime, s('s13'), s('s14'), .4, -24, [(off, off + .9, .05)]), ('L', sneaky, s('s14'), END9, .0, -24, [])]
M9 = np.zeros((N9 + SR * 4, 2))
for i, (n_, f_, a, z_, ring, lv, stops) in enumerate(Q9):
    c = SC.Cue(a, z_, 20 + i, ring); f_(c); y, a0 = c.done(lv, stops=stops, verb=.24, secs=1.8, drums=3 if n_ in 'ACFH' else 0); i0 = int(round(a0 * SR)); j = max(0, -i0); i0 = max(0, i0); n = min(len(y) - j, len(M9) - i0); f = min(n, int(.02 * SR)); y = y[j:j + n].copy(); y[-f:] *= np.linspace(1, 0, f)[:, None]; M9[i0:i0 + n] += y; print(n_, round(a, 2), 'peak', round(float(np.abs(y).max()), 2), flush=True)
V9, M9, X9 = V9[:N9], M9[:N9], X9[:N9]; sf.write(P9 + '/build/v.wav', V9, SR); sf.write(P9 + '/build/m.wav', M9, SR); sf.write(P9 + '/build/x.wav', X9, SR)
src = open('mixdown.py').read().replace("\nmain_()\n", "\n").replace("V, _ = sf.read('voice.wav', dtype='float32'); M, _ = sf.read('music.wav', dtype='float32'); X, _ = sf.read('fx.wav', dtype='float32');", "V, M, X = [np.asarray(q, np.float32) for q in VMX];").replace("'stems.npy'", "'/home/claude/p49/build/stems.npy'").replace("'mix.wav'", "'/home/claude/p49/build/mix.wav'").replace("e = int(.6 * SR)", "e = int(.02 * SR)")
assert 'VMX' in src; g_ = dict(VMX=(V9.mean(1), M9, X9), __name__='mixs'); exec(compile(src, 'mixs', 'exec'), g_); g_['main_']()
