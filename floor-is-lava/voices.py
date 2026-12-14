import torch, numpy as np, soundfile as sf, os, scipy.signal as ss
from qwen_tts import Qwen3TTSModel
from faster_whisper import WhisperModel
torch.set_num_threads(2)
N = ("An energetic young American male storyteller in his early twenties, bright clear voice, very expressive and playful, "
     "like a popular Roblox story YouTuber narrating to friends. Quick pacing, dramatic little pauses, natural, warm, not robotic. ")
G = "A warm old American grandfather around 75 years old, soft, slightly raspy, trembling voice, quiet and heavy with memories. "
DS = "A laid-back, chill 12-year-old American boy, unimpressed, slow and dry, slightly sarcastic. "
LY = "A sweet, bubbly 9-year-old American girl with a high bright voice, very excited, giggly and fast. "
MY = "A smooth, overly cheerful middle-aged American town mayor, fake friendly, sing-song, slightly too calm. "
B = "A cocky, bratty 13-year-old American boy, loud and mocking, show-off energy. "
L = [
("01",N,"In this town, the floor turns to lava every day at noon.","Mysterious hook, intriguing, quick.",21),
("02",N,"Nobody knows who made the rule.","Lower, creepy.",21),
("03",N,"At eleven fifty-nine, everybody climbs.","Fast, urgent.",21),
("04",MY,"One minute, everybody! Get up high!","Cheerful, loud, through a megaphone.",7),
("05",N,"Our new neighbor thought it was a joke.","Casual, a bit worried.",21),
("06",B,"Lava? It's just a game, bro.","Mocking, laughing.",9),
("07",N,"Noon.","Whispered, tense.",21),
("08",N,"The street started glowing.","Scared whisper.",21),
("09",N,"He touched the floor with one shoe.","Tense, slow.",21),
("10",N,"And then he wasn't there anymore.","Shocked, quiet.",21),
("11",LY,"Where did he go?!","Panicked, shouting.",5),
("12",N,"That's when I noticed. The lava was breathing.","Creepy realisation.",21),
("13",N,"In, and out. Like something asleep.","Slow, whispered.",21),
("14",N,"Then the cracks opened.","Scared, fast.",21),
("15",N,"They weren't cracks. They were eyelids.","Horrified whisper.",21),
("16",G,"Don't look at it, Noob W! Never look it in the eye!","Shouting, desperate, old man.",3),
("17",N,"I looked.","Quiet, guilty.",21),
("18",N,"Our town isn't built on the ground.","Slow, ominous.",21),
("19",N,"It's built on his back.","Chilling whisper.",21),
("20",N,"And noon is when he wakes up hungry.","Dark, fast.",21),
("21",N,"Today, he woke up twice.","Terrified whisper, final.",21)]
m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.bfloat16)
wm = WhisperModel('small.en', device='cpu', compute_type='int8')
norm = lambda s: ''.join(ch for ch in s.lower().replace('11:59', 'eleven fifty nine').replace('-', ' ') if ch.isalnum() or ch == ' ').split()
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
