# fixvoice.py - 23 Dec 2026: one person keeps one voice. A take of our own invented voice is the model for all other lines (Qwen3-TTS Base 0.6B, own CPU).
#   Never with the voice of a real person: only takes made with VoiceDesign (our own invented people) may be used as a model.
#   import fixvoice; fv = fixvoice.Fix('take.wav', 'words of the take'); x, sr = fv.say('new words', seed=1)
import os, time, warnings; warnings.filterwarnings('ignore')
import numpy as np
MODEL = os.environ.get('QBASE', '/dev/shm/qbase')
class Fix:
    _m = None
    def __init__(s, wav, text, model=MODEL):
        import torch; from qwen_tts import Qwen3TTSModel; torch.set_num_threads(2)
        if Fix._m is None: Fix._m = Qwen3TTSModel.from_pretrained(model, device_map='cpu', dtype=torch.bfloat16)
        s.p = Fix._m.create_voice_clone_prompt(ref_audio=wav, ref_text=text)
    def say(s, text, seed=1, **kw):
        import torch; torch.manual_seed(seed); w, sr = Fix._m.generate_voice_clone(text=text, language='English', voice_clone_prompt=s.p, **{**dict(max_new_tokens=330), **kw}); return np.asarray(w[0], np.float32), sr
