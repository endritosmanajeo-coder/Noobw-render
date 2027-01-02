# sound58.py - MONSTERS TELL SCARY STORIES: every sound, the real orchestra and the mix in one file -> build/mix.wav
# above them somebody snores. It stops when the story says "mom". After the boy says "I have school tomorrow" there is nothing at all for a moment.
import sys, os
SRC56 = open('/home/claude/p56/sound56.py').read().replace('/home/claude/p56', '/home/claude/p58'); exec(compile(SRC56[SRC56.index('import sys, os'):SRC56.index('# ---------- voices, with a place')], 'head', 'exec'))
# ---------- voices
V9 = np.zeros((N9 + SR * 4, 2)); GV = {'03': 1.05, '05': 1.05, '07': 1.0, '12': 1.05, '13': .88, '14': 1.12, '16': 1.08, '18': 1.20}; PN9 = {'07': -.35, '08': .35, '14': .25, '16': -.15}
for k, t in LI.items():
    x = sf.read(f'{P9}/v/final_{k}.wav', dtype='float64')[0]; x = x if x.ndim == 2 else np.stack([x, x], 1); x = x * GV.get(k, 1.0); p = PN9.get(k, 0); x = x * np.array([[1 - max(0, p) * .7, 1 + min(0, p) * .7]]); i = int(t * SR); V9[i:i + len(x)] += x[:len(V9) - i]
exec(compile(SRC56[SRC56.index("b = np.zeros((N9 + SR * 4, 2)); src55"):SRC56.index('# rain and night')], 'fx', 'exec'))
_s57 = open('/home/claude/p57/sound57.py').read(); exec(compile(_s57[_s57.index('def lid(k=0'):_s57.index('# the clock on the wall')], 'fx57', 'exec'))
def gasp(d=.42, k=0): x = nm(noise_(d, 900, 5200, 970 + k)); u = np.linspace(0, 1, len(x)); return x * ((u ** .6) * (1 - u) ** .35)[:, None]
def flick(k=0): x = np.zeros(int(.10 * SR)); a = clack(470 + k, .8, .03); x[:len(a)] += a[:len(x)]; return x
def rattle(k=0, n=9, d=.5):
    """loose bones"""
    r = np.random.default_rng(7000 + k); y = np.zeros(int((d + .3) * SR))
    for t in np.sort(r.uniform(0, d, n)): a = clack(560 + int(r.integers(0, 40)), r.uniform(.9, 1.7), .05); i = int(t * SR); m = min(len(a), len(y) - i); y[i:i + m] += a[:m] * r.uniform(.3, 1)
    return nm(y)
MOMT, HEAD = w0('10', 3), w0('17', 9) + .30; q = s('s10')
# ---------- the night, and somebody who sleeps above them
for a, z, g in ((0, CU['s11'], -31), (CU['s13'], CU['s16'], -33), (CU['s16'], CU['s17'], -34), (CU['s17'], END9, -27)): ev(a, wind(z - a + .1, int(a * 7) % 50 + 5, 190), g, 0)
T_, j_ = -.10, 0
while T_ < MOMT - .9:
    near = CU['s1'] - .3 < T_ + .5 < CU['s2']; g_ = -11.5 if near else -18.5; x = snore(1.05, j_ % 5); x = x if T_ >= 0 else x[int(.10 * SR):]; ev(max(0, T_), x, g_, -.1); ev(max(0, T_) + 1.02, sigh(.72, j_ % 4), g_ - 5, .1); (ev(max(0, T_) + .35, creak(100 + j_, .35, 70, 110), g_ - 4, .15) if near or j_ % 3 == 1 else None); T_ += 1.9; j_ += 1
