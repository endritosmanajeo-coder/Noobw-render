import numpy as np, soundfile as sf, json, os
SR = 44100
def load(p):
    x, sr = sf.read(p, dtype="float32"); x = x.mean(1) if x.ndim > 1 else x
    if sr != SR: import scipy.signal as ss; x = ss.resample_poly(x, SR, sr)
    return x
def trim(x, th=0.02): i = np.where(np.abs(x) > th)[0]; return x[max(0, i[0]-400):i[-1]+1500] if len(i) else x
V = {i: trim(load(f"lines/{i:02d}.wav")) for i in range(8)}; D = {i: len(v)/SR for i, v in V.items()}
BR = {k: trim(load(f"lines/br_{k}.wav")) for k in ("tung2", "ele2", "trala2", "noob")}; BD = {k: len(v)/SR for k, v in BR.items()}
HOOKCH = BR["tung2"][-int(1.5*SR):]
T, E = {}, {}
E["hookbonk"] = 1.15; T[0] = 1.45; E["cold_end"] = T[0]+D[0]+0.3
T[1] = E["cold_end"]+0.2; E["unlock"] = T[1]+D[1]-0.2; T[2] = T[1]+D[1]+0.3; T[3] = T[2]+D[2]+0.25
E["holde"] = T[3]+D[3]+0.1; E["grab"] = E["holde"]+0.3; E["elev"] = E["grab"]+0.15; T[4] = E["elev"]+BD["ele2"]+0.1
E["trala"] = T[4]+D[4]+0.15; T[5] = E["trala"]+BD["trala2"]+0.1; E["chant"] = T[5]+D[5]+0.1; E["bonk"] = E["chant"]+BD["tung2"]-0.05
T[6] = E["bonk"]+1.3; T[7] = T[6]+D[6]+0.3; E["noobini"] = T[7]+D[7]+0.15; END = E["noobini"]+BD["noob"]+0.2+2.4; E["end"] = END
N = int(END*SR); voice = np.zeros(N); fx = np.zeros(N); mus = np.zeros(N)
def put(b, x, at, v=1.0): i = int(at*SR); j = min(N, i+len(x)); b[i:j] += x[:j-i]*v
for i in V: put(voice, V[i]/(np.abs(V[i]).max()+1e-9)*0.95, T[i])
nb = lambda x: x/(np.abs(x).max()+1e-9)
put(voice, nb(HOOKCH)*0.95, 0.0); put(voice, nb(BR["ele2"])*0.95, E["elev"]); put(voice, nb(BR["trala2"])*0.85, E["trala"]); put(voice, nb(BR["tung2"])*0.95, E["chant"]); put(voice, nb(BR["noob"])*0.8, E["noobini"])
A = lambda k: load(f"audio/{k}.wav")
ev = [("tung3", 0.55, .7), ("bonk", E["hookbonk"], .9), ("whoosh", E["hookbonk"]-.2, .5), ("scratch", E["cold_end"]-.05, .6), ("tick", E["unlock"]-1.0, .4), ("tick", E["unlock"]-.5, .4), ("laseroff", E["unlock"], .8),
      ("chaching", E["holde"]+.1, .8), ("cash", E["holde"]+.4, .6), ("chaching", E["holde"]+.8, .6), ("pop", E["grab"], .6), ("alarm", E["grab"]+.1, .45), ("steps", T[4], .4),
      ("whoosh", T[5]+.1, .6), ("steps", T[5]+.3, .6), ("bonk", E["bonk"]+.2, 1.0), ("thud", E["bonk"]+.7, .8), ("win", END-2.4, .5)]
for k, at, v in ev:
    if os.path.exists(f"audio/{k}.wav"): put(fx, A(k), at, v)
ta = A("music_tarantella"); seg = ta[:N].copy(); put(mus, seg, 0, .5)
env = np.convolve(np.abs(voice), np.ones(4410)/4410, "same"); duck = 1-.75*np.clip(env/.03, 0, 1)
mix = np.tanh(voice*1.5+fx*.55*(0.4+0.6*duck)+mus*.7*duck)*.92
sf.write("soundtrack.wav", np.stack([mix, mix], 1).astype(np.float32), SR)
json.dump({"lines": {k: round(v, 2) for k, v in T.items()}, "dur": {k: round(v, 2) for k, v in D.items()}, "ev": {k: round(v, 2) for k, v in E.items()}, "end": round(END, 2)}, open("timeline.json", "w"), indent=1)
SPK = {0: "noob", 1: "pro", 2: "noob", 3: "pro", 4: "noob", 5: "pro", 6: "pro", 7: "noob"}; FPS = 30
amp = {"noob": np.zeros(int(END*FPS)+10), "pro": np.zeros(int(END*FPS)+10)}
for i, w in SPK.items():
    x = V[i]; hop = SR//FPS
    for k in range(int(D[i]*FPS)):
        s = x[k*hop:(k+1)*hop]; f = int(T[i]*FPS)+k
        if len(s) and f < len(amp[w]): amp[w][f] = max(amp[w][f], float(np.sqrt((s**2).mean())))
for k in amp: amp[k] = np.clip(amp[k]/(np.percentile(amp[k][amp[k] > 0], 90)+1e-6), 0, 1.2)
json.dump({k: [round(float(a), 3) for a in v] for k, v in amp.items()}, open("amp.json", "w"))
print(round(END, 2)); print({k: round(v, 2) for k, v in T.items()}); print({k: round(v, 2) for k, v in E.items()})
