# Carol of the Bells (Leontovych "Shchedryk", 1916 — public domain melody), our own dreamcore / backrooms arrangement:
# a music box playing from another room through the wall (muffled, warped tape), fluorescent hum, a whistle that
# calls into the fog, the fog whistling back closer each time... then silence, and the last note right next to you.
import numpy as np, soundfile as sf, scipy.signal as ss, tinysoundfont
import json
SR = 44100; SF2 = '/home/claude/sf2/GeneralUser-GS.sf2'; rng = np.random.default_rng(7)
TM = json.load(open('/home/claude/p17/build/timing.json')); LN = TM['lines']; END = TM['end']; DUR = END + 1.5
def L(i): return LN[f'{i:02d}'][0]
def LE(i): return LN[f'{i:02d}'][1]
WD = {w.strip('.,!?').lower(): (a, b) for w, a, b, who in TM['words']}
def render(ev, dur, progs):
    s = tinysoundfont.Synth(samplerate=SR); sid = s.sfload(SF2)
    for c in range(16): s.pitchbend_range(c, 2.0)
    for ch, pr in progs.items(): s.program_select(ch, sid, 0, pr, False)
    ev = sorted(ev, key=lambda e: (e[0], e[1])); out = []; cur = [0.0]
    def gen(t):
        n = int(t * SR) - int(cur[0] * SR)
        if n > 0: out.append(np.frombuffer(s.generate(n), np.float32).copy())
        cur[0] = t
    for t, kind, ch, a, b in ev:
        gen(max(t, cur[0]))
        if kind == 2: s.noteon(ch, a, b)
        elif kind == 1: s.noteoff(ch, a)
        elif kind == 3: s.pitchbend(ch, int(8192 + max(-1, min(1, a / 2.0)) * 8191))
    gen(dur); A = np.concatenate(out).reshape(-1, 2); return np.pad(A, ((0, max(0, int(dur * SR) - len(A))), (0, 0)))[:int(dur * SR)]
def note(E, t, ch, n, v, d): E.append((t, 2, ch, int(n), int(v))); E.append((t + d, 1, ch, int(n), 0))
def whistle(E, t, ch, n, v, d, detune=0.0):
    """a human whistle: scoop up into the note, then vibrato"""
    note(E, t, ch, n, v, d); k = 0.0
    while k < d:
        sc = -0.7 * max(0, 1 - k / 0.09); vib = 0.13 * np.sin(2 * np.pi * 5.3 * k) * min(1, k / 0.25)
        E.append((t + k, 3, ch, sc + vib + detune, 0)); k += 0.02

MOTIF = [(70, 1), (69, .5), (70, .5), (67, 1)]; UPPER = [(74, 1), (72, .5), (74, .5), (70, 1)]
SONG = MOTIF + MOTIF + UPPER + [(70, 1), (69, .5), (70, .5), (67, 1)]
def phrase(E, t, ch, cnt, B, v, det=0.0):
    for n, d in SONG[:cnt]: whistle(E, t, ch, n + 12, v, d * B * 0.95, det); t += d * B
    return t
