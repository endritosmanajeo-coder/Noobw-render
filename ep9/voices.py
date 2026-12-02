"""Ep7 voices: Qwen3 VoiceDesign, 3 takes per line, auto-pick."""
import torch, numpy as np, soundfile as sf, os
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(8)
NOOB = ("A 13-year-old American boy talking casually to his friend while gaming. Natural, relaxed, conversational, like real everyday speech, "
        "not acting, not announcing. Warm, clear voice, playful and confident, a little cheeky. ")
PRO = ("A 20-year-old American man with a very deep, low, slightly raspy bass voice. Monotone, slow, unbothered, chill and cocky, like a laid-back streamer "
       "who is way too cool. Natural conversational speech, not announcing. ")
L = [("00", NOOB, "He can't stay still for three seconds.", "Deadpan, amused, a little smug."),
     ("01", PRO, "Fifty flashlights, chat. The deer is cooked.", "Very cocky and proud, showing off to his chat."),
     ("02", NOOB, "Bro. That's not the deer.", "Quiet, scared, slow."),
     ("03", NOOB, "It's the owl. Don't. Move.", "Whispering, tense, serious."),
     ("04", PRO, "I'm a statue, bro.", "Whispering through his teeth, trying to stay calm, a little shaky."),
     ("05", PRO, "Why are my legs hitting the griddy?!", "Panicked yelling, confused, voice cracking."),
     ("06", PRO, "CHAAAAAT!", "Screaming in pure terror while being carried away into the sky, very loud."),
     ("07", NOOB, "Skill issue, lil bro.", "Deadpan, completely unbothered, chill.")]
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
