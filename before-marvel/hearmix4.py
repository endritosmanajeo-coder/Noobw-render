import soundfile as sf, soxr, numpy as np
from faster_whisper import WhisperModel
m = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=1); x, sr = sf.read('mix4.wav'); y = soxr.resample(x.mean(1), sr, 16000).astype(np.float32); s, _ = m.transcribe(y, language='en', beam_size=3)
for g in s: print(round(g.start, 2), round(g.end, 2), g.text)
