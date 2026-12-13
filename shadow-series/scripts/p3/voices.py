import torch, numpy as np, soundfile as sf, os, time
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(2)
N = ("An energetic young American male storyteller in his early twenties, bright clear voice, very expressive and playful, "
     "like a popular Roblox story YouTuber narrating to friends. Quick pacing, dramatic little pauses, natural, warm, not robotic. ")
M = ("An ancient, enormous shadow creature. Very deep, slow, rumbling, calm and intelligent voice, gentle but terrifying, "
     "like a giant speaking from inside a cave. Each word heavy and deliberate. ")
G = "A warm old American grandfather around 75 years old, soft, slightly raspy, trembling voice, quiet and heavy with memories. "
B = "A cocky, bratty 12-year-old American boy, loud and accusing, show-off energy, a bit nasally. "
L = [("01",N,"At noon, the clock struck thirteen... and every shadow in town ran away.","Eerie then shocked and fast on ran away.",21),
     ("02",N,"Every shadow. Except mine.","Slow, quiet, ominous.",21),
     ("03",B,"Your monster did this!","Angry, pointing, shouting at him.",11),
     ("04",N,"It wasn't him!","Desperate, defending, loud.",21),
     ("05",G,"It was me. Sixty years ago... I made a deal with that clock.","Quiet, guilty, heavy.",3),
     ("06",G,"I wanted the strongest shadow in town.","Ashamed, a sad little laugh.",3),
     ("07",G,"The price? One day, the clock takes every shadow back.","Grave, slow, warning.",3),
     ("08",G,"So I hid mine... inside yours.","Whispered confession, sorry.",3),
     ("09",N,"That's why my shadow was always so small.","Stunned realisation, quiet.",21),
     ("10",N,"Then the clock hands started spinning.","Fast, panicked.",21),
     ("11",M,"Boy... it is pulling me in!","Deep, strained, desperate.",5),
     ("12",N,"Not him!","Screaming, brave, determined.",21),
     ("13",N,"The hands stopped at thirteen.","Hushed, terrified.",21),
     ("14",N,"And my feet... started turning into shadow.","Horrified whisper.",21),
     ("15",N,"Then take ME instead.","Brave, trembling, final, strong stress on ME.",21)]
m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.bfloat16); print("loaded", flush=True)
for lid, base, text, emo, seed in L:
    if os.path.exists(f"v/raw_{lid}.wav"): continue
    t=time.time(); torch.manual_seed(seed)
    w, sr = m.generate_voice_design(text=text, instruct=base+emo, language="English")
    sf.write(f"v/raw_{lid}.wav", np.asarray(w[0], dtype=np.float32), sr); print(lid, round(len(w[0])/sr,2), int(time.time()-t), flush=True)
print("ALLDONE", flush=True)
