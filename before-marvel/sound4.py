# sound4.py - 27 Dec 2026: the complete sound of BATTLEWORLD. Uses the tools of sound.py (orchestra, effects, mix), own music and own effects.
#   python3 sound4.py mus [A B ..]     python3 sound4.py fx     python3 sound4.py mix     -> mix4.wav
import sys, os
sys.path.insert(0, '/home/claude/p44'); s_ = open('/home/claude/p44/sound.py').read(); cut_ = lambda s, a, b: s[:s.index(a)] + s[s.index(b, s.index(a)):]
s_ = s_.replace("import orch, soundkit as S, cut\n", "import orch, soundkit as S, cut4 as cut\n").replace("O = P + '/snd/'", "O = P + '/snd4/'").replace("'/mix.wav'", "'/mix4.wav'").replace("'/hear.json'", "'/hear4.json'")
import numpy as _n
_i = _n.arange(30) + .5; _p = _n.arccos(1 - 2 * _i / 30); _q = _n.pi * (1 + 5 ** .5) * _i; _s = _n.stack([_n.cos(_q) * _n.sin(_p), _n.sin(_q) * _n.sin(_p), _n.cos(_p)], 1) + _n.random.default_rng(4).normal(0, .13, (30, 3)); _s /= _n.linalg.norm(_s, axis=1, keepdims=True); _r = _n.random.RandomState(8); _o = _n.argsort(-_s[:, 1] + _r.normal(0, .40, 30)); JOIN = _n.empty(30); JOIN[_o] = _n.linspace(.30, 3.05, 30); JOIN[_o[-1]] = 3.30; JOIN = sorted(2.917 + JOIN)       # the moments when the pieces hit the planet (same numbers as in bw.py)
HIT_ = "HIT = dict(start=0.0, crack=2.10, shards=2.19, last=6.217, card=6.907, rule1=7.717, touch=9.167, nope=9.357, thor=10.767, lift=12.567, bolt=12.73, a0=13.467, a1=13.767, a2=14.067, rule2=15.217, no=16.617, zap=17.327, fall=17.627, dark=19.05, zom=19.208, light=20.138, light2=20.658, open=23.575, blink=25.395, look=24.17, card2=26.225, sun=27.125, name2=29.655, eye=30.675, tear=31.225, burn=32.375, crowd=34.458, few=36.558, come=37.408, end=38.86, wars=39.148, dec=40.468, q0=42.038, q1=42.258, q2=42.478, q3=42.698)\n"
a = s_.index('HIT = dict('); b = s_.index('\n\n# ====', a); s_ = s_[:a] + HIT_ + s_[b:]
a = s_.index('def m_A():'); b = s_.index('def music(which):'); s_ = s_[:a] + s_[b:]
a = s_.index('def effects():'); b = s_.index('# ================================================================ 5. THE VOICE'); s_ = s_[:a] + s_[b:]
L_ = s_.split('\n'); keep = []
for l in L_:
    if l.startswith('EDIT = '): l = 'EDIT = {}'
    if l.startswith('RIDE = '): l = "RIDE = [(0, 4), (.6, 6), (2.0, 4), (2.12, 2), (2.6, 5), (3.0, 7), (5.8, 6), (6.2, 3), (6.9, 1.5), (7.6, 4), (7.7, 7), (9.1, 6), (9.17, 3), (9.6, 5), (10.7, 2), (11.2, 6), (12.7, 3.5), (13.4, 4), (14.1, 2), (15.1, 2.5), (15.2, 5), (16.5, 5), (17.3, 2), (17.7, 5), (19.2, 5), (20.1, 2), (20.6, 5), (21.6, 6), (23.5, 6), (24.2, 5), (26.1, 3), (27.1, 5), (29.6, 4), (30.6, 6), (32.3, 2.5), (33.6, 3), (34.4, 5), (36.5, 6), (37.4, 5), (38.8, 2.5), (39.2, 2), (40.4, 4), (41.8, 5), (44.4, 3)]"
    if l.startswith('FXRIDE = '): l = 'FXRIDE = [(0, 0), (44.5, 0)]'
    if l.startswith('FREE = '): l = "FREE = [(HIT[k], .055) for k in ('card', 'touch', 'nope', 'thor', 'bolt', 'a0', 'a1', 'a2', 'zap', 'light', 'card2', 'name2', 'burn', 'wars', 'dec', 'q0', 'q1', 'q2', 'q3', 'last')] + [(HIT['crack'] + .20, .40)]"
    if l.startswith("if __name__ == '__main__':"): break
    keep.append(l)
