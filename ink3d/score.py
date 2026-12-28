# score.py - the music of the film. One tune, the winter bear: 8 bars. Until page five is read it always stops after bar four.
#   python3 score.py [cue ...]   -> cues/*.npy (only what changed), music.wav
import sys, os, hashlib, inspect
s0 = open('/home/claude/p44/sound4.py').read(); exec(compile(s0[:s0.index('\ndef m_A():')], 'tools', 'exec')); import numpy as np, soundfile as sf
END = 11851 / 24.; OUT = '/home/claude/p48/'
BAR = {1: ((69, 1), (74, 1), (78, 1)), 2: ((76, 2), (74, 1)), 3: ((71, 1), (74, 1), (79, 1)), 4: ((78, 3),), 5: ((81, 1), (78, 1), (74, 1)), 6: ((76, 2), (78, 1)), 7: ((79, 1), (76, 1), (73, 1)), 8: ((74, 3),)}
CHD = {0: {1: (38, 62, 66, 69), 2: (37, 61, 64, 69), 3: (43, 62, 67, 71), 4: (42, 62, 66, 69), 5: (47, 62, 66, 71), 6: (45, 61, 64, 69), 7: (45, 61, 67, 69), 8: (38, 62, 66, 69)},
       1: {1: (47, 62, 66, 71), 2: (45, 61, 66, 69), 3: (43, 62, 67, 71), 4: (42, 61, 66, 70), 5: (47, 62, 66, 71), 6: (40, 59, 64, 67), 7: (42, 61, 64, 70), 8: (47, 62, 66, 71)}}
UPS = dict(glock=12, harp=0, piano=0, fl_sus=12, vln_sus=0, vla_sus=-12, vc_sus=-24, hrn_sus=-12, tpt_sus=0, cl_stac=0, vln_pizz=0, tbn_sus=-24, xylo=12)
def lull(c, t0, b, bars, mel=('harp',), v=.55, acc='harp', av=.38, minor=0, up=0, last=None):
    """the tune of the bear"""
    t = t0
    for k in bars:
        lo, *ch = CHD[minor][k]; tb = t; L_ = last if last and k == bars[-1] else 3 * b
        for m, d in BAR[k]:
            for ins in mel:
                q = m + UPS[ins] + up; q = q - 12 if ins == 'hrn_sus' and q > 66 else q; ln = (L_ if BAR[k][0][1] == 3 else d * b); c.n(ins, t, q, ln * .98 if ins in orch.SUSTAINED else ln + 1.0, v * (1. if m >= 76 else .92), **(dict(att=min(.18, ln * .3)) if ins in orch.SUSTAINED else {}))
            t += d * b
        t = tb + L_
        if 'harp' in acc: c.n('harp', tb, lo + (12 if lo < 40 else 0), 2 * b + .8, av); c.n('harp', tb + b, ch[0], 2 * b + .6, av * .85); c.n('harp', tb + 2 * b, (ch[1], ch[2]), b + .8, av * .8)
        if 'piano' in acc: c.n('piano', tb, lo + 12, 2 * b + .8, av); c.n('piano', tb + b, ch[0], 2 * b, av * .8); c.n('piano', tb + 2 * b, (ch[1], ch[2]), b + .6, av * .75)
        if 'str' in acc: c.n('cb_sus', tb, lo if lo >= 36 else lo + 12, L_, av * .8, att=.2); c.n('vc_sus', tb, lo + 12, L_, av, att=.2); c.n('vla_sus', tb, (ch[0], ch[1]), L_, av * .9, att=.2)
        if 'full' in acc: c.n('cb_sus', tb, lo, L_, av, att=.08); c.n('vc_sus', tb, (lo + 12, lo + 19), L_, av, att=.1); c.n('vla_sus', tb, ch, L_, av * .9, att=.1); c.n('hrn_sus', tb, (ch[0] - 12, ch[1] - 12), L_, av * .8, att=.12); c.n('tbn_sus', tb, (lo + 12,), L_, av * .7, att=.12); c.n('tuba_sus', tb, lo if lo >= 34 else lo + 12, L_, av * .6, att=.12); [c.n('harp', tb + i * b / 2, (lo + 12, ch[0], ch[1], ch[2], ch[0] + 12, ch[1] + 12)[i], b + .8, av * .8) for i in range(6)]
        if 'pizz' in acc: c.n('vln_pizz', tb, ch[0], .4, av * .9); c.sp('vc_sus', tb, lo + 12, av, .10, .12); [c.n('vln_pizz', tb + j * b, (ch[1], ch[2]), .35, av * .75) for j in (1, 2)]
    return t
