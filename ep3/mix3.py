"""Ep3 soundtrack + timeline (Blox Fruits gacha)."""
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
T[1] = E["cold_end"]+0.25; E["roll1"] = T[1]+D[1]+0.05; E["reveal1"] = E["roll1"]+1.5
T[2] = E["reveal1"]+0.45; E["drop"] = T[2]+D[2]+0.1
T[3] = E["drop"]+0.55; E["roll2"] = T[3]+D[3]+0.05; E["reveal2"] = E["roll2"]+1.8; E["crack"] = E["reveal2"]+0.55
T[4] = E["reveal2"]+0.8; T[5] = T[4]+D[4]+0.25; T[6] = T[5]+D[5]+0.15; E["chomp"] = T[6]+D[6]+0.12
T[7] = E["chomp"]+0.45; T[8] = T[7]+D[7]+0.15; E["transform"] = T[8]+D[8]-0.25; E["fire"] = E["transform"]+0.5
T[9] = E["fire"]+1.6; T[10] = T[9]+D[9]+0.3; END = T[10]+D[10]+2.3; E["end"] = END
N = int(END*SR); voice = np.zeros(N); fx = np.zeros(N); mus = np.zeros(N)
def put(b, x, at, v=1.0): i = int(at*SR); j = min(N, i+len(x)); b[i:j] += x[:j-i]*v
for i in V: put(voice, V[i]/(np.abs(V[i]).max()+1e-9)*0.95, T[i])
A = lambda k: load(f"audio/{k}.wav")
ev = [("fire", 0.0, .5), ("roar", 0.05, .4), ("scratch", E["cold_end"]-.05, .7), ("pop", E["roll1"]-.05, .5), ("stop", E["reveal1"], .5), ("fail", E["reveal1"]+.05, .6),
      ("drop", E["drop"], .8), ("pop", E["roll2"]-.05, .5), ("stop", E["reveal2"]-.05, .5), ("choir", E["reveal2"], .8), ("shine", E["reveal2"], .6), ("crack", E["crack"], .8),
      ("notif", E["reveal2"]+.3, .4), ("notif", E["reveal2"]+.55, .4), ("notif", E["reveal2"]+.8, .4), ("chomp", E["chomp"], .9), ("fury", T[7]+.2, .5),
      ("rumble", E["transform"]-.3, .6), ("roar", E["transform"], .8), ("fire", E["fire"], .8), ("cheer", T[10]+D[10], .3), ("win", END-2.2, .5)]
for k, at, v in ev: put(fx, A(k), at, v)
for r, tt in (("roll1", 1.5), ("roll2", 1.8)):  # reel ticks slowing down
    tk = A("tick"); x = 0.0
    while x < tt: put(fx, tk, E[r]+x, .5); x += 0.05+0.25*(x/tt)**2
m = A("music_anime3"); BAR = 4*60/168; CH = 10*BAR
off = max(0.0, CH-(E["reveal2"]-E["cold_end"])); seg = m[int(off*SR):int(off*SR)+int((END-E["cold_end"])*SR)].copy()
seg[-int(1.0*SR):] *= np.linspace(1, 0, int(1.0*SR)); put(mus, seg, E["cold_end"], .5)
hook = m[int(CH*SR):int((CH+E["cold_end"])*SR)].copy(); hook[-int(.25*SR):] *= np.linspace(1, 0, int(.25*SR)); put(mus, hook, 0, .4)
env = np.convolve(np.abs(voice), np.ones(4410)/4410, "same"); duck = 1-.8*np.clip(env/.03, 0, 1)
mix = np.tanh(voice*1.5+fx*.55*(0.4+0.6*duck)+mus*.75*duck)*.92
sf.write("soundtrack.wav", np.stack([mix, mix], 1).astype(np.float32), SR)
json.dump({"lines": {k: round(v, 2) for k, v in T.items()}, "dur": {k: round(v, 2) for k, v in D.items()}, "ev": {k: round(v, 2) for k, v in E.items()}, "end": round(END, 2)}, open("timeline.json", "w"), indent=1)
SPK = {0: "noob", 1: "pro", 2: "pro", 3: "noob", 4: "noob", 5: "pro", 6: "noob", 7: "pro", 8: "noob", 9: "pro", 10: "noob"}; FPS = 30
amp = {"noob": np.zeros(int(END*FPS)+10), "pro": np.zeros(int(END*FPS)+10)}
for i, w in SPK.items():
    x = V[i]; hop = SR//FPS
    for k in range(int(D[i]*FPS)):
        s = x[k*hop:(k+1)*hop]; f = int(T[i]*FPS)+k
        if len(s) and f < len(amp[w]): amp[w][f] = max(amp[w][f], float(np.sqrt((s**2).mean())))
for k in amp: amp[k] = np.clip(amp[k]/(np.percentile(amp[k][amp[k] > 0], 90)+1e-6), 0, 1.2)
json.dump({k: [round(float(a), 3) for a in v] for k, v in amp.items()}, open("amp.json", "w"))
print(round(END, 2)); print({k: round(v, 2) for k, v in T.items()}); print({k: round(v, 2) for k, v in E.items()})
