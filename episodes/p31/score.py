# SUPERHEROES (p31) - the music. All original. A pompous toy fanfare in D major for the Pajama Squad, our low D - Eb - D - G# strokes for Mom's slippers (same as video 2: her trademark).
#   python3 score.py -> build/score.wav.  The joke: the heroes' music dies every time something real happens.
import sys, os, json
sys.dont_write_bytecode = True
sys.path[:0] = ['/home/claude/p31', '/home/claude/bl']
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

L = {k: v for k, v in TL.lines.items()}; J = json.load(open('/home/claude/p31/build/real.json')); E = J['events']; S_ = J['cuts']
def real(notes, d):
    """the same notes played by recorded trumpets, horns and trombones (VSCO 2 CE, CC0)"""
    S = orch.Score(d + 1.0, seed=9)
    for t, m, dur, v, _s in notes:
        k = 'stac' if dur < .16 else 'sus'; inst = ('tpt_' if m >= 64 else 'hrn_' if m >= 54 else 'tbn_') + k; S.note(inst, t, m, dur, v, att=.004, rel=.10, human=.002)
        if m >= 69: S.note('hrn_' + k, t, m - 12, dur, v * .92, att=.004, rel=.10, human=.004)
        if m < 60: S.note('tbn_' + k, t, m, dur, v, att=.004, rel=.10, human=.004)
    y = soxr.resample(S.render(verb=.16, verb_secs=1.2, bright=1.0, comp=False), orch.SR, SR); return y
def fan(c, notes, g=1.0, seed=5):
    d = max(t + dur for t, m, dur, v, s in notes) - min(q[0] for q in notes) + .3; t0 = min(q[0] for q in notes); ns = [(t - t0, m, dur, v, s) for t, m, dur, v, s in notes]; toy = brass(ns, d, seed)
    if any(s for *_q, s in ns): c.put(toy, t0, g); return                 # a trumpet that loses its courage: only the toy one can do that
    y = real(ns, d); n = int(min(d, .5) * SR); r = lambda x: np.sqrt((x[:n] ** 2).mean()) + 1e-9; y = y * r(toy) / r(y); m = max(len(y), len(toy)); z = np.zeros((m, 2)); z[:len(y)] += .95 * y; z[:len(toy)] += .22 * toy; c.put(z, t0, g)
def chord(c, t, ms, dur, v, sag=None, g=1.0): fan(c, [(t + .004 * i, m, dur, v, sag) for i, m in enumerate(ms)], g, int(t * 10) + 3)
def braam(c, t, dur, v=1.0):
    """the villain chord: low D, Eb, G#: brass, tremolo strings, piano, drum"""
    chord(c, t, (38, 45, 51, 56), dur, v, None, .55); [c.n(i, t, m, dur, .95 * v, att=.004) for i, m in (('cb_sus', 26), ('vc_trem', 38), ('vc_trem', 44), ('vla_sus', 51), ('vln_trem', 68), ('vln_trem', 69))]; c.n('piano', t, 26, .7, 1.0); c.n('piano', t, 27, .7, .9); c.put(drum(9), t, .45)
def warp(y, speed):
    """tape that slows down: speed(u) for u 0..1 of the OUTPUT"""
    n = len(y); p = np.cumsum(speed(np.linspace(0, 1, n))); return np.stack([np.interp(p, np.arange(n), y[:, c], right=0) for c in range(2)], 1)
