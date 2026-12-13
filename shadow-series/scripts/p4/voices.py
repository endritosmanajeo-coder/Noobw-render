import torch, numpy as np, soundfile as sf, os, time
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(2)
N = ("An energetic young American male storyteller in his early twenties, bright clear voice, very expressive and playful, "
     "like a popular Roblox story YouTuber narrating to friends. Quick pacing, dramatic little pauses, natural, warm, not robotic. ")
M = ("An ancient, enormous shadow creature. Very deep, slow, rumbling, calm and intelligent voice, gentle but terrifying, "
     "like a giant speaking from inside a cave. Each word heavy and deliberate. ")
G = "A warm old American grandfather around 75 years old, soft, slightly raspy, trembling voice, quiet and heavy with memories. "
B = "A cocky, bratty 12-year-old American boy, loud and accusing, show-off energy, a bit nasally. "
L = [("01",N,"I woke up... and I was the shadow.","Confused, quiet, then shocked on shadow.",21),
     ("02",N,"In the Shadow World, shadows walk... and people get stepped on.","Fast, amazed, a little funny.",21),
     ("03",N,"Bro... those are Blaze's eyebrows.","Deadpan, dry, trying not to laugh.",21),
     ("04",N,"Every shadow from our town was here. And they were having the best day of their lives.","Playful, sarcastic, fast.",21),
     ("05",N,"And hanging from the sky... the clock tower. Upside down.","Awed, slow, eerie.",21),
     ("06",M,"Boy... you should not have come.","Deep, slow, sad and warning.",5),
     ("07",M,"The clock keeps every shadow it takes. Forever.","Grave, heavy, ancient.",5),
     ("08",M,"Unless someone rings the bell... backwards.","Whispered secret, deep.",5),
     ("09",N,"So I ran up the stairs... while falling down.","Excited, breathless, fast.",21),
     ("10",N,"I grabbed the rope... and pulled.","Determined, strained, loud on pulled.",21),
     ("11",N,"Everything went backwards.","Fast, amazed.",21),
     ("12",N,"Noon. Everyone looked down. Their shadows were back.","Relieved, warm, happy.",21),
     ("13",N,"Everyone got their shadow back.","Happy, then slowing down.",21),
     ("14",N,"Except me.","Quiet, sad, ominous.",21),
     ("15",N,"Mine was still up there... ringing the bell.","Haunted whisper, sad.",21)]
m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.bfloat16); print("loaded", flush=True)
for lid, base, text, emo, seed in L:
    if os.path.exists(f"v/raw_{lid}.wav"): continue
    t=time.time(); torch.manual_seed(seed)
    w, sr = m.generate_voice_design(text=text, instruct=base+emo, language="English")
    sf.write(f"v/raw_{lid}.wav", np.asarray(w[0], dtype=np.float32), sr); print(lid, round(len(w[0])/sr,2), int(time.time()-t), flush=True)
print("ALLDONE", flush=True)
