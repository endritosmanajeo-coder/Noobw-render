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
L = [
("01",N,'In this town... the Tall Ones walk past every evening.','Calm, mysterious, then ominous on evening.',21),
("02",N,"And everyone says it's normal.",'Deadpan, slightly creeped out.',21),
("03",WL,'Today: sunny, light breeze... and Tall Ones at six!','Bright cheerful TV forecast.',8),
("04",N,'Our dog Biscuit barks at the hills every night.','Fast, playful.',21),
("05",MY,'Totally normal!','Big fake smile, sing-song.',4),
("06",N,'There are rules. Curtains shut at six.','Fast, listing rules.',21),
("07",N,'Shoes outside the door. They count them.','Fast, then creepy on count them.',21),
("08",N,'And never... ever... wave back.','Slow, serious warning.',21),
("09",N,'Blaze waved back.','Deadpan.',21),
("10",N,'Next morning, his house was twenty meters to the left.','Dry joke, trying not to laugh.',21),
("11",B,'Bro, my bathroom is in the street!','Panicked, outraged, funny.',11),
("12",MY,'Normal!','Sing-song, too cheerful.',4),
("13",N,'Then kids started missing school.','Serious, dropping tone.',21),
("14",TC,'Dash moved away.','Bored monotone.',6),
("15",N,'Moved away? His backpack was still on his chair.','Suspicious, fast.',21),
("16",N,'Lily never talks. She just draws.','Quiet, curious.',21),
("17",N,'Every drawing: the Tall Ones... holding something small.','Creeping realisation.',21),
("18",LY,"They don't walk past. They're looking.",'Whispered, eerie, serious.',9),
("19",N,'That evening, the Crossing Guard stopped traffic... for nothing.','Tense, building.',21),
("20",N,'Then a foot came down. Right where the bus was.','Shocked, fast.',21),
("21",N,"The next morning, Dash's whole house was gone. Just a square of grass.",'Shaken, quiet.',21),
("22",G,'Nobody moves away from this town, boy.','Old, trembling, whispered warning.',3),
("23",N,'So I climbed the hill... to see where they go.','Determined, out of breath.',21),
("24",N,'And the town just... ended.','Stunned.',21),
("25",N,'A wooden edge. And a pencil... the size of a bridge.','Awed, slow.',21),
("26",N,"We're not a town.",'Horrified realisation, whisper.',21),
("27",N,"We're a toy set.",'Shocked, strong stress on toy.',21),
("28",N,'And moved away means... picked up.','Creepy, slow.',21),
("29",N,'I ran home. But I forgot one rule.','Fast, panicked.',21),
("30",N,'My shoes were inside.','Horrified whisper.',21),
("31",N,'In this town, nobody moves away...','Slow, ominous.',21),
("32",N,'They get picked.','Final, chilling, quiet.',21)]
m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.bfloat16); print("loaded", flush=True)
for lid, base, text, emo, seed in L:
    if os.path.exists(f"v/raw_{lid}.wav"): continue
    t=time.time(); torch.manual_seed(seed)
    w, sr = m.generate_voice_design(text=text, instruct=base+emo, language="English")
    sf.write(f"v/raw_{lid}.wav", np.asarray(w[0], dtype=np.float32), sr); print(lid, round(len(w[0])/sr,2), int(time.time()-t), flush=True)
print("ALLDONE", flush=True)
