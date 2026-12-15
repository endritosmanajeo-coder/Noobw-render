import torch, numpy as np, soundfile as sf, os
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(2)
NOOB = ("A 13-year-old American boy talking casually to his friend while gaming. Natural, relaxed, conversational, like real everyday speech, "
        "not acting, not announcing. Warm, clear voice, playful and confident, a little cheeky. ")
PRO = ("A 20-year-old American man with a very deep, low, slightly raspy bass voice. Monotone, slow, unbothered, chill and cocky, like a laid-back streamer "
       "who is way too cool. Natural conversational speech, not announcing. ")
NARR = ("A 20-year-old American guy telling a crazy story to his friends, like a popular YouTube storyteller. Casual, energetic, fast-paced, "
        "expressive and natural, a little amused, clear voice, not deep, not announcing, no long pauses. ")
NEWS = ("A professional American female TV news anchor, crisp, clear, serious, fast broadcast delivery. ")
L = [("00", NARR, "In this town, a color disappears every day.", "Eerie, mysterious."),
     ("01", NOOB, "Tomorrow it's yellow... and I'm yellow!", "Screaming in panic, looking at his own hands."),
     ("02", NARR, "Monday. Red was gone.", "Calm, ominous."),
     ("03", NOOB, "Wait, where did the red go?!", "Shocked, confused."),
     ("04", NARR, "Tuesday. Blue.", "Calm, ominous."),
     ("05", NOOB, "Bro! My shirt!", "Shocked, upset."),
     ("06", PRO, "Relax, bro. I'm already grey. Can't touch me.", "Cocky, chill, unbothered."),
     ("07", NARR, "Wednesday. Green.", "Ominous."),
     ("08", NOOB, "Not my pants!", "Panicking, whiny."),
     ("09", NEWS, "Breaking news. Tomorrow... yellow.", "Serious broadcast."),
     ("10", NOOB, "No no no no no!", "Terrified, fast."),
     ("11", PRO, "Bye bye, banana boy.", "Teasing, laughing, smug."),
     ("12", NARR, "At midnight, it came for him.", "Tense, slow, whispering."),
     ("13", PRO, "Nah! Not the drip!", "Sudden panic, his gold chain is turning grey."),
     ("14", NARR, "But it forgot one color.", "Sudden realization, hopeful."),
     ("15", NOOB, "Orange! My headphones!", "Excited realization, shouting."),
     ("16", NARR, "And every color came back.", "Warm, triumphant."),
     ("17", PRO, "Bro... why am I pink?", "Confused, deadpan, slow."),
     ("18", NARR, "Lucky. Because tomorrow... grey disappears.", "Ominous, slow, a little amused."),
     ("19", PRO, "...Wait.", "Quiet, realizing he is grey underneath, worried.")]
m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.bfloat16); print("loaded", flush=True)
for lid, base, text, emo in L:
    if os.path.exists(f"lines2/{lid}.wav"): continue
    torch.manual_seed(7); w, sr = m.generate_voice_design(text=text, instruct=base+emo, language="English")
    sf.write(f"lines2/{lid}.wav", np.asarray(w[0], dtype=np.float32), sr); print(lid, round(len(w[0])/sr, 2), flush=True)
print("ALLDONE", flush=True)
