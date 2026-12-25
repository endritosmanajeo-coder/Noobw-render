# say39b.py: the new first sentence of part 1 in exactly the voice of the film (reference: our own take p03_2). python3 say39b.py seed seed ...
import sys, time; _a=sys.argv[1:]; sys.argv=['x']; sys.path.insert(0,'/home/claude/bl'); sys.path.insert(0,'/home/claude/p37')
import os; os.chdir('/home/claude/p37'); import soundfile as sf, say as SY, fixvoice as FV; TX={i:t for i,h,t in SY.P_}; t0=time.time()
X="In this town, black strings grow from the clouds. And you never, EVER pull one."; f=FV.Fix('v/take_p03_2.wav',TX['p03']); print('loaded',round(time.time()-t0),'s',flush=True)
for s in map(int,_a):
    t1=time.time(); x,sr=f.say(X,seed=s*100+1); sf.write(f'v/take_p01s_{s}.wav',x,sr); print('made',s,round(len(x)/sr,2),'s in',round(time.time()-t1),'s',flush=True)
print('ALLDONE',flush=True)
