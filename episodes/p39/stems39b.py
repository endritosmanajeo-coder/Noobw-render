# stems39b.py: like stems.py, but the lines a1 and a2 come from /dev/shm/p39/v (new first sentence)
s=open('/home/claude/p39/stems.py').read().replace("sf.read(f'{VO_}/final_{k}.wav', dtype='float64')[0]","sf.read((f'/dev/shm/p39/v/final_{k}.wav' if k in ('a1','a2') else f'{VO_}/final_{k}.wav'), dtype='float64')[0]"); assert "/dev/shm/p39/v/final_" in s; exec(compile(s,'stems39b','exec'))
