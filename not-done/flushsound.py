# real flush recordings (CC0), laid on the seconds of the clip
import sys; sys.path.append('/home/claude/noobw-render/blender'); import numpy as np, soundfile as sf, soxr; from soundkit import pk, filt, fade, st, db, T, rng, thud, pan
SR = 48000; D = 8.0; B = np.zeros((int(D * SR), 2)); RAW = '/home/claude/p41/snd/raw/'
def R(i, a, b, sp=1.0, lo=60, hi=None, fi=.02, fo=.1): x, sr = sf.read(f'{RAW}{i}.wav', start=int(a * 44100), stop=int(b * 44100)); x = st(x) if x.ndim == 1 else x; y = soxr.resample(x, sr * sp, SR); return pk(fade(filt(y, lo, hi), fi, fo))
def put(t, x, g): i = int(t * SR); n = min(len(x), len(B) - i); B[i:i + n] += st(x)[:n] * db(g)
def shape(x, *p): t = np.arange(len(x)) / SR; return x * db(np.interp(t, [a for a, _ in p], [b for _, b in p]))[:, None]
put(.80, R(101186, 0.0, .35, 1.0, 120), -8); put(.86, st(thud(90, 70, .05, .25)), -10)                                      # the lever
put(1.0, shape(R(101186, .5, 5.0, .95), (0, -6), (.6, 0), (2.4, -1), (3.2, -9), (4.4, -26)), -5)                         # water rushes into the bowl
put(1.7, shape(R(137244, 11.0, 14.6, .92), (0, -14), (.9, -2), (2.0, 0), (2.7, -3), (3.6, -20)), -3)                      # the bend sucks: microphone inside a real toilet
put(2.4, shape(R(101186, 1.0, 3.4, .50, 40, 420), (0, -14), (.8, 0), (2.2, -2), (3.6, -24)), -6)                         # deep, down in the pipe
put(4.05, R(222879, 16.2, 17.3, .95, 80), -4); put(4.55, R(411761, 9.4, 10.2, .9, 80), -9)                                # glug: air gets in
put(4.3, shape(R(108677, 7.6, 12.2, 1.0, 250), (0, -10), (.6, 0), (3.2, 0), (3.7, -14)), -12); put(4.6, shape(R(108677, 2.2, 5.6, 1.0, 200), (0, -12), (.5, 0), (3.0, -6)), -11)   # the tank fills again
B = filt(B, 35); B = B / (np.abs(B).max() + 1e-9) * .80; B[-int(.25 * SR):] *= np.linspace(1, 0, int(.25 * SR))[:, None]; sf.write('f/flush.wav', B, SR)
n = int(.25 * SR); print(' '.join(f'{20 * np.log10(np.sqrt((B[k:k + n] ** 2).mean()) + 1e-6):.0f}' for k in range(0, len(B), n)))
