# FULL NAME (p30) - the music. All original, another tune than p29: a crooked lullaby in D minor (D F E G#) for the monster, low D - Eb - D - G# strokes for Mom's slippers.
#   python3 score.py -> build/score.wav.  The joke of this score: whenever Mom speaks, the orchestra shuts up.
import sys, os
sys.dont_write_bytecode = True
sys.path[:0] = ['/home/claude/p30', '/home/claude/bl']
import numpy as np, soundfile as sf, soxr, scipy.signal as ss
import orch, trendsound as ts
from mix import Timeline, SR, B, add, db
from foley import modal, burst, bp, lp, pk, grit, room, T as tt
TL = Timeline(quiet=True); END = TL.end; N = int(round(END * SR)); OUT = np.zeros((N, 2)); C = TL.cut; EV = TL.ev
def ev(name, dflt, k=0): return EV[name][min(k, len(EV[name]) - 1)] if EV.get(name) else dflt
def line(k, dflt): return TL.lines.get(k, (dflt, dflt + 1.0))
def hz(m): return 440 * 2 ** ((m - 69) / 12)
M = [86, 89, 88, 80]                                                       # the motif: D6 F6 E6 G#5, a lullaby that ends on the wrong note

class Cue:
    """One piece of music with its own room, cut (or not) at `b`, and set so that its loudest 100 ms sit at `level` dB."""
    def __init__(self, a, b, verb=.28, secs=1.8, ring=0.0, fade=.035, comp=True):
        self.a, self.b, self.verb, self.secs, self.ring, self.fade, self.comp = a, b, verb, secs, ring, fade, comp; self.d = max(.3, b - a) + ring + .4; self.S = orch.Score(self.d, seed=int(a * 100) + 3); self.x = np.zeros((int(self.d * SR), 2)); self.used = False
    def n(self, inst, t, m, dur, vel, **kw): self.used = True; kw.setdefault('human', .003); self.S.note(inst, max(0, t - self.a), m, dur, vel, **kw)
    def put(self, y, t, g=1.0):
        y = np.stack([y, y], 1) * .71 if y.ndim == 1 else y; i = int((t - self.a) * SR)
        if i < 0: y, i = y[-i:], 0
        m = min(len(y), len(self.x) - i)
        if m > 0: self.x[i:i + m] += y[:m] * g
    def done(self, level, strings=1.0, bright=1.0):
        y = self.x.copy()
        if self.used: q = soxr.resample(self.S.render(verb=self.verb, verb_secs=self.secs, bright=bright, comp=self.comp), orch.SR, SR); m = min(len(q), len(y)); y[:m] += q[:m] * strings
        n = min(len(y), int((self.b - self.a + self.ring) * SR)); y = y[:n]; f = min(n, int((self.fade if not self.ring else self.ring) * SR)); y[-f:] *= np.cos(np.linspace(0, np.pi / 2, f))[:, None] ** 2
        h = int(.1 * SR); p = np.convolve((y ** 2).mean(1), np.ones(h) / h, 'same') if n > h else (y ** 2).mean(1); y *= db(level) / (np.sqrt(p.max()) + 1e-9); add(OUT, y, self.a); return y

def box(notes, seed=1, wob=1.0, sink=None):
    """Music box: notes = [(t, midi, vel)]; returns (audio, start time). sink = semitones the spring sags over the phrase."""
    t0 = min(q[0] for q in notes); y = ts._box_render([(t - t0, m, v) for t, m, v in notes], 60, seed=seed, tick=.0, length=max(q[0] for q in notes) - t0 + 2.6); y = ts.tape_wobble(y, wob, seed).astype(np.float64)
    if sink: u = np.linspace(0, 1, len(y)); L = max(q[0] for q in notes) - t0 + .25; r = 2 ** (-sink * np.clip(u * len(y) / SR / L, 0, 1.4) ** 1.3 / 12); p = np.cumsum(r); y = np.stack([np.interp(p, np.arange(len(y)), y[:, c]) for c in range(2)], 1)
    return y, t0 - .03

