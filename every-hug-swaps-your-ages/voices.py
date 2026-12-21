import torch, numpy as np, soundfile as sf, os, scipy.signal as ss
from qwen_tts import Qwen3TTSModel
from faster_whisper import WhisperModel
torch.set_num_threads(2)
N = ("An energetic young American male storyteller in his early twenties, bright clear voice, very expressive and playful, "
     "like a popular Roblox story YouTuber narrating to friends. Quick pacing, dramatic little pauses, natural, warm, not robotic. ")
BE = "A cute, excited 7-year-old American boy, little brother, pleading and bouncy, high voice. "
GP = "A very old, gravelly fisherman grandpa, slow, serious and quiet, warning a child. "
MI = "A cute, excited 6-year-old American girl, little sister, bright high voice, giggly and amazed. "
GM = "A frightened old woman neighbour, shaky raspy whisper, urgent, terrified. "
PI = "A cheeky, excited 6-year-old American boy, little brother, high playful voice, a bit mischievous. "
GP = "A very old, gentle grandpa who has not spoken in years, raspy powerful voice. "
KD = "A cheeky 8-year-old American kid, curious. "
OLD = "A very old man in his nineties, a kind American grandfather, soft warm voice, slightly shaky and breathy, slow and emotional. "
GIRL = "A sweet 7-year-old American girl, soft high voice, tender and a little teary, gentle and loving. "
L = [
("01",N,"Every hug swaps your ages.","Hushed, urgent warning, quick and intriguing.",21),
("02",N,"That's why nobody here hugs their grandparents.","Quiet, a little sad.",21),
("03",N,"My grandma was turning ninety tomorrow.","Gentle, warm, a little worried.",21),
("06",N,"Everyone said I'd waste my whole childhood.","Hurt, conflicted, quiet.",21),
("07",N,"But she spent hers taking care of me.","Grateful, emotional realization, soft.",21),
("08",N,"So I hugged her as tight as I could.","Loving, determined, brave.",21),
("09",N,"Suddenly, she was little.","Shocked, breathless wonder.",21),
("10",OLD,"And I was ninety.","Stunned, shaky, slow.",3),
("11",OLD,"Then she showed me an old photo.","Puzzled, curious, slow and gentle.",3),
("12",GIRL,"You were ninety when I found you, too.","Tender, tearful, loving.",5),
("13",OLD,"Who would you give your childhood to?","Emotional, gentle, sincere, asking the listener.",3)]
m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.bfloat16)
wm = WhisperModel('small.en', device='cpu', compute_type='int8')
ONES = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split()
def _n2w(t):
    if t.isdigit():
        n = int(t)
        if n < 20: return ONES[n]
        if n < 100: return {2: 'twenty', 3: 'thirty'}.get(n // 10, t) + ('' if n % 10 == 0 else ' ' + ONES[n % 10])
    return t
def norm(s):
    s = s.lower().replace('-', ' '); out = []
    for w in ''.join(ch if ch.isalnum() or ch == ' ' else ' ' for ch in s).split():
        w = 'ours' if w == 'hours' else w; out += _n2w(w).split()
    return out
for lid, base, text, emo, seed in L:
    if os.path.exists(f"v/raw_{lid}.wav"): continue
    best = None
    for sd in (seed, seed + 1, seed + 2):
        torch.manual_seed(sd); w, sr = m.generate_voice_design(text=text, instruct=base + emo, language="English"); a = np.asarray(w[0], dtype=np.float32)
        segs, _ = wm.transcribe(ss.resample_poly(a, 16000, sr).astype(np.float32)); h = ' '.join(s.text for s in segs)
        ok = len(set(norm(h)) ^ set(norm(text))) <= 1; print(lid, sd, repr(h), ok, flush=True)
        if best is None or ok: best = a
        if ok: break
    sf.write(f"v/raw_{lid}.wav", best, sr)
print("ALLDONE", flush=True)
