# MOM VS MONSTER - the music. All melodies original. Real strings, harp-free: vln/vla/vc/cb + piano from orch.py (VSCO 2 CE, CC0),
# the music box from trendsound.py, and a small synthesised toy brass band for Dad.
#   python3 score.py   -> build/score.wav (48 kHz stereo, exactly as long as the video, the end flows into the start)
# The idea in one line: the monster owns a four-note music-box motif  E - C - F - B  over a held low E.
#   hook: motif complete + scream   Dad: pompous C major fanfare that sinks when he sees the monster, motif without its last note: the gulp IS the last note
#   blanket: tiptoe pizzicato       Mom: slow heavy low string march on her slippers (much bigger than anything the monster got)
#   monster sees the mud: his own motif, slowed and sinking, last note = his gulp      end: the hook again with Mom's march under it, B leads back into the first E
import sys, os
sys.dont_write_bytecode = True
sys.path[:0] = ['/home/claude/p29', '/home/claude/bl']
import numpy as np, soundfile as sf, soxr, scipy.signal as ss
import orch, trendsound as ts
from mix import Timeline, SR, B, add, db
from foley import modal, burst, bp, lp, pk, grit, room, T as tt
TL = Timeline(quiet=True); END = TL.end; N = int(round(END * SR)); OUT = np.zeros((N, 2)); C = TL.cut; EV = TL.ev
def ev(name, dflt, k=0): return EV[name][min(k, len(EV[name]) - 1)] if EV.get(name) else dflt
def line(k, dflt): return TL.lines.get(k, (dflt, dflt + 1.0))
def hz(m): return 440 * 2 ** ((m - 69) / 12)
M = [88, 84, 77, 83]                                                       # the motif: E6 C6 F5 B5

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

# ---------------------------------------------------------------- the held low E: wakes up right after Mom's head snaps round, runs through the loop point into the hook
slam = ev('door_slam', C('s1')); s10 = ev('mom_slide', C('s10')); sn = ev('mom_snap', s10 + .42); p0 = min(sn + .10, END - .1); c = Cue(p0, END + slam, .3, 2.0); d = END + slam - p0
c.n('cb_sus', p0, 28, d, .55, att=.40); c.n('vc_sus', p0, 40, d, .55, att=.35); c.n('vc_sus', p0 + .1, 47, d - .1, .25, att=.5); c.n('vc_trem', END - .1, 40, slam + .1, .45, att=.3); c.done(-23.5)
# ---------------------------------------------------------------- s0 hook: E on the very first frame, C, F when his eyes open. The fourth note never comes: Noob's scream is the fourth note. Then the box spins wild
a, _ = line('01', .55); e = ev('eyes_snap', .28); nt = [(0.0, M[0], .95), (e * .56, M[1], .8), (e, M[2], .9)]; t, k = a + .06, 3
while t < slam - .03: nt.append((t, M[k % 4], .55 + .3 * (t - a) / max(.1, slam - a))); t += .105; k += 1
y, t0 = box(nt, 3, .8); c = Cue(-.03, slam, .2, 1.4); c.put(y, t0, 1); c.done(-18.5)
c = Cue(a, slam, .25, 1.4)
for m, v in ((76, .55), (77, .55), (83, .5)): c.n('vln_trem', a, m, slam - a + .2, v, att=(slam - a) * .8)
c.done(-24)
# ---------------------------------------------------------------- s1 Dad: ta-ta-ta TA - TA - TAAA (C major, pompous); the last chord sinks as soon as we see the monster
s2, s3 = C('s2'), C('s3'); q = slam + .10; f0 = .61; drop = max(s2 + .02, q + f0 + .35); fall = .34; hold = drop + fall - (q + f0); sg = (drop - (q + f0), hold, 11); f = []
for i in range(3): f += [(i * .075, m, .055, .85, None) for m in (67, 64)]
for dt, ch in ((.25, (72, 67, 48)), (.43, (76, 67, 53))): f += [(dt, m, .14, .95, None) for m in ch]
f += [(f0, m, hold, 1.0 if m == 79 else .85, sg) for m in (79, 74, 71, 55)]; c = Cue(q, drop + fall, .16, 1.0, fade=.05); c.put(brass(f, c.d, 5), q, .5)
for i in range(3): c.put(snare(20 + i, .5 + .1 * i), q + i * .075, .30)
for i, dt in enumerate((.25, .43, f0)): c.put(snare(30 + i), q + dt, .38); c.n('vc_sus', q + dt, (48, 53, 43)[i], .14 if i < 2 else drop - q - f0, .9, att=.01); c.n('vln_pizz', q + dt, (72, 76, 79)[i], .4, .9)
c.put(drum(7, 1.5), q + f0, .35); c.done(-14.5, .55)
# ---------------------------------------------------------------- s2: he sees the monster. NOTHING. No strings, no swell: the room, one cricket, wood and bones (mix.py). Only at the face three notes of
# the music box, and the fourth never comes: Dad's gulp is the last note, and "Nope." stands completely alone
g = ev('gulp', s3 + .4); y, t0 = box([(s3 - .46, M[0], .85), (s3 - .29, M[1], .8), (s3 - .12, M[2], .85)], 4, 1.2); c = Cue(s3 - .49, max(s3 + .3, g - .02), .2, 1.4, fade=.12); c.put(y, t0); c.done(-20.5)

