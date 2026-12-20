# THE LAST 3 WORDS — score. "Silent Night" (Gruber 1818, public domain), our own arrangement:
# a wind-up music box in E minor that slows and warps, sleigh-bell ticks like a clock, a low string drone that swells with each
# door, dead silence when Pip is gone, a choir + boom for "twenty-six doors", and the box winding back up for the giant reveal.
import numpy as np, soundfile as sf, scipy.signal as ss, tinysoundfont, json
SR = 44100; SF2 = '/home/claude/sf2/GeneralUser-GS.sf2'; rng = np.random.default_rng(3)
TM = json.load(open('/home/claude/p21/build/timing.json')); LN = TM['lines']; END = TM['end']; DUR = END + 1.5
CU = json.load(open('/home/claude/p21/build/cuts.json')); FB = CU['fb']; NM = CU['names']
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
# a lonely celesta + piano in the snow, a heartbeat + rising drone for the fire, DEAD SILENCE under "WAKE UP! FIRE!",
# then the full warm strings + choir for the morning queue, ending on an unresolved chord (the 3 words).
MEL = [(67, 1.5), (69, 0.5), (67, 1), (64, 3), (67, 1.5), (69, 0.5), (67, 1), (64, 3), (74, 2), (74, 1), (71, 3), (72, 2), (72, 1), (67, 3),
       (69, 2), (69, 1), (72, 1.5), (71, 0.5), (69, 1), (67, 1.5), (69, 0.5), (67, 1), (64, 3), (69, 2), (69, 1), (72, 1.5), (71, 0.5), (69, 1),
       (67, 1.5), (69, 0.5), (67, 1), (64, 3), (74, 2), (74, 1), (77, 1.5), (74, 0.5), (71, 1), (72, 3), (76, 3), (72, 1.5), (67, 0.5), (64, 1), (67, 1.5), (65, 0.5), (62, 1), (60, 6)]
CH = {0: (48, 55, 60, 64), 1: (43, 50, 55, 59), 2: (41, 48, 53, 57)}
def harm(n): return 1 if n in (74, 77, 71, 62, 65) else (2 if n in (69, 72) and False else 0)
def tune(E, t0, t1, B, vel, ch, up=0, pad=None, padvel=30):
    t = t0; i = 0
    while t < t1:
        n, d = MEL[i % len(MEL)]; note(E, t, ch, n + up, vel, d * B * 1.1)
        if pad is not None and (i % 3 == 0):
            for c in CH[harm(n)]: note(E, t, pad, c, padvel, 3 * B)
        t += d * B; i += 1
FIRE = ST('s08'); SCREAM = L(7) - 0.15; AFTER = ST('s16'); MORN = ST('s19')
E = []
tune(E, 0.05, FIRE - 0.2, 0.42, 70, 0, 12, pad=2, padvel=26)             # celesta + soft piano pad, the snowy street
tune(E, AFTER + 0.4, MORN - 0.3, 0.55, 50, 0, 0, pad=2, padvel=22)       # sad and slow after the scream
tune(E, MORN, END + 1.5, 0.4, 72, 3, 0, pad=4, padvel=55)                # morning: warm strings carry the tune, choir pad
for c in (48, 55, 64, 71, 74): note(E, END - 1.6, 6, c, 60, 3.2)          # last chord: Cmaj9, left open
box = render([e for e in E if e[2] in (0, 2)], DUR, {0: 8, 2: 0})
box2 = render([e for e in E if e[2] in (3, 4)], DUR, {3: 48, 4: 52})
choir = render([e for e in E if e[2] == 6], DUR, {6: 52})
T = np.arange(int(DUR * SR)) / SR
def lp(x, fc, o=4): b, a = ss.butter(o, fc / (SR / 2)); return ss.lfilter(b, a, x, axis=0)
def verb(x, secs, damp=4000, seed=1):
    r = np.random.default_rng(seed); n = int(secs * SR); tt = np.arange(n) / SR; ir = r.normal(0, 1, n) * np.exp(-tt * (6.9 / secs)); ir = lp(ir, damp, 1); ir /= np.sqrt((ir ** 2).sum())
    return np.stack([ss.fftconvolve(x[:, k], ir if k == 0 else np.roll(ir, 331))[:len(x)] for k in range(2)], 1)
def boom(t, g=1.0):
    n = int(2.6 * SR); tt = np.arange(n) / SR; f = 60 * np.exp(-tt * 1.8) + 30
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 1.6) + lp(rng.normal(0, 1, n), 300, 2) * np.exp(-tt * 9) * 0.6
    out = np.zeros(len(T)); i = int(t * SR); m = min(n, len(T) - i)
    if m > 0: out[i:i + m] = y[:m] * g
    return out
beat = np.zeros(len(T))
for tb in np.arange(FIRE, SCREAM - 0.2, 0.75 - 0.25 * 0):
    for dt_, gg in ((0, 1.0), (0.16, 0.7)):
        i = int((tb + dt_) * SR); n = int(0.18 * SR); tt = np.arange(n) / SR
        if i + n < len(T): beat[i:i + n] += np.sin(2 * np.pi * 52 * tt) * np.exp(-tt * 22) * gg * (0.5 + 0.5 * (tb - FIRE) / max(0.1, SCREAM - FIRE))
drone = np.sin(2 * np.pi * 55 * T) * 0.06 * np.clip((T - FIRE) / max(0.1, SCREAM - FIRE), 0, 1) * (T < SCREAM)
drone += np.sin(2 * np.pi * 82.4 * T) * 0.04 * np.clip((T - FIRE) / max(0.1, SCREAM - FIRE), 0, 1) ** 2 * (T < SCREAM)
hits = boom(0.33, 1.0) + boom(ST('s09') + 0.1, 0.8) + boom(ST('s13'), 1.0) + boom(ST('s14'), 0.8) + boom(ST('s15') + 0.25 * (ST('s16') - ST('s15')), 1.2)
mixL = box[:, 0] * 0.8 + box2[:, 0] * 0.75 + choir[:, 0] * 0.6 + hits * 0.9 + drone + beat * 0.6
mixR = box[:, 1] * 0.8 + box2[:, 1] * 0.75 + choir[:, 1] * 0.6 + hits * 0.9 + drone + beat * 0.6
mix = np.stack([mixL, mixR], 1); mix = mix * 0.65 + verb(mix, 3.2, 3500) * 0.45
m_ = (T > SCREAM) & (T < AFTER + 0.3); mix[m_] *= np.clip(1 - (T[m_] - SCREAM) / 0.08, 0.0, 1)[:, None] * 0 + 0.0                   # SILENCE under the scream
for h_ in (ST('s13'), ST('s14'), ST('s15') + 0.25 * (ST('s16') - ST('s15'))):
    i = int(h_ * SR); seg_ = boom(h_, 1.0)[i:i + int(2.0 * SR)]; mix[i:i + len(seg_)] += np.stack([seg_, seg_], 1) * 0.9
mix /= np.abs(mix).max() / 0.92
sf.write('/home/claude/p21/build/score.wav', mix.astype(np.float32), SR); print('score ok', round(len(mix) / SR, 1))
