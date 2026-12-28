# say.py - Noob W tells the whole story in one breath (one voice, one flow), several takes; the best one is cut into lines later
import sys, os, time, warnings; warnings.filterwarnings('ignore'); import numpy as np, soundfile as sf, torch
P = '/home/claude/p50'; torch.set_num_threads(2)
KID = "An American boy of about twelve, bright clear young voice, very natural and expressive, like a kid who is a great storyteller. "
A = "In this town, this machine gives you what you'll need tomorrow. On Monday, it gave me an umbrella. On Tuesday, a band-aid. It is never wrong. So every night, the whole town stands in line."
B = "But last night... Mom got a flashlight. Dad got a flashlight. Everybody got a flashlight. And me? I got... sunglasses."
C = "This morning, it was eight o'clock. And it was still dark. So the whole town pointed their flashlights up. And the sky... was breathing. The sun did come up. Something is just standing in front of it."
D_ = "Oh! That's why."
E_ = "And tonight? Everybody got... running shoes."
J = [('A', A, "He tells a strange true story about his town, close to the microphone, calm and mysterious, with a small smile, natural pauses."), ('B', B, "He tells a strange true story, close to the microphone, slower now, quiet, something is wrong, natural pauses between the sentences."), ('C', C, "He tells a scary true story, close to the microphone, very quiet, almost whispering, slow, real fear in his voice, long pauses."), ('D', D_, "He suddenly understands, amazed, quiet and short.")]
from qwen_tts import Qwen3TTSModel; m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.bfloat16); print('loaded', flush=True)
J.append(('E', E_, "He finishes a scary true story, close to the microphone, quiet, a long pause, then slowly the last two words, worried."))
if len(sys.argv) > 2: J = [j for j in J if j[0] in sys.argv[2]]
for k in [int(x) for x in sys.argv[1].split(',')]:
    for n, t, how in J:
        f = f'{P}/v/{n}_{k}.wav'
        if os.path.exists(f): continue
        t1 = time.time(); torch.manual_seed(500 + k); w, sr = m.generate_voice_design(text=t, instruct=KID + how, language="English", max_new_tokens=420); sf.write(f, np.asarray(w[0], dtype=np.float32), sr); print('made', n, k, round(len(w[0]) / sr, 2), 's in', round(time.time() - t1), 's', flush=True)
print('ALLDONE', flush=True)
