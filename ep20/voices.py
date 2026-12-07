import torch, numpy as np, soundfile as sf, os
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(4)
NARR = ("A soft, calm, slightly distant young adult male narrator, like someone quietly remembering an old childhood video game world. "
        "Nostalgic, dreamy, gentle delivery, natural pacing, clear pronunciation, filled with quiet wonder. Not loud, not robotic. ")
GPA = ("A very old American grandfather around 90, warm, kind, gentle, slightly raspy and breathy voice, speaking slowly with love. Natural, real, not acting. ")
NOOB = "A 12-year-old American boy, soft natural voice, innocent and sincere. Natural child speech, not acting. "
SIS = "A 6-year-old little American girl, tiny soft sweet voice, natural child speech, not acting. "
L = [("00", NARR, "In this town... the last person to fall asleep... disappears.", "Soft, mysterious, slow, a little eerie."),
     ("01", NARR, "So at midnight... everyone races to sleep.", "Calm, slightly amused, slow."),
     ("02", NOOB, "Come on... sleep... sleep...", "Frustrated whisper, eyes squeezed shut, tossing in bed."),
     ("03", SIS, "Big brother... I can't sleep. I'm scared.", "Quiet, teary, scared, almost crying."),
     ("04", NOOB, "Hey... it's okay. Close your eyes. I'm right here.", "Very gentle, warm, protective, soft whisper."),
     ("05", NARR, "One by one... the lights went out.", "Hushed, slow, tense."),
     ("06", SIS, "Goodnight... big brother.", "Very sleepy, soft, almost asleep, sweet."),
     ("07", NARR, "Only one light was left.", "Hushed, slow, heavy."),
     ("08", NOOB, "Oh no.", "Scared whispered realization, quiet."),
     ("09", NOOB, "Where... am I?", "Breathless awe, a little scared, whispering."),
     ("10", GPA, "Took you long enough, kiddo.", "Warm, amused, a soft chuckle, loving."),
     ("11", NOOB, "Grandpa?!", "Shocked, happy, voice breaking with tears of joy."),
     ("12", GPA, "Only the bravest stay up last... for someone they love.", "Proud, tender, slow, emotional."),
     ("13", GPA, "Now go home. She needs you.", "Gentle, loving, smiling, soft."),
     ("14", SIS, "You came back!", "Overjoyed, happy little girl, hugging."),
     ("15", NARR, "And every night since... he stays up last.", "Warm, soft, slow, proud.")]
m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.bfloat16); print("loaded", flush=True)
for lid, base, text, emo in L:
    if os.path.exists(f"emo/{lid}.wav"): continue
    torch.manual_seed(int(os.environ.get("SEED", "7"))); w, sr = m.generate_voice_design(text=text, instruct=base+emo, language="English")
    sf.write(f"emo/{lid}.wav", np.asarray(w[0], dtype=np.float32), sr); print(lid, round(len(w[0])/sr, 2), flush=True)
print("ALLDONE", flush=True)
