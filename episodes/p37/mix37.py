# mix37.py: every sound of the long film NEVER PULL THE ROPE: effects, our own melody by the real orchestra, voices, mix.
#   python3 mix37.py [check]     timeline.json + voices.json + v/final_*.wav -> build/mix.wav (48 kHz stereo, exactly as long as the film, loops)
import sys, os, json; sys.path.insert(0, '/home/claude/bl'); sys.dont_write_bytecode = True
import numpy as np, soundfile as sf; import soundkit as S; from soundkit import *
from soundkit import rng, db
P = '/home/claude/p37'; B = P + '/build'; VO_ = P + '/v'; D = json.load(open(B + '/timeline.json')); VL = json.load(open(B + '/voices.json'))['lines']; C, EV, L = D['cuts'], D['events'], D['lines']; END = D['end']; DU = D['dur']; said = lambda k: L[k] + VL[k]['len']
S.start(D, VL, cuts=(EV['yank'] + 1.22, EV['pull'] - .60, EV['nose'] + .02, C['i1'] + .02, EV['open'] - .55)); N = S.N; w = lambda k, i: L[k] + VL[k]['words'][min(i, len(VL[k]['words']) - 1)]['start']
def fx(name, a=0.0, b=None, sp=1.0):
    """one of our finished sounds from the earlier films"""
    for p in ('p31', 'p32', 'p30'):
        f = f'/home/claude/{p}/build/fx/{name}.wav'
        if os.path.exists(f): x, sr = sf.read(f, dtype='float64'); x = x[int(a * sr):int(b * sr) if b else None]; return x if sp == 1 else soxr.resample(x, sr * sp, SR)
    raise SystemExit('no sound ' + name)
ONLY = sys.argv[1:]
# ================================================================ THE MELODY. (note, start, length) in eighths; one bar = 8. Rhythm 3 + 3 + 2: long short long short long
TH = [[(83, 0, 2), (84, 2, 1), (83, 3, 2), (79, 5, 1), (82, 6, 2)], [(83, 0, 2), (84, 2, 1), (83, 3, 2), (79, 5, 1), (76, 6, 2)], [(81, 0, 2), (83, 2, 1), (81, 3, 2), (76, 5, 1), (79, 6, 2)], [(78, 0, 2), (79, 2, 1), (78, 3, 2), (75, 5, 1), (71, 6, 2)]]          # minor: "NE-ver PULL the ROPE"
TJ = [[(83, 0, 2), (84, 2, 1), (83, 3, 2), (79, 5, 1), (81, 6, 2)], [(79, 0, 2), (81, 2, 1), (79, 3, 2), (76, 5, 1), (74, 6, 2)], [(84, 0, 2), (86, 2, 1), (84, 3, 2), (81, 5, 1), (78, 6, 2)], [(79, 0, 2), (81, 2, 1), (83, 3, 2), (86, 5, 1), (91, 6, 2)]]          # major: Lulu, and everything that turns out well
CHm = [(40, (47, 52, 55, 59)), (36, (48, 52, 55, 59)), (45, (45, 52, 57, 60)), (35, (47, 54, 57, 63))]; CHj = [(43, (47, 50, 55, 59)), (36, (48, 52, 55, 62)), (38, (50, 54, 57, 60)), (43, (47, 50, 55, 62))]
def groove(c, t0, t1, e, ch, v=.5, bass='cb_sus', arp='harp', pat=(0, 1, 2, 3, 2, 1, 2, 3), up=12, beat=0.0, pad=0.0, first=0):
    """one bar of 8 eighths after the other from t0 to t1: bass note, broken chord, soft beat, warm strings"""
    b = 0
    while t0 + b * 8 * e < t1 - .02:
        T_ = t0 + b * 8 * e; root, ns = ch[(b + first) % len(ch)]; ln = min(8 * e, t1 - T_)
        if bass: c.n(bass, T_, root if root < 60 else root - 12, min(ln, 3 * e) * .95, v * .9, att=.012, rel=.12); (c.n(bass, T_ + 3 * e, root if root < 60 else root - 12, min(ln - 3 * e, 3 * e) * .95, v * .7, att=.012, rel=.12) if ln > 3.4 * e else None)
        for i in range(8):
            t = T_ + i * e
            if t > t1 - .03: break
            if arp: c.n(arp, t, ns[pat[i]] + up, e * 1.6, v * (1.0 if i in (0, 3, 6) else .68))
            if beat and i in (0, 3, 6): c.put(KICK if i != 6 else KICK * .7, t, beat)
            if beat and i in (2, 4, 7): c.put(HAT, t, beat * .32)
            if beat and i == 4: c.put(RIM, t, beat * .55)
        if pad: c.ch('vla_sus', T_, ns[1:3], ln + .05, pad, att=.25, rel=.3, legato=True); c.ch('vc_sus', T_, (ns[0],), ln + .05, pad, att=.25, rel=.3, legato=True)
        b += 1
    return b
def tune(c, t0, t1, e, bars, insts, v=.7, first=0, octave=0, cut_=True):
    """the melody, bar after bar, in several instruments: insts = ((instrument, semitones, loudness), ...)"""
    b = 0
    while t0 + b * 8 * e < t1 - .1:
        for m, a, d in bars[(b + first) % len(bars)]:
            t = t0 + (b * 8 + a) * e
            if t > t1 - .08: break
            for i, s_, g in insts: c.n(i, t, m + s_ + 12 * octave, min(d * e * 1.02, t1 - t + .1), v * g * (1.0 if a in (0, 3, 6) else .8), **(dict(att=.05, rel=.16, legato=True) if i.endswith('_sus') and i[:3] in ('vln', 'vla', 'vc_') else {}))
        b += 1
