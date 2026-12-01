"""Ep2 voices: Qwen3 VoiceDesign, one take per line, per-line emotion."""
import torch, numpy as np, soundfile as sf, os
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(2)
NOOB = ("A 13-year-old American boy talking casually to his friend while gaming. Natural, relaxed, conversational, like real everyday speech, "
        "not acting, not announcing. Warm, clear voice, playful and confident, a little cheeky. ")
PRO = ("A 20-year-old American man with a very deep, low, slightly raspy bass voice. Monotone, slow, unbothered, chill and cocky, like a laid-back streamer "
       "who is way too cool. Natural conversational speech, not announcing. ")
L = [("00", NOOB, "Three weeks of planning... ruined by my first day as a cop.", "Smug and laughing, telling the audience a funny story, hooking them."),
     ("01", PRO, "Green keycard. Bomb backpack. Chat, this is the heist of the century.", "Cocky and dramatic, like a movie villain, slow."),
     ("02", NOOB, "Ooh, police job! Free car!", "Excited and innocent, like a little kid."),
     ("03", PRO, "Three... two... one...", "Dramatic countdown, whispering, intense."),
     ("04", PRO, "We're rich, chat! Plus a million aura!", "Super hyped, yelling, laughing."),
     ("05", NOOB, "Wait, which one is the brake?", "Panicking, confused, fast."),
     ("06", PRO, "You don't even know how to drive?!", "Squished and in pain, screaming in disbelief."),
     ("07", NOOB, "First day, bro.", "Calm and casual, totally unbothered."),
     ("08", PRO, "Brookhaven doesn't even have real money!", "Desperate, trying to argue his way out, whiny."),
     ("09", NOOB, "Then why'd you rob it?", "Genuinely confused, innocent, deadpan."),
     ("10", NOOB, "Skill issue, lil bro.", "Smug and teasing, relaxed, with a smile in his voice.")]
m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.bfloat16); print("loaded", flush=True)
for lid, base, text, emo in L:
    if os.path.exists(f"lines/{lid}.wav"): continue
    torch.manual_seed(7)
    w, sr = m.generate_voice_design(text=text, instruct=base+emo, language="English")
    sf.write(f"lines/{lid}.wav", np.asarray(w[0], dtype=np.float32), sr); print(lid, flush=True)
print("ALLDONE", flush=True)
