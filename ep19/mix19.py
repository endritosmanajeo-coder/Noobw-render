"""Ep4 sky whale: voice timeline, sfx, music mix, lip-sync amplitudes."""
import numpy as np, soundfile as sf, json, os, subprocess
SR = 44100; HERE = os.path.dirname(os.path.abspath(__file__))
def load(p):
    x, sr = sf.read(p, dtype="float32"); x = x.mean(1) if x.ndim > 1 else x
    if sr != SR: import scipy.signal as ss; x = ss.resample_poly(x, SR, sr).astype(np.float32)
    return x
def trim(x, th=0.015): i = np.where(np.abs(x) > th)[0]; return x[max(0, i[0]-300):i[-1]+2000] if len(i) else x
V = {k: trim(load(f"emo/{k:02d}.wav")) for k in range(16)}
T = {0: 0.8, 1: 7.6, 2: 11.2, 3: 14.9, 4: 18.8, 5: 24.2, 6: 29.0, 7: 32.2, 8: 35.2, 9: 43.5, 10: 49.0, 11: 51.0, 12: 54.0, 13: 57.0, 14: 66.6, 15: 70.2}
D = {k: len(v)/SR for k, v in V.items()}
ks = sorted(T)
for a_, b_ in zip(ks, ks[1:]): assert T[a_]+D[a_] < T[b_]-0.2, f"voice overlap {a_}->{b_} ({T[a_]+D[a_]:.2f} vs {T[b_]})"
E = {"night": 23.6, "leave": 28.0, "glow": 37.0, "whale": 40.0, "peak": 47.0, "land": 48.0, "bye": 51.0, "ride": 59.6, "after": 66.0, "note": 69.5, "endcard": 75.0, "end": 78.0}
json.dump({"waitn": E["night"], "glow": E["glow"], "whale": E["whale"], "peak": E["peak"], "bye": E["bye"], "ride": E["ride"], "after": E["after"], "end": E["end"]}, open("music_cues.json", "w"))
END = E["end"]; N = int(END*SR); voice = np.zeros(N, np.float32); fx = np.zeros(N, np.float32)
def put(buf, x, t, g=1.0):
    i = int(t*SR); n = min(len(x), len(buf)-i)
    if n > 0: buf[i:i+n] += x[:n]*g
for k in ks: put(voice, V[k], T[k], 1.0)
A = os.path.join(HERE, "audio"); sfx = lambda n: load(os.path.join(A, n+".wav"))
cr = sfx("crickets"); put(fx, cr[:int(min(len(cr)/SR, 30)*SR)], 0.0, 0.25); put(fx, cr[:int(min(len(cr)/SR, 14)*SR)], 23.0, 0.3)
put(fx, sfx("crowd"), 0.0, 0.12); put(fx, sfx("riser"), E["glow"]-0.3, 0.35); put(fx, sfx("shine"), E["whale"], 0.3); put(fx, sfx("whoosh"), E["land"]-1.0, 0.3)
put(fx, sfx("whoosh2"), E["ride"]+0.3, 0.3); put(fx, sfx("star"), E["note"]+3.5, 0.25)
if not os.path.exists("music/whale_theme.wav"): subprocess.run("python3 whale_theme.py cues", shell=True)
mus = load("music/whale_theme.wav"); mb = np.zeros(N, np.float32); put(mb, mus[:N], 0.0)
env = np.convolve(np.abs(voice), np.ones(4410)/4410, "same"); duck = 1-0.55*np.clip(env/0.03, 0, 1)
mix = np.tanh(voice*1.3+fx*0.7+mb*0.85*duck)*0.92
sf.write("voice_only.wav", voice, SR); sf.write("soundtrack.wav", np.stack([mix, mix], 1), SR)
os.system("ffmpeg -y -loglevel error -i soundtrack.wav -af loudnorm=I=-14:TP=-1.5 -ar 44100 -c:a aac -b:a 192k soundtrack.m4a")
SPK = {1: "bully", 2: "kid", 7: "kid", 9: "kid", 12: "kid", 3: "gpa", 4: "gpa", 8: "gpa", 10: "gpa", 11: "gpa", 13: "gpa", 6: "woman"}; FPS = 30
amp = {w: np.zeros(int(END*FPS)+10) for w in ("bully", "kid", "gpa", "woman")}
for k, w in SPK.items():
    x = V[k]; hop = SR//FPS
    for f in range(int(D[k]*FPS)):
        s = x[f*hop:(f+1)*hop]; fr = int(T[k]*FPS)+f
        if len(s) and fr < len(amp[w]): amp[w][fr] = max(amp[w][fr], float(np.sqrt((s**2).mean())))
for w in amp:
    nz = amp[w][amp[w] > 0]; amp[w] = np.clip(amp[w]/(np.percentile(nz, 90)+1e-6), 0, 1.2) if len(nz) else amp[w]
json.dump({w: [round(float(v), 3) for v in a] for w, a in amp.items()}, open("amp.json", "w"))
json.dump({"lines": T, "dur": {k: round(v, 3) for k, v in D.items()}, "ev": E, "end": END}, open("timeline.json", "w"), indent=1)
print("ok", {k: (T[k], round(T[k]+D[k], 2)) for k in ks})
