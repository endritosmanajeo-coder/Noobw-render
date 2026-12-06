import torch, numpy as np, soundfile as sf, os
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(2)
NOOB = ("A 13-year-old American boy talking casually to his friend while gaming. Natural, relaxed, conversational, like real everyday speech, "
        "not acting, not announcing. Warm, clear voice, playful and confident, a little cheeky. ")
NARR = NOOB + "Now he is telling a mysterious story, slowly, close to the microphone, with short dramatic pauses. "
PRO = ("A 20-year-old American man with a very deep, low, slightly raspy bass voice. Monotone, slow, unbothered, chill and cocky, like a laid-back streamer "
       "who is way too cool. Natural conversational speech, not announcing. ")
L = [("00", NARR, "In this town, a color disappears every day. Tomorrow, it's yellow... and I'm yellow.", "Quiet, serious, a little scared."),
     ("01", NARR, "It started on Monday. Red disappeared.", "Calm, mysterious storyteller."),
     ("02", NARR, "Tuesday, blue was gone. Even the sky.", "Worried."),
     ("03", PRO, "Relax, bro. I'm already grey. Can't touch me.", "Cocky, chill, unbothered."),
     ("04", NARR, "Wednesday... green.", "Quiet, defeated."),
     ("05", NARR, "Then the news said... tomorrow, yellow.", "Scared, almost whispering."),
     ("06", NARR, "At midnight, it came for me.", "Tense whisper."),
     ("07", NARR, "But it forgot one color.", "Sudden hopeful realization."),
     ("08", NARR, "Orange. And everything came back.", "Joyful, relieved, excited."),
     ("09", PRO, "Bro... why am I pink?", "Confused, deadpan, slow.")]
m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.bfloat16); print("loaded", flush=True)
for lid, base, text, emo in L:
    if os.path.exists(f"lines/{lid}.wav"): continue
    torch.manual_seed(7); w, sr = m.generate_voice_design(text=text, instruct=base+emo, language="English")
    sf.write(f"lines/{lid}.wav", np.asarray(w[0], dtype=np.float32), sr); print(lid, round(len(w[0])/sr, 2), flush=True)
print("ALLDONE", flush=True)
