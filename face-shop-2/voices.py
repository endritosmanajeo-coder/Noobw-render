import torch, numpy as np, soundfile as sf, os, scipy.signal as ss
from qwen_tts import Qwen3TTSModel
from faster_whisper import WhisperModel
torch.set_num_threads(2)
N = ("An energetic young American male storyteller in his early twenties, bright clear voice, very expressive and playful, "
     "like a popular Roblox story YouTuber narrating to friends. Quick pacing, dramatic little pauses, natural, warm, not robotic. ")
G = "A warm old American grandfather around 75 years old, soft, slightly raspy, trembling voice, quiet and heavy with memories. "
DS = "A laid-back, chill 12-year-old American boy, unimpressed, slow and dry, slightly sarcastic. "
LY = "A sweet, bubbly 9-year-old American girl with a high bright voice, very excited, giggly and fast. "
L = [
("01",N,"I'm wearing someone else's face. And tonight, I found out whose.","Mysterious hook, intense, quick.",21),
("02",N,"My reflection started blinking... a second late.","Creepy whisper.",21),
("03",N,"Grandpa's old school photo. Class of 1966.","Curious, quick.",21),
("04",N,"The boy in the middle had my face.","Shocked whisper.",21),
("05",G,"I was going to tell you on your birthday.","Sad, guilty, gentle.",3),
("06",N,"Grandpa gave me his face, so the Face Man wouldn't take mine.","Emotional realisation.",21),
("07",N,"Which means Grandpa has been wearing a fake one for a year.","Slow, heartbroken.",21),
("08",G,"It's okay, Noob W. I don't need a face to love you.","Warm, loving, trembling.",3),
("09",N,"Then the lights went out.","Sudden, scared whisper.",21),
("10",N,"He wanted my real face back. The freckles one.","Tense, fast.",21),
("11",N,"So I had one idea. A really dumb one.","Determined, a bit funny.",21),
("12",DS,"Bro, that's the worst plan ever.","Dry, unimpressed.",14),
("13",LY,"I'm in!","Excited, brave.",5),
("14",N,"Rule one: never give the Face Man a face.","Serious, firm.",21),
("15",N,"So I gave him mine.","Bold, dramatic.",21),
("16",N,"And every face on his body let go.","Epic, awed.",21),
("17",LY,"My face! It's my real face!","Overjoyed, squealing.",5),
("18",N,"Everyone got their old face back.","Happy, relieved.",21),
("19",N,"Everyone except Grandpa.","Sad, quiet.",21),
("20",N,"Because his face is still on me.","Emotional, quiet.",21),
("21",N,"And the Face Man finally had a face of his own.","Slow, eerie.",21),
("22",N,"Mine.","Whispered, chilling.",21),
("23",N,"He waved at me. With my smile.","Creepy, slow.",21),
("24",N,"Now there's a giant in this town who remembers my tenth birthday better than I do.","Eerie, final, slow at the end.",21)]
m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.bfloat16)
wm = WhisperModel('small.en', device='cpu', compute_type='int8')
norm = lambda s: ''.join(ch for ch in s.lower().replace('1966', 'nineteen sixty six') if ch.isalnum() or ch == ' ').split()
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
