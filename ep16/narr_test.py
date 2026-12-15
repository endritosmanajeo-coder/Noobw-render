import torch, numpy as np, soundfile as sf
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(2)
T = "In this town... a color disappears every day."
V = {"A_soft_nostalgic": "A soft, calm, slightly distant young adult male narrator, like someone quietly remembering an old childhood video game world. Nostalgic, dreamy, subtly mysterious, gentle, slightly melancholic.",
     "B_smooth_viral": "A young adult American man narrating a viral short story video. Medium-low pitch, smooth, slightly deep, clear and pleasant, confident and casual, crisp pronunciation.",
     "C_deep_warm": "A deep, warm, resonant American male narrator in his thirties, smooth and confident, calm and clear, like a popular YouTube story narrator, slight intrigue.",
     "D_creepy_calm": "A calm, quiet, low male voice telling a creepy story late at night, close to the microphone, slow and unsettlingly gentle, like a liminal-space horror narrator."}
m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.bfloat16)
import os
for k, d in V.items():
    if os.path.exists(f"narr_test/{k}.wav"): continue
    torch.manual_seed(7); w, sr = m.generate_voice_design(text=T, instruct=d, language="English"); sf.write(f"narr_test/{k}.wav", np.asarray(w[0], dtype=np.float32), sr); print(k, flush=True)
