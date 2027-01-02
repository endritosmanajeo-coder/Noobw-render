import sys, glob, warnings; warnings.filterwarnings('ignore'); sys.path[:0] = ['/home/claude/p58']; import numpy as np, soundfile as sf, voices as VX
from faster_whisper import WhisperModel
wm = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=2)
for f in sorted(glob.glob('/home/claude/p58/v/take_*.wav')):
    x, sr = sf.read(f); x = x if x.ndim == 1 else x.mean(1); m = VX.measure(x.astype(np.float32), sr); w = VX.words(wm, x.astype(np.float32), sr); print(f[-8:-4], m['len'], 'f0', m['f0_med'], m['f0_p90'], 'voiced', m['voiced'], 'cen', m['centroid'], '|', ' '.join(f"{q[0]}({q[1]:.2f},{q[3]:.2f})" for q in w), flush=True)
