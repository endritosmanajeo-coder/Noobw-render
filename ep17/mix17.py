import numpy as np, soundfile as sf, json, os, subprocess
SR = 44100
def load(p):
    if not p.endswith(".wav"):
        subprocess.run(f"ffmpeg -loglevel error -y -i {p} -ar {SR} -ac 1 /tmp/_m.wav", shell=True); p = "/tmp/_m.wav"
    x, sr = sf.read(p, dtype="float32"); x = x.mean(1) if x.ndim > 1 else x
    if sr != SR: import scipy.signal as ss; x = ss.resample_poly(x, SR, sr)
    return x
def trim(x, th=0.02): i = np.where(np.abs(x) > th)[0]; return x[max(0, i[0]-400):i[-1]+1500] if len(i) else x
def tempo(x, r):
    sf.write("/tmp/_t_in.wav", x, SR); subprocess.run(f"ffmpeg -loglevel error -y -i /tmp/_t_in.wav -af atempo={r:.4f} /tmp/_t_out.wav", shell=True); return load("/tmp/_t_out.wav")
V = {i: trim(load(f"lines/{i:02d}.wav")) for i in range(15)}
NARR = (0, 1, 4, 7, 11, 14)
for i in NARR: V[i] = tempo(V[i], 1.05)
if len(V[2])/SR > 3.4: V[2] = tempo(V[2], len(V[2])/SR/3.3)
V[15] = V[9].copy()  # hook re-uses "Not the drip... again!"
D = {i: len(v)/SR for i, v in V.items()}
T, E = {}, {}
T[15] = 0.5; E["cold_end"] = max(T[15]+D[15]+0.6, 2.6)
T[0] = E["cold_end"]+0.15; T[1] = T[0]+D[0]+0.25; E["inside"] = T[1]+0.9
T[2] = E["inside"]+0.6; T[3] = T[2]+D[2]+0.1; E["press"] = T[3]+D[3]+0.15
E["open"] = E["press"]+1.3; T[4] = E["open"]+0.2; E["out"] = T[4]+D[4]+0.1; T[5] = E["out"]+0.4
E["turn"] = T[5]+D[5]+0.3; T[6] = E["turn"]+0.5; T[7] = T[6]+D[6]+0.25; E["count"] = T[7]
E["drip"] = T[7]+D[7]+0.4; T[8] = E["drip"]; T[9] = T[8]+D[8]+0.15
E["run"] = T[9]+D[9]+0.15; T[10] = E["run"]; E["dive"] = E["run"]+2.4
E["safe"] = E["dive"]+0.7; T[11] = E["safe"]+0.2; T[12] = T[11]+D[11]+0.3; E["oof"] = T[12]+D[12]+0.4; T[13] = E["oof"]
E["b14"] = T[13]+D[13]+0.8; T[14] = E["b14"]; END = T[14]+D[14]+1.0+2.4; E["end"] = END
N = int(END*SR); voice = np.zeros(N); fx = np.zeros(N); mus = np.zeros(N)
def put(b, x, at, v=1.0):
    i = int(at*SR); j = min(N, i+len(x))
    if j > i: b[i:j] += x[:j-i]*v
for i in V:
    x = V[i]
    if i == 13:  # 'oof' through a crunchy old-game filter
        import scipy.signal as ss; b_, a_ = ss.butter(2, [300/(SR/2), 3000/(SR/2)], "band"); x = np.round(ss.lfilter(b_, a_, x)*12)/12
    put(voice, x/(np.abs(x).max()+1e-9)*0.95, T[i])
A = lambda k: load(f"audio/{k}.wav")
for k, at, v in [("static", 0.1, .4), ("glass", 0.4, .25), ("whoosh", E["cold_end"], .7), ("swoop", T[0]+0.6, .5), ("whoosh2", E["inside"]-0.3, .5),
                 ("click", E["press"], .8), ("ding", E["press"]+0.05, .55), ("rumble", E["press"]+0.1, .5), ("flicker", E["press"]+0.3, .4), ("ding", E["open"]-0.1, .8),
                 ("drone", E["open"]+0.2, .45), ("sting", E["turn"], .6), ("tick", E["count"], .5), ("freeze", E["drip"], .45), ("steps", E["run"], .7),
                 ("whoosh2", E["dive"]-0.2, .6), ("thud", E["dive"]+0.5, .7), ("crash", E["dive"]+0.5, .35), ("ding", E["b14"]+0.2, .7), ("sting67", E["b14"]+0.3, .5)]:
    if os.path.exists(f"audio/{k}.wav"): put(fx, A(k), at, v)
tk = A("tick") if os.path.exists("audio/tick.wav") else None
if tk is not None:
    for k in range(int((E["dive"]-E["count"])/0.5)): put(fx, tk, E["count"]+k*0.5, .35)
json.dump({"lines": {k: round(v, 2) for k, v in T.items()}, "dur": {k: round(v, 2) for k, v in D.items()}, "ev": {k: round(v, 2) for k, v in E.items()}, "end": round(END, 2)}, open("timeline.json", "w"), indent=1)
if os.path.exists("music/score.wav"): put(mus, load("music/score.wav")[:N], 0, 0.9)
env = np.convolve(np.abs(voice), np.ones(4410)/4410, "same"); duck = 1-.6*np.clip(env/.03, 0, 1)
mix = np.tanh(voice*1.35+fx*.6*(0.45+0.55*duck)+mus*.8*duck)*.92
sf.write("soundtrack.wav", np.stack([mix, mix], 1).astype(np.float32), SR)
os.system("ffmpeg -y -loglevel error -i soundtrack.wav -af loudnorm=I=-14:TP=-1.5 -ar 44100 -c:a aac -b:a 192k soundtrack.m4a")
SPK = {2: "pro", 5: "pro", 9: "pro", 13: "pro", 15: "pro", 3: "noob", 6: "noob", 8: "noob", 10: "noob", 12: "noob"}; FPS = 30
amp = {"noob": np.zeros(int(END*FPS)+10), "pro": np.zeros(int(END*FPS)+10)}
for i, w in SPK.items():
    x = V[i]; hop = SR//FPS
    for k in range(int(D[i]*FPS)):
        s = x[k*hop:(k+1)*hop]; fr = int(T[i]*FPS)+k
        if len(s) and fr < len(amp[w]): amp[w][fr] = max(amp[w][fr], float(np.sqrt((s**2).mean())))
for k in amp:
    nz = amp[k][amp[k] > 0]; amp[k] = np.clip(amp[k]/(np.percentile(nz, 90)+1e-6), 0, 1.2) if len(nz) else amp[k]
json.dump({k: [round(float(a), 3) for a in v] for k, v in amp.items()}, open("amp.json", "w"))
print(round(END, 2)); print({k: round(v, 2) for k, v in E.items()})
