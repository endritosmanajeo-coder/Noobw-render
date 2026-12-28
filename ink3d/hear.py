# is every line said the way it is written? durations, loudness curve, moments of the words -> times.json
import json, re, sys, os, numpy as np, soundfile as sf, warnings; warnings.filterwarnings('ignore'); sys.path.insert(0, 'voice'); from lines48 import LINES; from faster_whisper import WhisperModel; import soxr
m = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=2); W = json.load(open('words.json')) if os.path.exists('words.json') else {}; nz = lambda s: re.sub(r'[^a-z0-9 ]', '', s.lower().replace('-', ' ')).split()
NUM = dict(zip('0 1 2 3 4 5 6 7 8 9 10 13 16 19 20 21 24 26 50 100 300'.split(), 'zero one two three four five six seven eight nine ten thirteen sixteen nineteen twenty twentyone twentyfour twentysix fifty hundred threehundred'.split()))
for v, i, tx in LINES:
    c = [f'vo/{i}_{k}.wav' for k in (3, 2, 1) if os.path.exists(f'vo/{i}_{k}.wav')]
    if not c: print(i, 'MISSING'); continue
    f = c[0]
    if W.get(i, {}).get('f') == f: continue
    x, sr = sf.read(f, dtype='float32'); x = x.mean(1) if x.ndim > 1 else x; e = np.sqrt(np.convolve(x ** 2, np.ones(480) / 480, 'same')); th = e.max() * .03; on = np.where(e > th)[0]; a, b = max(0, on[0] - int(.03 * sr)), min(len(x), on[-1] + int(.10 * sr)); y = soxr.resample(x[a:b], sr, 16000); S, _ = m.transcribe(y, word_timestamps=True, beam_size=3, language='en', condition_on_previous_text=False); ws = [(w.word.strip(), w.start, w.end) for s in S for w in s.words]; h, t = nz(' '.join(w[0] for w in ws)), nz(tx); h2 = [NUM.get(q, q) for q in h]; miss = [q for q in t if q not in h2 and q not in h]; W[i] = dict(f=f, a=a / sr, b=b / sr, w=ws, bad=len(miss)); print(i, round((b - a) / sr, 2), 'BAD' if len(miss) > max(1, .15 * len(t)) else '', ' '.join(miss) if miss else '', '|', ' '.join(h) if len(miss) > max(1, .15 * len(t)) else '', flush=True)
json.dump(W, open('words.json', 'w'))
