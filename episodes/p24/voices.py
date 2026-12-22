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
GIRL = "A sweet 6-year-old American girl, small soft voice, a little sad and brave, gentle. "
L = [
("01",N,"Rain erases people here.","Quiet urgent warning, hushed.",21),
("02",N,"One drop takes a finger. A storm takes everything.","Serious, haunting fear.",21),
("03",N,"That's why everyone carries an umbrella. Even indoors.","Nervous, careful explanation.",21),
("04",N,"And nobody looks up at the clouds.","Creepy whisper, uneasy.",21),
("05",N,"Today, I found a girl without one.","Gentle, sudden concern.",21),
("06",GIRL,"Nobody remembers what my mommy looked like.","Small, broken sadness.",7),
("07",N,"She was drawing a woman on the pavement. Over and over.","Tender, confused sympathy.",21),
("08",N,"Then the cloud smiled.","Cold dread, slow whisper.",21),
("09",N,"It started pouring. My umbrella barely covered her.","Frantic, protective panic.",21),
("10",N,"So I stayed outside it.","Brave, quiet decision.",21),
("11",N,"My fingers went first. Then my arm. Then my face.","Trembling, fading, scared but brave.",21),
("12",N,"I thought nobody would ever remember me.","Lonely, fading sadness, almost a whisper.",21),
("13",N,"Then I felt something drawing my fingers back.","Surprised, hopeful wonder.",21),
("14",GIRL,"Mommy taught me how to draw people home.","Proud, gentle, reassuring.",7),
("15",N,"And her drawing on the pavement... blinked.","Amazed whisper, chills.",21),
("16",N,"Could you draw someone you love from memory?","Warm, thoughtful, sincere, to the listener.",21)]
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
