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
L = [
("01",N,"In this town, never stare at your reflection.","Quiet urgent warning, hushed.",21),
("02",N,"Because sometimes, it stares back longer.","Creepy, slow, uneasy.",21),
("03",N,"Mine started moving late.","Puzzled, a little nervous.",21),
("04",N,"Then it stopped copying me.","Unsettled, slower.",21),
("05",N,"It was crying.","Soft, shocked, sad.",21),
("06",N,"It wrote on the glass. Help me.","Whispered, chills.",21),
("07",N,"Everyone said: never touch a mirror.","Serious, fearful warning.",21),
("08",N,"Then, behind it, something smiled.","Cold dread, slow whisper.",21),
("09",N,"So I touched the glass anyway.","Brave, quiet decision.",21),
("10",N,"And suddenly, I was on the other side.","Shocked, breathless.",21),
("11",N,"Outside, every sign could finally be read.","Slow realization, eerie wonder.",21),
("12",N,"Because the real me was never the one you were watching.","Calm, chilling reveal, almost a whisper.",21),
("13",N,"Are you sure you are the real one?","Warm but unsettling, sincere, to the listener.",21)]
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
