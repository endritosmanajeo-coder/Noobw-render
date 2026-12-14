import torch, numpy as np, soundfile as sf, os, scipy.signal as ss
from qwen_tts import Qwen3TTSModel
from faster_whisper import WhisperModel
torch.set_num_threads(2)
N = ("An energetic young American male storyteller in his early twenties, bright clear voice, very expressive and playful, "
     "like a popular Roblox story YouTuber narrating to friends. Quick pacing, dramatic little pauses, natural, warm, not robotic. ")
LEO = "A sweet, excited 7-year-old American boy with a small high voice, innocent, breathy and fast. "
L = [
("01",N,"In this town, if you hear sleigh bells at night, never look out the window.","Mysterious hook, quick, a little scared.",21),
("02",N,"Every curtain is sewn shut. And every snowman faces the wall.","Creepy, quick.",21),
("03",LEO,"Noob! Sleigh bells! It's Santa!","Over-excited, shouting with joy.",5),
("04",N,"My little brother pulled the curtain.","Tense, fast.",21),
("05",N,"And something with a face made of bells looked back.","Horrified whisper.",21),
("06",N,"Every time it rings, it comes closer.","Ominous, steady.",21),
("07",N,"Ring. The end of our street.","Tense whisper.",21),
("08",N,"Ring. Our front door.","Scared whisper, faster.",21),
("09",LEO,"Noob... it's inside.","Terrified tiny whisper.",5),
("10",N,"I pushed Leo against the wall. Just like the snowmen.","Urgent, quick.",21),
("11",N,"Don't look at it. Look at me.","Gentle, protective, trembling.",21),
("12",N,"The bells stopped. Right behind us.","Terrified whisper.",21),
("13",N,"It reached for Leo. So I turned around.","Brave, sad, slow.",21),
("14",N,"That's why the snowmen face the wall. They're the kids who looked.","Chilling realisation.",21),
("15",N,"This morning, there's a new one in our yard. Wearing my headphones.","Sad, quiet, eerie.",21),
("16",LEO,"If you hear the bells tonight... don't look.","Sad, serious little whisper.",5)]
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