def brass(notes, d, seed=5):
    """A small pompous toy band: rich harmonics that open with loudness, lip noise, a scoop into every note, vibrato on long ones. notes = [(t, midi, dur, vel, sag)]"""
    r = np.random.default_rng(seed); out = np.zeros((int(d * SR), 2))
    for t, m, dur, vel, sag in notes:
        for pl in range(2):
            n = int((dur + .06) * SR); x = np.arange(n) / SR; u = x / dur; env = np.minimum(1, x / .018) ** .7 * np.where(x < dur, 1, np.clip(1 - (x - dur) / .06, 0, 1)); env *= (1 - .22 * np.exp(-((x - .07) / .05) ** 2)) if dur > .15 else 1
            late = np.clip((x - .16) / .2, 0, 1); c = -55 * np.exp(-x / .014) + 14 * late * np.sin(2 * np.pi * 5.6 * x + pl) + r.normal(0, 5)
            if sag: a, b, st = sag; w = np.clip((x - a) / (b - a), 0, 1); c = c - 100 * st * w ** 1.5 + 55 * w * np.sin(2 * np.pi * (5.4 - 1.8 * w) * x); env = env * (1 - .90 * w ** .9)     # courage leaves the trumpet
            f = hz(m) * 2 ** (c / 1200); ph = 2 * np.pi * np.cumsum(f) / SR + r.uniform(0, 6); br = np.clip(vel * env, 0, 1); y = np.zeros(n)
            for k in range(1, int(min(26, 11000 / hz(m))) + 1): fk = hz(m) * k; g = (1 + 1.5 * np.exp(-((fk - 1250) / 520) ** 2) + .7 * np.exp(-((fk - 2500) / 800) ** 2)); y += g * np.exp(-k * (.50 - .30 * br)) * np.sin(k * ph)
            y = np.tanh(1.2 * y / 2.6) * env * vel; nz = bp(r.normal(0, 1, n), 900, 5000, 1); y += .10 * vel * nz / nz.std() * np.exp(-x / .012) * .3; p = np.clip((m - 66) / 26 + (.18 if pl else -.18), -.6, .6); an = (p + 1) * np.pi / 4; i = int((t + pl * .007) * SR); q = min(n, len(out) - i)
            if q > 0: out[i:i + q, 0] += y[:q] * np.cos(an); out[i:i + q, 1] += y[:q] * np.sin(an)
    return out
def drum(sd, f=1.0, hard=1.0):
    """The big drum under Mom's feet: a low skin that a phone can still hear (overtones and stick)."""
    r = np.random.default_rng(sd); t = tt(.7); y = np.sin(2 * np.pi * np.cumsum(f * (50 + 38 * np.exp(-t * 24))) / SR) * np.exp(-t / .13); z = modal(burst(3.5, r, 60, 3000 * hard), [(92 * f, .3, 1), (147 * f, .24, .9), (211 * f, .18, .8), (296 * f, .13, .7), (420 * f, .09, .6), (610 * f, .06, .5)], .6); m = min(len(y), len(z)); return grit(pk(y[:m]) * .75 + pk(z[:m]) * .8, .55, 4, 350, 1900)
def snare(sd, g=1.0):
    r = np.random.default_rng(sd); n = int(.16 * SR); t = np.arange(n) / SR; return g * (pk(bp(r.normal(0, 1, n), 1300, 8500, 1)) * np.exp(-t / .032) * .7 + np.sin(2 * np.pi * 212 * t) * np.exp(-t / .03) * .35 + np.sin(2 * np.pi * 341 * t) * np.exp(-t / .02) * .2)


def stroke(c, t, k, v, dur=.19):
    lo = (26, 27, 26, 32)[k % 4]
    for inst, m, w in (('cb_sus', lo, 1.0), ('vc_sus', lo + 12, 1.0), ('vc_sus', lo + 19 if k % 4 != 3 else lo + 18, .7), ('vla_sus', lo + 24, .85), ('vln_sus', lo + 36, .5)): c.n(inst, t, m, dur, min(1, v * w), att=.007, rel=.11, legato=True)       # legato = skip the slow bow start: it bites at once
    c.n('piano', t, lo, dur + .12, v * .9, rel=.15); c.put(drum(40 + k, 1.0 if k % 4 != 3 else 1.12), t, .34 * v)

def lullaby(t0, st, n=4, vel=.85, seed=3, wob=.9): return box([(t0 + i * st, M[i % 4], vel * (1 if i % 4 else 1.08)) for i in range(n)], seed, wob)
v1, v2, v3, v4, v5 = (line(k, 0) for k in ('01', '02', '03', '04', '05')); stop = v1[0] - .03
# s0: he hangs over Noob. Lullaby + low drone + strings that creep up, and Mom's shout cuts it dead in the middle of the bar
y, t0 = lullaby(0.0, stop / 4.0); c = Cue(-.03, stop, .2, 1.4, fade=.012); c.put(y, t0); c.done(-18.5)
c = Cue(0, stop, .28, 1.6, fade=.012); c.n('cb_sus', 0, 38, stop + .2, .6, att=.02); c.n('vc_trem', 0, 38, stop + .2, .55, att=.25); c.n('vc_trem', .1, 39, stop + .1, .5, att=.35); [c.n('vln_trem', .15, m, stop, .5, att=.4) for m in (80, 81)]; c.done(-20.5)
# s1: nothing but two plucks for four eyes
c = Cue(ev('eyes_dart', 2.05) - .02, C('s2'), .16, 1.0)
for t, m in ((ev('eyes_dart', 2.05), 69), (ev('eyes_meet', 2.45), 70)): c.n('vln_pizz', t, m, .3, .8); c.n('vln_pizz', t + .05, m - 12, .3, .7)
c.done(-20)
# s2: one very high thin string over a heartbeat while he whispers, it stops when he gulps
g = ev('gulp', 4.45); c = Cue(C('s2'), g, .3, 1.8, fade=.03); c.n('vln_trem', C('s2'), 86, g - C('s2'), .3, att=.3); t = C('s2') + .05
while t < g - .1: c.n('vln_pizz', t, 38, .25, .8); c.n('vln_pizz', t + .16, 38, .2, .55); t += .62
c.done(-23)
# s3: "Everything." stands alone. A cricket (mix.py). s4: Mom's strokes, one per slipper, closer and heavier
fl = EV['flaps']
if fl:
    c = Cue(fl[0] - .02, C('s5') + .02, .12, 1.0, fade=.04, comp=False); [stroke(c, t, k, .72 + .12 * k, .17) for k, t in enumerate(fl)]; c.done(-13)
