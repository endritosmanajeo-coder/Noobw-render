"""Ep5 last one awake: voice timeline, events, sfx, music mix, lip-sync amplitudes."""
import numpy as np, soundfile as sf, json, os, subprocess
SR = 44100; HERE = os.path.dirname(os.path.abspath(__file__))
def load(p):
    x, sr = sf.read(p, dtype="float32"); x = x.mean(1) if x.ndim > 1 else x
    if sr != SR: import scipy.signal as ss; x = ss.resample_poly(x, SR, sr).astype(np.float32)
    return x
def trim(x, th=0.015): i = np.where(np.abs(x) > th)[0]; return x[max(0, i[0]-300):i[-1]+2000] if len(i) else x
V = {k: trim(load(f"emo/{k:02d}.wav")) for k in range(16)}
D = {k: len(v)/SR for k, v in V.items()}
T, E = {}, {}
T[0] = 0.8
E["rush"] = T[0]+D[0]+0.3; T[1] = E["rush"]+0.2
E["bed"] = T[1]+D[1]+0.9; T[2] = E["bed"]+0.4
T[3] = T[2]+D[2]+0.7; T[4] = T[3]+D[3]+0.6
E["tuck"] = T[4]+D[4]+0.4; E["lights"] = E["tuck"]+1.8
T[5] = E["lights"]+0.3; T[6] = T[5]+D[5]+1.6
E["sleep"] = T[6]+D[6]+1.0; E["sisoff"] = E["sleep"]-0.3
T[7] = E["sleep"]+0.5; T[8] = T[7]+D[7]+2.2
E["strike"] = T[8]+D[8]+0.9; E["sky"] = E["strike"]+3.0
T[9] = E["sky"]+1.6; T[10] = T[9]+D[9]+1.8; T[11] = T[10]+D[10]+0.5; T[12] = T[11]+D[11]+1.0
E["gift"] = T[12]+D[12]+0.5; T[13] = E["gift"]+0.6; E["back"] = T[13]+D[13]+2.4
E["morning"] = E["back"]+0.5; T[14] = E["morning"]+2.4
E["final"] = T[14]+D[14]+1.2; T[15] = E["final"]+0.9; E["endcard"] = T[15]+D[15]+0.8; E["end"] = E["endcard"]+3.0
T = {k: round(v, 2) for k, v in T.items()}; E = {k: round(v, 2) for k, v in E.items()}
ks = sorted(T)
for a_, b_ in zip(ks, ks[1:]): assert T[a_]+D[a_] < T[b_]-0.2, f"voice overlap {a_}->{b_}"
json.dump(E, open("music_cues.json", "w"))
END = E["end"]; N = int(END*SR); voice = np.zeros(N, np.float32); fx = np.zeros(N, np.float32)
def put(buf, x, t, g=1.0):
    i = int(t*SR); n = min(len(x), len(buf)-i)
    if n > 0: buf[i:i+n] += x[:n]*g
for k in ks: put(voice, V[k], T[k], 1.0)
A = os.path.join(HERE, "audio"); sfx = lambda n: load(os.path.join(A, n+".wav"))
cr = sfx("crickets"); put(fx, cr[:int(min(len(cr)/SR, E["sky"])*SR)], 0.0, 0.22)
put(fx, sfx("crowd")[:int(4*SR)], E["rush"], 0.10)
for k in range(8): put(fx, sfx("click"), E["rush"]+0.6+k*((E["lights"]+2.0-E["rush"])/8), 0.12)   # light switches
put(fx, sfx("bell"), E["strike"], 0.9); put(fx, sfx("bell"), E["strike"]+1.6, 0.45)
put(fx, sfx("shine"), E["strike"]+0.4, 0.35); put(fx, sfx("riser"), E["sky"]-1.4, 0.25); put(fx, sfx("star"), E["gift"]+0.2, 0.3); put(fx, sfx("shine"), E["back"]-1.8, 0.3)
put(fx, sfx("star"), E["final"]+0.5, 0.15)
tk = sfx("tick")[:int(0.25*SR)]; tt = E["sleep"]
while tt < E["strike"]-0.3: put(fx, tk, tt, 0.10+0.25*(tt-E["sleep"])/(E["strike"]-E["sleep"])); tt += 1.0
put(fx, sfx("heartbeat")[:int((E["strike"]-T[8])*SR)], T[8]-0.3, 0.25)
subprocess.run("python3 lullaby_theme.py cues", shell=True)
mus = load("music/lullaby_theme.wav"); mb = np.zeros(N, np.float32); put(mb, mus[:N], 0.0)
env = np.convolve(np.abs(voice), np.ones(4410)/4410, "same"); duck = 1-0.5*np.clip(env/0.03, 0, 1)
mix = np.tanh(voice*1.3+fx*0.7+mb*0.85*duck)*0.92
sf.write("voice_only.wav", voice, SR); sf.write("soundtrack.wav", np.stack([mix, mix], 1), SR)
os.system("ffmpeg -y -loglevel error -i soundtrack.wav -af loudnorm=I=-14:TP=-1.5 -ar 44100 -c:a aac -b:a 192k soundtrack.m4a")
SPK = {2: "kid", 4: "kid", 8: "kid", 9: "kid", 11: "kid", 3: "sis", 6: "sis", 14: "sis", 10: "gpa", 12: "gpa", 13: "gpa"}; FPS = 30
amp = {w: np.zeros(int(END*FPS)+10) for w in ("kid", "sis", "gpa")}
for k, w in SPK.items():
    x = V[k]; hop = SR//FPS
    for f in range(int(D[k]*FPS)):
        s = x[f*hop:(f+1)*hop]; fr = int(T[k]*FPS)+f
        if len(s) and fr < len(amp[w]): amp[w][fr] = max(amp[w][fr], float(np.sqrt((s**2).mean())))
for w in amp:
    nz = amp[w][amp[w] > 0]; amp[w] = np.clip(amp[w]/(np.percentile(nz, 90)+1e-6), 0, 1.2) if len(nz) else amp[w]
json.dump({w: [round(float(v), 3) for v in a] for w, a in amp.items()}, open("amp.json", "w"))
json.dump({"lines": T, "dur": {k: round(v, 3) for k, v in D.items()}, "ev": E, "end": END}, open("timeline.json", "w"), indent=1)
print("ok END", END, {k: (T[k], round(T[k]+D[k], 2)) for k in ks}, E)
