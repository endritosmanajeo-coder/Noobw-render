# BE HOME BEFORE 8 (p32) - the music. All original, played by a real recorded orchestra (VSCO 2 CE, CC0): strings, horns, trombones, trumpets, tuba, flute, bassoon, harp, timpani, cymbals.
#   python3 score.py -> build/score.wav
# One idea holds the film together: three falling-rising notes, G - E - C, are the words "Good night, house". The music box plays them together with his voice, the horns shout them when the house comes back,
# the whole town sings them at the end. When he whispers them to the wrong house the last note is missing, and a giant shoe plays it.
import sys, os, json
sys.dont_write_bytecode = True
sys.path[:0] = ['/home/claude/p32', '/home/claude/bl']
import numpy as np, soundfile as sf, soxr, scipy.signal as ss
import orch, trendsound as ts
from mix import Timeline, SR, B, add, db
from foley import modal, burst, bp, lp, pk, grit, room, T as tt
TL = Timeline(quiet=True); END = TL.end; N = int(round(END * SR)); OUT = np.zeros((N, 2)); C = TL.cuts; L = TL.lines; VO = json.load(open(B + '/voices.json'))['lines']; ST = TL.steps
def w(k, n): q = VO[k]['words']; return L[k][0] + q[min(n, len(q) - 1)]['start']
def hz(m): return 440 * 2 ** ((m - 69) / 12)
CAL = {'vln_sus': 2.25, 'vla_sus': .40, 'vc_sus': .437, 'cb_sus': 2.29, 'vln_trem': .446, 'vc_trem': .203, 'vln_pizz': .825, 'harp': 1.66, 'piano': .371}

class Cue:
    """One piece of music with its own room, cut (or ringing out) at `b`, and set so that its loudest 100 ms sit at `level` dB."""
    def __init__(s, a, b, verb=.28, secs=1.8, ring=0.0, fade=.035, comp=True):
        s.a, s.b, s.verb, s.secs, s.ring, s.fade, s.comp = a, b, verb, secs, ring, fade, comp; s.d = max(.3, b - a) + ring + .4; s.S = orch.Score(s.d, seed=int(a * 100) + 3); s.x = np.zeros((int(s.d * SR), 2)); s.used = False
        for k in orch.LEVEL: g = CAL.get(k, 1.0); s.S.expr(k, [(0, g), (s.d, g)])
    def n(s, inst, t, m, dur, vel=.8, **kw): s.used = True; kw.setdefault('human', .003); s.S.note(inst, max(0, t - s.a), m, dur, vel, **kw)
    def ch(s, inst, t, ms, dur, vel=.8, **kw): [s.n(inst, t, m, dur, vel, **kw) for m in ms]
    def put(s, y, t, g=1.0):
        y = np.stack([y, y], 1) * .71 if y.ndim == 1 else y; i = int((t - s.a) * SR)
        if i < 0: y, i = y[-i:], 0
        m = min(len(y), len(s.x) - i)
        if m > 0: s.x[i:i + m] += y[:m] * g
    def hit(s, name, t, k=0, g=.12, lead=False, **kw):
        """drums and cymbals; lead = the recording swells up to its peak, and the peak sits on t"""
        y = soxr.resample(orch.hit(name, k, **kw), orch.SR, SR); s.put(y, t - (np.argmax(np.abs(y).max(1)) / SR if lead else .012), g)
    def done(s, level, strings=1.0, bright=1.0, swell=None):
        y = s.x.copy()
        if s.used: q = soxr.resample(s.S.render(verb=s.verb, verb_secs=s.secs, bright=bright, comp=s.comp), orch.SR, SR); m = min(len(q), len(y)); y[:m] += q[:m] * strings
        n = min(len(y), int((s.b - s.a + s.ring) * SR)); y = y[:n]; f = min(n, int((s.fade if not s.ring else s.ring) * SR)); y[-f:] *= np.cos(np.linspace(0, np.pi / 2, f))[:, None] ** 2
        if swell: y *= np.interp(np.arange(n) / SR, [q[0] for q in swell], [q[1] for q in swell])[:, None]
        h = int(.1 * SR); p = np.convolve((y ** 2).mean(1), np.ones(h) / h, 'same') if n > h else (y ** 2).mean(1); y *= db(level) / (np.sqrt(p.max()) + 1e-9); add(OUT, y, s.a); return y