exec(compile('\n'.join(keep), 'sound_tools', 'exec')); os.makedirs(O, exist_ok=True)
E8 = 5 / 24                                                                                             # an eighth at 144 beats a minute
def pad(c, t, lo, ms, d, v, att=.05): c.n('cb_sus', t, lo, d, v, att=att); c.n('vc_sus', t, lo + 12, d, v, att=att); c.n('vla_sus', t, ms[:2], d, v, att=att); c.n('vln_sus', t, ms[2:], d, v, att=att); c.n('hrn_sus', t, (lo + 12, ms[0]) if ms[0] <= 65 else lo + 12, d, .7 * v, att=att)
def keys(c, t, ms, d, v=.8, g=-6): [c.put(t, organ(m, d, v), g) for m in ms]
def m_A():
    """Doom won: the hit, then the sky falls"""
    c = Cue(0, 2.917, 11, 1.2); tutti(c, 0.0, 38, .8, 1.0, 3); keys(c, .02, (38, 45, 50, 53, 62), 1.1, .9, -7); c.drum('gong', 0.0, -8, k=3, secs=2.6); c.n('vc_trem', .60, (50, 51), 1.46, .6, att=.1); c.n('vln_trem', .60, (81, 82), 1.46, .5, att=.1); c.S.expr('vln_trem', [(0, 1), (.6 + .4, .5), (2.08 + .4, 1.7)])
    motor(c, .60, 2.07, lambda t: 50 if t < 1.05 else 51 if t < 1.55 else 53, .6, 1.0); [c.war(t, .4 + .06 * k, k, (-.4, .4)[k % 2]) for k, t in enumerate(np.arange(1.04, 2.08, .1042))]; [c.n('tbn_sus', t, (m, m + 7), .40, .7 + .1 * k) for k, (t, m) in enumerate(((.82, 38), (1.25, 39), (1.67, 41)))]; c.roll(1.1, 2.08, 45, -14, -2, 1); c.swell(2.09, 1.0, -5)
    tutti(c, 2.10, 37, .42, 1.0, 3); c.drum('gong', 2.10, -9, k=3, secs=1.6); c.n('vln_trem', 2.55, (93, 94), .36, .25); return c.done(-17, stops=[(2.60, 2.88, .2), (3.0, 99, .1)], drums=3)
def m_B():
    """he glues the pieces together: every piece is a drum, the harmony climbs"""
    c = Cue(2.917, 7.667, 12, .8); ch = [(2.95, 38, (57, 62, 65, 69, 74)), (3.78, 34, (58, 62, 65, 70, 74)), (4.61, 41, (57, 60, 65, 72, 77)), (5.44, 36, (55, 60, 64, 72, 76))]
    for k, (t, lo, ms) in enumerate(ch): pad(c, t, lo, ms, .80, .55 + .12 * k); [c.n('harp', t + j * .045, m, .8, .5 + .05 * k) for j, m in enumerate((lo + 12, lo + 24) + ms + tuple(m + 12 for m in ms[2:]))]; c.n('tuba_sus', t, max(34, lo), .7, .5 + .1 * k)
    rt = lambda t: 50 if t < 3.78 else 46 if t < 4.61 else 53 if t < 5.44 else 48; motor(c, 3.36, 6.18, rt, .45, .95); [c.war(t, .45 + .5 * (t - 2.9) / 3.4, k, (-.5, .5, 0)[k % 3]) for k, t in enumerate(JOIN)]; tutti(c, 6.217, 45, .42, 1.0, 4); c.swell(6.90, .55, -8); c.roll(6.45, 6.89, 45, -14, -3, 1)
    tutti(c, HIT['card'], 38, .70, 1.0, 3); keys(c, HIT['card'], (38, 50, 57, 62, 65), .62, 1.0, -6); theme(c, 50, [HIT['card'] + .0, HIT['card'] + .12, HIT['card'] + .24, HIT['card'] + .36, HIT['card'] + .54], 7.62, 1.0); return c.done(-18, stops=[(7.70, 99, .08)], drums=2.5)
def m_C():
    """rule one: a happy little walk, and bang"""
    c = Cue(7.667, 10.667, 13, .5); N_ = (0, 5, 7, 16, 14, 12, 7); [(c.n('xylo', 7.75 + k * E8, 74 + s, .3, .7), c.n('vln_pizz', 7.75 + k * E8, 62 + s, .3, .8), c.n('cl_stac', 7.75 + k * E8, 62 + s, .15, .7)) for k, s in enumerate(N_) if 7.75 + k * E8 < 9.12]; [c.n('bsn_stac', 7.75 + (k + .5) * E8, m, .15, .7) for k, m in enumerate((50, 45, 50, 45, 47, 45))]; [c.sp('vc_sus', 7.75 + k * E8, m, .6) for k, m in enumerate((50, 57, 50, 57, 55, 57, 50))]
    tutti(c, HIT['touch'], 37, .30, 1.0, 3); tutti(c, HIT['nope'], 36, .22, .9, 3, crash=False)
    for k, (t, m) in enumerate(((9.70, 53), (9.92, 52), (10.14, 51))): c.n('tbn_sus', t, m, .19, .9); c.n('bsn_stac', t, m - 12 if m > 60 else m, .2, .8)
    c.n('tbn_sus', 10.36, (50, 46), .26, 1.0); c.n('tuba_sus', 10.36, 38, .26, .9); return c.done(-20, stops=[(10.64, 99, .05)], drums=1.5)
