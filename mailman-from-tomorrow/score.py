# THE MAILMAN FROM TOMORROW — original arrangement on a free SoundFont (GeneralUser GS): public-domain "Jingle Bells" (1857) twisted into
# original arrangement on a free SoundFont: public-domain "Greensleeves" (trad., 16th c.) as a ticking music-box loop that breaks at the end.
import numpy as np, json, soundfile as sf, scipy.signal as ss, tinysoundfont
SR = 44100; TM = json.load(open('/home/claude/p16/build/timing.json')); LN = TM['lines']; END = TM['end']
L = lambda i: LN[f'{i:02d}'][0]; LE = lambda i: LN[f'{i:02d}'][1]
EV = []
def note(t, ch, n, v, d): EV.append((t, 2, ch, int(n), int(max(1, min(127, v))))); EV.append((t + d, 1, ch, int(n), 0))
def chord(t, ch, ns, v, d): [note(t, ch, n, v, d) for n in ns]
def prog(t, ch, bank, pre, drums=False): EV.append((t, 0, ch, (bank, pre, drums), 0))
def bend(t, ch, semis): EV.append((t, 3, ch, semis, 0))
CH = dict(cel=0, box=1, str=2, choir=3, bass=4, tub=5, timp=6, trem=7, harp=8, drum=9, brass=10, glock=11)
for k, p in dict(cel=8, box=10, str=48, choir=52, bass=43, tub=14, timp=47, trem=44, harp=46, brass=61, glock=9).items(): prog(0, CH[k], 0, p)
prog(0, 9, 128, 0, True)
JB = [[(76, 1), (76, 1), (76, 2)], [(76, 1), (76, 1), (76, 2)], [(76, 1), (79, 1), (72, 1.5), (74, 0.5)], [(76, 4)],
      [(77, 1), (77, 1), (77, 1.5), (77, 0.5)], [(77, 1), (76, 1), (76, 1), (76, 0.5), (76, 0.5)], [(76, 1), (74, 1), (74, 1), (76, 1)], [(74, 2), (79, 2)]]
SN = [(67, 3), (69, 1), (67, 2), (64, 6), (67, 3), (69, 1), (67, 2), (64, 6), (74, 4), (74, 2), (71, 6), (72, 4), (72, 2), (67, 6),
      (69, 4), (69, 2), (72, 3), (71, 1), (69, 2), (67, 3), (69, 1), (67, 2), (64, 6)]
def minor(n): return n - 1 if n % 12 in (4, 9, 11) else n                     # E->Eb, A->Ab, B->Bb
def jingle(t0, bars, q, ch, v, mnr=True, octv=12, jit=0.0, rng=None):
    t = t0
    for b in range(bars):
        for n, d in JB[b % 8]:
            nn = (minor(n) if mnr else n) + octv; note(t + (rng.normal(0, jit) if rng is not None else 0), ch, nn, v, d * q * 1.5); t += d * q
    return t
def silent(t0, e, ch, v, upto=None, octv=12):
    t = t0
    for k, (n, d) in enumerate(SN):
        if upto and t > upto: break
        note(t, ch, n + octv, v, d * e * 1.3); t += d * e
    return t
def hit(t, big=1.0):
    chord(t, CH['brass'], [29, 36, 41, 44], 118 * big, 2.4); chord(t, CH['choir'], [53, 56, 59, 62], 95 * big, 2.2); chord(t, CH['bass'], [29, 36], 127, 2.6)
    note(t, 9, 49, 112 * big, 2.0); note(t, CH['timp'], 29, 127, 1.4)
def ring(t, big=1.0):
    chord(t, CH['tub'], [60, 61, 66], 120 * big, 3.0); note(t, CH['bass'], 24, 110, 2.0); note(t, CH['timp'], 29, 120, 1.0)
    for k in range(6): note(t + k * 0.05, 9, 83, 100 - k * 10, 0.2)
