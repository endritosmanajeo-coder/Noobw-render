import numpy as np, soundfile as sf, json, os
SR = 44100
def load(p):
    x, sr = sf.read(p, dtype="float32"); x = x.mean(1) if x.ndim > 1 else x
    if sr != SR: import scipy.signal as ss; x = ss.resample_poly(x, SR, sr)
    return x
def trim(x, th=0.02): i = np.where(np.abs(x) > th)[0]; return x[max(0, i[0]-400):i[-1]+1500] if len(i) else x
V = {i: trim(load(f"lines/{i:02d}.wav")) for i in range(9)}; D = {i: len(v)/SR for i, v in V.items()}
T, E = {}, {}
T[0] = 0.1; E["cold_end"] = max(T[0]+D[0]+0.3, 1.8)
T[1] = E["cold_end"]+0.2; E["go"] = T[1]+D[1]+0.1; E["crash"] = E["go"]+1.0; T[2] = E["crash"]+0.9
E["store"] = T[2]+D[2]+0.35; T[3] = E["store"]+0.5; T[4] = T[3]+D[3]+0.25; E["stars"] = T[4]+D[4]+0.1; T[5] = E["stars"]+1.0
E["redlight"] = T[5]+D[5]+0.3; T[6] = E["redlight"]+0.8; E["ramp"] = T[6]+D[6]+0.5; E["splash"] = E["ramp"]+1.3; T[7] = E["splash"]+1.1; T[8] = T[7]+D[7]+0.4
END = T[8]+D[8]+0.4+2.4; E["end"] = END
N = int(END*SR); voice = np.zeros(N); fx = np.zeros(N); mus = np.zeros(N)
def put(b, x, at, v=1.0): i = int(at*SR); j = min(N, i+len(x)); b[i:j] += x[:j-i]*v
for i in V: put(voice, V[i]/(np.abs(V[i]).max()+1e-9)*0.95, T[i])
A = lambda k: load(f"audio/{k}.wav")
sir = A("siren"); hel = A("heli")
put(fx, np.tile(sir, 6)[:int((E["splash"]+2.5-E["stars"])*SR)], E["stars"], .22); put(fx, np.tile(hel, 4)[:int((END-E["stars"]-0.5)*SR)], E["stars"]+0.5, .18)
put(fx, sir[:int(1.8*SR)], 0.0, .25); put(fx, hel[:int(1.8*SR)], 0.0, .2)
ev = [("rev", 0.05, .6), ("skid", 0.4, .5), ("scratch", E["cold_end"]-.05, .6), ("rev", E["go"]-.1, .9), ("crash", E["crash"], 1.0), ("boom", E["crash"]+.02, .5), ("bonk", E["crash"]+.5, .9),
      ("ding", E["store"]+.1, .4), ("phone", T[4]-.2, .6), ("star", E["stars"], .7), ("star", E["stars"]+.15, .7), ("star", E["stars"]+.3, .7), ("star", E["stars"]+.45, .7), ("star", E["stars"]+.6, .8),
      ("rev", E["stars"]+.3, .7), ("skid", E["stars"]+.5, .5), ("bell", T[6]-.6, .6), ("whoosh", E["redlight"]+.7, .9), ("whoosh2", E["redlight"]+1.2, .6),
      ("rev", E["ramp"]-.3, .8), ("whoosh", E["ramp"]+.2, .7), ("splash", E["splash"], 1.0), ("boing", E["splash"]+.8, .4), ("bell", T[8]-1.0, .6), ("win", END-2.4, .5)]
for k, at, v in ev:
    if os.path.exists(f"audio/{k}.wav"): put(fx, A(k), at, v)
sw = A("music_synthwave"); seg = sw[:N].copy(); put(mus, seg, 0, .5)
env = np.convolve(np.abs(voice), np.ones(4410)/4410, "same"); duck = 1-.75*np.clip(env/.03, 0, 1)
mix = np.tanh(voice*1.5+fx*.55*(0.4+0.6*duck)+mus*.7*duck)*.92
sf.write("soundtrack.wav", np.stack([mix, mix], 1).astype(np.float32), SR)
json.dump({"lines": {k: round(v, 2) for k, v in T.items()}, "dur": {k: round(v, 2) for k, v in D.items()}, "ev": {k: round(v, 2) for k, v in E.items()}, "end": round(END, 2)}, open("timeline.json", "w"), indent=1)
SPK = {0: "noob", 1: "pro", 2: "pro", 3: "pro", 4: "cash", 5: "pro", 6: "noob", 7: "pro", 8: "noob"}; FPS = 30
amp = {"noob": np.zeros(int(END*FPS)+10), "pro": np.zeros(int(END*FPS)+10), "cash": np.zeros(int(END*FPS)+10)}
for i, w in SPK.items():
    x = V[i]; hop = SR//FPS
    for k in range(int(D[i]*FPS)):
        s = x[k*hop:(k+1)*hop]; f = int(T[i]*FPS)+k
        if len(s) and f < len(amp[w]): amp[w][f] = max(amp[w][f], float(np.sqrt((s**2).mean())))
for k in amp: amp[k] = np.clip(amp[k]/(np.percentile(amp[k][amp[k] > 0], 90)+1e-6), 0, 1.2)
json.dump({k: [round(float(a), 3) for a in v] for k, v in amp.items()}, open("amp.json", "w"))
print(round(END, 2)); print({k: round(v, 2) for k, v in T.items()}); print({k: round(v, 2) for k, v in E.items()})