def wash(c, t, d, lo, ms, v=.45, att=.4): c.n('cb_sus', t, lo, d, v * .8, att=att); c.n('vc_sus', t, lo + 12, d, v, att=att); c.n('vla_sus', t, ms[:2], d, v * .9, att=att); len(ms) > 2 and c.n('vln_sus', t, ms[2:], d, v * .85, att=att)
def gliss(c, t, ms, st_=.06, v=.5, d=1.2): [c.n('harp', t + i * st_, m, d, v * (.8 + .3 * i / len(ms))) for i, m in enumerate(ms)]
DMAJ = [50, 54, 57, 62, 66, 69, 74, 78, 81, 86, 90, 93]; DMIN = [50, 53, 57, 62, 65, 69, 74, 77, 81, 86, 89, 93]
Q8 = [];
def cue(a, b, lv, **kw): return lambda f: (Q8.append((f.__name__, a, b, lv, kw, f)), f)[1]
def wars(c, t0, n, st_, v0, v1, acc=4): [c.war(t0 + i * st_, lerp_(v0, v1, i / max(1, n - 1)) * (1. if i % acc == 0 else .72), i, (-.4, .4)[i % 2]) for i in range(n)]
lerp_ = lambda a, b, k: a + (b - a) * k
# ---------------------------------------------------------------- 1. on the roof
@cue(0, 20.6, -16.5, stops=[(6.66, 6.70, .03), (12.42, 12.47, .03), (16.79, 16.835, .03)], drums=3)
def m01(c):
    c.n('cb_sus', 0, 38, 4.6, .55, att=.5); c.n('vc_trem', .5, (50, 51), 4.2, .5, att=.6); c.n('vln_trem', .6, (81, 82), 4.0, .40, att=.5); [c.sp('vc_sus', 1.1 + .22 * i, (38, 41, 44, 47, 50, 53, 56, 59)[i], .5 + .05 * i) for i in range(8)]; [c.n('harp', 1.1 + .22 * i, (74, 77, 80, 83, 86, 89, 92, 95)[i], .5, .5) for i in range(8)]; [c.war(t, v, i) for i, (t, v) in enumerate(((2.9, .5), (3.6, .6), (4.2, .7)))]; c.drum('gong', 4.88, -10, k=3, secs=2.0); c.war(4.88, .95, 0); c.n('tbn_sus', 4.88, (38, 45), .8, .85); wars(c, 5.8, 8, .114, .4, .95); [c.sp('vc_sus', 5.8 + i * .057, 38 + (0, 0, 12, 0, 0, 7, 0, 12)[i % 8], .5 + .03 * i) for i in range(16)]; c.swell(6.71, 1.0, -9)
    K, D, SL, G = 6.71, 8.34, 9.67, 10.54; q = (D - K) / 16; tutti(c, K, 38, .5, 1., 3); motor(c, K + .02, D, 38, .85, 1., q); [c.war(K + q * k, .95 if k % 4 == 0 else .6, k, (-.4, .4)[k % 2]) for k in (3, 6, 8, 11, 12, 14, 15)]; theme(c, 50, [K + q * k for k in (2, 4, 6, 10, 12)], D - .04, .95); tutti(c, D, 34, 1.2, 1., 4); c.n('vln_trem', D + .1, (82, 86, 89), SL - D + .1, .5, att=.3); gliss(c, D + .35, (70, 74, 77, 82, 86, 89, 94), .13); q = (G - SL) / 8; motor(c, SL, G, 38, .8, 1., q); wars(c, SL, 8, q, .5, .9)
    c.n('tuba_sus', G + .1, 38, 1.8, 1., att=.2); c.n('tbn_sus', G + .1, (38, 39, 44), 1.8, .9, att=.3); c.n('cb_sus', G, (32, 38), 1.9, 1., att=.2); c.n('vc_trem', G, (50, 51, 56), 1.9, .8, att=.2); c.n('vln_trem', G + .3, (86, 87, 92), 1.55, .7, att=.4); c.roll(G, 12.47, 38, -14, -2); c.swell(12.48, 1.5, -5)
    S = 12.48; tutti(c, S, 37, .85, 1., 3); A, J, B = 13.38, 15.42, 16.84; q = (J - A) / 16; motor(c, A, J, lambda t: 38 if t < A + 8 * q else 41, .9, 1., q); [c.war(A + q * k, .95 if k % 4 == 0 else .6 + .02 * k, k, (-.4, .4)[k % 2]) for k in range(16) if k % 4 != 1]; theme(c, 53, [A + q * k for k in (0, 2, 4, 8, 12)], J + .05, 1., TH, ('tpt', 'hrn', 'tbn', 'xyl')); c.n('vln_trem', J, (86, 89, 93), 1.36, .55, att=.1); c.n('vla_sus', J, (65, 69), 1.36, .5, att=.2); c.n('hrn_sus', J + .1, (58, 62, 65), 1.26, .7, att=.4); c.n('cb_sus', J, 34, 1.36, .8, att=.2); c.roll(J + .3, B, 46, -16, -3); c.swell(B, 1.3, -4, 2); gliss(c, J + .1, DMIN, .10, .6)
    tutti(c, B, 38, .9, 1., 3); c.drum('gong', B, -7, k=3, secs=3.0); tutti(c, 17.22, 38, 1.9, 1., 4); c.war(17.22, 1., 0); [c.war(17.22 + x, .7, i) for i, x in enumerate((.45, .60, .75))]; theme(c, 50, (17.22, 17.42, 17.62, 17.82, 18.17), 19.3, .95, (0, 5, 7, 16, 14))
def quirky(c, t0, t1, b=.27, v=.5, key=0, tune=1):                                            # everyday life: plucked, a bit cheeky
    T_ = (74, None, 78, 81, None, 78, 76, None, 74, None, 71, 74, None, None, 69, None); BS = (50, None, 57, None, 50, None, 57, None, 47, None, 54, None, 45, None, 57, None); k = 0
    while t0 + k * b < t1 - .1:
        t = t0 + k * b; q = k % 16; BS[q] and (c.n('bsn_stac', t, BS[q] + key, .2, v), c.sp('cb_sus', t, BS[q] - 12 + key, v * .8, .08, .1)); q % 4 == 2 and c.n('vln_pizz', t, (66 + key, 69 + key), .25, v * .8); tune and T_[q] and (c.n('cl_stac', t, T_[q] + key, .2, v * .9), k % 32 >= 16 and c.n('xylo', t, T_[q] + 12 + key, .2, v * .5)); k += 1
@cue(19.75, 34.0, -28.5, verb=.2)
def m02(c): c.n('vln_sus', 19.8, (69, 74), 1.6, .3, att=.4); quirky(c, 21.4, 30.6); [c.n('glock', 30.75 + i * .5, 86 if i % 2 == 0 else 81, .6, .4) for i in range(4)]; c.n('harp', 30.75, (50, 57, 62), 2., .4); gliss(c, 32.9, (62, 66, 69, 74, 78, 81), .09, .4)
@cue(34.0, 47.75, -27.5, verb=.3)
def m03(c): t = lull(c, 34.1, .78, (1, 2, 3), ('glock', 'harp'), .42, 'harp'); lull(c, 42.45, 1.0, (4,), ('glock', 'harp'), .40, 'harp', last=3.6); c.n('vc_sus', 34.1, 50, 8., .28, att=.6); c.n('vla_sus', 42.45, (62, 66), 3.4, .3, att=.5); [c.n('bsn_stac', 44.2 + i * .42, 57 - i * 2 - (i > 2), .3, .42 - .04 * i) for i in range(5)]; c.n('bsn_stac', 46.55, 38, .3, .6); c.sp('cb_sus', 46.55, 38, .7, .15, .2)
@cue(47.75, 56.3, -28.5, verb=.32, stops=[(56.05, 56.33, .2)])
def m04(c): wash(c, 47.9, 2.9, 43, (62, 67, 71), .34); wash(c, 50.8, 2.9, 40, (64, 67, 71), .34); wash(c, 53.7, 2.6, 45, (62, 64, 69), .36); c.n('fl_sus', 53.9, 81, .8, .35, att=.2); c.n('fl_sus', 54.7, 83, .8, .35, att=.2); c.n('fl_sus', 55.4, 85, .8, .4, att=.2); [c.n('harp', 47.9 + i * .72, (55, 62, 67, 71, 52, 59, 64, 71, 45, 57, 62, 64)[i], 1.4, .34) for i in range(12)]
@cue(56.33, 65.1, -26.5, verb=.34, drums=0)
def m05(c): wash(c, 56.4, 2.3, 35 + 12, (62, 66, 71, 74), .42); T = 58.73; c.drum('timp', T, -6, midi=43, vel=.8); c.drum('crash', T, -20); wash(c, T, 2.9, 43, (62, 67, 71, 79), .62, .06); c.n('hrn_sus', T, (55, 59, 62), 2.6, .5, att=.08); gliss(c, T, (55, 59, 62, 67, 71, 74, 79, 83, 86, 91), .07, .55); wash(c, 61.7, 3.2, 40, (59, 64, 67), .36, .7); [c.n('piano', 62.2 + i * .62, (76, 74, 71, 67)[i], 1.6, .4) for i in range(4)]
# ---------------------------------------------------------------- 2. the clock
def tickt(c, t0, t1, b=.25, ms=(74, 81, 77, 81, 73, 81, 77, 81), v=.38, ins=('harp', 'glock')):
    k = 0
    while t0 + k * b < t1: m = ms[k % len(ms)]; c.n('harp', t0 + k * b, m, .7, v * (1. if k % 4 == 0 else .75)); 'glock' in ins and k % 4 == 0 and c.n('glock', t0 + k * b, m + 12, .8, v * .6); k += 1