def roll(t0, t1, n=41, v0=40, v1=120):
    t = t0
    while t < t1: note(t, CH['timp'], n, v0 + (v1 - v0) * (t - t0) / max(0.01, t1 - t0), 0.1); t += 0.065
DH = [[(79, 1.5), (77, 0.5), (76, 1), (74, 1)], [(72, 1), (74, 1), (76, 1), (72, 1)], [(74, 0.5), (76, 0.5), (77, 0.5), (74, 0.5), (76, 1.5), (74, 0.5)], [(72, 1), (71, 1), (72, 2)]]
OT = [(62, 1), (67, 1.5), (67, 0.5), (67, 1), (69, 1), (71, 1.5), (71, 0.5), (71, 1.5), (71, 0.5), (69, 0.5), (71, 0.5), (72, 1.5), (66, 1), (69, 1), (67, 2)]
def deck(t0, bars, q, ch, v, mnr=True, octv=0, jit=0.0, rng=None):
    t = t0
    for b in range(bars):
        for n, d in DH[b % 4]:
            nn = (minor(n) if mnr else n) + octv; note(t + (rng.normal(0, jit) if rng is not None else 0), ch, nn, v, d * q * 1.5); t += d * q
    return t
def tanne(t0, q, ch, v, upto=None):
    t = t0
    for n, d in OT:
        if upto and t > upto: break
        note(t, ch, n + 12, v, d * q * 1.4); t += d * q
    return t
GS = [(69, 1), (72, 2), (74, 1), (76, 1.5), (77, .5), (76, 1), (74, 2), (71, 1), (67, 1.5), (69, .5), (71, 1), (72, 2), (69, 1), (69, 1.5), (68, .5), (69, 1), (71, 2), (68, 1), (64, 2),
      (69, 1), (72, 2), (74, 1), (76, 1.5), (77, .5), (76, 1), (74, 2), (71, 1), (67, 1.5), (69, .5), (71, 1), (72, 1.5), (71, .5), (69, 1), (68, 1.5), (66, .5), (68, 1), (69, 3)]
def green(t0, q, ch, v, octv=0, upto=None, rit=0.0, jit=0.0, rng=None, major=False, bass=True):
    t = t0; k = 0
    for n, d in GS:
        if upto and t > upto: break
        nn = n + octv + (1 if major and n % 12 == 0 else 0)
        note(t + (rng.normal(0, jit) if rng is not None else 0), ch, nn, v, d * q * 1.3); t += d * q * (1 + rit * k); k += 1
    if bass:
        tb = t0 + q; prog_ = [45, 43, 41, 40, 45, 43, 40, 45]; bb = 0
        while tb < (upto or t) and tb < t:
            r = prog_[bb % 8]; third = r + (4 if (major and r % 12 == 9) else 3 if r % 12 in (9, 4) else 4)
            note(tb, CH['bass'], r - 12, v * 0.75, 3 * q * 0.9); chord(tb, CH['str'], [r, third, r + 7], v * 0.4, 3 * q * 0.95); tb += 3 * q; bb += 1
    return t
def tick(t0, t1, q, v=60, accel=0.0):
    t = t0; k = 0
    while t < t1: note(t, 9, 76 if k % 2 else 77, v, 0.1); t += max(0.09, q * (1 - accel * k)); k += 1
