import torch, numpy as np, soundfile as sf, os, time
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(2)
N = ("An energetic young American male storyteller in his early twenties, bright clear voice, very expressive and playful, "
     "like a popular Roblox story YouTuber narrating to friends. Quick pacing, dramatic little pauses, natural, warm, not robotic. ")
M = ("An ancient, enormous shadow creature. Very deep, slow, rumbling, calm and intelligent voice, gentle but terrifying, "
     "like a giant speaking from inside a cave. Each word heavy and deliberate. ")
G = "A warm old American grandfather around 75 years old, soft, slightly raspy, trembling voice, quiet and heavy with memories. "
B = "A cocky, bratty 12-year-old American boy, loud and accusing, show-off energy, a bit nasally. "
MY = "A smooth, overly cheerful middle-aged American town mayor, fake friendly, sing-song, slightly too calm. "
WL = "A bubbly American TV weather presenter woman in her thirties, bright and fast, professional TV voice. "
TC = "A strict, dry, monotone middle-aged American school teacher, bored. "
LY = "A quiet, soft-spoken 9-year-old American girl, whispery and serious, a little eerie. "
DS = "A laid-back, chill 12-year-old American boy, unimpressed, slow and dry, slightly sarcastic. "
TK = "A big loud 13-year-old American boy, panicky and dizzy, shouting fast. "
L = [
("01",N,'I got picked up by a giant... and now I live in his toy box.','Hushed, scared, then fast.',21),
("02",N,"Remember Dash? He didn't move away.",'Mysterious, quick.',21),
("03",DS,"Bro, you're late. We've been here three weeks.",'Bored, dry, unimpressed.',14),
("04",N,'Every kid who moved away... is in here.','Creepy realisation.',21),
("05",N,'And every day, the giant kid plays with us.','Ominous, slow.',21),
("06",N,"Rule one: when he plays, you don't move.",'Fast, serious.',21),
("07",N,"Tank moved. Now he's a race car driver.",'Deadpan joke.',21),
("08",TK,"I'm fine! I'm FINE!",'Dizzy, shouting, panicked and funny.',12),
("09",N,'Rule two: never be his favorite.','Serious warning.',21),
("10",N,'Favorites get taken to school. For show and tell.','Creepy, slow on show and tell.',21),
("11",N,'Blaze came back covered in glitter.','Deadpan, trying not to laugh.',21),
("12",N,'But last night, under the giant bed... I found a door. Our size.','Whispered, building tension.',21),
("13",N,"And a note. In Grandpa's handwriting.",'Shocked whisper.',21),
("14",G,"If you're reading this... I escaped once. Follow the crayons.",'Old, trembling, whispered, warm.',3),
("15",N,'Grandpa was a toy too?!','Shocked, loud.',21),
("16",N,'So we ran. Across a floor the size of a city.','Fast, breathless, epic.',21),
("17",N,'Then two eyes opened in the dark.','Terrified whisper.',21),
("18",N,'The cat.','Very quiet, scared.',21),
("19",DS,'Bro... run.','Calm then urgent.',14),
("20",N,'We made it through the door.','Relieved, out of breath.',21),
("21",N,'But the room behind it... was inside an even bigger toy box.','Slow, horrified realisation.',21)]
m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.bfloat16); print("loaded", flush=True)
for lid, base, text, emo, seed in L:
    if os.path.exists(f"v/raw_{lid}.wav"): continue
    t=time.time(); torch.manual_seed(seed)
    w, sr = m.generate_voice_design(text=text, instruct=base+emo, language="English")
    sf.write(f"v/raw_{lid}.wav", np.asarray(w[0], dtype=np.float32), sr); print(lid, round(len(w[0])/sr,2), int(time.time()-t), flush=True)
print("ALLDONE", flush=True)