def box(notes, seed=1, wob=.7, sink=None):
    """Music box: notes = [(t, midi, vel)]; returns (audio, start time). sink = semitones the spring sags over the phrase."""
    t0 = min(q[0] for q in notes); y = ts._box_render([(t - t0, m, v) for t, m, v in notes], 60, seed=seed, tick=.0, length=max(q[0] for q in notes) - t0 + 2.6); y = ts.tape_wobble(y, wob, seed).astype(np.float64)
    if sink: u = np.linspace(0, 1, len(y)); L_ = max(q[0] for q in notes) - t0 + .25; r = 2 ** (-sink * np.clip(u * len(y) / SR / L_, 0, 1.4) ** 1.3 / 12); p = np.cumsum(r); y = np.stack([np.interp(p, np.arange(len(y)), y[:, c]) for c in range(2)], 1)
    return y, t0 - .03
def bx(c, notes, g=.4, **kw): y, t0 = box(notes, **kw); c.put(y / (np.abs(y).max() + 1e-9), t0, g)
def warp(y, speed): n = len(y); p = np.cumsum(speed(np.linspace(0, 1, n))); return np.stack([np.interp(p, np.arange(n), y[:, c], right=0) for c in range(2)], 1)
# ---------------------------------------------------------------- building blocks of the chase
CH = {'Cm': (36, 48, (55, 60, 63), (72, 75, 79)), 'Ab': (32, 44, (56, 60, 63), (72, 75, 80)), 'Eb': (39, 51, (55, 58, 63), (70, 75, 79)), 'Bb': (34, 46, (53, 58, 62), (70, 74, 77)), 'Fm': (41, 53, (56, 60, 65), (72, 77, 80)), 'G': (43, 55, (55, 59, 62), (71, 74, 79)),
      'C': (36, 48, (55, 60, 64), (72, 76, 79)), 'F': (41, 53, (57, 60, 65), (72, 77, 81)), 'Gs': (43, 55, (55, 60, 62), (72, 74, 79)), 'Am': (45, 57, (57, 60, 64), (72, 76, 81)), 'X': (36, 48, (54, 60, 61), (72, 73, 78)), 'Y': (37, 49, (55, 61, 62), (73, 74, 79))}
def chase(c, a, b, chords, beat, v=.85, brass=True, snare=True, high=True, seed=0):
    """a gallop: low strings on every triplet, violins run in broken chords, horns and trombones bite on the beat, timpani below. chords = one per beat"""
    n = int(round((b - a) / beat)); tr = beat / 3
    for i in range(n):
        t = a + i * beat; lo, te, mid, top = CH[chords[i % len(chords)]]; ch = i == 0 or chords[i % len(chords)] != chords[(i - 1) % len(chords)]
        for j in range(3):
            if j != 1 or i % 2: c.n('vc_trem', t + j * tr, te, tr * .8, v * (1 if j == 0 else .8), att=.004, rel=.05)
            if high: up = top + (top[1] + 12,); c.n('vln_trem', t + j * tr, up[(i * 3 + j) % 4], tr * .75, v * .82, att=.004, rel=.05); c.n('vln_pizz', t + j * tr, up[(i * 3 + j) % 4] - 12, .1, v * .7)
        c.n('cb_sus', t, lo if lo > 30 else lo + 12, beat * .7, v, att=.006, rel=.08, legato=True)
        if brass and ch: [c.n('tbn_stac', t, m, beat * .6, v) for m in (te, mid[0])]; [c.n('hrn_stac', t, m, beat * .6, v) for m in mid]; c.n('tuba_sus', t, lo if lo > 33 else lo + 12, beat * .6, v * .9, att=.01, rel=.1)
        elif brass: [c.n('hrn_stac', t, m, beat * .4, v * .7) for m in mid[:2]]
        c.hit('timp', t, i, .16 * v if ch else .10 * v, midi=lo + (0 if lo > 34 else 12))
        if snare: c.hit('march', t + 2 * tr, 6 + (i + seed) % 4, .07 * v); c.hit('march', t, 2 + i % 2, .08 * v)
