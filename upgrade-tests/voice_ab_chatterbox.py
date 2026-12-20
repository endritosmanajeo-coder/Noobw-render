# A/B voice test, part 2: Chatterbox-Turbo (MIT) cloning OUR OWN synthetic voices, with paralinguistic tags; 3 takes, whisper-checked
import torch, numpy as np, soundfile as sf, scipy.signal as ss, glob
from chatterbox.tts_turbo import ChatterboxTurboTTS
import librosa, chatterbox.tts_turbo as _tt
_rs = librosa.resample
def _resample32(*a, **k): return _rs(*a, **k).astype(np.float32)      # this librosa/soxr returns float64 -> the tokenizer wants float32
_tt.librosa.resample = _resample32
_ld = librosa.load
def _load32(*a, **k): w, sr = _ld(*a, **k); return w.astype(np.float32), sr
_tt.librosa.load = _load32
from faster_whisper import WhisperModel
torch.set_num_threads(2)
ck = glob.glob('/root/.cache/huggingface/hub/models--ResembleAI--chatterbox-turbo/snapshots/*')[0]
tts = ChatterboxTurboTTS.from_local(ck, 'cpu'); wm = WhisperModel('base.en', device='cpu', compute_type='int8')
# narrator reference = our own narrator voice (Qwen3, seed 21) from tonight's episode: two long lines joined
r1, sr1 = sf.read('/home/claude/p21/v/raw_10.wav'); r2, _ = sf.read('/home/claude/p21/v/raw_01.wav')
sf.write('out/n_ref.wav', np.concatenate([r1, np.zeros(int(0.3 * sr1)), r2]).astype(np.float32), sr1, subtype='PCM_16')
L = [("c1", 'out/n_ref.wav', "[sigh] She couldn't even climb the stairs anymore.", "She couldn't even climb the stairs anymore."),
     ("c2", 'out/gm_ref.wav', "[sniff] I wish I could dance again... just once.", "I wish I could dance again just once."),
     ("c3", 'out/n_ref.wav', "[gasp] Suddenly, she was little. And I was ninety.", "Suddenly she was little and I was ninety.")]
def norm(s): return set(''.join(c if c.isalnum() or c == ' ' else ' ' for c in s.lower()).split())
cur = None
import os
for lid, ref, text, plain in L:
    if os.path.exists(f'out/{lid}.wav'): continue
    if ref != cur: tts.prepare_conditionals(ref); cur = ref
    best = None
    for k in range(3):
        torch.manual_seed(11 + k); w = tts.generate(text); a = w.squeeze().cpu().numpy().astype(np.float32)
        segs, _ = wm.transcribe(ss.resample_poly(a, 16000, tts.sr).astype(np.float32)); h = ' '.join(s.text for s in segs)
        ok = len(norm(h) ^ norm(plain)) <= 1; print(lid, k, repr(h), ok, round(len(a) / tts.sr, 2), flush=True)
        if best is None or ok: best = a
        if ok: break
    sf.write(f'out/{lid}.wav', best, tts.sr)
print("CB_DONE", flush=True)
