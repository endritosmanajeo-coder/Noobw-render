# THE MOON HAS A FACE — score. "Twinkle Twinkle Little Star" melody (French folk tune "Ah! vous dirai-je, maman", 1761, public domain),
# our own arrangement: a music box lullaby in C MINOR, slowed and warping like an old tape, a choir pad that swells when the moon
# looks at you, a deep boom when its eyes snap open, a rising whine while people float, dead silence before the twist,
# then the lullaby back in major for the morning... slightly out of tune. Ends on the boom again (loop).
import numpy as np, soundfile as sf, scipy.signal as ss, tinysoundfont, json
SR = 44100; SF2 = '/home/claude/sf2/GeneralUser-GS.sf2'; rng = np.random.default_rng(11)
TM = json.load(open('/home/claude/p18/build/timing.json')); LN = TM['lines']; END = TM['end']; DUR = END + 1.5
CU = json.load(open('/home/claude/p18/build/cuts.json')); FB = CU['fb']; NM = CU['names']
def L(i): return LN[f'{i:02d}'][0]
def LE(i): return LN[f'{i:02d}'][1]
def ST(name): return FB[NM.index(name)] / 24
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
    gen(dur); A = np.concatenate(out).reshape(-1, 2); return np.pad(A, ((0, max(0, int(dur * SR) - len(A))), (0, 0)))[:int(dur * SR)]
def note(E, t, ch, n, v, d): E.append((t, 2, ch, int(n), int(v))); E.append((t + d, 1, ch, int(n), 0))
MAJ = [(72, 1), (72, 1), (79, 1), (79, 1), (81, 1), (81, 1), (79, 2), (77, 1), (77, 1), (76, 1), (76, 1), (74, 1), (74, 1), (72, 2),
       (79, 1), (79, 1), (77, 1), (77, 1), (76, 1), (76, 1), (74, 2), (79, 1), (79, 1), (77, 1), (77, 1), (76, 1), (76, 1), (74, 2)]
MIN = [(n - 1 if n % 12 in (4, 9) else n, d) for n, d in MAJ]            # E->Eb, A->Ab : the lullaby turns minor
CH_MIN = [(48, 55, 63), (44, 51, 60), (41, 48, 56), (43, 50, 55)]        # Cm  Ab  Fm  G
CH_MAJ = [(48, 55, 64), (41, 48, 57), (43, 50, 55), (48, 55, 64)]        # C   F   G   C
def lullaby(E, t0, t1, mel, chords, B, vel=70, ch=0):
    t = t0; i = 0; bar = 0.0
    while t < t1:
        n, d = mel[i % len(mel)]; note(E, t, ch, n, vel, d * B * 1.3); note(E, t, ch + 1, n - 12, int(vel * 0.45), d * B)
        if abs(bar % 4) < 1e-6:
            for c in chords[int(bar // 4) % len(chords)]: note(E, t, 2, c, 38, 4 * B * 1.02)
        t += d * B; bar += d; i += 1
TWIST = L(8) - 0.15; MORNING = ST('s08'); LOOP = ST('s09')
E = []
lullaby(E, 0.05, TWIST - 0.3, MIN, CH_MIN, 0.5, 66)                    # night: minor music box
lullaby(E, MORNING + 0.35, END + 1.0, MAJ, CH_MAJ, 0.46, 58, ch=3)     # morning: major, too sweet
for t_, n_ in ((ST('s01b'), 36), (ST('s04b'), 41), (ST('s05'), 36), (ST('s06'), 39)):
    for c in (n_ + 12, n_ + 19, n_ + 24): note(E, t_, 6, c, 46, 2.6)   # choir swells on the moon looks
box = render([e for e in E if e[2] in (0, 1, 2)], DUR, {0: 10, 1: 8, 2: 89})
box2 = render([e for e in E if e[2] in (3, 4)], DUR, {3: 10, 4: 8})
choir = render([e for e in E if e[2] == 6], DUR, {6: 52})
T = np.arange(int(DUR * SR)) / SR
def lp(x, fc, o=4): b, a = ss.butter(o, fc / (SR / 2)); return ss.lfilter(b, a, x, axis=0)
def verb(x, secs, damp=4000, seed=1):
    r = np.random.default_rng(seed); n = int(secs * SR); tt = np.arange(n) / SR; ir = r.normal(0, 1, n) * np.exp(-tt * (6.9 / secs)); ir = lp(ir, damp, 1); ir /= np.sqrt((ir ** 2).sum())
    return np.stack([ss.fftconvolve(x[:, k], ir if k == 0 else np.roll(ir, 331))[:len(x)] for k in range(2)], 1)
def warp(x, depth):                                                     # old-tape wow & flutter
    w = depth * np.sin(2 * np.pi * 0.37 * T) + 0.002 * np.sin(2 * np.pi * 5.9 * T); pos = np.cumsum(1 + w) - 1
    return np.stack([np.interp(np.clip(pos, 0, len(x) - 1), np.arange(len(x)), x[:, k]) for k in range(2)], 1)
box = warp(box, 0.006); box2 = warp(box2, 0.004) * np.interp(T, [0, MORNING, MORNING + 0.4, END + 2], [0, 0, 1, 1])[:, None]
box[T >= TWIST] *= 0; box[(T > TWIST - 0.6) & (T < TWIST)] *= np.linspace(1, 0, ((T > TWIST - 0.6) & (T < TWIST)).sum())[:, None]
# boom + sting when the eyes snap open (hook, and the loop at the end)
def boom(t, g=1.0):
    n = int(2.6 * SR); tt = np.arange(n) / SR; f = 62 * np.exp(-tt * 1.8) + 30
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 1.6) + lp(rng.normal(0, 1, n), 300, 2) * np.exp(-tt * 9) * 0.6
    out = np.zeros(len(T)); i = int(t * SR); m = min(n, len(T) - i)
    if m > 0: out[i:i + m] = y[:m] * g
    return out
hits = boom(0.33, 1.0) + boom(LOOP + 0.85 * (END - LOOP) - 0.02, 1.0) + boom(ST('s08') + 0.55 * (ST('s09') - ST('s08')), 0.8)
riser = np.zeros(len(T)); r0, r1 = ST('s05'), ST('s06'); m = (T >= r0) & (T < r1); k = (T[m] - r0) / (r1 - r0)
riser[m] = np.sin(2 * np.pi * np.cumsum(300 + 900 * k ** 2) / SR) * 0.18 * k ** 1.5
hum = lp(rng.normal(0, 1, len(T)), 140, 2) * 0.08 * (T < TWIST)
mixL = box[:, 0] * 0.7 + box2[:, 0] * 0.7 + choir[:, 0] * 0.55 + hits * 0.9 + riser + hum
mixR = box[:, 1] * 0.7 + box2[:, 1] * 0.7 + choir[:, 1] * 0.55 + hits * 0.9 + riser * 0.8 + np.roll(hum, 800)
mix = np.stack([mixL, mixR], 1); mix = mix * 0.65 + verb(mix, 3.2, 3500) * 0.5
mix /= np.abs(mix).max() / 0.92
sf.write('/home/claude/p18/build/score.wav', mix.astype(np.float32), SR); print('score ok', round(len(mix) / SR, 1))
