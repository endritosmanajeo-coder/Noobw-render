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
("01",N,"In this town, when the streetlights flicker, you don't blink.","Hushed, urgent warning.",21),
("02",N,"Because every time you blink, he gets closer.","Creepy, slow, uneasy.",21),
("03",N,"Our neighbour's dog blinked. They only found the leash.","Quiet, sad dread.",21),
("04",N,"Me? I blink all the time. I can't help it.","Nervous, a little embarrassed.",21),
("05",N,"Mom said: if the lights flicker, hold your sister's hand and don't blink.","Serious, remembering a warning.",21),
("06",N,"Then one night, walking home, the lights started flickering.","Tense, getting scared.",21),
("07",N,"My sister blinked.","Sudden fear, short.",21),
("08",N,"And he was right behind her.","Terrified whisper.",21),
("09",N,"So I covered her eyes with my hands.","Brave, fast, protective.",21),
("10",N,"And I kept mine open, until my tears froze.","Straining, emotional, shaking.",21),
("11",N,"But I couldn't hold them anymore.","Breaking, desperate.",21),
("12",N,"So I closed them. And I never opened them again.","Calm, final decision.",21),
("13",N,"Because you can't blink if your eyes never open.","Slow realization, quiet.",21),
("14",N,"I haven't opened them since. My sister says he's still outside my window.","Soft, eerie, sad.",21),
("15",N,"Waiting for me to blink.","Chilling whisper.",21)]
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
