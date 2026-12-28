import json, re, sys, numpy as np, soundfile as sf, soxr, warnings; warnings.filterwarnings('ignore'); sys.path.insert(0, 'voice'); from lines48 import LINES; from faster_whisper import WhisperModel
T = json.load(open('times.json')); x, sr = sf.read('mix.wav', dtype='float32'); x = soxr.resample(x.mean(1), sr, 16000); m = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=1); nz = lambda s: re.sub(r'[^a-z0-9 ]', '', s.lower().replace('-', ' ')).split(); W = json.load(open('words.json')); bad = 0
for v, i, tx in LINES:
    a, b = T[i][0] - .15, T[i][1] + .2; S, _ = m.transcribe(x[int(a * 16000):int(b * 16000)], beam_size=2, language='en', condition_on_previous_text=False); h = nz(' '.join(s.text for s in S)); ref = nz(' '.join(w[0] for w in W[i]['w'])); miss = [q for q in ref if q not in h]
    if len(miss) > max(0, .12 * len(ref)): bad += 1; print(i, 'missing', ' '.join(miss), '| heard:', ' '.join(h), flush=True)
print('lines hard to understand:', bad, 'of', len(LINES))
