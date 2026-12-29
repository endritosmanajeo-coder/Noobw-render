import glob, soundfile as sf, soxr, numpy as np, sys; sys.path.insert(0, '/home/claude/p53'); import voices as VX
from faster_whisper import WhisperModel
wm = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=2)
for f in sorted(glob.glob('/home/claude/p53/v/take_*.wav')):
    x, sr = sf.read(f, dtype='float64'); w = VX.words(wm, x.astype(np.float32), sr); m = VX.measure(x, sr); print(f[-8:-4], m['len'], 'f0', m['f0_med'], m['f0_max'], 'rms', m['rms_db'], '|', ' '.join(q[0] for q in w))
