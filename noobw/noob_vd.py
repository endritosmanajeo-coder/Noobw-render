"""Noob lines straight from Qwen3 VoiceDesign (no cloning = more natural), per-line emotion, 3 takes, whisper picks."""
import torch, numpy as np, soundfile as sf, re, difflib, os
from scipy.signal import resample_poly
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(2)
BASE = ("A 13-year-old American boy talking casually to his friend while gaming. Natural, relaxed, conversational, like real everyday speech, "
        "not acting, not announcing. Warm, clear voice, playful and confident, a little cheeky. ")
LINES = [("02", "Bro has a divine egg... and I have a chicken.", "Deadpan and unimpressed, a bit disappointed, dry humor."),
         ("03", "Okay, okay. Lock in.", "Quietly focused and serious, low voice, like he is about to do something sneaky."),
         ("04", "Bear trap, right there. Trust me.", "Sneaky whisper-ish, sly and confident."),
         ("06", "Grab it, grab it, grab it!", "Excited and urgent, fast, laughing a little."),
         ("08", "Wait... I'm safe? Yo, I'm safe!", "First unsure, then very happy and relieved."),
         ("09", "No way... it's a rainbow?!", "Amazed, total disbelief, happy."),
         ("11", "Skill issue, lil bro.", "Smug and teasing, relaxed, with a smile in his voice.")]
m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.bfloat16); print("loaded", flush=True)
from faster_whisper import WhisperModel
wm = WhisperModel("small.en", device="cpu", compute_type="int8")
def norm(s): return re.sub(r"[^a-z0-9 ]", "", s.lower()).split()
os.makedirs("lines_vd", exist_ok=True)
for lid, text, emo in LINES:
    if os.path.exists(f"lines_vd/{lid}.wav"): continue
    best = None
    for take in range(1):
        torch.manual_seed(7 + take)
        wavs, sr = m.generate_voice_design(text=text, instruct=BASE + emo, language="English")
        x = np.asarray(wavs[0], dtype=np.float32); y = resample_poly(x, 16000, sr).astype(np.float32)
        hyp = " ".join(s.text for s in wm.transcribe(y, language="en")[0]); sc = difflib.SequenceMatcher(None, norm(text), norm(hyp)).ratio()
        sf.write(f"lines_vd/{lid}_t{take}.wav", x, sr); print(lid, take, round(sc, 2), hyp, flush=True)
        if best is None or sc > best[0]: best = (sc, x, sr)
    sf.write(f"lines_vd/{lid}.wav", best[1], best[2])
print("ALLDONE", flush=True)