# ---------------------------------------------------------------- tiptoe under the blanket
def tiptoe(a, b, low, voice, shake=None, big=False):
    """Sneaking feet: low plucked steps with a hiccup on the weak beats; thins out while somebody whispers."""
    c = Cue(a, b, .14, 1.0); st = .165; PAT = [(0, 0, .8), (1, 12, .35), (2, 3, .7), (3, 6, .75), (4, 7, .85), (5, 18, .3), (6, 6, .7), (7, 3, .65)]; k = 0; t = a + .02
    while t < b - .10:
        o, iv, v = PAT[k % 8]; talk = voice[0] - .06 < t < voice[1] + .02
        if not (shake and shake - .05 < t < shake + .72) and not (talk and k % 2): c.n('vln_pizz', t, low + iv + (0 if iv < 12 else 12), .4, v * (.7 if talk else 1)); c.n('cb_sus', t, 28 + iv % 12, .09, .55, att=.005, rel=.08) if big and k % 2 == 0 else None
        t += st; k += 1
    if shake:
        for i, m in enumerate((64, 63, 64)): c.n('vln_pizz', shake + .06 + i * .16, m, .3, .75 - .08 * i); c.n('vln_pizz', shake + .06 + i * .16, m - 12, .3, .55)                 # no - no - no
    return c
m5 = line('05', C('s5') + .06); b1 = ev('blanket1', C('s4')); tiptoe(b1 + .10, min(C('s5'), m5[0]) - .03, 40, line('04', b1 + .45), ev('head_shake', None) if EV['head_shake'] else None).done(-21)
# ---------------------------------------------------------------- s5 MOOOM: the whole string section screams with him and is cut dead
a, b = m5[0], min(max(m5[1], a + .4), C('s6')) if m5[1] < C('s6') else C('s6'); d = b - a; c = Cue(a, b, .3, 1.8, fade=.05); n5 = max(5, int(d / .09))
for i in range(n5): c.n('vln_trem', a + i * d / n5, 64 + int(i * 16 / n5), d / n5 + .05, .45 + .5 * i / n5, att=.02)
for m in (76, 77, 82): c.n('vln_trem', a + d * .3, m, d * .72, .7, att=d * .5)
c.n('vc_trem', a, 40, d, .8, att=d * .3); c.n('vc_trem', a, 46, d, .75, att=d * .4); c.n('cb_sus', a, 28, d, .8, att=.05); c.put(drum(8), a, .5); c.done(-16)

# ---------------------------------------------------------------- Mom's march: every slipper is a low string stroke. E - F - E - Bb, slow and heavy
def stroke(c, t, k, v, dur=.19):
    lo = (28, 29, 28, 34)[k % 4]
    for inst, m, w in (('cb_sus', lo, 1.0), ('vc_sus', lo + 12, 1.0), ('vc_sus', lo + 19 if k % 4 != 3 else lo + 18, .7), ('vla_sus', lo + 24, .85), ('vln_sus', lo + 36, .5)): c.n(inst, t, m, dur, min(1, v * w), att=.007, rel=.11, legato=True)       # legato = skip the slow bow start: it bites at once
    c.n('piano', t, lo, dur + .12, v * .9, rel=.15); c.put(drum(40 + k, 1.0 if k % 4 != 3 else 1.12), t, .34 * v)
