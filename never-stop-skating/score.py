# NEVER STOP SKATING — original arrangement on a free SoundFont (GeneralUser GS): public-domain "Jingle Bells" (1857) twisted into
# original arrangement on a free SoundFont: public-domain "We Wish You a Merry Christmas" (trad.) as a skaters' waltz, then minor and slowing.
import numpy as np, json, soundfile as sf, scipy.signal as ss, tinysoundfont
SR = 44100; TM = json.load(open('/home/claude/p14/build/timing.json')); LN = TM['lines']; END = TM['end']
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
WW = [(67, 1), (72, 1), (72, .5), (74, .5), (72, .5), (71, .5), (69, 1), (69, 1), (69, 1), (74, 1), (74, .5), (76, .5), (74, .5), (72, .5), (71, 1), (67, 1), (67, 1),
      (76, 1), (76, .5), (77, .5), (76, .5), (74, .5), (72, 1), (69, 1), (67, .5), (67, .5), (69, 1), (74, 1), (71, 1), (72, 3)]
def wminor(n): return n - 1 if n % 12 in (4, 9, 11) else n                       # C major -> C minor (E->Eb, A->Ab, B->Bb)
def waltz(t0, q, ch, v, mnr=False, octv=0, upto=None, rit=0.0, jit=0.0, rng=None, bass=True):
    t = t0; k = 0
    for n, d in WW * 2:
        if upto and t > upto: break
        nn = (wminor(n) if mnr else n) + octv; note(t + (rng.normal(0, jit) if rng is not None else 0), ch, nn, v, d * q * 1.4); qq = q * (1 + rit * k); t += d * qq; k += 1
    if bass:
        tb = t0 + q; root = [48, 48, 53, 55, 48, 53, 55, 48]; bb = 0
        while tb < (upto or t) and tb < t:
            r = root[bb % 8] - (1 if mnr and root[bb % 8] % 12 == 4 else 0); note(tb, CH['bass'], r - 12, v * 0.8, q * 0.9)
            third = r + (3 if mnr else 4); chord(tb + q, CH['str'], [r, third, r + 7], v * 0.45, q * 0.8); chord(tb + 2 * q, CH['str'], [r, third, r + 7], v * 0.45, q * 0.8)
            tb += 3 * q * (1 + rit * bb * 4); bb += 1
    return t
def crack(t, v=1.0):
    note(t, 9, 57, 110 * v, 1.2); note(t, CH['timp'], 31, 120 * v, 0.8); chord(t, CH['trem'], [88, 89, 94], 70 * v, 1.4)
rng = np.random.default_rng(5)
hit(0.0, 0.9); crack(0.05); chord(0.0, CH['trem'], [84, 85, 90], 60, 1.9); roll(0.9, 1.85, 29, 30, 100)
waltz(1.9, 0.4, CH['cel'], 85, False, 12, L(5) - 0.05, 0, 0.01, rng); waltz(1.9, 0.4, CH['glock'], 55, False, 12, L(5) - 0.05, 0, 0.0, None, False)
prog(L(3) - 0.2, CH['harp'], 0, 46); note(L(3), CH['harp'], 84, 90, 1)
crack(L(5) + 0.45, 1.1); chord(L(5) + 0.45, CH['bass'], [24, 31], 90, LE(6) - L(5))
waltz(L(6), 0.62, CH['box'], 72, True, 12, L(8) - 0.2, 0.004, 0.03, rng, False); chord(L(6), CH['trem'], [65, 66, 71], 50, L(8) - L(6))
chord(L(7), CH['choir'], [60, 63, 66], 80, LE(7) - L(7) + 0.8); note(L(7), CH['tub'], 48, 100, 2.5)
waltz(L(8), 0.4, CH['cel'], 70, False, 12, L(9) - 0.1, 0, 0.02, rng, False)
tb = L(9); k = 0
while tb < L(11) - 0.1: note(tb, CH['timp'], 29, 70 + min(50, k * 4), 0.2); note(tb, 9, 36, 60 + min(50, k * 4), 0.2); tb += 0.35; k += 1
hit(L(10), 1.1); chord(L(10), CH['choir'], [55, 58, 61, 64], 90, LE(10) - L(10) + 0.5)
roll(L(11), L(12) - 0.1, 41, 40, 100); note(L(12), CH['tub'], 41, 110, 2.0); note(L(12) + 0.55, CH['tub'], 40, 100, 2.0)
waltz(L(13), 0.55, CH['box'], 66, True, 12, END - 0.3, 0.018, 0.04, rng, False); chord(L(13), CH['str'], [48, 51, 55], 45, END - L(13))
for kk in range(14): bend(L(14) + kk * 0.2, CH['box'], -0.1 * kk)
chord(L(14) + 0.8, CH['brass'], [24, 31, 36], 70, END - L(14)); chord(L(14) + 0.8, CH['choir'], [48, 51, 54, 57], 75, END - L(14)); roll(L(14) + 1.0, L(15), 29, 30, 110)
hit(L(15) - 0.05, 0.9); chord(END - 1.4, CH['str'], [48, 51, 54, 57], 55, 1.6); note(END - 1.2, 9, 83, 60, 0.5)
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
sf.write('/home/claude/p14/build/score.wav', mix.astype(np.float32), SR); print('score ok', round(len(mix) / SR, 1), 's', len(EV), 'events')
