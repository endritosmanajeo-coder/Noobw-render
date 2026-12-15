import torch, numpy as np, soundfile as sf, os, scipy.signal as ss
from qwen_tts import Qwen3TTSModel
from faster_whisper import WhisperModel
torch.set_num_threads(2)
N = ("An energetic young American male storyteller in his early twenties, bright clear voice, very expressive and playful, "
     "like a popular Roblox story YouTuber narrating to friends. Quick pacing, dramatic little pauses, natural, warm, not robotic. ")
OL = "A cocky, loud 9-year-old American boy, cheeky and confident, fast talker. "
OW = "A 9-year-old American boy whispering in an empty, hollow, eerie sing-song way, slow and creepy. "
TH = "An ancient, dry, breathy whisper of a tall creature, very slow, stretched words, unsettling. "
L = [
("01",N,"In this town, on Christmas Eve, you keep your eyes closed until morning.","Mysterious hook, quick, a little scared.",21),
("02",N,"Parents check every bed twice. Even the dog sleeps blindfolded.","Creepy, quick.",21),
("03",OL,"That's the dumbest rule ever. I'm staying up to see Santa.","Cocky, laughing.",9),
("04",N,"My cousin Ollie was sleeping over.","Uneasy, quick.",21),
("05",N,"At midnight, the door creaked open.","Tense whisper.",21),
("06",N,"Something tall, holding a lantern, leaned over every bed.","Horrified whisper.",21),
("07",TH,"Asleep... asleep...","Slow, creepy whisper.",11),
("08",N,"It stopped at Ollie's bed.","Terrified whisper.",21),
("09",TH,"Awake.","Slow, creepy whisper, pleased.",11),
("10",N,"In the morning, Ollie's bed was empty. Just a tiny green hat on the pillow.","Sad, shocked.",21),
("11",N,"That's when I understood. Santa's elves aren't elves.","Slow realisation.",21),
("12",N,"They're the kids who opened their eyes.","Chilling whisper.",21),
("13",N,"Tonight, the door creaked again. And I heard a voice I knew.","Scared, slow.",21),
("14",OW,"Noob... are you asleep?","Hollow, creepy whisper.",9),
("15",N,"Keep your eyes closed.","Terrified whisper.",21)]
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