def m_D():
    """an army of Thors"""
    c = Cue(10.667, 15.167, 14, .5); tutti(c, HIT['thor'], 38, .60, 1.0, 3); c.n('vc_trem', 11.40, (38, 45), 1.1, .5); c.n('vla_sus', 11.4, (53, 57), 1.1, .35, att=.2); [c.war(t, v, k) for k, (t, v) in enumerate(((11.30, .6), (11.60, .5), (11.90, .7), (12.20, .6), (12.42, .7)))]; tutti(c, HIT['bolt'], 41, .45, 1.0, 4, top=True); motor(c, 12.94, 15.08, lambda t: 53 if t < 13.45 else 55 if t < 13.76 else 57 if t < 14.06 else 50, .75, 1.0)
    tutti(c, HIT['a0'], 43, .28, 1.0, 4); tutti(c, HIT['a1'], 45, .28, 1.0, 4); tutti(c, HIT['a2'], 38, .5, 1.0, 3); theme(c, 50, [14.067, 14.27, 14.48, 14.69, 14.90], 15.12, 1.0, voices=('tpt', 'hrn', 'tbn')); [c.war(t, .75 if k % 2 else .95, k, (-.4, .4, 0)[k % 3]) for k, t in enumerate(np.arange(14.27, 15.05, .1042))]; [c.drum('snare', t, -14, k=(5, 1, 3, 2)[k % 4], secs=.14) for k, t in enumerate(np.arange(13.48, 15.05, .1042))]; return c.done(-17.5, stops=[(15.15, 99, .05)], drums=3)
def m_E():
    """the church of Doom; somebody says no; he flies"""
    c = Cue(15.167, 19.208, 15, .3); keys(c, 15.22, (38, 50, 53, 56, 62), .74, 1.0, -4); keys(c, 16.02, (37, 49, 53, 56, 61), .54, 1.0, -4); c.n('vc_trem', 15.22, (38, 44), 1.35, .5); c.n('cb_sus', 15.22, 38, 1.35, .6); c.war(15.22, .9, 0); c.war(16.02, .8, 1); c.drum('gong', 15.22, -14, k=3, secs=1.3)
    tutti(c, HIT['zap'], 38, .22, 1.0, 3)
    for k in range(34): t = 17.70 + 1.30 * (k / 34) ** .92; m = 98 - k; c.n('xylo', t, m, .12, .7); (c.n('fl_sus', t, m, .05, .7) if m <= 96 else 0); (c.n('vln_pizz', t, m, .12, .6) if k % 2 else 0)
    c.roll(17.75, 19.02, 45, -20, -8, 1); return c.done(-19, stops=[(16.58, 17.325, .05), (19.03, 99, .05)], drums=2)
def m_F():
    """behind the wall"""
    c = Cue(19.208, 21.625, 16, .5); c.n('vln_trem', 19.25, (80, 81, 83), .86, .30, att=.2); c.n('vc_trem', 19.25, (36, 37), .86, .5, att=.1); c.swell(20.13, .7, -10); tutti(c, HIT['light'], 37, .55, 1.0, 3); c.n('tpt_sus', HIT['light'], (73, 74), .5, .9); c.n('vln_sus', HIT['light'], (85, 86, 92), .5, .8)
    for k, t in enumerate((20.66, 20.97, 21.28)): c.war(t, 1.0, 0); c.war(t + .156, .6, 2, .4); c.n('tbn_stac', t, (37, 44, 49), .22, .9); c.n('cb_sus', t, 37, .22, .9); c.n('vc_sus', t, (49, 50), .22, .8)
    c.n('vln_trem', 20.70, (80, 81, 86), .88, .5); return c.done(-18.5, stops=[(21.60, 99, .05)], drums=2.5)
def m_G():
    """the wall opens its eyes"""
    c = Cue(21.625, 27.125, 17, 1.0); [c.n('harp', 21.70 + k * E8 * 1.0, m, 1.0, .5) for k, m in enumerate((38, 45, 50, 53, 57, 64, 57, 53))]; c.n('vla_sus', 21.70, (53, 57), 1.75, .30, att=.3); c.n('cb_sus', 21.70, 38, 1.75, .4, att=.3); c.n('cl_stac', 23.2, 62, .15, .4)
    t = HIT['open']; pad(c, t, 34, (58, 62, 65, 69, 74), 1.75, .70); c.drum('gong', t, -10, k=3, secs=2.4); c.war(t, .9, 0); [c.n('harp', t + k * .035, m, 1.2, .6) for k, m in enumerate((46, 53, 58, 62, 65, 69, 74, 77, 81))]; c.n('glock', t + .10, 86, .9, .6); c.n('glock', t + .24, 89, .9, .6)
    for k, (tt, m) in enumerate(((24.36, 77), (24.95, 74))): c.n('fl_sus', tt, m, .45, .5, att=.05); c.n('glock', tt, m + 12, .6, .5)
    c.n('xylo', HIT['blink'] - .02, 86, .2, .6); c.n('xylo', HIT['blink'] + .08, 81, .2, .6); pad(c, 25.45, 33, (57, 61, 64, 69, 73), .66, .6); c.swell(26.21, .6, -9); tutti(c, HIT['card2'], 38, .72, 1.0, 3); keys(c, HIT['card2'], (38, 50, 57, 62), .7, .9, -8); return c.done(-20, stops=[(27.1, 99, .2)], verb=.34, secs=2.6, drums=1.5)
