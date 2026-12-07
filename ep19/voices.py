import torch, numpy as np, soundfile as sf, os
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(2)
NARR = ("A soft, calm, slightly distant young adult male narrator, like someone quietly remembering an old childhood video game world. "
        "Nostalgic, dreamy, gentle delivery, natural pacing, clear pronunciation, filled with quiet wonder. Not loud, not robotic. ")
GPA = ("A very old American grandfather around 90, warm, kind, gentle, slightly raspy and breathy voice, speaking slowly with love. Natural, real, not acting. ")
NOOB = "A 12-year-old American boy, soft natural voice, innocent and sincere. Natural child speech, not acting. "
BULLY = "A cocky 12-year-old American boy, loud, teasing, bratty voice. Natural child speech. "
WOMAN = "A middle-aged American woman, tired, dismissive, matter-of-fact voice. Natural speech. "
L = [("00", NARR, "In this town... once every hundred years, a whale swims through the sky.", "Soft, full of quiet wonder, slow."),
     ("01", BULLY, "Your grandpa's crazy! Whales can't fly!", "Mocking, laughing at him."),
     ("02", NOOB, "He's not crazy... right, Grandpa?", "Hurt, unsure, quiet, looking up at his grandpa."),
     ("03", GPA, "I saw her once. When I was your age.", "Warm, faraway, remembering with a soft smile."),
     ("04", GPA, "She promised she'd come back... for me.", "Gentle, loving, a little emotional."),
     ("05", NARR, "Tonight was the hundredth year.", "Hushed, slow."),
     ("06", WOMAN, "Told you. Nothing's coming.", "Dismissive, walking away."),
     ("07", NOOB, "I'm sorry, Grandpa...", "Sad, quiet, about to cry."),
     ("08", GPA, "Just wait.", "Calm, completely sure, soft smile."),
     ("09", NOOB, "Whoa...", "Breathless awe, whispering."),
     ("10", GPA, "Told you.", "Proud, happy, tearful smile, soft."),
     ("11", GPA, "Take care of the town for me, kiddo.", "Loving goodbye, gentle, voice trembling a little."),
     ("12", NOOB, "Grandpa... where are you going?", "Scared, starting to cry, voice breaking."),
     ("13", GPA, "Home.", "Peaceful, warm, at ease."),
     ("14", NARR, "He left his hat... and a note.", "Soft, slow, emotional."),
     ("15", GPA, "Your turn, kiddo... in a hundred years.", "Warm, loving, smiling, soft but clear, not whispering.")]
m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.bfloat16); print("loaded", flush=True)
for lid, base, text, emo in L:
    if os.path.exists(f"emo/{lid}.wav"): continue
    torch.manual_seed(7); w, sr = m.generate_voice_design(text=text, instruct=base+emo, language="English")
    sf.write(f"emo/{lid}.wav", np.asarray(w[0], dtype=np.float32), sr); print(lid, round(len(w[0])/sr, 2), flush=True)
print("ALLDONE", flush=True)
