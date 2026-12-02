"""Ep7 voices: Qwen3 VoiceDesign, 3 takes per line, auto-pick."""
import torch, numpy as np, soundfile as sf, os
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(4)
NOOB = ("A 13-year-old American boy talking casually to his friend while gaming. Natural, relaxed, conversational, like real everyday speech, "
        "not acting, not announcing. Warm, clear voice, playful and confident, a little cheeky. ")
PRO = ("A 20-year-old American man with a very deep, low, slightly raspy bass voice. Monotone, slow, unbothered, chill and cocky, like a laid-back streamer "
       "who is way too cool. Natural conversational speech, not announcing. ")
L = [("00", NOOB, "He said he could spot any anomaly.", "Deadpan, unimpressed, slightly annoyed."),
     ("01", PRO, "Chat. Best doctor in the hospital. I spot anomalies instantly.", "Very cocky and proud, showing off."),
     ("02", PRO, "Anomaly! Shutters down!", "Suddenly yelling loudly and dramatically, very intense, overreacting."),
     ("03", NOOB, "Bro. It has a broken leg.", "Flat, disappointed, deadpan."),
     ("04", PRO, "Three eyes? That's just better vision. Approved.", "Totally relaxed and confident, like it's obvious."),
     ("05", PRO, "He's smiling 'cause he loves the hospital! Approved!", "Cheerful and happy, very sure of himself."),
     ("06", NOOB, "Bro, our sanity is at zero.", "Nervous, quiet, scared."),
     ("07", PRO, "Sanity is a mindset, lil bro.", "Super chill, wise, cocky."),
     ("08", NOOB, "Bro... check the camera.", "Whispering, scared, slow."),
     ("09", PRO, "What? I look normal.", "Confused and defensive."),
     ("10", NOOB, "Rejected.", "Cold, confident, satisfied, short."),
     ("11", PRO, "Chat, that's fake! Let me in!", "Muffled yelling, panicking, banging on a door, desperate.")]
m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.bfloat16); print("loaded", flush=True)
for lid, base, text, emo in L:
    if os.path.exists(f"lines/{lid}.wav"): continue
    takes = []
    for s in (7,):
        torch.manual_seed(s); w, sr = m.generate_voice_design(text=text, instruct=base+emo, language="English")
        a = np.asarray(w[0], dtype=np.float32); sf.write(f"lines/{lid}_t{s}.wav", a, sr)
        fr = sr//50; e = np.array([np.sqrt((a[i:i+fr]**2).mean()) for i in range(0, len(a)-fr, fr)]); act = (e > 0.1*e.max()).mean()
        takes.append((s, len(a)/sr, act, a))
    med = np.median([t[1] for t in takes]); ok = [t for t in takes if t[1] <= 1.3*med] or takes
    best = max(ok, key=lambda t: t[2]); sf.write(f"lines/{lid}.wav", best[3], sr)
    print(lid, [(t[0], round(t[1], 2), round(t[2], 2)) for t in takes], "->", best[0], flush=True)
print("ALLDONE", flush=True)
