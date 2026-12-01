"""Ep2 voices: Qwen3 VoiceDesign, one take per line, per-line emotion."""
import torch, numpy as np, soundfile as sf, os
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(2)
NOOB = ("A 13-year-old American boy talking casually to his friend while gaming. Natural, relaxed, conversational, like real everyday speech, "
        "not acting, not announcing. Warm, clear voice, playful and confident, a little cheeky. ")
PRO = ("A 20-year-old American man with a very deep, low, slightly raspy bass voice. Monotone, slow, unbothered, chill and cocky, like a laid-back streamer "
       "who is way too cool. Natural conversational speech, not announcing. ")
L = [("00", NOOB, "He rolled for forty-seven days... I rolled once.", "Smug and laughing, telling the audience a funny story, hooking them."),
     ("01", PRO, "Day forty-seven. Two hour cooldown. Let's go.", "Bored, tired and dead inside, but trying to stay cool."),
     ("02", PRO, "Rocket.", "Completely dead inside, flat and defeated, long sigh before the word."),
     ("03", NOOB, "Wait, how do I do this? Is it this button?", "Clueless and curious, innocent."),
     ("04", NOOB, "Is... is dragon good?", "Innocent and confused, has no idea."),
     ("05", PRO, "Bro. Trade me. I'll give you Spin... and a Rocket.", "Desperate but pretending to be chill, fake friendly."),
     ("06", NOOB, "Nah, I'm kinda hungry.", "Casual and unbothered."),
     ("07", PRO, "You ATE a fifteen million beli fruit?!", "Screaming in total disbelief, voice cracking, losing his mind."),
     ("08", NOOB, "Uh oh... my stomach feels spicy... achoo!", "Worried, then a huge loud sneeze at the end."),
     ("09", PRO, "I'm actually crashing out.", "Coughing, crispy and burnt, defeated and weak."),
     ("10", NOOB, "Skill issue, lil bro.", "Smug and teasing, relaxed, with a smile in his voice.")]
m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.bfloat16); print("loaded", flush=True)
for lid, base, text, emo in L:
    if os.path.exists(f"lines/{lid}.wav"): continue
    torch.manual_seed(7)
    w, sr = m.generate_voice_design(text=text, instruct=base+emo, language="English")
    sf.write(f"lines/{lid}.wav", np.asarray(w[0], dtype=np.float32), sr); print(lid, flush=True)
print("ALLDONE", flush=True)
