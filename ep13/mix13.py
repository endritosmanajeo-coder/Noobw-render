import numpy as np, soundfile as sf, json, os
SR = 44100
def load(p):
    x, sr = sf.read(p, dtype="float32"); x = x.mean(1) if x.ndim > 1 else x
    if sr != SR: import scipy.signal as ss; x = ss.resample_poly(x, SR, sr)
    return x
def trim(x, th=0.02): i = np.where(np.abs(x) > th)[0]; return x[max(0, i[0]-400):i[-1]+1500] if len(i) else x
V = {i: trim(load(f"lines/{i:02d}.wav")) for i in range(7)}; D = {i: len(v)/SR for i, v in V.items()}
T, E = {}, {}
T[0] = 0.1; E["cold_end"] = max(T[0]+D[0]+0.3, 1.9)
T[1] = E["cold_end"]+0.2; E["flick"] = T[1]+0.3*D[1]; E["open1"] = T[1]+D[1]+0.25; T[2] = E["open1"]+0.55; E["shut1"] = T[2]+D[2]+0.1
T[3] = E["shut1"]+0.3; E["open2"] = T[3]+D[3]+0.55; T[4] = E["open2"]+0.3; T[5] = T[4]+D[4]+0.3; E["slam2"] = T[5]+0.2; E["rush"] = E["slam2"]+0.35; E["death"] = E["rush"]+1.15
T[6] = E["death"]+3.4; END = T[6]+D[6]+0.5+2.4; E["end"] = END
N = int(END*SR); voice = np.zeros(N); fx = np.zeros(N); mus = np.zeros(N)
def put(b, x, at, v=1.0): i = int(at*SR); j = min(N, i+len(x)); b[i:j] += x[:j-i]*v
for i in V: put(voice, V[i]/(np.abs(V[i]).max()+1e-9)*(0.9 if i == 4 else 0.95), T[i])
A = lambda k: load(f"audio/{k}.wav")
rush = A("rush")
ev = [("rush", -1.4, 1.0), ("scratch", E["cold_end"]-.05, .6), ("flicker", E["flick"], .7), ("rumble", E["flick"]+.6, .5), ("wardrobe", E["open1"]-.2, .8), ("crunch", E["open1"]+.2, .9), ("crunch", T[2]+D[2]-.1, .7),
      ("slam", E["shut1"], .9), ("steps", T[3], .5), ("rumble", T[3]+.3, .6), ("wardrobe", E["open2"]-.2, .8), ("screech", T[4]+D[4]-.05, .5), ("slam", E["slam2"], 1.0),
      ("rush", E["death"]-2.4, 1.0), ("guiding", E["death"]+.15, .7), ("crunch", T[6]-.4, .8), ("crunch", T[6]+D[6]+.1, .7), ("win", END-2.4, .5)]
for k, at, v in ev:
    if os.path.exists(f"audio/{k}.wav"):
        x = A(k)
        if at < 0: x = x[int(-at*SR):]; at = 0
        put(fx, x, at, v)
dr = A("drone"); put(mus, np.tile(dr, 3)[:int(E["death"]*SR)], 0, .35)
mb = load("audio/music_anime3.wav"); BAR = 4*60/168; off = 10*BAR; seg = mb[int(off*SR):int(off*SR)+int((END-T[6]+0.3)*SR)].copy(); seg[-int(.8*SR):] *= np.linspace(1, 0, int(.8*SR)); put(mus, seg, T[6]-0.3, .4)
env = np.convolve(np.abs(voice), np.ones(4410)/4410, "same"); duck = 1-.75*np.clip(env/.03, 0, 1)
mix = np.tanh(voice*1.5+fx*.6*(0.4+0.6*duck)+mus*.75*duck)*.92
sf.write("soundtrack.wav", np.stack([mix, mix], 1).astype(np.float32), SR)
json.dump({"lines": {k: round(v, 2) for k, v in T.items()}, "dur": {k: round(v, 2) for k, v in D.items()}, "ev": {k: round(v, 2) for k, v in E.items()}, "end": round(END, 2)}, open("timeline.json", "w"), indent=1)
SPK = {0: "noob", 1: "pro", 2: "noob", 3: "pro", 4: "scr", 5: "pro", 6: "noob"}; FPS = 30
amp = {"noob": np.zeros(int(END*FPS)+10), "pro": np.zeros(int(END*FPS)+10), "scr": np.zeros(int(END*FPS)+10)}
for i, w in SPK.items():
    x = V[i]; hop = SR//FPS
    for k in range(int(D[i]*FPS)):
        s = x[k*hop:(k+1)*hop]; f = int(T[i]*FPS)+k
        if len(s) and f < len(amp[w]): amp[w][f] = max(amp[w][f], float(np.sqrt((s**2).mean())))
for k in amp: amp[k] = np.clip(amp[k]/(np.percentile(amp[k][amp[k] > 0], 90)+1e-6), 0, 1.2)
json.dump({k: [round(float(a), 3) for a in v] for k, v in amp.items()}, open("amp.json", "w"))
print(round(END, 2)); print({k: round(v, 2) for k, v in T.items()}); print({k: round(v, 2) for k, v in E.items()})
