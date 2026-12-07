"""Ep3 'One minute in space' — voice timeline, sfx, music mix, lip-sync amplitudes.  python3 mix18.py"""
import numpy as np, soundfile as sf, json, os, subprocess
SR = 44100; HERE = os.path.dirname(os.path.abspath(__file__))
def load(p):
    x, sr = sf.read(p, dtype="float32"); x = x.mean(1) if x.ndim > 1 else x
    if sr != SR: import scipy.signal as ss; x = ss.resample_poly(x, SR, sr).astype(np.float32)
    return x
def trim(x, th=0.015): i = np.where(np.abs(x) > th)[0]; return x[max(0, i[0]-300):i[-1]+2000] if len(i) else x
V = {k: trim(load(f"emo/{k:02d}.wav")) for k in range(11) if k != 6}
raw6 = load("emo/06.wav"); a = raw6[:int(1.25*SR)]; b = raw6[int(10.95*SR):]
fade = lambda x, n=600: np.concatenate([x[:-n], x[-n:]*np.linspace(1, 0, n)])
V[6] = trim(np.concatenate([fade(a), np.zeros(int(0.9*SR), np.float32), b]))  # "Dad...?"  ...  "You... came back."
T = {0: 1.0, 1: 7.6, 2: 10.4, 3: 18.6, 4: 23.4, 5: 32.0, 6: 44.5, 7: 51.6, 8: 59.6, 9: 68.4, 10: 77.6}
D = {k: len(v)/SR for k, v in V.items()}
ks = sorted(T)
for a_, b_ in zip(ks, ks[1:]): assert T[a_]+D[a_] < T[b_]-0.2, f"voice overlap {a_}->{b_}"
E = {"yard": 7.0, "hug": 14.2, "ignite": 17.0, "lift": 19.2, "space": 22.6, "lapse": 26.2, "street": 31.0, "house": 36.6, "note": 39.6,
     "hospital": 43.0, "walk": 49.6, "kneel": 51.2, "hug2": 57.6, "drawing": 64.9, "outside": 67.8, "girl": 76.2, "endcard": 83.0, "end": 87.0}
END = E["end"]; N = int(END*SR)
voice = np.zeros(N, np.float32); fx = np.zeros(N, np.float32)
def put(buf, x, t, g=1.0):
    i = int(t*SR); n = min(len(x), len(buf)-i)
    if n > 0: buf[i:i+n] += x[:n]*g
for k in ks: put(voice, V[k], T[k], 0.95 if k not in (6, 7) else 1.05)
A = os.path.join(HERE, "audio")
def sfx(n): return load(os.path.join(A, n+".wav"))
put(fx, sfx("crickets")[:int(7*SR)]*np.linspace(1, 0.3, int(7*SR)).astype(np.float32)[:len(sfx("crickets")[:int(7*SR)])], 0.0, 0.35)
put(fx, sfx("rumble"), E["ignite"], 0.9); put(fx, sfx("engine"), E["lift"]-0.4, 0.5); put(fx, sfx("whoosh"), E["space"]-0.5, 0.5)
for k in range(5): put(fx, sfx("tick"), E["space"]+0.6+k*0.72, 0.25)
put(fx, sfx("riser"), E["lapse"], 0.35); put(fx, sfx("whoosh2"), E["street"]-0.4, 0.4)
put(fx, sfx("steps"), E["street"]+0.3, 0.35); put(fx, sfx("steps"), E["house"]+0.2, 0.3)
t = E["hospital"]+0.3
while t < E["outside"]:
    put(fx, sfx("beep")[:int(0.25*SR)], t, 0.12); t += 1.1
mus = load("music/space_theme_v3.mp3".replace(".mp3", ".wav")) if os.path.exists("music/space_theme_v3.wav") else None
if mus is None:
    subprocess.run("ffmpeg -y -loglevel error -i music/space_theme_v3.mp3 -ar 44100 -ac 1 music/space_theme_v3.wav", shell=True); mus = load("music/space_theme_v3.wav")
mb = np.zeros(N, np.float32); put(mb, mus[:N], 0.0)
env = np.convolve(np.abs(voice), np.ones(4410)/4410, "same"); duck = 1-0.55*np.clip(env/0.03, 0, 1)
mix = np.tanh(voice*1.3+fx*0.7+mb*0.85*duck)*0.92
sf.write("voice_only.wav", voice, SR); sf.write("soundtrack.wav", np.stack([mix, mix], 1), SR)
os.system("ffmpeg -y -loglevel error -i soundtrack.wav -af loudnorm=I=-14:TP=-1.5 -ar 44100 -c:a aac -b:a 192k soundtrack.m4a")
SPK = {1: "son", 2: "dad", 5: "dad", 8: "dad", 6: "old", 7: "old", 10: "girl"}; FPS = 30
amp = {w: np.zeros(int(END*FPS)+10) for w in ("son", "dad", "old", "girl")}
for k, w in SPK.items():
    x = V[k]; hop = SR//FPS
    for f in range(int(D[k]*FPS)):
        s = x[f*hop:(f+1)*hop]; fr = int(T[k]*FPS)+f
        if len(s) and fr < len(amp[w]): amp[w][fr] = max(amp[w][fr], float(np.sqrt((s**2).mean())))
for w in amp:
    nz = amp[w][amp[w] > 0]; amp[w] = np.clip(amp[w]/(np.percentile(nz, 90)+1e-6), 0, 1.2) if len(nz) else amp[w]
json.dump({w: [round(float(v), 3) for v in a] for w, a in amp.items()}, open("amp.json", "w"))
json.dump({"lines": T, "dur": {k: round(v, 3) for k, v in D.items()}, "ev": E, "end": END}, open("timeline.json", "w"), indent=1)
print("ok", END, {k: (T[k], round(T[k]+D[k], 2)) for k in ks})
