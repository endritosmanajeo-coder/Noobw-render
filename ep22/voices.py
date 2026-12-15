import torch, numpy as np, soundfile as sf, os
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(4)
KID = ("A 12-year-old American boy telling a creepy story to his friends, calm, clear, slightly mysterious, natural storytelling pace, "
       "expressive but not over-acted. ")
L = [("00", "In this town, at 3 A.M., someone knocks. And it always sounds like someone you love.", "Calm, mysterious, a little eerie."),
     ("01", "Open the door... and in the morning, they're back. Almost the same.", "Slow on 'almost the same', creepy."),
     ("02", "Mister Green's dog came back... barking backwards.", "Deadpan, a little funny."),
     ("03", "Maya's dad came back... eating cereal with a fork.", "Deadpan, a little funny."),
     ("04", "Sam's grandma came back... and she can't stop smiling.", "Deadpan, then creepy."),
     ("05", "There's only one rule. Never. Open. The door.", "Serious, slow, each word heavy."),
     ("06", "Me? I'm the kid who gets everything wrong. My shoes. My homework. I even wear my shirt upside down. Every single day.", "Self-mocking, a bit embarrassed, quick."),
     ("07", "Mom always says: the copies are perfect, sweetie... except one thing. They always get one thing backwards.", "Imitating his mom softly, then serious."),
     ("08", "Then one night... Knock. Knock. Knock.", "Hushed, tense, the knocks slow."),
     ("09", "It was my voice. Let me in, please... before it sees you.", "Scared whisper, the second part trembling."),
     ("10", "Then Mom called from upstairs. Honey, come up here. But Mom... was standing right behind me.", "Tense, the last part a terrified whisper."),
     ("11", "Two moms. Two of me. One of us was fake.", "Fast, scared, breathless."),
     ("12", "Then I saw it. His shirt. A perfect W. Not upside down. Perfect.", "Realizing, building up."),
     ("13", "The copies always get one thing backwards. But not him. He got it right. Because the real me... always gets it wrong.", "Triumphant, a little smile."),
     ("14", "I didn't open the door.", "Quiet, proud, calm."),
     ("15", "Now I wear my shirt upside down... on purpose.", "Happy, a small laugh, warm."),
     ("16", "Knock. Knock. Knock.", "Very quiet creepy whisper.")]
m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.bfloat16); print("loaded", flush=True)
for lid, text, emo in L:
    if os.path.exists(f"emo/{lid}.wav"): continue
    torch.manual_seed(int(os.environ.get("SEED", "7"))); w, sr = m.generate_voice_design(text=text, instruct=KID+emo, language="English")
    sf.write(f"emo/{lid}.wav", np.asarray(w[0], dtype=np.float32), sr); print(lid, round(len(w[0])/sr, 2), flush=True)
print("ALLDONE", flush=True)