@cue(65.1, 89.15, -27, verb=.36, stops=[(79.95, 80.3, .15)], drums=1)
def m06(c):
    tickt(c, 65.2, 79.8); c.n('cb_sus', 65.2, 38, 7.4, .4, att=1.); c.n('cb_sus', 72.4, 36, 3.8, .4, att=.6); c.n('cb_sus', 76., 34, 3.9, .42, att=.6); [c.n('vc_sus', t, m, d, .42, att=.3) for t, m, d in ((66.2, 57, 2.4), (68.6, 58, 1.8), (70.4, 57, 1.8), (72.4, 55, 2.2), (74.6, 53, 1.4), (76., 53, 1.8), (77.8, 52, 2.))]; c.n('vln_trem', 75.2, (77, 82), 4.6, .3, att=1.)
    c.n('piano', 80.4, (26 + 12, 50), 1.6, .5); tickt(c, 82.1, 85.6, .25, (74, 81, 76, 81, 77, 81, 76, 81), .4); wash(c, 82.1, 3.5, 38, (62, 65, 69), .42, .9); c.n('vln_sus', 82.6, (76, 81), 3., .34, att=1.); wash(c, 85.6, 3.0, 34, (62, 65, 70), .6, .5); c.n('hrn_sus', 85.8, (50, 58), 2.8, .6, att=1.); gliss(c, 86.2, DMIN, .19, .55); c.roll(86., 88.6, 46, -26, -12); c.swell(88.62, 2.0, -12); c.n('vln_trem', 86.4, (86, 89), 2.3, .5, att=1.4); c.n('harp', 88.62, (50, 57, 62, 69, 74, 81), 1.8, .7); c.drum('timp', 88.62, -8, midi=38, vel=.8)
@cue(89.12, 107.42, -27.5, verb=.22, drums=1, stops=[(107.2, 107.42, .1)])
def m07(c):
    quirky(c, 89.2, 96.2, .255, .5, 0); q = .163; motor(c, 96.4, 104.2, lambda t: 38 if t < 98.9 else 43 if t < 101.1 else 45, .42, .75, q, hi=True); [c.war(96.4 + i * q * 4, .35 + .03 * i, i, (-.4, .4)[i % 2]) for i in range(12)]; theme(c, 50, (98.2, 98.6, 99., 99.4, 99.9), 100.3, .55, (0, 5, 7, 16, 14)); c.drum('timp', 100.36, -4, midi=43, vel=.9); c.drum('crash', 100.36, -18); c.n('hrn_sus', 100.36, (55, 59, 62), 1.6, .6); c.n('tpt_stac', 101.16, (69, 73, 76), .25, .7); c.drum('timp', 101.16, -4, midi=45, vel=.9); [c.n('tpt_stac', 101.9 + i * .163, (69, 69, 69, 74)[i], .15, .5) for i in range(4)]
    quirky(c, 104.45, 107.2, .24, .55, 0); c.n('xylo', 104.45, (86, 90, 93), .3, .5)
@cue(107.42, 132.0, -25.5, verb=.36, drums=3, stops=[(121.0, 121.28, .25)])
def m08(c):
    c.n('cb_sus', 109.6, 36, 11.5, .5, att=2.); c.n('vc_trem', 110., (48, 49), 11.2, .38, att=2.4); [c.n('vln_sus', 112.4 + i * 2.1, (84 - i, 85 - i), 2.4, .30 + .04 * i, att=.9) for i in range(4)]; [c.drum('bass', 112.5 + i * 1.05, -13 + i * .7, k=4) for i in range(8)]; c.n('piano', 116.2, (37, 38), 2.4, .4); c.n('piano', 118.6, (36, 37), 2.4, .45)
    tutti(c, 121.4, 36, .5, .8, 3, crash=False); c.n('vln_trem', 121.4, (84, 85, 90), 2.2, .6); c.roll(122., 123.6, 38, -20, -9); c.n('tbn_sus', 123.7, (36, 37), 1.7, .7, att=.3); c.n('tuba_sus', 123.7, 36, 3.4, .7, att=.3); c.n('cb_sus', 123.7, 36, 3.6, .7, att=.2); c.n('vc_trem', 123.7, (48, 51, 54), 3.6, .6, att=.4); c.n('hrn_sus', 125.4, (51, 54), 1.8, .7, att=.5)
    wars(c, 127.5, 7, .28, .35, .8, 2); c.n('vln_trem', 127.5, (80, 81), 1.9, .5, att=.5); motor(c, 129.42, 131.95, 38, .7, 1., .132); wars(c, 129.42, 19, .132, .5, 1.); c.swell(132., 1.2, -9)
@cue(132.0, 142.58, -21.5, verb=.3, drums=3, stops=[(142.4, 142.58, .12)])
def m09(c):
    T1, T2, T3 = 132.62, 134.15, 136.85; motor(c, 132.0, T1, 38, .8, 1., .125); tutti(c, T1, 36, .5, 1., 3); c.n('tbn_sus', T1 + .5, (44, 48), .8, .5, att=.1); wash(c, T2, 2.0, 41, (56, 60, 65), .42, .15); c.n('piano', T2, (29 + 12, 41), 1.8, .5); c.n('vc_trem', T2 + .6, (53, 54), 1.6, .4, att=.6); wash(c, T3, 2.4, 38, (62, 66, 69, 78), .75, .04); c.n('hrn_sus', T3, (50, 57, 62), 2.2, .7, att=.05); gliss(c, T3, DMAJ, .09, .6); c.drum('crash', T3, -14); c.drum('timp', T3, -4, midi=38, vel=1.)
    c.n('cb_sus', 139.4, 38, 3., .5, att=.5); c.n('vc_trem', 139.6, (50, 53), 2.8, .5, att=.8); c.n('bsn_stac', 141.0, (38), .3, .7); c.n('bsn_stac', 141.4, 37, .3, .7); c.war(141.0, .6, 0); c.war(141.4, .7, 1)
