"""Noob lines straight from Qwen3 VoiceDesign (no cloning = more natural), per-line emotion, 3 takes, whisper picks."""
import torch, numpy as np, soundfile as sf, re, difflib, os
from scipy.signal import resample_poly
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(2)
BASE = ("A 20-year-old American man with a very deep, low, slightly raspy bass voice. Monotone, slow, unbothered, chill and cocky, like a laid-back streamer who is way too cool. Natural conversational speech, not announcing. ")
LINES = [("01", "Divine egg. Light work.", "Bored and smug, slow, like it was too easy."),
         ("05", "Wait, what?!", "Suddenly shocked and confused, voice cracks a bit."),
         ("07", "Nah. Come here!", "Annoyed and angry, starting to chase someone."),
         ("10", "That was my egg.", "Sad, defeated and quiet, a little whiny.")]
m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.bfloat16); print("loaded", flush=True)
from faster_whisper import WhisperModel
wm = WhisperModel("small.en", device="cpu", compute_type="int8")
def norm(s): return re.sub(r"[^a-z0-9 ]", "", s.lower()).split()
os.makedirs("lines_pro2", exist_ok=True)
for lid, text, emo in LINES:
    if os.path.exists(f"lines_pro2/{lid}.wav"): continue
    best = None
    for take in range(1):
        torch.manual_seed(7 + take)
        wavs, sr = m.generate_voice_design(text=text, instruct=BASE + emo, language="English")
        x = np.asarray(wavs[0], dtype=np.float32); y = resample_poly(x, 16000, sr).astype(np.float32)
        hyp = " ".join(s.text for s in wm.transcribe(y, language="en")[0]); sc = difflib.SequenceMatcher(None, norm(text), norm(hyp)).ratio()
        sf.write(f"lines_pro2/{lid}_t{take}.wav", x, sr); print(lid, take, round(sc, 2), hyp, flush=True)
        if best is None or sc > best[0]: best = (sc, x, sr)
    sf.write(f"lines_pro2/{lid}.wav", best[1], best[2])
print("ALLDONE", flush=True)