rng = np.random.default_rng(9)
hit(0.0, 0.8); chord(0.0, CH['trem'], [81, 82, 87], 55, 1.9); note(0.38, 9, 75, 110, 0.2); note(0.38, CH['timp'], 33, 100, 0.6)
green(1.9, 0.36, CH['box'], 80, 12, L(4) - 0.2, 0, 0.012, rng); tick(1.9, L(4) - 0.2, 0.36, 45)
note(L(3) + 0.9, CH['tub'], 57, 95, 2.2); chord(L(3) + 0.9, CH['choir'], [57, 60, 64], 55, LE(3) - L(3))
chord(L(4), CH['bass'], [26, 33], 70, L(9) - L(4) - 0.3); chord(L(4), CH['trem'], [62, 63, 69], 40, L(8) - L(4))
roll(L(5) - 0.6, L(5), 33, 34, 90); hit(L(5), 0.7); chord(L(6), CH['str'], [57, 58, 64], 50, L(8) - L(6))
note(L(7) - 0.05, CH['choir'], 81, 60, 2.0); note(L(7) - 0.05, CH['cel'], 93, 50, 1.5)
green(L(9) + 0.1, 0.5, CH['cel'], 66, 12, L(10) - 0.2, 0.004, 0.03, rng, False, False)
chord(L(10) - 0.1, CH['brass'], [29, 36, 41], 80, LE(10) - L(10) + 0.6); note(L(10) - 0.1, CH['tub'], 41, 110, 2.5)
roll(L(11), L(12) + 0.2, 33, 34, 110); chord(L(11) + 0.3, CH['choir'], [57, 60, 63, 66], 70, L(13) - L(11)); tick(L(11), L(13) - 0.2, 0.3, 60, 0.03)
hit(L(12) + 0.1, 0.9)
green(L(13), 0.44, CH['str'], 72, 0, L(14) - 0.1, 0, 0.0, None, False, True)
green(L(14), 0.4, CH['box'], 78, 12, LE(14) + 0.4, 0, 0.0, None, True, False); chord(L(14), CH['harp'], [57, 61, 64, 69], 60, 1.8)
note(L(15) - 0.3, 9, 75, 90, 0.2); note(L(15) - 0.05, 9, 75, 90, 0.2); chord(L(15), CH['str'], [57, 60, 63, 66], 55, END - L(15)); hit(END - 0.45, 0.8)
s = tinysoundfont.Synth(samplerate=SR); sid = s.sfload('/home/claude/sf2/GeneralUser-GS.sf2')
for c in range(16): s.pitchbend_range(c, 2.0)
EV.sort(key=lambda e: (e[0], e[1])); out = []; cur = 0.0; NT = int((END + 1.5) * SR)
def gen(t):
    global cur
    n = int(t * SR) - int(cur * SR)
    if n > 0: out.append(np.frombuffer(s.generate(n), np.float32).copy())
    cur = t
for t, kind, ch, a, b in EV:
    if t > END + 1.4: continue
    gen(max(t, cur))
    if kind == 0: s.program_select(ch, sid, a[0], a[1], a[2])
    elif kind == 2: s.noteon(ch, a, b)
    elif kind == 1: s.noteoff(ch, a)
    elif kind == 3: s.pitchbend(ch, int(8192 + max(-1, min(1, a / 2.0)) * 8191))
gen(END + 1.5); A = np.concatenate(out).reshape(-1, 2)[:NT]
# wow & flutter on the whole bed (a warped old record), then a hall reverb
t = np.arange(len(A)) / SR; wow = 0.003 * np.sin(2 * np.pi * 0.6 * t) + 0.0015 * np.sin(2 * np.pi * 4.1 * t); idx = np.clip(np.arange(len(A)) + np.cumsum(wow) * 0 + wow * SR * 0.02, 0, len(A) - 1)
A = np.stack([np.interp(idx, np.arange(len(A)), A[:, c]) for c in range(2)], 1)
rn = np.random.default_rng(1); n = int(2.6 * SR); tt = np.arange(n) / SR; IR = rn.normal(0, 1, (n, 2)) * np.exp(-tt * 2.4)[:, None]
b_, a_ = ss.butter(1, 4800 / (SR / 2)); IR = ss.lfilter(b_, a_, IR, axis=0); IR /= np.abs(IR).sum(0) ** 0.5 * 4
wet = np.stack([ss.fftconvolve(A[:, c], IR[:, c])[:len(A)] for c in range(2)], 1)
mix = A * 0.85 + wet * 0.6; mix /= np.abs(mix).max() / 0.9
sf.write('/home/claude/p16/build/score.wav', mix.astype(np.float32), SR); print('score ok', round(len(mix) / SR, 1), 's', len(EV), 'events')
