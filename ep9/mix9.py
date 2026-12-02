import numpy as np, soundfile as sf, json, os
SR = 44100
def load(p):
    x, sr = sf.read(p, dtype="float32"); x = x.mean(1) if x.ndim > 1 else x
    if sr != SR: import scipy.signal as ss; x = ss.resample_poly(x, SR, sr)
    return x
def trim(x, th=0.02): i = np.where(np.abs(x) > th)[0]; return x[max(0, i[0]-400):i[-1]+1500] if len(i) else x
V = {i: trim(load(f"lines/{i:02d}.wav")) for i in range(8)}; D = {i: len(v)/SR for i, v in V.items()}
T, E = {}, {}
T[0] = 0.1; E["cold_end"] = max(T[0]+D[0]+0.3, 1.8)
T[1] = E["cold_end"]+0.2; E["land"] = T[1]+D[1]+0.15; T[2] = E["land"]+1.1; T[3] = T[2]+D[2]+0.25; T[4] = T[3]+D[3]+0.3
E["twitch"] = T[4]+D[4]+0.7; T[5] = E["twitch"]+0.5; E["red"] = T[5]+D[5]+0.1; E["grab"] = E["red"]+0.7; T[6] = E["grab"]+0.15; T[7] = T[6]+D[6]+0.4
END = T[7]+D[7]+0.4+2.4; E["end"] = END
N = int(END*SR); voice = np.zeros(N); fx = np.zeros(N); mus = np.zeros(N)
def put(b, x, at, v=1.0): i = int(at*SR); j = min(N, i+len(x)); b[i:j] += x[:j-i]*v
for i in V:
    g = 0.95
    if i == 6: x = V[6]*np.linspace(1.0, 0.35, len(V[6])); put(voice, x/(np.abs(V[6]).max()+1e-9)*g, T[i]); continue
    put(voice, V[i]/(np.abs(V[i]).max()+1e-9)*g, T[i])
A = lambda k: load(f"audio/{k}.wav")
put(fx, A("crickets")[:N], 0, .12); cr = A("crackle"); put(fx, np.tile(cr, 1+N//len(cr))[:N], 0, .1)
ev = [("redeye", 0.05, .5), ("scratch", E["cold_end"]-.05, .6), ("swoop", E["land"]-.9, .8), ("flap", E["land"]-.3, .8), ("thud", E["land"]+.05, .6), ("hoot", E["land"]+.5, .6),
      ("sting", T[2]-.1, .5), ("freeze", T[4]-.2, .5), ("heartbeat", T[4]+.2, .5), ("redeye", E["red"], .9), ("screech", E["red"]+.3, .4), ("swoop", E["grab"]-.2, 1.0), ("flap", E["grab"]+.1, .9), ("win", END-2.4, .5)]
for k, at, v in ev:
    if os.path.exists(f"audio/{k}.wav"): put(fx, A(k), at, v)
m1 = A("music_anime3"); seg = m1[:int((E["land"]-0.6)*SR)].copy(); seg[-int(.4*SR):] *= np.linspace(1, 0, int(.4*SR)); put(mus, seg, 0, .3)
dr = A("drone"); seg = dr[:int((E["twitch"]-E["land"]+0.3)*SR)].copy(); seg[-int(.3*SR):] *= np.linspace(1, 0, int(.3*SR)); put(mus, seg, E["land"]-0.3, .45)
gr = A("music_griddy"); seg = gr[:int((E["red"]-E["twitch"])*SR)].copy(); seg[-int(.06*SR):] *= np.linspace(1, 0, int(.06*SR)); put(mus, seg, E["twitch"], .55)
BAR = 4*60/168; off = 10*BAR; seg2 = m1[int(off*SR):int(off*SR)+int((END-E["grab"])*SR)].copy(); seg2[-int(1*SR):] *= np.linspace(1, 0, int(1*SR)); put(mus, seg2, E["grab"]+0.3, .45)
env = np.convolve(np.abs(voice), np.ones(4410)/4410, "same"); duck = 1-.75*np.clip(env/.03, 0, 1)
mix = np.tanh(voice*1.5+fx*.55*(0.4+0.6*duck)+mus*.75*duck)*.92
sf.write("soundtrack.wav", np.stack([mix, mix], 1).astype(np.float32), SR)
json.dump({"lines": {k: round(v, 2) for k, v in T.items()}, "dur": {k: round(v, 2) for k, v in D.items()}, "ev": {k: round(v, 2) for k, v in E.items()}, "end": round(END, 2)}, open("timeline.json", "w"), indent=1)
SPK = {0: "noob", 1: "pro", 2: "noob", 3: "noob", 4: "pro", 5: "pro", 6: "pro", 7: "noob"}; FPS = 30
amp = {"noob": np.zeros(int(END*FPS)+10), "pro": np.zeros(int(END*FPS)+10)}
for i, w in SPK.items():
    x = V[i]; hop = SR//FPS
    for k in range(int(D[i]*FPS)):
        s = x[k*hop:(k+1)*hop]; f = int(T[i]*FPS)+k
        if len(s) and f < len(amp[w]): amp[w][f] = max(amp[w][f], float(np.sqrt((s**2).mean())))
for k in amp: amp[k] = np.clip(amp[k]/(np.percentile(amp[k][amp[k] > 0], 90)+1e-6), 0, 1.2)
json.dump({k: [round(float(a), 3) for a in v] for k, v in amp.items()}, open("amp.json", "w"))
print(round(END, 2)); print({k: round(v, 2) for k, v in T.items()}); print({k: round(v, 2) for k, v in E.items()})
