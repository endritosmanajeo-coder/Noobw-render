# SLEIGH BELLS — original arrangement on a free SoundFont (GeneralUser GS): public-domain "Jingle Bells" (1857) twisted into
# a slow minor music-box, tubular-bell hits on every "Ring", and public-domain "Silent Night" (1818) for the sacrifice.
import numpy as np, json, soundfile as sf, scipy.signal as ss, tinysoundfont
SR = 44100; st = [0.3, 4.3, 8.0, 10.2, 12.4, 15.8, 18.4, 20.6, 22.6, 24.4, 27.6, 29.9, 32.4, 35.0, 39.6, 44.0]; du = [3.8, 3.4, 1.9, 1.9, 3.0, 2.2, 1.8, 1.6, 1.5, 2.9, 2.0, 2.2, 2.4, 4.0, 4.0, 2.8]
LN = {f'{i+1:02d}': [st[i], st[i] + du[i], 'x'] for i in range(16)}; END = 48.5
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
rng = np.random.default_rng(3)
hit(0.0, 0.85); chord(0.0, CH['trem'], [84, 85, 90], 60, 2.0)
jingle(0.6, 4, 0.62, CH['box'], 70, True, 12, 0.02, rng); chord(0.6, CH['str'], [41, 48, 56], 40, L(3) - 0.7)       # the slow minor music box
jingle(L(3) - 0.05, 2, 0.26, CH['cel'], 100, False, 12); [note(L(3) + k * 0.13, 9, 83, 90 - k * 4, 0.15) for k in range(14)]   # Leo: "It's Santa!" — bright for 2 s
chord(L(3), CH['harp'], [65, 69, 72, 77], 70, 1.5)
hit(L(5) + 0.15, 1.1); roll(L(4) + 0.2, L(5) + 0.15, 41, 30, 110)                                                 # it looked back
chord(L(6), CH['trem'], [53, 54, 59], 70, L(10) - L(6)); chord(L(6), CH['bass'], [29, 30], 80, L(10) - L(6))
tb = L(6) + 0.3; k = 0
while tb < L(10) - 0.2: note(tb, CH['timp'], 29, 70 + k * 3, 0.2); tb += 0.75 - 0.03 * k; k += 1                # heartbeat that speeds up
ring(L(7) + 0.05, 0.9); ring(L(8) + 0.05, 1.15)                                                                   # "Ring." "Ring."
chord(L(9), CH['trem'], [91, 92], 45, L(13) - L(9)); note(L(9), CH['bass'], 24, 60, L(13) - L(9))                # hiding: almost silence
jingle(L(10) + 0.2, 3, 0.9, CH['box'], 40, True, 24, 0.03, rng)
roll(L(12) + 0.3, L(13), 29, 30, 115); hit(L(13) + 0.05 + 1.4, 1.0)
t_sn = L(13) + 2.0; silent(t_sn, 0.34, CH['cel'], 82, END - 0.6); chord(t_sn, CH['str'], [48, 55, 60, 64], 55, 4.0); chord(t_sn + 4.0, CH['str'], [43, 55, 59, 62], 55, 4.0)
chord(t_sn + 8.0, CH['str'], [48, 55, 60, 64], 55, 4.0); chord(t_sn, CH['choir'], [60, 64, 67], 45, END - t_sn); [note(t_sn + k * 2.04, CH['harp'], [48, 55, 52, 55][k % 4] + 12, 60, 1.6) for k in range(int((END - t_sn) / 2.04))]
note(END - 1.2, 9, 83, 70, 0.5); note(END - 0.95, 9, 83, 50, 0.5); chord(END - 1.2, CH['glock'], [84, 88, 91, 94], 50, 1.6)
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
sf.write('/home/claude/p12/out/NoobW_SleighBells_music_preview.mp3.wav', mix.astype(np.float32), SR); print('score ok', round(len(mix) / SR, 1), 's', len(EV), 'events')
