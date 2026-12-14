# THE WRAPPER — original orchestral Christmas score, rendered from a free SoundFont (GeneralUser GS, free for commercial use)
# celesta + harp + pizzicato + strings + horn + sleigh bells for the cozy theme; tremolo strings, choir, brass, timpani for the horror.
import numpy as np, json, soundfile as sf, scipy.signal as ss, tinysoundfont
SR = 44100; TM = json.load(open('/home/claude/p11/build/timing.json')); LN = TM['lines']; END = TM['end']
L = lambda i: LN[f'{i:02d}'][0]; LE = lambda i: LN[f'{i:02d}'][1]
EV = []
def note(t, ch, n, v, d): EV.append((t, 2, ch, int(n), int(v))); EV.append((t + d, 1, ch, int(n), 0))
def chord(t, ch, ns, v, d): [note(t, ch, n, v, d) for n in ns]
def prog(t, ch, bank, pre, drums=False): EV.append((t, 0, ch, (bank, pre, drums), 0))
def bend(t, ch, semis): EV.append((t, 3, ch, semis, 0))
CH = dict(cel=0, pizz=1, str=2, choir=3, bass=4, glock=5, timp=6, trem=7, horn=8, drum=9, harp=10, brass=11, box=12)
for k, p in dict(cel=8, pizz=45, str=48, choir=52, bass=43, glock=9, timp=47, trem=44, horn=60, harp=46, brass=61, box=10).items(): prog(0, CH[k], 0, p)
prog(0, 9, 128, 0, True)
Q = 0.5                                                              # quarter note (120 bpm)
MEL = [[(72, 1), (77, 1), (79, 1), (81, 1)], [(82, 1), (81, 1), (79, 2)], [(77, 1), (79, 1), (81, 1), (77, 1)], [(76, 2), (72, 2)],
       [(74, 1), (76, 1), (77, 1), (79, 1)], [(81, 1), (79, 1), (77, 1), (74, 1)], [(72, 1), (77, 1), (76, 1), (79, 1)], [(77, 4)]]
CHD = [[53, 57, 60, 65], [46, 58, 62, 65], [53, 57, 60, 65], [48, 55, 60, 64], [50, 57, 62, 65], [46, 58, 62, 65], [48, 55, 58, 64], [53, 57, 60, 65]]
def minorize(n): return n - 1 if n % 12 in (9, 2) else n                # A->Ab, D->Db : F minor colour
def theme(t0, bars=8, minor=False, full=True, vol=1.0, start=0, box=False, bells=True):
    t = t0
    for b in range(start, start + bars):
        mel = MEL[b % 8]; chd = CHD[b % 8]
        if minor: mel = [(minorize(n), d) for n, d in mel]; chd = [minorize(n) for n in chd]
        tt = t
        for n, d in mel:
            if box: note(tt, CH['box'], n + 12, 80 * vol, d * Q * 1.6)
            else: note(tt, CH['cel'], n + 12, 96 * vol, d * Q * 1.4)
            tt += d * Q
        if full:
            chord(t, CH['str'], chd[1:], 52 * vol, 4 * Q); note(t, CH['pizz'], chd[0] - 12 + 12 * (chd[0] < 50), 92 * vol, Q); note(t + 2 * Q, CH['pizz'], chd[0] - 5, 80 * vol, Q)
            if b % 2 == 0: chord(t, CH['horn'], [chd[1], chd[2]], 48 * vol, 4 * Q)
            for k in range(4): note(t + k * Q, CH['harp'], chd[k % 4] + 12, 58 * vol, Q * 2)
            if bells:
                for k in range(8): note(t + k * Q / 2, 9, 83, (70 if k % 2 == 0 else 46) * vol, 0.2)
        if b % 8 == 0 and full: note(t, CH['glock'], mel[0][0] + 12, 70 * vol, 1.0)
        t += 4 * Q
    return t
def hit(t, big=1.0):                                                 # orchestral "braam"
    chord(t, CH['brass'], [29, 36, 41, 44], 120 * big, 2.6); chord(t, CH['choir'], [53, 56, 59, 62], 100 * big, 2.4); chord(t, CH['bass'], [29, 36], 127, 2.8)
    note(t, 9, 49, 115 * big, 2.0); note(t, 9, 36, 127, 0.5); note(t, CH['timp'], 29, 127, 1.5)
def roll(t0, t1, n=41, v0=40, v1=120):
    k = 0; t = t0
    while t < t1: note(t, CH['timp'], n, v0 + (v1 - v0) * (t - t0) / max(0.01, t1 - t0), 0.1); t += 0.065; k += 1