def tune(c, inst, notes, v=.9, **kw): [c.n(inst, t, m, d, v, **dict(dict(att=.012, rel=.12), **kw)) for t, m, d in notes]
def tutti(c, t, lo, mid, top, d=.5, v=1.0, cym=True):
    """everybody at once"""
    [c.n(i, t, m, d, v, att=.004) for i, ms in (('cb_sus', (lo,)), ('vc_sus', (lo + 12,)), ('vla_sus', mid), ('vln_sus', top), ('vln_trem', top), ('hrn_sus', mid), ('tbn_sus', (lo + 12, mid[0])), ('tuba_sus', (lo if lo > 33 else lo + 12,)), ('tpt_sus', top)) for m in ms]; c.hit('timp', t, 0, .30, midi=max(lo, 36)); c.hit('bass', t, 4, .30)
    if cym: c.hit('crash', t, 1, .16)
# ================================================================ s0-s1: the hook. A town on the run, C minor
a, b = 0, C['s2']; nb = max(8, round((b - a) / .40)); bt = (b - a) / nb; c = Cue(a, b, .16, 1.3, fade=.03); tutti(c, 0, 36, (55, 60, 63), (72, 75, 79), .55); chase(c, 0, b, ['Cm'] * 4 + ['Ab'] * 2 + ['Eb'] * 2 + ['Bb'] * 2 + ['Cm'] * 2, bt)
q = C['s1'] - .02; tune(c, 'hrn_sus', [(q, 55, bt * .95), (q + bt, 60, bt * .95), (q + 2 * bt, 63, bt * 1.6), (q + 4 * bt, 58, bt * 1.8)]); tune(c, 'tpt_sus', [(q, 67, bt * .95), (q + bt, 72, bt * .95), (q + 2 * bt, 75, bt * 1.6), (q + 4 * bt, 74, bt * 1.8)], .8); tune(c, 'tbn_sus', [(q, 43, bt), (q + bt, 48, bt), (q + 2 * bt, 51, bt * 1.6), (q + 4 * bt, 46, bt * 1.8)]); c.hit('crash', C['s1'], 0, .12); c.done(-13.5)
# ================================================================ s2: gold evening. The box plays his words: good - night - house
a, b = C['s2'], C['s3']; g, n_, h = w('04', 0), w('04', 1), w('04', 2); c = Cue(a, b, .34, 2.2, fade=.12); c.ch('vla_sus', a, (55, 60, 64), b - a, .42, att=.25); c.n('vc_sus', a, 48, b - a, .42, att=.2); c.n('vln_sus', a + .1, 79, b - a - .1, .38, att=.4); c.n('cb_sus', a, 36, b - a, .35, att=.2)
[c.n('harp', a + .06 + .11 * i, m, .9, .5) for i, m in enumerate((48, 55, 60, 64, 67, 72, 76))]; bx(c, [(g, 79, .9), (n_, 88, .95), (h, 84, 1.0)], .34, seed=3); [c.n('harp', q, m, 1.0, .5) for q, m in ((g, 55), (n_, 60), (h, 48))]; c.n('fl_sus', h, 84, max(.3, b - h), .45, att=.05); c.done(-21)
# ================================================================ s3: nya nya nya-nya nya
a, b = C['s3'], C['s4']; c = Cue(a, b, .14, .9, fade=.04); e = (b - a - .1) / 8
for i, (m, p) in enumerate(((67, 1), (64, 1), (69, .5), (67, .5), (64, 1), (0, .6), (67, .5), (64, 1))):
    t = a + .05 + e * sum((1, 1, .5, .5, 1, .6, .5, 1)[:i])
    if m: c.n('bsn_stac', t, m - 12, .16, .9); c.n('vln_pizz', t, m, .1, .8); c.n('xylo', t, m + 12, .2, .55); c.n('cl_stac', t, m, .12, .6)
