import numpy as np, soundfile as sf, json, os, subprocess
SR = 44100
def load(p):
    if p.endswith(".mp3"):
        subprocess.run(f"ffmpeg -loglevel error -y -i {p} -ar {SR} -ac 1 /tmp/_m.wav", shell=True); p = "/tmp/_m.wav"
    x, sr = sf.read(p, dtype="float32"); x = x.mean(1) if x.ndim > 1 else x
    if sr != SR: import scipy.signal as ss; x = ss.resample_poly(x, SR, sr)
    return x
def trim(x, th=0.02): i = np.where(np.abs(x) > th)[0]; return x[max(0, i[0]-400):i[-1]+1500] if len(i) else x
V = {i: trim(load(f"lines2/{i:02d}.wav")) for i in range(20)}; D = {i: len(v)/SR for i, v in V.items()}
T, E = {}, {}
T[0] = 0.25; T[1] = T[0]+D[0]+0.1; E["cold_end"] = T[1]+D[1]+0.3
T[2] = E["cold_end"]+1.5; E["red"] = T[2]+0.2; T[3] = E["red"]+1.45
T[4] = T[3]+D[3]+0.3; E["blue"] = T[4]+0.1; T[5] = E["blue"]+1.35; E["kidcut"] = T[5]+D[5]+0.05
E["pro"] = E["kidcut"]+1.1; T[6] = E["pro"]+0.1; E["procl"] = T[6]+D[6]*0.5
T[7] = T[6]+D[6]+0.3; E["green"] = T[7]+0.1; T[8] = E["green"]+1.3
T[9] = T[8]+D[8]+0.35; E["news"] = T[9]-0.2
E["nono"] = T[9]+D[9]+0.1; T[10] = E["nono"]+0.05; E["banana"] = T[10]+D[10]+0.05; T[11] = E["banana"]+0.1
T[12] = T[11]+D[11]+0.6; E["yellow"] = T[12]-0.3
E["catch"] = E["yellow"]+3.6; E["drip"] = E["catch"]-1.25; T[13] = E["drip"]
E["glow"] = E["catch"]+1.1; T[14] = E["glow"]+0.1; T[15] = T[14]+D[14]+0.2; E["orange"] = T[15]; E["burst"] = T[15]+D[15]+0.05
T[16] = E["burst"]+0.9; E["pink"] = T[16]+D[16]+0.2; T[17] = E["pink"]+0.45
T[18] = T[17]+D[17]+0.35; E["tomorrow"] = T[18]; T[19] = T[18]+D[18]+0.35; E["wait"] = T[19]
END = T[19]+D[19]+0.9+2.6; E["end"] = END
N = int(END*SR); voice = np.zeros(N); fx = np.zeros(N); mus = np.zeros(N)
def put(b, x, at, v=1.0):
    i = int(at*SR); j = min(N, i+len(x))
    if j > i: b[i:j] += x[:j-i]*v
for i in V:
    g = 0.8 if i == 9 else 0.95; x = V[i]
    if i == 9:  # TV speaker: band-limit
        import scipy.signal as ss; b_, a_ = ss.butter(2, [400/(SR/2), 3800/(SR/2)], "band"); x = ss.lfilter(b_, a_, x)
    put(voice, x/(np.abs(x).max()+1e-9)*g, T[i])
A = lambda k: load(f"audio/{k}.wav")
for k, at, v in [("whoosh", E["red"]+0.2, .7), ("boing", E["red"]+0.9, .35), ("whoosh2", E["blue"]+0.1, .6), ("whoosh", E["green"]+0.1, .6), ("static", E["news"], .25),
                 ("sting", E["nono"], .35), ("steps", E["yellow"]+0.4, .5), ("flicker", E["yellow"]+0.8, .4), ("whoosh2", E["catch"]-0.6, .6), ("freeze", E["catch"], .6),
                 ("shine", E["glow"], .6), ("riser", E["orange"]-0.4, .4), ("boom", E["burst"], .6), ("win", E["burst"]+0.1, .45), ("cheer", E["burst"]+0.6, .35),
                 ("scratch", E["pink"]+0.1, .6), ("drone", E["tomorrow"], .4), ("sting67", E["wait"]+0.2, .5)]:
    if os.path.exists(f"audio/{k}.wav"): put(fx, A(k), at, v)
json.dump({"lines": {k: round(v, 2) for k, v in T.items()}, "dur": {k: round(v, 2) for k, v in D.items()}, "ev": {k: round(v, 2) for k, v in E.items()}, "end": round(END, 2)}, open("timeline.json", "w"), indent=1)
if os.path.exists("music/score.wav"): sc_ = load("music/score.wav"); put(mus, sc_[:N], 0, 0.9)
env = np.convolve(np.abs(voice), np.ones(4410)/4410, "same"); duck = 1-.65*np.clip(env/.03, 0, 1)
mix = np.tanh(voice*1.35+fx*.6*(0.45+0.55*duck)+mus*.8*duck)*.92
sf.write("soundtrack.wav", np.stack([mix, mix], 1).astype(np.float32), SR)
os.system("ffmpeg -y -loglevel error -i soundtrack.wav -af loudnorm=I=-14:TP=-1.5 -ar 44100 -c:a aac -b:a 192k soundtrack.m4a")
SPK = {1: "noob", 3: "noob", 5: "noob", 8: "noob", 10: "noob", 15: "noob", 6: "pro", 11: "pro", 13: "pro", 17: "pro", 19: "pro"}; FPS = 30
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
