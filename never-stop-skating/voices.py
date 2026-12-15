import torch, numpy as np, soundfile as sf, os, scipy.signal as ss
from qwen_tts import Qwen3TTSModel
from faster_whisper import WhisperModel
torch.set_num_threads(1)
N = ("An energetic young American male storyteller in his early twenties, bright clear voice, very expressive and playful, "
     "like a popular Roblox story YouTuber narrating to friends. Quick pacing, dramatic little pauses, natural, warm, not robotic. ")
MI = "A bright, sporty, competitive 10-year-old American girl, fast and fearless, laughing, confident. "
MR = "A 10-year-old American girl whispering slowly in a cold, hollow, too-calm voice, eerie and pleased. "
MU = "A 10-year-old American girl screaming for help in panic, desperate, crying out, breathless. "
KP = "A very old, gruff, tired man with a deep crackly voice, slow and flat, like a lighthouse keeper. "
L = [
("01",N,"In this town, on Christmas Day, everyone skates on the frozen lake. And you never, ever stop moving.","Mysterious hook, quick, excited but uneasy.",21),
("02",N,"The ice keeper counts us every hour. And the number is always one more than there are.","Creepy, quick, intriguing.",21),
("03",MI,"Noob! Race you to the island!","Laughing, competitive, shouting.",9),
("04",N,"Mila was the fastest skater in town.","Fond, quick.",21),
("05",N,"Then her lace snapped. And she stopped.","Sudden fear, tense.",21),
("06",N,"Under the ice, her reflection... kept skating.","Horrified whisper.",21),
("07",MR,"My turn.","Slow, creepy, pleased whisper.",11),
("08",N,"Mila stood up, smiled, and skated away like nothing happened.","Confused, uneasy.",21),
("09",N,"But under the ice, someone was banging.","Terrified whisper.",21),
("10",MU,"Noob! That's not me!","Panicked scream for help.",9),
("11",N,"I ran to the keeper. He didn't even look up.","Panicked, fast.",21),
("12",KP,"Forty one.","Flat, tired, old.",5),
("13",N,"Now I've been skating for hours. My legs are shaking.","Exhausted, scared.",21),
("14",N,"And my reflection is already slowing down. Waiting.","Chilling whisper.",21),
("15",N,"Would you stop?","Quiet, direct to the viewer.",21)]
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
