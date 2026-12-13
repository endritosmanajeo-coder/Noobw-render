import torch, numpy as np, soundfile as sf, os, time
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(2)
N = ("An energetic young American male storyteller in his early twenties, bright clear voice, very expressive and playful, "
     "like a popular Roblox story YouTuber narrating to friends. Quick pacing, dramatic little pauses, natural, warm, not robotic. ")
M = ("An ancient, enormous shadow creature. Very deep, slow, rumbling, calm and intelligent voice, gentle but terrifying, "
     "like a giant speaking from inside a cave. Each word heavy and deliberate. ")
G = "A warm old American grandfather around 75 years old, soft, slightly raspy, trembling voice, quiet and heavy with memories. "
L = [("01",N,"My shadow is a monster. And it kneels... to ME.","Shocked and amazed, building to a punch on the last word.",21),
     ("02",N,"In this town, your shadow decides your power.","Mysterious and confident, like telling a secret.",21),
     ("03",N,"Dragon shadow, fire. Wolf shadow, speed.","Fast and punchy, excited.",21),
     ("04",N,"Mine used to be the smallest in town.","A little sad, self-mocking, quieter.",21),
     ("05",N,"Now the dragon kid can't even light a candle near me.","Smug and funny, grinning.",21),
     ("06",N,"That night, I finally asked it...","Quiet, nervous, slowing down.",21),
     ("07",N,"Why me?","Small, scared whisper, curious.",21),
     ("08",M,"Because you are HIS blood.","Slow, deep, ancient, gentle, strong stress on HIS.",5),
     ("09",N,"His? Whose?","Confused and alarmed, quick.",21),
     ("10",N,"Then Grandpa walked into the square... and froze.","Tense, building suspense.",21),
     ("11",G,"So... you found him.","Quiet, shaken, almost a whisper, with a long pause after So.",3),
     ("12",N,"That's when I saw it.","Hushed, creeped out, slow.",21),
     ("13",N,"Under the streetlight... Grandpa has no shadow.","Whispered horror, slow, chilling, the last words almost breathless.",21)]
m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.bfloat16); print("loaded", flush=True)
for lid, base, text, emo, seed in L:
    if os.path.exists(f"v/raw_{lid}.wav"): continue
    t=time.time(); torch.manual_seed(seed)
    w, sr = m.generate_voice_design(text=text, instruct=base+emo, language="English")
    sf.write(f"v/raw_{lid}.wav", np.asarray(w[0], dtype=np.float32), sr); print(lid, round(len(w[0])/sr,2), int(time.time()-t), flush=True)
print("ALLDONE", flush=True)
