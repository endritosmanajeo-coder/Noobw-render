# sound57.py - DON'T BLINK: every sound, the real orchestra and the mix in one file -> build/mix.wav
# everything is heard with his ears: when his eyes close the world gets dull, when they open again something is nearer
import sys, os
SRC56 = open('/home/claude/p56/sound56.py').read().replace('/home/claude/p56', '/home/claude/p57'); exec(compile(SRC56[SRC56.index('import sys, os'):SRC56.index('# ---------- voices, with a place')], 'head', 'exec')); BLK = TL9['blinks']; END_ = CU['s11'] + 2.52
# ---------- voices
V9 = np.zeros((N9 + SR * 4, 2)); GV = {'01': 1.10, '02': 1.15, '03': 1.05, '04': 1.10, '05': .85, '06': 1.05, '07': 1.15, '08': 1.30, '09': 1.25}; PN9 = {'05': -.25}
for k, t in LI.items():
    x = sf.read(f'{P9}/v/final_{k}.wav', dtype='float64')[0]; x = x if x.ndim == 2 else np.stack([x, x], 1); x = x * GV.get(k, 1.0); p = PN9.get(k, 0); x = x * np.array([[1 - max(0, p) * .7, 1 + min(0, p) * .7]]); i = int(t * SR); V9[i:i + len(x)] += x[:len(V9) - i]
exec(compile(SRC56[SRC56.index("b = np.zeros((N9 + SR * 4, 2)); src55"):SRC56.index('# rain and night')], 'fx', 'exec'))
def lid(k=0, d=.09, g=1.0): x = np.zeros((int(.22 * SR), 2)); a = st2(wetz(900 + k, d, 90, 1.2)); x[:len(a)] += a[:len(x)] * .8; c = st2(slip(40 + k)); x[:min(len(c), len(x))] += .5 * c[:len(x)]; return x * g
def drip(k=0): n = int(.16 * SR); t = np.arange(n) / SR; f = 900 + 1500 * (t / .05).clip(0, 1) ** 2; y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .022) + .5 * np.sin(2 * np.pi * 260 * t) * np.exp(-t / .03); return y * np.minimum(1, t / .001)
def hum(d, f=52, k=0): n = int(d * SR); t = np.arange(n) / SR; y = sum(a * np.sin(2 * np.pi * f * m * t + m) for m, a in ((1, 1), (1.012, .8), (2.01, .35), (3.02, .12))); return (y * (.8 + .2 * np.sin(2 * np.pi * .7 * t)) * np.minimum(1, t / .3) * np.minimum(1, (d - t) / .2))[:, None] * np.ones((1, 2)) / 2
def sigh(d=.7, k=0): x = nm(noise_(d, 420, 3600, 960 + k)); u = np.linspace(0, 1, len(x)); return x * (np.minimum(1, u / .10) * (1 - u) ** 1.5)[:, None]
# the clock on the wall: it stops when something is wrong
T_ = .30
while T_ < END_:
    quiet = any(a <= T_ < z for a, z in ((CU['s2'] - .1, CU['s3']), (CU['s4'] - .1, CU['s5']), (CU['s8'], CU['s9'] + .2), (CU['s10'] - .1, 99))); (None if quiet else ev(T_, tick(int(T_ * 2)), -19 if CU['s6'] < T_ < CU['s8'] else -23, .15)); T_ += .5