def drone(t0, t1, ns=(29, 36), v=70): chord(t0, CH['bass'], ns, v, t1 - t0); chord(t0, CH['trem'], [n + 24 for n in ns] + [ns[0] + 25], v * 0.6, t1 - t0)
# ---------------- the cue sheet
hit(0.0, 0.9); note(0.0, 9, 57, 100, 1.0)                                         # cold-open sting
t = 0.5; [note(0.5 + k * Q, CH['cel'], n + 12, 70, Q * 1.6) for k, n in enumerate([72, 77, 79, 81, 82, 81, 79])]   # lonely celesta hook
chord(L(2) - 0.05, CH['choir'], [53, 56, 60], 70, LE(2) - L(2) + 0.8); chord(L(2), CH['str'], [41, 48, 56], 50, LE(2) - L(2) + 0.8)
te = theme(L(3) - 0.05, 5, full=True, vol=0.95)                                    # cozy Christmas theme
chord(L(6), CH['str'], [50, 53, 56, 62], 70, 2.0); note(L(6), CH['glock'], 80, 60, 1.0)  # the Millers' house goes dark: a sour chord
theme(L(7) - 0.05, 2, minor=True, full=True, vol=0.8, start=4, bells=False)        # ...and the theme turns minor
drone(L(8), L(11) - 0.1, (29, 36), 60); [note(L(8) + 0.3 + k * 1.2, CH['cel'], [84, 80, 79, 77, 76][k % 5], 60, 1.4) for k in range(int((L(11) - L(8)) / 1.2))]
theme(L(11), 2, full=True, vol=0.9, start=0)                                        # "the biggest one yet!" — ironic sparkle
note(L(13) + 0.2, CH['glock'], 89, 70, 1.5)                                         # just paper... silence
hit(L(14) + 0.35, 1.0); roll(L(14), L(14) + 0.35, 41, 50, 120)
chord(L(15), CH['trem'], [77, 78, 83], 80, LE(15) - L(15) + 0.6)
theme(L(16) - 0.1, 2, minor=True, full=False, vol=0.8, box=True)                   # morning: broken music box
chord(L(17), CH['str'], [53, 54, 59, 65], 62, 2.2); chord(L(17), CH['choir'], [65, 66], 50, 2.2)
drone(L(18), L(19), (29, 30), 70); roll(L(18) + 0.2, L(19), 29, 30, 120)
hit(L(19) + 0.05, 1.25)
chord(L(20), CH['trem'], [91, 92], 45, LE(20) - L(20) + 0.3); note(L(20), CH['bass'], 24, 60, LE(20) - L(20) + 0.3)
tt = L(21); k = 0
while tt < L(22) - 0.05: chord(tt, CH['trem'], [65 + k, 66 + k, 71 + k], 50 + k * 6, 0.3); tt += 0.25; k += 1
tt = L(22); k = 0                                                                     # the chase: ostinato
while tt < L(23) - 0.1:
    n = [53, 56, 60, 56, 53, 56, 61, 56][k % 8]; note(tt, CH['str'], n, 100, 0.12); note(tt, CH['str'], n - 12, 90, 0.12)
    if k % 2 == 0: note(tt, CH['timp'], 29 if k % 4 == 0 else 36, 110, 0.15)
    if k % 8 == 0: chord(tt, CH['brass'], [41, 44, 48], 105, 0.35); note(tt, 9, 49, 80, 0.8)
    tt += 0.125; k += 1
drone(L(23), L(25), (29, 35), 65); theme(L(23) + 0.2, 1, minor=True, full=False, vol=0.7, box=True)
roll(L(25), LE(25) + 0.05, 29, 30, 125); hit(LE(25) + 0.08, 1.3)
t26 = L(26) - 0.2; pb = 0                                                           # "Merry Christmas": the theme, sinking out of tune
for k, (n, d) in enumerate(MEL[0] + MEL[1]): note(t26 + k * Q * 0.9, CH['cel'], n + 12, 85, d * Q * 1.4); note(t26 + k * Q * 0.9, 9, 83, 50, 0.2)
for k in range(12): bend(t26 + 0.6 + k * 0.12, CH['cel'], -0.12 * k)
chord(END - 0.7, CH['str'], [53, 56, 59, 62], 60, 1.6); note(END - 0.7, CH['glock'], 89, 60, 1.6)
# ---------------- render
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
    elif kind == 2: s.noteon(ch, a, max(1, min(127, b)))
    elif kind == 1: s.noteoff(ch, a)
    elif kind == 3: s.pitchbend(ch, int(8192 + max(-1, min(1, a / 2.0)) * 8191))
gen(END + 1.5); A = np.concatenate(out).reshape(-1, 2)[:NT]
# hall reverb (synthetic stereo IR)
rng = np.random.default_rng(1); n = int(2.4 * SR); tt = np.arange(n) / SR; IR = rng.normal(0, 1, (n, 2)) * np.exp(-tt * 2.6)[:, None]
b_, a_ = ss.butter(1, 5000 / (SR / 2)); IR = ss.lfilter(b_, a_, IR, axis=0); IR[0] += 0; IR /= np.abs(IR).sum(0) ** 0.5 * 4
wet = np.stack([ss.fftconvolve(A[:, c], IR[:, c])[:len(A)] for c in range(2)], 1)
mix = A * 0.85 + wet * 0.55; mix /= np.abs(mix).max() / 0.9
sf.write('/home/claude/p11/build/score.wav', mix.astype(np.float32), SR); print('score ok', round(len(mix) / SR, 1), 's', len(EV), 'events')
