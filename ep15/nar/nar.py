import torch, numpy as np, soundfile as sf
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(8)
NAR = ("A middle-aged American man with a very deep, calm, velvety storyteller voice, like a mysterious late-night radio narrator telling a creepy bedtime story. "
       "Slow, soft, close to the microphone, almost a whisper, with dramatic pauses. ")
T = "In this town... everyone smiles. All the time. Except at three thirty-three."
m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.bfloat16)
for s in (7, 11):
    torch.manual_seed(s); w, sr = m.generate_voice_design(text=T, instruct=NAR+"Calm, eerie, mysterious.", language="English")
    sf.write(f"nar_{s}.wav", np.asarray(w[0], dtype=np.float32), sr)
print("done")
