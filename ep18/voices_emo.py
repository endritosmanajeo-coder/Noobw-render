import torch, numpy as np, soundfile as sf, os
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(2)
NARR = ("A soft, calm, slightly distant young adult male narrator, like someone quietly remembering an old childhood video game world. "
        "Nostalgic, dreamy, gentle delivery, natural pacing, clear pronunciation, deeply melancholic tone. Not loud, not robotic. ")
DAD = "A young American father in his late twenties, warm, gentle, kind voice. Natural, real, intimate speech, not acting, not announcing. "
SON = "A sweet 6-year-old American little boy, small soft high voice, innocent. Natural child speech. "
OLD = ("A very old, frail American man around 85 years old, lying in a hospital bed. Thin, weak, trembling, breathy, raspy voice, "
       "speaking slowly with long pauses, barely holding on. ")
GIRL = "A sweet 8-year-old American girl, soft, innocent, curious voice. Natural child speech. "
L = [("00", NARR, "In this town... one minute in space is ten years at home.", "Quiet, heavy, sad, slow."),
     ("01", SON, "Promise you'll come back for my birthday?", "Hopeful, a little worried, holding his dad's hand."),
     ("02", DAD, "I promise, buddy. Five minutes. That's all.", "Tender and loving, smiling but his voice shakes, trying not to cry."),
     ("03", NARR, "He was gone for five minutes.", "Soft, slow, sad."),
     ("04", NARR, "Fifty years passed.", "Very quiet, heartbroken, a long pause before speaking."),
     ("05", DAD, "Where... where is everyone?", "Confused and scared, voice cracking, breathing fast."),
     ("06", OLD, "Dad...? You... came back.", "Weeping softly with joy, smiling through tears, voice breaking, almost a whisper."),
     ("07", OLD, "You made it... for my birthday.", "Crying gently, so happy and so weak, trembling, last breaths."),
     ("08", DAD, "I'm sorry... I'm so sorry, buddy.", "Sobbing, completely breaking down, crying hard, voice broken, sniffling."),
     ("09", NARR, "He kept his promise... just fifty years too late.", "Heartbroken, slow, voice almost breaking."),
     ("10", GIRL, "Grandpa...? Can you take me to space?", "Innocent, curious, soft, hopeful.")]
m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.bfloat16); print("loaded", flush=True)
for lid, base, text, emo in L:
    if os.path.exists(f"emo/{lid}.wav"): continue
    torch.manual_seed(7); w, sr = m.generate_voice_design(text=text, instruct=base+emo, language="English")
    sf.write(f"emo/{lid}.wav", np.asarray(w[0], dtype=np.float32), sr); print(lid, round(len(w[0])/sr, 2), flush=True)
print("ALLDONE", flush=True)
