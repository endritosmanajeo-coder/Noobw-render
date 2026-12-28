# voice + pauses -> times.json (seconds in the film), loudness curves for the mouths, one voice track
import json, sys, numpy as np, soundfile as sf, soxr; sys.path.insert(0, 'voice'); from lines48 import LINES
W = json.load(open('words.json')); G = dict(a02=1.0, a03=.75, a04=3.25, b06=.25, m01=.35, b08=.6, b11=.6, c04=.9, c05=.6, c06=1.1, d01=.4, d03=.5, d04=.9, e01=.5, e02=.35, e03=1.0, e04=.5, e05=.5, e06=.5, e07=.6, f01=.4, f02=.4, o01=.5, f03=.5, f04=.9, f05=.9, f06=1.3, g01=.7, g02=.7, x01=.35, x02=.9, x03=.8, x04=2.6, g03=.9, h01=.35, h02=.9, h03=.7, h04=.8, h05=1.3, i01=.6, i02=1.3, i03=.7, i04=.9, i05=1.1, i06=8.7, i07=4.4,
  j01=.5, j02=.6, j03=.7, j04=1.3, j05=1.8, k01=.5, k02=.7, k03=.5, k04=1.5, k05=.5, k06=.7, k07=2.4, l01=.6, l02=1.4, l03=1.0, l04=.4, l05=.4, l06=1.0, l07=1.1, n01=.6, n02=1.2, n03=1.5, n04=1.0, n05=1.8, n06=.9, n07=2.6, n08=.9, n09=2.4, p01=.7, p02=.5, m03=.7, p03=1.1, p06=.5, p07=.6, p08=.8, p09=.9, p10=.7, p12=.6, p13=1.5, p14=.5, m04=1.3, p15=1.8, m05=1.8, q01=.6, m06=2.4, q03=.5, m07=.9, q04=.3, q05=1.3, q07=1.0, q06=4.2)
SR = 48000; t = 1.0; o = {}; A = []; lv = dict(N=0, M=1.5, O=0, K=-.5)
for v, i, tx in LINES:
    w = W[i]; x, sr = sf.read(w['f'], dtype='float32'); x = x.mean(1) if x.ndim > 1 else x; x = x[int(w['a'] * sr):int(w['b'] * sr)]; y = soxr.resample(x, sr, SR); n = int(.012 * SR); y[:n] *= np.linspace(0, 1, n); y[-n * 3:] *= np.linspace(1, 0, n * 3); d = len(y) / SR; ws = {}
    for q, a, b in w['w']: ws.setdefault(q.strip('.,!?"').lower(), t + a)
    o[i] = [t, t + d, ws]; A.append((t, y, v, i)); t += d + G.get(i, .32)
E_ = t; m = np.zeros(int((E_ + 1) * SR), np.float32); amp = {}
def loud(y): h = SR // 10; k = max(1, len(y) // h); e = (y[:k * h].reshape(k, h) ** 2).mean(1); return 10 * np.log10(np.percentile(e, 75) + 1e-12)
for s, y, v, i in A:
    y = y * 10 ** ((-21 - loud(y) + lv[v]) / 20); j = int(s * SR); m[j:j + len(y)] += y
    if v != 'N': h = SR // 100; e = np.sqrt((y[:len(y) // h * h].reshape(-1, h) ** 2).mean(1)); e = np.convolve(e, np.ones(4) / 4, 'same'); amp[i] = [s, (np.clip(e / (np.percentile(e, 92) + 1e-9), 0, 1) ** .8).round(3).tolist()]
sf.write('voice.wav', m, SR, subtype='PCM_24'); json.dump(o, open('times.json', 'w')); json.dump(amp, open('amp.json', 'w')); print('voice ends', round(E_, 1), 's =', round(E_ / 60, 2), 'min')
