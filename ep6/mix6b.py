"""Ep6 soundtrack + timeline (99 Nights in the Forest)."""
import numpy as np, soundfile as sf, json, os
from scipy.signal import resample_poly
SR = 44100
def load(p):
    x, sr = sf.read(p, dtype="float32"); x = x.mean(1) if x.ndim > 1 else x
    return resample_poly(x, SR, sr).astype(np.float32) if sr != SR else x
def trim(x):
    i = np.where(np.abs(x) > .02*np.abs(x).max())[0]; return x[max(0, i[0]-int(.03*SR)):i[-1]+int(.08*SR)]
V = {i: trim(load(f"lines/{i:02d}.wav")) for i in range(0, 11)}; D = {i: len(v)/SR for i, v in V.items()}
DT = dict(D); DT[5] = 2.26
T = {}; E = {}
T[0] = 0.15; E["cold_end"] = T[0]+DT[0]+0.45
T[1] = E["cold_end"]+0.3; T[2] = T[1]+DT[1]+0.3; T[3] = T[2]+DT[2]+0.35; E["leave"] = T[3]
E["deer"] = T[3]+DT[3]+0.6; T[4] = E["deer"]+0.9; E["turn"] = T[4]+DT[4]+0.35; T[5] = E["turn"]+0.45; E["dive"] = T[5]+max(DT[5], 2.0)+0.2
T[6] = E["dive"]+0.5; E["fireout"] = T[6]+DT[6]+0.35; E["enter"] = E["fireout"]+0.9; T[7] = E["enter"]+0.5; T[8] = T[7]+DT[7]+0.3
E["flash"] = T[8]+DT[8]+0.4; T[9] = E["flash"]+1.5; T[10] = T[9]+DT[9]+0.35; END = T[10]+DT[10]+2.3; E["end"] = END
N = int(END*SR); voice = np.zeros(N); fx = np.zeros(N); mus = np.zeros(N)
def put(b, x, at, v=1.0): i = int(at*SR); j = min(N, i+len(x)); b[i:j] += x[:j-i]*v
for i in V: put(voice, V[i]/(np.abs(V[i]).max()+1e-9)*0.95, T[i])
A = lambda k: load(f"audio/{k}.wav")
put(fx, A("crickets")[:N], 0, .12); cr = A("crackle"); put(fx, cr[:int((E["fireout"])*SR)], 0, .22)
ev = [("screech", 0.0, .7), ("sting", 0.0, .6), ("scratch", E["cold_end"]-.05, .6), ("hoot", T[2]+.5, .35), ("steps", E["deer"]-1.2, .7), ("sting", E["turn"], .9), ("screech", E["turn"]+.1, .6),
      ("steps", T[5], .6), ("whoosh2", E["dive"]-.3, .6), ("thud", E["dive"], .7), ("fireout", E["fireout"], .8), ("steps", E["fireout"]+.3, .7), ("sting", E["enter"], .7), ("click", E["flash"], .9),
      ("screech", E["flash"]+.15, .7), ("whoosh2", E["flash"]+.6, .5), ("win", END-2.2, .5)]
for k, at, v in ev:
    if os.path.exists(f"audio/{k}.wav"): put(fx, A(k), at, v)
dr = A("drone"); seg = dr[:int((E["flash"]-E["cold_end"])*SR)].copy(); seg[-int(.3*SR):] *= np.linspace(1, 0, int(.3*SR)); put(mus, seg, E["cold_end"], .3)
m2 = A("music_anime3"); BAR = 4*60/168; off = 10*BAR; seg2 = m2[int(off*SR):int(off*SR)+int((END-E["flash"])*SR)].copy(); seg2[-int(1*SR):] *= np.linspace(1, 0, int(1*SR)); put(mus, seg2, E["flash"]+.2, .45)
env = np.convolve(np.abs(voice), np.ones(4410)/4410, "same"); duck = 1-.8*np.clip(env/.03, 0, 1)
mix = np.tanh(voice*1.5+fx*.55*(0.4+0.6*duck)+mus*.75*duck)*.92
sf.write("soundtrack.wav", np.stack([mix, mix], 1).astype(np.float32), SR)
print(round(END,2), E['dive'])
