import torch, numpy as np, soundfile as sf, os
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(2)
NOOB = ("A 13-year-old American boy talking casually to his friend while gaming. Natural, relaxed, conversational, like real everyday speech, "
        "not acting, not announcing. Warm, clear voice, playful and confident, a little cheeky. ")
PRO = ("A 20-year-old American man with a very deep, low, slightly raspy bass voice. Monotone, slow, unbothered, chill and cocky, like a laid-back streamer "
       "who is way too cool. Natural conversational speech, not announcing. ")
NARR = ("A soft, calm, slightly distant young adult male narrator, like someone quietly remembering an old childhood video game world. "
        "Nostalgic, dreamy, subtly mysterious, gentle delivery, natural pacing, clear pronunciation, slightly melancholic tone. Not loud, not energetic, not robotic, not whispering. ")
L = [("00", NARR, "In this town, our building has twelve floors.", "Soft, nostalgic, dreamy."),
     ("01", NARR, "But the elevator has a button for thirteen. Nobody presses it.", "Soft, mysterious."),
     ("02", PRO, "Chat. Floor thirteen isn't real. Watch.", "Cocky, bored, showing off to his stream."),
     ("03", NOOB, "Bro, don't!", "Worried, quick."),
     ("04", NARR, "Floor thirteen... is the town, from a long time ago.", "Soft, nostalgic, a little eerie."),
     ("05", PRO, "Yo, it's retro. Chill.", "Chill, amused."),
     ("06", NOOB, "Bro... why is everybody looking at us?", "Nervous whisper."),
     ("07", NARR, "The doors only stay open for thirteen seconds.", "Calm, tense."),
     ("08", NOOB, "Your drip! It's turning old!", "Panicking."),
     ("09", PRO, "Not the drip... again!", "Panicking, whiny."),
     ("10", NOOB, "Run!", "Shouting, urgent."),
     ("11", NARR, "They made it. Just in time.", "Relieved, soft."),
     ("12", NOOB, "You good, bro?", "Out of breath, worried."),
     ("13", PRO, "Oof.", "Flat, deadpan, robotic old video game sound."),
     ("14", NARR, "And the next day... there was a button for fourteen.", "Soft, ominous, nostalgic.")]
m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.bfloat16); print("loaded", flush=True)
for lid, base, text, emo in L:
    if os.path.exists(f"lines/{lid}.wav"): continue
    torch.manual_seed(7); w, sr = m.generate_voice_design(text=text, instruct=base+emo, language="English")
    sf.write(f"lines/{lid}.wav", np.asarray(w[0], dtype=np.float32), sr); print(lid, round(len(w[0])/sr, 2), flush=True)
print("ALLDONE", flush=True)