def m_H():
    """the sun is a friend: warm, then sad, then everything burns"""
    c = Cue(27.125, 34.458, 18, .8); pad(c, 27.18, 38, (57, 62, 66, 69, 74), 1.45, .55, .12); [c.n('harp', 27.18 + k * .06, m, 1.4, .5) for k, m in enumerate((50, 57, 62, 66, 69, 74, 78, 81))]
    for k, (t, s) in enumerate(zip((27.95, 28.25, 28.55, 28.95, 29.45), TH_MAJ)): d = (.3, .3, .4, .5, .9)[k]; c.n('vc_sus', t, 62 + s, d, .75, att=.05, rel=.2); c.n('fl_sus', t, 74 + s, d, .45, att=.05, rel=.2)
    pad(c, 28.72, 43, (59, 62, 67, 71, 74), .85, .5, .1); tutti(c, HIT['name2'], 34, .30, .75, 4, crash=False); pad(c, HIT['name2'] + .05, 34, (58, 62, 65, 70, 74), .92, .6)
    pad(c, HIT['eye'], 43 - 12, (58, 62, 67, 70, 74), .84, .42, .2); pad(c, 31.55, 38, (57, 62, 65, 69, 74), .80, .42, .2); [c.n('piano', t, m, .9, .5) for t, m in ((30.68, 74), (30.98, 70), (31.28, 67), (31.55, 69), (31.85, 65), (32.12, 62))]; c.n('vln_sus', 30.75, 81, .75, .40, att=.12, rel=.2); c.n('vln_sus', 31.55, 77, .75, .42, att=.12, rel=.2); c.roll(31.6, 32.36, 45, -22, -5, 1); c.swell(32.37, .9, -8)
    tutti(c, HIT['burn'], 34, .50, 1.0, 4); tutti(c, 33.00, 36, .42, .9, 4, crash=False); tutti(c, 33.52, 38, .80, 1.0, 3); theme(c, 50, [32.50, 32.72, 32.94, 33.16, 33.56], 34.2, 1.0, voices=('tpt', 'hrn', 'tbn')); motor(c, 32.48, 34.2, lambda t: 46 if t < 33.0 else 48 if t < 33.5 else 50, .75, .95); [c.war(t, .8, k, (-.4, .4)[k % 2]) for k, t in enumerate(np.arange(32.58, 34.1, .2083))]; return c.done(-18.5, stops=[(34.30, 99, .16)], verb=.34, secs=2.4, drums=1.5)
def m_I():
    """nobody remembers. only a few. and they are coming"""
    c = Cue(34.458, 38.958, 19, .4); [c.n('piano', t, m, 1.2, .45) for t, m in ((34.52, (38, 62)), (34.90, 65), (35.28, 69), (35.66, (34, 70)), (36.04, 65))]; c.n('vla_sus', 34.55, (53, 57), 1.0, .26, att=.3); c.n('vc_sus', 34.55, 50, 1.0, .28, att=.3); c.n('vla_sus', 35.66, (53, 58), .85, .28, att=.2); c.n('vc_sus', 35.66, 46, .85, .3, att=.2)
    pad(c, HIT['few'], 38, (57, 62, 66, 69, 74), .82, .40, .15); c.n('fl_sus', HIT['few'] + .02, 74, .24, .55); c.n('fl_sus', HIT['few'] + .26, 79, .24, .6); c.n('fl_sus', HIT['few'] + .50, 81, .34, .65)
    for k, (t, s) in enumerate(zip((37.42, 37.66, 37.90, 38.14, 38.48), TH_MAJ)): d = (.22, .22, .22, .32, .42)[k]; c.n('hrn_sus', t, 50 + s, d, .6 + .08 * k, rel=.12); c.n('hrn_stac', t, 50 + s, .2, .6 + .08 * k); c.n('vln_sus', t, 74 + s, d, .5 + .1 * k); (c.n('tpt_sus', t, 62 + s, d, .6 + .1 * k) if k > 1 else 0)
    motor(c, 37.42, 38.90, lambda t: 50 if t < 37.9 else 55 if t < 38.4 else 57, .5, 1.0); [c.drum('snare', t, -22 + 9 * k / 14, k=(5, 1, 3, 2)[k % 4], secs=.14) for k, t in enumerate(np.arange(37.45, 38.90, .1042))]; [c.war(t, .4 + .05 * k, k) for k, t in enumerate(np.arange(37.66, 38.90, .1042))]; c.roll(37.6, 38.94, 45, -20, -2, 1); c.swell(38.95, 1.3, -6); return c.done(-19.5, stops=[(38.97, 99, .06)], verb=.32, secs=2.4, drums=1.5)
