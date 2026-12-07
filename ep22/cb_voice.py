import torch, soundfile as sf, numpy as np, sys, os
torch.set_num_threads(4)
_fn = torch.from_numpy
def _fn32(a):
    t = _fn(a); return t.float() if t.dtype == torch.float64 else t
torch.from_numpy = _fn32
_tt = torch.tensor
def _tt32(*a, **k):
    t = _tt(*a, **k); return t.float() if (t.dtype == torch.float64 and 'dtype' not in k) else t
torch.tensor = _tt32
from chatterbox.tts_turbo import ChatterboxTurboTTS
m = ChatterboxTurboTTS.from_pretrained(device="cpu")
for mod in m.__dict__.values():
    pass
import chatterbox.models.voice_encoder.voice_encoder as VE
_vf = VE.VoiceEncoder.forward
VE.VoiceEncoder.forward = lambda self, mels: _vf(self, mels.float())
import chatterbox.models.s3tokenizer.s3tokenizer as S
_orig = S.S3Tokenizer.log_mel_spectrogram
def _lms(self, audio, padding=0):
    if hasattr(self, "_mel_filters"): self._mel_filters = self._mel_filters.float()
    return _orig(self, audio.float() if hasattr(audio, "float") else audio, padding)
S.S3Tokenizer.log_mel_spectrogram = _lms
os.makedirs("cb", exist_ok=True)
L = dict(l.split("|", 1) for l in open("lines.txt").read().strip().split("\n"))
for k in sys.argv[1:]:
    w = m.generate(L[k], audio_prompt_path=os.environ.get("REF","ref_their.wav"))
    sf.write(f"cb/{k}.wav", w.squeeze().cpu().numpy(), m.sr); print(k, round(w.shape[-1]/m.sr, 2), flush=True)
