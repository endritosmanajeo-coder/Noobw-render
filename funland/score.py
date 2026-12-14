# FUNLAND original score (numpy synth): a steam-calliope carnival waltz, and its broken music-box twin.
# build/waltz.wav  = happy waltz (C major, 160 bpm, 3/4), two loops of 16 bars
# build/creepy.wav = the same tune in C minor on a detuned music box, 112 bpm, over a tritone drone + heartbeat + braams
import numpy as np, json, soundfile as sf, scipy.signal as ss
SR = 44100; d = json.load(open('/home/claude/p10/build/timing.json')); LN = d['lines']; END = d['end']
L = lambda i: LN[f'{i:02d}'][0]
hz = lambda m: 440.0 * 2 ** ((m - 69) / 12)
def lp(x, fc): b, a = ss.butter(2, min(0.99, fc / (SR / 2))); return ss.lfilter(b, a, x)
def hp(x, fc): b, a = ss.butter(2, min(0.99, fc / (SR / 2)), 'high'); return ss.lfilter(b, a, x)
def env(n, a=0.01, r=0.06):
    e = np.ones(n); na = max(1, int(a * SR)); nr = max(1, int(r * SR)); e[:na] = np.linspace(0, 1, na); e[-nr:] *= np.linspace(1, 0, nr); return e
def calliope(m, dur, vib=0.004):
    n = int(dur * SR); t = np.arange(n) / SR; f = hz(m) * (1 + vib * np.sin(2 * np.pi * 5.6 * t)); ph = 2 * np.pi * np.cumsum(f) / SR
    x = sum(g * np.sin(k * ph) for k, g in ((1, 1.0), (2, 0.55), (3, 0.32), (4, 0.2), (5, 0.1)))
    x += 0.5 * np.sin(ph * 1.004) + 0.22 * np.sin(2 * ph * 1.002)          # the slightly-out-of-tune second pipe
    return x * env(n, 0.012, 0.07) * (0.92 + 0.08 * np.sin(2 * np.pi * 7 * t))
def tuba(m, dur):
    n = int(dur * SR); t = np.arange(n) / SR; ph = 2 * np.pi * hz(m) * t
    x = np.sin(ph) + 0.45 * np.sin(2 * ph) + 0.2 * np.sin(3 * ph) + 0.08 * np.sin(4 * ph); return x * np.minimum(1, t / 0.018) * np.exp(-t * 3.2)
def stab(ms, dur):
    n = int(dur * SR); t = np.arange(n) / SR; x = sum(np.sin(2 * np.pi * hz(m) * t) + 0.4 * np.sin(4 * np.pi * hz(m) * t) for m in ms)
    return x / len(ms) * np.minimum(1, t / 0.008) * np.exp(-t * 11)
def bell(m, dur, inh=1.0):
    n = int(dur * SR); t = np.arange(n) / SR; f = hz(m)
    return sum(g * np.sin(2 * np.pi * f * r * inh ** k * t) * np.exp(-t * dcy) for k, (r, g, dcy) in enumerate(((1, 1, 2.2), (2.76, 0.45, 4), (5.4, 0.25, 7), (8.9, 0.1, 10))))
def tick(dur=0.05):
    n = int(dur * SR); return hp(np.random.default_rng(int(dur * 1e6)).normal(0, 1, n), 5000) * np.exp(-np.arange(n) / SR * 70)
CH = {'C': [48, 64, 67, 72], 'G7': [43, 62, 65, 71], 'C7': [48, 64, 67, 70], 'F': [41, 65, 69, 72], 'C/G': [43, 64, 67, 72],
      'Cm': [48, 63, 67, 72], 'G7b': [43, 62, 65, 71], 'Cm7': [48, 63, 67, 70], 'Fm': [41, 65, 68, 72], 'Cm/G': [43, 63, 67, 72]}
PROG = ['C', 'C', 'G7', 'G7', 'G7', 'G7', 'C', 'C', 'C', 'C7', 'F', 'F', 'C/G', 'G7', 'C', 'C']
MEL = [[67, 72, 76], [79, None, 76], [77, 76, 74], [71, None, 67], [69, 71, 74], [77, None, 74], [76, 75, 76], [72, None, None],
       [67, 72, 76], [82, None, 79], [81, 77, 72], [74, None, 77], [76, 79, 76], [74, None, 71], [72, 67, 64], [72, None, None]]
def mix_in(buf, x, t):
    i = int(t * SR); m = min(len(x), len(buf) - i)
    if m > 0 and i >= 0: buf[i:i + m] += x[:m]
