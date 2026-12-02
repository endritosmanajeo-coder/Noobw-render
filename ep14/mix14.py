import numpy as np, soundfile as sf, json, os
SR = 44100; EST = {0: 2.3, 1: 3.6, 2: 2.4, 3: 2.4, 4: 1.6}
def load(p):
    x, sr = sf.read(p, dtype="float32"); x = x.mean(1) if x.ndim > 1 else x
    if sr != SR: import scipy.signal as ss; x = ss.resample_poly(x, SR, sr)
    return x
def trim(x, th=0.02): i = np.where(np.abs(x) > th)[0]; return x[max(0, i[0]-400):i[-1]+1500] if len(i) else x
V = {i: (trim(load(f"lines/{i:02d}_f.wav" if os.path.exists(f"lines/{i:02d}_f.wav") else f"lines/{i:02d}.wav")) if os.path.exists(f"lines/{i:02d}.wav") else np.zeros(int(EST[i]*SR))) for i in range(5)}; D = {i: len(v)/SR for i, v in V.items()}
T, E = {}, {}
T[0] = 0.1; E["cold_end"] = max(T[0]+D[0]+0.3, 2.0)
T[1] = E["cold_end"]+0.25; E["go"] = T[1]+D[1]+0.1; E["stars"] = E["go"]+0.7; T[2] = E["stars"]+0.6
E["jump"] = T[2]+D[2]+0.35; E["land"] = E["jump"]+1.25; E["reveal"] = E["land"]+0.55; T[3] = E["reveal"]+0.25
E["chomp"] = T[3]+D[3]+0.35; E["drag"] = E["chomp"]+1.25; T[4] = E["drag"]+1.5; END = T[4]+D[4]+0.7+2.4; E["end"] = END
N = int(END*SR); voice = np.zeros(N); fx = np.zeros(N); mus = np.zeros(N)
def put(b, x, at, v=1.0):
    i = int(at*SR); j = min(N, i+len(x))
    if j > i: b[i:j] += x[:j-i]*v
for i in V: put(voice, V[i]/(np.abs(V[i]).max()+1e-9)*0.95, T[i])
A = lambda k: load(f"audio/{k}.wav")
def loop(k, a, b, v):
    x = A(k); n = int((b-a)*SR)
    if n <= 0: return
    y = np.tile(x, n//len(x)+1)[:n].copy(); f = min(n//4, int(0.3*SR)); y[:f] *= np.linspace(0, 1, f); y[-f:] *= np.linspace(1, 0, f); put(fx, y, a, v)
loop("surf", 0, END, .22)
loop("jetski", 0, E["cold_end"], .35); loop("jetski", E["go"], E["jump"], .32); loop("jetski", E["land"], E["chomp"]+0.2, .3)
loop("siren", 0, E["cold_end"], .2); loop("siren", E["stars"]+0.2, E["chomp"]+0.3, .2); loop("heli", E["stars"]+0.5, E["chomp"]+1.0, .14)
loop("spray", E["go"]+0.2, E["chomp"], .18)
ev = [("splash", 0.25, .5), ("chomp", 1.0, .6), ("scratch", E["cold_end"]-.05, .6),
      ("rev", E["go"]-0.05, .8), ("splash", E["go"]+0.3, .5),
      ("star", E["stars"], .7), ("star", E["stars"]+.15, .7), ("star", E["stars"]+.3, .7), ("star", E["stars"]+.45, .7), ("star", E["stars"]+.6, .8),
      ("whoosh", E["jump"], .8), ("splash", E["land"], .9), ("thud", E["land"]+.03, .4), ("sting", E["reveal"], .5),
      ("riser", T[3]+D[3]*0.4, .35), ("chomp", E["chomp"], 1.0), ("chomp", E["chomp"]+.3, .8), ("splash", E["chomp"]+.05, .7),
      ("whoosh2", E["drag"]-0.2, .6), ("skid", E["drag"]+.1, .5), ("thud", E["drag"]+.85, .7), ("cuff", E["drag"]+1.1, .6), ("whistle", T[4]-.55, .45),
      ("crowd", E["drag"]+0.4, .25), ("win", END-2.4, .5)]
for k, at, v in ev:
    if os.path.exists(f"audio/{k}.wav"): put(fx, A(k), at, v)
sw = A("music_synthwave"); BEAT = 60/112; off = 16*BEAT; seg = sw[int(off*SR):int(off*SR)+N].copy(); seg = np.pad(seg, (0, max(0, N-len(seg))))
g = np.ones(N); i0, i1 = int((E["reveal"]-0.1)*SR), int((E["chomp"])*SR); g[i0:i1] = 0.25  # music drops for the reveal
i2 = int((E["chomp"]+0.1)*SR); g[i1:i2] = 0.25; put(mus, seg*g, 0, .5)
env = np.convolve(np.abs(voice), np.ones(4410)/4410, "same"); duck = 1-.75*np.clip(env/.03, 0, 1)
mix = np.tanh(voice*1.5+fx*.55*(0.4+0.6*duck)+mus*.7*duck)*.92
sf.write("soundtrack.wav", np.stack([mix, mix], 1).astype(np.float32), SR)
os.system("ffmpeg -y -loglevel error -i soundtrack.wav -af loudnorm=I=-14:TP=-1.5 -ar 44100 -c:a aac -b:a 192k soundtrack.m4a")
json.dump({"lines": {k: round(v, 2) for k, v in T.items()}, "dur": {k: round(v, 2) for k, v in D.items()}, "ev": {k: round(v, 2) for k, v in E.items()}, "end": round(END, 2)}, open("timeline.json", "w"), indent=1)
SPK = {0: "noob", 1: "pro", 2: "pro", 3: "pro", 4: "noob"}; FPS = 30
amp = {"noob": np.zeros(int(END*FPS)+10), "pro": np.zeros(int(END*FPS)+10)}
for i, w in SPK.items():
    x = V[i]; hop = SR//FPS
    for k in range(int(D[i]*FPS)):
        s = x[k*hop:(k+1)*hop]; f = int(T[i]*FPS)+k
        if len(s) and f < len(amp[w]): amp[w][f] = max(amp[w][f], float(np.sqrt((s**2).mean())))
for k in amp:
    nz = amp[k][amp[k] > 0]; amp[k] = np.clip(amp[k]/(np.percentile(nz, 90)+1e-6), 0, 1.2) if len(nz) else amp[k]
json.dump({k: [round(float(a), 3) for a in v] for k, v in amp.items()}, open("amp.json", "w"))
print(round(END, 2)); print({k: round(v, 2) for k, v in T.items()}); print({k: round(v, 2) for k, v in E.items()})
