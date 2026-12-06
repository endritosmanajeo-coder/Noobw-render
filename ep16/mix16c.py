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
TLJ = json.load(open("timeline.json")); T = {int(k): v for k, v in TLJ["lines"].items()}; E = TLJ["ev"]; END = TLJ["end"]
NARR = (0, 2, 4, 7, 12, 14, 16, 18); starts = sorted(T.values())
def tempo(x, r):  # speed change, pitch preserved
    sf.write("/tmp/_t_in.wav", x, SR); subprocess.run(f"ffmpeg -loglevel error -y -i /tmp/_t_in.wav -af atempo={r:.4f} /tmp/_t_out.wav", shell=True)
    return load("/tmp/_t_out.wav")
for i in NARR:
    if os.path.exists(f"lines3/{i:02d}.wav"):
        x = tempo(trim(load(f"lines3/{i:02d}.wav")), 1.05)
        nxt = min([t for t in starts if t > T[i]+0.01] + [END-2.6]); room = nxt-T[i]-0.08
        if len(x)/SR > room:
            x = tempo(x, min(2.0, len(x)/SR/room))
        V[i] = x; D[i] = len(x)/SR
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
json.dump({"lines": {k: round(v, 2) for k, v in T.items()}, "dur": {k: round(v, 2) for k, v in D.items()}, "ev": E, "end": END}, open("timeline_post.json", "w"), indent=1)
print(round(END, 2)); print({k: round(v, 2) for k, v in E.items()})
