# snd_look.py - what is inside the free recordings: length, the loud moments (second, dB under the loudest, brightness in Hz, how long it rings)
import sys, json, numpy as np, soundfile as sf, scipy.signal as ss
R = '/home/claude/p41/snd/raw/'; M = json.load(open('/home/claude/p41/snd/cc0.json')); M = M if isinstance(M, dict) else {str(q.get('id')): q for q in M}
def look(i, n=7):
    try: x, sr = sf.read(f'{R}{i}.wav', dtype='float32', frames=48000 * 45)
    except Exception as e: print(i, 'BAD', e); return
    x = x.mean(1) if x.ndim > 1 else x; h = int(.005 * sr); k = len(x) // h
    if k < 4: print(i, 'short'); return
    e = np.sqrt((x[:k * h].reshape(k, h) ** 2).mean(1)) + 1e-7; L = 20 * np.log10(e / e.max()); p, _ = ss.find_peaks(np.concatenate([[-99], L, [-99]]), height=-20, distance=int(.12 / .005), prominence=6); p = p - 1; p = p[np.argsort(-L[p])[:n]]; p = np.sort(p); o = []
    for q in p:
        a = q
        while a > 0 and L[a - 1] > L[q] - 14 and q - a < 30: a -= 1
        s = x[a * h:a * h + int(.08 * sr)]; f = np.abs(np.fft.rfft(s * np.hanning(len(s)))) ** 2; w = np.fft.rfftfreq(len(s), 1 / sr); b = q
        while b < k - 1 and L[b] > L[q] - 20 and b - q < 600: b += 1
        o.append(f'{a * .005:.2f}s({L[q]:.0f},{(f * w).sum() / (f.sum() + 1e-12):.0f}Hz,{(b - a) * .005:.2f})')
    print(i, f'{len(x) / sr:.1f}s pk{np.abs(x).max():.2f}', (M.get(str(i), {}).get('title') or M.get(str(i), {}).get('t') or '')[:26], '|', ' '.join(o))
if __name__ == '__main__': [look(i) for i in sys.argv[1:]]