def m_J():
    """Secret Wars: everybody. Then the question"""
    c = Cue(38.958, DUR, 20, .4); t0 = HIT['wars']; tutti(c, t0, 38, .42, 1.0, 3); keys(c, t0, (38, 50, 57, 62, 65), .5, 1.0, -7); theme(c, 50, [t0 + .0, t0 + .21, t0 + .42, t0 + .63, t0 + .83], 40.38, 1.0, voices=('tpt', 'hrn', 'tbn', 'tuba')); motor(c, t0 + .21, 41.80, lambda t: 50 if t < 40.4 else 46 if t < 41.1 else 48, .9, .6); tutti(c, HIT['dec'], 34, .5, 1.0, 4); c.n('hrn_sus', 41.1, (48, 55, 60), .6, .8); c.n('tpt_sus', 41.1, (64, 67), .6, .7); [c.war(t, .85 if k % 2 else .6, k, (-.4, .4)[k % 2]) for k, t in enumerate(np.arange(t0 + .21, 41.8, .2083))]
    for k in range(4): t = HIT[f'q{k}']; m = (62, 65, 69, 74)[k]; c.n('xylo', t, m + 12, .3, .9); c.n('glock', t, m + 12, .6, .7); c.n('vln_pizz', t, (m, m + 12), .3, 1.0); c.n('tpt_stac', t, m, .2, .8); c.war(t, .9, k); c.n('hrn_stac', t, m - 12, .2, .8)
    c.n('vc_trem', 42.72, (45, 52), 1.6, .4, att=.3); c.n('vln_trem', 42.72, (73, 76, 81), 1.6, .4, att=.3); c.S.expr('vln_trem', [(0, 1), (42.7 - c.a, .6), (44.4 - c.a, 1.8)]); [c.sp('vc_sus', t, 57, .5 + .02 * k) for k, t in enumerate(np.arange(42.93, 44.42, .1042))]; [c.war(t, .4 + .055 * k, k, (-.4, .4)[k % 2]) for k, t in enumerate(np.arange(43.35, 44.42, .1042))]; c.roll(43.2, DUR - .01, 45, -18, -2, 1); c.swell(DUR - .01, 1.2, -6); return c.done(-18, stops=[(DUR - .012, 99, .012)], drums=3)
def glass(k=0, big=1.0):
    """a wall of glass bursts and rains down"""
    r = rng(200 + k); y = lay(2.2, (sat(crack(k, 14, 1800, 14000), 1.5), 0, .9), (R(427389, .085, .40, 1.5, 500, 15000, .0005, .1), 0, .6), (R(406718, 1.055, 1.40, 1.3, 700, 15000, .0005, .15), .01, .6), (sat(boom(70, .8, 40 + k), 1.3), 0, .55 * big)); z = np.zeros((int(2.2 * SR), 2)); n = 150
    for q in np.sort(r.exponential(.38, n)):
        if q > 1.9: continue
        f = r.uniform(2200, 9000); m = int(.16 * SR); tt = np.arange(m) / SR; g = (np.sin(2 * pi * f * tt) + .5 * np.sin(2 * pi * f * 1.51 * tt)) * np.exp(-tt * r.uniform(25, 70)) * r.uniform(.15, 1) * np.exp(-q * .9); i = int((q + .01) * SR); k_ = min(m, len(z) - i); z[i:i + k_] += pan(g, r.uniform(-.9, .9))[:k_]
    y = st(y); m = min(len(y), len(z)); return front(pk(y[:m] * .8 + pk(z)[:m] * .75), .6, .03, .0)
def grind(d, seed=0, sp=.5):
    """stone on stone, as heavy as a house"""
    a = R(172407, .3, min(4.0, .3 + d / sp * .7), sp, 50, 2600, .05, .2); b = R(340686, 7.1, 8.4, .45, 40, 1500, .05, .3); y = lay(d, (np.resize(a, int(d * SR)), 0, .7), (np.resize(b, int(d * SR)), 0, .5), (pk(S.rubble(d, 60, seed, 160, 1200)), 0, .75), (pk(air(d, lambda u, f: band(f, 90, .8) * np.sin(pi * np.clip(u, 0, 1)) ** .6, seed, .5)), 0, .7)); return pk(fade(sat(y, 1.4), .04, .15))
def groan(k=0, sp=.55, d=1.2):
    """a dead man wants something. No words, no blood"""
    a = R(413850, (2.75, 3.1, .2, 1.4)[k % 4], (2.75, 3.1, .2, 1.4)[k % 4] + d * sp, sp, 70, 3200, .06, .3); b = R(399642, 1.40, 1.40 + d * .40, .40, 70, 2400, .06, .3); t = T(d); f = (78, 92, 66, 104)[k % 4] * (1 + .10 * np.sin(2 * pi * 1.3 * t + k) - .12 * t / d); ph = 2 * pi * np.cumsum(f) / SR; y = sum(np.sin(ph * h) / h ** .9 * np.exp(-((h * 85 - 520) / 420) ** 2) for h in range(1, 22)) * np.sin(pi * np.clip(t / d, 0, 1)) ** .7 * (1 + .5 * np.sin(2 * pi * (24 + 5 * k) * t)); return pk(fade(lay(d, (a[:int(d * SR)], 0, .6), (b[:int(d * SR)], 0, .45), (pk(y), 0, .7)), .03, .2))
