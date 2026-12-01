"""Ep2 voices: Qwen3 VoiceDesign, one take per line, per-line emotion."""
import torch, numpy as np, soundfile as sf, os
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(2)
NOOB = ("A 13-year-old American boy talking casually to his friend while gaming. Natural, relaxed, conversational, like real everyday speech, "
        "not acting, not announcing. Warm, clear voice, playful and confident, a little cheeky. ")
PRO = ("A 20-year-old American man with a very deep, low, slightly raspy bass voice. Monotone, slow, unbothered, chill and cocky, like a laid-back streamer "
       "who is way too cool. Natural conversational speech, not announcing. ")
L = [("00", NOOB, "He said the deer was scared of him.", "Smug and laughing, telling the audience a funny story, hooking them."),
     ("01", PRO, "Night one. The deer can't even attack on night one. Light work.", "Cocky and relaxed, showing off."),
     ("02", NOOB, "Bro... it's night two.", "Deadpan and worried, quiet."),
     ("03", PRO, "Solo wood farm, chat. Fire is for noobs.", "Cocky, walking away confidently."),
     ("04", NOOB, "Uh... bro? Turn around.", "Scared whisper, slow."),
     ("05", PRO, "Nope! Nope! Nope! Nope!", "Screaming in total panic while running away."),
     ("06", PRO, "Ha! It can't come in the fire circle!", "Out of breath but cocky again, laughing."),
     ("07", NOOB, "The fire's out. You took the last log.", "Calm, deadpan, a little annoyed."),
     ("08", PRO, "...it was a really nice log.", "Quiet, embarrassed, defensive."),
     ("09", PRO, "You had a flashlight this whole time?!", "Shocked and outraged, voice cracking."),
     ("10", NOOB, "Skill issue, lil bro.", "Smug and teasing, relaxed, with a smile in his voice.")]
m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.bfloat16); print("loaded", flush=True)
for lid, base, text, emo in L:
    if os.path.exists(f"lines/{lid}.wav"): continue
    torch.manual_seed(7)
    w, sr = m.generate_voice_design(text=text, instruct=base+emo, language="English")
    sf.write(f"lines/{lid}.wav", np.asarray(w[0], dtype=np.float32), sr); print(lid, flush=True)
print("ALLDONE", flush=True)
