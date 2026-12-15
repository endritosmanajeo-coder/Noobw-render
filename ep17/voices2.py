import torch, numpy as np, soundfile as sf, os
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(2)
NOOB = ("A 13-year-old American boy talking casually to his friend while gaming. Natural, relaxed, conversational, like real everyday speech, "
        "not acting, not announcing. Warm, clear voice, playful and confident, a little cheeky. ")
PRO = ("A 20-year-old American man with a very deep, low, slightly raspy bass voice. Monotone, slow, unbothered, chill and cocky, like a laid-back streamer "
       "who is way too cool. Natural conversational speech, not announcing. ")
NARR = ("A soft, calm, slightly distant young adult male narrator, like someone quietly remembering an old childhood video game world. "
        "Nostalgic, dreamy, subtly mysterious, gentle delivery, natural pacing, clear pronunciation, slightly melancholic tone. Not loud, not energetic, not robotic, not whispering. ")
CHOR = ("A deep, slow, ominous male voice, cold and hollow, like many voices of an old video game speaking at once. Calm and creepy, not shouting. ")
L = [("04", NARR, "Floor thirteen... is the Roblox we grew up in. Nobody who stayed... ever came back.", "Soft, nostalgic, a little eerie."),
     ("14", NARR, "You can't go back to the old days... But the next day, there was a button for fourteen.", "Soft, nostalgic, ominous."),
     ("16", CHOR, "Stay...", "Slow, cold, hollow."),
     ("17", CHOR, "You belong here...", "Slow, cold, hollow, inviting."),
     ("18", PRO, "Bro... why can't I move my legs?!", "Scared, panicking, looking down."),
     ("19", CHOR, "Stay with us... forever.", "Slow, cold, creepy."),
     ("20", NOOB, "Grab my hand! Don't let go!", "Shouting, desperate, brave."),
     ("21", PRO, "Noob! They won't let go!", "Terrified, shouting."),
     ("22", NOOB, "Then I won't either!", "Determined, shouting, brave."),
     ("23", CHOR, "See you on fourteen...", "Whispering, slow, creepy.")]
m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.bfloat16); print("loaded", flush=True)
for lid, base, text, emo in L:
    if os.path.exists(f"lines/{lid}.wav"): continue
    torch.manual_seed(7); w, sr = m.generate_voice_design(text=text, instruct=base+emo, language="English")
    sf.write(f"lines/{lid}.wav", np.asarray(w[0], dtype=np.float32), sr); print(lid, round(len(w[0])/sr, 2), flush=True)
print("ALLDONE", flush=True)
