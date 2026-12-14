import torch, numpy as np, soundfile as sf, os, scipy.signal as ss
from qwen_tts import Qwen3TTSModel
from faster_whisper import WhisperModel
torch.set_num_threads(2)
N = ("An energetic young American male storyteller in his early twenties, bright clear voice, very expressive and playful, "
     "like a popular Roblox story YouTuber narrating to friends. Quick pacing, dramatic little pauses, natural, warm, not robotic. ")
RX = "A loud, greedy, spoiled 12-year-old American boy, bossy, smug and over-excited, talks fast. "
PP = "A small sweet 7-year-old American girl, soft and cute, nervous and worried. "
NV = "A calm, quiet, mysterious 11-year-old American girl, low soft serious voice, eerie and very calm. "
WR = "An ancient, dry, crinkly, breathy whisper, like a voice made of old paper, very slow and unsettling. "
L = [
("01",N,"In this town, every present you open makes someone disappear.","Inviting hook, mysterious, quick.",21),
("02",N,"And nobody stops opening them.","Low, creepy.",21),
("03",N,"Every night, new presents appear under the big tree. With our names on them.","Curious, quick.",21),
("04",RX,"Twelve presents! All mine! Nobody touch them!","Greedy, shouting with joy.",4),
("05",N,"That's Rex. He opens everything.","Casual, slightly annoyed.",21),
("06",PP,"Rex... the Millers' house just went dark.","Scared, small voice.",6),
("07",N,"Every present Rex opened, another house went dark.","Ominous, steady.",21),
("08",NV,"Stop opening them. You're feeding it.","Calm, serious warning.",8),
("09",N,"That's Nova. She moved here last Christmas. Nobody remembers her moving in.","Uneasy, quick.",21),
("10",NV,"Never open the one with your name on it.","Quiet, deadly serious.",8),
("11",N,"Rex found the one with his name on it.","Dark, quick.",21),
("12",RX,"It's the biggest one yet!","Over-excited, greedy.",4),
("13",N,"Inside was paper. Just paper.","Confused, slow.",21),
("14",N,"Then the paper wrapped him.","Dark, deadpan.",21),
("15",PP,"Rex?! REX!","Panicked, crying out.",6),
("16",N,"Next morning, there was a new present under the tree.","Tense, quiet.",21),
("17",N,"To Pip. From Rex.","Chilling whisper.",21),
("18",N,"That's when we saw it.","Building dread.",21),
("19",N,"The Wrapper.","Terrified whisper.",21),
("20",NV,"Don't move. It hunts the sound of tearing paper.","Urgent whisper.",8),
("21",N,"Then Pip's present started tearing. From the inside.","Horrified, building.",21),
("22",N,"We ran.","Breathless, panicked.",21),
("23",N,"But the biggest present under the tree had my name on it.","Scared, slow.",21),
("24",N,"I didn't open it.","Whisper.",21),
("25",N,"Something inside opened it for me.","Terrified, final.",21),
("26",WR,"Merry Christmas.","Slow, creepy, dry whisper.",11)]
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
