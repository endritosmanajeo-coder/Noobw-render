# A/B voice test, part 1: our CURRENT voice (Qwen3-TTS VoiceDesign + whisper check), same as every episode so far
import torch, numpy as np, soundfile as sf, scipy.signal as ss
from qwen_tts import Qwen3TTSModel
from faster_whisper import WhisperModel
torch.set_num_threads(2)
N = ("An energetic young American male storyteller in his early twenties, bright clear voice, very expressive and playful, "
     "like a popular Roblox story YouTuber narrating to friends. Quick pacing, dramatic little pauses, natural, warm, not robotic. ")
GM = "A sweet, very old grandmother, soft warm crackly voice, gentle and loving. "
L = [("q1", N, "She couldn't even climb the stairs anymore.", "Heartbroken, quiet, sad.", 21),
     ("q2", GM, "I wish I could dance again. Just once.", "Warm, nostalgic, a little teary.", 7),
     ("q3", N, "Suddenly, she was little. And I was ninety.", "Shocked, breathless wonder.", 21),
     ("gm_ref", GM, "Oh sweetheart, come here and sit with me. When I was your age, I danced every Saturday night under the string lights.", "Warm, gentle, smiling.", 7)]
m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.bfloat16)
wm = WhisperModel('small.en', device='cpu', compute_type='int8')
def norm(s): return set(''.join(c if c.isalnum() or c == ' ' else ' ' for c in s.lower()).split())
for lid, base, text, emo, seed in L:
    best = None
    for sd in (seed, seed + 1, seed + 2):
        torch.manual_seed(sd); w, sr = m.generate_voice_design(text=text, instruct=base + emo, language="English"); a = np.asarray(w[0], dtype=np.float32)
        segs, _ = wm.transcribe(ss.resample_poly(a, 16000, sr).astype(np.float32)); h = ' '.join(s.text for s in segs)
        ok = len(norm(h) ^ norm(text)) <= 1; print(lid, sd, repr(h), ok, flush=True)
        if best is None or ok: best = a
        if ok: break
    sf.write(f"out/{lid}.wav", best, sr)
print("QWEN_DONE", flush=True)
