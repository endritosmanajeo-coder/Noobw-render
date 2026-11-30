"""Ep2 soundtrack + timeline (ragdoll soccer)."""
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
T[0] = 0.12; E["cold_end"] = T[0]+D[0]+0.35
T[1] = E["cold_end"]+0.3; T[2] = T[1]+D[1]+.3; T[3] = T[2]+D[2]+.25; T[4] = T[3]+D[3]+.2
K = T[4]+D[4]+.35                       # the kick
E["kick"] = K; E["flip_land"] = K+.75; E["face_bonk"] = K+1.35; E["post"] = K+1.85; E["head"] = K+2.15; E["goal"] = K+2.45
T[5] = K+.45
T[6] = E["goal"]+.7; T[7] = T[6]+D[6]+.25
E["replay0"] = T[7]+D[7]+.15; E["replay1"] = E["replay0"]+2.6
T[8] = E["replay1"]-D[8]+.2; T[9] = E["replay1"]+.35
E["pony"] = T[9]+D[9]+.2; T[10] = E["pony"]+1.1; END = T[10]+D[10]+2.3
E["fulltime"] = T[10]+D[10]+.1
N = int(END*SR); voice = np.zeros(N); fx = np.zeros(N); mus = np.zeros(N)
def put(b, x, at, v=1.0): i = int(at*SR); j = min(N, i+len(x)); b[i:j] += x[:j-i]*v
for i in V: v_ = V[i]/(np.abs(V[i]).max()+1e-9)*0.95; put(voice, v_, T[i])
A = lambda k: load(f"audio/{k}.wav")
for k, at, v in [("riser", 0.0, .25), ("scratch", E["cold_end"]-.05, .8), ("whistle", E["cold_end"]+.1, .35), ("spin", T[1]+.5, .4), ("pop", T[1]+1.3, .4), ("riser", T[3]-.1, .45), ("whoosh", K-.1, .7), ("kick", K, .9),
                 ("thud", E["flip_land"], .8), ("bonk", E["face_bonk"], .9), ("post", E["post"], .7), ("boing", E["head"], .8), ("horn", E["goal"], .55), ("cheer", E["goal"], .7),
                 ("sting67", T[6]+.05, .9), ("scratch", E["replay0"]-.05, .6), ("slowmo", E["replay0"]+.1, .5), ("groan", T[9], .4), ("whistle", E["fulltime"], .4), ("win", E["fulltime"]+.4, .6)]:
    put(fx, A(k), at, v)
crowd = A("crowd"); put(fx, crowd[:N], 0, .1)
m = A("music_anime"); CH1 = 13.714; off = max(0.0, CH1-(E["goal"]-E["cold_end"])); seg = m[int(off*SR):int(off*SR)+int((E["replay0"]-E["cold_end"])*SR)].copy(); seg[-int(.3*SR):] *= np.linspace(1, 0, int(.3*SR)); put(mus, seg, E["cold_end"], .45)
seg2 = m[int(24.686*SR):int(24.686*SR)+int((END-E["replay1"])*SR)].copy(); seg2[:int(.2*SR)] *= np.linspace(0, 1, int(.2*SR)); seg2[-int(1*SR):] *= np.linspace(1, 0, int(1*SR)); put(mus, seg2, E["replay1"], .45)
ev = np.convolve(np.abs(voice), np.ones(4410)/4410, "same"); duck = 1-.8*np.clip(ev/.03, 0, 1)
mix = np.tanh((voice*1.5+fx*.55*(0.4+0.6*duck)+mus*.75*duck)*1.0)*.92
sf.write("soundtrack.wav", np.stack([mix, mix], 1).astype(np.float32), SR)
json.dump({"lines": {k: round(v, 2) for k, v in T.items()}, "dur": {k: round(v, 2) for k, v in D.items()}, "ev": {k: round(v, 2) for k, v in E.items()}, "end": round(END, 2)}, open("timeline.json", "w"), indent=1)
# lip-sync envelopes per speaker
SPK = {0: "noob", 1: "pro", 2: "noob", 3: "pro", 4: "noob", 5: "pro", 6: "noob", 7: "pro", 8: "noob", 9: "pro", 10: "noob"}; FPS = 30
amp = {"noob": np.zeros(int(END*FPS)+10), "pro": np.zeros(int(END*FPS)+10)}
for i, w in SPK.items():
    x = V[i]; hop = SR//FPS
    for k in range(int(D[i]*FPS)):
        s = x[k*hop:(k+1)*hop]; f = int(T[i]*FPS)+k
        if len(s) and f < len(amp[w]): amp[w][f] = max(amp[w][f], float(np.sqrt((s**2).mean())))
for k in amp: amp[k] = np.clip(amp[k]/(np.percentile(amp[k][amp[k] > 0], 90)+1e-6), 0, 1.2)
json.dump({k: [round(float(a), 3) for a in v] for k, v in amp.items()}, open("amp.json", "w"))
print(round(END, 2), T, E)