def fire(d, seed=0):
    r = rng(seed); n = int(d * SR); x = np.where(r.random(n) < 34 / SR, r.normal(0, 1, n) * (.5 + r.pareto(2.2, n)), 0); cr = pk(filt(np.clip(np.convolve(x, np.exp(-np.arange(400) / 60), 'same'), -4, 4), 700, 9000, 1)); return pk(fade(lay(d, (pk(air(d, lambda u, f: band(f, 170, 1.1) + .35 * band(f, 900, .9), seed, .8)), 0, .9), (st(cr), 0, .40)), .05, .1))
def effects():
    B = np.zeros((N, 2)); H = HIT; g = lambda t, x, v=0., p=None, at=0.: put(B, t, x, v, p, at); big = lambda f=46, k=1: front(lay(3.0, (sat(boom(f, 2.4, 20 + k, 1.0, 1.2), 1.3), 0, .9), (R(367622, .035, 2.2, .80, 60, 11000, .0006, .9, two=True), .004, .55), (crack(22 + k, 10, 900, 11000), 0, .8)), 1.0, .04, 0.)
    # ---- W01 the second Earth
    g(0.0, big(42, 1), -1.5); g(0.02, bolt(0, 2.2), -6, .3); g(.05, fade(pk(air(2.05, lambda u, f: band(f, 70 + 150 * u ** 2, 1.0) * (.25 + .75 * u ** 1.6) + .4 * band(f, 420 + 900 * u ** 2, .6) * u ** 2, 3, .8)), .1, .01), -5); [g(t, bolt(k + 1, 1.0, .8), v, p) for k, (t, v, p) in enumerate(((.42, -11, .5), (.83, -12, -.5), (1.25, -10, .5), (1.60, -9, -.4), (1.83, -8, .4)))]
    [g(t, lay(.6, (R(340494, .115, .4, s, 150, 7000, .0008, .15), 0, .7), (thud(80 * s, 90, .06, .3), 0, .5)), -15, p) for t, s, p in ((.35, .7, -.6), (.70, .55, .6), (1.05, .8, -.3), (1.42, .6, .5))]; g(1.0, fade(R(405029, 2.4, 3.6, .75, 200, 6000, .05, .3), .05, .3), -19, -.2); g(H['crack'], whoosh(.55, 160, 3200, .97, 1., 24, 3.0), -7, at=.53)
    g(H['crack'], blast(), -.5); g(H['shards'], glass(1), -3); g(2.35, whoosh(.60, 3000, 300, .15, 1.1, 30, 1, 1.5), -10)
    # ---- W02 the pieces
    for k, t in enumerate(JOIN): u = k / 29; g(t - .30, whoosh(.32, 200 + 40 * (k % 5), 1400, .93, .9, 60 + k, 2.4), -17 + 3 * u, (-.8, .8, -.3, .4)[k % 4]); g(t, lay(.9, (sat(boom((74, 66, 82, 58)[k % 4], .55, 50 + k, 1., .8), 1.3), 0, .9), (pk(S.rubble(.4, 60, k, 500, 3000)), .01, .30), (sat(R(386116, 0, .3, (.42, .5, .36)[k % 3], 120, 5000, .0006, .15), 1.3), 0, .35)), -11 + 4.5 * u, (-.6, .5, -.2, .7, 0)[k % 5])
    g(3.0, fade(hum(3.2, 74, 3, 1.02) * np.linspace(.4, 1, int(3.2 * SR)), .3, .05), -26); g(H['last'], big(44, 3), -1.5); g(H['last'], sparks(.5, 3), -12); g(H['last'] + .02, ignite(.7, 82, 4), -7); g(H['card'], slam(0, 1.3), -1.5, None, .13)
    # ---- W03 the border
    g(7.667, fade(R(414710, .5, 2.05, 1.0, 900, 12000, .02, .1), .02, .1), -15, -.5); g(7.80, R(332063, .05, 1.6, 1.05, 300, 9000, .01, .1), -20, -.7); g(7.70, fade(hum(1.46, 120, 4, 1.05), .1, .01), -24, .25); g(7.717, slam(2, .5), -8.5, None, .13); [g(t, lay(.2, (R(62304, 2.295, 2.45, 1.5, 200, 7000, .0008, .05), 0, .8)), -20, -.2) for t in (7.95, 8.30, 8.62)]; g(9.0, whoosh(.17, 900, 3000, .95, .9, 9), -15, at=.16)
    g(H['touch'], bolt(3, 1.3, 1.2), -2); g(H['touch'], sparks(.75, 6, 1.5), -7, .1); g(H['touch'], sat(modal(burst(2, rng(5), 200, 5000), [(196, .5, 1.), (247, .5, .9), (294, .4, .8), (588, .3, .5)], .8) * 2, 1.4), -9); g(H['touch'] + .02, whoosh(.8, 2200, 260, .08, 1., 31, 1, 1.6), -9, -.4); g(H['nope'], slam(1, 1.0), -3.5, None, .0); [g(9.30 + .30 * k, sat(pk(np.sign(np.sin(2 * pi * (440 if k % 2 else 554) * T(.24))) * .5), 1.) * .6, -21) for k in range(4)]; g(9.95, lay(.5, (R(62304, 1.405, 1.6, .7, 60, 6000, .0008, .08), 0, .8), (thud(80, 90, .06, .3), 0, .6)), -11, -.6)
    # ---- W04 the Thors
    g(H['thor'], bolt(0, 2.8, 1.2), -.5); g(H['thor'], big(46, 5), -3); g(10.95, fade(wind(4.2, 2, 340), .2, .2), -20); g(H['lift'] - .05, whoosh(.24, 260, 1500, .9, .9, 32, 2.2), -10, at=.22); g(H['bolt'], bolt(1, 2.0, 1.2), -2, -.2); g(H['bolt'] + .05, sparks(2.2, 8, 1.2) * np.linspace(1, .4, int(2.2 * SR)), -14, -.2)
    for k, t in enumerate((H['a0'], H['a1'], H['a2'])): g(t, bolt(2 + k, 2.0, 1.1), -2 + .6 * k, (-.6, .6, 0)[k]); g(t + .05, bolt(k, 1.4, .9), -7, (.6, -.5, .7)[k]); [g(t + .03 * j, whoosh(.40, 1500, 300, .2, .9, 70 + 9 * k + j, 1.2, 1.4), -14, (-.8, .8, -.4, .5)[j]) for j in range(4)]; g(t, boom(50 - 3 * k, 1.8, 60 + k, 1., 1.), -4)
    g(14.15, sparks(1.0, 9, 1.6), -12, .3)
    # ---- W05 the throne, the fall
    g(15.17, far(lay(1.8, (metal(.4, 0), 0, .8), (boom(40, 1.6, 9), 0, .6)), .7), -10); g(15.217, slam(2, .5), -8.5, None, .13); g(15.2, fade(fire(2.1, 4), .1, .03), -20); g(15.2, fade(hum(2.1, 55, 4, .9), .2, .03), -24); g(H['no'], lay(.3, (R(434143, .685, .85, 1.1, 120, 8000, .0006, .08), 0, .9)), -9, -.2); g(16.95, whoosh(.38, 120, 2200, .97, 1., 33, 3.0), -9, at=.375); g(H['zap'], bolt(4, 1.6, 1.3), 0); g(H['zap'], big(50, 7), -4); g(H['zap'] + .02, sparks(.35, 7, 1.6), -9)
    g(H['fall'], whoosh(1.45, 420, 1500, .72, 1., 34, 1.2, .9), -6, .1); g(17.65, fade(wind(1.45, 6, 700, .6) * np.linspace(.4, 1.3, int(1.45 * SR))[:, None], .05, .05), -10); [g(17.75 + .16 * k, R(280205, 7.15, 7.42, 1.2 + .05 * k, 250, 8000, .01, .06), -15, (-.4, .4)[k % 2]) for k in range(8)]
    d = 1.15; t = T(d); f = 520 * 2 ** (.35 * np.sin(2 * pi * 6.5 * t) / 12 * 2 - 1.1 * (t / d) ** 1.3); ph = 2 * pi * np.cumsum(f) / SR; y = sum(np.sin(ph * h) * a for h, a in ((1, 1.), (2, .8), (3, .55), (4, .3), (5, .22), (6, .12))) * np.minimum(1, t / .03) * np.minimum(1, (d - t) / .25); g(17.76, S.wet(pk(filt(sat(y, 1.3), 300, 4200)), 'cloud', .30, .9, 1.2), -13, .15)
    # ---- W06 behind the wall
    g(19.21, fade(wind(2.4, 9, 230, .7), .1, .1), -15); [g(t, S.wet(groan(k, sp, dd), 'cloud', .25, .9, 1.2), v, p) for k, (t, sp, dd, v, p) in enumerate(((19.35, .55, 1.0, -16, -.6), (19.70, .45, 1.1, -15, .6), (20.25, .60, 1.2, -9, -.3), (20.45, .50, 1.1, -10, .5), (20.75, .42, .85, -8, 0)))]; [g(t, heart(), v) for t, v in ((19.40, -9), (19.86, -8))]; g(H['light'], bolt(2, 1.8, 1.2), -1.5, -.3); g(H['light'], big(48, 9), -4); g(H['light2'], bolt(3, 1.1, .9), -8, .3); [g(t, lay(.3, (R(62304, 2.295, 2.62, .7, 60, 4000, .0008, .1), 0, .8), (thud(60, 90, .07, .3), 0, .6)), -14, p) for t, p in ((20.66, -.4), (20.81, .5), (20.97, -.2), (21.12, .3), (21.28, -.5), (21.42, .4))]
    # ---- W07 the wall is alive
    g(21.625, fade(wind(1.9, 11, 300, .7), .1, .2), -21); g(23.20, grind(.95, 3, .5), -6, None, .0); g(H['open'], grind(.75, 5, .62), -3); g(H['open'], sat(boom(38, 2.2, 13, .8, 1.2), 1.3), -5); [g(H['open'] + .10 + .13 * k + .02 * (k % 3), lay(.3, (R(386208, .285, .33, .35 + .05 * (k % 3), 200, 5000, .0004, .05), 0, .7), (thud(140 - 8 * k, 100, .03, .15), 0, .5)), -15 - .8 * k, (-.5, .5)[k % 2]) for k in range(9)]; g(23.95, S.wet(giant_breath(1.35, True, 5), 'cloud', .2, .9, 1.2), -8); [g(t, grind(.26, 6 + k, .8), -11, p) for k, (t, p) in enumerate(((24.20, -.4), (24.80, .4), (25.35, 0), (25.47, 0)))]; g(H['blink'], lay(.4, (R(412550, .285, .45, .42, 80, 3500, .0006, .08), 0, .9), (thud(90, 90, .05, .2), 0, .6)), -8); g(H['card2'], slam(0, 1.3), -1.5, None, .13); g(H['card2'], boom(44, 1.8, 15, 1., 1.2), -4)
    # ---- W08 the sun
    g(27.125, whoosh(1.2, 160, 900, .35, 1.1, 36, 1.3, 1.3), -10); g(27.15, fade(fire(7.3, 7) * np.interp(np.linspace(0, 1, int(7.3 * SR)), (0, .48, .68, .72, 1), (.55, .45, .6, 1.5, 1.3))[:, None], .3, .1), -12); [g(27.20 + .8378 * k, heart(), -13 + .4 * k) for k in range(8)]; g(H['name2'], slam(1, 1.1), -3, None, .13); g(H['eye'] - .05, whoosh(.55, 300, 1200, .5, .9, 37), -14); g(H['tear'], fade(R(182359, .3, 1.1, .8, 600, 9000, .05, .3), .05, .3), -19)
    g(H['burn'], big(46, 11), -3); g(H['burn'], ignite(1.2, 70, 9), -4); g(H['burn'] + .02, whoosh(1.3, 1400, 240, .12, 1.1, 38, 1, 1.3), -6)
    # ---- W09 only a few; they are coming
    g(34.46, fade(wind(3.0, 13, 260, .6), .3, .3), -22); g(H['few'] - .10, S.wet(R(333412, .05, 1.0, .95, 200, 9000, .01, .2), 'cloud', .2, .9, 1.2), -14); g(H['come'] - .15, fade(pk(air(1.62, lambda u, f: (band(f, 260 + 1100 * u ** 1.4, .9) + .5 * band(f, 90 + 60 * u, .8)) * (.08 + .92 * u ** 2), 14, .8)), .1, .01), -4, .1); g(H['come'], fade(fire(1.45, 8) * np.linspace(.1, 1.2, int(1.45 * SR))[:, None], .1, .01), -9, .2); g(H['end'], big(48, 12), -3)
    # ---- W10 the question
    g(H['wars'], slam(2, 1.3), -1.5, None, .13); g(H['dec'], slam(0, .9), -5, None, .13); g(41.55, whoosh(.45, 300, 1200, .6, .9, 40), -13); [g(H[f'q{k}'], lay(.6, (slam(k, .4), 0, .8), (R(434143, (.685, 2.095, 3.475, .685)[k], (.685, 2.095, 3.475, .685)[k] + .15, 1.0 + .12 * k, 120, 9000, .0006, .08), .13, .6)), -5.5, (-.35, .35, .3, -.3)[k], .13) for k in range(4)]; g(DUR, whoosh(1.1, 150, 3400, .985, 1.0, 29, 2.8), -5, at=1.09); B[-int(.004 * SR):] *= np.linspace(1, .4, int(.004 * SR))[:, None]
    return filt(B, 28)
def load_music():
    M = np.zeros((N, 2))
    for w in 'ABCDEFGHIJ': y = np.load(f'{O}mus_{w}.npy').astype(np.float64); a = json.load(open(f'{O}mus_{w}.json')); i = int(round(a * SR)); y = y[-i:] if i < 0 else y; put(M, max(0, a), y)
    return M
if __name__ == '__main__':
    todo = sys.argv[1:]; t0 = time.time()
    if 'mus' in todo:
        for w in [q for q in todo if len(q) == 1] or list('ABCDEFGHIJ'): t1 = time.time(); y, a = globals()['m_' + w](); np.save(f'{O}mus_{w}.npy', y.astype(np.float32)); json.dump(a, open(f'{O}mus_{w}.json', 'w')); orch._C.clear(); gc.collect(); print('music', w, f'{len(y) / SR:.1f} s, made in {time.time() - t1:.0f} s', flush=True)
    if 'fx' in todo: np.save(O + 'fx.npy', effects().astype(np.float32)); print('effects', round(time.time() - t0), 's', flush=True)
    if 'mix' in todo: mix('stems' in todo)
