"""Ep2 voices: Qwen3 VoiceDesign, one take per line, per-line emotion."""
import torch, numpy as np, soundfile as sf, os
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(2)
NOOB = ("A 13-year-old American boy talking casually to his friend while gaming. Natural, relaxed, conversational, like real everyday speech, "
        "not acting, not announcing. Warm, clear voice, playful and confident, a little cheeky. ")
PRO = ("A 20-year-old American man with a very deep, low, slightly raspy bass voice. Monotone, slow, unbothered, chill and cocky, like a laid-back streamer "
       "who is way too cool. Natural conversational speech, not announcing. ")
L = [("00", NOOB, "He really tried to rob me... at three A M.", "Smug and laughing, telling the audience a funny story, hooking them."),
     ("01", PRO, "Three A M. Noob's asleep. Divine egg. Light work.", "Whispering, sneaky and cocky, very quiet."),
     ("02", NOOB, "Mmm... skill issue...", "Mumbling in his sleep, sleepy and slurred."),
     ("03", PRO, "Bro is talking in his sleep.", "Whispering, confused and annoyed."),
     ("04", PRO, "Got it. Easy.", "Whispering, smug and satisfied."),
     ("05", PRO, "Nah. Nah, nah, nah.", "Shocked and in denial, panicking quietly."),
     ("06", PRO, "Okay, seven seconds, I'm free... BRO!", "Relieved, then suddenly screaming in pain and disbelief."),
     ("07", PRO, "How many traps does this kid have?!", "Screaming, losing his mind, desperate."),
     ("08", NOOB, "Three. The max is three.", "Just woke up, yawning, calm and matter of fact."),
     ("09", PRO, "I'm actually so cooked.", "Defeated, quiet, dead inside."),
     ("10", NOOB, "Skill issue, lil bro.", "Smug and teasing, relaxed, with a smile in his voice.")]
m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.bfloat16); print("loaded", flush=True)
for lid, base, text, emo in L:
    if os.path.exists(f"lines/{lid}.wav"): continue
    torch.manual_seed(7)
    w, sr = m.generate_voice_design(text=text, instruct=base+emo, language="English")
    sf.write(f"lines/{lid}.wav", np.asarray(w[0], dtype=np.float32), sr); print(lid, flush=True)
print("ALLDONE", flush=True)
