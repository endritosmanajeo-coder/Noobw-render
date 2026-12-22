# look_voices.py: what is in every take (words with times, pauses, pitch, loudness)
import sys, glob, os, numpy as np, soundfile as sf, warnings; warnings.filterwarnings('ignore'); sys.dont_write_bytecode = True
import voices as VX
from faster_whisper import WhisperModel; wm = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=1)
for f in sorted(glob.glob('v/take_*.wav')):
    k = os.path.basename(f)[5:-4]
    if len(sys.argv) > 1 and not any(k.startswith(q) for q in sys.argv[1:]): continue
    x, sr = sf.read(f, dtype='float32'); x = x if x.ndim == 1 else x.mean(1); W = VX.words(wm, x, sr); m = VX.measure(x, sr)
    h = int(.02 * sr); e = 20 * np.log10(np.sqrt((x[:len(x) // h * h].reshape(-1, h) ** 2).mean(1)) + 1e-9); q = e < e.max() - 36; P = []; i = 0
    while i < len(q):
        if q[i]:
            j = i
            while j < len(q) and q[j]: j += 1
            if j - i >= 7: P.append((round(i * .02, 2), round((j - i) * .02, 2)))
            i = j
        else: i += 1
    print(f'== {k} {len(x) / sr:.2f}s f0 {m["f0_med"]}/{m["f0_p90"]} voiced {m["voiced"]} rms {m["rms_db"]} hi {m["hi_share"]}'); print('   ', ' '.join(f'{w}[{a:.2f}-{b:.2f}{"" if p > .6 else "?" + str(p)}]' for w, a, b, p in W)); print('    pauses', P)