c.done(-20)
# ================================================================ s4: what he hears in his headphones: a groove that sits on his feet (one step = .2992 s). It dies when the shoe lands
a = C['s4']; st = a + 2.75; hp = 2 * np.pi / 10.5 / 2; c = Cue(a, st + .30, .08, .6, fade=.02); k0 = int(np.ceil(a / hp - 1e-6)); r = np.random.default_rng(5)
kick = np.sin(2 * np.pi * np.cumsum(48 + 95 * np.exp(-tt(.28) * 38)) / SR) * np.exp(-tt(.28) / .10); clap = pk(bp(r.normal(0, 1, int(.2 * SR)), 900, 6000, 1)) * (np.exp(-tt(.2) / .035) + .6 * np.exp(-((tt(.2) - .012) / .004) ** 2) + .5 * np.exp(-((tt(.2) - .024) / .004) ** 2)); hat = pk(bp(r.normal(0, 1, int(.05 * SR)), 7000, 15000, 1)) * np.exp(-tt(.05) / .012)
bass = (36, 36, 39, 41, 43, 43, 46, 48); riff = ((67, 70), (0,), (72,), (70, 67), (0,), (72, 75), (0,), (70,))
for i in range(40):
    t = (k0 + i) * hp
    if t > st + .25: break
    c.put(kick, t, .55) if i % 2 == 0 else c.put(clap, t, .30); [c.put(hat, t + q * hp / 2, .10 if q else .06) for q in (0, 1)]; m = bass[i % 8]; f = hz(m); u = tt(hp * .8); c.put(np.tanh(2.2 * (np.sin(2 * np.pi * f * u) + .5 * np.sin(4 * np.pi * f * u) + .25 * np.sin(6 * np.pi * f * u))) * np.minimum(1, u / .004) * np.exp(-u / .16), t, .26)
    for j, m in enumerate(riff[i % 8]):
        if m: c.n('tpt_stac', t + j * hp / 2, m, .13, .85); c.n('tbn_stac', t + j * hp / 2, m - 12, .13, .7)