# s0 it opens its mouth
ev(0, boom(36, 1.9, 3), -5, 0); ev(0, flick(1), -13, .1); ev(.05, skinny(1, .50, 18, 46), -9, 0); ev(.10, wetz(2, .45, 34, .7), -10, 0); ev(.44, knuckle(3), -12, 0); ev(.47, lid(1, .07), -7, 0); ev(.50, plink(1), -17, 0); ev(1.2, skinny(2, .5, 20, 30), -21, 0)
# s1 they look up, dust falls, s2
q = s('s1'); ev(q + .25, creak(21, .7, 55, 105), -11, .1); [ev(q + .5 + .09 * i, rattle(i, 2, .05), -27, (-.3, .3)[i % 2]) for i in range(4)]; ev(q + .15, cloth(.6, 4), -19, -.3); q = s('s2'); ev(q, skinny(4, .4, 20, 34), -18, 0); ev(w0('02', 4) + .55, wetz(5, .10, 50), -18, 0)
# s3 fifteen eyes
q = s('s3'); ev(q + .02, whoosh(.25, 500, 2400, .5, .7, 21), -15, 0); [ev(q + .06 + .035 * i, lid(10 + i, .05, .6), -13 - .4 * i, (-.5, .5, .1)[i % 3]) for i in range(9)]; ev(q + .10, boom(52, .5, 7), -11, 0)
# s4 it closes them
q = s('s4'); ev(q, skinny(6, .4, 22, 34), -18, 0); ev(w0('04', 3), lid(21, .10), -6, 0); ev(w0('04', 3) + .02, wetz(7, .16, 50), -11, 0); ev(e_('s4', -.12), lid(22, .06), -11, 0)
# s5 no lids
q = s('s5'); ev(q + .01, gasp(.30, 1), -12, -.1); ev(q + .10, boom(50, .5, 8), -12, 0); [ev(q + .42 + .12 * i, knuckle(8 + i), -16, (-.5, .5)[i % 2]) for i in range(6)]; ev(q + .8, skinny(8, .6, 24, 40), -15, 0)
# s6 bones
q = s('s6'); ev(q, skinny(10, .4, 20, 32), -18, 0); ev(w0('06', 1), rattle(11, 6, .30), -17, .2); ev(w0('06', 5) + .1, wetz(9, .25, 30, .7), -18, 0)
# s7 two skulls
q = s('s7'); ev(q + .02, rattle(13, 10, .30), -11, -.35); ev(LI['08'] - .05, rattle(14, 9, .30), -12, .35); [ev(LI['08'] + .9 + .11 * i, clack(570 + i, 1.1, .05), -16, .35) for i in range(5)]
# s8 the tall one
q = s('s8'); ev(q + .02, creak(31, .5, 60, 95), -15, 0); ev(q + .02, hum(2.4, 40, 2), -24, 0); [ev(LI['09'] + x, clack(580 + i, .7, .06), -19, 0) for i, x in enumerate((.40, .95, 1.46, 1.86))]
# s9 its ... mom
q = s('s9'); ev(q, skinny(12, .4, 18, 30), -17, 0); [ev(q + .30 + .46 * i, heart(), -13 + i, 0) for i in range(3)]; ev(MOMT - .62, whoosh(.56, 140, 1500, .97, 1., 22), -14, 0); ev(MOMT, boom(26, 2.6, 10), -1.5, 0); ev(MOMT + .01, slam(0, .8), -10, 0); [ev(MOMT + x, flick(20 + i), -13 - i, .1) for i, x in enumerate((.02, .15, .28, .42, .56))]; ev(MOMT + .05, crackle(4, .25), -19, .1)
# s10 gasp, s11 nothing. Then a boy
q = s('s10'); [ev(q + .01 + .03 * i, gasp(.40, 3 + i), -10 - i, p_) for i, p_ in enumerate((-.5, .5, 0))]; ev(q + .06, rattle(21, 7, .25), -17, .4); ev(LI['11'] - .25, giant_breath(.3, True, 7), -20, 0); ev(le('11') - .05, skinny(15, .4, 20, 30), -21, 0)
q = s('s11'); ev(q + .28, cloth(.40, 11), -11, -.25); ev(q + .30, whoosh(.34, 700, 260, .4, .7, 24), -17, -.25); ev(q + .36, creak(41, .30, 130, 190), -13, -.2); ev(q + .72, squeak(.20) * .2, -24, -.2)
# s12 five screams
d5 = DU['s12'] / 5; q = s('s12'); [(ev(q + d5 * i, slam(i % 2, 1.), -8, 0), ev(q + d5 * i, boom(58 - 4 * i, .4, 30 + i), -6, 0)) for i in range(5)]; ev(q, rattle(31, 9, .2), -10, 0); ev(q + d5, wetz(31, .2, 50), -13, 0); ev(q + 2 * d5, knuckle(33), -10, 0); ev(q + 3 * d5, wetz(33, .2, 30, .6), -10, 0); ev(q + 4 * d5, clack(590, .6, .15), -9, 0)
# s13 the door
q = s('s13'); ev(q + .02, clack(420, .5, .2), -8, .5); ev(q + .05, slam(1, 1.), -4, .5); ev(q + .05, boom(34, 1.6, 12), -4, .2); ev(q + .10, squeak(.3) * .2, -24, .5); [ev(le('14') - .25 + .40 * i, heart(), -11, 0) for i in range(2)]
# s14 click. Dark. Scoot over
q = s('s14'); ev(q - .02, flick(40), -5, 0); ev(q, clack(440, .5, .12), -11, 0); [(ev(q + x, knock(i % 2, 0), g_, p_), ev(q + x, cloth(.22, 50 + i), g_ - 3, p_)) for i, (x, g_, p_) in enumerate(((.20, -9, .4), (.34, -14, -.3), (.78, -8, .3), (.92, -13, -.4), (1.06, -16, .2)))]; ev(q + .24, rattle(41, 8, .3), -14, .4); ev(q + .80, rattle(42, 8, .25), -14, .4); ev(q + .82, wetz(41, .18, 30), -19, -.5); ev(q + .30, boom(66, .3, 41), -13, 0)
# s15 the slippers
q = s('s15'); [(ev(q + x, step(i, .9), g_, p_), ev(q + x + .01, cloth(.10, 60 + i), g_ - 6, p_)) for i, (x, g_, p_) in enumerate(((.10, -12, -.5), (.32, -11, -.4), (.54, -10, -.3), (.74, -11, -.25)))]; [ev(q + .16 + .52 * i, heart(), -13, 0) for i in range(2)]; tb = le('16') + .05; [ev(tb + .045 * i, lid(50 + i, .045, .5), -13 - .35 * i, .6 - .09 * i) for i in range(12)]
# s16 click, his turn
q = s('s16'); ev(q + .09, flick(60), -5, 0); ev(q + .10, clack(441, .5, .1), -11, 0); [ev(q + x, flick(61 + i), -18, 0) for i, x in enumerate((.17, .25))]; ev(q + .35, cloth(.6, 71), -20, .2); ev(q + 1.6, skinny(61, .8, 16, 24), -23, -.3); ev(q + 2.5, creak(61, .5, 60, 90), -23, .3); [ev(HEAD + .03 * i, gasp(.42, 10 + i), -8 - i, p_) for i, p_ in enumerate((.5, -.5, 0))]; ev(HEAD + .02, rattle(61, 9, .25), -13, .4); ev(HEAD, boom(44, .9, 61), -9, 0)
# s17 the hallway
q = s('s17'); [(ev(q + x, step(i, .8), g_, p_)) for i, (x, g_, p_) in enumerate(((.05, -15, .1), (.27, -16, -.1), (.49, -17, 0)))]; ev(q + .62, wetz(71, .22, 70, .9), -3.5, 0); ev(q + .60, lid(71, .09), -3, 0); ev(q + .62, boom(27, 2.0, 71), -2.0, 0); ev(q + .63, slam(0, .9), -8, 0); ev(q + .95, lid(72, .05), -12, 0); ev(q + 1.0, lid(73, .05), -12, 0); ev(LI['18'] - .05, hum(1.4, 43, 3), -17, 0); ev(END9 - .36, whoosh(.34, 200, 2600, .97, 1., 31), -13, 0); X9 = b
# ---------- the music box: my-lit-tle-po-ta-to, it stops before the last note
MBX_ = SRC56[SRC56.index('# ---------- the music box'):]; exec(compile(MBX_[:MBX_.index("for i, t in enumerate(syl(")], 'mbx', 'exec'))
[box(CU['s15'] + .06 + .22 * i, LUL[i], .34, 0, .2, -.3, 1.2, i) for i in range(4)]; [box(CU['s17'] + .02 + .19 * i, LUL[i], .50, -.05 * i, .4 + .3 * i, 0, 1.0, i + 5) for i in range(3)]
# ---------- the orchestra: a story at the camp fire, in D minor
def sneak(c, a, z, st=.25, v=.42, i0=0, hi=True):
    """plucked bass, bassoon and clarinet on tiptoe"""
    B_ = (38, None, 45, None, 41, None, 44, None); n = int((z - a) / st + .01)
    for i in range(n):
        t = a + st * i; k = (i + i0) % 8; m = B_[k]
        if m: c.n('bsn_stac', t, m + 12, .2, v); c.sp('cb_sus', t, m, v * .95, .10, .12)
        else: c.n('vln_pizz', t, ((62, 65), (61, 64))[(i + i0) // 4 % 2], .15, v * .62)
        if hi and k in (3, 7): c.n('cl_stac', t, (74, 73)[k > 4], .15, v * .55)
def open_(c): z = CU['s1']; c.n('piano', 0, (26, 33, 38, 39), 1.8, .9); c.n('cb_sus', 0, 26, z, .8, att=.02); c.n('tuba_sus', 0, 26, 1.0, .7, att=.02); c.n('vc_trem', 0, (38, 39), .55, .5, att=.05); [c.n('vln_trem', .06 + .11 * i, (70 + 4 * i, 71 + 4 * i), .13, .45 + .12 * i, att=.01) for i in range(4)]; c.n('vln_trem', .50, (86, 87, 92), .45, .85, att=.01); c.n('glock', .50, (86, 92), .8, .5); c.n('vln_sus', .9, (92, 93), z - .9, .18, att=.3)
def story1(c): a, z = CU['s1'], CU['s3']; c.n('vln_sus', a, 93, z - a, .13, att=.5); sneak(c, a + .05, CU['s2'] - .1, .25, .40); c.n('cb_sus', a, 38, z - a, .28, att=.5); sneak(c, CU['s2'] + .10, w0('02', 4) - .1, .25, .40, 4); c.n('harp', w0('02', 4), (62, 65, 69), 1.0, .4); c.n('glock', w0('02', 4), (86, 89), .8, .34)
def sting1(c): t = LI['03'] - .02; c.n('tpt_stac', t, (68, 74, 75), .15, .8); c.n('tbn_stac', t, (44, 50), .15, .8); c.n('xylo', t, (86, 92), .2, .6); [c.n('xylo', t + .30 + .07 * i, (98, 96, 93, 92, 90, 87)[i], .1, .5) for i in range(6)]; c.n('vln_trem', t, (80, 81, 86), .6, .7, att=.01); c.n('cb_sus', t, 32, .6, .7, att=.01)
def story2(c): a, z = CU['s4'], CU['s5']; c.n('vln_sus', a, (93, 94), z - a, .15, att=.3); c.n('cb_sus', a, 37, z - a, .32, att=.4); sneak(c, a + .05, w0('04', 3) - .1, .25, .36, 2, False); [c.n('harp', w0('04', 3) + .09 * i, (81, 77, 74, 69, 65, 62)[i], .8, .42) for i in range(6)]
def sting2(c): t = LI['05'] - .12; c.n('tpt_stac', t, (70, 76, 77), .15, .85); c.n('tbn_stac', t, (46, 52), .15, .85); c.n('vln_trem', t, (82, 83, 88), CU['s6'] - t, .62, att=.01); c.n('cb_sus', t, 34, .8, .75, att=.01); c.n('xylo', t, (88, 94), .2, .6)
def story3(c): a, z = CU['s6'], CU['s7']; sneak(c, a + .05, z - .25, .25, .40, 0); [c.n('xylo', w0('06', 1) + .11 * i, (74, 77, 80, 83)[i], .1, .36) for i in range(4)]; c.n('vc_trem', w0('06', 5), (37, 38), z - w0('06', 5), .36, att=.3)
def skulls(c): t = LI['07'] - .02; [c.n('xylo', t + .06 * i, (93, 90, 87, 84)[i], .1, .55) for i in range(4)]; c.n('bsn_stac', t, (41, 47), .2, .6); u = LI['08']; c.n('bsn_stac', u, 46, .2, .5); c.n('bsn_stac', u + .22, 45, .2, .5); c.n('bsn_stac', u + .44, 44, .3, .55); [c.n('vln_pizz', u + .92 + .18 * i, ((62, 68), (61, 67), (60, 66), (59, 65))[i], .12, .42) for i in range(4)]
def tall_(c): a, z = CU['s8'], CU['s9']; c.n('cb_sus', a, 26, z - a, .55, att=.1); c.n('vc_trem', a, (38, 39), z - a, .32, att=.5); c.n('vln_sus', a + .2, 95, z - a - .2, .12, att=.6); [c.n('piano', a + .1 + .60 * i, (26, 27), .5, .34) for i in range(4)]
def build(c): a, z = CU['s9'], MOMT - .06; c.n('cb_sus', a, 26, z - a, .5, att=.3); n = 6; q = (z - a) / n; [c.n('vln_trem', a + q * i, (74 + 2 * i, 75 + 2 * i, 80 + 2 * i), q * 1.04, .24 + .09 * i, att=.03) for i in range(n)]; c.n('hrn_sus', z - .8, (44, 45, 50), .8, .5, att=.7)
def momhit(c): t = MOMT; SC.tutti(c, t, 23, .9, 1., 5); c.n('tbn_sus', t, (35, 41, 42), .9, 1., att=.02); c.n('tuba_sus', t, 23, 1.0, 1., att=.02); c.n('tpt_sus', t, (73, 74, 80), .6, .85, att=.02); c.n('vln_trem', t, (90, 91, 96), .8, .9, att=.01); c.n('piano', t, (23, 24, 30, 35), 1.4, 1.); c.war(t, 1., 0); c.war(t + .17, .7, 1)
def sadone(c): t = LI['11']; [c.n('bsn_stac', t + .05 + .42 * i, (53, 52, 50, 45)[i], .35, .46) for i in range(4)]; c.n('vc_sus', t, (38, 45), 1.7, .28, att=.2); c.n('cl_stac', t + 1.35, 57, .3, .4)
def scream_(c): [(c.n('tpt_stac', CU['s12'] + d5 * i, (70 + 2 * i, 71 + 2 * i, 76 + 2 * i), .18, 1.), c.n('tbn_stac', CU['s12'] + d5 * i, (40 + 2 * i, 46 + 2 * i), .18, 1.), c.n('vln_trem', CU['s12'] + d5 * i, (84 + 2 * i, 85 + 2 * i, 90 + 2 * i), d5 * 1.02, .8 + .05 * i, att=.01), c.n('cb_sus', CU['s12'] + d5 * i, 28 + 2 * i, d5 * .8, .9, att=.01), c.war(CU['s12'] + d5 * i, .8 + .05 * i, i)) for i in range(5)]
def freeze(c): a, z = CU['s13'], CU['s14']; c.n('piano', a + .05, (24, 25, 31, 36), 1.6, .95); c.n('tuba_sus', a + .05, 24, .9, .9, att=.02); c.n('tbn_sus', a + .05, (36, 37), .7, .8, att=.02); c.n('cb_sus', a + .05, 24, z - a, .7, att=.02); c.n('vln_sus', a + .1, (95, 96), z - a - .1, .17, att=.2)
def bumps(c): a = CU['s14']; [c.n('vln_pizz', a + .18 + .145 * i, ((62, 65), (64, 67), (65, 68), (67, 70), (68, 71), (70, 73), (71, 74), (73, 76), (74, 77), (76, 79))[i], .1, .50 + .02 * i) for i in range(10)]; [c.n('bsn_stac', a + .18 + .29 * i, (50, 52, 53, 55, 56)[i], .15, .55) for i in range(5)]
def slip_(c): a = CU['s15']; [c.sp('cb_sus', a + x, m, .5, .10, .12) for x, m in ((.10, 38), (.32, 37), (.54, 36), (.74, 35))]; c.n('vln_sus', a + .8, (95, 96), CU['s16'] - a - .9, .12, att=.4); [c.n('glock', le('16') + .05 + .05 * i, (98, 96, 95, 93, 91, 90, 89, 86, 84, 83, 81, 79)[i], .4, .36 - .01 * i) for i in range(12)]
def tale(c): a, z = CU['s16'] + .30, HEAD - .05; sneak(c, a + .15, z - .2, .25, .38, 0); c.n('vln_sus', a, 93, z - a, .12, att=.6); m = w0('17', 4) - .05; n = 6; q = (z - m) / n; [c.n('vln_trem', m + q * i, (74 + 2 * i, 75 + 2 * i), q * 1.04, .16 + .05 * i, att=.03) for i in range(n)]; c.n('cb_sus', m, 38, z - m, .4, att=.6)
def gasp_(c): t = HEAD; c.n('tpt_stac', t, (72, 78, 79), .18, .9); c.n('tbn_stac', t, (42, 48), .18, .9); c.n('vln_trem', t, (86, 87, 92), CU['s17'] - t, .55, att=.01); c.n('xylo', t, (90, 96), .2, .6); c.n('cb_sus', t, 30, CU['s17'] - t, .8, att=.01)
def eyes_(c): t = CU['s17'] + .62; SC.tutti(c, t, 22, .9, 1., 5); c.n('tbn_sus', t, (34, 40, 41), .9, 1., att=.02); c.n('tuba_sus', t, 22, 1.0, 1., att=.02); c.n('tpt_sus', t, (74, 75, 81), .5, .95, att=.02); c.n('vln_trem', t, (91, 92, 97, 98), .7, 1., att=.01); c.n('piano', t, (22, 23, 29, 34), 1.6, 1.); [c.war(t + .14 * i, 1. - .2 * i, i) for i in range(3)]; c.n('cb_sus', t, 22, END9 - t, .7, att=.02); c.n('vln_sus', t + .7, (95, 96), END9 - t - .7, .16, att=.1)
Q9 = [('A', open_, 0, CU['s1'], .05, -13.5), ('B', story1, CU['s1'], CU['s3'] + .05, .05, -19.0), ('C', sting1, LI['03'] - .05, CU['s4'], .1, -15.5), ('D', story2, CU['s4'], CU['s5'] - .02, .05, -19.5), ('E', sting2, LI['05'] - .15, CU['s6'], .1, -15.5), ('F', story3, CU['s6'], CU['s7'], .05, -19.0), ('G', skulls, CU['s7'], CU['s8'], .1, -16.0), ('H', tall_, CU['s8'], CU['s9'], .1, -19.0), ('I', build, CU['s9'], MOMT - .04, .0, -18.5), ('J', momhit, MOMT - .02, CU['s10'] + .2, .05, -12.5), ('K', sadone, LI['11'] - .05, CU['s11'] + .1, .1, -18.5), ('L', scream_, CU['s12'], CU['s13'], .0, -11.5), ('M', freeze, CU['s13'], CU['s14'], .0, -17.0), ('N', bumps, CU['s14'] + .1, CU['s15'], .05, -16.0), ('O', slip_, CU['s15'], CU['s16'] + .05, .1, -20.0), ('P', tale, CU['s16'] + .25, HEAD - .03, .0, -19.0), ('Q', gasp_, HEAD - .01, CU['s17'] + .02, .05, -15.5), ('R', eyes_, CU['s17'] + .58, END9, .0, -11.5)]
M9 = np.zeros((N9 + SR * 4, 2)); LAST56 = SRC56[SRC56.index("for i, (n_, f_, a, z_, ring, lv) in enumerate(Q9):"):]; LAST56 = LAST56.replace("drums=3 if n_ in 'EFKLNTV' else 0", "drums=3 if n_ in 'JLR' else 0")
exec(compile(LAST56, 'mixit', 'exec'))
