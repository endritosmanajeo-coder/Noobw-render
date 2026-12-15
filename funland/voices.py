import torch, numpy as np, soundfile as sf, os, scipy.signal as ss
from qwen_tts import Qwen3TTSModel
from faster_whisper import WhisperModel
torch.set_num_threads(2)
N = ("An energetic young American male storyteller in his early twenties, bright clear voice, very expressive and playful, "
     "like a popular Roblox story YouTuber narrating to friends. Quick pacing, dramatic little pauses, natural, warm, not robotic. ")
G = "A warm old American grandfather around 75 years old, soft, slightly raspy, trembling voice, quiet and heavy with memories. "
DS = "A laid-back, chill 12-year-old American boy, unimpressed, slow and dry, slightly sarcastic. "
LY = "A sweet, bubbly 9-year-old American girl with a high bright voice, very excited, giggly and fast. "
AN = "A cheerful old-fashioned carnival announcer speaking over a park loudspeaker, slow, smiling, warm but slightly sinister. "
ZK = "A hyperactive 10-year-old American boy, super fast, squeaky and excited. "
MX = "A spoiled rich 12-year-old American boy, posh, bored and arrogant. "
IV = "A shy nervous 10-year-old American girl, quiet, trembling and worried. "
L = [
("01",N,"In this theme park, every ride is free.","Inviting hook, a little mysterious, quick.",21),
("02",N,"Leaving is what costs you.","Low, creepy.",21),
("03",N,"Funland opened overnight. Nobody saw it get built.","Curious, quick.",21),
("04",ZK,"Free rides! Let's go, let's go, let's go!","Screaming with excitement.",4),
("05",MX,"Free? Finally, something worth my time.","Arrogant, bored.",8),
("06",IV,"Guys... why is the mascot staring at us?","Scared whisper.",6),
("07",N,"That's Mr. Grins. He waves at everyone.","Casual, slightly uneasy.",21),
("08",N,"Every ride you go on, your wristband turns a little more red.","Ominous, steady.",21),
("09",AN,"Welcome to Funland! Please enjoy every ride. Forever.","Cheerful announcer, slow on forever.",11),
("10",N,"Zip rode the rollercoaster eleven times.","Fast, funny.",21),
("11",N,"When the car came back, the seat was empty.","Shocked whisper.",21),
("12",IV,"Where's Zip?!","Panicked, crying out.",6),
("13",N,"Max won the giant teddy bear.","Casual.",21),
("14",N,"The teddy bear won Max.","Dark, deadpan.",21),
("15",N,"Then the music changed.","Tense whisper.",21),
("16",AN,"Funland is now closed. Please remain in the park.","Calm, sinister announcer.",11),
("17",N,"We ran for the gate. There was no gate.","Breathless, panicked.",21),
("18",N,"Only Mr. Grins. And he was taller than before.","Terrified whisper.",21),
("19",N,"Every ride made him bigger.","Realisation, scared.",21),
("20",IV,"Noob W... your wristband.","Trembling whisper.",6),
("21",N,"Mine was red. Completely red.","Horrified.",21),
("22",N,"Then I saw it. The Ferris wheel wasn't a wheel.","Slow, building dread.",21),
("23",N,"It was a mouth.","Whispered, chilling.",21),
("24",N,"And it started to turn.","Terrified, final.",21),
("25",AN,"Thank you for visiting Funland. Every ride is free!","Cheerful announcer, creepy.",11)]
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
