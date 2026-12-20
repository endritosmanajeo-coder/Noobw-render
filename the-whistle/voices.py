import torch, numpy as np, soundfile as sf, os, scipy.signal as ss
from qwen_tts import Qwen3TTSModel
from faster_whisper import WhisperModel
torch.set_num_threads(2)
N = ("An energetic young American male storyteller in his early twenties, bright clear voice, very expressive and playful, "
     "like a popular Roblox story YouTuber narrating to friends. Quick pacing, dramatic little pauses, natural, warm, not robotic. ")
BE = "A cute, excited 7-year-old American boy, little brother, pleading and bouncy, high voice. "
GP = "A very old, gravelly fisherman grandpa, slow, serious and quiet, warning a child. "
L = [
("01",N,"Last night, the fog whistled outside my house. And someone inside whistled back.","Creepy hook, quick, hushed.",21),
("02",N,"In this town, you never whistle after dark.","Mysterious, quick.",21),
("03",BE,"Noob, teach me! Just once!","Begging, excited, bouncy.",5),
("04",N,"So I whistled three notes. And the fog whistled them back.","Tense, building.",21),
("05",N,"Every night, the song got longer. And the fog got closer.","Scared, building.",21),
("06",GP,"When the song is finished... it comes inside.","Slow, grave whisper.",3),
("07",N,"Tonight, the fog whistled the whole song. Except the last note.","Terrified whisper.",21),
("08",N,"Then, from Benny's room... someone finished it.","Horrified whisper.",21),
("09",N,"Would you have whistled?","Quiet, direct to the viewer.",21)]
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