# s0 the villain roars at a boy with a saucepan: one huge ugly chord and three war drums
c = Cue(0, S_['s1'], .25, 1.6, fade=.05); braam(c, 0, 1.45); [c.put(drum(20 + i), t, .30) for i, t in enumerate((.42, .60, .98))]; c.done(-15.5)
# s1 the fanfare: ta-ta-ta TAAA. It steps back while he talks and comes back for the last word
a = S_['s1']; c = Cue(a - .16, S_['s2'], .18, 1.3, fade=.03); [c.put(snare(30 + i, .6 + .08 * i), a - .15 + .05 * i, .20) for i in range(3)]
chord(c, a, (62, 66, 69, 74), .12, .95); chord(c, a + .17, (62, 66, 69, 74), .10, .8); chord(c, a + .30, (62, 66, 69, 74), .10, .85); chord(c, a + .44, (62, 69, 74, 78, 81), 1.10, 1.0)
for i, t in enumerate((0, .17, .30, .44)): c.put(snare(40 + i, .8), a + t, .22)
c.put(drum(33, 1.1), a, .35); c.put(drum(34, 1.1), a + .44, .40); [c.n('vln_trem', a + .44, m, 1.1, .7, att=.02) for m in (74, 81, 86)]; c.n('cb_sus', a + .44, 38, 1.1, .8, att=.01); c.done(-14.5)
# s2 Dad falls out of the ceiling (strings run down), lands, and gets the same fanfare one step higher
a, b = S_['s2'], E['land']; c = Cue(a - .01, b + .02, .15, 1.0, fade=.02); n = 14; [c.n('vln_pizz', a + (b - a) * (i / n) ** .85, 93 - 2 * i, .15, .9) for i in range(n)]; [c.n('vln_trem', a + (b - a) * (i / n) ** .85, 81 - 2 * i, .06, .8, att=.004) for i in range(n)]; c.done(-18)
c = Cue(b - .01, S_['s3'], .18, 1.3, fade=.03); c.put(drum(35, 1.0), b, .55); chord(c, b, (52, 59, 64, 68, 71, 76), .28, 1.0); chord(c, b + .42, (64, 68, 71, 76), .10, .85); chord(c, b + .55, (64, 71, 76, 80, 83), .90, 1.0); c.put(snare(47, .9), b, .24); c.put(snare(48, .8), b + .42, .2); c.put(drum(36, 1.1), b + .55, .40); [c.n('vln_trem', b + .55, m, .9, .7, att=.02) for m in (76, 83, 88)]; c.done(-14.5)
# s3 the fight music has just started when time slows down: the tape dies, one high string and a harp stay in the air, and climb to the kick
a, sl, kk = S_['s3'], E['slow_in'], E['kick']; c = Cue(a, kk, .22, 1.6, fade=.012)
d = Cue(0, 1.6, .15, 1.0); seq = (74, 77, 76, 80, 74, 77, 81, 80); [d.n('vln_trem', .075 * i, seq[i % 8] + (12 if i % 16 > 7 else 0), .07, .9, att=.004) for i in range(20)]; [d.n('vc_sus', .15 * i, 38 if i % 2 == 0 else 45, .12, .9, att=.004) for i in range(10)]; [d.put(snare(60 + i, .6), .15 * i, .2) for i in range(10)]; q = soxr.resample(d.S.render(verb=.1, verb_secs=1.0, bright=1.0, comp=True), orch.SR, SR); m = min(len(q), len(d.x)); y = d.x.copy(); y[:m] += q[:m]; y = y[:int(1.25 * SR)]; w = warp(y, lambda u: np.where(u < .16, 1.0, np.maximum(.10, 1 - 2.2 * (u - .16)))); w *= np.interp(np.linspace(0, 1, len(w)), (0, .45, .9, 1), (1, .9, .1, 0))[:, None]; c.put(w / np.abs(w).max(), a, .5)
[c.n('vln_trem', sl + .1, m, kk - sl - .1, .34, att=.4) for m in (86, 93)]; harp = (62, 66, 69, 74, 78, 81, 86, 90, 93); [c.n('harp', sl + .42 + (kk - sl - .45) * (i / len(harp)) ** .8, m, .8, .35 + .06 * i) for i, m in enumerate(harp)]; c.done(-18)
# the kick: one hit, then the strings chase the cushion across the room; they stop dead when it touches the vase
b = E['vase_hit']; c = Cue(kk - .005, b, .14, 1.0, fade=.010); chord(c, kk, (50, 57, 62, 66, 74), .22, 1.0); c.put(drum(37), kk, .5); c.put(snare(49, 1.0), kk, .25); run = (74, 76, 78, 79, 81, 83, 85, 86, 88, 90); [c.n('vln_trem', kk + .16 + (b - kk - .16) * i / len(run), m, .07, .7 + .03 * i, att=.004) for i, m in enumerate(run)]; [c.n('vln_pizz', kk + .16 + (b - kk - .16) * i / len(run), m - 12, .1, .8) for i, m in enumerate(run)]; [c.put(snare(70 + i, .3 + .05 * i), kk + .16 + (b - kk - .16) * i / 10, .18) for i in range(10)]; c.done(-14)
# s4-s5 nothing but the vase... and one thin cluster of strings that nobody dares to breathe under
a, b = E['wobble'] + .10, E['settle']; c = Cue(a, b, .3, 1.8, fade=.10); [c.n('vln_trem', a, m, b - a, .30, att=.5) for m in (88, 89)]; c.n('vc_trem', a + .3, 38, b - a - .3, .25, att=.8); c.done(-22.5)
# it stands: harp, the sweetest chord. s6 high five: TA-DAAA... cut in half by the crash
p, cl, cr = E['phew'], E['clap'], E['crash']; c = Cue(p, cl - .02, .28, 1.5, fade=.05); [c.n('harp', p + .08 + .045 * i, m, .9, .55) for i, m in enumerate((50, 57, 62, 66, 69, 74, 78))]; [c.n(i_, p + .1, m, cl - p - .1, .40, att=.1) for i_, m in (('vc_sus', 50), ('vla_sus', 57), ('vla_sus', 66), ('vln_sus', 74))]; c.done(-19)
c = Cue(cl - .17, cr + .012, .14, 1.0, fade=.012); [c.put(snare(80 + i, .5 + .1 * i), cl - .16 + .04 * i, .2) for i in range(4)]; chord(c, cl, (62, 66, 69, 74), .10, .95); chord(c, cl + .15, (62, 69, 74, 78, 81, 86), .6, 1.0); c.put(drum(38, 1.1), cl + .15, .45); [c.n('vln_trem', cl + .15, m, .5, .8, att=.01) for m in (81, 86, 90)]; c.done(-13.5)
# s7 frozen: no music at all. s8 panic: our little motif (D F E G#) as a gallop, and Mom's strokes come closer over it
a, bk = S_['s8'], E['bonk']; c = Cue(a, bk, .12, .9, fade=.010); t = a + .01; i = 0
while t < bk - .02: c.n('vln_pizz', t, M[i % 4] - (12 if i % 8 > 3 else 0), .1, .95); c.n('vln_trem', t, M[(i + 1) % 4], .05, .7, att=.004); (c.put(snare(90 + i, .55 if i % 2 else .3), t, .17), c.n('vc_sus', t, 38 + (i // 4) % 3, .06, .9, att=.004) if i % 2 == 0 else None); t += .0725; i += 1
c.done(-17)
for k, t in enumerate(E['flaps']): c = Cue(t - .01, min(t + .34, S_['s9'] if k == 3 else bk), .12, 1.0, fade=.03, comp=False); stroke(c, t, k, .78 + .07 * k, .17); c.done(-13 + .5 * (k == 3))
# s9 furniture. Mom's three strokes, a tiptoe between them
st = E['mom_steps']; c = Cue(S_['s9'], S_['s10a'], .14, 1.0, fade=.04)
for q in st: c.n('vln_pizz', q + .20, 74, .15, .55); c.n('vln_pizz', q + .28, 73, .15, .45)
c.done(-24)
for k, t in enumerate(st): c = Cue(t - .01, t + .36, .12, 1.0, fade=.04, comp=False); stroke(c, t, k, .85 + .05 * k, .19); c.done(-13)
# s10 ACT NORMAL: two seconds of the friendliest elevator music in the world
a, b = S_['s10a'], S_['s11']; c = Cue(a, b, .20, 1.2, fade=.012); bt = (b - a) / 8
mel = ((0, 78, .5), (1, 81, .45), (1.5, 83, .5), (2.5, 81, .45), (3, 86, .5), (4, 85, .45), (5, 81, .5), (5.5, 78, .45), (6.5, 76, .5), (7, 74, .45)); y, t0 = box([(a + .02 + q * bt, m, v + .25) for q, m, v in mel], 11, .5); c.put(y / np.abs(y).max(), t0, .42)
for i, (bs, ch) in enumerate(((50, (66, 69, 73)), (47, (66, 69, 74)), (52, (67, 71, 74)), (45, (67, 71, 73)))): t = a + 2 * i * bt; c.n('vln_pizz', t, bs, .3, .8); c.n('cb_sus', t, bs - 12, .22, .55, att=.02); [c.n('harp', t + bt, m, .35, .42) for m in ch]; c.put(snare(100 + i, .22), t + bt, .10); c.put(snare(110 + i, .12), t + 1.5 * bt, .08)
c.done(-17)
# s11 Mom's face: silence. Only behind her last word something low begins to crawl
a = L['04'][0] + 1.25; b = S_['s12']; c = Cue(a, b, .3, 2.0, fade=.02); [c.n('vc_trem', a, m, b - a, .5, att=.6) for m in (38, 39)]; c.n('vln_trem', a + .2, 80, b - a - .2, .3, att=.6); c.done(-22)
# s12 HIM! HIM! HIM!: three pointing fingers, three stabs. Then the big one changes sides, and the trumpet cries for Noob
for i, (t, ms) in enumerate(zip([E['point'] + .02 + .10 * i for i in range(3)], ((62, 65, 69), (63, 66, 70), (56, 62, 65, 68, 74)))): c = Cue(t - .01, t + (.095 if i < 2 else .42), .12, .9, fade=.03, comp=False); chord(c, t, ms, .08 if i < 2 else .26, 1.0); c.put(drum(120 + i, 1.2), t, .30); [c.n('vln_trem', t, m + 12, .08 if i < 2 else .25, .9, att=.004) for m in ms]; c.done(-15 + i)
a = E['point'] + .62; b = S_['s13']; c = Cue(a, b, .22, 1.3, fade=.04); fan(c, [(a + .02, 67, .20, .7, None), (a + .24, 66, b - a - .26, .75, (.08, .42, 3.0))], .8, 9); c.n('vln_pizz', a, 55, .3, .8); c.done(-19)
# s13 she breathes in, and the villain's chord comes back: the same chord as in the first frame
a, b = S_['s13'], E['mom_roar']; c = Cue(a, b, .2, 1.2, fade=.012); [c.n('vln_trem', a, m, b - a, .7, att=.18) for m in (74, 75, 80)]; c.n('vc_trem', a, 38, b - a, .7, att=.18); c.done(-20)
c = Cue(b - .005, END, .25, 1.6, ring=.05, fade=.02); braam(c, b, END - b + .05); [c.put(drum(130 + i), b + t, .30) for i, t in enumerate((.36, .54, .86))]; c.done(-14.5)

if __name__ == '__main__':
    OUT[:] = np.clip(OUT, -1, 1); sf.write(B + '/score.wav', OUT.astype(np.float32), SR, subtype='FLOAT'); print('score.wav', round(len(OUT) / SR, 3), 's')
