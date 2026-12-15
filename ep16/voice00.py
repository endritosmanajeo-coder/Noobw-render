import torch, numpy as np, soundfile as sf
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(8)
NOOB = ("A 13-year-old American boy talking casually to his friend while gaming. Natural, relaxed, conversational, like real everyday speech, "
        "not acting, not announcing. Warm, clear voice, playful and confident, a little cheeky. ")
NARR = NOOB + "Now he is telling a mysterious story, slowly, close to the microphone, with short dramatic pauses. "
m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.bfloat16)
torch.manual_seed(7); w, sr = m.generate_voice_design(text="In this town, a color disappears every day. Tomorrow, it's yellow... and I'm yellow.", instruct=NARR+"Quiet, serious, a little scared.", language="English")
sf.write("lines/00.wav", np.asarray(w[0], dtype=np.float32), sr); print("00new", round(len(w[0])/sr, 2))
