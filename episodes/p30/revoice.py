# revoice.py (p30): Mom's natural voice (22 Dec: "honestly it sound so robotic"). The pictures stay, so the words keep their old places (within 0.1 s).
import sys, json, numpy as np, soundfile as sf, warnings; warnings.filterwarnings('ignore'); sys.dont_write_bytecode = True
sys.path[:0] = ['/home/claude/p32', '/home/claude/bl']
import pick as PK, voices as VX; from pick import SR, load, edge, eq, comp, level, air; from faster_whisper import WhisperModel; import scipy.signal as ss
P = '/home/claude/p30'; J = json.load(open(P + '/build/old_mom/voices.json')); wm = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=1)
y1 = air(ss.sosfilt(ss.butter(1, 5600 / (SR / 2), output='sos'), level(comp(eq(edge(load('M30a_2')), 170, ((1200, 2.0, .8), (2800, 2.0, .8))), 2.5, -16), -12.5)), .28, .85, .18)
x = edge(load('M30b_3')); a = int(.80 * SR); w = int(.10 * SR); h = 120; e = np.array([np.sqrt((x[i:i + h] ** 2).mean()) for i in range(a - w, a + w, h)]); c = a - w + int(np.argmin(e)) * h; l, r = x[:c].copy(), x[c:].copy(); k = int(.012 * SR); l[-k:] *= np.linspace(1, 0, k); r[:k] *= np.linspace(0, 1, k); x = np.concatenate([l, np.zeros(int(.10 * SR)), r])      # I can see your ... feet.
y4 = PK.mom(x, .05, -13.0)
for k, y, T in (('01', y1, 'NOOB WOBBLEBOTTOM!'), ('04', y4, 'I can see your feet.')):
    y = y / max(1, np.abs(y).max() / .97); m = y.mean(1); hh = 240; n = len(m) // hh; e = 20 * np.log10(np.sqrt((m[:n * hh].reshape(n, hh) ** 2).mean(1)) + 1e-9); lim = n if k == '04' else int(1.4 * SR / hh); spoken = (np.where(e[:lim] > e.max() - 28)[0][-1] + 1) * hh / SR
    sf.write(f'{P}/v/final_{k}.wav', y.astype(np.float32), SR, subtype='PCM_24'); W = VX.words(wm, m.astype(np.float32), SR); print(k, 'was', J['lines'][k]['len'], 'now', round(spoken, 2), [(q[0], round(float(q[1]), 2), round(float(q[2]), 2)) for q in W]); J['lines'][k]['len'] = round(float(spoken), 3); J['lines'][k]['heard'] = ' '.join(q[0] for q in W)
json.dump(J, open(P + '/build/voices.json', 'w'), indent=0, default=float)
