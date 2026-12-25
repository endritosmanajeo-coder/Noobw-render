# new39.py: the new first sentence of part 1 -> /dev/shm/p39/v/final_a1.wav, final_a2.wav (same length as the old ones) + new words in 1/build/voices.json
#   python3 new39.py TAKE
import sys, json, os; k=sys.argv[1]; sys.path.insert(0,'/home/claude/p37'); sys.path.insert(0,'/home/claude/bl'); sys.argv=['x']
import numpy as np, soundfile as sf, soxr, soundkit as S, voices as VO; VO.S=S; SR=48000
J=json.load(open('/home/claude/p37/build/takes.json')); W=J[f'p01s_{k}']['words']; x,sr=sf.read(f'/home/claude/p37/v/take_p01s_{k}.wav',dtype='float64'); x=x if x.ndim==1 else x.mean(1); y=soxr.resample(x,sr,SR)
low=lambda w: ''.join(c for c in w.lower() if c.isalpha()); i=next(q for q,w in enumerate(W) if low(w[0])=='and'); A,B_=W[:i],W[i:]
h=int(.005*SR); e=np.sqrt((y[:len(y)//h*h].reshape(-1,h)**2).mean(1)+1e-12); e=20*np.log10(e/e.max())
c=(A[-1][2]-.12)+.005*int(np.argmin(np.convolve(e[int((A[-1][2]-.12)/.005):int((B_[0][1]+.10)/.005)],np.ones(5)/5,'same')))
def cut(a,b):
    g=e[int(a/.005):int(b/.005)]; on=np.where(g>-38)[0]; return a+max(0,on[0]*.005-.02), a+min(b-a,on[-1]*.005+.07)
os.makedirs('/dev/shm/p39/v',exist_ok=True); d=json.load(open('/home/claude/p39/1_old/build/voices.json')); T=dict(a1="In this town, black strings grow from the clouds.".split(),a2="And you never, EVER pull one.".split())
for n,(lo,hi),ws in (('a1',cut(0,c),A),('a2',cut(c,len(y)/SR),B_)):
    s=y[int(lo*SR):int(hi*SR)]; want=d['lines'][n]['len']; q=len(s)/SR/want; print(n,'natural',round(len(s)/SR,2),'s -> wanted',want,'tempo',round(q,3))
    z=S.rb(S.pk(s),q,0,True) if abs(q-1)>.005 else s; z=S.wet(VO.small(S.fade(z,.004,.03),110,2.5),'street',.025); z=z*(.70/np.abs(z).max()); sf.write(f'/dev/shm/p39/v/final_{n}.wav',z.astype(np.float32),SR,subtype='PCM_24')
    w2=[dict(word=w[0],start=round(float(np.clip((w[1]-lo)/q,0,want)),3),end=round(float(np.clip((w[2]-lo)/q,.02,want)),3)) for w in ws]
    if len(w2)==len(T[n]): w2=[dict(w,word=t) for w,t in zip(w2,T[n])]
    else: print('   !! words differ:',[w['word'] for w in w2])
    d['lines'][n]=dict(len=want,words=w2)
json.dump(d,open('/home/claude/p39/1/build/voices.json','w')); print({n:[(w['word'],w['start'],w['end']) for w in d['lines'][n]['words']] for n in('a1','a2')})