# s5: run! the strings race up, snare rolls, the closet door is the last beat
a, b = ev('blanket_fly', 6.98), ev('closet_slam', 7.5); c = Cue(a - .02, b, .18, 1.2, fade=.015); run = [62, 63, 65, 68, 69, 71, 74, 75, 77, 80, 81, 83]
for i, m in enumerate(run): t = a + (b - a) * i / len(run); c.n('vln_trem', t, m, .08, .6 + .03 * i, att=.004); c.n('vln_pizz', t, m, .2, .8); c.put(snare(50 + i, .35 + .05 * i), t, .22)
c.n('vc_trem', a, 38, b - a, .8, att=.2); c.done(-15.5)
# s6: from inside the closet: a heartbeat in wood, her strokes swallowed by the coats
def dull(x, f=420): return ss.sosfilt(ss.butter(3, f / (SR / 2), output='sos'), x, axis=0)
a, b = C('s6') + .12, C('s7'); c = Cue(a, b, .1, .8, fade=.03); t = a + .05
while t < b - .15: c.put(dull(drum(60, 1.15)), t, .5); c.put(dull(drum(61, 1.0)), t + .15, .32); t += .46
c.done(-21)
for k, t in enumerate(EV['slippers']): c = Cue(t - .01, t + .30, .1, .8, ring=.1, comp=False); stroke(c, t, k, .8, .15); c.x = dull(c.x); c.done(-20, bright=.05)
# s7: outside again, two heavy strokes, then the orchestra holds its breath for her
sl = EV['slippers_in']
if sl: c = Cue(sl[0] - .02, min(v4[0] - .32, sl[-1] + .5), .12, 1.0, fade=.05, comp=False); [stroke(c, t, (0, 3)[k % 2], .95, .2) for k, t in enumerate(sl)]; c.done(-13)
# s8: a cluster creeps in under "your feet" and hangs until the first foot moves
fp = EV['feet_pull'] or [v4[1] + .3]; a = v4[0] + .58; c = Cue(a, fp[0] - .02, .3, 2.0, fade=.05); d = fp[0] - a
for m in (50, 51): c.n('vc_trem', a, m, d, .5, att=d * .7)
c.n('vln_trem', a + .3, 80, d - .3, .3, att=d * .6); c.done(-22)
# s9: every foot gets a silly little climb
for k, t in enumerate(fp): c = Cue(t - .01, t + .42, .14, .9, ring=.1); [c.n('vln_pizz', t + .045 * i, m + 2 * k, .25, .6 + .08 * i) for i, m in enumerate((62, 65, 68, 71, 74, 77))]; c.done(-20)
# s10: she walks away (dull, softer each time), then the first friendly chord of the film... and nothing. SNAP. Everybody screams.
for k, t in enumerate(EV['slippers_away']): c = Cue(t - .01, t + .28, .1, .8, ring=.1, comp=False); stroke(c, t, k % 2, .8 - .1 * k, .15); c.x = dull(c.x); c.done(-21 - 4 * k, bright=.05)
ph, md = ev('phew', 14.25), ev('mom_drop', 14.8); c = Cue(ph + .02, md - .02, .3, 1.6, fade=.10); [c.n('harp', ph + .03 + .05 * i, m, 1.2, .5) for i, m in enumerate((50, 57, 62, 66, 69, 74))]; [c.n(q, ph + .05, m, md - ph, .4, att=.12) for q, m in (('vc_sus', 50), ('vla_sus', 57), ('vla_sus', 66))]; c.done(-22)
a = v5[0]; c = Cue(a, END, .25, 1.4, ring=.06, fade=.02); d = END - a
for m in (74, 75, 80, 81): c.n('vln_trem', a, m, d, .95, att=.004)
c.n('vc_trem', a, 38, d, .95, att=.004); c.n('vc_trem', a, 44, d, .9, att=.004); c.n('piano', a, 26, .6, 1.0); c.n('piano', a, 27, .6, 1.0); c.put(drum(9), a, .4); c.done(-15)

if __name__ == '__main__':
    OUT[:] = np.clip(OUT, -1, 1); sf.write(B + '/score.wav', OUT.astype(np.float32), SR, subtype='FLOAT'); print('score.wav', round(len(OUT) / SR, 3), 's')
