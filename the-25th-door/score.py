# THE 25TH DOOR — score. "God Rest Ye Merry Gentlemen" (traditional English carol, public domain), our own arrangement:
# a wind-up music box in E minor that slows and warps, sleigh-bell ticks like a clock, a low string drone that swells with each
# door, dead silence when Pip is gone, a choir + boom for "twenty-six doors", and the box winding back up for the giant reveal.
import numpy as np, soundfile as sf, scipy.signal as ss, tinysoundfont, json
SR = 44100; SF2 = '/home/claude/sf2/GeneralUser-GS.sf2'; rng = np.random.default_rng(25)
TM = json.load(open('/home/claude/p19/build/timing.json')); LN = TM['lines']; END = TM['end']; DUR = END + 1.5
CU = json.load(open('/home/claude/p19/build/cuts.json')); FB = CU['fb']; NM = CU['names']
def L(i): return LN[f'{i:02d}'][0]
def LE(i): return LN[f'{i:02d}'][1]
def ST(name): return FB[NM.index(name)] / 24
def render(ev, dur, progs):
    s = tinysoundfont.Synth(samplerate=SR); sid = s.sfload(SF2)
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
    gen(dur); A = np.concatenate(out).reshape(-1, 2); return np.pad(A, ((0, max(0, int(dur * SR) - len(A))), (0, 0)))[:int(dur * SR)]
def note(E, t, ch, n, v, d): E.append((t, 2, ch, int(n), int(v))); E.append((t + d, 1, ch, int(n), 0))
# God Rest Ye Merry Gentlemen (E minor), melody one octave up for the music box
P1 = [(64, 1), (64, 1), (71, 1), (71, 1), (69, 1), (67, 1), (66, 1), (64, 1), (62, 1), (64, 1), (66, 1), (67, 1), (69, 1), (71, 3)]
P2 = [(71, 1), (72, 1), (69, 1), (71, 1), (72, 1), (74, 1), (76, 1), (71, 1), (69, 1), (67, 1), (64, 1), (66, 1), (67, 1), (69, 1), (67, 1), (66, 1), (64, 3)]
REF = [(67, 1), (69, 1), (71, 2), (72, 1), (71, 1), (71, 1), (69, 1), (67, 1), (66, 1), (64, 2), (67, 1), (66, 1), (64, 3)]
MEL = P1 + P1 + P2 + REF
CH = [(40, 47, 52), (36, 43, 48), (38, 45, 50), (35, 42, 47)]           # Em  C  D  B
def tune(E, t0, t1, B, vel=64, ch=0, up=12):
    t = t0; i = 0; beat = 0
    while t < t1:
        n, d = MEL[i % len(MEL)]; note(E, t, ch, n + up, vel, d * B * 1.25); note(E, t, ch + 1, n + up - 12, int(vel * 0.4), d * B)
        if beat % 4 == 0:
            for c in CH[(beat // 4) % 4]: note(E, t, 2, c, 34, 4 * B)
        t += d * B; beat += d; i += 1
GONE = L(7) + 1.0; INSIDE = ST('s08'); GIANT = ST('s10')
E = []
tune(E, 0.05, GONE, 0.42, 62)                                            # the music box, night
tune(E, GIANT + 0.2, END + 1.2, 0.36, 66, ch=3)                          # it winds back up for the giant reveal
for t_, n_ in ((ST('s01'), 40), (ST('s05a'), 40), (INSIDE, 35), (ST('s09'), 38)):
    for c in (n_ + 12, n_ + 19, n_ + 24): note(E, t_, 6, c, 52, 2.6)  # choir swells
box = render([e for e in E if e[2] in (0, 1, 2)], DUR, {0: 10, 1: 8, 2: 49})
box2 = render([e for e in E if e[2] in (3, 4)], DUR, {3: 10, 4: 8})
choir = render([e for e in E if e[2] == 6], DUR, {6: 52})
T = np.arange(int(DUR * SR)) / SR
def lp(x, fc, o=4): b, a = ss.butter(o, fc / (SR / 2)); return ss.lfilter(b, a, x, axis=0)
def verb(x, secs, damp=4000, seed=1):
    r = np.random.default_rng(seed); n = int(secs * SR); tt = np.arange(n) / SR; ir = r.normal(0, 1, n) * np.exp(-tt * (6.9 / secs)); ir = lp(ir, damp, 1); ir /= np.sqrt((ir ** 2).sum())
    return np.stack([ss.fftconvolve(x[:, k], ir if k == 0 else np.roll(ir, 331))[:len(x)] for k in range(2)], 1)
def warp(x, depth, slow=None):
    w = depth * np.sin(2 * np.pi * 0.41 * T) + 0.002 * np.sin(2 * np.pi * 6.1 * T); rate = 1 + w
    if slow is not None: m = (T > slow - 1.2) & (T < slow); rate[m] *= np.linspace(1, 0.35, m.sum()); rate[T >= slow] = 0.35
    pos = np.cumsum(rate) - 1; return np.stack([np.interp(np.clip(pos, 0, len(x) - 1), np.arange(len(x)), x[:, k]) for k in range(2)], 1)
box = warp(box, 0.006, slow=GONE); box[T >= GONE] = 0                  # the music box winds DOWN as Pip disappears
box2 = warp(box2, 0.004)
def boom(t, g=1.0):
    n = int(2.6 * SR); tt = np.arange(n) / SR; f = 60 * np.exp(-tt * 1.8) + 30
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 1.6) + lp(rng.normal(0, 1, n), 300, 2) * np.exp(-tt * 9) * 0.6
    out = np.zeros(len(T)); i = int(t * SR); m = min(n, len(T) - i)
    if m > 0: out[i:i + m] = y[:m] * g
    return out
hits = boom(0.33, 1.0) + boom(INSIDE + 0.05, 0.9) + boom(ST('s10') + 0.86 * (END - ST('s10')), 1.0)
drone = np.sin(2 * np.pi * 41.2 * T) * 0.05 * np.clip((T - ST('s05a')) / 6, 0, 1) * (T < GONE + 0.2)
mixL = box[:, 0] * 0.7 + box2[:, 0] * 0.7 + choir[:, 0] * 0.55 + hits * 0.9 + drone
mixR = box[:, 1] * 0.7 + box2[:, 1] * 0.7 + choir[:, 1] * 0.55 + hits * 0.9 + drone
mix = np.stack([mixL, mixR], 1); mix = mix * 0.65 + verb(mix, 3.0, 3500) * 0.45; mix /= np.abs(mix).max() / 0.92
sf.write('/home/claude/p19/build/score.wav', mix.astype(np.float32), SR); print('score ok', round(len(mix) / SR, 1))
