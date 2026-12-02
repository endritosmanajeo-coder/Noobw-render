"""Ep7 voices: Qwen3 VoiceDesign, 3 takes per line, auto-pick."""
import torch, numpy as np, soundfile as sf, os
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(3)
NOOB = ("A 13-year-old American boy talking casually to his friend while gaming. Natural, relaxed, conversational, like real everyday speech, "
        "not acting, not announcing. Warm, clear voice, playful and confident, a little cheeky. ")
PRO = ("A 20-year-old American man with a very deep, low, slightly raspy bass voice. Monotone, slow, unbothered, chill and cocky, like a laid-back streamer "
       "who is way too cool. Natural conversational speech, not announcing. ")
L = [("00", NOOB, "He left his garden for one second.", "Deadpan, amused, a little smug."),
     ("01", PRO, "Chat. One billion sheckle fruit. And if I stand in my garden, nobody can steal it.", "Very proud and cocky, showing off to his chat."),
     ("04", PRO, "Be right back, chat!", "Excited, hyped, already running away."),
     ("05", NOOB, "...he left.", "Quiet sneaky whisper to the audience, slow realization."),
     ("06", PRO, "Sam! Every seed you got!", "Loud, hyped, rich and cocky."),
     ("07", PRO, "Wait. Where's my fruit?!", "Sudden total panic, yelling."),
     ("08", NOOB, "What fruit?", "Innocent, casual, playing dumb."),
     ("09", PRO, "Bro, you're sitting on it!", "Outraged, yelling, voice cracking."),
     ("10", NOOB, "Finders keepers, lil bro.", "Smug, chill, satisfied.")]
m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.bfloat16); print("loaded", flush=True)
for lid, base, text, emo in L:
    if os.path.exists(f"lines/{lid}.wav"): continue
    takes = []
    for s in (7,):
        torch.manual_seed(s); w, sr = m.generate_voice_design(text=text, instruct=base+emo, language="English")
        a = np.asarray(w[0], dtype=np.float32); sf.write(f"lines/{lid}_t{s}.wav", a, sr)
        fr = sr//50; e = np.array([np.sqrt((a[i:i+fr]**2).mean()) for i in range(0, len(a)-fr, fr)]); act = (e > 0.1*e.max()).mean()
        takes.append((s, len(a)/sr, act, a))
    med = np.median([t[1] for t in takes]); ok = [t for t in takes if t[1] <= 1.3*med] or takes
    best = max(ok, key=lambda t: t[2]); sf.write(f"lines/{lid}.wav", best[3], sr)
    print(lid, [(t[0], round(t[1], 2), round(t[2], 2)) for t in takes], "->", best[0], flush=True)
print("ALLDONE", flush=True)