# bed: muffled music box Carol from somewhere (as in the demo), stops dead before the last note
EB = []; t = 0.2; bars = 0; bass = [43, 43, 41, 41, 39, 39, 38, 38]; B0 = 0.56; STOP = LE(7) + 0.2
while t < STOP:
    seq = UPPER if (bars // 4) % 2 == 1 else MOTIF
    for n, d in seq: note(EB, t, 0, n + 12, 62, d * B0 * 1.2); note(EB, t, 1, n, 40, d * B0 * 1.1); t += d * B0
    note(EB, t - 3 * B0, 2, bass[bars % 8] - 12, 50, 3 * B0 * 1.05); note(EB, t - 3 * B0, 3, bass[bars % 8] + 7, 30, 3 * B0); bars += 1
note(EB, L(2), 4, 31, 70, 3.5); note(EB, L(5) + 0.5, 4, 29, 70, 3.5)        # foghorns
bed = render(EB, DUR, {0: 10, 1: 8, 2: 48, 3: 91, 4: 58}).mean(1)
EN, EF = [], []
phrase(EF, 0.35, 5, 4, 0.42, 100, -0.2)                                       # hook: the fog whistles...
phrase(EN, 2.45, 4, 4, 0.42, 92)                                              # ...and someone inside whistles back
t4 = WD.get('notes', (L(4) + 1.0, 0))[1] + 0.1; phrase(EN, t4, 4, 3, 0.45, 95)  # Noob: three notes
tb = WD.get('back', (L(4) + 2.6, L(4) + 2.9))[1] + 0.15; phrase(EF, tb, 5, 3, 0.45, 100, -0.2)
phrase(EF, L(5) + 0.2, 5, 4, 0.42, 100, -0.15); phrase(EF, L(5) + 2.2, 5, 6, 0.38, 104, -0.1)
phrase(EF, L(7) - 0.2, 5, len(SONG) - 1, 0.33, 112, 0.0)                     # the whole song... except the last note
room_t = WD.get('room', (L(8) + 1.0, L(8) + 1.3))[1] + 0.35; whistle(EN, room_t, 4, SONG[-1][0] + 12, 108, 1.2)
near = render(EN, DUR, {4: 78}).mean(1); far = render(EF, DUR, {5: 78}).mean(1)
T = np.arange(int(DUR * SR)) / SR
def lp(x, fc, o=4): b, a = ss.butter(o, fc / (SR / 2)); return ss.lfilter(b, a, x)
def verb(x, secs, damp=4000, seed=1):
    r = np.random.default_rng(seed); n = int(secs * SR); tt = np.arange(n) / SR; ir = r.normal(0, 1, n) * np.exp(-tt * (6.9 / secs)); ir = lp(ir, damp, 1); ir /= np.sqrt((ir ** 2).sum())
    return ss.fftconvolve(x, ir)[:len(x)]
wow = (0.004 + 0.012 * np.clip((T - L(5)) / 12, 0, 1)) * np.sin(2 * np.pi * 0.45 * T) + 0.0018 * np.sin(2 * np.pi * 6.3 * T)
rate = 0.97 + wow; st = (T > STOP - 0.8) & (T < STOP); rate[st] *= np.clip(1 - (T[st] - (STOP - 0.8)) / 0.8, 0.02, 1); rate[T >= STOP] = 0
pos = np.cumsum(rate); bedw = np.interp(np.clip(pos, 0, len(bed) - 1), np.arange(len(bed)), bed); bedw[T >= STOP] = 0
bedw = np.tanh(lp(bedw, 1500) * 2.2) * 0.5; bedw = bedw * 0.5 + verb(bedw, 4.5, 2500) * 0.85
dist = np.interp(T, [0, 3, L(4), L(5), L(6), L(7), END], [0.9, 0.9, 1.0, 0.75, 0.5, 0.15, 0.1])
farD = lp(far, 1700) * dist + far * (1 - dist); farW = verb(farD, 5.5, 3000, 5); farmix = farD * (0.2 + 0.6 * (1 - dist)) + farW * (0.55 + 0.3 * dist)
nearm = near * 0.8 + verb(near, 1.2, 6000, 3) * 0.35
sub = np.sin(2 * np.pi * 49 * T) * 0.07 * np.clip((T - L(5)) / 8, 0, 1) * (T < STOP)
L_ = bedw * 0.8 + farmix * 0.8 + nearm * 0.9 + sub; R_ = bedw * 0.8 + farmix * 1.1 + nearm * 0.55 + sub
li = int(room_t * SR); L_[li:] += near[li:] * 0.6; R_[li:] -= near[li:] * 0.5
mix = np.stack([L_, R_], 1); mix /= np.abs(mix).max() / 0.92
sf.write('/home/claude/p17/build/score.wav', mix.astype(np.float32), SR); print('score ok', round(len(mix) / SR, 1), 'last note at', round(room_t, 2))