y = c.x.copy(); q = soxr.resample(c.S.render(verb=.06, verb_secs=.5, comp=True), orch.SR, SR); m = min(len(q), len(y)); y[:m] += q[:m] * 1.6; y = ss.sosfilt(ss.butter(2, 170 / (SR / 2), 'high', output='sos'), y, axis=0); i = int((st - .02 - a) * SR); tail = warp(y[i:i + int(.30 * SR)], lambda u: np.maximum(.05, 1 - 1.15 * u)); tail *= np.linspace(1, 0, len(tail))[:, None] ** .7; y = np.concatenate([y[:i], tail]); y *= db(-16.5) / np.sqrt((y ** 2).mean(1).reshape(-1)[:len(y) // 4800 * 4800].reshape(-1, 4800).mean(1).max()); add(OUT, y, a)
# he turns his eyes: one low note, one high one
c = Cue(st + .12, C['s5'], .3, 1.8, fade=.02); c.n('vln_trem', st + .15, 87, C['s5'] - st, .45, att=.3); c.n('vc_trem', st + .15, 36, C['s5'] - st, .5, att=.3); c.hit('timp_roll', C['s5'] - .05, 0, .10, lead=False, secs=None) if False else None; c.done(-24)
# ================================================================ s5-s7: the town gets up. Full gallop; the violins cry the theme when his own house runs away
a, b = C['s5'], C['s6']; nb = round((b - a) / .40); bt = (b - a) / nb; c = Cue(a, b + .02, .16, 1.3, fade=.02); tutti(c, a, 36, (55, 60, 63), (72, 75, 79), .4); chase(c, a, b, ['Cm', 'Cm', 'Ab', 'Ab', 'Eb', 'Eb', 'Bb', 'G', 'G'], bt, .95)
tune(c, 'tpt_sus', [(a, 67, bt * .9), (a + bt, 75, bt * .9), (a + 2 * bt, 72, bt * 1.8), (a + 4 * bt, 70, bt * .9), (a + 5 * bt, 79, bt * .9), (a + 6 * bt, 77, bt * 1.8)], .95); tune(c, 'hrn_sus', [(a, 55, bt * .9), (a + bt, 63, bt * .9), (a + 2 * bt, 60, bt * 1.8), (a + 4 * bt, 58, bt * .9), (a + 5 * bt, 63, bt * .9), (a + 6 * bt, 62, bt * 1.8)], .95)
[c.hit('timp', a + i * bt, i, .2, midi=36) for i in range(nb)]; c.hit('susp', b, 1, .16, lead=True); c.done(-12.5)
a, b = C['s6'], C['s8']; nb = round((b - a) / .39); bt = (b - a) / nb; c = Cue(a, b, .22, 1.6, fade=.03); chase(c, a, b, ['Ab', 'Ab', 'Fm', 'Fm', 'G', 'G', 'Cm', 'Cm'], bt, .72, high=False); tune(c, 'vln_sus', [(a, 79, bt * .95), (a + bt, 87, bt * 1.6), (a + 2.7 * bt, 84, bt * 1.2), (a + 4 * bt, 83, bt * .9), (a + 5 * bt, 86, bt * .9), (a + 6 * bt, 79, bt * 1.9)], 1.0, att=.03); tune(c, 'vln_trem', [(a, 67, bt), (a + bt, 75, bt * 1.7), (a + 2.7 * bt, 72, bt * 1.2), (a + 4 * bt, 71, bt * 2), (a + 6 * bt, 72, bt * 1.9)], .8); c.done(-15.5)
# ================================================================ s8: he flies like a flag. Harp and strings hang in the air, stop for the one sentence, and slip down with him
a, j, sl, b = C['s8'], L['09'][0], C['s8'] + 1.75 if L['09'][1] < C['s8'] + 1.9 else L['09'][1] - .1, C['s9']; c = Cue(a, j - .04, .3, 1.8, fade=.05); [c.n('harp', a + .05 * i, m, 1.0, .75) for i, m in enumerate((48, 55, 60, 63, 67, 72, 75, 79, 84, 87, 91))]; c.ch('vln_trem', a, (79, 84, 87), j - a, .7, att=.02); c.ch('hrn_sus', a, (55, 60, 63), .5, .8); c.hit('susp', a + .1, 0, .06); c.done(-17)
c = Cue(L['09'][1] + .02, b, .12, .9, fade=.02); a2 = L['09'][1] + .04; [c.n('xylo', a2 + (b - a2 - .06) * (i / 14) ** .9, 96 - 2 * i, .1, .7) for i in range(14)]; [c.n('vln_pizz', a2 + (b - a2 - .06) * (i / 14) ** .9, 91 - 2 * i, .1, .9) for i in range(14)]; c.hit('timp_roll', a2 - .1, 0, .10); c.done(-19)
# ================================================================ s9: he lands; the gallop goes away without him
a, b = C['s9'], C['s10']; c = Cue(a, b + .4, .3, 2.0, ring=.5); tutti(c, a + .05, 36, (54, 60, 63), (72, 75, 78), .35, .95, False); nb = round((b - a - .4) / .40); bt = (b - a - .4) / nb; chase(c, a + .4, b, ['Cm', 'Cm', 'Ab', 'G'], bt, .7, snare=False); tune(c, 'hrn_sus', [(b - .35, 55, .28), (b - .05, 63, .30), (b + .25, 60, .9)], .55, att=.04); y = c.done(-15.5, swell=[(0, 1), (.4, .85), (b - a, .10), (b - a + .5, .08)])
# ================================================================ s10: nobody. The lamps go on, and every lamp is a note
a, b = C['s10'], C['s11']; c = Cue(a, b, .45, 3.0, fade=.25); c.n('vc_sus', a + .2, 36, b - a, .30, att=.6); c.n('vln_sus', a + .3, 79, b - a, .26, att=.8); sc = (60, 63, 67, 72, 75, 79, 84, 87, 91, 96)
for i, t in enumerate(TL.ev['lamps']): c.n('harp', t, sc[i % 10], 1.2, .62); c.n('glock', t, sc[i % 10] + 12, 1.0, .35) if sc[i % 10] > 66 else None
c.done(-24)
# ================================================================ s11-s12: one house stayed. The warmest chord in the world ... until he looks twice
a, b, d = C['s11'], C['s13'], w('12', 2) + .15; c = Cue(a, d + .45, .36, 2.2, fade=.4); g = a + .25; c.ch('vla_sus', a, (55, 60, 64), d - a, .50, att=.5); c.n('vc_sus', a, 48, d - a, .5, att=.4); c.n('cb_sus', a, 36, d - a, .4, att=.4); c.ch('hrn_sus', a + .5, (52, 55, 60), d - a - .5, .38, att=.5)
q = (C['s12'] - a - .2) / 6; tune(c, 'fl_sus', [(g, 79, q * .95), (g + q, 88, q * .95), (g + 2 * q, 84, q * 1.9), (g + 4 * q, 81, q * .95), (g + 5 * q, 89, q * .95), (g + 6 * q, 86, max(.3, d - g - 6 * q))], .62, att=.03, rel=.2); [c.n('harp', a + .1 + q * i, m, 1.2, .5) for i, m in enumerate((48, 55, 64, 72, 53, 57, 65, 69))]; y = c.done(-20)
c = Cue(w('12', 1), C['s13'], .4, 2.4, fade=.05); c.n('vln_trem', w('12', 1), 78, 2, .45, att=.5); c.n('vc_trem', w('12', 1), 37, 2, .5, att=.5); c.done(-25)
# s13: nothing. It blinks (one low piano note, two wrong strings)
t = TL.ev['blink2'][0] + .10; c = Cue(t - .01, C['s14'] + .12, .4, 2.4, fade=.1); c.n('piano', t, 25, 1.5, .8); c.n('piano', t, 31, 1.5, .7); c.ch('vln_trem', t, (84, 85, 90), 1.0, .75, att=.01); c.hit('gong', t, 5, .05); c.done(-18.5)
# ================================================================ s14: it opens. Everything climbs, then the chord of the monster
a, ro, b = C['s14'], C['s14'] + 1.02, C['s15']; c = Cue(a, ro, .25, 1.6, fade=.012); [c.n('vln_trem', a + (ro - a) * i / 16, 66 + i, .09, .5 + .03 * i, att=.004) for i in range(16)]; [c.n('vc_trem', a + (ro - a) * i / 12, 37 + i, .1, .6 + .03 * i, att=.004) for i in range(12)]; c.n('tuba_sus', a, 37, ro - a, .8, att=.5); c.ch('tbn_sus', a + .2, (48, 54), ro - a - .2, .8, att=.6); c.hit('susp', ro, 1, .14, lead=True); c.hit('timp_roll', a, 0, .12); c.done(-16, swell=[(0, .25), (ro - a, 1)])
def braam(c, t, d, v=1.0): tutti(c, t, 36, (54, 60, 61), (72, 73, 78), d, v); c.ch('tbn_stac', t, (49, 54), .3, 1.0); c.n('piano', t, 24, .9, 1.0); c.n('piano', t, 25, .9, .9); c.hit('gong', t, 2, .08)
c = Cue(ro - .005, b, .24, 1.6, fade=.03); braam(c, ro, b - ro); c.done(-12.5)
# ================================================================ s15-s17: that is why they run. The gallop again, but every chord is wrong
a, b = C['s15'], C['s18']; nb = round((b - a) / .36); bt = (b - a) / nb; c = Cue(a, b, .15, 1.1, fade=.012); chase(c, a, b, ['X', 'X', 'Y', 'X', 'Y', 'Y'], bt, .95); [c.hit('timp', a + i * bt, i, .22, midi=36 + (i % 4 == 3)) for i in range(nb)]
run = (84, 85, 90, 91, 90, 85, 84, 79); [c.n('xylo', C['s16'] + i * bt / 3, run[i % 8], .1, .7) for i in range(int((b - C['s16']) / bt * 3))]; [c.ch('tpt_stac', C['s16'] + q * bt, (72, 73, 78), .16, .95) for q in (0, 1.33, 2, 3.33, 4, 5.33, 6) if C['s16'] + q * bt < C['s17']]
[c.n('tbn_sus', C['s17'], m, b - C['s17'], .95, att=.2) for m in (49, 54, 60)]; c.n('vln_trem', C['s17'], 90, b - C['s17'], .9, att=.3); c.hit('susp', b - .01, 1, .14, lead=True); c.done(-13.5)
# ================================================================ s18: he whispers it. good ... night ... and the box has no last note
g, n_ = w('15', 0), w('15', 1); c = Cue(g - .02, C['s19'] + .1, .4, 2.4, fade=.2); bx(c, [(g, 79, .55), (n_, 87, .6)], .3, seed=4, wob=1.1); c.done(-29)
# s19: BOOM. The last note. BOOM.
for i, t in enumerate(TL.ev['booms']): c = Cue(t - .01, C['s20'], .35, 2.0, fade=.05, comp=False); c.hit('bass', t, (4, 0)[i], .4); c.hit('timp', t, i, .3, midi=36); c.n('piano', t, 24, 1.0, .9); c.n('cb_sus', t, 36, .5, .9, att=.01); c.done((-19, -15.5)[i])
t = TL.ev['booms'][1]; c = Cue(t + .05, C['s20'], .3, 1.8, fade=.01); c.ch('vln_trem', t + .05, (72, 76, 79), C['s20'] - t, .8, att=.35); c.hit('timp_roll', t, 0, .08); c.done(-21, swell=[(0, .2), (C['s20'] - t, 1)])
# ================================================================ s20: it came back. The horns say good - night - house, in C major
a, sp, b = C['s20'], TL.ev['step20'][0], C['s21']; c = Cue(a, b + .02, .26, 1.9, fade=.02); q = (sp - a) / 3; tune(c, 'hrn_sus', [(a, 55, q * .97), (a + q, 64, q * .97), (a + 2 * q, 60, b - a - 2 * q)], 1.0, att=.02); tune(c, 'tbn_sus', [(a, 43, q * .97), (a + q, 52, q * .97), (a + 2 * q, 48, b - a - 2 * q)], .9, att=.02); tune(c, 'tpt_sus', [(a + 2 * q, 67, b - a - 2 * q)], .45, att=.3)
c.ch('vln_trem', a, (72, 76, 79), b - a, .55, att=.2); c.ch('vla_sus', a, (55, 60, 64), b - a, .5, att=.2); c.n('cb_sus', a, 36, b - a, .8, att=.05); c.hit('timp', sp, 0, .34, midi=36); c.hit('bass', sp, 4, .3); [c.hit('march', sp + .15 + (b - sp - .15) * i / 9, 6 + i % 4, .03 + .008 * i) for i in range(9)]; c.hit('susp', b, 1, .12, lead=True); c.done(-14.5)
# s21: it runs. Major now
a, b = C['s21'], C['s22'] + .28; nb = max(3, round((b - a) / .33)); bt = (b - a) / nb; c = Cue(a, b, .16, 1.2, fade=.012); chase(c, a, b, ['F', 'F', 'Gs', 'G', 'G'], bt, 1.0); tune(c, 'tpt_sus', [(a, 72, bt * .9), (a + bt, 77, bt * .9), (a + 2 * bt, 79, bt * .9), (a + 3 * bt, 83, b - a - 3 * bt)], 1.0); tune(c, 'hrn_sus', [(a, 53, bt * .9), (a + bt, 57, bt * .9), (a + 2 * bt, 60, bt * .9), (a + 3 * bt, 62, b - a - 3 * bt)], 1.0); [c.hit('march', a + i * bt / 3, 6 + i % 4, .05 + .004 * i) for i in range(nb * 3)]; c.hit('susp', b, 1, .16, lead=True); c.done(-12.8)
# ================================================================ s22: time stands still: one chord hangs in the air, harp drops, the voice says "Mine did." Then everything
a, hi, go, b = C['s22'] + .28, C['s22'] + 1.28, C['s22'] + 1.85, C['s23']; c = Cue(a, go - .03, .45, 3.0, fade=.03); c.ch('vln_sus', a, (79, 84, 88), go - a, .7, att=.03); c.ch('vln_trem', a, (91, 96), go - a, .45, att=.05); c.ch('vla_sus', a, (60, 64, 67), go - a, .5, att=.1); [c.n('harp', a + .09 * i, m, 1.0, .6) for i, m in enumerate((60, 64, 67, 72, 76, 79, 84, 88, 91, 96))]; c.hit('bass', hi, 0, .25); c.n('cb_sus', hi, 36, go - hi, .8, att=.02); c.hit('susp', go - .03, 3, .10, lead=True); c.done(-18)
c = Cue(go - .005, b + .55, .28, 2.0, ring=.5); tutti(c, go, 36, (55, 60, 64), (76, 79, 84), b - go + .2); tune(c, 'tpt_sus', [(go, 79, .28), (go + .30, 88 - 4, .62)], 1.0); c.hit('crash', go, 2, .2); c.hit('timp', go + .15, 1, .2, midi=36); c.hit('timp', go + .30, 2, .28, midi=43); c.hit('timp', go + .60, 3, .28, midi=36); c.done(-11.5)
# s23: far away ... ting
t = TL.ev['ting'][0]; c = Cue(C['s23'] + .1, C['s24'], .4, 2.4, fade=.1); [c.n('harp', C['s23'] + .12 + (t - C['s23'] - .15) * i / 12, 60 + (0, 4, 7, 12, 16, 19, 24, 28, 31, 36, 40, 43)[i], .8, .55) for i in range(12)]; c.n('glock', t, 108, 1.2, .9); c.hit('tri', t, 1, .05); c.done(-21)
# ================================================================ s24: his house. The theme with the whole string section, slow
a, b = C['s24'], C['s25']; c = Cue(a, b, .34, 2.2, fade=.012); q = (b - a) / 6; tune(c, 'vln_sus', [(a, 79, q * .98), (a + q, 88, q * .98), (a + 2 * q, 84, q * 1.98), (a + 4 * q, 81, q * .98), (a + 5 * q, 89, q)], .85, att=.06, legato=False); tune(c, 'vla_sus', [(a, 64, q * 2), (a + 2 * q, 60, q * 2), (a + 4 * q, 65, q * 2)], .6, att=.08); tune(c, 'vc_sus', [(a, 48, q * 2), (a + 2 * q, 52, q * 2), (a + 4 * q, 53, q * 2)], .7, att=.06); tune(c, 'hrn_sus', [(a, 55, q * 4), (a + 4 * q, 57, q * 2)], .42, att=.3); tune(c, 'fl_sus', [(a + 2 * q, 91, q * 1.9), (a + 5 * q, 93, q)], .4, att=.1); c.n('cb_sus', a, 36, q * 4, .6, att=.1); c.n('cb_sus', a + 4 * q, 41, q * 2, .6, att=.1)
[c.n('harp', a + q * i / 2, m, 1.0, .5) for i, m in enumerate((48, 55, 60, 64, 52, 55, 60, 67, 53, 57, 60, 65))]; c.done(-17.5)
# s25: Mom. The orchestra stops at once; the bassoon has the last word
t = L['18'][1] + .02; c = Cue(t, C['s26'], .12, .9, fade=.03)
if C['s26'] - t > .2: c.n('bsn_stac', t + .02, 43, .14, .9); c.n('bsn_stac', t + .20, 36, .2, .9); c.n('vln_pizz', t + .02, 55, .1, .8); c.n('vln_pizz', t + .20, 48, .1, .8); c.done(-18)
# ================================================================ s26: the whole street. The orchestra sings the three words with them ... and the last note is wrong again
a, b, bl = C['s26'], END, TL.ev['blink3'][0]; g, n_, h = w('20', 0), w('20', 1), w('20', 2); c = Cue(a, bl + .05, .34, 2.2, fade=.10); c.ch('vla_sus', a, (60, 65, 69), g - a, .42, att=.2); c.n('vc_sus', a, 53, g - a, .45, att=.15); [c.n('harp', a + (g - a) * i / 8, m, .9, .5) for i, m in enumerate((53, 57, 60, 65, 69, 72, 77, 81))]
for t, d, mel, mid, lo in ((g, n_ - g, 79, (55, 59, 62), 43), (n_, h - n_, 88, (55, 60, 64), 40), (h, max(.3, bl - h), 84, (55, 60, 64), 36)): c.n('vln_sus', t, mel, d, .95, att=.03); c.n('vln_trem', t, mel, d, .7, att=.02); c.n('tpt_sus', t, mel - 12, d, .6, att=.02); c.n('hrn_sus', t, mel - 24, d, .8, att=.02); c.ch('vla_sus', t, mid, d, .6, att=.03); c.n('cb_sus', t, lo, d, .8, att=.02); c.n('vc_sus', t, lo + 12, d, .8, att=.02); c.n('glock', t, mel + 12, .8, .7); c.hit('timp', t, 0, .14, midi=max(36, lo))
bx(c, [(g, 91, .9), (n_, 100, .9), (h, 96, 1.0)], .16, seed=6); c.hit('crash', h, 0, .08); q = h + .5; [c.n('harp', q + .12 * i, m, .9, .5) for i, m in enumerate((60, 64, 67, 72, 76, 79, 84)) if q + .12 * i < bl - .1]; c.done(-16)
c = Cue(bl, END, .4, 2.4, fade=.03); c.n('piano', bl + .02, 25, 1.0, .7); bx(c, [(bl + .02, 85, .9)], .3, seed=7); c.ch('vln_trem', bl, (85, 90), END - bl, .5, att=.05); c.done(-22)
if __name__ == '__main__':
    OUT[:] = np.clip(OUT, -1, 1); sf.write(B + '/score.wav', OUT.astype(np.float32), SR, subtype='FLOAT'); print('score.wav', round(len(OUT) / SR, 3), 's')
