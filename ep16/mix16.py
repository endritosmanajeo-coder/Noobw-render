import numpy as np, soundfile as sf, json, os, subprocess
SR = 44100
def load(p):
    if p.endswith(".mp3"):
        subprocess.run(f"ffmpeg -loglevel error -y -i {p} -ar {SR} -ac 1 /tmp/_m.wav", shell=True); p = "/tmp/_m.wav"
    x, sr = sf.read(p, dtype="float32"); x = x.mean(1) if x.ndim > 1 else x
    if sr != SR: import scipy.signal as ss; x = ss.resample_poly(x, SR, sr)
    return x
def trim(x, th=0.02): i = np.where(np.abs(x) > th)[0]; return x[max(0, i[0]-400):i[-1]+1500] if len(i) else x
V = {i: trim(load(f"lines/{i:02d}.wav")) for i in range(10)}; D = {i: len(v)/SR for i, v in V.items()}
T, E = {}, {}
T[0] = 0.35; E["cold_end"] = T[0]+D[0]+0.35
T[1] = E["cold_end"]+0.2; E["red"] = T[1]+D[1]*0.55
T[2] = E["red"]+1.7; E["blue"] = T[2]+0.25
T[3] = T[2]+D[2]+0.45
T[4] = T[3]+D[3]+0.3; E["green"] = T[4]+0.45
T[5] = E["green"]+1.8; E["news"] = T[5]
T[6] = T[5]+D[5]+0.7; E["yellow"] = T[6]
E["glow"] = E["yellow"]+D[6]+1.1; T[7] = E["glow"]+0.25
E["burst"] = T[7]+D[7]+0.3; T[8] = E["burst"]+0.25
E["pink"] = T[8]+D[8]+0.5; T[9] = E["pink"]+0.35
END = T[9]+D[9]+0.9+2.4; E["end"] = END
N = int(END*SR); voice = np.zeros(N); fx = np.zeros(N); mus = np.zeros(N)
def put(b, x, at, v=1.0):
    i = int(at*SR); j = min(N, i+len(x))
    if j > i: b[i:j] += x[:j-i]*v
for i in V: put(voice, V[i]/(np.abs(V[i]).max()+1e-9)*0.95, T[i])
A = lambda k: load(f"audio/{k}.wav")
for k, at, v in [("whoosh", E["red"]-0.1, .7), ("whoosh2", E["blue"], .6), ("whoosh", E["green"]-0.1, .6), ("sting", E["news"]+0.1, .45),
                 ("whoosh2", E["yellow"]+0.4, .5), ("riser", E["glow"]-0.6, .45), ("star", E["glow"], .6), ("win", E["burst"], .55),
                 ("crowd", E["burst"]+0.6, .25), ("scratch", E["pink"]+0.1, .7)]:
    if os.path.exists(f"audio/{k}.wav"): put(fx, A(k), at, v)
creepy = load("music/in_this_town_theme_v2.mp3"); happy = load("music/in_this_town_theme.mp3")
cb = int(E["burst"]*SR); seg = np.tile(creepy, cb//len(creepy)+1)[:cb]; f = int(0.4*SR); seg[-f:] *= np.linspace(1, 0, f)
night = np.ones(cb); y0 = int((E["yellow"]-0.5)*SR); night[y0:] = 0.6  # thinner at midnight
put(mus, seg*night, 0, 0.55)
h = happy[int(1.2*SR):]; put(mus, h[:N-cb], E["burst"], 0.6)
env = np.convolve(np.abs(voice), np.ones(4410)/4410, "same"); duck = 1-.72*np.clip(env/.03, 0, 1)
mix = np.tanh(voice*1.4+fx*.6*(0.45+0.55*duck)+mus*.75*duck)*.92
sf.write("soundtrack.wav", np.stack([mix, mix], 1).astype(np.float32), SR)
os.system("ffmpeg -y -loglevel error -i soundtrack.wav -af loudnorm=I=-14:TP=-1.5 -ar 44100 -c:a aac -b:a 192k soundtrack.m4a")
json.dump({"lines": {k: round(v, 2) for k, v in T.items()}, "dur": {k: round(v, 2) for k, v in D.items()}, "ev": {k: round(v, 2) for k, v in E.items()}, "end": round(END, 2)}, open("timeline.json", "w"), indent=1)
SPK = {0: "noob", 1: "noob", 2: "noob", 3: "pro", 4: "noob", 5: "noob", 6: "noob", 7: "noob", 8: "noob", 9: "pro"}; FPS = 30
amp = {"noob": np.zeros(int(END*FPS)+10), "pro": np.zeros(int(END*FPS)+10)}
for i, w in SPK.items():
    if w == "noob" and i not in (8,): continue  # narration = voice-over, mouth closed (except on-screen line 8)
    x = V[i]; hop = SR//FPS
    for k in range(int(D[i]*FPS)):
        s = x[k*hop:(k+1)*hop]; fr = int(T[i]*FPS)+k
        if len(s) and fr < len(amp[w]): amp[w][fr] = max(amp[w][fr], float(np.sqrt((s**2).mean())))
for k in amp:
    nz = amp[k][amp[k] > 0]; amp[k] = np.clip(amp[k]/(np.percentile(nz, 90)+1e-6), 0, 1.2) if len(nz) else amp[k]
json.dump({k: [round(float(a), 3) for a in v] for k, v in amp.items()}, open("amp.json", "w"))
print(round(END, 2)); print({k: round(v, 2) for k, v in E.items()})
