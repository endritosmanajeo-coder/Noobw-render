import torch, numpy as np, soundfile as sf, os
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(2)
NOOB = ("A 13-year-old American boy talking casually to his friend while gaming. Natural, relaxed, conversational, like real everyday speech, "
        "not acting, not announcing. Warm, clear voice, playful and confident, a little cheeky. ")
PRO = ("A 20-year-old American man with a very deep, low, slightly raspy bass voice. Monotone, slow, unbothered, chill and cocky, like a laid-back streamer "
       "who is way too cool. Natural conversational speech, not announcing. ")
NARR = ("A soft, calm, slightly distant young adult male narrator, like someone quietly remembering an old childhood video game world. "
        "Nostalgic, dreamy, subtly mysterious, gentle delivery, natural pacing, clear pronunciation, slightly melancholic tone. "
        "Not loud, not energetic, not robotic, not whispering. ")
NEWS = ("A professional American female TV news anchor, crisp, clear, serious, fast broadcast delivery. ")
L = [("00", NARR, "In this town, a color disappears every day.", "Soft, nostalgic, dreamy."),
     ("01", NOOB, "Tomorrow it's yellow... and I'm yellow!", "Screaming in panic, looking at his own hands."),
     ("02", NARR, "Monday. Red was gone.", "Soft, nostalgic, dreamy."),
     ("03", NOOB, "Wait, where did the red go?!", "Shocked, confused."),
     ("04", NARR, "Tuesday. Blue.", "Soft, nostalgic, dreamy."),
     ("05", NOOB, "Bro! My shirt!", "Shocked, upset."),
     ("06", PRO, "Relax, bro. I'm already grey. Can't touch me.", "Cocky, chill, unbothered."),
     ("07", NARR, "Wednesday. Green.", "Soft, nostalgic, dreamy."),
     ("08", NOOB, "Not my pants!", "Panicking, whiny."),
     ("09", NEWS, "Breaking news. Tomorrow... yellow.", "Serious broadcast."),
     ("10", NOOB, "No no no no no!", "Terrified, fast."),
     ("11", PRO, "Bye bye, banana boy.", "Teasing, laughing, smug."),
     ("12", NARR, "At midnight, it came for him.", "Soft, nostalgic, dreamy."),
     ("13", PRO, "Nah! Not the drip!", "Sudden panic, his gold chain is turning grey."),
     ("14", NARR, "But it forgot one color.", "Soft, nostalgic, dreamy."),
     ("15", NOOB, "Orange! My headphones!", "Excited realization, shouting."),
     ("16", NARR, "And every color came back.", "Soft, nostalgic, dreamy."),
     ("17", PRO, "Bro... why am I pink?", "Confused, deadpan, slow."),
     ("18", NARR, "Lucky. Because tomorrow... grey disappears.", "Soft, nostalgic, dreamy."),
     ("19", PRO, "...Wait.", "Quiet, realizing he is grey underneath, worried.")]
m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.bfloat16); print("loaded", flush=True)
L = [x for x in L if x[1] is NARR]
for lid, base, text, emo in L:
    if os.path.exists(f"lines3/{lid}.wav"): continue
    torch.manual_seed(7); w, sr = m.generate_voice_design(text=text, instruct=base+emo, language="English")
    sf.write(f"lines3/{lid}.wav", np.asarray(w[0], dtype=np.float32), sr); print(lid, round(len(w[0])/sr, 2), flush=True)
print("ALLDONE", flush=True)
