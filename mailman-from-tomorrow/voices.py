import torch, numpy as np, soundfile as sf, os, scipy.signal as ss
from qwen_tts import Qwen3TTSModel
from faster_whisper import WhisperModel
torch.set_num_threads(2)
N = ("An energetic young American male storyteller in his early twenties, bright clear voice, very expressive and playful, "
     "like a popular Roblox story YouTuber narrating to friends. Quick pacing, dramatic little pauses, natural, warm, not robotic. ")
KA = "A friendly, cheeky, energetic 11-year-old American boy, warm and funny, the best friend type. "
KW = "A terrified 11-year-old American boy whispering desperately through a closed door, shaking, breathless, begging. "
MM = "A very deep, dry, hollow, papery old voice, slow, calm and polite, like a whisper echoing from inside a metal box. "
L = [
("01",N,"In this town, the mail comes from tomorrow.","Mysterious hook, quick, intriguing.",21),
("02",N,"The mailman has no face. Just a slot. And my letters are always in my own handwriting.","Creepy, quick, uneasy.",21),
("03",N,"Today's said: Don't open the door tonight. No matter who it is.","Reading a warning, tense, quick.",21),
("04",N,"At midnight, someone knocked.","Suspense, hushed.",21),
("05",KA,"Noob! It's Kai! Open up, it's freezing out here!","Shouting through a door, cold, banging, urgent.",9),
("06",N,"The letters are never wrong. So I didn't move.","Scared, tense whisper.",21),
("07",KW,"Please, Noob... it's right behind me.","Terrified desperate whisper.",9),
("08",N,"Then... silence.","Hushed, ominous.",21),
("09",N,"In the morning, Kai's footprints came up to my door. And stopped.","Shaken, slow, sad.",21),
("10",MM,"Your turn to write tomorrow's letter.","Slow, polite, unsettling.",7),
("11",N,"That's when I saw inside his slot. Thousands of letters. All in my handwriting.","Horrified realisation, building.",21),
("12",N,"All dated tomorrow. All saying: don't open the door.","Chilling, quick.",21),
("13",N,"I've lived this night a thousand times. Kai never got in. Not once.","Sad, shaking, emotional.",21),
("14",N,"So tonight, I wrote a new letter.","Determined, quiet.",21),
("15",N,"Would you open the door?","Quiet, direct to the viewer.",21)]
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
