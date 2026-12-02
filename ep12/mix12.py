import numpy as np, soundfile as sf, json, os
SR = 44100
def load(p):
    x, sr = sf.read(p, dtype="float32"); x = x.mean(1) if x.ndim > 1 else x
    if sr != SR: import scipy.signal as ss; x = ss.resample_poly(x, SR, sr)
    return x
def trim(x, th=0.02): i = np.where(np.abs(x) > th)[0]; return x[max(0, i[0]-400):i[-1]+1500] if len(i) else x
V = {i: trim(load(f"lines/{i:02d}.wav")) for i in range(6)}; D = {i: len(v)/SR for i, v in V.items()}
T, E = {}, {}
T[0] = 0.1; E["cold_end"] = max(T[0]+D[0]+0.3, 1.9)
T[1] = E["cold_end"]+0.2; E["stars"] = T[1]+D[1]-0.15; T[2] = T[1]+D[1]+0.45; E["go"] = T[2]+0.3; E["jump"] = T[2]+D[2]+1.6; E["land"] = E["jump"]+1.3
T[3] = E["land"]+0.9; T[4] = T[3]+D[3]+0.25; E["chomp"] = T[4]+D[4]+0.35; E["shop"] = E["chomp"]+1.5; T[5] = E["shop"]+0.6; END = T[5]+D[5]+0.6+2.4; E["end"] = END
N = int(END*SR); voice = np.zeros(N); fx = np.zeros(N); mus = np.zeros(N)
def put(b, x, at, v=1.0): i = int(at*SR); j = min(N, i+len(x)); b[i:j] += x[:j-i]*v
for i in V: put(voice, V[i]/(np.abs(V[i]).max()+1e-9)*0.95, T[i])
A = lambda k: load(f"audio/{k}.wav")
sir = A("siren"); hel = A("heli")
put(fx, np.tile(sir, 6)[:int((E["shop"]-E["stars"]-0.3)*SR)], E["stars"]+0.3, .22); put(fx, np.tile(hel, 4)[:int((E["shop"]-E["stars"]-0.6)*SR)], E["stars"]+0.6, .16)
put(fx, sir[:int(1.9*SR)], 0.0, .25)
ev = [("rev", 0.0, .6), ("whoosh", 0.2, .6), ("chomp", 0.9, .7), ("scratch", E["cold_end"]-.05, .6),
      ("star", E["stars"], .7), ("star", E["stars"]+.15, .7), ("star", E["stars"]+.3, .7), ("star", E["stars"]+.45, .7), ("star", E["stars"]+.6, .8),
      ("rev", E["go"], .8), ("skid", E["go"]+.2, .5), ("whoosh", E["jump"], .8), ("crash", E["land"], .7), ("thud", E["land"]+.05, .6), ("phone", T[3]-.4, .6),
      ("chomp", E["chomp"], 1.0), ("chomp", E["chomp"]+.35, .8), ("bonk", E["chomp"]+.6, .4), ("chaching", E["shop"]+.1, .5), ("win", END-2.4, .5)]
for k, at, v in ev:
    if os.path.exists(f"audio/{k}.wav"): put(fx, A(k), at, v)
sw = A("music_synthwave"); BEAT = 60/112; off = 16*BEAT; seg = sw[int(off*SR):int(off*SR)+N].copy(); put(mus, seg, 0, .5)
env = np.convolve(np.abs(voice), np.ones(4410)/4410, "same"); duck = 1-.75*np.clip(env/.03, 0, 1)
mix = np.tanh(voice*1.5+fx*.55*(0.4+0.6*duck)+mus*.7*duck)*.92
sf.write("soundtrack.wav", np.stack([mix, mix], 1).astype(np.float32), SR)
json.dump({"lines": {k: round(v, 2) for k, v in T.items()}, "dur": {k: round(v, 2) for k, v in D.items()}, "ev": {k: round(v, 2) for k, v in E.items()}, "end": round(END, 2)}, open("timeline.json", "w"), indent=1)
SPK = {0: "noob", 1: "pro", 2: "pro", 3: "cash", 4: "pro", 5: "noob"}; FPS = 30
amp = {"noob": np.zeros(int(END*FPS)+10), "pro": np.zeros(int(END*FPS)+10), "cash": np.zeros(int(END*FPS)+10)}
for i, w in SPK.items():
    x = V[i]; hop = SR//FPS
    for k in range(int(D[i]*FPS)):
        s = x[k*hop:(k+1)*hop]; f = int(T[i]*FPS)+k
        if len(s) and f < len(amp[w]): amp[w][f] = max(amp[w][f], float(np.sqrt((s**2).mean())))
for k in amp: amp[k] = np.clip(amp[k]/(np.percentile(amp[k][amp[k] > 0], 90)+1e-6), 0, 1.2)
json.dump({k: [round(float(a), 3) for a in v] for k, v in amp.items()}, open("amp.json", "w"))
print(round(END, 2)); print({k: round(v, 2) for k, v in T.items()}); print({k: round(v, 2) for k, v in E.items()})
