import sys, json, warnings; warnings.filterwarnings('ignore'); import numpy as np, soundfile as sf, soxr; from faster_whisper import WhisperModel
P = '/home/claude/p58'; TL = json.load(open(P + '/build/timeline.json')); VJ = json.load(open(P + '/build/voices.json'))['lines']; x, sr = sf.read(P + '/build/mix.wav'); m = x.mean(1); S = np.load(P + '/build/stems.npy'); wm = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=1)
db = lambda q: 20 * np.log10(np.sqrt((q ** 2).mean()) + 1e-9)
for k, t in TL['lines'].items():
    d = VJ[k]['len']; a, b = int((t - .25) * sr), int((t + d + .25) * sr); s_, _ = wm.transcribe(soxr.resample(m[max(0, a):b].astype(np.float32), sr, 16000), beam_size=5); i, j = int(t * 1000), int((t + d) * 1000); print(k, f'{t:6.2f} voice {db(S[0, i:j]):6.1f} music {db(S[1, i:j]) + 3:6.1f} fx {db(S[2, i:j]) - 3:6.1f} |', ' '.join(q.text.strip() for q in s_))
h = sr // 2; e = [db(m[i:i + h]) for i in range(0, len(m) - h, h)]; print('loudness every half second:', ' '.join(f'{q:.0f}' for q in e))
