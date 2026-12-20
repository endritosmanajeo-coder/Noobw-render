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
L = [
("01",N,"Every advent calendar has twenty-four doors. Ours had twenty-five.","Creepy hook, hushed, quick.",21),
("02",N,"Taped to it was a note: one door a day. Never open twenty-five.","Mysterious, quick.",21),
("03",PI,"Noob! Door five has a tooth in it!","Excited and grossed out, giggly.",5),
("04",N,"Door twelve had a key. Door eighteen had a photo of us. Sleeping.","Uneasy, then a creepy whisper on the last word.",21),
("05",N,"And every night, door twenty-five got bigger.","Building dread.",21),
("06",PI,"Noob... it's whispering my name.","Scared little whisper.",5),
("07",N,"Tonight, I woke up. Pip was gone. And door twenty-five was open.","Panicked, breathless.",21),
("08",N,"Inside was another calendar. With twenty-six doors.","Awe and horror, slow.",21),
("09",PI,"Noob! Help me!","Terrified, calling from far away.",5),
("10",N,"And today, someone is opening door twenty-one.","Quiet, chilling, directly to the viewer.",21)]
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