# room, wind in the hallway
for a, z, g in ((0, CU['s2'], -27), (CU['s2'], CU['s5'], -31), (CU['s6'], CU['s8'], -33), (CU['s8'], END_, -32)): ev(a, wind(z - a + .1, int(a * 7) % 50 + 3, 190), g, 0)
# s0 it stands at the end
ev(0, boom(33, 2.6, 3), -1.5, 0); ev(0, slam(0, 1.), -7, 0); ev(0, whoosh(.45, 3200, 160, .08, .9, 21), -12, 0); [ev(.50 + .60 * i, heart(), -11, 0) for i in range(6)]; ev(.62, creak(11, .5, 60, 100), -17, .1); ev(1.0, skinny(1, .5, 20, 34), -21, .2)
# s1 his eyes, sb closer
q = s('s1'); ev(q + .84, wetz(2, .08, 50), -25, 0); q = s('sb'); ev(q, boom(40, 1.1, 5), -9, 0); ev(q + .05, hum(1.95, 46), -17, 0); ev(q + .5, creak(13, .6, 55, 95), -15, .1); [ev(BLK[0] - .98 + x, lid(i, .06, .6), -17, 0) for i, x in enumerate((0, .38, .62))]; ev(BLK[0] - .75, whoosh(.66, 160, 2300, .97, 1., 22), -14, 0)
# the three blinks: wet, dull, open
for i, tb in enumerate(BLK): ev(tb - .11, lid(10 + i), -4.5, 0); ev(tb - .10, boom(58, .30, 30 + i), -9, 0); ev(tb + .10, lid(20 + i, .07), -9, 0)
# s2 in his door
q = BLK[0] + .09; ev(q, boom(27, 2.8, 8), -2.0, 0); ev(q, slam(1, 1.), -6, 0); ev(q + .01, crackle(3, .3), -9, 0); ev(q + .02, knock(0, 0), -7, 0); [ev(q + .42 + .10 * i, knuckle(4 + i), -11, -.6) for i in range(4)]; ev(q + .55, creak(21, .6, 70, 120), -12, -.3); ev(q + .9, giant_breath(.9, False, 3), -12, 0); ev(q + .2, skinny(4, 1.0, 16, 28), -15, .2); [ev(q + .30 + .46 * i, heart(), -9, 0) for i in range(4)]
# s3 he holds his eyes open
q = s('s3'); [ev(q + .10 + .40 * i, heart(), -9 + .4 * i, 0) for i in range(4)]; ev(q + .06, skinny(6, .9, 60, 110), -17, 0); [ev(q + .05 + .36 * i, pant(4 + i, .24), -16, 0) for i in range(4)]; ev(q + .75, drip(1), -19, -.2); ev(q + 1.10, drip(2), -18, .2); ev(q + 1.05, wetz(5, .5, 40), -17, 0); ev(BLK[1] - .75, whoosh(.66, 160, 2700, .97, 1., 23), -13, 0)
# s4 on his bed
q = BLK[1] + .09; ev(q, boom(25, 3.0, 9), -.8, 0); ev(q, slam(0, 1.), -5, 0); ev(q, thunder(2.4, 3), -10, 0); ev(q + .02, cloth(.5, 9), -9, 0); ev(q + .04, creak(31, .5, 60, 110), -9, 0); ev(q + .9, giant_breath(.8, True, 5), -13, .1); ev(q + 1.0, skinny(8, 1.2, 14, 22), -17, 0); [ev(q + .5 + .52 * i, heart(), -9, 0) for i in range(5)]; ev(q + 1.6, wetz(8, .4, 14, .7), -21, 0); ev(q + 2.05, giant_breath(.7, False, 6), -14, 0)
# s5 Mom, light
q = s('s5'); ev(q + .02, whoosh(.44, 500, 2600, .5, .9, 25), -12, 0); ev(q + .10, clack(420, .9, .10), -10, -.2); [ev(q + 1.45 + .42 * i, step(i, .45), -21, -.2) for i in range(2)]; ev(q + .5, creak(41, .3, 120, 170), -23, -.2)
# s6 nobody, s7 the drop
q = s('s6'); ev(q + .02, whoosh(.50, 2400, 300, .4, .9, 26), -13, 0); [ev(q + .55 + .7 * i, heart(), -16, 0) for i in range(2)]; ev(q + .9, cloth(.35, 14), -24, 0); q = s('s7'); ev(q + .10, sigh(.62, 1), -13, 0); ev(q + .80, drip(5), -4.5, 0); ev(q + .81, wetz(9, .09, 60), -10, 0); ev(q + .84, plink(1), -20, 0); ev(q + 1.02, creak(51, .5, 50, 90), -10.5, 0); ev(q + 1.05, skinny(12, .5, 16, 26), -14, 0)
# s8 it was above him
q = s('s8'); ev(q, whoosh(1.0, 150, 3000, .96, 1., 27), -8, 0); ev(q + .10, skinny(14, .85, 18, 60), -9, 0); ev(q + .05, rumble(1.0, 4), -13, 0); q += .96; ev(q, boom(24, 3.0, 10), -.8, 0); ev(q, slam(1, 1.), -5, 0); ev(q + .01, crackle(7, .35), -7, 0); ev(q + .03, wetz(16, .5, 34, .6), -7, 0); ev(q + .20, giant_breath(1.1, True, 9), -8, 0); ev(q + .5, skinny(16, 1.0, 14, 24), -13, 0); [ev(q + .35 + .44 * i, heart(), -9, 0) for i in range(4)]; ev(q + 1.25, drip(7), -13, .1)
# s9 one eye
q = s('s9'); [ev(q + .12 + .55 * i, heart(), -6.5, 0) for i in range(4)]; ev(q + .35, squeak(.25) * .15, -27, 0); [ev(q + x, lid(30 + i, .06, .6), -16, 0) for i, x in enumerate((.8, 1.2, 1.5))]; ev(q + 1.0, wetz(18, .7, 26), -17, 0); ev(BLK[2] - .60, whoosh(.52, 140, 1700, .97, 1., 28), -13, 0)
# s10 face to face
q = BLK[2] + .09; ev(q, boom(23, 3.0, 11), -1.5, 0); ev(q, slam(0, .8), -9, 0); ev(q + .02, wetz(20, .4, 24, .6), -12, 0); ev(q + .22, giant_breath(.70, True, 13), -9, 0); ev(q, hum(2.6, 41, 1), -15, 0); ev(LI['08'] - .08, wetz(22, .10, 50, .8), -15, 0); ev(le('08') + .02, wetz(23, .25, 30, .8), -17, 0); [ev(q + .4 + .62 * i, heart(), -11, 0) for i in range(4)]
# s11 it closes his eyes
q = s('s11'); ev(q + .05, hum(2.5, 41, 2), -16, 0); ev(q + .12, skinny(24, .85, 22, 44), -10, -.25); ev(q + .20, skinny(25, .85, 26, 48), -10, .25); [ev(q + .22 + .17 * i, knuckle(50 + i), -15, (-.3, .3)[i % 2]) for i in range(5)]; ev(q + 1.02, wetz(28, .12, 60), -13, 0); ev(q + 1.35, wetz(30, 1.1, 22, .8), -13, 0); ev(q + 1.40, skinny(27, 1.0, 34, 14), -15, 0); [ev(q + .5 + .74 * i, heart(), -9 - .5 * i, 0) for i in range(3)]
# you blinked
ev(END_ - .08, lid(41, .09), -3.5, 0); ev(END_ + .16, boom(31, .9, 21), -1.0, 0); ev(END_ + .16, slam(1, 1.), -5, 0); ev(END_ + .16, crackle(9, .2), -11, 0); ev(END_ + .40, whoosh(.46, 200, 3000, .97, 1., 31), -11, 0); X9 = b
# ---------- the music box: the six notes of my-lit-tle-po-ta-to
MBX_ = SRC56[SRC56.index('# ---------- the music box'):]; exec(compile(MBX_[:MBX_.index("for i, t in enumerate(syl(")], 'mbx', 'exec'))
a = CU['s5'] + .34; [box(a + .30 * i, LUL[i], .42, 0, .2, 0, 1.6, i) for i in range(6)]; a = le('08') + .10; [box(a + (.30 + .03 * i) * i, LUL[i], .50, -.12 * i, 1.0 + .5 * i, 0, 1.7, i) for i in range(5)]; a = CU['s11'] + 1.0; [box(a + (.27 + .05 * i) * i, LUL[i] - (1 if i > 2 else 0), .46, -.25 * i - .1, 2.0 + .8 * i, 0, 1.6, i + 7) for i in range(5)]
# ---------- the orchestra
def open_(c):
    z = CU['s1']; c.n('piano', 0, (22, 26, 33, 38), 1.6, .95); c.n('cb_sus', 0, 26, z, .9, att=.02); c.n('tbn_sus', 0, (37, 38, 43), .8, .7, att=.02); c.n('vc_trem', 0, (38, 39), z, .45, att=.05); c.n('vln_trem', 0, (86, 87, 92), .9, .75, att=.01); c.n('vln_sus', .7, (92, 93), z - .7, .22, att=.5)