Q = dict(zip([k for k in ('01', '06', '07') if k in TL.lines], TL.silences())); s6 = C('s6'); w0 = Q['06'][0] if '06' in Q else C('s7a') + .3; fl = EV['slipper_flaps'] or [s6 + .6, s6 + 1.0]; tp = EV['slipper_taps']; last = max(tp) if tp else fl[-1]; stop = min(tp) - .05 if tp else w0
c = Cue(s6, stop, .10, .9, fade=.07, comp=False)                           # her steps: a stroke under every slipper, air between them
for k, t in enumerate(fl): stroke(c, t, k if k < len(fl) - 1 else 3, 1.0 if k < len(fl) - 1 else .88, .17 if k < len(fl) - 1 else .22)
c.done(-12.5); c = Cue(s6 + .3, w0, .3, 2.2, fade=.03); c.n('cb_sus', s6 + .35, 28, w0 - s6, .5, att=1.0); c.n('vc_trem', s6 + .6, 41, w0 - s6, .35, att=1.2); c.done(-30)            # tap tap tap stands almost alone: only a dark breath below
t, k = last + .30, 0; c = Cue(t - .02, max(w0, t + .2), .12, 1.0, fade=.03, comp=False)                                                                                                       # only if the lead leaves room before "Who."
while t < w0 - .2: stroke(c, t, k, .88 + .04 * min(k, 3)); t += .5; k += 1
if k: c.done(-14)
# under her words the march goes on: it lands in her two pauses and on the crash zoom, half-time steps in between
z = ev('crash_zoom', C('s8')) + .17; W = TL.words06; ends = [w[2] for w in W if w[0].lower().startswith(('who', 'walk'))] or [line('06', C('s7a'))[0] + .5]; A = [t_ + .035 for t_ in ends] + [z]; on = next((w[1] for w in W if w[0].lower().startswith('on')), A[-2] + .3)
c = Cue(A[0] - .02, z, .14, 1.1, fade=.03, comp=False); k = 0
for t1, t2 in zip(A[:-1], A[1:]):
    n = max(1, int(round((t2 - t1) / .53)))
    for i in range(n): stroke(c, t1 + (t2 - t1) * i / n, k, .95 if i == 0 else .6, .20 if i == 0 else .15); k += 1
c.done(-11.5); c = Cue(on, z, .3, 2.0, fade=.03)
for m in (52, 53): c.n('vc_trem', on, m, z - on, .5, att=(z - on) * .85)
c.n('vln_trem', on + .4, 77, z - on - .4, .3, att=(z - on) * .6); c.n('cb_sus', on, 28, z - on, .5, att=.4); c.done(-21)
# ---------------------------------------------------------------- s8 crash zoom: one shriek of strings, then HIS motif sinks, and the last note is his gulp
c = Cue(z - .02, z + .20, .35, 1.6, ring=.22)
for m in (83, 84, 86): c.n('vln_trem', z, m, .2, .95, att=.005); c.n('vln_sus', z, m, .16, .85, att=.005)
c.n('vc_sus', z, 41, .2, .95, att=.005); c.n('piano', z, 29, .6, 1.0); c.n('piano', z, 28, .6, 1.0); c.put(drum(9), z, .3); c.done(-15)
g2 = ev('gulp2', C('s9') - .3); p = max(z + .10, g2 - .62); w = (g2 - p) / 3; y, t0 = box([(p, M[0], .8), (p + w * .95, M[1], .75), (p + w * 1.95, M[2], .85)], 6, 2.0, sink=2.2); c = Cue(p - .05, max(g2 + .02, p + .3), .2, 1.4, fade=.06); c.put(y, t0); c.done(-21.5)
# ---------------------------------------------------------------- s9: the blanket lands, nothing, "Is she gone?", nothing, tap tap tap
b2 = ev('blanket2', C('s9')); b9 = Q['07'][0] if '07' in Q else b2
if b9 - b2 > .6: tiptoe(b2 + .10, b9, 40, (99, 99), big=True).done(-21)
# ---------------------------------------------------------------- s10: nothing while Mom slides in and stares at us. SNAP. Then one single music-box note, the B that was missing all the time,
# and the loop answers it with the E of the first frame
b = min(sn + .24, END - .12); y, t0 = box([(b, M[3], .95)], 7, .8); c = Cue(b - .05, END, .2, 1.4, ring=.5); c.put(y, t0); c.done(-19)

if __name__ == '__main__':
    OUT[:] = np.clip(OUT, -1, 1); sf.write(B + '/score.wav', OUT.astype(np.float32), SR, subtype='FLOAT'); print('score.wav', round(len(OUT) / SR, 3), 's  peak', round(20 * np.log10(np.abs(OUT).max()), 1), 'dB')
