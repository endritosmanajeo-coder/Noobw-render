import torch, numpy as np, soundfile as sf, os, time
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(2)
N = ("An energetic young American male storyteller in his early twenties, bright clear voice, very expressive and playful, "
     "like a popular Roblox story YouTuber narrating to friends. Quick pacing, dramatic little pauses, natural, warm, not robotic. ")
G = "A warm old American grandfather around 75 years old, soft, slightly raspy, trembling voice, quiet and heavy with memories. "
MY = "A smooth, overly cheerful middle-aged American town mayor, fake friendly, sing-song, slightly too calm. "
DS = "A laid-back, chill 12-year-old American boy, unimpressed, slow and dry, slightly sarcastic. "
LY = "A sweet, bubbly 9-year-old American girl with a high bright voice, very excited, giggly and fast. "
LYW = "A small frightened 9-year-old American girl whispering from far away, breathy, shaky, barely audible. "
L = [
("01",N,"In this town, on your tenth birthday, you get a new face.","Mysterious hook, intriguing, a little smile in the voice, quick.",21),
("02",N,"Nobody asks where the old ones go.","Lower, creepy, slow and ominous.",21),
("03",N,"Mine is tomorrow.","Nervous, quiet, a little scared.",21),
("04",G,"Stay away from that shop, Noob W.","Worried, stern but loving, quiet.",3),
("05",N,"But today was Lily's turn. And I promised I'd go with her.","Fast, casual storytelling.",21),
("06",LY,"I want the sparkly one!","Squealing with excitement.",5),
("07",DS,"Bro. I got the cool one. Obviously.","Bored, smug, show-off.",14),
("08",N,"Nobody has ever seen the Face Man.","Hushed, mysterious, slow.",21),
("09",N,"Only his hand.","Whispered, creepy.",21),
("10",N,"Everyone says it doesn't hurt.","Uneasy, quiet, fast.",21),
("11",LY,"I love it!","Delighted, squealing, bubbly.",5),
("12",N,"Her old face went into the wall.","Quiet, unsettled.",21),
("13",LYW,"Help me.","Faint, frightened whisper.",5),
("14",N,"That was Lily's voice.","Shocked whisper, slow.",21),
("15",N,"Rule one: never open the back door.","Serious, firm, fast.",21),
("16",N,"So... obviously.","Deadpan, mischievous, funny.",21),
("17",N,"The room behind it was bigger than the whole shop.","Awed whisper, slow.",21),
("18",N,"And every old face in town... was on him.","Horrified whisper.",21),
("19",N,"Then they all opened their eyes.","Terrified whisper.",21),
("20",N,"RUN!","Screaming, panicked shout.",21),
("21",N,"The shop wasn't a shop. It was his shell.","Fast, breathless, epic.",21),
("22",MY,"Happy face day, everybody!","Overly cheerful, sing-song, waving to a crowd.",7),
("23",N,"In this town, nobody ever looks up.","Breathless, dark, fast.",21),
("24",N,"I hid. He found me anyway.","Out of breath, scared whisper.",21),
("25",N,"But he didn't take my face.","Confused, slow, quiet.",21),
("26",N,"He gave one back.","Very quiet, stunned.",21),
("27",N,"The face from Grandpa's photo. My face.","Realisation, emotional, shaky.",21),
("28",N,"So I'm not turning ten tomorrow.","Slow, stunned, quiet.",21),
("29",N,"I already did.","Whispered, chilling.",21),
("30",N,"So whose face am I wearing?","Terrified whisper, slow, final.",21)]
m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.bfloat16); print("loaded", flush=True)
for lid, base, text, emo, seed in L:
    if os.path.exists(f"v/raw_{lid}.wav"): continue
    t=time.time(); torch.manual_seed(seed)
    w, sr = m.generate_voice_design(text=text, instruct=base+emo, language="English")
    sf.write(f"v/raw_{lid}.wav", np.asarray(w[0], dtype=np.float32), sr); print(lid, round(len(w[0])/sr,2), int(time.time()-t), flush=True)
print("ALLDONE", flush=True)
