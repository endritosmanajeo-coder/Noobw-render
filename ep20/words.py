from faster_whisper import WhisperModel
import soundfile as sf, numpy as np, scipy.signal as ss, json
m = WhisperModel("small.en", device="cpu", compute_type="int8")
x, sr = sf.read("voice_only.wav", dtype="float32"); x = ss.resample_poly(x, 16000, sr).astype(np.float32)
seg, _ = m.transcribe(x, beam_size=5, word_timestamps=True)
W = [(round(w.start, 2), round(w.end, 2), w.word.strip()) for s in seg for w in s.words]
json.dump(W, open("words.json", "w")); print(len(W), W[:8])
