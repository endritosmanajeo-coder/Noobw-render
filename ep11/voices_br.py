import torch, numpy as np, soundfile as sf
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(8)
IT = "A dramatic Italian man with a deep, booming, theatrical voice and a very heavy Italian accent, like an epic meme announcer shouting a character's name. Over the top, intense, rhythmic. "
L = [("br_tung", IT, "Tung tung tung tung tung tung tung tung tung SAHUR!", "Chanting rhythmically, building up, shouting the last word."),
     ("br_ele", IT, "Strawberry... ELEFANTEEE!", "Slow dramatic build, then explosive shout."),
     ("br_trala", IT, "Tralalero tralala!", "Sing-song, playful, rhythmic."),
     ("br_noob", "A tiny squeaky cartoon voice with an Italian accent, cute and silly. ", "Noobini!", "Proud and squeaky.")]
m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.bfloat16); print("loaded", flush=True)
for lid, base, text, emo in L:
    torch.manual_seed(7); w, sr = m.generate_voice_design(text=text, instruct=base+emo, language="English"); a = np.asarray(w[0], dtype=np.float32); sf.write(f"lines/{lid}.wav", a, sr); print(lid, round(len(a)/sr, 2), flush=True)
print("ALLDONE", flush=True)
