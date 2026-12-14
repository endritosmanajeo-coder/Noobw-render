# original horror score for the lava half: dissonant pad + accelerating heartbeat pulse + BRAAAM hits on the reveals
import numpy as np, json, soundfile as sf, scipy.signal as ss
SR = 44100; d = json.load(open('build/timing.json')); LN = d['lines']; END = d['end']
L = lambda i: LN[f'{i:02d}'][0]; t0 = L(7); n = int((END + 1.0 - t0) * SR); t = np.arange(n) / SR
def saw(f, tt): return 2 * ((tt * f) % 1.0) - 1
def lp(x, fc): b, a = ss.butter(2, min(0.99, fc / (SR / 2))); return ss.lfilter(b, a, x)
pad = sum(saw(f * (1 + 0.003 * k), t) for k, f in enumerate((55.0, 82.41, 87.31, 110.0, 116.54)))
pad = lp(pad, 380) * (0.15 + 0.85 * np.clip(t / (END - t0), 0, 1)) * (0.8 + 0.2 * np.sin(t * 0.7)) * 0.10
pulse = np.zeros(n); bt = 0.6; tb = 1.2
while tb < END - t0 - 0.5:
    i = int(tb * SR); m = min(9000, n - i); tt = np.arange(m) / SR
    pulse[i:i + m] += np.sin(2 * np.pi * (48 + 60 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 9) * 0.55
    prog = tb / (END - t0); bt = 0.95 - 0.55 * prog; tb += bt
def braam(at, g=1.0):
    i = int((at - t0) * SR); m = min(int(3.2 * SR), n - i)
    if i < 0 or m <= 0: return
    tt = np.arange(m) / SR; x = sum(saw(f, tt) for f in (55.0, 110.0, 164.81, 55.3)) + np.sign(np.sin(2 * np.pi * 27.5 * tt)) * 0.6
    x = np.tanh(x * 1.6); env = np.minimum(1, tt / 0.04) * np.exp(-tt * 0.9)
    seg = np.concatenate([lp(x[k:k + 4410], 250 + 1400 * np.exp(-(k / SR) * 1.5)) for k in range(0, m, 4410)])[:m]
    out[i:i + m] += seg * env * 0.42 * g
out = pad + pulse
for at, g in ((L(7) + 0.1, 0.8), (L(10) + 0.3, 0.7), (L(15) + 0.2, 1.0), (L(19) + 0.4, 1.0), (L(21) + 0.7, 1.2)): braam(at, g)
out = out / max(1e-6, np.abs(out).max()) * 0.9
sf.write('build/score.wav', out.astype(np.float32), SR); print('score', round(len(out) / SR, 1), 's from', round(t0, 2))
