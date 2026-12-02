import numpy as np, soundfile as sf, json, os
SR = 44100
def load(p):
    x, sr = sf.read(p, dtype="float32"); x = x.mean(1) if x.ndim > 1 else x
    if sr != SR: import scipy.signal as ss; x = ss.resample_poly(x, SR, sr)
    return x
def trim(x, th=0.02): i = np.where(np.abs(x) > th)[0]; return x[max(0, i[0]-400):i[-1]+1500] if len(i) else x
V = {i: trim(load(f"lines/{i:02d}.wav")) for i in (0, 1, 4, 5, 6, 7, 8, 9, 10)}; D = {i: len(v)/SR for i, v in V.items()}; D[2] = D[3] = 0.0
T, E = {}, {}
T[0] = 0.1; E["cold_end"] = max(T[0]+D[0]+0.3, 1.8)
T[1] = E["cold_end"]+0.2; E["night"] = T[1]+0.45*D[1]; T[2] = T[3] = T[1]+0.5*D[1]; T[4] = T[1]+D[1]+0.25; E["leave"] = T[4]+0.15
E["unlock"] = T[4]+D[4]+0.05; T[5] = E["unlock"]+0.5; E["grab"] = T[5]+D[5]+0.25; T[6] = E["grab"]+1.0
E["sit"] = T[6]+D[6]+0.9; T[7] = E["sit"]+0.15; E["where"] = T[7]+0.1; T[8] = T[7]+D[7]+0.3; T[9] = T[8]+D[8]+0.25; T[10] = T[9]+D[9]+0.3
E["moon"] = T[10]+D[10]+0.15; END = E["moon"]+3.2; E["end"] = END
N = int(END*SR); voice = np.zeros(N); fx = np.zeros(N); mus = np.zeros(N)
def put(b, x, at, v=1.0): i = int(at*SR); j = min(N, i+len(x)); b[i:j] += x[:j-i]*v
for i in V: put(voice, V[i]/(np.abs(V[i]).max()+1e-9)*0.95, T[i])
A = lambda k: load(f"audio/{k}.wav")
cr = A("crickets"); seg = cr[:int((END-E["night"])*SR)]; put(fx, seg, E["night"], .12)
ev = [("whoosh", 0.05, .5), ("scratch", E["cold_end"]-.05, .6), ("shine", T[1]+.4, .5), ("sting", E["night"], .5), ("hoot", E["night"]+1.2, .3), ("steps", E["leave"], .5),
      ("buzzer", E["unlock"], .5), ("pop", E["grab"], .7), ("boing", E["grab"]+.3, .5), ("steps", E["grab"]+.6, .45), ("cash", T[6]+D[6]-.2, .6), ("steps", T[6]+D[6]+.3, .45),
      ("thud", E["sit"]-.1, .6), ("sting", E["where"], .9), ("crash", E["where"]+.05, .3), ("shine", E["moon"], .7), ("riser", E["moon"]-.6, .4), ("win", END-2.4, .5)]
for k, at, v in ev:
    if os.path.exists(f"audio/{k}.wav"): put(fx, A(k), at, v)
m1 = A("music_anime3"); BAR = 4*60/168; seg = m1[:int((E["night"])*SR)].copy(); seg[-int(.5*SR):] *= np.linspace(1, 0, int(.5*SR)); put(mus, seg, 0, .35)
sn = A("music_sneak"); seg = sn[:int((E["where"]-E["night"])*SR)].copy(); seg[-int(.2*SR):] *= np.linspace(1, 0, int(.2*SR)); put(mus, seg, E["night"], .45)
off = 10*BAR; seg2 = m1[int(off*SR):int(off*SR)+int((END-E["where"]-0.3)*SR)].copy(); seg2[-int(1*SR):] *= np.linspace(1, 0, int(1*SR)); put(mus, seg2, E["where"]+0.3, .45)
env = np.convolve(np.abs(voice), np.ones(4410)/4410, "same"); duck = 1-.8*np.clip(env/.03, 0, 1)
mix = np.tanh(voice*1.5+fx*.55*(0.4+0.6*duck)+mus*.75*duck)*.92
sf.write("soundtrack.wav", np.stack([mix, mix], 1).astype(np.float32), SR)
json.dump({"lines": {k: round(v, 2) for k, v in T.items()}, "dur": {k: round(v, 2) for k, v in D.items()}, "ev": {k: round(v, 2) for k, v in E.items()}, "end": round(END, 2)}, open("timeline.json", "w"), indent=1)
SPK = {0: "noob", 1: "pro", 4: "pro", 5: "noob", 6: "pro", 7: "pro", 8: "noob", 9: "pro", 10: "noob"}; FPS = 30
amp = {"noob": np.zeros(int(END*FPS)+10), "pro": np.zeros(int(END*FPS)+10)}
for i, w in SPK.items():
    x = V[i]; hop = SR//FPS
    for k in range(int(D[i]*FPS)):
        s = x[k*hop:(k+1)*hop]; f = int(T[i]*FPS)+k
        if len(s) and f < len(amp[w]): amp[w][f] = max(amp[w][f], float(np.sqrt((s**2).mean())))
for k in amp: amp[k] = np.clip(amp[k]/(np.percentile(amp[k][amp[k] > 0], 90)+1e-6), 0, 1.2)
json.dump({k: [round(float(a), 3) for a in v] for k, v in amp.items()}, open("amp.json", "w"))
print(round(END, 2)); print({k: round(v, 2) for k, v in T.items()}); print({k: round(v, 2) for k, v in E.items()})