_k = T(.30); KICK = st(np.sin(2 * pi * np.cumsum(52 + 95 * np.exp(-_k * 38)) / SR) * np.exp(-_k / .085) * np.minimum(1, _k / .002)); _r = rng(5); HAT = st(pk(filt(_r.normal(0, 1, int(.06 * SR)) * np.exp(-T(.06) / .014), 6500, None))); RIM = st(pk(filt(_r.normal(0, 1, int(.05 * SR)) * np.exp(-T(.05) / .006), 900, 5200) + .8 * np.sin(2 * pi * 820 * T(.05)) * np.exp(-T(.05) / .010)))
def music():
    # 1 the rope: the melody at once, under the first word (its first note rings over from the end of the film)
    e = .270; b1, b2 = C['b1'], C['b2']; c = Cue(0, b1, .36, 2.6, .5); tune(c, 0, b1, e, TH, (('glock', 12, .8), ('harp', 0, .9), ('piano', -12, .5)), .85); groove(c, 0, b1, e, CHm, .55, 'cb_sus', 'piano', up=0, pad=.32, beat=.16); c.hit('gong', 0, .30, k=0); t = w('a2', 2); c.hit('timp', t, .5, midi=40); c.ch('vc_trem', L['a2'] + .2, (40, 41), b1 - L['a2'] - .2, .42, att=.4); c.done(-20.0)
    c = Cue(b1, b2 + .1, .40, 3.0, .4); n = int((b2 - b1) / .09)      # nobody knows what is at the top: it climbs and does not arrive
    for i in range(n): m = (52, 55, 59, 64, 67, 71, 76, 79, 83, 88, 91, 95)[min(11, i * 12 // n)] ; c.n('harp', b1 + i * .09, m, .5, .35 + .4 * i / n)
    c.ch('vln_trem', b1, (76, 83), b2 - b1, .45, att=.6); c.ch('cb_sus', b1, (28, 40), b2 - b1, .5, att=.2); c.swell(b2, 1.2, .30); c.done(-21.0)
    # 2 the neighbor on tiptoe, then he is gone
    y = EV['yank']; c = Cue(b2, y - .02, .16, .9, .15); e = .235; i = 0
    while b2 + .10 + i * e < y - .30: t = b2 + .10 + i * e; c.n('bsn_stac', t, (40, 47, 43, 47, 40, 47, 42, 46)[i % 8], .14, .72); (c.n('vln_pizz', t, (64, 67, 71, 67, 64, 67, 70, 67)[i % 8], .15, .55) if i % 2 else None); (c.n('cl_stac', t, (71, 0, 72, 71, 0, 67, 70, 0)[i % 8], .12, .5) if (71, 0, 72, 71, 0, 67, 70, 0)[i % 8] else None); i += 1
    c.hit('timp_roll', y - .55, .28, k=0, secs=.55); c.done(-19.0, .02)
    c = Cue(y, y + 1.15, .30, 1.8, .4); c.slide((('vln_sus', (64, 67, 71)), ('vla_sus', (52, 59))), y + .30, y + 1.10, ((0, 0), (1, 22)), .9, .9, ((0, 1), (.7, .8), (1, .15))); cluster(c, y + .28, .16, .85); c.hit('bass', y + .28, .7, k=0); c.done(-12.5, None, .1)
    t = C['b3']; c = Cue(t, C['c1'] - .02, .22, 1.2, .3); c.n('bsn_stac', t + .10, 47, .2, .7); c.n('bsn_stac', t + .26, 43, .2, .6); q = said('b3') + .06; [c.n(i_, q + a, m - o, .16, .75) for a, m in ((0, 79), (.17, 82)) for i_, o in (('vln_pizz', 12), ('bsn_stac', 36), ('cl_stac', 0))]; c.done(-21.0)
    # 3 the walk: a slow march, the melody in the clarinet; every step of the thing in the hills is the whole brass
    e = .250; a, z = C['c1'], C['c2']; c = Cue(a, z, .24, 1.6, .3); groove(c, a, z, e, CHm, .55, 'cb_sus', 'vln_pizz', (0, 2, 1, 2, 3, 2, 1, 2), 12, .22, .26); tune(c, a, z, e, TH, (('cl_stac', 0, .7), ('fl_sus', 0, .45), ('harp', 0, .5)), .8); c.done(-20.5)
    s0, s1 = EV['steps']; a, z = z, C['c3']; c = Cue(a, z, .40, 2.8, .6); c.ch('vc_trem', a, (40, 41), z - a, .55, att=.2); c.ch('vln_trem', a, (76, 77), z - a, .38, att=.7); c.ch('cb_sus', a, (28, 29), z - a, .6, att=.2)
    for t, v in ((s0, .72), (s1, 1.0)): c.ch('tuba_sus', t, (40, 34), .65, v, att=.004, rel=.3); c.ch('tbn_sus', t, (40, 46, 47), .6, v, att=.004, rel=.3); c.ch('hrn_sus', t, (52, 58), .6, v * .8, att=.01, rel=.3); c.hit('bass', t, .9 * v, k=0); c.hit('timp', t, .7 * v, midi=40); c.hit('gong', t, .22 * v, k=3)
    c.done(-14.5, .05, .1)
    a, z = z, C['d1']; c = Cue(a, z, .5, 4.0, .3); e = .36; tune(c, a + .12, z - .05, e, TH, (('vln_sus', 0, .55), ('piano', 0, .5)), .62); c.ch('vla_sus', a, (52, 59), z - a, .30, att=.6); c.ch('cb_sus', a, (28,), z - a, .35, att=.6); c.done(-22.0)
    # 4 Lulu: the same melody in major, small and cheeky
    a, d2, z = C['d1'], C['d2'], EV['tug']; e = .205; q = EV['lulu'] - .05; c = Cue(a, q, .30, 1.8, .2); c.ch('vln_trem', a, (82, 83), q - a, .40, att=.2); c.n('piano', a + .02, 35, 1.2, .6); c.n('glock', a + .5, 94, 1.0, .35); c.done(-23.0, .02)      # dark kitchen: is it a ghost?
    c = Cue(q, z, .18, 1.0, .05); groove(c, q, z - .05, e, CHj, .55, None, 'vln_pizz', (0, 2, 1, 2, 3, 2, 1, 2), 12, .12); tune(c, q, z - .1, e, TJ, (('cl_stac', -12, .7), ('glock', 12, .6), ('vln_pizz', 0, .6)), .8); i = 0
    while q + i * 4 * e < z - .2: c.n('bsn_stac', q + i * 4 * e, (43, 38, 36, 43, 38, 45, 43, 38)[i % 8], .16, .6); i += 1
    for i, t in enumerate(EV['bonk']): c.n('xylo', t, (91, 87, 79)[i], .2, .9); c.n('piano', t, (43, 40, 36)[i], .3, .7); c.hit('snare', t, .16 + .08 * i, k=3)
    c.done(-20.5, .015)
    k, z = EV['click'], C['e1']; c = Cue(C['d4'], k, .3, 1.8, .1); c.ch('vla_sus', C['d4'], (55, 59), k - C['d4'], .36, att=.3); c.n('harp', C['d4'] + .05, 67, .8, .5); c.n('harp', C['d4'] + .45, 71, .8, .5); c.n('harp', C['d4'] + .85, 74, .8, .55); c.done(-23.0, .03)
    c = Cue(k, z, .4, 2.4, .5); [c.n('glock', k + i * .045, m, .8, .5) for i, m in enumerate((83, 86, 91, 95, 98))]; [c.n('harp', k + i * .045, m, 1.2, .6) for i, m in enumerate((67, 71, 74, 79, 83, 86))]; c.ch('vln_sus', k + .1, (74, 79, 83), z - k, .55, att=.10, rel=.4); c.ch('vla_sus', k + .1, (55, 62), z - k, .5, att=.1, rel=.4); c.n('cb_sus', k + .1, 43, z - k, .5, att=.1, rel=.4); c.done(-19.5)
    # 5 the footprints come closer: low strings, one more semitone of fear in every picture
    a, z = C['e1'], EV['fits'] - .35; e = .20; c = Cue(a, z, .28, 1.8, .1); i = 0
    while a + i * e < z - .05: u = i * e / (z - a); m = (40, 40, 41, 40, 46, 40, 41, 40)[i % 8] + (0 if a + i * e < C['e2'] else 1 if a + i * e < C['e3'] else 2); c.n('vc_sus', a + i * e, m, e * .8, .42 + .40 * u, att=.006, rel=.05); (c.n('cb_sus', a + i * e, m - 12, e * .8, .42 + .4 * u, att=.006, rel=.05) if i % 2 == 0 else None); i += 1
    ticks(c, a, z, e, .08, .22, 3); [(c.ch('piano', C[k_], (28, 40), .8, .7), c.hit('timp', C[k_], .45, midi=40)) for k_ in ('e1', 'e2', 'e3')]; c.ch('vln_trem', C['e3'], (80, 81), z - C['e3'], .5, att=.8); c.done(-19.0, .02)
    f = EV['fits']; c = Cue(f - .02, C['f1'], .45, 3.0, .5); t = said('fits') + .05; c.ch('tuba_sus', t, (40,), .9, .8, att=.01, rel=.5); c.ch('tbn_sus', t, (46, 52), .9, .7, att=.01, rel=.5); c.ch('piano', t, (28, 29, 40), 1.4, .9); c.hit('bass', t, .6, k=0); c.hit('gong', t, .3, k=0); c.done(-15.0, None, .1)
    # 6 he follows them: the melody walks, every place has its own colour
    a, z = C['f1'], C['f5']; e = .235; c = Cue(a, z, .28, 1.8, .15); groove(c, a, z, e, CHm, .55, 'cb_sus', 'harp', (0, 2, 1, 3, 2, 3, 1, 2), 12, .30, .30); tune(c, a, C['f3'], e, TH, (('cl_stac', 0, .8), ('vln_pizz', 0, .7)), .8); nb = int(np.ceil((C['f3'] - a) / (8 * e))); tune(c, C['f3'], C['f4'], e, [[(88, 0, 1), (86, 1, 1), (83, 2, 1), (81, 3, 1), (79, 4, 1), (76, 5, 3)]], (('harp', 0, .9), ('fl_sus', 0, .8), ('glock', 0, .5)), .8)
    t = C['f4']; c.ch('hrn_sus', t, (52, 55, 59), z - t, .5, att=.5); c.n('tuba_sus', t, 40, z - t, .45, att=.4); c.hit('timp_roll', t + .8, .25, k=0, secs=z - t - .8); c.swell(z, 1.0, .28); c.done(-19.5, .02)
    a, k = C['f5'], EV['fridge']; e = .22; c = Cue(a, k, .22, 1.2, .05); tune(c, a + .05, k - .1, e, TJ, (('glock', 12, .7), ('vln_pizz', 0, .6)), .75); c.done(-23.0, .02)
    a, z = C['f6'], C['g1']; s_ = EV['see']; c = Cue(k + .1, z, .5, 4.0, .4); c.ch('vla_sus', a, (55, 60), s_ - a, .38, att=.5, legato=True); c.ch('vc_sus', a, (48, 52), s_ - a, .4, att=.5, legato=True); c.ch('vln_sus', a + .3, (71, 76), s_ - a - .3, .36, att=.6, legato=True); c.ch('vla_sus', s_, (55, 59, 62), z - s_, .6, att=.15, legato=True); c.ch('vc_sus', s_, (43, 50), z - s_, .6, att=.15, legato=True); c.n('cb_sus', s_, 31, z - s_, .6, att=.15); c.ch('vln_sus', s_, (74, 79, 83), z - s_, .6, att=.15, legato=True); c.n('harp', s_, 67, 1.2, .7); c.n('harp', s_ + .12, 74, 1.2, .7); c.n('harp', s_ + .24, 83, 1.4, .7); c.done(-19.0)      # he understands: warm, a little sad
    # 7 the moon goes out
    a, g2, g3 = C['g1'], C['g2'], C['g3']; c = Cue(a, g2, .42, 3.0, .4); e = .34; tune(c, a + .05, a + 2.75, e, TH, (('glock', 12, .6), ('harp', 0, .6)), .6); c.ch('cb_sus', a, (28, 29), g2 - a, .8, att=1.2); c.ch('vc_trem', a + .5, (40, 41, 46), g2 - a - .5, .7, att=1.6); c.ch('tuba_sus', a + 1.6, (40, 39), g2 - a - 1.6, .8, att=1.6); c.ch('hrn_sus', a + 2.2, (46, 47, 52), g2 - a - 2.2, .7, att=1.4)
    for i in ('cb_sus', 'vc_trem', 'tuba_sus', 'hrn_sus'): c.expr(i, (a, .15), (a + 2.2, .5), (g2, 1.25))
    c.hit('timp_roll', g2 - 1.5, .4, k=1, secs=1.5); c.done(-16.0, .03)
    t = said('g2') + .06; c = Cue(g2, g3, .42, 3.0, .1); c.ch('vln_trem', g2, (76, 77, 82), t - g2, .30, att=.2); cluster(c, t, .42, .95); c.hit('bass', t, .9, k=0); c.hit('gong', t, .5, k=3); c.done(-12.0, .03, .1)
    a, z = g3, C['g5']; e = .115; c = Cue(a, z, .22, 1.4, .05); n = int((z - a) / e)
    for i in range(n): t = a + i * e; u = i / n; m = (52, 52, 59, 52, 60, 52, 59, 58)[i % 8] + (0 if u < .55 else 2 if u < .78 else 4); c.n('vla_sus', t, m, e * .8, .55 + .35 * u, att=.004, rel=.04); c.n('vc_sus', t, m - 12, e * .8, .55 + .35 * u, att=.004, rel=.04); (c.n('bsn_stac', t, m - 12, e, .6) if i % 2 == 0 else None); (c.put(KICK, t, .30) if i % 8 in (0, 3, 6) else None); (c.hit('timp', t, .35 + .3 * u, midi=40) if i % 16 == 0 else None)
    tune(c, C['g4'], z - .05, .1455, [[(83, 0, 2), (84, 2, 1), (83, 3, 2), (79, 5, 1), (82, 6, 2)], [(86, 0, 2), (87, 2, 1), (86, 3, 2), (82, 5, 1), (85, 6, 2)]], (('hrn_sus', -24, .8), ('tpt_stac', -12, .4), ('vln_sus', 0, .7)), .8); c.swell(z, 1.0, .35); c.done(-17.0, .02)
    # 8 the rope: one high note, he pulls, and the melody answers: PULL ... ROPE
    a, p, o = C['g5'], EV['pull'], EV['ow']; c = Cue(a, p - .02, .4, 2.8, .05); c.ch('vln_sus', a, (88, 83), p - a, .30, att=.4, legato=True); c.n('cb_sus', a, 28, p - a, .45, att=.4); c.done(-25.0, .02)
    e8 = (o - p) / 3; c = Cue(p, C['h1'], .45, 3.4, .5); [(c.n('glock', p + q_ * e8, m + 12, 1.2, .8), c.n('harp', p + q_ * e8, m, 1.4, .9), c.n('piano', p + q_ * e8, m - 12, 1.2, .6)) for m, q_ in ((83, 0), (79, 2), (82, 3))]; c.ch('piano', p, (28, 40), 1.2, .8); c.hit('timp', p, .55, midi=40); c.ch('tuba_sus', o + .05, (39,), 1.2, .7, att=.2, rel=.5); c.ch('tbn_sus', o + .05, (46, 51), 1.2, .6, att=.2, rel=.5); c.ch('hrn_sus', o + .05, (55, 58), 1.2, .55, att=.25, rel=.5); c.hit('gong', o, .22, k=0); c.done(-17.0)
    # 9 silence, one drop; three fingertips = three notes of the melody, as heavy as houses
    a, h2 = C['h1'], C['h2']; tk = EV['tok']; h3, no = C['h3'], EV['nose']; c = Cue(a, tk[0], .5, 3.4, .1); c.ch('vln_sus', a + .1, (88, 89), tk[0] - a - .1, .26, att=1.0, legato=True); c.ch('vc_trem', h2, (40, 41), tk[0] - h2, .5, att=.8); c.ch('cb_sus', h2, (28, 29), tk[0] - h2, .55, att=.8); c.done(-23.5, .02)
    c = Cue(tk[0], h3 + .1, .34, 2.2, .4)
    for i, t in enumerate(tk):
        m = (47, 48, 46)[i]; nx = tk[i + 1] if i < 2 else h3; d = min(.36, (nx - t) * .8); v = .86 + .07 * i; c.n('tuba_sus', t, m, d, v, att=.003, rel=.12); c.ch('tbn_sus', t, (m, m + 12), d, v, att=.003, rel=.12); c.n('hrn_sus', t, m + 12, d, v * .9, att=.004, rel=.12); c.n('cb_sus', t, m - 12, d, v, att=.004, rel=.12); c.n('vc_sus', t, m, d, v, att=.004, rel=.12); c.ch('piano', t, (m - 12, m, m - 11), .7, v); c.hit('timp', t, .6 * v, midi=m); c.hit('bass', t, .6 * v, k=(0, 4, 5)[i]); c.ch('vln_trem', t + .06, (76 + i, 77 + i, 82 + i), nx - t - .06, .42 + .1 * i, att=.05, rel=.05)
    c.done(-12.5, None, .1)
    r = rng(77); c = Cue(h3, no, .36, 2.4, .0)
    for i, (inst, m) in enumerate((('vln_sus', 86), ('vln_sus', 83), ('vln_trem', 79), ('vln_sus', 76), ('vla_sus', 74), ('vla_sus', 70), ('vc_sus', 65), ('vc_sus', 58))): q = np.cumsum(r.uniform(-3.0, 1.6, 5)); c.slide(((inst, (m,)),), h3, no, tuple((j / 5, 1.5 + (q[j - 1] if j else 0)) for j in range(5)) + ((1, 1.5 + q[4]),), .60, .40, ((0, 0), (.10 + .06 * (i % 4), .5 + .3 * r.random()), (.55, r.uniform(.4, 1)), (1, .9)))
    ticks(c, h3 + .1, no - .05, .095, .05, .22, 8, .45); c.done(-20.0, .045)
    # 10 up: a wave from the street to the clouds, and there the melody with the whole orchestra, slow and sad and wide
    a, z = C['h4'], C['i1']; c = Cue(a, z, .30, 2.0, .05); n = max(8, int((z - a) / .125)); s_ = (z - a) / n
    for i in range(n):
        t = a + i * s_; m = MOTIF[i % 5] - 24 + 4 * (i // 5); v = .55 + .42 * i / n; c.n('vln_sus', t, max(55, min(88, m)), s_ * 1.05, v, att=.006, rel=.05); c.n('vla_sus', t, max(48, min(84, m - 12)), s_, v, att=.006, rel=.05); c.n('harp', t, m, .4, v); (c.n('tuba_sus', t, 36 + i // 5, s_ * 4.6, v, att=.02), c.hit('timp', t, .5 * v, midi=43)) if i % 5 == 0 else None
    c.ch('hrn_sus', a + .3, (52, 55, 60), z - a - .3, .85, att=.9); c.hit('timp_roll', a + .3, .45, k=0, secs=z - a - .3); c.swell(z, 1.4, .8); c.done(-14.0, .02)
    a, z = C['i1'], L['who'] - .25; c = Cue(a, z, .46, 4.0, .4); e2 = (z - a) / 8.2; c.hit('crash', a, .6, k=1); c.hit('gong', a, .5, k=3); c.hit('bass', a, .6, k=0)
    for i in range(5):
        t = a + BEAT[i] * e2; d = (BEAT[i + 1] if i < 4 else 8.4) * e2 - BEAT[i] * e2; H = CHORDS[i]; m = MOTIF[i]; k_ = dict(att=.012, rel=.2); c.ch('hrn_sus', t, (m - 24,), d, .95, **k_); c.ch('vln_sus', t, (m, m - 12), d, .95, **k_); c.ch('vla_sus', t, H['vla'], d, .9, **k_); c.ch('tbn_sus', t, H['vc'], d, .8, **k_); c.n('tuba_sus', t, H['cb'][0], d, .9, **k_); c.ch('cb_sus', t, (H['cb'][0] - 12, H['cb'][0]), d, .95, **k_); c.ch('vc_sus', t, H['vc'], d, .9, **k_); c.n('glock', t, m + 12, .8, .7)
    c.done(-11.5, None, .15)
    T4 = [L['who'] - .30] + [w('who', i) - .04 for i in range(4)]; e10 = C['j1']; c = Cue(L['who'] - .35, e10 + .1, .50, 4.2, .8)
    for i, t in enumerate(T4):
        nx = T4[i + 1] if i < 4 else e10; d = nx - t; H = CHORDS[i]; at = .28 if i else .3
        for sec, inst, v in (('cb', 'cb_sus', .50), ('vc', 'vc_sus', .52), ('vla', 'vla_sus', .55), ('vln', 'vln_sus', .50)): c.ch(inst, t, H[sec], d + .10, v, att=at, rel=.55, legato=True)
        c.n('vln_sus', t, MOTIF[i], d + .06, .60, att=at * .6, rel=.5, legato=True); c.n('harp', t + .02, MOTIF[i], 1.6, .55); c.n('harp', t + .02, H['cb'][0] + 12, 1.6, .45)
    c.done(-18.0, None, .3)
    # 11 he looks exactly like Lulu: her melody, slow, one piano. Then the hair opens
    a, pa, op = C['j1'], EV['part'], EV['open']; c = Cue(a, pa + .1, .5, 3.6, .4); e = .27; t = C['j2'] - .05; c.ch('vla_sus', a, (52, 59), t - a, .32, att=.4); c.n('cb_sus', a, 40, t - a, .35, att=.4); tune(c, t, pa, e, TJ, (('piano', -12, .8), ('harp', 0, .5), ('glock', 12, .3)), .62); b = groove(c, t, pa, e, CHj, .34, 'cb_sus', None, pad=.30); c.done(-22.0)
    c = Cue(pa, op - .45, .40, 2.6, .0); u = op - .45 - pa; c.slide((('vln_sus', (67, 71, 74)), ('vla_sus', (55, 59))), pa, op - .45, ((0, 0), (1, 7)), .7, .9, ((0, .1), (1, 1.1))); c.swell(op - .45, min(u, 1.2), .4); [c.n('harp', pa + i * u / 14, 55 + (0, 4, 7, 12, 16, 19, 24, 28, 31, 36, 40, 43, 48, 52)[i] - 0, .5, .35 + .04 * i) for i in range(12)]; c.done(-18.0, .02)
    c = Cue(op, L['ghi'] - .1, .5, 4.0, .5); c.ch('vln_sus', op, (91 - 7, 88), 1.3, .35, att=.02, legato=True); c.n('glock', op, 95, 1.4, .8); c.n('harp', op, 83, 1.4, .8); c.hit('tri', op, .15, k=0); c.done(-20.5)
    g = L['ghi']; z = C['k1']; c = Cue(g - .35, z + .1, .5, 4.0, .4); c.ch('vla_sus', g - .3, (55, 59, 62), z - g + .3, .5, att=.6, legato=True); c.ch('vc_sus', g - .3, (43, 50), z - g + .3, .5, att=.6, legato=True); c.ch('vln_sus', g - .2, (74, 79), z - g + .2, .45, att=.6, legato=True); [c.n('harp', w('ghi', 1) + i * .11, m, 1.2, .6) for i, m in enumerate((67, 74, 79, 83, 86))]; c.swell(z, 1.1, .35); c.done(-20.0)
    # 12 all the lost towns: the melody in major with everybody. This is the big one
    a, z = C['k1'], C['k2']; e = (z - a) / 24; c = Cue(a, z, .42, 3.2, .35); groove(c, a, z, e, CHj, .72, 'cb_sus', 'harp', (0, 1, 2, 3, 2, 3, 1, 2), 12, .22, .62); tune(c, a, z, e, TJ, (('vln_sus', 0, .95), ('vln_sus', -12, .8), ('hrn_sus', -24, .7), ('fl_sus', 0, .6), ('glock', 12, .5)), .85); c.hit('crash', a, .5, k=1); [c.hit('timp', a + i * 8 * e, .5, midi=(43, 36, 38)[i]) for i in range(3)]; c.done(-16.0)
    a, z = C['k2'], C['l1']; c = Cue(a, z, .20, 1.2, .1); e = .21; i = 0
    while a + .05 + i * e < L['shoes'] - .15: t = a + .05 + i * e; c.n('bsn_stac', t, (43, 50, 47, 50, 43, 50, 46, 49)[i % 8], .14, .7); (c.n('vln_pizz', t, (67, 71, 74, 71)[i % 4], .14, .55) if i % 2 else None); i += 1
    t = said('shoes') + .02; [c.n(i_, t + a_, m - o, .16, .75) for a_, m in ((0, 79), (.13, 83)) for i_, o in (('vln_pizz', 0), ('bsn_stac', 36), ('cl_stac', 0))]; c.done(-20.5, .03)
    # 13 the clip. CLICK, and the last big chord; then the tram drives its rounds
    a, k = C['l1'], EV['clip']; e = (k - a) / 16; c = Cue(a, k, .30, 2.0, .05); groove(c, a, k - .05, e, [CHj[1], CHj[2]], .6, 'cb_sus', 'harp', (0, 1, 2, 3, 2, 3, 2, 3), 12, .18, .45); tune(c, a, k - .05, e, [TJ[1], TJ[2]], (('cl_stac', 0, .6), ('vln_sus', 0, .6)), .75); c.swell(k, 1.4, .5); c.hit('timp_roll', k - .9, .35, k=0, secs=.9); c.done(-18.5, .02)
    c = Cue(k, C['l2'] + .1, .42, 3.0, .5); [c.ch(i_, k, ns, 1.05, .95, att=.006, rel=.4) for i_, ns in (('vln_sus', (79, 83, 86)), ('vla_sus', (62, 67, 71)), ('vc_sus', (43, 50)), ('cb_sus', (31, 43)), ('hrn_sus', (55, 59)), ('tbn_sus', (43, 50, 55)), ('tpt_sus', (67, 74)))]; c.hit('crash', k, .6, k=1); c.hit('timp', k, .8, midi=43); c.hit('bass', k, .5, k=0); [c.n('glock', k + i * .05, m, 1.0, .7) for i, m in enumerate((91, 95, 98, 103))]; c.done(-13.0, None, .1)
    a, z = C['l2'], C['m1']; e = (z - a) / 16; c = Cue(a, z, .30, 2.0, .3); groove(c, a, z, e, [CHj[0], CHj[1]], .6, 'cb_sus', 'harp', (0, 1, 2, 3, 2, 3, 1, 2), 12, .34, .42); tune(c, a, z, e, [TJ[0], TJ[3]], (('vln_pizz', 0, .8), ('glock', 12, .7), ('cl_stac', 0, .6), ('fl_sus', 0, .5)), .85); c.done(-19.0)
    # 14 good night: a music box. The last note does not come home: it belongs to the first picture
    a, gp, gn = C['m1'], EV['gpull'], L['gnight']; e = .29; c = Cue(a, gp, .42, 3.0, .3); tune(c, a + .05, gp, e, TJ, (('glock', 12, .8), ('harp', 0, .7)), .62); c.ch('vla_sus', a, (55, 59), gp - a, .30, att=.8); c.n('cb_sus', a, 43, gp - a, .30, att=.8); c.done(-23.0)
    c = Cue(gp, END, .5, 3.6, .9); [(c.n('glock', gp + q_ * .25, m + 12, 1.0, .6), c.n('harp', gp + q_ * .25, m, 1.2, .7)) for m, q_ in ((83, 0), (79, 1))]; t = L['m2']; c.ch('vla_sus', t, (55, 62), END - t, .34, att=.8, rel=.6); c.ch('vc_sus', t, (43, 50), END - t, .34, att=.8, rel=.6); u = END - 8 * .27; tune(c, u, END, .27, [TH[0]], (('glock', 12, .8), ('harp', 0, .8), ('piano', -12, .45)), .75); c.n('cb_sus', u, 40, END - u, .4, att=.5); c.done(-22.5)
# ================================================================ EVERY SOUND IN ITS PLACE
def steps_(a, b, every, lv, p0=0.0, wet_=.1, seed=1):
    r = rng(seed); i = 0; t = a
    while t < b: ev('step', t, S.bell(fx(('step_1', 'step_2', 'step_3')[i % 3]), 1500, 3), lv + r.uniform(-1.5, 1), p=p0 + r.uniform(-.1, .1), street=wet_); t += every * r.uniform(.94, 1.06); i += 1
def giant_step(v=1.0, k=0):
    """a foot as big as a street comes down far away: ground, then all the windows"""
    t = T(2.2); g = thud(38 + 3 * k, 50, .50, 1.6); r = rng(20 + k); glass = np.zeros(int(1.4 * SR))
    for i in range(26): j = int(r.uniform(.05, .75) * SR); y = modal(burst(1.0, r, 1500, 9000), [(f, r.uniform(.05, .16), r.uniform(.3, 1)) for f in r.uniform(1700, 6200, 4)], .2); m = min(len(y), len(glass) - j); glass[j:j + m] += y[:m] * r.uniform(.2, 1) * np.exp(-j / SR / .35)
    return lay(2.2, (sat(st(g), 2.6), 0, 1.0), (fx('stomp_hero'), 0, .55), (rubble(1.3, 26, 31 + k, 200, 1400), .05, .42), (st(pk(glass)), .06, .34))
def tape_(d, up=True):
    """a steel measuring tape runs out of its box"""
    r = rng(3); n = int(d * SR); t = T(d); f = (55 + 95 * t / d) if up else (170 - 60 * t / d); ph = np.cumsum(f) / SR; k = (np.diff(np.floor(ph), prepend=0) > 0).astype(float); return pk(filt(modal(k * r.uniform(.5, 1, n), [(1900, .05, 1), (3150, .04, .8), (4700, .03, .6), (840, .06, .4)], .1)[:n] + .10 * filt(r.normal(0, 1, n), 2500, 8000), 500, 11000))
def tram_bell(k=0): return lay(1.6, *[(modal(burst(.8, rng(5 + i), 800, 9000), [(1180, .9, 1), (2370, .7, .7), (3560, .5, .45), (4890, .35, .3), (6330, .25, .2)], 1.2), .19 * i, 1 - .15 * i) for i in range(2)])
def clack(): return lay(1.2, (rec('48980', 0, .5, 1.25, 120, 9000), 0, .8), (rec('94133', 0, .3, .55, 300, 9000), 0, .9), (modal(burst(1.2, rng(9), 500, 8000), [(610, .5, 1), (1240, .4, .7), (2120, .3, .5), (3380, .2, .35)], .7), .004, .7), (thud(90, 90, .10, .3), 0, .8))
def birds(d): x = rec('578857', 2.0, 2.0 + d, 1.0, 900, 9000, .15, .25); return pan(x, .35)
def bed(name, a, b, x, lv, rise=.12, fall=.12):
    """a quiet sound that lies under a whole shot"""
    n = int((b - a) * SR); x = st(x); x = np.tile(x, (n // len(x) + 2, 1))[:n]; x = fade(x, rise, fall); y = x * db(lv) / (np.sqrt((phone(x) ** 2).mean()) + 1e-9); S.add(S.FX, y, a); S.LOG.append((name, a, a, y))
def effects():
    yk, p, o, tk, no = EV['yank'], EV['pull'], EV['ow'], EV['tok'], EV['nose']; rain = rec('489766', 1.0, 20.0, 1.0, 180, 9000, .3, .3); wind = high_wind(6.0)
    # rain and night air under all street shots; wind above the clouds; morning birds over the fields; a quiet kitchen
    for a, b, lv in ((0, C['b3'], -36), (C['b3'], C['c3'], -36.5), (C['e3'], C['f1'], -38), (C['g2'], C['h4'], -37)): bed('rain', a, b, rain, lv)
    bed('night air', C['g1'], C['g2'], duo('45642', .2, 6.5, 4.4, .72, 110, 1100, fi=.01, fo=.01), -40); bed('night air', C['m1'], END, duo('45642', .2, 6.5, 6.4, .72, 110, 1100, fi=.01, fo=.01), -40)
    bed('high wind', C['i1'], C['j1'], wind, -29); bed('high wind', C['j1'], C['m1'], high_wind(6.0, 3), -36); bed('birds', C['c3'] + .1, C['d1'], birds(3.6), -40); bed('birds', C['e1'], C['e3'], birds(3.2), -41); bed('fields', C['f1'], C['f5'], rec('390849', .2, 3.0, .7, 120, 3500, .2, .2), -40); bed('kitchen', EV['lulu'], C['e1'], filt(rng(4).normal(0, 1, SR * 4), 90, 420), -44)
    # a1 thunder in the first picture; a2 the rope creaks; b1 we look up along it
    ev('thunder', 0.0, thunder(), -9.0, sky=.10); ev('thunder far', max(1.6, C['a2'] - .80), rec('243778', 1.0, 3.6, .8, 45, 2500, fi=.05, fo=.8), -20, sky=.3); ev('rope creaks', C['a2'] + .10, rope_creak(1.3, 5, 9, 1, .7), -23, p=.25); ev('rope creaks', C['b1'] + .1, rope_creak(1.5, 4, 11, 7, .6), -22, sky=.3); ev('groan far above', C['b1'] + .35, sky_groan(1.8, 5), -24, sky=.4, until=C['b2'] + .2, cut=.3); ev('drops', .3, small_drips(C['b2'] - .5, .5, 2), -31, street=.15)
    # b2 he pulls and flies; two shoes stay
    ev('he takes it', yk - .85, rope_creak(.7, 6, 12, 41, 1.0), -21, p=-.2); ev('rope', yk, twang(), -12.0, p=-.2, sky=.3); ev('WHOOSH', yk + .30, snap_back(), -8.5, hit=.085, sky=.25, street=.2); ev('up he goes', yk + .30, env(st(filt(pk(rng(8).normal(0, 1, int(.8 * SR))), 400, 5000)), (0, 1), (.8, .05)), -17, sky=.4)
    for i, t in enumerate((yk + .78, yk + 1.02)): ev('shoe', t, lay(.5, (rec('332668', .04, .30, 1.25, 90, 5000, fo=.1), 0, 1.), (fx('step_1'), 0, .7)), -15 + 2 * i, p=-.25 + .1 * i, street=.25)
    ev('drops', C['b3'] + .1, small_drips(1.6, .5, 11), -27, street=.3); ev('one drop', said('b3') + .34, drip(1180, 3, 1.05), -20, street=.4)
    # c1 the walk with the tram; c2 the steps in the hills; c3 the empty morning
    steps_(C['c1'] + .15, C['c2'] - .1, .375, -25, -.1, .15, 1); steps_(C['c1'] + .33, C['c2'] - .1, .30, -31, .2, .15, 2); ev('tram bell', C['c1'] + .25, tram_bell(), -27, p=.15, street=.5); ev('tram', C['c1'] + .1, env(st(filt(rng(6).normal(0, 1, int(3.4 * SR)), 70, 380)), (0, 0), (1.5, .7), (3.4, 1)), -33)
    for i, t in enumerate(EV['steps']): ev('GIANT STEP', t, giant_step(1, i), -11.5 + 3 * i, sky=.25, street=.1); ev('lamps', t + .10, relay(.2, i), -29, p=.5 - i, street=.3)
    ev('wind', C['c3'], env(high_wind(3.8, 1), (0, 0), (.8, 1), (3.0, .8), (3.8, 0)), -28); ev('sign creaks', C['c3'] + .55, rec('274085', 1.02, 1.5, .8, 250, 6000, fi=.02, fo=.12), -28, p=.2)
    # d Lulu
    ev('kitchen dark', C['d1'] + .02, rec('175410', .0, 1.4, .7, 90, 3500, fi=.1, fo=.5), -27, until=EV['lulu'], cut=.1); ev('light on', EV['lulu'] - .04, fx('lamp_on'), -20); bk = fx('bonk')
    for i, t in enumerate(EV['bonk']): ev(f'BONK {i + 1}', t, lay(1.0, (bk, 0, 1.0), ((rec('48980', 0, .4, 1.5, 200, 8000), rec('349267', .4, .9, 1.1, 200, 8000), rec('332668', .04, .30, 1.0, 90, 4000, fo=.1))[i], .076, .5), (rec('194684', .35, .9, 1.4, 1500, 9000), .10, .10 if i == 0 else 0)), -11.0 + .8 * i, hit=.077, p=(-.3, .3, 0)[i])
    steps_(C['d2'] + .05, EV['bonk'][2] - .1, .16, -31, 0, .02, 5); ev('hair zip', EV['tug'] - .10, strands(.22, 900, 900, 7000, 3, lambda u: .3 + .7 * u), -23, p=.05); ev('tug', EV['tug'], lay(.4, (rec('394099', .0, .25, 1.3, 500, 9000), 0, .5), (fx('pat'), 0, .9)), -17); ev('clip opens', EV['click'] - .26, rec('94133', 0, .14, 1.0, 400, 9000), -24, p=.1); ev('CLICK', EV['click'], lay(.3, (rec('94133', 0, .3, 1.25, 400, 10000), 0, 1), (burst(3, rng(2), 1500, 9000), 0, .5)), -15, p=.1)
    # e the footprints: one far boom for every picture; the tape
    for i, t in enumerate((C['e1'], C['e1'] + .62, C['e1'] + 1.24)): ev('far step', t, giant_step(.7, i + 2), -20 + 2 * i, sky=.3)
    ev('tape out', C['e2'] + .22, tape_(.62), -20, p=.05); ev('tape stops', C['e2'] + .86, lay(.2, (rec('94133', 0, .15, .8, 300, 9000), 0, 1)), -21); a = C['e3']; ev('ladder', a + .15, rec('274085', 1.02, 1.40, .62, 160, 5000, fi=.02, fo=.08), -26, p=-.2); ev('ladder', a + 1.15, rec('172407', .3, 1.1, .8, 200, 4500, fi=.05, fo=.2), -29, p=.2); ev('tape out', a + .22, tape_(.60), -21); ev('wind', a, env(high_wind(3.0, 5), (0, .4), (1.5, 1), (3, .3)), -30); ev('tape snaps back', EV['fits'] - .42, lay(.6, (tape_(.26, False), 0, 1.), (rec('48980', 0, .2, 1.9, 400, 9000), .26, .9)), -14.5, hit=.0)
    # f he follows them
    steps_(C['f1'] + .1, C['f3'], .33, -29, 0, .02, 9); ev('water', C['f3'] + .05, rec('524524', 1.0, 2.6, .85, 150, 8000, fi=.05, fo=.4), -21, p=.1); ev('stones', C['f4'] + .25, rubble(1.6, 12, 44, 220, 1500), -27, sky=.2); ev('wind in the hole', C['f4'] + .2, rec('275278', .5, 2.7, .7, 80, 1600, fi=.4, fo=.6), -24, sky=.4); steps_(C['f5'] + .25, EV['fridge'] - .06, .20, -30, 0, .02, 5)
    ev('FRIDGE', EV['fridge'], lay(1.3, (bk, 0, 1.), (rec('48980', 0, .6, .9, 90, 7000), .072, .8), (rec('194684', .35, .95, 1.2, 1200, 9000), .10, .16), (rec('400866', 1.6, 2.1, .9, 120, 4000), .08, .4)), -9.5, hit=.077); ev('heart', C['f6'] + 1.0, heart(), -26); ev('heart', C['f6'] + 1.9, heart(), -24)
    # g the moon, the foot, he runs, he pulls
    a, z = C['g1'], C['g2']; ev('something comes', a + 1.0, env(air(z - a - .9, lambda u, f: band(f, 90 + 130 * u, .9) + .5 * band(f, 420, .8) * u, 60, 1.0), (0, 0), (z - a - .9, 1)), -20, sky=.2); ev('ropes move', a + 1.4, strokes(z - a - 1.4, .30, .6, 12, 170, 3800), -27); ev('lamps die down', a + 2.6, relay(.35, 3), -27, p=-.4, street=.3); ev('it presses the air down', z + .02, hand_in(.75), -15.5, sky=.2); ev('GROAN', said('g2') + .04, sky_groan(1.6, 3), -15, sky=.35, until=C['g3'] + .5, cut=.4)
    steps_(C['g3'] + .05, C['g5'] - .1, .205, -20.5, 0, .18, 12); ev('he breathes', C['g3'] + .3, rec('434548', .4, 2.0, 1.05, 300, 7000, fi=.05, fo=.2), -29, p=-.05); ev('whoosh', C['g4'] + .1, fx('slow_in') if os.path.exists('/home/claude/p32/build/fx/slow_in.wav') else hand_in(.6), -24); ev('foot comes down', C['g3'] + .2, env(air(4.6, lambda u, f: band(f, 70 + 60 * u, .8) + .3 * band(f, 260, .8), 61, 1.0), (0, .2), (4.0, 1), (4.6, .2)), -21, until=EV['pull'] - .60, cut=.35)
    ev('he takes the rope', p, rope_pull(.62), -13.0, hit=.62, p=-.08, sky=.30); ev('sky groans', o + .30, sky_groan(2.4), -15.5, sky=.45, until=C['h1'] + .8, cut=.6)
    # h silence, fingers, the search, up
    ev('foot stops', C['h1'] + .02, lay(1.2, (rope_creak(.7, 5, 2, 21, .2), 0, .6), (rubble(.9, 10, 91, 500, 2600), .1, .4)), -22, street=.2); ev('one drop', said('h1') + .22, drip(1050, 1, 1.15), -17, street=.5); ev('hand comes down', max(C['h2'], tk[0] - .75), hand_in(.75), -16, sky=.2)
    for i, t in enumerate(tk): ev(f'TOK {i + 1}', t, tok(.5 + .25 * i, i + 1), -9.0 + 1.5 * i, p=(-.5, .45, -.15)[i], street=.18, sky=.10)
    a = C['h3']; ev('nail', a + .06, sweep_pan(scrape(max(.4, no - a - .5), 1, .45, .95), -.5, .1), -15.5, street=.14); ev('it stops', no, grit_stop(), -16, street=.10); ev('it breathes', a + .2, breath(1.4, False, 2), -24, sky=.4); ev('heart', no + .14, heart(), -16); ev('one drop', no + .50, drip(1180, 3, 1.05), -19, street=.4)
    a, z = C['h4'], C['i1']; ev('hand closes', a, grab(), -11.0); ev('lift', a + .25, lift((z - a) * .55, (z - a) * .35), -11.0, until=z + .02, cut=.05)
    # i above the clouds
    wh = L['who']; ev('it breathes in', wh - .88, breath(.84, False, 1), -16.5, sky=.22); ev('it breathes out', said('who') + .05, breath(.6, True, 1), -21, sky=.22); ev('heart', C['j1'] + .15, heart(), -20); ev('heart', C['j1'] + .95, heart(), -23)
    pa, op = EV['part'], EV['open']; ev('two hands in the hair', pa - .1, strokes(max(.5, op - pa - .4), .5, .3, 14, 250, 5000), -23); ev('hair opens', pa + .15, hair_curtain(1.3), -15.5, sky=.1, until=op - .40, cut=.15); ev('eyelid', op, eyelid(), -9.5, hit=.03, sky=.12); ev('pupil', op + .42, pinprick(), -17, sky=.2); ev('eye moves', op + .85, eye_roll(.3), -22); g = L['ghi']; ev('it breathes', g - .70, breath(.62, False, 0), -21, sky=.3); ev('pupil opens', g - .42, eye_roll(.4), -25)
    # k the towns, the neighbor
    ev('towns swing', C['k1'] + .1, rope_creak(2.4, 3, 5, 71, .1), -27, p=-.3, sky=.2); ev('little bell', C['k1'] + .9, modal(burst(1, rng(4), 700, 8000), [(2093, 1.2, 1), (4190, .8, .5), (5600, .5, .3)], 1.6), -29, p=.4, sky=.3); ev('towns swing', C['k1'] + 2.8, rope_creak(2.2, 4, 3, 72, .1), -28, p=.4, sky=.2); ev('little bell', C['k1'] + 3.4, modal(burst(1, rng(4), 700, 8000), [(1568, 1.2, 1), (3140, .8, .5), (4480, .5, .3)], 1.6), -30, p=-.4, sky=.3); ev('window', C['k2'] + .1, rec('274085', 1.02, 1.40, 1.5, 300, 9000, fi=.02, fo=.08), -28, p=.2); t = L['shoes']; [ev('he stamps', t + .25 + i * .39, fx('step_1'), -25, p=.05) for i in range(5)]
    # l the tram is a clip
    k = EV['clip']; ev('tram bell', C['l1'] + .3, tram_bell(), -22, p=-.6, sky=.3); ev('tram comes', k - 1.0, env(sweep_pan(st(filt(rng(7).normal(0, 1, int(1.0 * SR)), 120, 2200)), -.7, -.15), (0, 0), (.9, 1), (1.0, .4)), -20); ev('CLACK', k, clack(), -7.5, sky=.22); ev('sparkle', k + .06, modal(burst(1, rng(4), 700, 8000), [(3136, 1.0, 1), (3951, .9, .8), (4699, .8, .7), (6272, .5, .4)], 1.4), -22, sky=.3); ev('tram bell', C['l2'] + .15, tram_bell(), -20, p=-.2, sky=.3); ev('tram bell', C['l2'] + 2.2, tram_bell(), -27, p=-.1, sky=.4)
    # m good night
    gp = EV['gpull']; ev('rope', gp, rope_pull(.40), -19, hit=.40, p=.08, sky=.25)
    for i, t in enumerate(EV['sleep']): n = i / 10; ev(f'light {i + 1}', t, relay(1 - .9 * n, i), -23 - 8 * n, hit=RELAY_HIT, p=(-1 if i % 2 else 1) * .5 * (1 - n), street=.25)
    ev('it breathes', L['gnight'] - .55, breath(.5, False, 0), -26, sky=.4); ev('far wind', EV['tilt'], env(high_wind(2.4, 4), (0, 0), (1.0, 1), (2.4, .2)), -30)
# ================================================================ THE MIX
KID_ = {k for k in L if len(k) == 2 and k not in ('ow',)}; SPEECH = {**{k: -11.5 for k in KID_}, **dict(ow=-14.5, luow=-13.5, luhi=-13, fits=-12, who=-8.5, ghi=-10.0, shoes=-14.5, gow=-18.0, gnight=-13.5)}; DUCK = {**{k: (-1.0, -6.5) for k in KID_}, **dict(ow=(-3, -6), luow=(-4, -8), luhi=(0, -5), fits=(-8, -8), who=(-7, -11), ghi=(-3, -9), shoes=(-2, -6), gow=(-1, -4), gnight=(-1, -5))}
def talk(x): p = phone(x); n = 960; e = np.sort((p[:len(p) // n * n].reshape(-1, n) ** 2).mean(1)); return 10 * np.log10(e[int(len(e) * .4):].mean() + 1e-12)
def main():
    import time; t0 = time.time()
    if 'nofx' not in ONLY: effects(); print('effects', round(time.time() - t0, 1), flush=True)
    if 'nomusic' not in ONLY: music(); print('music', round(time.time() - t0, 1), flush=True)
    S.MUS *= db(1.5); FREE = 'numbers' in ONLY; OUTN = 'mix_numbers.wav' if FREE else 'mix.wav'
    if FREE: a_ = int((C['j2'] - .12) * SR); g_ = np.ones(N); g_[:a_] = 0; g_[a_:a_ + 2400] = np.linspace(0, 1, 2400); S.MUS *= g_[:, None]           # YouTube lets a song run for 90 s at most
    voice, md, fd = np.zeros((N, 2)), np.zeros(N), np.zeros(N)
    for k, t in L.items():
        x = sf.read(f'{VO_}/final_{k}.wav', dtype='float64')[0]; n = VL[k]['len']; S.add(voice, x, t, db(SPEECH[k] - talk(x[:int(n * SR)]))); i, j = int(t * SR), min(N, int((t + n) * SR)); md[i:j] = np.minimum(md[i:j], DUCK[k][0]); fd[i:j] = np.minimum(fd[i:j], DUCK[k][1])
    md, fd = smooth_db(md), smooth_db(fd); f_ = S.FX + echoes(); f_, m_ = f_ * db(fd)[:, None], S.MUS * db(md)[:, None]; low = ss.butter(1, 110 / (SR / 2), output='sos'); f_, m_ = (x - .40 * ss.sosfiltfilt(low, x, axis=0) for x in (f_, m_)); y, lu, tp = master(f_ + m_ + voice); sf.write(B + '/' + OUTN, y, SR, subtype='PCM_24'); print(f'{OUTN} {len(y) / SR:.3f} s (film {END:.3f}), {lu:.2f} LUFS, true peak {tp:.2f} dB, {len(S.LOG)} effects, {time.time() - t0:.0f} s')
    pv, po, pf, pm = phone(voice), phone(f_ + m_), phone(f_), phone(m_)
    for k, t in sorted(L.items(), key=lambda q: q[1]): i, j = int(t * SR), min(N, int(said(k) * SR)); m = 960; q = lambda x: (x[i:j][:(j - i) // m * m].reshape(-1, m) ** 2).mean(1); a, b, c_, d_ = q(pv), q(po), q(pf), q(pm); on = a > a.max() * .05; R = lambda z: 10 * np.log10(a[on].mean() / (z[on].mean() + 1e-12)); print(f'{k}:{R(b):+.0f}({R(c_):+.0f}/{R(d_):+.0f})', end=' ')
    print(); h = SR // 2; print('music+effects per half second, dB:', ' '.join(f'{10 * np.log10((po[i * h:(i + 1) * h] ** 2).mean() + 1e-9):.0f}' for i in range(N // h)))
if __name__ == '__main__': main()