def waltz(bpm, minor=False, box=False, loops=2, rng=None):
    beat = 60 / bpm; bar = 3 * beat; tot = 16 * bar * loops + 2.0; out = np.zeros(int(tot * SR)); mel_out = np.zeros_like(out)
    for L_ in range(loops):
        for b in range(16):
            t0 = (L_ * 16 + b) * bar; c = PROG[b]
            if minor: c = {'C': 'Cm', 'C7': 'Cm7', 'F': 'Fm', 'C/G': 'Cm/G'}.get(c, c)
            ch = CH[c]
            if not box:
                mix_in(out, tuba(ch[0] - 12 * (b % 2 == 1) + 12, bar * 0.9) * 0.55, t0)
                for k in (1, 2): mix_in(out, stab(ch[1:], beat * 0.8) * 0.32, t0 + k * beat); mix_in(out, tick() * 0.05, t0 + k * beat)
            else:
                mix_in(out, bell(ch[0], bar * 1.2, 1.003) * 0.18, t0)
            notes = MEL[b]
            for k, m in enumerate(notes):
                if m is None: continue
                ln = 1
                while k + ln < 3 and notes[k + ln] is None: ln += 1
                if minor and m % 12 in (4, 9): m -= 1                        # E->Eb, A->Ab (C minor colour)
                if box:
                    dt = rng.normal(0, 0.012) if rng is not None else 0
                    mix_in(mel_out, bell(m + 12, beat * ln + 1.0, 1.0 + rng.uniform(0, 0.006)) * 0.5 * 2 ** (rng.normal(0, 0.01)), t0 + k * beat + dt)
                else:
                    mix_in(mel_out, calliope(m, beat * ln * 0.96) * 0.38, t0 + k * beat)
                    if k == 0: mix_in(mel_out, bell(m + 12, 1.2) * 0.09, t0)
    return out + mel_out
# ---- happy waltz
W1 = waltz(160); W1 = lp(W1, 7000); W1 /= np.abs(W1).max() / 0.85
sf.write('/home/claude/p10/build/waltz.wav', W1.astype(np.float32), SR)
# ---- creepy: music box in minor with wow/flutter, tritone drone, heartbeat, braams
rng = np.random.default_rng(13); t0c = L(15) - 0.2; n = int((END + 1.2 - t0c) * SR); t = np.arange(n) / SR
box = waltz(112, minor=True, box=True, loops=2, rng=rng)[:n]; box = np.pad(box, (0, max(0, n - len(box))))
wow = 0.012 * np.sin(2 * np.pi * 0.55 * t) + 0.004 * np.sin(2 * np.pi * 3.1 * t) - 0.02 * np.clip(t / (END - t0c), 0, 1)   # pitch sags as it goes
idx = np.clip(np.cumsum(1 + wow), 0, n - 1); box = np.interp(idx, np.arange(n), box) * 0.6
def saw(f, tt): return 2 * ((tt * f) % 1.0) - 1
drone = lp(saw(32.7, t) + saw(46.25, t) * 0.8 + saw(32.9, t) * 0.7, 300) * (0.25 + 0.75 * np.clip(t / (END - t0c), 0, 1)) * 0.16
pulse = np.zeros(n); tb = 2.0
while tb < END - t0c - 0.6:
    i = int(tb * SR); m = min(9000, n - i); tt = np.arange(m) / SR; prog = tb / (END - t0c)
    pulse[i:i + m] += np.sin(2 * np.pi * (46 + 60 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 9) * (0.35 + 0.35 * prog); tb += 0.95 - 0.5 * prog
out = box + drone + pulse
def braam(at, g=1.0):
    i = int((at - t0c) * SR); m = min(int(3.0 * SR), n - i)
    if i < 0 or m <= 0: return
    tt = np.arange(m) / SR; x = sum(saw(f, tt) for f in (32.7, 65.4, 98.0, 46.25)) + np.sign(np.sin(2 * np.pi * 16.35 * tt)) * 0.6
    x = np.tanh(x * 1.5); e = np.minimum(1, tt / 0.03) * np.exp(-tt * 1.0)
    sg = np.concatenate([lp(x[k:k + 4410], 240 + 1300 * np.exp(-(k / SR) * 1.6)) for k in range(0, m, 4410)])[:m]
    out[i:i + m] += sg * e * 0.5 * g
for at, g in ((L(17) + 1.55, 0.8), (L(18) + 0.1, 0.9), (L(21) + 0.3, 1.0), (L(23) + 0.15, 1.3), (L(24) + 0.1, 1.1)): braam(at, g)
out[int((L(25) - 0.15 - t0c) * SR):] *= 0.0                     # cut dead for the cheerful announcer
out /= max(1e-6, np.abs(out).max()) / 0.9
sf.write('/home/claude/p10/build/creepy.wav', out.astype(np.float32), SR); print('score ok', round(len(W1) / SR, 1), round(len(out) / SR, 1))