@cue(142.58, 163.85, -26, verb=.3, drums=2)
def m10(c):
    wash(c, 142.7, 4.0, 38, (57, 62, 65), .36, .8); [c.sp('cb_sus', 143. + i * .62, 38, .5, .1, .15) for i in range(6)]; wash(c, 146.8, 3.6, 43, (59, 62, 67), .42, .4); theme(c, 43, (147., 147.5, 148., 148.6, 149.4), 150.4, .55, (0, 7, 12, 16, 14), ('hrn',)); wars(c, 150.5, 4, .25, .5, .8); c.n('tbn_sus', 151.5, (45, 52), 1.6, .5, att=.1); c.n('hrn_sus', 151.5, (57, 61, 64), 1.6, .5, att=.1); c.drum('snare', 153.0, -16)
    a, b = 154.54, 163.8; q = (b - a) / 72; motor(c, a, b, lambda t: (38, 38, 41, 43, 46, 45)[min(5, int((t - a) / (b - a) * 6))], .5, .95, q); wars(c, a, 72, q, .30, .85, 4); [c.n('tpt_stac', a + (36 + k) * q, m, .16, .6) for k, m in ((0, 69), (2, 69), (3, 69), (4, 74), (8, 77), (12, 76))]; theme(c, 50, [a + q * k for k in (16, 18, 20, 26, 30)], a + q * 36, .7); theme(c, 53, [a + q * k for k in (52, 54, 56, 62, 66)], b, .9); c.swell(b + .7, 1.6, -9)
@cue(163.83, 180.42, -20.5, verb=.28, drums=3.5, stops=[(180.2, 180.42, .15)])
def m11(c):
    H = (164.63, 167.91, 171.33); motor(c, 163.85, 173.4, lambda t: 38 if t < 167 else 41 if t < 170.3 else 43, .7, 1., .1305); [tutti(c, h, (38, 41, 43)[i], .45, 1., 3, crash=i != 1) for i, h in enumerate(H)]; [c.war(163.85 + i * .1305 * 2, .55 if i % 4 else .85, i, (-.4, .4)[i % 2]) for i in range(36)]; theme(c, 50, (165.4, 165.66, 165.92, 166.44, 166.7), 167.5, .75); theme(c, 53, (168.5, 168.76, 169.02, 169.55, 169.8), 170.9, .8); gliss(c, 171.5, (67, 71, 74, 79, 83, 86, 91), .10, .55)
    a = 173.46; q = .1435; motor(c, a, 178.5, lambda t: (46, 45, 43, 45)[min(3, int((t - a) / 1.28))], .85, 1., q); wars(c, a, 35, q, .5, .95); [tutti(c, a + x, r, .35, 1., 4, crash=i % 2 == 0) for i, (x, r) in enumerate(((.42, 34), (4.27, 43)))]; theme(c, 58, [a + q * k for k in (2, 4, 6, 10, 13)], a + q * 19, .95); theme(c, 55, [a + q * k for k in (21, 23, 25, 28, 30)], 178.55, .95, (0, 5, 7, 16, 14)); T = 178.62; tutti(c, T, 38, 1.4, 1., 4); c.drum('gong', T, -12, k=3, secs=2.)
