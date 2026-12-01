import torch, numpy as np, soundfile as sf
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(3)
I = ("A 20-year-old American man with a very deep, low, slightly raspy bass voice, normally chill, but right now he is completely losing it: "
     "screaming in pure terror, voice cracking and breaking high, panicked fast yelling while sprinting away from a monster, out of breath, desperate. Very loud and very emotional.")
m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.bfloat16)
for s in (1, 2, 3):
    torch.manual_seed(s); w, sr = m.generate_voice_design(text="NOPE! NOPE! NOPE! NOPE!!", instruct=I, language="English")
    a = np.asarray(w[0], dtype=np.float32); sf.write(f"lines/05_take{s}.wav", a, sr)
    rms = np.sqrt(np.convolve(a**2, np.ones(sr//20)/(sr//20), "same")); print(s, round(len(a)/sr, 2), "peakrms", round(float(rms.max()), 3), "var", round(float(rms.std()/rms.mean()), 2), flush=True)
