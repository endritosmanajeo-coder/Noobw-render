import torch, numpy as np, soundfile as sf, os, scipy.signal as ss
from qwen_tts import Qwen3TTSModel
from faster_whisper import WhisperModel
torch.set_num_threads(1)
N = ("An energetic young American male storyteller in his early twenties, bright clear voice, very expressive and playful, "
     "like a popular Roblox story YouTuber narrating to friends. Quick pacing, dramatic little pauses, natural, warm, not robotic. ")
ZE = "A nervous, nerdy 11-year-old American boy with glasses energy, talks fast, curious, a little scared but brave. "
AT = "A deep, smooth, overly polite old-fashioned elevator operator, slow and calm, unsettling, like a hotel butler. "
MO = "A warm American mom in her thirties, but strangely flat and too calm, smiling while she talks. "
L = [
("01",N,"In my building, there are twelve floors. And you never, ever press thirteen.","Mysterious hook, quick, uneasy.",21),
("02",N,"There's no button for it. But at night, a thirteenth button lights up by itself.","Creepy, quick, intriguing.",21),
("03",ZE,"Noob, it's glowing. I'm pressing it.","Nervous but excited, fast.",9),
("04",N,"My neighbor Zeke pressed it before I could stop him.","Panicked, quick.",21),
("05",N,"The elevator went up. And up. And up.","Tense, building.",21),
("06",AT,"Floor thirteen. Welcome home.","Slow, smooth, polite, unsettling.",7),
("07",N,"It looked exactly like our floor. Same hallway. Same doors.","Confused, uneasy.",21),
("08",N,"But every door had my name on it.","Terrified whisper.",21),
("09",ZE,"Noob, the stairs only go up!","Panicking, shouting.",9),
("10",N,"We ran back into the elevator and smashed floor one.","Fast, panicked.",21),
("11",N,"The doors opened. Mom was waiting. Smiling.","Relieved, then uneasy.",21),
("12",MO,"Welcome home, sweetie.","Warm but strangely flat and too calm.",13),
("13",N,"That's when I counted the buttons.","Slow realisation, whisper.",21),
("14",N,"There were thirteen.","Chilling whisper.",21),
("15",N,"Would you press it?","Quiet, direct to the viewer.",21)]
m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.bfloat16)
wm = WhisperModel('small.en', device='cpu', compute_type='int8')
norm = lambda s: ''.join(ch for ch in s.lower().replace('millers', 'millers').replace('-', ' ') if ch.isalnum() or ch == ' ').split()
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
