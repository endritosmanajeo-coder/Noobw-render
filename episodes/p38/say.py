# say.py (p38, NEVER TAKE OFF YOUR SHOES): the narrator. Always the same boy as in film 1 (our own invented voice, model = take p03_2 of p37).
#   python3 say.py SEED [names]      -> v/take_NAME_SEED.wav
import sys, time, os; _a = sys.argv[1:]; sys.path.insert(0, '/home/claude/bl'); import soundfile as sf, fixvoice as FV
P_ = [('p01', "In this town, nobody takes off their shoes. ... I just did."),
      ('p02', "We all wear iron boots. We dance in them. We sleep in them. Swimming is... difficult."),
      ('p03', "Because if you take them off, you fall UP. Our neighbor took his off. ... We still have them."),
      ('p04', "And Mom has one tiny shoe on the shelf. She never says why."),
      ('p05', "And up there, THEY are waiting. They stare at us all day. And they always look SO angry."),
      ('p06', "Every year, on my birthday, they send a balloon with a box. There's an M on every box. Dad says it means MONSTER."),
      ('p07', "So he locks them away. Nine birthdays. Nine boxes. But this year, I took the key."),
      ('p08', "There was no monster. Just shoes. Baby shoes. Small shoes. Bigger shoes. And the last pair... was exactly my size."),
      ('p09', "So I took off my boots. Just for one second."),
      ('p10', "Dad kicked off his boots and jumped after me. But he fell back down. Mom jumped. She fell back down. EVERYBODY jumped. And everybody fell back down."),
      ('p11', "And then I saw their boots. They were cardboard. They never needed them. They wore them... for me."),
      ('p12', "And I kept falling. Until the sky turned around."),
      ('p13', "They weren't angry. We just always saw them upside down. And the M... was never an M."),
      ('p14', "Then a woman came running. And in her hand was... the other shoe."),
      ('p15', "I was a baby. I held on to a balloon. She ran as fast as she could. But all she caught... was one shoe."),
      ('p16', "So every birthday, she sent me new ones. ... Just in case."),
      ('p17', "Now I have two towns. Two families. And way too many shoes. And our neighbor? He was just on vacation."),
      ('p18', "With my boots on, I fall home. And with my boots off... I fall home.")]
TX = dict(P_)
if __name__ == '__main__':                                                    # python3 say.py 1,2,3 [names]
    seeds = [int(q) for q in _a[0].split(',')]; names = _a[1:] or list(TX); t0 = time.time()
    try: open('/proc/self/oom_score_adj', 'w').write('900')
    except Exception: pass
    ref = "So we walk around them. And we never look up. Because every night, something walks up there. And every morning, another town is gone."
    f = FV.Fix('/home/claude/p37/v/take_p03_2.wav', ref); print('loaded', round(time.time() - t0), 's', flush=True)
    for seed in seeds:
        for n in names:
            o = f'/home/claude/p38/v/take_{n}_{seed}.wav'
            if os.path.exists(o): continue
            t1 = time.time(); x, sr = f.say(TX[n], seed=seed * 100 + int(n[1:])); sf.write(o, x, sr); print('made', n, seed, round(len(x) / sr, 2), 's in', round(time.time() - t1), 's', flush=True)
        print('ALLDONE', seed, flush=True)
