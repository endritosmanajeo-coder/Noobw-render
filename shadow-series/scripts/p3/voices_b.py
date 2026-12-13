import torch, numpy as np, soundfile as sf, os, time
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(2)
N = ("An energetic young American male storyteller in his early twenties, bright clear voice, very expressive and playful, "
     "like a popular Roblox story YouTuber narrating to friends. Quick pacing, dramatic little pauses, natural, warm, not robotic. ")
M = ("An ancient, enormous shadow creature. Very deep, slow, rumbling, calm and intelligent voice, gentle but terrifying, "
     "like a giant speaking from inside a cave. Each word heavy and deliberate. ")
G = "A warm old American grandfather around 75 years old, soft, slightly raspy, trembling voice, quiet and heavy with memories. "
B = "A cocky, bratty 12-year-old American boy, loud and accusing, show-off energy, a bit nasally. "
L = [("02b",N,"Blaze's shadow ran so fast... it left his eyebrows behind.","Deadpan, dry joke, trying not to laugh.",21),
     ("03b",N,"I said, Bro... your shadow literally ran away from YOU.","Deadpan roast, flat and smug.",21)]
m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.bfloat16); print("loaded", flush=True)
for lid, base, text, emo, seed in L:
    if os.path.exists(f"v/raw_{lid}.wav"): continue
    t=time.time(); torch.manual_seed(seed)
    w, sr = m.generate_voice_design(text=text, instruct=base+emo, language="English")
    sf.write(f"v/raw_{lid}.wav", np.asarray(w[0], dtype=np.float32), sr); print(lid, round(len(w[0])/sr,2), int(time.time()-t), flush=True)
print("ALLDONE", flush=True)