def rule_(c): a, m, z = CU['s1'], CU['sb'], BLK[0] - .10; c.n('vln_sus', a, (92, 93), m - a, .22, att=.05); [c.n('vln_pizz', a + .10 + .22 * i, (57, 58, 57, 61)[i % 4], .1, .34) for i in range(4)]; c.n('cb_sus', m, 25, z - m, .7, att=.3); c.n('vc_trem', m, (37, 38, 43), z - m, .5, att=.8); n = 6; q = (z - m) / n; [c.n('vln_trem', m + q * i, (74 + 2 * i, 75 + 2 * i, 80 + 2 * i), q * 1.05, .34 + .09 * i, att=.02) for i in range(n)]; c.n('hrn_sus', z - .8, (43, 44, 49), .8, .55, att=.7)
def door_(c):
    a, m, z = BLK[0] + .09, CU['s3'], BLK[1] - .10; SC.tutti(c, a, 23, .9, 1., 5); c.n('tbn_sus', a, (35, 41, 42), 1.0, 1., att=.02); c.n('tpt_sus', a, (73, 74, 80), .8, .85, att=.02); c.n('vln_trem', a, (90, 91, 96), 1.0, .95, att=.01); c.n('cb_sus', a, 23, m - a, .9, att=.02); c.n('vc_trem', a + .7, (35, 36, 41), m - a - .7, .55, att=.3); c.n('vln_sus', a + .8, (93, 94), m - a - .8, .24, att=.3)
    n = 8; q = (z - m) / n; [(c.n('vln_trem', m + q * i, (76 + 2 * i, 77 + 2 * i, 82 + 2 * i), q * 1.05, .42 + .07 * i, att=.02), c.n('cb_sus', m + q * i, 25 + i // 3, q * .6, .55 + .05 * i, att=.01)) for i in range(n)]; c.n('hrn_sus', m + .5, (44, 45, 50), z - m - .5, .7, att=.9)
def bed_(c): a, z = BLK[1] + .09, CU['s5']; SC.tutti(c, a, 22, .8, 1., 5); c.n('tbn_sus', a, (34, 40, 41), .9, 1., att=.02); c.n('tuba_sus', a, 22, 1.0, 1., att=.02); c.n('tpt_sus', a, (74, 75, 81), .6, .95, att=.02); c.n('vln_trem', a, (91, 92, 97, 98), .8, 1., att=.01); [c.war(a + .15 * i, .95 - .2 * i, i) for i in range(3)]; c.n('cb_sus', a, 22, z - a, .75, att=.02); c.n('vln_sus', a + .8, (95, 96), z - a - .8, .20, att=.3); c.n('vla_sus', w0('04', 1) - .1, (56, 57), z - w0('04', 1), .26, att=.4)
def warm_(c): a, z = CU['s5'], CU['s6']; c.n('vc_sus', a + .05, (45, 52), z - a, .44, att=.12); c.n('vla_sus', a + .05, (60, 64), z - a, .42, att=.12); c.n('vln_sus', a + .1, (69, 72, 76), z - a - .1, .34, att=.2); c.n('harp', a + .05, (57, 64, 69, 76), 1.6, .4)
def gone_(c): a, z = CU['s6'], CU['s7'] + .78; c.n('vln_sus', a + .35, 91, CU['s7'] - a - .3, .14, att=.6); c.n('vla_sus', CU['s7'] + .05, (57, 60, 64), .70, .26, att=.2); c.n('harp', CU['s7'] + .10, (57, 64, 69), .7, .3)
def above_(c):
    a, h, z = CU['s7'] + 1.0, CU['s8'] + .96, CU['s9']; c.n('vln_sus', a, (93, 94), CU['s8'] - a + .1, .20, att=.3); n = 8; q = (h - CU['s8']) / n; [(c.n('vln_trem', CU['s8'] + q * i, (70 + 3 * i, 71 + 3 * i, 76 + 3 * i), q * 1.05, .45 + .06 * i, att=.01), c.n('hrn_stac', CU['s8'] + q * i, (44 + 2 * i, 45 + 2 * i), .1, .5 + .06 * i) if i % 2 == 0 else None) for i in range(n)]; c.n('tpt_sus', h - .7, (62, 63, 68), .68, .7, att=.6); c.swell(h, .8, -6)
    SC.tutti(c, h, 23, 1.1, 1., 5); c.n('tbn_sus', h, (35, 41, 47), 1.2, 1., att=.02); c.n('hrn_sus', h, (47, 53, 59), 1.2, 1., att=.02); c.n('tpt_sus', h, (77, 78, 84), .9, 1., att=.02); c.n('vln_trem', h, (91, 92, 97, 98), 1.3, 1., att=.01); [c.war(h + .15 * i, 1. - .15 * i, i) for i in range(5)]; c.n('cb_sus', h, 23, z - h, .9, att=.02); c.n('vc_trem', h + 1.0, (35, 36, 41), z - h - 1.0, .5, att=.2)
def eye_(c): a, z = CU['s9'], BLK[2] - .10; c.n('vln_sus', a, (95, 96), z - a, .22, att=.05); [c.n('cb_sus', a + .12 + .55 * i, 23, .2, .8, att=.01) for i in range(4)]; n = 5; q = .9 / n; [c.n('vln_trem', z - .9 + q * i, (84 + 2 * i, 85 + 2 * i, 90 + 2 * i), q * 1.05, .28 + .09 * i, att=.02) for i in range(n)]
def face_(c): a, z = BLK[2] + .09, CU['s11'] + .2; c.n('piano', a, (21, 22, 27, 33), 2.0, 1.); c.n('tuba_sus', a, 22, 1.6, .9, att=.02); c.n('tbn_sus', a, (34, 35, 40), 1.0, .85, att=.02); c.n('vln_trem', a, (91, 92, 97), .55, .85, att=.01); c.n('cb_sus', a, 22, z - a, .85, att=.02); c.n('vc_trem', a + .6, (34, 35), z - a - .6, .36, att=.3); c.war(a, 1., 0); c.war(a + .17, .7, 1)
def sleep_(c): a, z = CU['s11'] + .1, END_ - .05; c.n('cb_sus', a, 22, z - a, .6, att=.3); c.n('vln_sus', a, (93, 94), 1.2, .16, att=.5); c.n('vc_trem', a + .8, (34, 35, 40), z - a - .8, .42, att=.9); c.n('vln_trem', a + 1.3, (82, 83), z - a - 1.3, .30, att=.9)
def blinked(c): t = END_ + .16; SC.tutti(c, t, 23, .55, 1., 5); c.n('vln_trem', t, (91, 92, 97, 98), .5, 1., att=.01); c.n('tpt_sus', t, (73, 74, 80), .45, .95, att=.01); c.n('tbn_sus', t, (35, 41, 42), .55, 1., att=.01); [c.war(t + .13 * i, 1. - .1 * i, i) for i in range(3)]
Q9 = [('A', open_, 0, CU['s1'], .05, -11.0), ('B', rule_, CU['s1'], BLK[0] - .08, .02, -17.0), ('C', door_, BLK[0] + .05, BLK[1] - .08, .02, -13.0), ('D', bed_, BLK[1] + .05, CU['s5'] + .05, .05, -14.0), ('E', warm_, CU['s5'], CU['s6'] + .05, .15, -20.0), ('F', gone_, CU['s6'], CU['s7'] + .80, .0, -25.0), ('G', above_, CU['s7'] + .9, CU['s9'], .05, -12.5), ('H', eye_, CU['s9'], BLK[2] - .08, .02, -18.0), ('I', face_, BLK[2] + .05, CU['s11'] + .25, .1, -14.5), ('J', sleep_, CU['s11'] + .05, END_, .05, -20.0), ('K', blinked, END_ + .10, END9, .0, -11.5)]
M9 = np.zeros((N9 + SR * 4, 2)); LAST56 = SRC56[SRC56.index("for i, (n_, f_, a, z_, ring, lv) in enumerate(Q9):"):]
LAST56 = LAST56.replace("drums=3 if n_ in 'EFKLNTV' else 0", "drums=3 if n_ in 'CDGK' else 0")
# his ears: closed eyes make everything dull
def dull(x):
    t = np.arange(len(x)) / SR; k = np.zeros(len(x))
    for tb in BLK: k = np.maximum(k, np.clip((t - tb + .12) / .06, 0, 1) * np.clip((tb + .11 - t) / .03, 0, 1))
    u = np.clip((t - CU['s11'] - 1.35) / 1.15, 0, 1); k = np.maximum(k, u ** 1.5 * .96 * (t < END_ + .14)); return x * (1 - k[:, None]) + lowpass(x, 320) * k[:, None] * 1.25
LAST56 = LAST56.replace("V9, M9, X9 = V9[:N9], M9[:N9], X9[:N9];", "V9, M9, X9 = V9[:N9], dull(M9[:N9]), dull(X9[:N9]);"); exec(compile(LAST56, 'mixit', 'exec'))
