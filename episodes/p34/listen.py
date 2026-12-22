# listen.py: what does every take say, how loud, how high (I can not hear: a listener program writes the words down)
import sys, glob, os, warnings; warnings.filterwarnings('ignore'); import numpy as np, soundfile as sf; import voices as VX
from faster_whisper import WhisperModel; wm = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=2)
for f in sorted([f for f in glob.glob('/home/claude/p34/v/take_*.wav') if not sys.argv[1:] or os.path.basename(f)[5:-4] in sys.argv[1:]]):
    x, sr = sf.read(f, dtype='float64'); m = VX.measure(x, sr); W = VX.words(wm, x, sr); h = int(.06 * sr); n = len(x) // h; e = 20 * np.log10(np.sqrt((x[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-6)
    print(os.path.basename(f)[5:-4], m['len'], 's f0', m['f0_med'], m['f0_p90'], m['f0_max'], 'rms', m['rms_db'], '|', ' '.join(f'{w}@{a:.2f}' for w, a, b, p in W)[:150]); print('     ', ''.join(' .:-=+*#%@'[int(np.clip((v - e.max() + 45) / 45 * 9, 0, 9))] for v in e))