# ---------------------------------------------------------------- 3. the extra hour
@cue(180.42, 186.45, -22.5, verb=.25, drums=2, stops=[(186.40, 186.5, .02)])
def m12(c): a, b = 180.45, 186.4; c.n('cb_sus', a, 38, 5.8, .55, att=.6); [c.sp('vc_sus', a + i * .17, 38 + (0, 1, 0, 6, 0, 1, 0, 7)[i % 8] + (i // 16), .35 + .018 * i) for i in range(35)]; [c.war(a + i * .68, .3 + .06 * i, i) for i in range(8)]; tickt(c, 182.3, 184.4, .25, (74, 81, 74, 82), .45); c.n('vln_trem', 184.4, (81, 82, 87), 2., .7, att=1.6); c.n('tbn_sus', 184.5, (38, 44), 1.9, .8, att=1.2); motor(c, 184.46, b, 38, .6, 1., .102); wars(c, 184.46, 19, .102, .4, 1.); c.swell(b, 1.9, -5)
@cue(186.5, 196.62, -26, verb=.16, bright=1.05)
def m13(c):                                                                                 # the world stands still and he takes a walk
    q = .30; W = (50, 53, 57, 56, 55, 53, 52, 49, 50, 48, 46, 45, 43, 45, 46, 49); a = 186.95
    for k in range(32):
        t = a + k * q
        if t > 196.4: break
        k % 2 == 0 and (c.sp('cb_sus', t, W[(k // 2) % 16] - 12, .8, .16, .16), c.sp('vc_sus', t, W[(k // 2) % 16], .55, .14, .14)); k % 4 == 2 and (c.put(t, relay(3), -9, .3), c.n('vln_pizz', t, (65, 69, 72), .2, .42))
    for t, m, v in ((1, 74, .6), (2.66, 77, .5), (3, 76, .6), (4.66, 74, .5), (5, 69, .6), (9, 74, .6), (10.66, 77, .5), (11, 81, .65), (12.66, 80, .5), (13, 77, .6), (17, 74, .6), (18.66, 77, .5), (19, 76, .6), (20.66, 74, .5), (21, 69, .6), (24, 67, .6), (25, 68, .6), (26, 69, .7)): c.n('cl_stac', a + t * q, m, .25, v); t > 12 and c.n('bsn_stac', a + t * q, m - 24, .25, v * .8)
    c.n('fl_sus', a + 28 * q, 86, .5, .4, att=.05); c.swell(196.55, .9, -16)
@cue(196.6, 205.55, -20.5, verb=.36, drums=3)
def m14(c): T = 196.73; tutti(c, T, 38, 1.5, 1., 4); c.drum('gong', T, -7, k=3, secs=3.); [c.war(T + x, .85, i, (-.5, .5)[i % 2]) for i, x in enumerate((.28, .42, .56, .84))]; gliss(c, T + .5, DMAJ, .10, .6); wash(c, 199.1, 2.6, 38, (62, 66, 69), .42, .5); c.n('hrn_sus', 199.3, (57, 62), 2.2, .42, att=.4); wash(c, 201.7, 1.6, 46, (62, 65, 70), .38, .5); wash(c, 203.1, 2.6, 45 - 12 + 12, (61, 64, 70), .34, .6); c.n('vln_sus', 203.1, (81, 82), 2.4, .26, att=.8); [c.n('glock', 203.15 + i * .30, (93, 90, 86, 82, 81, 78, 74 + 12)[i], 1.2, .34) for i in range(7)]
@cue(205.54, 222.1, -27.5, verb=.36, stops=[(221.9, 222.1, .15)])
def m15(c): lull(c, 205.6, .62, (1, 2, 3), ('harp', 'glock'), .40, 'harp', minor=1); lull(c, 211.3, .55, (4,), ('harp',), .36, 'harp', minor=1); lull(c, 213.1, .60, (1,), ('harp', 'glock'), .36, 'harp', minor=1); c.n('harp', 214.9, 76, 1.2, .3); c.n('glock', 215.5, 81, 1.4, .34); c.n('harp', 215.5, (47, 54), 1.6, .3); c.n('vc_sus', 205.6, 47, 5.6, .3, att=.8); c.n('vc_sus', 211.2, 43, 4., .32, att=.6); wash(c, 215.3, 3., 40, (59, 64, 67), .34, .6); wash(c, 218.2, 3.7, 42, (58, 61, 66), .40, .6); c.n('vln_sus', 218.4, (77, 78), 3.4, .28, att=1.4); c.n('piano', 217.2, (35, 47), 2.4, .36); c.n('piano', 219.9, (34, 46), 2.2, .40)
@cue(222.12, 231.45, -29.5, verb=.45, secs=3., stops=[(231.1, 231.45, .2)])
def m16(c): c.n('cb_sus', 222.3, 38, 5.2, .34, att=1.6); [c.n('glock', 222.4 + i * .96, 86, 1.2, .26) for i in range(5)]; c.n('vln_sus', 224., 93, 3.4, .16, att=1.4); [c.n('vln_trem', 227.7 + i * .55, (82 - 2 * i, 83 - 2 * i), .8, .34, att=.2) for i in range(6)]; c.n('cb_sus', 227.7, 37, 3.5, .5, att=1.4); c.n('vc_trem', 228.4, (49, 50), 2.8, .45, att=1.4); c.drum('bass', 229.4, -12, k=5); c.drum('bass', 230.6, -9, k=5)
# ---------------------------------------------------------------- 4. the big one
@cue(231.46, 242.95, -17.5, verb=.34, drums=4, stops=[(236.8, 236.95, .08), (241.41, 241.46, .03), (242.55, 242.95, .3)])
def m17(c):
    T = 231.5; tutti(c, T, 34, 1.4, 1., 3); c.drum('gong', T, -5, k=3, secs=4.); [c.n(i, T + 1.4, m, 1.5, .95, att=.2) for i, m in (('tbn_sus', (38, 45, 50)), ('tuba_sus', 38), ('hrn_sus', (50, 53, 57)), ('cb_sus', 38))]; [c.n(i, T + 2.9, m, 1.2, 1., att=.2) for i, m in (('tbn_sus', (37, 44, 49)), ('tuba_sus', 37), ('hrn_sus', (49, 52, 58)), ('cb_sus', 37))]; [c.n(i, T + 4.1, m, 1.2, 1., att=.2) for i, m in (('tbn_sus', (34, 41, 46)), ('tuba_sus', 34), ('hrn_sus', (46, 50, 53)), ('cb_sus', 34))]; keys(c, T, (26 + 12, 50, 57), 5.2, .7, -8); [c.war(T + x, v, i, (-.4, .4)[i % 2]) for i, (x, v) in enumerate(((1.4, 1.), (2.15, .6), (2.9, 1.), (3.65, .7), (4.1, 1.), (4.7, .8), (5., .9)))]; c.n('vln_trem', T + 1.4, (81, 82, 86), 3.8, .6, att=1.)
    a, S = 237.0, 241.47; q = (S - a) / 36; motor(c, a, S - .05, lambda t: 38 if t < 238.5 else 41 if t < 240 else 44, .75, 1., q); wars(c, a, 36, q, .5, 1.); theme(c, 50, [a + q * k for k in (4, 6, 8, 13, 16)], a + q * 22, .95); theme(c, 56, [a + q * k for k in (24, 25.5, 27, 30, 32)], S - .06, 1.); c.swell(S, 1.4, -4); tutti(c, S, 31 + 3, .9, 1., 3); c.drum('gong', S, -5, k=3, secs=3.)
@cue(242.95, 245.0, -33, verb=.5, secs=3.)
def m18(c): c.n('vln_sus', 243., 93, 1.9, .2, att=.8); c.n('piano', 243.2, (74), 2., .36); c.n('piano', 244.1, 69, 1.6, .34)
@cue(244.96, 261.2, -16.5, verb=.3, drums=4, stops=[(249.14, 249.2, .04), (251.19, 251.23, .02), (257.41, 257.455, .03)])
def m19(c):
    a, b = 245.4, 247.68; q = (b - a) / 20; motor(c, a, b, 38, .35, 1., q); wars(c, a, 20, q, .25, 1.); c.n('hrn_sus', 246., (50, 57), 1.6, .8, att=1.); c.n('tbn_sus', 246.2, (38, 45), 1.4, .9, att=.9); gliss(c, 245.6, DMIN, .14, .5); c.swell(b, 1.8, -5); c.n('vln_trem', 245.4, (81, 86), 2.2, .6, att=1.6)
    motor(c, 247.71, 248.98, 41, .95, 1., .1058); wars(c, 247.71, 12, .1058, .8, 1.); tutti(c, 248.99, 34, .3, 1., 3)
    gliss(c, 249.25, [m + 12 for m in (50, 53, 57, 62, 65, 69, 74, 77)], .055, .6, 1.6); c.n('vln_trem', 249.25, (89, 93), 1.9, .5, att=.05); c.n('fl_sus', 249.3, 93, 1.2, .4, att=.3); [c.n('glock', 249.3 + i * .13, (98, 93, 89, 86, 89, 93, 98, 101)[i], .8, .5) for i in range(8)]; c.swell(251.2, 1.5, -6)
    tutti(c, 251.24, 38, .75, 1., 3); c.drum('gong', 251.24, -8, k=3, secs=2.); [tutti(c, t, r, .30, 1., 3, crash=i != 1) for i, (t, r) in enumerate(((252.66, 41), (253.06, 43), (253.46, 46)))]; [c.war(252.04 + i * .1, .5 + .03 * i, i, (-.4, .4)[i % 2]) for i in range(16)]; c.n('vln_trem', 252.04, (86, 89), 2., .6, att=.3)
    A, J, B = 254.21, 256.04, 257.46; q = (J - A) / 16; motor(c, A, J, lambda t: 43 if t < A + 8 * q else 46, .95, 1., q); wars(c, A, 16, q, .6, 1.); theme(c, 55, [A + q * k for k in (0, 2, 4, 8, 12)], J + .05, 1., TH, ('tpt', 'hrn', 'tbn', 'xyl')); c.n('vln_trem', J, (86, 91, 94), 1.36, .6, att=.1); c.n('vla_sus', J, (67, 70), 1.36, .5, att=.2); c.n('cb_sus', J, 43, 1.36, .8, att=.2); c.roll(J + .3, B, 46, -16, -3); c.swell(B, 1.3, -3, 2); gliss(c, J + .05, [m + 5 for m in DMIN], .10, .6)
    tutti(c, B, 38, 1.2, 1., 4); c.drum('gong', B, -5, k=3, secs=3.5); c.war(B + .24, .8, 2); t0 = B + 1.3; wash(c, t0, 2.6, 38, (57, 62, 66, 69), .45, .3); gliss(c, t0 + .1, DMAJ, .16, .5, 1.8); c.n('hrn_sus', t0 + .3, 57, 1.1, .5, att=.2); c.n('hrn_sus', t0 + 1.3, 62, 1.2, .55, att=.2)
@cue(261.17, 268.1, -23, verb=.3, drums=1.5, stops=[(267.85, 268.1, .15)])
def m20(c): a = 261.2; b_ = .30; lull(c, a, b_, (1, 2, 3, 4), ('vln_sus', 'tpt_sus', 'glock'), .66, 'full', .55); [c.sp('vc_sus', a + i * .15, (50, 57, 62, 57)[i % 4], .5) for i in range(25)]; c.swell(265.2, 1.2, -9); tutti(c, 265.2, 38, .5, .85, 4); [c.war(265.2 + x, .6, i) for i, x in enumerate((.30, .45, .6))]; theme(c, 50, (265.6, 265.8, 266., 266.3, 266.6), 267.6, .7, (0, 5, 7, 16, 14)); c.n('vln_trem', 265.6, (78, 81), 2.1, .5)
# ---------------------------------------------------------------- 5. page two, page three, page four
@cue(268.12, 279.8, -29.5, verb=.42, secs=2.8, stops=[(275.0, 275.3, .25)])
def m21(c): lull(c, 268.4, 1.02, (1, 2), ('piano',), .42, 'piano', .30); c.n('vln_sus', 270.4, 81, 4.4, .16, att=1.6); c.n('cb_sus', 277.3, 35 + 2, 2.5, .34, att=.8); c.n('piano', 278.4, (37, 49), 1.6, .30)
@cue(279.83, 295.3, -30, verb=.4, secs=2.8)
def m22(c): wash(c, 280., 2.8, 47 - 12 + 12, (59, 62, 66), .30, .9); wash(c, 282.8, 2.7, 43, (59, 62, 67), .30, .7); wash(c, 285.5, 2.5, 40, (59, 64, 67), .32, .7); [c.n('piano', t, m, 2., .36) for t, m in ((281.4, 78), (282.3, 74), (284., 71), (286.6, 76), (287.4, 71))]; c.n('piano', 289.83, (50, 62), 1.8, .5); c.n('piano', 291.04, (47, 59), 1.6, .55); c.n('piano', 291.96, (43, 55), 1.6, .6); c.n('vc_sus', 289.83, 50, 1.2, .35, att=.1); c.n('vc_sus', 291.04, 47, .9, .4, att=.1); c.n('vc_sus', 291.96, 43, 1., .45, att=.1); c.n('piano', 292.95, (30 + 12, 54), 2.4, .62); wash(c, 292.95, 2.2, 42, (57, 61, 66, 73), .44, .08)
@cue(295.33, 308.65, -28, verb=.4, secs=2.8, drums=1)
def m23(c): tickt(c, 295.4, 303.6, .5, (74, 81, 77, 81, 73, 81, 77, 76), .34); c.n('cb_sus', 295.4, 38, 4.6, .34, att=1.); c.n('vc_sus', 297.5, (45, 52), 2.4, .32, att=.8); c.n('cb_sus', 300., 34, 4., .38, att=.6); c.n('vc_trem', 300.2, (53, 58), 3.8, .32, att=1.4); q = .62; [wash(c, 304.25 + i * q, q + .1, lo, ms, .42 + .06 * i, .12) for i, (lo, ms) in enumerate(((43, (62, 65, 70)), (45, (61, 64, 69)), (47, (62, 66, 71)), (42, (61, 66, 70))))]; [c.n('harp', 304.25 + i * q, (ms[0], ms[1], ms[2]), 1.4, .45) for i, ms in enumerate(((74, 77, 82), (73, 76, 81), (74, 78, 83), (73, 78, 82)))]; T = 307.0; wash(c, T, 1.7, 47 - 12, (59, 62, 66, 74), .75, .05); c.n('hrn_sus', T, (47, 54, 59), 1.6, .6, att=.06); c.drum('timp', T, -5, midi=47, vel=.8); c.n('piano', T, (35, 47), 2., .7)
@cue(308.62, 323.95, -25.5, verb=.4, secs=2.6, drums=2, stops=[(323.3, 323.9, .5)])
def m24(c):
    lull(c, 308.7, .82, (1, 2, 3), ('vln_sus', 'piano'), .50, ('str', 'harp'), .42, minor=1); c.n('vln_sus', 316.2, 78, 2.6, .5, att=.3); wash(c, 316.2, 2.8, 42, (58, 61, 66), .42, .3); [c.n('glock', 316.4 + i * .3, (90, 86, 82, 78 + 12, 81)[i], 1.2, .34) for i in range(5)]
    for i, (t, d) in enumerate(((319.17, 1.3), (320.46, .5), (320.89, .5), (321.33, 1.7))): c.drum('timp', t, -11 + 2.5 * i, midi=(47, 45, 43, 42)[i], vel=.6 + .13 * i); wash(c, t, d + .1, (47, 45, 43, 42)[i], ((62, 66, 71), (61, 66, 69), (62, 67, 71), (61, 66, 70))[i], .42 + .12 * i, .06); c.n('tbn_sus', t, (47, 45, 43, 42)[i], d, .3 + .14 * i, att=.08)
@cue(323.96, 340.3, -27.5, verb=.26, drums=2)
def m25(c):
    a, b = 324.0, 335.35; q = .25; k = 0
    while a + k * q < b: c.sp('vc_sus', a + k * q, (47, 47, 54, 47, 47, 52, 47, 54)[k % 8] - (4 if 330.1 < a + k * q < 333 else 0), .34 + .012 * k); k % 4 == 0 and c.n('piano', a + k * q, 35 + 12, .8, .36); k += 1
    for t, m in ((326.41, (59, 66)), (327.51, (62, 67)), (328.98, (64, 69)), (330.25, (55, 62, 67, 71)), (333.35, (61, 66))): c.n('piano', t, m, 1.6, .6); c.drum('timp', t, -9, midi=47 if len(m) < 4 else 43, vel=.7); c.n('hrn_sus', t, m[0], 1.2, .45, att=.05)
    c.swell(335.43, 1.8, -10); T = 335.43; tutti(c, T, 35, .9, .8, 3); wash(c, T + .9, 2.2, 43, (62, 66, 71), .42, .2); T = 338.66; c.n('piano', T, (30 + 12, 42 + 12, 61, 66), 2.4, .7); wash(c, T, 1.7, 42, (58, 61, 66, 73), .55, .05); c.drum('timp', T, -7, midi=42, vel=.8)
@cue(340.25, 349.05, -30, verb=.48, secs=3.2)
def m26(c): c.n('vln_sus', 340.4, 83, 8., .14, att=2.); c.n('cb_sus', 340.4, 47 - 12, 3.6, .3, att=1.); c.n('piano', 340.5, (47, 54), 2.6, .34); c.n('piano', 342.2, 74, 1.8, .32); [c.n('glock', 344.05 + i * .32, (81, 86, 90)[i], 1.2, .4) for i in range(3)]; c.n('glock', 345.55, 88, 1.4, .34); c.n('harp', 345.5, (45, 57, 61), 1.8, .34); c.n('glock', 347.3, 83, 1.6, .32); c.n('piano', 347.3, (43, 55), 1.8, .32); c.n('piano', 348.2, 71, 1.6, .28)
# ---------------------------------------------------------------- 6. the key turns both ways
@cue(349.04, 357.4, -28, verb=.4, secs=2.8, stops=[(356.8, 357.4, .55)])
def m27(c): tickt(c, 349.1, 353., .25, (81, 77, 81, 74, 81, 76, 81, 73), .36); wash(c, 349.1, 4., 38, (62, 65, 69), .36, .8); wash(c, 353.1, 3.9, 34, (62, 65, 70), .42, .6); [c.n('vc_sus', t, m, d, .5, att=.2) for t, m, d in ((353.2, 50, .9), (354.1, 53, .9), (355., 57, 1.9))]; c.n('fl_sus', 355., 81, 1.8, .3, att=.4)
@cue(358.5, 368.6, -16.5, verb=.36, drums=4, stops=[(368.3, 368.55, .2)])
def m28(c):
    c.roll(358.6, 360.4, 38, -18, -4); c.n('cb_sus', 358.6, (32, 38), 2., .9, att=.8); T = 360.35; tutti(c, T, 34, 1.3, 1., 3); keys(c, T, (34, 46, 53, 58), 2.6, .8, -7); c.drum('gong', T, -4, k=3, secs=4.); [c.n(i, T + 1.3, m, 1.3, 1., att=.1) for i, m in (('tbn_sus', (39, 46, 51)), ('tuba_sus', 39), ('hrn_sus', (51, 55, 58)), ('cb_sus', 39))]; [c.n(i, T + 2.6, m, 2., 1., att=.1) for i, m in (('tbn_sus', (38, 45, 50)), ('tuba_sus', 38), ('hrn_sus', (50, 53, 57)), ('cb_sus', 38))]; c.n('vln_trem', T, (82, 86, 89), 4.4, .7, att=.5); [c.war(T + x, v, i, (-.4, .4)[i % 2]) for i, (x, v) in enumerate(((.65, .7), (1.3, 1.), (1.95, .7), (2.6, 1.), (3.25, .7), (3.6, .8), (3.9, .9), (4.2, 1.)))]; keys(c, T + 1.3, (39, 51, 58, 63), 1.3, .8, -7); keys(c, T + 2.6, (38, 50, 57, 62), 2., .8, -7)
    a, b = 364.95, 368.3; q = (b - a) / 26; motor(c, a, b, 38, .6, 1., q); wars(c, a, 26, q, .4, 1.); theme(c, 50, [a + q * k for k in (4, 6, 8, 14, 18)], b, 1., TH, ('tpt', 'hrn', 'tbn', 'xyl')); c.swell(b, 1.8, -5)
@cue(368.58, 375.95, -29.5, verb=.46, secs=3.2, stops=[(375.6, 375.93, .25)])
def m29(c): c.n('vln_sus', 368.8, 81, 3.3, .24, att=1.); c.n('piano', 369.0, 74, 2., .34); c.n('piano', 370.2, 73, 2., .32); c.n('fl_sus', 370.9, 86, 1.6, .28, att=.4); wash(c, 372.1, 3.6, 38, (57, 62, 64), .34, 1.2); c.n('piano', 372.4, (50, 57), 2.4, .32); c.n('piano', 374.4, 69, 1.6, .34); c.n('vln_trem', 373.6, (81, 86), 2.2, .22, att=1.4)
@cue(375.93, 390.2, -18, verb=.38, secs=2.6, drums=1, stops=[(387.9, 388.6, .6)])
def m30(c):                                                                                 # the hug
    T = 375.95; b_ = .95; c.drum('gong', T, -10, k=3, secs=4.); c.drum('timp', T, -5, midi=38, vel=1.); c.drum('crash', T, -13); gliss(c, T - .02, DMAJ, .045, .7, 2.); lull(c, T, b_, (1, 2), ('vln_sus', 'tpt_sus', 'fl_sus', 'glock'), .72, 'full', .66); c.n('vln_sus', T, (90, 86), 2.8, .4, att=.1); lull(c, T + 6 * b_, .92, (3,), ('vln_sus', 'harp', 'glock'), .5, ('str', 'harp'), .42); lull(c, T + 6 * b_ + 2.76, 1.0, (4,), ('piano',), .40, ('harp',), .28, last=3.4); c.n('vla_sus', T + 8.5, (62, 66), 3., .24, att=.6)
@cue(390.25, 393.66, -34, verb=.6, secs=4.)
def m31(c): c.n('glock', 390.6, 81, 2., .3); c.n('glock', 391.5, 86, 2., .3); c.n('glock', 392.4, 90, 2., .3); c.n('vln_sus', 390.4, 93, 3., .12, att=1.4)
# ---------------------------------------------------------------- 7. one whole year
@cue(393.67, 403.7, -27, verb=.22, stops=[(399.3, 399.5, .1)])
def m32(c): quirky(c, 394.9, 399.3, .235, .55, 0); c.n('xylo', 396.27, (86, 90, 93), .3, .55); gliss(c, 396.05, (62, 66, 69, 74, 78, 81), .04, .5); [c.n('tpt_stac', 397.3 + i * .117, (69, 69, 74, 78)[i], .12, .4) for i in range(4)]; c.n('harp', 399.7, (50, 57, 62), 2.4, .3); c.n('vla_sus', 399.7, (62, 66), 3.4, .24, att=.8)
@cue(403.7, 411.9, -29, verb=.4, secs=2.6)
def m33(c): wash(c, 403.9, 2.8, 47, (59, 62, 66), .32, .6); c.n('piano', 404., 78, 1.8, .36); c.n('piano', 404.9, 74, 1.8, .34); t = 406.9; [(c.n('harp', t + i * 2.1, (50, 49, 43 + 12, 45 + 12)[i % 4] - (0 if i < 2 else 12), 1.8, .4), c.n('harp', t + i * 2.1 + .7, (62, 61, 62, 61)[i % 4], 1.4, .34), c.n('harp', t + i * 2.1 + 1.4, ((66, 69), (64, 69), (67, 71), (64, 67))[i % 4], 1.2, .32)) for i in range(3)]; c.n('vc_sus', 407., 50, 4.6, .26, att=1.)
@cue(411.9, 433.9, -27, verb=.34, secs=2.4, stops=[(433.2, 433.88, .5)])
def m34(c):
    c.n('harp', 412., (38, 50, 57), 2.2, .36); c.n('glock', 412.3, 81, 1., .42); c.n('glock', 413.2, 86, 1., .42); c.n('glock', 414.6, 81, .8, .38); c.n('glock', 415.2, 86, 1., .4); c.n('vc_sus', 412., 50, 4.4, .26, att=.6)
    lull(c, 416.6, .84, (1,), ('glock', 'harp'), .42, 'harp'); c.n('vla_sus', 416.6, (62, 66), 2.5, .3, att=.4); lull(c, 419.3, .60, (1,), ('glock', 'harp'), .42, 'harp'); c.n('glock', 421.1, 88, .8, .4); [c.drum('tri', 419.3 + i * .6, -24) for i in range(4)]; c.n('vln_pizz', 419.3, (62, 66, 69), .4, .4); c.n('vln_sus', 419.3, (74, 78), 2.2, .24, att=.5)
    lull(c, 421.75, .645, (1, 2), ('fl_sus', 'harp'), .44, ('harp', 'str'), .34); lull(c, 425.75, .80, (1, 2, 3), ('vln_sus', 'fl_sus'), .48, ('harp', 'str'), .38); c.n('vln_sus', 432.95, 78, .9, .4, att=.1)
@cue(433.88, 451.4, -22, verb=.4, secs=2.8, drums=1)
def m35(c):                                                                                 # page five: for the first time the tune goes on
    T = 434.35; gliss(c, 433.95, DMAJ, .05, .6, 1.8); c.drum('susp', T - 1.2, -26, k=1) if 0 else None; b_ = .90; t = lull(c, T, b_, (5, 6), ('vln_sus', 'fl_sus', 'glock'), .60, ('str', 'harp'), .50); c.n('hrn_sus', T, (59, 62), 2.6, .5, att=.2); c.n('hrn_sus', T + 2.7, (57, 61), 2.6, .5, att=.2); lull(c, t, .82, (5,), ('piano', 'harp'), .42, ('str',), .34); c.n('vla_sus', 442.3, (61, 64), 1.8, .3, att=.4)
    for i, (x, m) in enumerate(((443.85, 79), (445.3, 76), (447.0, 73))): c.n('piano', x, m, 2., .42); c.n('vln_sus', x, m, (1.4, 1.6, 4.2)[i], .30 + .04 * i, att=.3)
    c.n('vc_sus', 443.85, 57, 3.1, .3, att=.5); c.n('vla_sus', 443.85, (61, 67), 3.1, .3, att=.5); c.n('cb_sus', 447., 45, 4.2, .36, att=.6); c.n('vc_sus', 447., 57, 4.2, .36, att=.6); c.n('vla_sus', 447., (64, 67), 4.2, .36, att=.6); c.n('vln_trem', 449.4, (85, 88), 1.9, .34, att=1.4); c.swell(451.35, 1.6, -18)
@cue(451.35, 464., -21.5, verb=.4, secs=2.8, drums=1, stops=[(460.3, 460.45, .1), (461.75, 461.8, .05)])
def m36(c):
    T = 451.38; gliss(c, T - .05, DMAJ, .06, .6, 2.); wash(c, T, 2.6, 38, (62, 66, 69, 74), .66, .06); c.n('hrn_sus', T, (50, 57, 62), 2.4, .6, att=.08); c.n('glock', T, 86, 2., .5); c.drum('timp', T, -10, midi=38, vel=.7); lull(c, 454.2, .68, (1, 2, 3), ('vln_sus', 'harp'), .42, ('str', 'harp'), .36); lull(c, 462.05, .62, (4,), ('vln_sus', 'tpt_sus', 'glock'), .6, 'full', .6)
@cue(463.96, 479.0, -27.5, verb=.26, stops=[(470.2, 470.45, .15)])
def m37(c):
    [c.n('glock', 464.1 + i * .5, 86 if i % 2 == 0 else 81, .6, .36) for i in range(4)]; quirky(c, 466.3, 470.2, .245, .45); c.n('cl_stac', 471.3, 81, .3, .5); c.n('xylo', 471.3, 93, .3, .4); [lull(c, t, b_, (k,), ('glock', 'harp'), .44, 'harp') for k, t, b_ in ((1, 472.25, .47), (2, 473.7, .39), (3, 474.9, .27))]; lull(c, 475.75, 1., (4,), ('glock', 'harp'), .42, 'harp', last=3.2); c.n('vla_sus', 475.75, (62, 66), 3., .3, att=.4); [c.n('bsn_stac', 476.5 + i * .4, 57 - 2 * i - (i > 2), .3, .40 - .04 * i) for i in range(5)]
@cue(479.0, END, -20.5, verb=.42, secs=3., drums=1, ring=.1)
def m38(c):                                                                                 # and now all of it
    T = 479.2; b_ = .605; c.n('cb_sus', T, 38, 1.8, .5, att=.4); t = lull(c, T, b_, (1, 2), ('hrn_sus', 'harp', 'vla_sus'), .56, ('harp', 'str'), .48); t = lull(c, t, b_, (3, 4), ('vln_sus', 'hrn_sus', 'glock'), .60, ('harp', 'str'), .52); t = lull(c, t, b_, (5, 6), ('vln_sus', 'fl_sus', 'glock', 'tpt_sus'), .66, 'full', .56); c.swell(t, 1.4, -16); t = lull(c, t, b_ * 1.04, (7,), ('vln_sus', 'fl_sus', 'glock'), .6, 'full', .54); lull(c, t, b_, (8,), ('vln_sus', 'harp', 'glock'), .5, ('str', 'harp'), .46, last=END - t + 1.); gliss(c, t + .3, DMAJ, .11, .42, 2.)
def main_():
    os.makedirs(OUT + 'cues', exist_ok=True); src = open(__file__).read(); want = sys.argv[1:]; head = hashlib.md5(src[:src.index('# ------------------------------')].encode()).hexdigest()[:6]
    for nm, a, b, lv, kw, f in Q8:
        if want and nm not in want: continue
        h = hashlib.md5((inspect.getsource(f) if 0 else src[src.index('@cue', src.index(f'def {nm}(c)') - 220):].split('\n@cue')[0] + src[src.index(f'def {nm}(c)') - 200:src.index(f'def {nm}(c)')]).encode()).hexdigest()[:8]; fn = f'{OUT}cues/{nm}_{h}.npy'
        if os.path.exists(fn): continue
        [os.remove(OUT + 'cues/' + q) for q in os.listdir(OUT + 'cues') if q.startswith(nm + '_')]; k2 = dict(kw); ring = k2.pop('ring', 2.6); c = Cue(a, b, int(nm[1:]), ring); f(c); y, a0 = c.done(lv, **{**dict(verb=.3, secs=2.2), **k2}); np.save(fn, y.astype(np.float32)); open(fn[:-4] + '.t', 'w').write(str(a0)); print(nm, round(b - a, 1), 's', flush=True)
    NN = int(round(END * SR)); M = np.zeros((NN, 2), np.float32)
    for q in sorted(os.listdir(OUT + 'cues')):
        if q.endswith('.npy'): y = np.load(OUT + 'cues/' + q); a0 = float(open(OUT + 'cues/' + q[:-4] + '.t').read()); i = int(round(a0 * SR)); y = y[max(0, -i):]; i = max(0, i); n = min(len(y), NN - i); M[i:i + n] += y[:n]
    sf.write(OUT + 'music.wav', M, SR, subtype='PCM_24'); print('music ok', round(float(np.abs(M).max()), 2))
if __name__ == '__main__': main_()
