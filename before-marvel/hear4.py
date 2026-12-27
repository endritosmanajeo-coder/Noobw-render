import glob, soundfile as sf, soxr, numpy as np, json
from faster_whisper import WhisperModel
m = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=2); out = {}
for f in sorted(glob.glob('vo/w*.wav')):
    x, sr = sf.read(f); x = x.mean(1) if x.ndim > 1 else x; y = soxr.resample(x, sr, 16000).astype(np.float32); s, _ = m.transcribe(y, language='en', word_timestamps=True, beam_size=1); w = [(q.word.strip(), round(q.start, 2), round(q.end, 2), round(q.probability, 2)) for g in s for q in (g.words or [])]; out[f] = w
    print(f.split('/')[-1], round(len(x) / sr, 2), 's', 'rms', round(20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9), 1), '|', ' '.join(f'{a}[{b}-{c}]' for a, b, c, _ in w), '| min p', min([p for *_, p in w] or [0]), flush=True)
json.dump(out, open('hear4.json', 'w'))
