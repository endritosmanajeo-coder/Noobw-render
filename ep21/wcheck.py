from faster_whisper import WhisperModel
import glob, soundfile as sf, numpy as np, scipy.signal as ss
m = WhisperModel("small.en", device="cpu", compute_type="int8")
for f in sorted(glob.glob("emo/*.wav")):
    x, sr = sf.read(f, dtype="float32"); x = ss.resample_poly(x, 16000, sr).astype(np.float32)
    seg, _ = m.transcribe(x, beam_size=5); print(f[-6:-4], " ".join(s.text.strip() for s in seg), flush=True)
