# revoice.py: Mom, 22 Dec: "honestly it sound so robotic". New natural takes (p32, voice A), no distortion, no pitch or speed change.
import sys, json, numpy as np, soundfile as sf, warnings; warnings.filterwarnings('ignore'); sys.dont_write_bytecode = True
sys.path[:0] = ['/home/claude/p32', '/home/claude/bl']
import pick as PK, voices as VX; from pick import SR, load, edge, eq, comp, level, air, pauses; from faster_whisper import WhisperModel
import scipy.signal as ss
P = '/home/claude/p31'; J = json.load(open(P + '/build/voices.json')); wm = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=2)
def gap(x, want):
    """the longest pause inside the line becomes `want` seconds"""
    a, b = max(pauses(x, -30, .06), key=lambda q: q[1] - q[0]); m = (a + b) // 2; l, r = x[:m].copy(), x[m:].copy(); k = min(int(.02 * SR), (b - a) // 2); l[-k:] *= np.linspace(1, 0, k); r[:k] *= np.linspace(0, 1, k); return np.concatenate([l, np.zeros(max(0, int(want * SR) - (b - a))), r])
y3 = air(ss.sosfilt(ss.butter(1, 5600 / (SR / 2), output='sos'), level(comp(eq(edge(load('Ma3_2')), 170, ((1200, 2.0, .8), (2800, 2.0, .8))), 2.5, -16), -12.5)), .28, .85, .18)      # behind the door: a hallway, nothing else
y4 = PK.mom(gap(edge(load('Ma4_2')), .42), .05, -12.5)
for k, y, T in (('03', y3, 'WHAT WAS THAT?!'), ('04', y4, 'WHO BROKE MY VASE?')):
    y = y / max(1, np.abs(y).max() / .97); m = y.mean(1); h = 240; n = len(m) // h; e = 20 * np.log10(np.sqrt((m[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-9); lim = n if k == '04' else int(.95 * SR / h); spoken = (np.where(e[:lim] > e.max() - 28)[0][-1] + 1) * h / SR; sf.write(f'{P}/v/final_{k}.wav', y.astype(np.float32), SR, subtype='PCM_24')
    W = VX.words(wm, m.astype(np.float32), SR); J['lines'][k] = dict(len=round(spoken, 3), words=PK.align(T.split(), W, m, spoken), heard=' '.join(q[0] for q in W)); print(k, round(spoken, 2), W, J['lines'][k]['words'])
json.dump(J, open(P + '/build/voices.json', 'w'), indent=0, default=float)
