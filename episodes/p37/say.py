# say.py (p37): the narrator and all new lines of the long story. python3 say.py gen | listen     (gen: 150 s per run, start again until ALLDONE)
import sys; sys.argv = [sys.argv[0]] + sys.argv[1:]; _a = sys.argv[1:]; sys.argv = [sys.argv[0]]
import voices as VO; from voices import KID, DAD, GI; sys.argv = [sys.argv[0]] + _a
LU = "A tiny little girl of four years, very high, sweet, funny voice. "
OLD = "A grumpy old man of seventy, loud, raspy, angry little voice, like a comedy neighbour. "
TELL = "He tells a true story to his best friend at night, quiet and tense, quick, natural, with small pauses, close to the microphone. "; L = dict(max_new_tokens=330)
P_ = [('p01', "Mysterious, a warning, he stresses the word never and the word ever.", "In this town, black ropes hang from the clouds. And you never, EVER pull one."),
      ('p02', "Mysterious at first, then dry and funny in the last sentence, after a long pause.", "Nobody knows what's at the top. Our neighbor wanted to find out. ... We still have his shoes."),
      ('p03', "Getting darker and slower, the last sentence is chilling.", "So we walk around them. And we never look up. Because every night, something walks up there. And every morning, another town is gone."),
      ('p04', "Bright, amused, lovingly annoyed by his little sister.", "This is my little sister, Lulu. She walks into everything. There's only one way to stop her. ... Mom says it's the hair."),
      ('p05', "Serious and worried.", "But the footprints came closer. Dad measured one. Then he measured our town."),
      ('p06', "Curious, thinking while he speaks, then the last two sentences slowly, amazed, he understands everything.", "So I followed them. And they were strange. They went in circles. They went into the lake. And then, straight into the mountain. Just like Lulu... and the fridge. It wasn't hunting us. It couldn't see us."),
      ('p07', "Tense, breathless, the last two words are brave and quiet.", "That night, something covered the moon. It wasn't a cloud. It was a foot. But there's only one way to stop someone who can't see. So I did the one thing you never do. I pulled."),
      ('p08', "Whispering, terrified, slow.", "The foot stopped. And then, the fingers came. Feeling. Searching. Until they found me."),
      ('p09', "Whispering, amazed, then warm.", "I couldn't scream. Because he looked exactly like Lulu. So I did what Mom does."),
      ('p10', "Full of wonder and relief, he smiles, the last sentence is funny.", "And there they were. All the lost towns. Stuck in his hair, with the lights still on. Even our neighbor. He wanted his shoes back."),
      ('p11', "Happy and dry humour.", "So we gave him a clip. The only one that was big enough. Now the tram is always late. But the view is amazing."),
      ('p12', "Warm, soft, smiling.", "And every night, I pull one rope. Just to say good night.")]
T = [(i, k, KID, TELL + how, txt, 700 + k, L) for i, how, txt in P_ for k in (1, 2)]
T += [('fits', k, DAD, "Shocked and quiet, he just understood something terrible, very short.", "It fits.", 520 + k, {}) for k in (1, 2, 3)] + [('luow', k, LU, "A short, flat, funny little ow, not really hurt.", "Ow.", 540 + k, {}) for k in (1, 2, 3)] + [('luhi', k, LU, "Surprised and delighted, she sees somebody for the first time today.", "Oh! Hi!", 560 + k, {}) for k in (1, 2, 3)]
T += [('ghi', k, GI, "Amazed and gentle, a soft slow whisper, it sees somebody for the first time in its life, a little happy.", "Oh! ... Hi.", 580 + k, {}) for k in (1, 2, 3)] + [('gnight', k, GI, "Very gentle and sleepy, soft and slow, like a kind grandfather.", "Good night.", 600 + k, {}) for k in (1, 2, 3)] + [('shoes', k, OLD, "He shouts angrily from far away.", "Hey! Where are my SHOES?!", 620 + k, {}) for k in (1, 2, 3)]
VO.TAKES = T
if _a[:1] == ['gen']: VO.gen(float(_a[1]) if len(_a) > 1 else 150)
if _a[:1] == ['listen']: VO.listen()
