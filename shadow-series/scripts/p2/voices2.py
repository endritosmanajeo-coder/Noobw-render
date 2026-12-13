import torch, numpy as np, soundfile as sf, os, time
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(2)
N = ("An energetic young American male storyteller in his early twenties, bright clear voice, very expressive and playful, "
     "like a popular Roblox story YouTuber narrating to friends. Quick pacing, dramatic little pauses, natural, warm, not robotic. ")
M = ("An ancient, enormous shadow creature. Very deep, slow, rumbling, calm and intelligent voice, gentle but terrifying, "
     "like a giant speaking from inside a cave. Each word heavy and deliberate. ")
G = "A warm old American grandfather around 75 years old, soft, slightly raspy, trembling voice, quiet and heavy with memories. "
L = [("03b",N,"Giant shadow? You can throw a car.","Hyped and fast, impressed.",21),
     ("04b",N,"They called me Shadowless.","Bitter little laugh, a bit hurt.",21),
     ("04c",N,"Then last night, it showed itself.","Dark, slow, suspense rising.",21),
     ("04d",N,"The heroes attacked.","Tense and fast, action.",21),
     ("04e",N,"Fire bounced off it like sparks.","Amazed, fast.",21),
     ("04f",N,"The giant kid pushed... and slid backwards.","Funny disbelief, a pause before slid.",21),
     ("04g",N,"Then it opened its eyes... and everyone ran.","Hushed then fast and funny on everyone ran.",21),
     ("05b",N,"But I couldn't sleep.","Quiet, worried.",21),
     ("09",N,"His? ... Whose?","Confused, two separate questions with a clear pause between them.",21),
     ("08b",M,"The one who locked me in the dark... sixty years ago.","Slow, deep, ancient, a little sad and bitter.",5),
     ("11b",G,"I told you. Never laugh at a small shadow.","Quiet, tired, sad, almost a whisper.",3),
     ("14",N,"Which means the monster kneeling to me... used to be HIS.","Slow horror realisation, whispered, punch on HIS.",21)]
m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.bfloat16); print("loaded", flush=True)
for lid, base, text, emo, seed in L:
    if os.path.exists(f"v/raw_{lid}.wav"): continue
    t=time.time(); torch.manual_seed(seed)
    w, sr = m.generate_voice_design(text=text, instruct=base+emo, language="English")
    sf.write(f"v/raw_{lid}.wav", np.asarray(w[0], dtype=np.float32), sr); print(lid, round(len(w[0])/sr,2), int(time.time()-t), flush=True)
print("ALLDONE", flush=True)
