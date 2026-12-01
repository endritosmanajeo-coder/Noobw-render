"""Ep4 soundtrack + timeline (Steal an Egg: 3 AM revenge)."""
import numpy as np, soundfile as sf, json
from scipy.signal import resample_poly
SR = 44100
def load(p):
    x, sr = sf.read(p, dtype="float32"); x = x.mean(1) if x.ndim > 1 else x
    return resample_poly(x, SR, sr).astype(np.float32) if sr != SR else x
def trim(x):
    i = np.where(np.abs(x) > .02*np.abs(x).max())[0]; return x[max(0, i[0]-int(.03*SR)):i[-1]+int(.08*SR)]
V = {i: trim(load(f"lines/{i:02d}.wav")) for i in range(0, 11)}; D = {i: len(v)/SR for i, v in V.items()}
T = {}; E = {}
T[0] = 0.1; E["cold_end"] = T[0]+D[0]+0.35
T[1] = E["cold_end"]+0.3; T[2] = T[1]+D[1]+0.3; T[3] = T[2]+D[2]+0.25; E["grab"] = T[3]+D[3]+0.9; T[4] = E["grab"]+0.2
E["snap1"] = T[4]+D[4]+1.0; T[5] = E["snap1"]+0.35; E["card1"] = T[5]+D[5]+0.3
T[6] = E["card1"]+0.8; E["snap2"] = T[6]+D[6]-0.45; E["card2"] = E["snap2"]+1.0
E["snap3"] = E["card2"]+1.4; T[7] = E["snap3"]+0.3; E["wake"] = T[7]+D[7]+0.3; T[8] = E["wake"]+0.6
T[9] = T[8]+D[8]+0.3; T[10] = T[9]+D[9]+0.35; END = T[10]+D[10]+2.3; E["end"] = END
N = int(END*SR); voice = np.zeros(N); fx = np.zeros(N); mus = np.zeros(N)
def put(b, x, at, v=1.0): i = int(at*SR); j = min(N, i+len(x)); b[i:j] += x[:j-i]*v
for i in V: put(voice, V[i]/(np.abs(V[i]).max()+1e-9)*0.95, T[i])
A = lambda k: load(f"audio/{k}.wav")
ev = [("snap", 0.0, .7), ("scratch", E["cold_end"]-.05, .7), ("pop", E["grab"], .5), ("sparkle", E["grab"]+.05, .4), ("snap", E["snap1"], .9), ("bonk", E["snap1"]+.05, .5),
      ("whoosh", E["card1"], .5), ("snap", E["snap2"], .9), ("bonk", E["snap2"]+.05, .5), ("whoosh", E["card2"], .5), ("snap", E["snap3"], 1.0), ("thud", E["snap3"]+.1, .6),
      ("ding", E["wake"], .4), ("win", END-2.2, .5)]
import os
for k, at, v in ev:
    if os.path.exists(f"audio/{k}.wav"): put(fx, A(k), at, v)
m = A("music_sneak") if os.path.exists("audio/music_sneak.wav") else A("music_anime3")
seg = m[:int((E["snap1"]-E["cold_end"])*SR)].copy(); seg[-int(.2*SR):] *= np.linspace(1, 0, int(.2*SR)); put(mus, seg, E["cold_end"], .45)
m2 = A("music_anime3"); BAR = 4*60/168; off = 10*BAR; seg2 = m2[int(off*SR):int(off*SR)+int((END-E["snap1"])*SR)].copy(); seg2[-int(1*SR):] *= np.linspace(1, 0, int(1*SR)); put(mus, seg2, E["snap1"]+.1, .45)
env = np.convolve(np.abs(voice), np.ones(4410)/4410, "same"); duck = 1-.8*np.clip(env/.03, 0, 1)
mix = np.tanh(voice*1.5+fx*.55*(0.4+0.6*duck)+mus*.75*duck)*.92
sf.write("soundtrack.wav", np.stack([mix, mix], 1).astype(np.float32), SR)
json.dump({"lines": {k: round(v, 2) for k, v in T.items()}, "dur": {k: round(v, 2) for k, v in D.items()}, "ev": {k: round(v, 2) for k, v in E.items()}, "end": round(END, 2)}, open("timeline.json", "w"), indent=1)
SPK = {0: "noob", 1: "pro", 2: "noob", 3: "pro", 4: "pro", 5: "pro", 6: "pro", 7: "pro", 8: "noob", 9: "pro", 10: "noob"}; FPS = 30
amp = {"noob": np.zeros(int(END*FPS)+10), "pro": np.zeros(int(END*FPS)+10)}
for i, w in SPK.items():
    x = V[i]; hop = SR//FPS
    for k in range(int(D[i]*FPS)):
        s = x[k*hop:(k+1)*hop]; f = int(T[i]*FPS)+k
        if len(s) and f < len(amp[w]): amp[w][f] = max(amp[w][f], float(np.sqrt((s**2).mean())))
for k in amp: amp[k] = np.clip(amp[k]/(np.percentile(amp[k][amp[k] > 0], 90)+1e-6), 0, 1.2)
json.dump({k: [round(float(a), 3) for a in v] for k, v in amp.items()}, open("amp.json", "w"))
print(round(END, 2)); print({k: round(v, 2) for k, v in T.items()}); print({k: round(v, 2) for k, v in E.items()})
