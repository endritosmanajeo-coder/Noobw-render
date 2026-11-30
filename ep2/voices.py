"""Ep2 voices: Qwen3 VoiceDesign, one take per line, per-line emotion."""
import torch, numpy as np, soundfile as sf, os
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(2)
NOOB = ("A 13-year-old American boy talking casually to his friend while gaming. Natural, relaxed, conversational, like real everyday speech, "
        "not acting, not announcing. Warm, clear voice, playful and confident, a little cheeky. ")
PRO = ("A 20-year-old American man with a very deep, low, slightly raspy bass voice. Monotone, slow, unbothered, chill and cocky, like a laid-back streamer "
       "who is way too cool. Natural conversational speech, not announcing. ")
L = [("00", NOOB, "This man lost the whole game... to my forehead.", "Smug and laughing, telling a funny story straight to the camera, hooking the audience."),
     ("01", PRO, "Last minute. Time to aura farm.", "Smug and slow, showing off."),
     ("02", NOOB, "Bro is larping as Ronaldo.", "Deadpan and unimpressed, dry mocking humor."),
     ("03", PRO, "Full power. Top bins.", "Very confident and cocky, focused."),
     ("04", NOOB, "Chat... he's cooked.", "Quiet, amused, whispering to the audience with a grin."),
     ("05", PRO, "Wait, wait, wait, no, no, no!", "Panicking, voice cracking, falling over."),
     ("06", NOOB, "Six... seven?!", "Amazed and hyped, total disbelief, laughing."),
     ("07", PRO, "That was luck! Check the replay!", "Angry and defensive, loud."),
     ("08", NOOB, "Oh, the replay ate.", "Laughing hard, teasing."),
     ("09", PRO, "I'm crashing out.", "Defeated, groaning, muffled like lying face down."),
     ("10", NOOB, "Skill issue, lil bro.", "Smug and teasing, relaxed, with a smile in his voice.")]
m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.bfloat16); print("loaded", flush=True)
for lid, base, text, emo in L:
    if os.path.exists(f"lines/{lid}.wav"): continue
    torch.manual_seed(7)
    w, sr = m.generate_voice_design(text=text, instruct=base+emo, language="English")
    sf.write(f"lines/{lid}.wav", np.asarray(w[0], dtype=np.float32), sr); print(lid, flush=True)
print("ALLDONE", flush=True)
