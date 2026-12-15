import torch, numpy as np, soundfile as sf, os
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(4)
NARR = ("A soft, calm, slightly distant young adult male narrator, like someone quietly remembering an old childhood video game world. "
        "Nostalgic, dreamy, gentle delivery, natural pacing, clear pronunciation. ")
NOOB = "A 12-year-old American boy, soft natural voice, innocent and sincere. Natural child speech, not acting. "
MOM = "A warm, gentle American mother in her thirties, soft and caring voice. Natural speech, not acting. "
L = [("00", NARR, "In this town... at three A.M.... someone knocks.", "Hushed, slow, eerie, almost a whisper."),
     ("01", NARR, "And you must never... ever... open the door.", "Hushed, slow, serious, eerie."),
     ("02", MOM, "Whatever you hear tonight, sweetie... don't open the door.", "Gentle but serious, a little worried, soft."),
     ("03", NOOB, "Hey... let me in. Please.", "Scared, breathless whisper through a door, trembling."),
     ("04", NOOB, "Who's there?", "Scared, quiet, trembling whisper."),
     ("05", NOOB, "It's me. It's you! Please... before it sees you!", "Desperate, scared, crying whisper, urgent."),
     ("06", MOM, "Honey... come up here. Right now.", "Calling softly from upstairs, worried, urgent but quiet."),
     ("07", MOM, "Don't listen to her, sweetie.", "Calm, flat, too sweet, slow, unsettling smile in the voice."),
     ("08", NOOB, "Don't trust anyone inside!", "Crying, desperate, scared shout through a door."),
     ("09", NOOB, "Okay...", "Scared, shaky, quiet decision."),
     ("10", NARR, "He was never... the real one.", "Slow, quiet, chilling."),
     ("11", NOOB, "Your turn to knock.", "Very quiet, calm, slow whisper, eerie, a small smile."),
     ("12", NOOB, "Especially if you didn't like.", "Very quiet, calm, slow whisper, eerie, playful, a small smile.")]
m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.bfloat16); print("loaded", flush=True)
for lid, base, text, emo in L:
    if os.path.exists(f"emo/{lid}.wav"): continue
    torch.manual_seed(int(os.environ.get("SEED", "7"))); w, sr = m.generate_voice_design(text=text, instruct=base+emo, language="English")
    sf.write(f"emo/{lid}.wav", np.asarray(w[0], dtype=np.float32), sr); print(lid, round(len(w[0])/sr, 2), flush=True)
print("ALLDONE", flush=True)
