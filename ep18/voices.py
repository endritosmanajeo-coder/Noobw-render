import torch, numpy as np, soundfile as sf, os
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(2)
NOOB = ("A 13-year-old American boy with a warm, clear, gentle voice. Natural, real, not acting, not announcing. ")
PRO = ("A 20-year-old American man with a very deep, low, slightly raspy bass voice, natural conversational speech, not announcing. ")
NARR = ("A soft, calm, slightly distant young adult male narrator, like someone quietly remembering an old childhood video game world. "
        "Nostalgic, dreamy, gentle delivery, natural pacing, clear pronunciation, slightly melancholic tone. Not loud, not robotic, not whispering. ")
L = [("00", NOOB, "Bro... you don't remember me?", "Heartbroken, quiet, voice shaking, almost crying."),
     ("01", NARR, "In this town, when someone forgets you... you start to fade.", "Soft, sad, nostalgic."),
     ("02", NARR, "The Noob and the Pro were best friends.", "Warm, nostalgic, gentle."),
     ("03", NARR, "Then the Pro got famous.", "Soft, a little sad."),
     ("04", PRO, "Chat, we hit a million! Let's go!", "Hyped, celebrating, loud and happy."),
     ("05", NOOB, "Bro! Wanna play later?", "Hopeful, excited, a little shy."),
     ("06", PRO, "Sorry... do I know you?", "Distracted, casual, not even looking."),
     ("07", NARR, "That day, the Noob's headphones disappeared.", "Soft, sad, slow."),
     ("08", NARR, "Every day, he faded a little more. Nobody saw him. Nobody heard him.", "Sad, gentle, slow."),
     ("09", NOOB, "Hello? Can anyone see me?", "Very sad, quiet, lonely, voice breaking."),
     ("10", NARR, "On the last day, the Pro found an old photo.", "Soft, hopeful, slow."),
     ("11", PRO, "Wait... that's the Noob. He gave me my first chain.", "Quiet realization, emotional, guilty, voice cracking."),
     ("12", PRO, "Noob! Noob, where are you?!", "Desperate, shouting, panicking, emotional."),
     ("13", NOOB, "I'm right here, bro... I always was.", "Soft, fading, crying gently, tender."),
     ("14", NARR, "You don't fade... when someone remembers you.", "Warm, emotional, gentle."),
     ("15", PRO, "I'm sorry, bro. Best friends?", "Emotional, sincere, close to tears."),
     ("16", NOOB, "Best friends.", "Happy crying, warm, relieved."),
     ("17", NARR, "But that night... all of the Pro's new friends started to fade.", "Soft, ominous, slow.")]
m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.bfloat16); print("loaded", flush=True)
for lid, base, text, emo in L:
    if os.path.exists(f"lines/{lid}.wav"): continue
    torch.manual_seed(7); w, sr = m.generate_voice_design(text=text, instruct=base+emo, language="English")
    sf.write(f"lines/{lid}.wav", np.asarray(w[0], dtype=np.float32), sr); print(lid, round(len(w[0])/sr, 2), flush=True)
print("ALLDONE", flush=True)
